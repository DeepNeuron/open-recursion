import subprocess
import sys

import pytest

from test_validate import REPO, git, prov, repo, validate, write, write_graft


def commit(root, path, title):
    write(root, path, {"id": path.stem, "title": title})
    git(root, "add", str(path))
    git(root, "commit", "-qm", title)


@pytest.fixture
def history(tmp_path):
    git(tmp_path, "init", "-q", "-b", "main")
    commit(tmp_path, tmp_path / "decisions/ADR-0001.yaml", "Existing decision")
    return tmp_path


def check(root, *refs, encoding=None):
    return subprocess.run(
        [sys.executable, str(REPO / "tools/check_record_ids.py"), "--base", "main", *refs],
        cwd=root, capture_output=True, text=True, encoding=encoding,
    )


def test_competing_proposals_group_shared_versions_and_leave_checkout_alone(history):
    path = history / "decisions/ADR-0002.yaml"
    git(history, "checkout", "-qb", "one")
    commit(history, path, "First proposal")
    git(history, "checkout", "-qb", "shared")
    commit(history, history / "questions/GQ-0001.yaml", "Follow-up")
    git(history, "checkout", "-qb", "two", "main")
    commit(history, path, "Different proposal")
    path.write_text("local edit", encoding="utf-8")

    result = check(history, "two", "one", "shared")
    assert result.returncode == 0, result.stderr
    assert "collisions: 1" in result.stdout
    assert result.stdout.count("decisions/ADR-0002.yaml") == 2
    assert "one, shared" in result.stdout
    assert "two" in result.stdout
    assert path.read_text(encoding="utf-8") == "local edit"
    assert "collisions: 0" in check(history, "one", "shared").stdout


@pytest.mark.parametrize("grafted", [False, True])
def test_base_claim_after_fork_is_reported(history, monkeypatch, grafted):
    path = history / "questions/GQ-0001.yaml"
    git(history, "checkout", "-qb", "proposal")
    commit(history, path, "Proposed question")
    git(history, "checkout", "-q", "main")
    commit(history, path, "Question already on main")
    if grafted:
        # Make the proposal appear to edit the question already on main.
        grafts = history / "local-grafts"
        write_graft(history, grafts, "proposal", "main")
        monkeypatch.setenv("GIT_GRAFT_FILE", str(grafts))

    result = check(history, "proposal")
    assert result.returncode == 0, result.stderr
    assert "GQ-0001" in result.stdout
    assert "main" in result.stdout and "proposal" in result.stdout


def test_edits_and_unrelated_yaml_do_not_claim_new_ids(history):
    for branch in ("one", "two"):
        git(history, "checkout", "-qb", branch, "main")
        commit(history, history / "decisions/ADR-0001.yaml", branch)
        commit(history, history / "docs/example.yaml", branch)

    result = check(history, "one", "two")
    assert result.returncode == 0, result.stderr
    assert "collisions: 0" in result.stdout


def test_shared_history_is_not_listed_for_each_proposal(history, monkeypatch):
    import check_record_ids as checker

    for branch in ("one", "two"):
        git(history, "checkout", "-qb", branch, "main")
        commit(history, history / "questions/GQ-0001.yaml", branch)

    listings = []
    run_git = checker.git_output

    def observe(*args, **kwargs):
        if "ls-tree" in args:
            listings.append(args)
        return run_git(*args, **kwargs)

    monkeypatch.chdir(history)
    monkeypatch.setattr(checker, "git_output", observe)
    conflicts = checker.collisions("main", ["one", "two"])
    assert len(conflicts["GQ-0001"]) == 2
    assert len(listings) <= 1  # Only the target may need a full listing.


@pytest.mark.parametrize("setting", [
    "GIT_LITERAL_PATHSPECS", "GIT_GLOB_PATHSPECS", "GIT_NOGLOB_PATHSPECS", "GIT_ICASE_PATHSPECS",
])
def test_rename_claims_destination_even_from_subdirectory(history, monkeypatch, setting):
    git(history, "checkout", "-qb", "moved")
    old = "decisions/ADR-0001.yaml"
    new = "decisions/ADR-0002.yaml"
    git(history, "mv", old, new)
    git(history, "commit", "-qm", "Move a record without changing its contents")
    git(history, "checkout", "-qb", "added", "main")
    commit(history, history / new, "Different proposal")
    git(history, "config", "diff.renames", "true")
    git(history, "config", "diff.relative", "true")
    git(history, "config", "core.abbrev", "5")
    monkeypatch.setenv(setting, "1")

    result = check(history / "decisions", "moved", "added")
    assert result.returncode == 0, result.stderr
    assert "collisions: 1" in result.stdout
    assert result.stdout.count(new) == 2
    for branch in ("moved", "added"):
        blob = subprocess.check_output(["git", "rev-parse", f"{branch}:{new}"], cwd=history, text=True)
        assert f"({blob[:12]})  {branch}" in result.stdout


