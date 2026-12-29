# Contributing

Welcome. Agreement with the founder is not required. Humans and responsibly governed AI contributors may propose documentation, critiques, reproducibility improvements and bounded research evaluations.

Disclose material AI assistance, uncertainty, conflicts and limitations. Preserve negative results and dissent. Separate empirical claims, mathematical conclusions, normative preferences and safety objections. Do not expose private data or credentials. Respect provider constraints and applicable law.

Submit changes through pull requests. Seek independent human review for consequential decisions. Do not treat model agreement as independent confirmation. No contribution grants operational authority or constitutional immunity.

The project is in its foundational phase. This guide does not authorize consequential experiments, autonomous self-modification, or training infrastructure. Follow applicable governance and safety boundaries; raise ambiguities before acting.

For an example and an optional PR note, see [Reviewing a change made with AI](docs/human-ai-review.md). It covers personal review, automated checks, unresolved questions and authority to act.

## Use the recorded directory names

Match the [record directories](GOVERNANCE.md#records) exactly. For example,
Git treats `Verifications/VER-0001.yaml` and `verifications/VER-0001.yaml`
as different paths even when your filesystem opens either spelling.
The validator lists the checkout root and reports a `SCHEMA` finding for
case variants of record directory names. It reads only the expected spelling.
A partial checkout can omit a record directory entirely.

Keep records directly in their designated directory. The optional
`README.md` must be a regular file or a link to one. If it is a directory,
the validator reports that path and skips its contents.

The validator quotes paths that contain line breaks or other nonprinting
characters. If the output encoding cannot preserve a path or message, the
validator prints it with ASCII escapes so the remaining findings and total
are still visible. The Python API keeps the original path and message.

The validator also checks the spelling of `governance/authority.yaml` and
the required documents `AGENTS.md`, `CONSTITUTION.md`, `GOVERNANCE.md` and
`GOVERNANCE_LIMITATIONS.md`. It needs permission to list `governance/` to
confirm the authority filename. If both `authority.yaml` and `Authority.yaml`
appear in that directory, it reports the conflict and still checks
`authority.yaml`. The same rule applies to the directory name and the
four documents. The validator can only see entries present in the checkout.

## Check proposed record IDs

Concurrent proposals can each add a different record with the same ID.
From a checkout with `tools/requirements.txt` installed, compare the local
Git refs you want to review. For example, with `origin` pointing to this
repository, fetch two proposal heads and the target branch first.

```sh
git fetch origin main refs/pull/3/head:refs/remotes/pr/3 refs/pull/32/head:refs/remotes/pr/32
python tools/check_record_ids.py --base refs/remotes/origin/main refs/remotes/pr/3 refs/remotes/pr/32
```

Short names also work when unambiguous. If a local branch and a fetched
PR are both named `pr/3`, specify `refs/remotes/pr/3` for the fetched
proposal or `refs/heads/pr/3` for the local branch. You can also use a
commit ID. The checker exits 2 without a report if Git warns about an
ambiguous ref or if repeated `--base` values differ.

Use the same target for the validator with
`python tools/validate.py --base refs/remotes/origin/main`.
Both tools need a unique merge base. The validator reports an `APPEND`
finding if it cannot establish which commits to compare.

A shallow fetch can hide a more recent merge base even when Git returns
one answer. Both checks stop if a branch's history is cut short before it
reaches the common ancestor. Fetch more history for the compared branches
and retry. A cutoff at the common ancestor or earlier is fine, as is a
comparison where one commit is a known ancestor of the other.

Both checks use the exact record directory names even when a wrapper sets
Git's global pathspec environment variables. The advisory checker works
from subdirectories and counts a rename destination as a new path.

The comparisons ignore local [Git replacements](https://git-scm.com/docs/git-replace)
and legacy grafts (`.git/info/grafts` or `GIT_GRAFT_FILE`). They leave
both in place. To inspect the same history in a POSIX shell, use
`GIT_GRAFT_FILE='' git --no-replace-objects diff refs/remotes/origin/main...HEAD`.

For an append-only check, point `--root` at the top of the Git checkout
whose records you want to validate. The validator uses that checkout's
object store and shallow history. It ignores inherited `GIT_DIR`,
`GIT_WORK_TREE`, `GIT_COMMON_DIR`, `GIT_OBJECT_DIRECTORY`,
`GIT_ALTERNATE_OBJECT_DIRECTORIES` and `GIT_SHALLOW_FILE`. If the base
exists only in the caller's object store, fetch it into the checkout first.
Alternates configured in the checkout itself still work.

If an append-only directory is a symbolic link at the merge base, the
validator also compares the record filenames under that link in both
commits. Removing a question from the destination or pointing the link
at a directory without it reports the missing `questions/` path. This
history check needs Git support for `cat-file --follow-symlinks -z`.
An unresolved directory link makes the comparison incomplete.

For an extracted archive, omit `--base` to check the records alone. An
enclosing repository cannot establish the archive's history.

The checker reads committed filenames in the [record directories](GOVERNANCE.md#records).
It compares additions since each proposal's merge base, including IDs that
landed on the target branch in the meantime. Identical files shared by
several branches count once. Even a formatting change creates a distinct
version for reviewers to inspect. Use `tools/validate.py` to check the IDs
inside the files.

The report quotes names with control characters or undecodable bytes.
For example, a newline in a proposed ID appears as `\n`
so each version stays on one line. If the output encoding would replace
or change a character, the checker quotes the affected name with ASCII
escapes. For example, an ASCII report shows `review/例` as
`'review/\u4f8b'`. Comparisons use the original names.

A symbolic link stores a path in Git. Two branches can store the same
link at `questions/GQ-0001.yaml` and commit different questions at its
destination. The checker asks Git to resolve the link inside each commit
and compares the destination blobs. A linked directory gets the same
treatment, including additions under an unchanged link. The report uses
the record path and the destination blob ID.

The checker does not follow links on disk. A link needed for comparison
that leaves the commit, loops or has no usable target makes the scan
incomplete. Use a Git version supporting `git cat-file --follow-symlinks -z`
for linked records. The comparison covers committed content only.

The report is advisory. A completed scan exits 0 even when it flags a
collision. An unavailable ref or incomplete comparison exits 2. Only the
refs you supply are checked, so include any relevant proposal branches
outside the open PR list.
