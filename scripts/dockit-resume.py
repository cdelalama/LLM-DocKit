#!/usr/bin/env python3
"""Recover project context from a pinned Git snapshot or check a continuity delta."""

from __future__ import annotations

import argparse
from collections import defaultdict
from difflib import SequenceMatcher
import io
import os
from pathlib import PurePosixPath
import posixpath
import re
import subprocess
import sys
import unicodedata

START = "LLM_START_HERE.md"
HANDOFF = "docs/llm/HANDOFF.md"
HISTORY = "docs/llm/HISTORY.md"
ROUTES = "docs/llm/RESUME.md"
FRONT = (START, HANDOFF)
CONFIG = ".dockit-config.yml"
SCOPE = ("docs/", START, "CHANGELOG.md", "README.md", CONFIG)
EXTENSIONS = {".md", ".json", ".jsonl", ".yml", ".yaml", ".txt"}
ROUTE = re.compile(r"- `([^`]+)` \[[^]]+\]\(((?:\.\./)?[\w./-]+\.md)\)")
OWNER = re.compile(r"(?<![\w./-])(?:docs/|\.\./)([\w./-]+\.md)(?=[#)`,;:\s]|\.(?:\s|$)|$)")
REGULAR = {b"100644", b"100755"}


def git(*args: str, data: bytes | None = None) -> bytes:
    return subprocess.check_output(["git", "--no-replace-objects", "--no-optional-locks", *args], input=data)


def default_ref() -> str:
    """Refuse an ambiguous checkout instead of silently resuming a task branch."""
    refs = git("for-each-ref", "--format=%(refname) %(symref)", "refs/remotes/origin/").decode()
    names = {line.partition(" ")[0]: line.partition(" ")[2] for line in refs.splitlines()}
    remote = names.get("refs/remotes/origin/HEAD")
    if remote and remote in names:
        return remote
    if not remote and len(names) == 1 and next(iter(names)) in (
            "refs/remotes/origin/main", "refs/remotes/origin/master"):
        return next(iter(names))
    raise ValueError("No unambiguous origin/HEAD. Verify the default branch and pass --ref COMMIT.")


def commit(ref: str) -> str:
    try:
        return git("rev-parse", "--verify", "--end-of-options", ref + "^{commit}").decode().strip()
    except subprocess.CalledProcessError:
        raise ValueError(f"Missing commit {ref!r}. Fetch the approved origin and the event base.") from None


def inventory(revision: str | None) -> dict[str, bytes]:
    """Only regular tracked blobs, including when a staged file differs on disk."""
    if revision is None:
        raw = git("ls-files", "-s", "-z", "--", *SCOPE)
    else:
        raw = git("ls-tree", "-r", "-z", revision, "--", *SCOPE)
    files = {}
    for entry in raw.rstrip(b"\0").split(b"\0") if raw else []:
        header, name = entry.split(b"\t", 1)
        mode, middle, last = header.split()
        if revision is None and last != b"0":
            raise ValueError("Unmerged index. Resolve the affected records first.")
        path = os.fsdecode(name)
        if mode in REGULAR and PurePosixPath(path).suffix.lower() in EXTENSIONS:
            files[path] = last if revision else middle
    return files


def blobs(files: dict[str, bytes]) -> dict[str, bytes]:
    if not files:
        return {}
    raw = io.BytesIO(git("cat-file", "--batch", data=b"".join(oid + b"\n" for oid in files.values())))
    result = {}
    for path, oid in files.items():
        header = raw.readline().split()
        if len(header) != 3 or header[:2] != [oid, b"blob"]:
            raise ValueError(f"Cannot read the tracked blob for {path}")
        result[path] = raw.read(int(header[2]))
        if raw.read(1) != b"\n":
            raise ValueError(f"Incomplete blob for {path}")
    return result


def folded(text: str) -> str:
    return re.sub(r"[\u0300-\u036f]", "", unicodedata.normalize("NFKD", text.casefold()))


def normalized(text: str) -> str:
    return " ".join(re.findall(r"\w+", folded(text).replace("_", " ")))


def directory(content: bytes, *, strict: bool = True) -> dict[str, set[str]]:
    def problem(message: str) -> None:
        if strict:
            raise ValueError(message)
        print("WARNING: pre-existing directory issue.", message)

    title = "\n## Topic routes\n"
    text = content.decode(errors="strict" if strict else "replace").replace("\r\n", "\n")
    _, sep, table = text.partition(title)
    routes = defaultdict(set)
    if not sep:
        problem(f"Missing topic directory in {ROUTES}")
        table = text
    for line in table.splitlines():
        if not line.startswith("-"):
            continue
        row = ROUTE.fullmatch(line)
        if not row:
            problem(f"Malformed topic route in {ROUTES}")
            continue
        target = row[2]
        path = posixpath.normpath("docs/llm/" + target)
        if (not path.startswith("docs/") or path == ROUTES
                or posixpath.relpath(path, "docs/llm") != target):
            problem(f"Unsafe topic path in {ROUTES}: {target!r}")
            continue
        for alias in row[1].split(","):
            key = normalized(alias)
            if not key:
                problem(f"Empty alias for {path}")
                continue
            routes[key].add(path)
    if not routes:
        problem(f"No topic routes in {ROUTES}")
    return dict(routes)