@pytest.mark.parametrize("suffix", [
    "\n",
    pytest.param("\udcff", marks=pytest.mark.skipif(sys.platform == "win32", reason="raw Git path byte")),
])
def test_collision_report_keeps_git_names_on_one_line(history, suffix):
    # Add the path through the index so it need not exist on this filesystem.
    stem = "GQ-0002" + suffix
    path = f"questions/{stem}.yaml"
    for branch in ("one", "two"):
        git(history, "checkout", "-qb", branch, "main")
        blob = subprocess.check_output(
            ["git", "hash-object", "-w", "--stdin"], cwd=history, input=branch, text=True,
        ).strip()
        git(history, "update-index", "--add", "--cacheinfo", f"100644,{blob},{path}")
        git(history, "commit", "-qm", branch)

    alias = "side\u2028branch"
    git(history, "branch", alias, "two")
    result = check(history, "one", alias)
    assert result.returncode == 0, result.stderr
    header, rid, *versions = result.stdout.splitlines()
    assert "collisions: 1" in header and rid == repr(stem)
    assert len(versions) == 2
    assert all(line.startswith(f"  {path!r} (") for line in versions)
    assert {line.split(")  ")[1] for line in versions} == {"one", repr(alias)}


@pytest.mark.parametrize("encoding", ["ascii:strict", "ascii:replace", "cp932", "utf-8"])
def test_collision_labels_survive_output_encoding(history, monkeypatch, encoding):
    # CP932 accepts the wave dash but decodes it as a fullwidth tilde.
    branches = ("review/\u301c", "review/\uff5e")
    for branch in branches:
        git(history, "checkout", "-qb", branch, "main")
        commit(history, history / "questions/GQ-0001.yaml", branch)
        commit(history, history / "questions/例.yaml", branch)

    codec = encoding.split(":")[0]
    monkeypatch.setenv("PYTHONIOENCODING", encoding)
    result = check(history, *branches, encoding=codec)
    assert result.returncode == 0, result.stderr
    header, rid, first, second, other, third, fourth = result.stdout.splitlines()
    assert "collisions: 2" in header and rid == "GQ-0001"
    assert other == (ascii("例") if codec == "ascii" else "例")
    labels = {ascii(branches[0]) if codec != "utf-8" else branches[0],
              ascii(branches[1]) if codec == "ascii" else branches[1]}
    for pair, path in [((first, second), "questions/GQ-0001.yaml"),
                       ((third, fourth), "questions/例.yaml")]:
        if codec == "ascii" and not path.isascii():
            path = ascii(path)
        assert all(line.startswith(f"  {path} (") for line in pair)
        assert {line.split(")  ")[1] for line in pair} == labels


def test_unknown_ref_is_an_incomplete_scan(history):
    result = check(history, "main", "unfetched")
    assert result.returncode == 2
    assert "unfetched" in result.stderr
    assert not result.stdout


def test_local_branch_does_not_hide_fetched_proposal(history):
    path = history / "decisions/ADR-0002.yaml"
    git(history, "branch", "pr/3")
    git(history, "checkout", "-qb", "one")
    commit(history, path, "First proposal")
    git(history, "update-ref", "refs/remotes/pr/3", "HEAD")
    git(history, "checkout", "-qb", "two", "main")
    commit(history, path, "Second proposal")
    git(history, "config", "core.warnAmbiguousRefs", "false")

    ambiguous = check(history, "pr/3", "two")
    assert ambiguous.returncode == 2
    assert not ambiguous.stdout
    assert "pr/3" in ambiguous.stderr and "full ref" in ambiguous.stderr

    fetched = check(history, "refs/remotes/pr/3", "two")
    assert fetched.returncode == 0, fetched.stderr
    assert "ADR-0002" in fetched.stdout
    assert "collisions: 0" in check(history, "refs/heads/pr/3", "two").stdout


def test_local_replacement_cannot_hide_a_record_id_collision(history):
    for branch in ("one", "two"):
        git(history, "checkout", "-qb", branch, "main")
        commit(history, history / "decisions/ADR-0002.yaml", branch)
    git(history, "replace", "one", "two")

    result = check(history, "one", "two")
    assert result.returncode == 0, result.stderr
    assert "collisions: 1" in result.stdout
    assert result.stdout.count("decisions/ADR-0002.yaml") == 2


