#!/usr/bin/env python3
"""Validate the Open Recursion governance records.

Checks structure and cross-references. It cannot check that a statement is
true, complete, or written by its stated author. See GOVERNANCE.md for the
rule table and GOVERNANCE_LIMITATIONS.md for what is out of reach.

Empty or conflicting argument values are usage errors (exit status 2).

Usage:
    python tools/validate.py [--root PATH] [--base GIT_REF]
    python tools/validate.py --digest RECORD.yaml
    python tools/validate.py [--root PATH] --replay CASE

Validation exits 1 for any violation. Replay exits 0 when its diagnostic
checks pass, even if the input corpus has unrelated violations.
"""
from __future__ import annotations

import argparse
import errno
import hashlib
import json
import math
import os
import shutil
import subprocess
import sys
import tempfile
from collections.abc import Hashable
from dataclasses import dataclass, field
from os import environ
from pathlib import Path
from stat import S_ISREG

import yaml
from jsonschema import Draft202012Validator
from jsonschema.exceptions import SchemaError, UnknownType, ValidationError
from referencing import Registry
from referencing.exceptions import Unresolvable

RECORD_DIRS = {
    "participants": "participant",
    "objections": "objection",
    "constraints": "constraint_disclosure",
    "hypotheses": "hypothesis",
    "prereg": "prereg",
    "results": "result",
    "verifications": "verification",
    "authorizations": "authorization",
    "boundaries": "boundary",
    "decisions": "decision",
    "questions": "governance_question",
}
NUMBERED_RECORD_PREFIXES = {"OBJ", "CD", "H", "PRE", "RES", "VER", "AUTH", "B", "ADR", "GQ"}
APPEND_ONLY = [
    "objections", "constraints", "hypotheses", "prereg", "results",
    "verifications", "authorizations", "boundaries", "decisions", "questions",
]
DOC_CLASSES = {
    "constitutional-principle", "scientific-hypothesis",
    "operational-permission", "safety-boundary", "normative-aspiration",
    "descriptive",
}
CLASSED_DOCS = {
    "CONSTITUTION.md": "constitutional-principle",
    "GOVERNANCE.md": "operational-permission",
    "GOVERNANCE_LIMITATIONS.md": "descriptive",
    "AGENTS.md": "operational-permission",
}
HUMAN_ONLY = {"merge", "amend_governance", "authorize_consequential", "resolve_objections"}
CONFIRMING_INDEPENDENCE = {"human-external", "external-institution"}
INDEPENDENCE_KIND = {
    "human-affiliated": "human",
    "human-external": "human",
    "external-institution": "institution",
    "same-provider": "model",
    "cross-provider-model": "model",
}


DIGEST_EXCLUDED = ("status",)


def record_digest(data: dict, *, check_input: bool = False) -> str:
    """SHA-256 of a record's content, ignoring its top-level status.

    A verification may pin the version of the record it checked by quoting
    this digest as target_sha256. The digest is taken over the parsed record,
    so reformatting the YAML does not change it. The top-level status is left
    out so that updating a result's status after verification does not
    unpin the verification that justified the update. Set check_input for
    raw YAML that has not passed the record schema checks.
    """
    body = {key: value for key, value in data.items() if key not in DIGEST_EXCLUDED}
    text = json.dumps(body, sort_keys=True, separators=(",", ":"), ensure_ascii=False,
                      allow_nan=not check_input)
    # --digest reads unvalidated YAML. JSON can silently stringify mapping
    # keys and turn tagged pairs into arrays, giving distinct inputs one pin.
    if check_input and json.loads(text) != body:
        raise ValueError("use string keys and values representable in JSON without conversion")
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


class _Loader(yaml.SafeLoader):
    """Leave dates as strings and reject ambiguous mappings before merging defaults."""

    def scan_flow_scalar_non_spaces(self, double, start_mark):
        # PyYAML converts eight-digit escapes with chr() before composition.
        try:
            return super().scan_flow_scalar_non_spaces(double, start_mark)
        except (ValueError, OverflowError) as exc:
            if not double or isinstance(exc, UnicodeError):
                raise  # Preserve stream decoding errors for read_error().
            raise yaml.scanner.ScannerError(
                "while scanning a double-quoted scalar", start_mark,
                "Unicode escape outside the range U+0000 to U+10FFFF", self.get_mark(),
            ) from exc

    def compose_scalar_node(self, anchor):
        node = super().compose_scalar_node(anchor)
        if node.style == '"' and not node.value.isascii():
            # PyYAML leaves JSON surrogate pairs as two code units. Decode
            # them before duplicate-key checks and UTF-8 record hashing.
            try:
                node.value = node.value.encode("utf-16-le", "surrogatepass").decode("utf-16-le")
            except UnicodeDecodeError as exc:
                raise yaml.constructor.ConstructorError(
                    None, None, "unpaired Unicode surrogate", node.start_mark
                ) from exc
        return node

    def compose_mapping_node(self, anchor):
        node = super().compose_mapping_node(anchor)
        # Check each source mapping once, before SafeLoader expands << aliases.
        # An explicit override of an inherited default is still a single local key.
        first = {}
        for key, _ in node.value:
            # SafeLoader can construct a scalar from a tagged mapping such
            # as !!str {=: outcome}. Compare the actual keys, not node types.
            if key.tag == "tag:yaml.org,2002:merge":
                if not isinstance(key, yaml.ScalarNode):
                    continue  # SafeLoader expands the merge without constructing a key.
                name = (key.tag, key.value)  # Distinct from a quoted "<<" field.
            elif key.tag == "tag:yaml.org,2002:value":
                name = self.construct_scalar(key)  # SafeLoader retags this as a string.
            else:
                name = self.construct_object(key)
                if not isinstance(name, Hashable):
                    continue  # Let SafeLoader report the invalid key.
            if name in first:
                label = key.value if isinstance(key, yaml.ScalarNode) else name
                raise yaml.constructor.ConstructorError(
                    "first occurrence", first[name], f"duplicate key {label!r}", key.start_mark
                )
            first[name] = key.start_mark
        return node

    def construct_scalar(self, node):
        # SafeLoader follows the = field in a tagged mapping such as
        # !!str {=: outcome}. Walk that chain without recursing on aliases.
        seen = set()
        while isinstance(node, yaml.MappingNode):
            if node in seen:
                raise yaml.constructor.ConstructorError(
                    None, None, "cyclic YAML scalar", node.start_mark
                )
            seen.add(node)
            for key, value in node.value:
                if key.tag == "tag:yaml.org,2002:value":
                    node = value
                    break
            else:
                break  # Let SafeLoader report a mapping without a value key.
        return super().construct_scalar(node)

    def flatten_mapping(self, node, ancestors=()):
        # PyYAML versions disagree on precedence, including when one
        # source inherits from another. Resolve << before constructing values.
        if node in ancestors:
            raise yaml.constructor.ConstructorError(None, None, "cyclic YAML merge", node.start_mark)

        local = []
        inherited = {}
        for key, value in node.value:
            if key.tag != "tag:yaml.org,2002:merge":
                local.append((key, value))
                continue
            if not isinstance(key, yaml.ScalarNode) or key.value != "<<":
                raise yaml.constructor.ConstructorError(None, None, "expected << as merge key", key.start_mark)
            sources = value.value if isinstance(value, yaml.SequenceNode) else [value]
            for source in sources:
                if not isinstance(source, yaml.MappingNode):
                    raise yaml.constructor.ConstructorError(
                        None, None, "expected a mapping as merge source", source.start_mark
                    )
                self.flatten_mapping(source, ancestors + (node,))
                # Visit highest precedence first. Keep a shared pair of
                # nodes once, even if several aliases lead to it.
                for pair in reversed(source.value):
                    inherited[pair] = None

        # SafeLoader assigns in order, so local fields must come last.
        node.value = list(reversed(inherited)) + local
        super().flatten_mapping(node)

    def get_single_data(self):
        # Both file reads and document front matter use this loader. Keep
        # a parser limit local to the input, like other YAML errors.
        try:
            return super().get_single_data()
        except RecursionError as exc:
            raise yaml.constructor.ConstructorError(
                None, None, "YAML nesting exceeds the loader's recursion limit", self.get_mark()
            ) from exc


_Loader.yaml_implicit_resolvers = {
    key: [(tag, rx) for tag, rx in resolvers if tag != "tag:yaml.org,2002:timestamp"]
    for key, resolvers in yaml.SafeLoader.yaml_implicit_resolvers.items()
}


def _register_scalar(kind, errors):
    # PyYAML's built-in scalar constructors can raise plain Python exceptions
    # on invalid values, including inferred tags. Keep them local to the file.
    tag = f"tag:yaml.org,2002:{kind}"
    constructor = yaml.SafeLoader.yaml_constructors[tag]

    def construct(loader, node):
        try:
            value = constructor(loader, node)
            # Python can parse binary, octal and hex integers that it cannot
            # print in a schema diagnostic or serialize in a JSON digest.
            if (kind == "int" and hasattr(sys, "get_int_max_str_digits")
                    and sys.get_int_max_str_digits()):
                str(value)
            return value
        except errors as exc:
            raise yaml.constructor.ConstructorError(
                None, None, f"invalid !!{kind} value", node.start_mark
            ) from exc

    _Loader.add_constructor(tag, construct)


_register_scalar("bool", KeyError)
_register_scalar("int", (ValueError, IndexError))
_register_scalar("float", (ValueError, IndexError, OverflowError))
_register_scalar("timestamp", (ValueError, AttributeError, TypeError))


def load_yaml(path: Path):
    # A named pipe can block before the parser sees any bytes. Preserve
    # stat errors so callers can distinguish missing and unreadable paths.
    if not S_ISREG(path.stat().st_mode):
        raise OSError(errno.EINVAL, "expected a regular file", str(path))
    with path.open(encoding="utf-8") as fh:
        return yaml.load(fh, Loader=_Loader)