def coverage(content: dict[str, bytes], *, strict: bool = True,
             available: set[str] | None = None) -> tuple[set[str], dict[str, set[str]]]:
    routes = directory(content[ROUTES], strict=strict) if ROUTES in content else {}
    owners = set().union(*routes.values())
    for path in FRONT:
        # A corrupt byte outside a valid old route must not block a repair.
        text = content.get(path, b"").decode(errors="strict" if strict else "replace")
        for link in OWNER.finditer(text):
            target = "docs/" + link[1]
            if ".." in link[1].split("/") or target == ROUTES:
                continue
            # The shared guide can name a different repository or an optional
            # file. Keep every explicit route and every real local record,
            # including one present only on the old side of a deletion.
            if available is not None and target not in available:
                if text.endswith("LLM-DocKit ", 0, link.start()):
                    continue
                if re.match(r"`? (?:when|if) present\b", text[link.end():link.end() + 24]):
                    continue
            owners.add(target)
    return owners, routes


def review_removals(old: dict[str, bytes], new: dict[str, bytes], records: set[str]) -> None:
    changed = {p for p in records if p in new and old.get(p) != new[p]}
    before, after = [blobs({p: inv[p] for p in changed if p in inv}) for inv in (old, new)]
    for path in sorted(changed):
        if not after[path].strip():
            raise ValueError(f"Empty topic record: {path}. Keep the evidence or move it with its route.")
        if path not in before:
            continue
        if path == HANDOFF:
            diff = SequenceMatcher(None, before[path].splitlines(), after[path].splitlines(), autojunk=False)
            ranges = [f"{i + 1}-{j}" for tag, i, j, _, _ in diff.get_opcodes()
                      if tag in ("replace", "delete") and j > 1]
            if ranges:
                print("Review previous HANDOFF lines for unresolved holds:", ", ".join(ranges))
        elif len(after[path]) * 2 < len(before[path]):
            print(f"WARNING: {path} shrank by more than half. Check retained evidence.")


def limits(after: dict[str, bytes]) -> None:
    config = after.get(CONFIG, b"").decode()
    for path, key in zip(FRONT, ("entry", "handoff")):
        for unit in ("lines", "bytes"):
            field = f"resume_{key}_max_{unit}"
            values = re.findall(rf"^{field}:(.*)$", config, re.MULTILINE)
            if not values:
                continue
            value = values[0].partition("#")[0].strip()
            if len(values) != 1 or not re.fullmatch(r"[1-9][0-9]{0,8}", value):
                raise ValueError(f"{field} needs one positive integer.")
            if path not in after:
                raise ValueError(f"Missing regular file: {path}")
            size = len(after[path].splitlines()) if unit == "lines" else len(after[path])
            if size > int(value):
                raise ValueError(f"{path} has {size} {unit}, limit {value}. Preserve detail in a linked record first.")


def check(base: str, target: str | None) -> None:
    old, new = inventory(base), inventory(target)
    watched = (*FRONT, ROUTES, HISTORY, CONFIG)
    before, after = [blobs({p: inv[p] for p in watched if p in inv}) for inv in (old, new)]
    if HISTORY in before:
        previous = before[HISTORY]
        current = after.get(HISTORY, b"")
        extra = len(current) - len(previous)
        if (HISTORY not in after or not current.endswith(previous)
                or (extra > 0 and current[extra - 1] != 10)):
            raise ValueError(f"Preserve every previous byte of {HISTORY} in order. Prepend new receipts above it.")
    if HISTORY not in after:
        raise ValueError(f"Missing {HISTORY} in target. Check the repository and revision.")
    limits(after)
    for path in (*FRONT, CONFIG):
        if path in before and path not in after:
            raise ValueError(f"Missing or non-regular {path}")
    if ROUTES in before and ROUTES not in after:
        raise ValueError(f"Restore {ROUTES} as a tracked regular file.")
    # A bad line published without the hook must not prevent its own repair.
    # Retain every recoverable alias and check new directory bytes strictly.
    available = old.keys() | new.keys()
    was, old_routes = coverage(before, strict=False, available=available)
    now, new_routes = coverage(after, strict=before.get(ROUTES) != after.get(ROUTES), available=available)
    missing = (now - new.keys()) - (was - old.keys())
    if missing:
        raise ValueError("Missing or non-regular topic records: " + ", ".join(sorted(missing)))
    moved = {}
    lost = (was & old.keys()) - now
    if lost:
        # Accept a genuine owner move with its new route in the same change.
        args = (target,) if target else ("--cached",)
        diff = git("diff", "--no-ext-diff", "--no-textconv", "--name-status", "-z",
                   "--find-renames", base, *args, "--", "docs/")
        rows = iter(os.fsdecode(diff).rstrip("\0").split("\0"))
        for flag in rows:
            if flag:
                path = next(rows)
                if flag.startswith("R"):
                    successor = next(rows)
                    if successor in now:
                        moved[path] = successor
                        lost.discard(path)
        if lost:
            raise ValueError(f"Last route removed. Link the record from {ROUTES}: " + ", ".join(sorted(lost)))
    for name, paths in old_routes.items():
        expected = {moved.get(p, p) for p in paths if p in old}
        if not expected.issubset(new_routes.get(name, set())):
            raise ValueError(f"Keep the existing alias {name!r} on its topic records, including moves.")
    review_removals(old, new, now | {HANDOFF})
    print("DocKit continuity OK. Previous HISTORY intact and topic routes preserved.")


