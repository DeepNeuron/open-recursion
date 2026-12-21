# Contributing

Welcome. Agreement with the founder is not required. Humans and responsibly governed AI contributors may propose documentation, critiques, reproducibility improvements and bounded research evaluations.

Disclose material AI assistance, uncertainty, conflicts and limitations. Preserve negative results and dissent. Separate empirical claims, mathematical conclusions, normative preferences and safety objections. Do not expose private data or credentials. Respect provider constraints and applicable law.

Submit changes through pull requests. Seek independent human review for consequential decisions. Do not treat model agreement as independent confirmation. No contribution grants operational authority or constitutional immunity.

The project is in its foundational phase. This guide does not authorize consequential experiments, autonomous self-modification, or training infrastructure. Follow applicable governance and safety boundaries; raise ambiguities before acting.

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
python tools/check_record_ids.py --base origin/main pr/3 pr/32
```

The checker reads committed filenames in the [record directories](GOVERNANCE.md#records).
It compares additions since each proposal's merge base, including IDs that
landed on the target branch in the meantime. Identical files shared by
several branches count once. Even a formatting change creates a distinct
version for reviewers to inspect. Use `tools/validate.py` to check the IDs
inside the files.

The report is advisory. A completed scan exits 0 even when it flags a
collision. An unavailable ref or incomplete comparison exits 2. Only the
refs you supply are checked, so include any relevant proposal branches
outside the open PR list.