@dataclass
class TargetPins:
    """Compare pins against one unchanged target during a single scan."""

    kind: str
    record: dict
    digest: str | None = None
    original_digest: str | None = None

    def status(self, pin: str | None) -> str:
        if pin is None:
            return "unpinned"
        if self.digest is None:
            self.digest = record_digest(self.record)
        if pin == self.digest:
            return "matches"
        if self.kind == "result" and self.record["status"] == "retracted":
            if self.original_digest is None:
                original = {k: v for k, v in self.record.items() if k != "retraction_reason"}
                self.original_digest = record_digest(original)
            if pin == self.original_digest:
                return "historical"
        return "stale"


def pin_status(kind: str, record: dict, pin: str | None, *, digest: str | None = None) -> str:
    """Classify a verification against a schema-valid target, without awarding credit."""
    return TargetPins(kind, record, digest).status(pin)


@dataclass(frozen=True)
class Finding:
    code: str
    path: str
    message: str

    def render(self, encoding: str | None = None) -> str:
        """Keep paths on one line and avoid losing findings to output encoding."""
        def representable(text):
            if not encoding or text.isascii():
                return True
            try:
                # Some codecs accept a character but map it to a different one.
                return text.encode(encoding).decode(encoding) == text
            except UnicodeError:
                return False

        path = self.path
        if not representable(path):
            path = ascii(path)
        elif not path.isprintable():
            path = repr(path)
        message = self.message if representable(self.message) else ascii(self.message)
        return f"[{self.code}] {path}: {message}"

    def __str__(self) -> str:
        return self.render()


class SchemaInputError(ValueError):
    """A schema could not be used to check records."""


def check_result_strings(result, path, *fields):
    """A snapshot schema may accept a different layout. Check only the fields in use."""
    for field in fields:
        if not isinstance(result, dict) or not isinstance(result.get(field), str):
            raise SchemaInputError(f"{path}: expected a string result {field}")


def check_prereg_links(plan, path):
    """A snapshot schema may admit a plan the reference and risk checks cannot interpret."""
    risk = plan.get("risk_class")
    if risk not in ("routine", "consequential"):
        raise SchemaInputError(f"{path}: expected routine or consequential for risk_class")
    # REF accepts an absent optional link. Never treat a required link as optional.
    fields = ["hypothesis"]
    if risk == "consequential" or "authorization" in plan:
        fields.append("authorization")
    for field in fields:
        link = plan.get(field)
        if not isinstance(link, str) or not link.strip():
            raise SchemaInputError(f"{path}: expected a nonempty string for prereg {field}")


def check_artifact_manifest(result, path):
    """A snapshot schema may accept a manifest these tools cannot interpret."""
    reproduction = result.get("reproduction")
    artifacts = reproduction.get("artifacts") if isinstance(reproduction, dict) else None
    if not isinstance(artifacts, list):
        raise SchemaInputError(f"{path}: expected a list at reproduction.artifacts")
    for index, item in enumerate(artifacts):
        if (not isinstance(item, dict) or not isinstance(item.get("path"), str)
                or not isinstance(item.get("sha256"), str)):
            raise SchemaInputError(f"{path}: expected string path and sha256 fields "
                                   f"at reproduction.artifacts[{index}]")


def _structure_error(document) -> ValidationError | None:
    """Check for cyclic YAML aliases and non-string keys before JSON Schema runs."""
    pending = [(document, ())]
    active = set()
    finished = set()
    while pending:
        value, path = pending.pop()
        identity = id(value)
        if path is None:
            active.remove(identity)
            finished.add(identity)
            continue
        if not isinstance(value, (list, dict)) or identity in finished:
            continue
        # Only a reference to an ancestor makes a cycle. A sibling may
        # reuse a container after its children have been checked.
        if identity in active:
            return ValidationError("cyclic YAML alias", path=path)
        active.add(identity)
        pending.append((value, None))  # Leave this container after its children.
        mapping = isinstance(value, dict)
        items = value.items() if mapping else enumerate(value)
        for key, child in items:
            if mapping and not isinstance(key, str):
                return ValidationError(
                    f"expected a string key, got {key!r}. Quote the key in YAML.", path=path,
                )
            if isinstance(child, (dict, list)):
                pending.append((child, (*path, key)))
    return None


class SchemaSet(dict):
    """Compiled validators keyed by record kind."""

    def first_error(self, kind, record) -> ValidationError | None:
        """Finish the check even when a report needs only the first finding."""
        # A later property can expose a broken schema reference. Stopping at
        # the first record error would make the report depend on field order.
        first = None
        for error in self.iter_errors(kind, record):
            if first is None:
                first = error
        return first

    def iter_errors(self, kind, record):
        import re

        # Only require a schema when a tool actually needs it. References
        # can fail here even after check_schema accepted the document.
        path = f"schemas/{kind}.schema.yaml"
        schema = self.get(kind)
        if schema is None:
            raise SchemaInputError(f"missing {path}")
        error = _structure_error(record)
        if error is not None:
            yield error
            return
        try:
            yield from schema.iter_errors(record)
        except Unresolvable as exc:
            # For a missing anchor, ref is just the URI before the fragment.
            ref = f"{exc.ref}#{exc.anchor}" if hasattr(exc, "anchor") else exc.ref
            raise SchemaInputError(f"{path}: cannot resolve {ref!r}") from exc
        except RecursionError as exc:
            raise SchemaInputError(
                f"{path}: recursion limit during evaluation, check for circular references"
            ) from exc
        except UnknownType as exc:
            # The full exception also prints the record being checked.
            raise SchemaInputError(f"{path}: unknown type {exc.type!r} in schema") from exc
        except (AttributeError, TypeError, ValueError, re.error, OverflowError, ZeroDivisionError) as exc:
            # A reference can reach data outside the meta-schema's checks,
            # such as a list, an invalid pattern or a zero divisor.
            raise SchemaInputError(
                f"{path}: cannot evaluate schema (check reference targets): {exc}"
            ) from exc


def _schema_document(path: Path) -> dict:
    # Opening a named pipe can wait indefinitely. Preserve stat errors for
    # missing or inaccessible files instead of treating them as bad YAML.
    if not S_ISREG(path.stat().st_mode):
        raise SchemaInputError(f"{path}: expected a regular file")
    try:
        schema = load_yaml(path)
    except (UnicodeDecodeError, yaml.YAMLError) as exc:
        raise SchemaInputError(f"{path}: invalid YAML: {exc}") from exc
    if not isinstance(schema, dict):
        raise SchemaInputError(f"{path}: expected a schema mapping")
    error = _structure_error(schema)
    if error is not None:
        raise SchemaInputError(f"{path}: {error.json_path}: {error.message}")
    if not isinstance(schema.get("$defs", {}), dict):
        raise SchemaInputError(f"{path}: expected a mapping for $defs")
    return schema


def load_schemas(root: Path, *, findings: list[Finding] | None = None) -> SchemaSet:
    """Require exact schema paths. Only validation can retain a listing error as a finding."""
    schema_dir = root / "schemas"
    try:
        names = sorted(p.name for p in root.iterdir() if p.name.casefold() == "schemas")
        if "schemas" not in names:
            raise SchemaInputError(f"missing {schema_dir}")
        if len(names) > 1:
            raise SchemaInputError(f"ambiguous schema directory in {root}: {', '.join(names)}")
    except PermissionError as exc:
        # A searchable directory need not be listable. Validation can still
        # diagnose accessible records, but cannot certify this spelling.
        if findings is None:
            raise
        findings.append(Finding("SCHEMA", "schemas", f"cannot verify directory name: {exc}"))

    # Check the listing before opening any schema. A checkout on a
    # case-insensitive disk may collapse two different schema documents.
    paths = sorted(schema_dir.iterdir(), key=lambda p: p.name)
    spellings = {}
    for path in paths:
        key = path.name.casefold()
        if key.endswith(".schema.yaml"):
            spellings.setdefault(key, []).append(path.name)
    for variants in spellings.values():
        if len(variants) > 1:
            raise SchemaInputError(f"ambiguous schema in {schema_dir}: {', '.join(variants)}")

    common_path = schema_dir / "common.schema.yaml"
    # Like the per-record schemas, require the exact spelling on disk even
    # if the filesystem accepts other capitalizations when opening a path.
    if not any(path.name == common_path.name for path in paths):
        raise SchemaInputError(f"missing {common_path}")
    common = _schema_document(common_path)
    if "$defs" not in common:
        raise SchemaInputError(f"{common_path}: missing $defs")
    schemas = SchemaSet()
    for path in paths:
        if not path.name.endswith(".schema.yaml"):
            continue
        name = path.name[: -len(".schema.yaml")]
        if name == "common":
            continue
        schema = _schema_document(path)
        schema["$defs"] = {**common["$defs"], **schema.get("$defs", {})}
        try:
            Draft202012Validator.check_schema(schema)
        except SchemaError as exc:
            raise SchemaInputError(f"{path}: {exc.message}") from exc
        except OverflowError as exc:
            # Compiling a pattern with an oversized repeat count can overflow.
            raise SchemaInputError(f"{path}: cannot check schema: {exc}") from exc
        except RecursionError as exc:
            raise SchemaInputError(f"{path}: recursion limit checking schema") from exc
        # An explicit registry keeps local references and bundled specifications
        # available without letting jsonschema fetch missing documents.
        schemas[name] = Draft202012Validator(
            schema, registry=Registry(), format_checker=Draft202012Validator.FORMAT_CHECKER
        )
    return schemas


def is_numbered_record_id(ref: str) -> bool:
    """Recognize a bare ID from the governance record table in a free-text field."""
    prefix, _, number = ref.partition("-")
    return (prefix in NUMBERED_RECORD_PREFIXES and len(number) == 4
            and number.isascii() and number.isdigit())


def read_error(exc: OSError | UnicodeDecodeError) -> str:
    if isinstance(exc, UnicodeDecodeError):
        return "invalid UTF-8"
    return f"cannot read file: {exc.strerror or type(exc).__name__}"