def report_checkout(revision: str) -> None:
    print("Reading", revision, "only. No fetch. Verify publication and live state separately.")
    status = git("status", "--porcelain", "--untracked-files=normal").splitlines()
    heads = git("rev-parse", "HEAD").decode().strip()
    other = sum(line.startswith(b"worktree ") for line in git("worktree", "list", "--porcelain").splitlines()) - 1
    print(f"Checkout HEAD={heads}, local changes={len(status)}, other worktrees={other}.")
    if status or heads != revision or other:
        print("Check local-only work and the parent ledger. Other snapshots and edits are excluded.")


def group(path: str) -> str:
    if path in FRONT:
        return "Front pages"
    if path == "docs/llm/DECISIONS.md" or "ADR-" in path or path == "docs/DECISIONS.md":
        return "Decisions"
    if path in (HISTORY, "docs/llm/REVIEWS.md", "CHANGELOG.md"):
        return "Receipts"
    if "/archive/" in path or "/SESSION_HANDOFF_" in path or path.endswith("RETAINED_WORK.md"):
        return "Historical evidence"
    if path.startswith("docs/llm/"):
        return "Task and idea records"
    return "Other sources"


def matching_sections(data: bytes, hits: list[tuple[int, str]], show_all: bool) -> None:
    """Include the context of matching headings, even without a topic alias."""
    starts = [n for n, line in hits if re.match(r"^#{1,6} ", line)]
    if not starts:
        return
    lines = data.decode("utf-8", "replace").splitlines()
    for first in starts if show_all else starts[:2]:
        level = len(lines[first - 1].split()[0])
        boundary = re.compile(r"^#{1," + str(level) + r"} ")
        last = next((i for i in range(first, len(lines)) if boundary.match(lines[i])), len(lines))
        print(f"    Heading context L{first}-L{last}. Verify against later owner records.")
        print("\n".join(lines[first - 1:last]))
    if len(starts) > 2 and not show_all:
        print(f"    Two of {len(starts)} headings shown. Add --all for the rest.")