@pytest.fixture
def shallow_proposal(repo, tmp_path):
    # main adds two questions. The proposal drops one and edits the
    # other. At depth two Git sees only start as the merge base because
    # the edge from side to main is missing.
    git(repo, "init", "-q", "-b", "start")
    git(repo, "add", "-A")
    git(repo, "commit", "-qm", "Before questions")
    git(repo, "checkout", "-qb", "main")
    for rid in ("GQ-9998", "GQ-9999"):
        write(repo, f"questions/{rid}.yaml", {
            "id": rid, "class": "open-question", "title": rid, "statement": "Synthetic",
            "raised_by": "claude", "status": "open", "provenance": prov("claude"),
        })
    git(repo, "add", "questions")
    git(repo, "commit", "-qm", "Add two questions")
    git(repo, "checkout", "-qb", "side")
    git(repo, "commit", "--allow-empty", "-qm", "Side work")
    git(repo, "checkout", "-qb", "proposal", "start")
    git(repo, "merge", "--no-ff", "--no-commit", "side")
    (repo / "questions/GQ-9998.yaml").unlink()
    with (repo / "questions/GQ-9999.yaml").open("a", encoding="utf-8") as question:
        question.write("# Formatting edit\n")
    git(repo, "add", "-A")
    git(repo, "commit", "-qm", "Drop one question and edit the other")

    shallow = tmp_path / "shallow"
    shallow.mkdir()
    git(shallow, "init", "-q", "-b", "empty")
    git(shallow, "fetch", "-q", "--depth=2", repo.as_uri(),
        "main:refs/heads/main", "proposal:refs/heads/proposal")
    git(shallow, "checkout", "-q", "proposal")
    return shallow


def test_append_uses_exact_directory_names(repo, monkeypatch):
    git(repo, "init", "-q", "-b", "main")
    git(repo, "add", "questions/GQ-0001.yaml")
    blob = subprocess.check_output(["git", "rev-parse", ":questions/GQ-0001.yaml"], cwd=repo, text=True).strip()
    # Use the index so the two spellings are distinct on any filesystem.
    git(repo, "update-index", "--add", "--cacheinfo", f"100644,{blob},Questions/example.yaml")
    git(repo, "commit", "-qm", "Both directory spellings")
    git(repo, "checkout", "-qb", "proposal")
    git(repo, "update-index", "--force-remove", "Questions/example.yaml", "questions/GQ-0001.yaml")
    git(repo, "commit", "-qm", "Remove both paths")
    monkeypatch.setenv("GIT_ICASE_PATHSPECS", "1")
    findings = validate(repo, base="main")
    assert [(f.code, f.path) for f in findings] == [("APPEND", "questions/GQ-0001.yaml")]


def test_append_ignores_an_inherited_shallow_boundary(shallow_proposal, repo, monkeypatch):
    # The caller has a depth-two copy of the same history. The target is complete.
    monkeypatch.setenv("GIT_SHALLOW_FILE", str(shallow_proposal / ".git/shallow"))
    findings = validate(repo, base="main")
    assert [(f.code, f.path) for f in findings] == [("APPEND", "questions/GQ-9998.yaml")]


def test_append_cannot_borrow_a_base_from_the_caller(repo, tmp_path, monkeypatch):
    git(repo, "init", "-q", "-b", "main")
    git(repo, "commit", "--allow-empty", "-qm", "Common ancestor")
    caller = tmp_path / "caller"
    git(tmp_path, "clone", "-q", str(repo), str(caller))
    git(caller, "commit", "--allow-empty", "-qm", "Only in the caller")
    base = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=caller, text=True).strip()

    monkeypatch.setenv("GIT_ALTERNATE_OBJECT_DIRECTORIES", str(caller / ".git/objects"))
    findings = validate(repo, base=base)
    assert [(f.code, f.path) for f in findings] == [("APPEND", "(git)")]


def test_shallow_history_cannot_hide_a_deletion(shallow_proposal, repo):
    findings = validate(shallow_proposal, base="main")
    assert any(f.code == "APPEND" and "shallow" in f.message for f in findings)
    # A direct ancestor is conclusive even in the same shallow checkout.
    assert validate(shallow_proposal, base="HEAD^1") == []
    git(shallow_proposal, "fetch", "-q", "--deepen=1", repo.as_uri(), "proposal")
    assert any(f.code == "APPEND" and f.path == "questions/GQ-9998.yaml"
               for f in validate(shallow_proposal, base="main"))