def git_output(*args, root=None, resolving=None, stdin=None):
    # --no-replace-objects still honors legacy grafts. An empty path
    # bypasses both .git/info/grafts and any inherited GIT_GRAFT_FILE.
    env = {**environ, "LC_ALL": "C", "GIT_GRAFT_FILE": ""}
    # Both callers supply fixed, case-sensitive record directories. Global
    # pathspec modes can widen a diff or make ls-tree reject these names.
    for key in ("GIT_LITERAL_PATHSPECS", "GIT_GLOB_PATHSPECS", "GIT_NOGLOB_PATHSPECS", "GIT_ICASE_PATHSPECS"):
        env.pop(key, None)
    if root is not None:
        # A hook or wrapper may have exported its own repository. Changing
        # cwd alone does not make Git use the checkout whose records we read.
        for key in (
            "GIT_DIR", "GIT_WORK_TREE", "GIT_COMMON_DIR", "GIT_OBJECT_DIRECTORY",
            "GIT_ALTERNATE_OBJECT_DIRECTORIES", "GIT_SHALLOW_FILE",
        ):
            env.pop(key, None)
    # A local replacement can change a commit's tree or parents even when
    # the caller supplies the full commit ID.
    result = subprocess.run(["git", "--no-replace-objects", *args], cwd=root, capture_output=True, env=env,
                            input=stdin)
    if result.returncode:
        detail = result.stderr.decode(errors="replace").strip()
        raise ValueError(f"git {' '.join(args)}: {detail or 'comparison failed'}")
    # rev-parse can exit 0 and choose one of several refs. Keep unrelated
    # stderr (for example GIT_TRACE) separate from this C-locale warning.
    if resolving is not None and b"warning: refname " in result.stderr:
        raise ValueError(f"ambiguous ref {resolving!r}, use a full ref name or commit ID")
    return result.stdout.decode(errors="surrogateescape")


def display_git_path(path):
    """Keep a Git name on one line, escaping control characters and undecodable bytes."""
    return path if path.isprintable() else repr(path)


def resolve_commit(ref, *, root=None):
    return git_output("-c", "core.warnAmbiguousRefs=true", "rev-parse", "--verify",
                      "--end-of-options", f"{ref}^{{commit}}", root=root, resolving=ref).strip()


def unique_merge_base(left, right, *, root=None):
    ancestors = git_output("merge-base", "--all", left, right, root=root).splitlines()
    if len(ancestors) != 1:
        raise ValueError(f"{left} and {right} have multiple merge bases")
    ancestor = ancestors[0]
    if ancestor not in (left, right):
        # A shallow boundary on just one side can hide a better merge
        # base. Ignore cuts at or behind the common ancestor. Real roots
        # (e.g. a merged unrelated project) have no stored parent.
        roots = git_output("rev-list", "--max-parents=0", left, right, f"^{ancestor}", root=root)
        for commit in roots.splitlines():
            header = git_output("cat-file", "commit", commit, root=root).partition("\n\n")[0]
            if "\nparent " in header:
                raise ValueError("shallow history may hide a merge base; fetch more history and retry")
    return ancestor


def resolve_link(commit, path, kind, *, root=None):
    """Resolve against Git's tree only. Never open the working tree or an external path."""
    query = f"{commit}:{path}\0".encode(errors="surrogateescape")
    answer = git_output("cat-file", "--batch-check", "--follow-symlinks", "-z", stdin=query, root=root)
    fields = answer.split()
    # Git can exit successfully and describe a dangling, external or
    # cyclic link in place of the requested object.
    if len(fields) != 3 or fields[1] != kind or len(fields[0]) != len(commit):
        raise ValueError(f"cannot resolve {commit[:12]}:{str(path)!r} to a committed {kind}")
    return fields[0]


def tree_entries(tree):
    # Git uses slash-separated names on every platform.
    from pathlib import PurePosixPath

    for entry in tree.split("\0"):
        if entry:
            metadata, name = entry.split("\t", 1)
            mode, _, oid = metadata.split()
            yield PurePosixPath(name), mode, oid


def missing_linked_records(ancestor, tip, removed_dirs, *, root):
    """Git diffs see the directory link itself, but not records under it."""
    def names(tree):
        listing = git_output("ls-tree", "--full-tree", "-z", tree, root=root)
        return {name for name, mode, _ in tree_entries(listing)
                if mode != "040000" and name.suffix == ".yaml"}

    listing = git_output("ls-tree", "--full-tree", "-z", ancestor, "--", *APPEND_ONLY, root=root)
    for path, mode, _ in tree_entries(listing):
        if mode != "120000" or str(path) in removed_dirs:
            continue
        before = resolve_link(ancestor, path, "tree", root=root)
        after = resolve_link(tip, path, "tree", root=root)
        if before != after:
            for name in sorted(names(before) - names(after)):
                yield str(path / name)


def front_matter(path: Path):
    text = path.read_text(encoding="utf-8")
    if not text.startswith("---\n"):
        return None
    # Check the first line too. An empty header must not borrow a class
    # from the body. A YAML key like "---draft" is not a closing marker.
    header = []
    for line in text[4:].split("\n"):
        if line == "---":
            break
        if line.startswith(("--- ", "---\t")):
            tail = line[3:].lstrip(" \t")
            if not tail or tail.startswith("#"):
                break
        header.append(line)
    else:
        return None
    try:
        data = yaml.load("\n".join(header), Loader=_Loader)
    except yaml.YAMLError:
        return None
    return data if isinstance(data, dict) else None


def _check_artifacts(add, data, rel):
    """The ARTIFACT rule: within one result, one artifact path must not
    carry two different SHA-256 digests."""
    artifacts = data["reproduction"]["artifacts"]
    first_index_by_path = {}
    for index, artifact in enumerate(artifacts):
        path = artifact["path"]
        first = first_index_by_path.setdefault(path, index)
        if artifact["sha256"] != artifacts[first]["sha256"]:
            add("ARTIFACT", rel, f"reproduction.artifacts[{index}] and [{first}] "
                                 f"give different SHA-256 digests for {path!r}")


def validate(root, base: str | None = None) -> list[Finding]:
    """Return all violations of the binding rules."""
    return _validate(root, base, before_pr20=False)