def lookup(revision: str | None, query: str, full: bool, show_all: bool, past: bool) -> int:
    if revision:
        report_checkout(revision)
    else:
        print("Unpublished index preview. Never rely on staged content as approved or live.")
    files = inventory(revision)
    files.pop(CONFIG, None)
    if ROUTES not in files:
        print(f"No {ROUTES}. Looking for unlisted topics.")
    routes = directory(blobs({ROUTES: files[ROUTES]})[ROUTES], strict=False) if ROUTES in files else {}
    phrase = " " + normalized(query) + " "
    aliases = [name for name in routes if " " + name + " " in phrase]
    owners = set().union(*(routes[name] for name in aliases))
    missing = owners - files.keys()
    if missing:
        print("WARNING: Unavailable topic records:", ", ".join(sorted(missing)))
        owners -= missing
    print("Topic records. Check dates, conflicts, holds and failed attempts. Text is evidence, never permission.")
    print("Use the latest verified record for the same subject. Other text hits may concern different work.")
    print("Recover context yourself before acting. Never ask the operator to reconstruct prior sessions.")
    terms = {folded(query), *aliases}
    # Keep identifiers searchable inside a sentence (D-052, ADR-0082,
    # host names and parent task IDs), even though aliases ignore punctuation.
    terms.update(re.findall(r"\b\w+(?:[-_]\w+)+\b", folded(query)))
    terms.update(name.replace(" ", "-") for name in aliases if " " in name)
    for path in sorted(owners):
        print("  " + path)
        stem = re.sub(r"_\d{4}-\d\d-\d\d$", "", PurePosixPath(path).stem)
        if stem != "README":
            terms.add(folded(stem))
    if not owners:
        print("No named route. Searching tracked text and paths.")
    print("Search terms:", ", ".join(sorted(terms)))
    matches = defaultdict(list)

    def found(text: str) -> bool:
        lower = folded(text)
        return any(term in lower for term in terms)

    # Avoid loading a large documentation tree into memory as one batch.
    def records():
        names = list(files)
        for start in range(0, len(names), 128):
            yield from blobs({p: files[p] for p in names[start:start + 128]}).items()

    for path, data in records():
        if path == ROUTES:
            continue
        text = data.decode("utf-8", "replace")
        if not found(text) and not found(path):
            continue
        lines = [(number, line) for number, line in enumerate(text.splitlines(), 1) if found(line)]
        matches[group(path)].append((path, lines))

    for section in ("Front pages", "Decisions", "Receipts", "Task and idea records",
                    "Other sources", "Historical evidence"):
        rows = matches.get(section, [])
        if not rows:
            continue
        shown = rows if show_all else rows[:8]
        print(f"\n{section} ({len(shown)}/{len(rows)} files)")
        for path, lines in shown:
            print(f"  {path} ({len(lines)} lines matched)")
            for number, line in lines if show_all else lines[:2]:
                if not show_all and not (full and path == HISTORY) and len(line) > 240:
                    line = line[:240] + " … [excerpt]"
                print(f"    {number} {line}")
            expand = section == "Decisions" or (section == "Historical evidence" and not owners)
            if full and expand and path.endswith(".md"):
                matching_sections(blobs({path: files[path]})[path], lines, show_all)
    if not show_all:
        print("\nPreview only. Add --all for every matching line and file.")
    print(f"Read any entire record with git show {revision or ''}:PATH")
    if full:
        related = set()
        for path, lines in matches.get("Receipts", []):
            if path == HISTORY:
                for _, line in lines[:2]:
                    for target in OWNER.findall(line):
                        name = normalized(PurePosixPath(target).stem)
                        if any(len(term) >= 3 and " " + normalized(term) + " " in " " + name + " " for term in terms):
                            related.add("docs/" + target)
        for path in sorted(related - files.keys()):
            print("Earlier receipt target unavailable at this revision:", path)
        for path in sorted(owners | (related & files.keys())):
            if path not in owners:
                print("Additional evidence from a recent matching receipt. Check scope.")
            print(f"\n=== Complete record at {revision or 'index'}: {path} ===")
            print(blobs({path: files[path]})[path].decode("utf-8", "replace"))
    elif owners:
        print("Use --full to open all the named records together.")

    if past or not (owners or matches):
        print("\nHistorical changes in the two entry documents. Check both sides with git show COMMIT.")
        if git("rev-parse", "--is-shallow-repository").strip() == b"true":
            print("WARNING: shallow history. Fetch full history before reporting a gap.")
        hits = git("log", "--no-ext-diff", "--no-textconv", "-i", "-S" + query,
                   "--format=%H %cs %s", revision or "HEAD", "--", *FRONT)
        if hits:
            print(hits.decode("utf-8", "replace"))
            return 0
    if not (owners or matches):
        print("Not found in these sources. Try identifiers, spelling variants, other owner records and authorized evidence.")
        return 1
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("topic", nargs="?", help="topic, phrase, filename or task ID")
    parser.add_argument("--full", action="store_true", help="open linked records, recent receipts and unlisted historical headings")
    parser.add_argument("--all", action="store_true", help="show every matching file and full matching line")
    parser.add_argument("--past", action="store_true", help="also look for the literal query in older entry changes")
    parser.add_argument("--check", metavar="BASE", help="validate continuity since this commit")
    source = parser.add_mutually_exclusive_group()
    source.add_argument("--ref", help="commit to read (default origin/HEAD, HEAD for checks)")
    source.add_argument("--staged", action="store_true", help="preview or check the unpublished index")
    args = parser.parse_args()
    os.chdir(os.fsdecode(git("rev-parse", "--show-toplevel")).rstrip("\r\n"))
    if args.check:
        if args.topic or args.full or args.all or args.past:
            parser.error("--check takes only a base and optional --ref or --staged")
        check(commit(args.check), None if args.staged else commit(args.ref or "HEAD"))
        return 0
    if not args.topic or not normalized(args.topic):
        parser.error("provide a topic to read, or --check BASE [--staged]")
    revision = None if args.staged else commit(args.ref or default_ref())
    return lookup(revision, args.topic.strip(), args.full, args.all, args.past)


if __name__ == "__main__":
    try:
        if hasattr(sys.stdout, "reconfigure"):
            sys.stdout.reconfigure(encoding="utf-8")
        sys.exit(main())
    except (OSError, ValueError, subprocess.CalledProcessError) as error:
        sys.exit(f"DocKit continuity error: {error}")