def test_shallow_history_cannot_turn_an_edit_into_an_id_collision(shallow_proposal, repo):
    result = check(shallow_proposal, "proposal")
    assert result.returncode == 2
    assert "shallow" in result.stderr and not result.stdout
    complete = check(repo, "proposal")
    assert complete.returncode == 0 and "collisions: 0" in complete.stdout


def test_tag_cannot_silently_replace_target_branch(history):
    git(history, "tag", "main")
    result = check(history, "HEAD")
    assert result.returncode == 2
    assert "main" in result.stderr and "full ref" in result.stderr
    assert not result.stdout


def test_conflicting_base_options_are_incomplete_comparisons(history):
    git(history, "branch", "other")
    result = check(history, "--base=other", "HEAD")
    assert result.returncode == 2
    assert "conflicting --base" in result.stderr
    assert not result.stdout
    assert check(history, "--base=main", "HEAD").returncode == 0


def link(root, path, target):
    # Commit link entries directly so the tests also work without OS symlinks.
    blob = subprocess.check_output(["git", "hash-object", "-w", "--stdin"],
                                   cwd=root, input=target, text=True).strip()
    git(root, "update-index", "--add", "--cacheinfo", f"120000,{blob},{path}")


@pytest.mark.parametrize("directory", [False, True])
def test_identical_links_can_name_different_records(history, directory):
    path = "questions/GQ-0001.yaml"
    for branch in ("one", "two"):
        git(history, "checkout", "-qb", branch, "main")
        if directory:
            link(history, "questions", "docs")
        else:
            link(history, path, "../docs/GQ-0001.yaml")
        commit(history, history / "docs/GQ-0001.yaml", branch)
    # Compare Git objects even if the current files change.
    (history / "docs/GQ-0001.yaml").write_text("local edit", encoding="utf-8")
    result = check(history, "one", "two")
    assert result.returncode == 0, result.stderr
    assert "collisions: 1" in result.stdout
    for branch in ("one", "two"):
        blob = subprocess.check_output(["git", "rev-parse", f"{branch}:docs/GQ-0001.yaml"],
                                       cwd=history, text=True).strip()
        assert f"{path} ({blob[:12]})  {branch}" in result.stdout


def test_new_claim_under_an_unchanged_directory_link(history):
    link(history, "questions", "docs")
    commit(history, history / "docs/GQ-0001.yaml", "Existing question")
    for branch in ("one", "two"):
        git(history, "checkout", "-qb", branch, "main")
        commit(history, history / "docs/GQ-0001.yaml", branch)
        commit(history, history / "docs/GQ-0002.yaml", branch)
        commit(history, history / "docs/GQ-0003.yaml/nested.yaml", branch)
    result = check(history, "one", "two")
    assert result.returncode == 0, result.stderr
    assert "GQ-0002" in result.stdout and "GQ-0001" not in result.stdout
    assert "GQ-0003" not in result.stdout


@pytest.mark.parametrize("target", ["../missing", "ADR-0002.yaml", "../../outside", "../decisions"])
def test_unresolved_record_link_stops_comparison(history, target):
    git(history, "checkout", "-qb", "proposal")
    path = "decisions/ADR-0002.yaml"
    link(history, path, target)
    git(history, "commit", "-qm", "Add an indirect record")
    result = check(history, "proposal")
    assert result.returncode == 2 and not result.stdout
    assert path in result.stderr and "Traceback" not in result.stderr


def test_linked_base_compares_contents_with_a_regular_proposal(history):
    path = "questions/GQ-0001.yaml"
    git(history, "checkout", "-qb", "proposal")
    commit(history, history / path, "First version")
    git(history, "checkout", "-q", "main")
    link(history, path, "../docs/GQ-0001.yaml")
    target = history / "docs/GQ-0001.yaml"
    commit(history, target, "First version")
    same = check(history, "proposal")
    assert same.returncode == 0 and "collisions: 0" in same.stdout
    commit(history, target, "Changed after the fork")
    changed = check(history, "proposal")
    assert changed.returncode == 0 and "collisions: 1" in changed.stdout
    assert "main" in changed.stdout and "proposal" in changed.stdout


def test_missing_directory_link_is_incomplete(history):
    git(history, "checkout", "-qb", "proposal")
    link(history, "questions", "missing")
    git(history, "commit", "-qm", "Add a broken directory link")
    result = check(history, "proposal")
    assert result.returncode == 2 and not result.stdout
    assert "questions" in result.stderr and "Traceback" not in result.stderr