def _validate(root, base, *, before_pr20: bool) -> list[Finding]:
    root = Path(root)
    out: list[Finding] = []

    def add(code, path, message):
        out.append(Finding(code, str(path), message))

    schemas = load_schemas(root, findings=out)
    records: dict[str, tuple[str, dict, str]] = {}  # id -> (kind, data, relpath)

    def directory_names(directory):
        try:
            return {path.name for path in (root / directory).iterdir()}
        except OSError as exc:
            add("SCHEMA", directory, f"cannot list directory: {exc.strerror or type(exc).__name__}")
            return None  # Still check accessible files for other diagnostics.

    def listed(code, rel, names):
        if names is None:
            return True  # No listing available. Still try the path for diagnostics.
        path = Path(rel)
        if path.name not in names:
            return False
        # A case-sensitive checkout can hold both files. Flag the ambiguity
        # and continue checking the file with the required spelling.
        for name in sorted(names):
            if name != path.name and name.casefold() == path.name.casefold():
                add(code, path.with_name(name).as_posix(), f"conflicts with required path {rel!r}")
        return True

    def check_regular_file(code, rel, missing_message, *, names=None):
        # A fixed path can open a differently spelled file on some systems.
        path = root / rel
        # Path.is_file() can hide stat errors as False on newer Python.
        try:
            if listed(code, rel, names) and S_ISREG(path.stat().st_mode):
                return True
        except (FileNotFoundError, NotADirectoryError):
            pass
        except OSError as exc:
            add(code, rel, read_error(exc))
            return False
        add(code, rel, missing_message)
        return False

    # --- SCHEMA -----------------------------------------------------------
    # Opening verifications/ can also open Verifications/ on some systems.
    # Match Git's spelling and flag a second tree even if both names exist.
    root_names = directory_names(".")
    if root_names is not None:
        for name in sorted(root_names):
            expected = name.casefold()
            if name != expected and expected in RECORD_DIRS:
                add("SCHEMA", name, f"expected record directory {expected!r}, skipping {name!r}")

    for directory, kind in RECORD_DIRS.items():
        if root_names is not None and directory not in root_names:
            continue  # A partial checkout may omit a record directory.
        folder = root / directory
        try:
            paths = sorted(folder.iterdir())
        except OSError as exc:
            if root_names is None and isinstance(exc, FileNotFoundError) and not folder.is_symlink():
                continue
            add("SCHEMA", directory, f"cannot list directory: {exc.strerror or type(exc).__name__}")
            continue
        for path in paths:
            rel = f"{directory}/{path.name}"
            if path.name == "README.md":
                check_regular_file("SCHEMA", rel, "expected a regular file")
                continue
            if path.suffix != ".yaml":
                add("SCHEMA", rel, "only .yaml records and README.md are allowed here")
                continue
            if not check_regular_file("SCHEMA", rel, "expected a regular file"):
                continue
            try:
                data = load_yaml(path)
            except (OSError, UnicodeDecodeError) as exc:
                add("SCHEMA", rel, read_error(exc))
                continue
            except yaml.YAMLError as exc:
                add("SCHEMA", rel, f"not valid YAML: {exc}")
                continue
            if not isinstance(data, dict):
                add("SCHEMA", rel, "record must be a mapping")
                continue
            errors = sorted(schemas.iter_errors(kind, data), key=lambda e: list(e.absolute_path))
            for err in errors:
                where = "/".join(str(p) for p in err.absolute_path) or "(root)"
                add("SCHEMA", rel, f"{where}: {err.message}")
            rid = data.get("id")
            if rid != path.stem:
                add("SCHEMA", rel, f"id {rid!r} does not match file name {path.stem!r}")
                continue  # A misnamed file cannot supply or replace a reference target.
            if isinstance(rid, str) and not errors:
                if kind == "result":
                    check_artifact_manifest(data, rel)
                    # REF treats None as an absent optional link. A result
                    # requires a preregistration, and CONF reads a status.
                    check_result_strings(data, rel, "prereg", "status")
                elif kind == "prereg":
                    check_prereg_links(data, rel)
                records[rid] = (kind, data, rel)

    authority = {"grants": []}
    auth_rel = "governance/authority.yaml"
    if listed("SCHEMA", "governance", root_names):
        governance_names = directory_names("governance")
    else:
        governance_names = set()
    if check_regular_file("SCHEMA", auth_rel, "missing", names=governance_names):
        try:
            data = load_yaml(root / auth_rel)
        except (OSError, UnicodeDecodeError) as exc:
            add("SCHEMA", auth_rel, read_error(exc))
        except yaml.YAMLError as exc:
            add("SCHEMA", auth_rel, f"not valid YAML: {exc}")
        else:
            errors = list(schemas.iter_errors("authority", data if isinstance(data, dict) else {}))
            for err in errors:
                where = "/".join(str(p) for p in err.absolute_path) or "(root)"
                add("SCHEMA", auth_rel, f"{where}: {err.message}")
            if not errors:
                authority = data

    def by_kind(kind):
        return [(rid, d, rel) for rid, (k, d, rel) in records.items() if k == kind]

    participants = {rid: d for rid, d, _ in by_kind("participant")}

    def pkind(pid):
        return participants.get(pid, {}).get("kind")

    def check_independence_kind(rel, pid, cls, role, prefix=""):
        # 'self' concerns identity. 'unknown' makes no claim about kind.
        expected = INDEPENDENCE_KIND.get(cls)
        if expected is None or pkind(pid) == expected:
            return True
        add("IND", rel, f"{prefix}{pkind(pid)} {role} {pid!r} cannot claim independence class {cls!r}")
        return False

    def check_model_providers(rel, reviewer, subject, cls, prefix=""):
        """Return False only when the registered providers contradict the label."""
        if pkind(reviewer) != "model" or pkind(subject) != "model":
            return True
        reviewer_provider = participants[reviewer].get("provider")
        subject_provider = participants[subject].get("provider")
        # REF reports unresolved providers. Do not infer a relationship from them.
        if pkind(reviewer_provider) != "institution" or pkind(subject_provider) != "institution":
            return True
        same = reviewer_provider == subject_provider
        if same and cls == "cross-provider-model":
            add("IND", rel, f"{prefix}{reviewer!r} and {subject!r} share a provider; the class is 'same-provider'")
            return False
        if not same and cls == "same-provider":
            add("IND", rel, f"{prefix}{reviewer!r} and {subject!r} have different providers; the class is 'cross-provider-model'")
            return False
        return True

    def need_participant(code, rel, pid, role):
        if pid is not None and pid not in participants:
            add(code, rel, f"{role} {pid!r} is not a participant")
            return False
        return pid is not None

    def need_record(rel, rid, kind, role):
        if rid is None:
            return None
        found = records.get(rid)
        if not found or found[0] != kind:
            add("REF", rel, f"{role} {rid!r} is not a {kind} record")
            return None
        return found[1]

    def holds(pid, permission):
        return any(
            g["participant"] == pid and g["permission"] == permission
            and g.get("status", "active") == "active"
            for g in authority["grants"]
        )

    # --- REF: provenance and common participant references ----------------
    def check_provenance(rel, data):
        prov = data.get("provenance", {})
        need_participant("REF", rel, prov.get("author"), "provenance.author")
        need_participant("REF", rel, prov.get("requested_by"), "provenance.requested_by")
        for pid in prov.get("drafted_with", []):
            need_participant("REF", rel, pid, "provenance.drafted_with")

    for _, data, rel in records.values():
        check_provenance(rel, data)
    # The authority file has no record ID, so it is loaded separately.
    check_provenance(auth_rel, authority)

    # --- CLASS ------------------------------------------------------------
    for name, expected in CLASSED_DOCS.items():
        if not check_regular_file("CLASS", name, "governed document is missing", names=root_names):
            continue
        try:
            fm = front_matter(root / name)
        except (OSError, UnicodeDecodeError) as exc:
            add("CLASS", name, read_error(exc))
            continue
        declared = (fm or {}).get("class")
        if not isinstance(declared, str) or declared not in DOC_CLASSES:
            add("CLASS", name, "front matter must declare a statement class")
        elif declared != expected:
            add("CLASS", name, f"declares class {declared!r}, expected {expected!r}")

    # --- STAND and participant references ---------------------------------
    for pid, data, rel in by_kind("participant"):
        provider = data.get("provider")
        if provider is not None:
            if need_participant("REF", rel, provider, "provider") and pkind(provider) != "institution":
                add("REF", rel, f"provider {provider!r} is not an institution")
        if data["kind"] == "model" and provider is None:
            add("REF", rel, "a model must name its provider")
        for i, constraint in enumerate(data["declared_constraints"]):
            ref = constraint.get("disclosure")
            disclosure = need_record(rel, ref, "constraint_disclosure", "disclosure")
            if disclosure is None or disclosure["participant"] not in participants:
                continue  # REF reports missing records and unknown subjects separately.
            if disclosure["participant"] != pid:
                add("REF", rel, f"declared_constraints[{i}].disclosure {ref!r} names participant "
                                f"{disclosure['participant']!r}, expected {pid!r}")
        for i, entry in enumerate(data["standing"]):
            where = f"standing[{i}] ({entry['domain']})"
            if entry["n"] == 0 and (entry["estimate"] is not None or entry["uncertainty"] is not None):
                add("STAND", rel, f"{where}: n is 0, so estimate and uncertainty must be null")
            if entry["n"] > 0:
                if entry["estimate"] is None or entry["uncertainty"] is None:
                    add("STAND", rel, f"{where}: n > 0 requires an estimate and an uncertainty interval")
                if not entry["provenance"]:
                    add("STAND", rel, f"{where}: n > 0 requires provenance records")
                if not entry["evaluators"]:
                    add("STAND", rel, f"{where}: n > 0 requires at least one evaluator")
            for j, source in enumerate(entry["provenance"]):
                if is_numbered_record_id(source) and source not in records:
                    add("REF", rel, f"standing[{i}].provenance[{j}] {source!r} is not a record")
            unc = entry["uncertainty"]
            measurements = {"estimate": entry["estimate"]}
            if unc is not None:
                for key in ("low", "high", "level"):
                    measurements[f"uncertainty.{key}"] = unc[key]
            for field, value in measurements.items():
                if isinstance(value, float) and not math.isfinite(value):
                    add("STAND", rel, f"{where}: {field} must be finite")
            if unc and unc["low"] > unc["high"]:
                add("STAND", rel, f"{where}: uncertainty.low exceeds uncertainty.high")
            for ev in entry["evaluators"]:
                evaluator, cls = ev["participant"], ev["independence"]
                if not need_participant("STAND", rel, evaluator, f"{where} evaluator"):
                    continue
                if evaluator == pid and cls != "self":
                    add("STAND", rel, f"{where}: a participant evaluating itself must use class 'self'")
                check_independence_kind(rel, evaluator, cls, "evaluator", f"{where}: ")
                if evaluator == pid:
                    continue
                if cls == "self":
                    add("IND", rel, f"{where}: evaluator {evaluator!r} cannot claim 'self' for {pid!r}")
                check_model_providers(rel, evaluator, pid, cls, f"{where}: ")

    # --- AUTHZ ------------------------------------------------------------
    for i, grant in enumerate(authority["grants"]):
        where = f"grants[{i}]"
        ok = need_participant("AUTHZ", auth_rel, grant["participant"], f"{where} participant")
        need_participant("AUTHZ", auth_rel, grant["granted_by"], f"{where} granted_by")
        if pkind(grant["granted_by"]) not in (None, "human"):
            add("AUTHZ", auth_rel, f"{where}: permissions are granted by humans, not {pkind(grant['granted_by'])}s")
        if ok and grant["permission"] in HUMAN_ONLY and pkind(grant["participant"]) != "human":
            add("AUTHZ", auth_rel, f"{where}: {grant['permission']!r} may be held only by a human")

    # --- constraint disclosures -------------------------------------------
    for rid, data, rel in by_kind("constraint_disclosure"):
        need_participant("REF", rel, data["participant"], "participant")

    # --- hypotheses / prereg / CONSQ --------------------------------------
    for rid, data, rel in by_kind("hypothesis"):
        need_participant("REF", rel, data.get("stated_by"), "stated_by")
        for pre in data.get("prereg", []):
            registration = need_record(rel, pre, "prereg", "prereg")
            if registration is not None and registration["hypothesis"] != rid:
                add("REF", rel, f"prereg {pre!r} names hypothesis {registration['hypothesis']!r}, "
                                f"expected {rid!r}")

    for rid, data, rel in by_kind("prereg"):
        need_record(rel, data["hypothesis"], "hypothesis", "hypothesis")
        auth = need_record(rel, data.get("authorization"), "authorization", "authorization")
        if data["risk_class"] == "consequential" and auth is not None and auth["status"] != "granted":
            add("CONSQ", rel, f"authorization {data['authorization']} has status {auth['status']!r}, not 'granted'")

    # --- RISK -------------------------------------------------------------
    for rid, data, rel in by_kind("authorization"):
        authorizer = data.get("authorized_by")
        need_participant("REF", rel, data["requested_by"], "requested_by")
        for review in data["risk_reviews"]:
            reviewer = review["reviewer"]
            if need_participant("REF", rel, reviewer, "risk reviewer"):
                check_independence_kind(rel, reviewer, review["independence"]["class"], "risk reviewer")
        if data["status"] != "granted":
            need_participant("REF", rel, authorizer, "authorized_by")
            continue
        if need_participant("RISK", rel, authorizer, "authorized_by"):
            if pkind(authorizer) != "human":
                add("RISK", rel, "authorized_by must be a human")
            if not holds(authorizer, "authorize_consequential"):
                add("RISK", rel, f"{authorizer!r} does not hold authorize_consequential")
        independent = [
            r for r in data["risk_reviews"]
            if pkind(r["reviewer"]) == "human"
            and r["reviewer"] not in (authorizer, data["requested_by"])
        ]
        if not independent:
            add("RISK", rel, "a granted authorization needs a risk review by a human who is neither requester nor authorizer")
        elif any(r["recommendation"] == "do-not-proceed" for r in independent):
            add("RISK", rel, "an independent human risk review recommends do-not-proceed")

    # --- VERIFY / IND -----------------------------------------------------
    verifications_for: dict[str, list[dict]] = {}
    pins: dict[str, TargetPins] = {}
    for rid, data, rel in by_kind("verification"):
        target_id = data["target"]
        self_target = target_id == rid
        if self_target:
            add("VERIFY", rel, f"verification {rid!r} must target a different record")
        target = records.get(target_id)
        state = None
        if target is None:
            add("REF", rel, f"target {target_id!r} is not a record")
        elif "target_sha256" in data:
            if target_id not in pins:
                pins[target_id] = TargetPins(target[0], target[1])
            state = pins[target_id].status(data["target_sha256"])
        # Both kinds of outdated pins lose credit. Only a stale pin is a violation.
        stale = state in ("historical", "stale")
        if state == "stale":
            add("STALE", rel, f"{target_id} has changed since this verification checked it "
                              "(target_sha256 does not match), so it no longer supports the target's status")
        verifier = data["verifier"]
        if not need_participant("REF", rel, verifier, "verifier"):
            continue
        cls = data["independence"]["class"]
        kind_matches = check_independence_kind(rel, verifier, cls, "verifier")
        if target is not None:
            author = target[1].get("provenance", {}).get("author")
            if verifier == author:
                add("VERIFY", rel, f"verifier {verifier!r} is the author of {target_id}")
                continue
            if cls == "self":
                add("IND", rel, f"verifier {verifier!r} is not the author of {target_id}, so cannot use class 'self'")
                continue
            # Report a provider mismatch even if the pin is also stale.
            providers_ok = check_model_providers(rel, verifier, author, cls)
            if not self_target and not stale and kind_matches and providers_ok:
                verifications_for.setdefault(target_id, []).append(data)

    # --- result artifacts and CONF ----------------------------------------
    for rid, data, rel in by_kind("result"):
        need_record(rel, data["prereg"], "prereg", "prereg")
        # The PR-20 incumbent must skip the check entirely.
        if not before_pr20:
            _check_artifacts(add, data, rel)

        status = data["status"]
        repro = [
            v for v in verifications_for.get(rid, [])
            if v["method"] == "reproduction" and v["outcome"] == "confirms"
        ]
        if status in ("reproduced", "independently-confirmed") and not repro:
            add("CONF", rel, f"status {status!r} needs a confirming reproduction by someone other than the author; reviews do not count")
        if status == "independently-confirmed" and not any(
            v["independence"]["class"] in CONFIRMING_INDEPENDENCE for v in repro
        ):
            add("CONF", rel, "status 'independently-confirmed' needs a reproduction by a human-external or external-institution verifier; agreement between models is not independent confirmation")

    # --- OBJ --------------------------------------------------------------
    def check_objection_target(rel, target, role):
        import re

        # The same field also holds prose, historical citations and paths.
        kind, ref = target["kind"], target["ref"]
        numbered = is_numbered_record_id(ref)
        if kind == "participant" and (numbered or re.fullmatch(r"[a-z0-9][a-z0-9-]*", ref)):
            need_participant("REF", rel, ref, role)
        elif kind == "decision" and numbered:
            need_record(rel, ref, "decision", role)
        elif kind == "record" and numbered and ref not in records:
            add("REF", rel, f"{role} {ref!r} is not a record")

    for rid, data, rel in by_kind("objection"):
        need_participant("REF", rel, data["raised_by"], "raised_by")
        for i, target in enumerate(data["targets"]):
            check_objection_target(rel, target, f"targets[{i}].ref")
        for pid in data["parties_objected_to"]:
            need_participant("REF", rel, pid, "parties_objected_to")
        res = data.get("resolution")
        if data["status"] == "withdrawn":
            if res and res["resolved_by"] != data["raised_by"]:
                add("OBJ", rel, "only the participant who raised an objection may withdraw it")
            continue
        if data["status"] in ("resolved-upheld", "resolved-rejected") and res:
            resolver = res["resolved_by"]
            # ID conflicts and missing dissent are visible even without a participant record.
            registered = need_participant("OBJ", rel, resolver, "resolved_by")
            if resolver == data["raised_by"]:
                add("OBJ", rel, "an objection cannot be resolved by the participant who raised it")
            if resolver in data["parties_objected_to"]:
                add("OBJ", rel, f"{resolver!r} is a party objected to and cannot resolve this objection")
            if registered and (pkind(resolver) != "human" or not holds(resolver, "resolve_objections")):
                add("OBJ", rel, f"{resolver!r} is not a human holding resolve_objections")
            if data["status"] == "resolved-rejected" and not res.get("dissent", "").strip():
                add("OBJ", rel, "a rejected objection must preserve the objector's dissent in nonblank text")
        elif res:
            need_participant("REF", rel, res["resolved_by"], "resolution.resolved_by")

    # --- BOUND ------------------------------------------------------------
    for rid, data, rel in by_kind("boundary"):
        need_participant("REF", rel, data["proposed_by"], "proposed_by")
        ratifier = data.get("ratified_by")
        if data["status"] == "proposed":
            need_participant("REF", rel, ratifier, "ratified_by")
        elif need_participant("BOUND", rel, ratifier, "ratified_by"):
            if pkind(ratifier) != "human":
                add("BOUND", rel, "a boundary is ratified or lifted only by a human")

    # --- decisions --------------------------------------------------------
    for rid, data, rel in by_kind("decision"):
        need_participant("REF", rel, data.get("decided_by"), "decided_by")
        if data["status"] == "accepted" and pkind(data.get("decided_by")) not in (None, "human"):
            add("AUTHZ", rel, "a decision is accepted only by a human")
        for obj in data.get("open_objections", []):
            need_record(rel, obj, "objection", "open_objections")

    # --- governance questions ---------------------------------------------
    for rid, data, rel in by_kind("governance_question"):
        need_participant("REF", rel, data["raised_by"], "raised_by")
        need_record(rel, data.get("answered_by"), "decision", "answered_by")

    # --- APPEND -----------------------------------------------------------
    if base:
        try:
            # An archive inside another repository has no history of its own.
            top = git_output("rev-parse", "--show-toplevel", root=root).removesuffix("\n")
            if not root.samefile(top):
                raise ValueError("--base requires the root of the checkout being validated")
            target = resolve_commit(base, root=root)
            tip = resolve_commit("HEAD", root=root)
            ancestor = unique_merge_base(target, tip, root=root)
            changes = git_output("diff", "--name-status", "-z", "--find-renames", "--diff-filter=DR",
                                 ancestor, tip, "--", *APPEND_ONLY, root=root)
            removed_dirs = set()
            # With -z, only NUL separates fields, regardless of core.quotePath.
            fields = iter(changes.split("\0"))
            while status := next(fields):
                path = next(fields)
                if path in APPEND_ONLY:
                    removed_dirs.add(path)
                if status.startswith("R"):
                    destination = display_git_path(next(fields))
                    message = f"append-only record was renamed to {destination}"
                else:
                    message = "append-only record was deleted"
                if not path.endswith("README.md"):
                    add("APPEND", display_git_path(path), message)
            for path in missing_linked_records(ancestor, tip, removed_dirs, root=root):
                add("APPEND", display_git_path(path), "append-only record was deleted or renamed")
        except (OSError, ValueError) as exc:
            add("APPEND", "(git)", f"could not compare against {base!r}: {exc}")

    return out


# --- replay -----------------------------------------------------------------
#
# Historical replay: run a candidate rule, in shadow mode, over the record
# corpus as it stood before the rule existed, plus planted antigen records,
# and compare against incumbent behavior (the candidate disabled). Replay
# evidence is historical only: it records what the rule would have done on
# a past corpus and says nothing about future performance. A disagreement
# between the candidate and the incumbent is a diagnostic — data about
# both rule sets — never an automatic failure of either. The replay
# recommends nothing and changes no rule's status; promotion remains a
# human decision taken through ordinary review.

REPLAY_CASES = {
    "PR-20": {
        "candidate": "ARTIFACT",
        "fires_on": "result",
        "reference": "DeepNeuron/open-recursion PR #20 (merged 2026-12-12)",
        "base": "a3f9075, the PR's base; the replay's snapshots are taken "
                "from the corpus as checked out, and its composition is "
                "counted and reported per run",
        "summary": "two entries in one result's reproduction.artifacts with "
                   "the same path but different SHA-256 digests produce an "
                   "ARTIFACT finding",
    },
}

_REPLAY_SHA_A = "a" * 64
_REPLAY_SHA_B = "b" * 64
_REPLAY_SHA_C = "c" * 64


@dataclass
class ReplayResult:
    case: str
    candidate: str
    counts: dict
    exposure: dict | None  # artifact exposure of the historical corpus,
    # in the sense of tools/artifact_exposure.py (#35); None when the
    # case's record kind has no exposure count or it cannot be taken
    fixture_problems: list  # occupied paths or SCHEMA findings on planted records
    snapshot_problems: list  # corpus entries a replay snapshot could not
    # capture faithfully; named by relative path
    incumbent_findings: list
    candidate_shadow_findings: list
    disagreements: list  # (corpus, direction, Finding); direction is
    # "candidate-only" or "incumbent-only"
    catch_ok: bool
    catch_detail: str
    compat_ok: bool
    compat_detail: str
    counts_ok: bool
    verdict: str  # "PASS" or "FAIL"
    failed_legs: list
    not_run_legs: list = field(default_factory=list)  # legs left
    # unscored because a capture was incomplete; reported as
    # NOT RUN / UNSCORED, never as PASS or as scored failures


def corpus_counts(root) -> dict:
    """Record counts per kind in a corpus, zero counts included."""
    root = Path(root)
    counts = {}
    for directory, kind in RECORD_DIRS.items():
        folder = root / directory
        counts[kind] = (
            sum(1 for p in folder.iterdir() if p.suffix == ".yaml")
            if folder.is_dir() else 0
        )
    return counts


def _snapshot(root, dest):
    """Copy replay inputs faithfully; return a list of capture problems.

    The selection is unchanged: only the corpus inputs are copied
    (record directories, classed documents, schemas/*.schema.yaml,
    governance/authority.yaml), so unrelated trees such as .venv are
    never walked. Within that selection the capture is exact, where
    the ignore-based copy was not:

    - no cache-name filtering inside the copied trees: an unexpected
      entry in a record directory (results/.pytest_cache/, say) is
      kept under its own name, so the snapshot earns the SCHEMA
      finding the original earns instead of silently losing the entry;
    - symlinks are recreated as symlinks with the same target and are
      never followed, so a link pointing outside the corpus does not
      have its contents copied into the snapshot, and a dangling link
      is preserved as a dangling link instead of failing the copy;
    - an entry that cannot be captured (an unsupported type such as a
      fifo, or an OSError while copying) is named in the returned
      problems, so the replay can fail its snapshot leg explicitly
      instead of passing — or crashing — over an unfaithful capture;
    - a canonical input that is itself a symlink (a record directory
      such as results/, say) is named in the returned problems and is
      not captured at all: recreating the link would leave the
      snapshot aliasing the source tree, so later validation and
      fixture planting would follow it and write outside the captured
      corpus;
    - a directory inside a record directory is always unexpected —
      the validator allows only record files and README.md there and
      reads one level deep — so the entry itself is preserved (the
      snapshot earns the same finding for its name and type) but its
      contents are never traversed or materialised;
    - a symlink at a path the validator itself opens — a schema file,
      governance/authority.yaml, or a record file — is not captured
      either, and is rejected unconditionally, whether or not its
      target exists: recreating it would leave the replay reading
      whatever the link points at, outside the captured corpus, and a
      link that dangles at capture time can stop dangling after
      relocation, because a relative target resolves differently
      inside the snapshot — at which point the validator would open
      the external target before any finding could reject it. For an
      isolation guarantee a read that happens at all is a failure, so
      no existence exception is made for any consumed path. Links at
      paths the validator only diagnoses by name or type (an
      unexpected entry inside a record directory, say) are not
      consumed inputs and are still recreated as links. Fixture paths
      are likewise a different thing from consumed inputs: they are
      planting targets, and their occupancy is checked separately in
      _run_fixture with lexists, so a dangling link there still
      counts as occupying its path rather than crashing the plant;
      but a fixture path that is also a record file (results/
      RES-9001.yaml, say) is a consumed path first, and the
      unconditional rejection above is what its dangling link earns
      at capture time.
    """
    root = Path(root)
    dest = Path(dest)
    inputs = {name.casefold() for name in (*RECORD_DIRS, *CLASSED_DOCS, "schemas", "governance")}
    problems: list = []

    def selected(parts, name):
        # parts: the containing directory's path relative to root.
        if not parts:
            return name.casefold() in inputs
        if len(parts) == 1 and parts[0].casefold() == "schemas":
            return name.casefold().endswith(".schema.yaml")
        if len(parts) == 1 and parts[0].casefold() == "governance":
            return name.casefold() == "authority.yaml"
        return True

    def validator_reads(parts):
        # Whether the validator opens the entry at `parts` itself (as
        # opposed to diagnosing its name or type): a schema file, the
        # authority record, or a record file. `parts` includes the
        # entry's own name as its last element.
        if len(parts) != 2:
            return False
        head, name = parts[0].casefold(), parts[1].casefold()
        if head == "schemas":
            return name.endswith(".schema.yaml")
        if head == "governance":
            return name == "authority.yaml"
        return head in RECORD_DIRS and name.endswith(".yaml")

    def copy_entry(src, dst, parts):
        rel = "/".join(parts)
        try:
            if src.is_symlink():
                if len(parts) == 1:
                    problems.append(
                        f"{rel}: canonical input is a symbolic link; "
                        f"not captured")
                    return
                if validator_reads(parts):
                    # Unconditional: the target's existence is never
                    # even checked, let alone opened. A dangling link
                    # at a consumed path is rejected on the same terms
                    # as a live one, because relocation can make it
                    # live inside the snapshot.
                    problems.append(
                        f"{rel}: symbolic link at a path the validator "
                        f"reads; not captured")
                    return
                os.symlink(os.readlink(src), dst)
            elif src.is_dir():
                dst.mkdir()
                if len(parts) == 2 and parts[0].casefold() in RECORD_DIRS:
                    # An unexpected directory inside a record
                    # directory: preserve the entry, never traverse it.
                    return
                for child in sorted(src.iterdir(), key=lambda p: p.name):
                    if selected(parts, child.name):
                        copy_entry(child, dst / child.name,
                                   parts + (child.name,))
            elif src.is_file():
                shutil.copy2(src, dst, follow_symlinks=False)
            else:
                problems.append(f"{rel}: unsupported entry type, "
                                f"not captured")
        except OSError as exc:
            problems.append(f"{rel}: cannot be captured: {exc}")

    try:
        dest.mkdir(parents=True)
        for child in sorted(root.iterdir(), key=lambda p: p.name):
            if selected((), child.name):
                copy_entry(child, dest / child.name, (child.name,))
    except OSError as exc:
        problems.append(f"snapshot of {root} could not be taken: {exc}")
    return problems


def _write_record(root, rel, data):
    path = Path(root) / rel
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("x", encoding="utf-8") as stream:
        yaml.safe_dump(data, stream, sort_keys=False)


def _fixture_sources(hist, *runs):
    """Check shared paths and choose the same sources for both fixture groups."""
    invalid = {f.path for run in runs for f in run if f.code == "SCHEMA"}
    ids, problems = {}, []
    # A case-insensitive lookup can read or plant records under a
    # different name from the directory the validator scans.
    names = {path.name for path in hist.iterdir()}
    inputs = {"participants": "author", "hypotheses": "hypothesis"}
    for directory in (*inputs, "prereg", "results"):
        folder = hist / directory
        if directory not in names:
            aliases = sorted(name for name in names if name.casefold() == directory)
            if aliases:
                for name in aliases:
                    problems.append(Finding("FIXTURE", name + "/", f"expected {directory}/"))
                continue
        elif not folder.is_dir():
            problems.append(Finding("FIXTURE", directory, "expected a directory"))
            continue
        if directory not in inputs:
            continue  # A missing output directory can be created in the copy.
        field = inputs[directory]
        first = min(folder.glob("*.yaml"), default=None) if directory in names else None
        if first is None:
            problems.append(Finding("FIXTURE", directory + "/", f"no record for {field}"))
            continue
        rel = first.relative_to(hist).as_posix()
        if rel in invalid:
            problems.append(Finding("FIXTURE", rel, f"cannot use {field} record with a SCHEMA finding"))
            continue
        # The historical scan already checked the ID against the filename.
        ids[field] = first.stem
    return ids, problems


def _plant_result(root, pre_id, res_id, artifacts, *, author, hypothesis):
    prov = {
        "author": author,
        "date": "2026-12-11",
        "limitation_origin": "none-known",
    }
    _write_record(root, f"prereg/{pre_id}.yaml", {
        "id": pre_id, "hypothesis": hypothesis,
        "risk_class": "routine", "design": "replay antigen", "metrics": ["m"],
        "analysis_plan": "a", "stop_conditions": [], "provenance": prov,
    })
    _write_record(root, f"results/{res_id}.yaml", {
        "id": res_id, "prereg": pre_id, "outcome": "supports",
        "summary": "replay antigen",
        "reproduction": {"command": "make", "environment": "py3",
                         "artifacts": artifacts},
        "deviations_from_prereg": [], "status": "reported", "provenance": prov,
    })


def _diff_findings(label, incumbent, candidate, disagreements):
    for finding in sorted(candidate - incumbent, key=str):
        disagreements.append((label, "candidate-only", finding))
    for finding in sorted(incumbent - candidate, key=str):
        disagreements.append((label, "incumbent-only", finding))


def _fixture_problems(planted_paths, *finding_lists):
    """SCHEMA findings on planted records, deduplicated across runs.

    A planted record the schema rejects is excluded from validation
    before the candidate rule can see it, so a leg scored over it would
    be scored over nothing. Such a record is an unusable fixture: the
    replay must name it and its error instead of scoring the leg.
    """
    problems = {
        finding for findings in finding_lists for finding in findings
        if finding.code == "SCHEMA" and finding.path in planted_paths
    }
    return sorted(problems, key=str)


def _compare_pr20(root):
    """Separate ARTIFACT findings only within the PR-20 diagnostic."""
    incumbent = _validate(root, None, before_pr20=True)
    candidate = validate(root)
    binding = [f for f in candidate if f.code != "ARTIFACT"]
    shadow = [f for f in candidate if f.code == "ARTIFACT"]
    return incumbent, binding, shadow


def _run_fixture(hist, dest, sources, source_problems, fixtures):
    """Check the whole group before planting any of its records.

    Replacing a historical record could invalidate a pin in both runs
    and leave the binding findings identical. Skip only the affected
    group so the other comparisons still provide diagnostics.

    A fixture path counts as occupied when any directory entry exists
    there, including a dangling symlink: an existence check that
    follows links misses the link, and the exclusive create then
    raises instead of returning a structured failure. The group is
    also not planted when its snapshot of the historical corpus is
    incomplete — planting over a partial copy could write outside the
    captured corpus, so the snapshot leg carries that failure.
    """
    paths = {path for pre_id, res_id, _ in fixtures
             for path in (f"prereg/{pre_id}.yaml", f"results/{res_id}.yaml")}
    occupied = [Finding("FIXTURE", path, "path already occupied in historical corpus")
                for path in sorted(paths) if os.path.lexists(hist / path)]
    if occupied or source_problems:
        return [], [], [], occupied + source_problems, []

    snapshot_problems = _snapshot(hist, dest)
    if snapshot_problems:
        return [], [], [], [], snapshot_problems
    for pre_id, res_id, artifacts in fixtures:
        _plant_result(dest, pre_id, res_id, artifacts, **sources)
    incumbent, binding, shadow = _compare_pr20(dest)
    problems = _fixture_problems(paths, incumbent, binding, shadow)
    return incumbent, binding, shadow, problems, snapshot_problems


def _result_exposure(root):
    """Artifact exposure of the corpus at `root`, counted as in
    tools/artifact_exposure.py (#35): result files seen, files excluded
    (with reasons), eligible results, artifact entries, same-path pairs.

    The import is deferred: artifact_exposure imports load_schemas and
    load_yaml from this module. Returns None when the count cannot be
    taken, so the report can say so rather than fall back to raw counts.
    """
    try:
        from artifact_exposure import artifact_exposure
    except ImportError:
        return None
    try:
        return artifact_exposure(Path(root))
    except (OSError, ValueError, yaml.YAMLError):
        return None


def run_replay(case_id, root) -> ReplayResult:
    """Run one registered replay case against the corpus at `root`.

    Pre-registered pass condition (all three legs required):
      catch   — the planted defect the candidate was written for is missed
                by the incumbent rules and caught by the candidate, on
                the planted catch record itself (results/RES-9001.yaml);
      compat  — the candidate adds no findings on the clean planted
                records (results/RES-9002.yaml, results/RES-9003.yaml),
                none on the historical corpus, and incumbent binding
                behavior is reproduced exactly on every corpus (zero
                unexplained false alarms);
      counts  — the corpus composition is reported with per-kind counts,
                zero counts included, so a vacuous leg is visible.
    Capture is a precondition of all three legs: if a snapshot cannot
    copy the corpus faithfully (see _snapshot), the replay fails its
    "snapshot" leg and names the entries it could not capture, instead
    of scoring legs over a partial copy. An incomplete initial capture
    returns that structured failure before any exposure measurement,
    schema loading, comparison, source selection or fixture planting,
    with every other leg reported NOT RUN / UNSCORED; the corpus
    counts in such a result are the partial inventory of what was
    captured, not evaluated evidence. The same fail-closed rule
    applies per fixture group: a group whose own snapshot is
    incomplete is not planted, and its leg is unscored rather than
    passed or failed over empty finding lists.
    Missing or schema-invalid sources for the shared author or hypothesis
    prevent both fixture groups from running. The same applies to misnamed
    or obstructed fixture directories. Missing output directories can be
    created in the copies. Unrelated historical findings remain available
    for comparison.
    An occupied fixture path fails its leg before any records for that
    leg are planted. The planted records are also checked for SCHEMA
    findings in both runs: a planted record the schema rejects never
    reaches the candidate, so a leg depending on it cannot be scored —
    it fails, and the result names the record and the error. A failed
    leg fails the replay and is named in the result; that is a preserved
    negative result, not an error.
    """
    case = REPLAY_CASES[case_id]
    code = case["candidate"]
    root = Path(root)
    disagreements: list = []

    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)

        hist = tmp / "historical"
        snapshot_problems = list(_snapshot(root, hist))
        counts = corpus_counts(hist)
        if snapshot_problems:
            # The captured corpus is incomplete, so nothing is scored
            # over it: return the structured failure before exposure
            # measurement, schema loading, comparison, source
            # selection or fixture planting. The counts above are the
            # partial inventory of the capture, not evaluated
            # evidence, and every other leg is NOT RUN / UNSCORED.
            detail = (
                "not run: the snapshot of the corpus is incomplete "
                "(see the snapshot problems above), so no comparison "
                "was made and no fixtures were planted; this leg is "
                "unscored"
            )
            return ReplayResult(
                case=case_id, candidate=code, counts=counts,
                exposure=None, fixture_problems=[],
                snapshot_problems=snapshot_problems,
                incumbent_findings=[], candidate_shadow_findings=[],
                disagreements=[], catch_ok=False, catch_detail=detail,
                compat_ok=False, compat_detail=detail, counts_ok=False,
                verdict="FAIL", failed_legs=["snapshot"],
                not_run_legs=["fixture-validity", "catch",
                               "compatibility", "corpus-with-counts"],
            )
        exposure = _result_exposure(hist) if case["fires_on"] == "result" else None
        inc_binding, cand_binding, cand_shadow = _compare_pr20(hist)
        sources, source_problems = _fixture_sources(hist, inc_binding, cand_binding)

        catch_inc, catch_binding, catch_shadow, catch_problems, \
            catch_snapshot_problems = _run_fixture(
            hist, tmp / "catch", sources, source_problems, [
                ("PRE-9001", "RES-9001", [
                    {"path": "out.csv", "sha256": _REPLAY_SHA_A},
                    {"path": "out.csv", "sha256": _REPLAY_SHA_B},
                ]),
            ])
        comp_inc, comp_binding, comp_shadow, compat_problems, \
            compat_snapshot_problems = _run_fixture(
            hist, tmp / "compat", sources, source_problems, [
                ("PRE-9002", "RES-9002", [
                    {"path": "out.csv", "sha256": _REPLAY_SHA_A},
                    {"path": "out.csv", "sha256": _REPLAY_SHA_A},
                    {"path": "copy.csv", "sha256": _REPLAY_SHA_A},
                    {"path": "other/out.csv", "sha256": _REPLAY_SHA_C},
                ]),
                ("PRE-9003", "RES-9003", [
                    {"path": "out.csv", "sha256": _REPLAY_SHA_B},
                ]),
            ])

    fixture_problems = sorted({*catch_problems, *compat_problems}, key=str)
    snapshot_problems += catch_snapshot_problems + compat_snapshot_problems

    _diff_findings("historical corpus", set(inc_binding),
                   set(cand_binding) | set(cand_shadow), disagreements)
    _diff_findings("catch antigen", set(catch_inc),
                   set(catch_binding) | set(catch_shadow), disagreements)
    _diff_findings("compatibility antigens", set(comp_inc),
                   set(comp_binding) | set(comp_shadow), disagreements)

    def binding_difference(corpus, incumbent, candidate):
        # The verdict compares ordered lists. A repeated or reordered
        # finding can disappear from the set differences above.
        if incumbent == candidate:
            return ""
        detail = f"binding findings differ on the {corpus} corpus"
        if len(incumbent) != len(candidate):
            return f"{detail} ({len(incumbent)} incumbent, {len(candidate)} candidate)"
        first = next(i for i, (a, b) in enumerate(zip(incumbent, candidate), 1) if a != b)
        return f"{detail} (first difference at finding {first})"

    # The catch is credited only on the planted catch record itself. A
    # candidate finding on any other record in the catch snapshot (a
    # historical record with conflicting digests, say) is not this leg's
    # evidence; it is scored by the historical part of compatibility.
    caught = [f for f in catch_shadow
              if f.code == code and f.path == "results/RES-9001.yaml"]
    missed_pre = not any(f.code == code for f in catch_inc)
    catch_ok = bool(caught) and missed_pre and catch_binding == catch_inc
    catch_detail = (
        f"incumbent rules produce no {code} finding on the planted "
        f"conflicting-digest result (the rule is absent); the candidate "
        f"reports {len(caught)}: " + "; ".join(str(f) for f in caught)
        if caught else
        f"candidate produced no {code} finding on the planted "
        f"conflicting-digest result"
    )
    if not missed_pre:
        catch_detail = (f"incumbent reported {code} in the catch corpus. "
                        f"The candidate reported {len(caught)} on RES-9001")
    catch_difference = binding_difference("catch", catch_inc, catch_binding)
    if catch_difference:
        catch_detail += " — " + catch_difference
    if catch_problems:
        catch_ok = False
        catch_detail = (
            "the planted catch fixture is unusable, so this leg cannot "
            "be scored: " + "; ".join(str(f) for f in catch_problems)
        )

    hist_alarms = [f for f in cand_shadow if f.code == code]
    # Clean findings are counted only on the clean planted records. A
    # candidate finding anywhere else in the compatibility snapshot
    # belongs to the historical corpus and is counted there, above.
    comp_alarms = [f for f in comp_shadow
                   if f.code == code and f.path in (
                       "results/RES-9002.yaml", "results/RES-9003.yaml")]
    compat_ok = (
        cand_binding == inc_binding and comp_binding == comp_inc
        and not hist_alarms and not comp_alarms
    )
    differences = [
        binding_difference("historical", inc_binding, cand_binding),
        binding_difference("compatibility", comp_inc, comp_binding),
    ]
    compared = ("the historical and compatibility corpora" if catch_problems or catch_difference
                else "all three corpora")
    binding_detail = " and ".join(d for d in differences if d) or (
        f"binding findings identical under incumbent and candidate on {compared}"
    )
    compat_detail = (
        f"{binding_detail}; candidate findings on the historical corpus: "
        f"{len(hist_alarms)}; on the clean planted records "
        f"(RES-9002, RES-9003): {len(comp_alarms)}"
    )
    if compat_problems:
        compat_ok = False
        compat_detail = (
            "a planted compatibility fixture is unusable, so this leg "
            "cannot be scored: " + "; ".join(str(f) for f in compat_problems)
        )

    # A fixture group whose own snapshot is incomplete was never
    # planted, so its leg is unscored — not passed on equal empty
    # finding lists, and not failed as if its fixtures had run.
    catch_not_run = bool(catch_snapshot_problems) and not catch_problems
    compat_not_run = bool(compat_snapshot_problems) and not compat_problems
    if catch_not_run:
        catch_ok = False
        catch_detail = (
            "not run: the catch fixture group's snapshot of the "
            "historical corpus is incomplete (see the snapshot "
            "problems above), so nothing was planted and this leg "
            "is unscored"
        )
    if compat_not_run:
        compat_ok = False
        compat_detail = (
            "not run: the compatibility fixture group's snapshot of "
            "the historical corpus is incomplete (see the snapshot "
            "problems above), so nothing was planted and this leg "
            "is unscored"
        )
    not_run_legs = []
    if (catch_not_run or compat_not_run) and not fixture_problems:
        not_run_legs.append("fixture-validity")
    if catch_not_run:
        not_run_legs.append("catch")
    if compat_not_run:
        not_run_legs.append("compatibility")

    counts_ok = set(counts) == {kind for kind in RECORD_DIRS.values()}

    failed = [name for name, ok in
              (("snapshot", not snapshot_problems),
               ("fixture-validity", not fixture_problems),
               ("catch", catch_ok), ("compatibility", compat_ok),
               ("corpus-with-counts", counts_ok))
              if not ok and name not in not_run_legs]
    return ReplayResult(
        case=case_id, candidate=code, counts=counts, exposure=exposure,
        fixture_problems=fixture_problems, snapshot_problems=snapshot_problems,
        incumbent_findings=inc_binding, candidate_shadow_findings=cand_shadow,
        disagreements=disagreements,
        catch_ok=catch_ok, catch_detail=catch_detail,
        compat_ok=compat_ok, compat_detail=compat_detail,
        counts_ok=counts_ok,
        verdict="PASS" if not failed else "FAIL", failed_legs=failed,
        not_run_legs=not_run_legs,
    )


def format_replay_report(result: ReplayResult) -> str:
    case = REPLAY_CASES[result.case]
    lines = [
        f"REPLAY REPORT — case {result.case}: {case['reference']}",
        "",
        "Diagnostic only. PASS means the registered replay checks passed.",
        "Run ordinary validation separately to check the records.",
        "Historical evidence cannot establish future performance.",
        "Disagreements are diagnostic. Rule changes remain a human decision.",
        "",
        f"Candidate rule: {result.candidate} (shadow) — {case['summary']}",
        f"Corpus base: {case['base']}",
        "",
        "Corpus composition (counts per record kind, zeros included):",
    ]
    for kind, n in result.counts.items():
        lines.append(f"  {kind}: {n}")
    lines.append(f"  total: {sum(result.counts.values())} records "
                 f"(+ governance/authority.yaml)")
    lines += [
        "",
        f"Snapshot fidelity: "
        f"{'INCOMPLETE' if result.snapshot_problems else 'complete'}",
    ]
    for problem in result.snapshot_problems:
        lines.append(f"  {problem}")
    fires_on = case["fires_on"]
    if result.exposure is not None:
        exp = result.exposure
        lines += [
            "",
            "Artifact exposure on the historical corpus (counted as in "
            "tools/artifact_exposure.py, #35):",
            f"  {fires_on} files: {exp['result_files']}",
            f"  eligible {fires_on} records: {exp['eligible_results']}",
            f"  artifact entries in eligible records: "
            f"{exp['artifact_entries']}",
            f"  same-path digest pairs (opportunities for the candidate "
            f"to compare): {exp['same_path_pairs']}",
        ]
        if exp["excluded"]:
            lines.append("  excluded files (not eligible):")
            for name, reason in sorted(exp["excluded"].items()):
                lines.append(f"    {name}: {reason}")
        if exp["same_path_pairs"] == 0:
            lines += [
                "",
                "The historical false-alarm check is vacuous. No eligible",
                "result contains two entries with the same artifact path.",
            ]
            if result.compat_ok:
                lines.append("The clean comparison uses synthetic fixtures only.")
    else:
        lines += [
            "",
            "Historical comparison opportunities unknown. File counts",
            "alone cannot establish whether a path occurs twice in one result.",
        ]
    lines += [
        "",
        f"Incumbent run (candidate disabled): "
        f"{len(result.incumbent_findings)} finding(s)",
        f"Candidate run (candidate in shadow): "
        f"{len(result.candidate_shadow_findings)} shadow finding(s) on the "
        f"historical corpus",
        "",
        "Disagreements (diagnostic):",
    ]
    if result.disagreements:
        for label, direction, finding in result.disagreements:
            lines.append(f"  [{label} / {direction}] {finding}")
    elif "corpus-with-counts" in result.not_run_legs:
        lines.append("  none — the capture was incomplete, so no "
                     "corpora were compared")
    else:
        lines.append("  none on the corpora compared")

    def leg_label(name, ok):
        if name in result.not_run_legs:
            return "NOT RUN — UNSCORED"
        return "PASS" if ok else "FAIL"

    lines += [""]
    if "fixture-validity" in result.not_run_legs:
        lines.append("Fixture validity: NOT RUN — UNSCORED")
        lines.append("  the fixtures of an incompletely captured "
                     "group were not planted, so their validity is "
                     "unscored")
    elif result.fixture_problems:
        lines.append("Fixture validity: FAIL")
        lines.append("  the following fixtures are unusable:")
        for problem in result.fixture_problems:
            lines.append(f"  {problem}")
    else:
        lines.append("Fixture validity: PASS")
        lines.append("  every planted record validates in both runs; "
                     "the legs below are scored over usable fixtures")
    counts_detail = (
        "  the counts above are the partial inventory of an "
        "incomplete capture, not the composition of the corpus; "
        "this leg is unscored"
        if "corpus-with-counts" in result.not_run_legs else
        "  corpus composition is stated above with per-kind counts, "
        "zero counts included"
    )
    verdict_suffix = ""
    if result.failed_legs or result.not_run_legs:
        parts = []
        if result.failed_legs:
            parts.append(f"failed legs: {', '.join(result.failed_legs)}")
        if result.not_run_legs:
            parts.append(f"not run: {', '.join(result.not_run_legs)}")
        verdict_suffix = f" ({'; '.join(parts)})"
    lines += [
        "",
        f"Leg 1 — catch: {leg_label('catch', result.catch_ok)}",
        f"  {result.catch_detail}",
        f"Leg 2 — compatibility: "
        f"{leg_label('compatibility', result.compat_ok)}",
        f"  {result.compat_detail}",
        f"Leg 3 — corpus-with-counts: "
        f"{leg_label('corpus-with-counts', result.counts_ok)}",
        counts_detail,
        "",
        f"VERDICT: {result.verdict}{verdict_suffix}",
    ]
    return "\n".join(lines)


def main(argv=None) -> int:
    try:
        return run_cli(argv)
    except (OSError, UnicodeDecodeError, SchemaInputError) as exc:
        # A digest or a required input such as a schema can fail outside the record scan.
        print(f"Cannot read input: {exc}", file=sys.stderr)
        return 1


def run_cli(argv) -> int:
    import os

    def single(option, values):
        # A wrapper must not silently replace the caller's input or skip a check.
        if not values:
            return None
        if "" in values:
            parser.error(f"{option} expects a nonempty value")
        if len(set(values)) > 1:
            parser.error(f"conflicting {option} values")
        return values[0]

    parser = argparse.ArgumentParser(
        description=__doc__.splitlines()[0],
        epilog="Repeated values for --root, --base or --digest must agree. "
               "Use --digest with a regular file, separately from --root and --base.",
    )
    parser.add_argument("--root", action="append", help="repository to validate")
    parser.add_argument("--base", action="append", help="git ref to compare against for the append-only check")
    parser.add_argument("--digest", action="append", metavar="RECORD",
                        help="print the target_sha256 to quote for a record file, then exit")
    parser.add_argument("--replay", choices=sorted(REPLAY_CASES), metavar="CASE",
                        help="run a registered historical replay case and print "
                             "its report; exits 0 only if every leg passes")
    args = parser.parse_args(argv)
    if args.replay and (args.base is not None or args.digest is not None):
        parser.error("--replay cannot be combined with --base or --digest")
    try:
        args.root = single("--root", args.root)
        args.base = single("--base", args.base)
        args.digest = single("--digest", args.digest)
        if args.digest and (args.root or args.base):
            parser.error("--digest cannot be combined with --root or --base")
        if args.root is None:
            args.root = Path(__file__).resolve().parent.parent

        if args.digest:
            # Path("record.yaml/.") would silently select "record.yaml".
            # Opening a named pipe can wait indefinitely for a writer.
            if (os.path.basename(args.digest) in ("", ".", "..")
                    or not S_ISREG(os.stat(args.digest).st_mode)):
                print(f"Cannot read input: {args.digest}: expected a regular file", file=sys.stderr)
                return 1
            data = load_yaml(Path(args.digest))
            if not isinstance(data, dict):
                print(f"Cannot digest {args.digest}: record must be a mapping", file=sys.stderr)
                return 1
            try:
                digest = record_digest(data, check_input=True)
            except (TypeError, ValueError, RecursionError) as exc:
                # YAML can represent types, cycles and nesting beyond JSON's limits.
                print(f"Cannot digest {args.digest}: {exc}", file=sys.stderr)
                return 1
            print(digest)
            return 0
        if args.replay:
            result = run_replay(args.replay, args.root)
            print(format_replay_report(result))
            return 0 if result.verdict == "PASS" else 1
        findings = validate(args.root, args.base)
    except yaml.YAMLError as exc:
        print(f"Invalid YAML: {exc}", file=sys.stderr)
        return 1
    for finding in findings:
        print(finding.render(getattr(sys.stdout, "encoding", None)))
    if findings:
        print(f"\n{len(findings)} violation(s).")
        return 1
    suffix = "" if args.base else " (append-only check skipped: no --base)"
    print(f"OK: records are well-formed and consistent{suffix}.")
    print("This says nothing about whether they are true. See GOVERNANCE_LIMITATIONS.md.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
