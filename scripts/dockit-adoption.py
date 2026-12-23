#!/usr/bin/env python3
"""Compare a DocKit adopter with the central template. Never run project code."""

from __future__ import annotations

import argparse
import hashlib
import io
import json
from pathlib import Path
import re
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
STAMP = ".dockit-version.json"
PRESERVE = ".dockit-preserve"
ENTRY = "LLM_START_HERE.md"
MANIFEST = "docs/version-sync-manifest.yml"
CONFIG = ".dockit-config.yml"
VERSION = re.compile(r"[0-9]{1,9}\.[0-9]{1,9}\.[0-9]{1,9}")
OID = re.compile(r"[0-9a-f]{40}(?:[0-9a-f]{24})?")
MARKER = re.compile(rb"<!-- doc-version: [0-9]+\.[0-9]+\.[0-9]+ -->")


def read(root: Path, name: str, *, optional: bool = False) -> bytes:
    target = root / name
    if not target.is_relative_to(root) or target.resolve() != target or target.is_symlink():
        raise ValueError(f"unsafe managed path {name}")
    if optional and not target.exists():
        return b""
    if not target.is_file() or target.stat().st_size > 16 * 1024 * 1024:
        raise ValueError(f"expected regular file <=16 MiB at {name}")
    return target.read_bytes().replace(b"\r\n", b"\n")


def managed() -> dict[str, str]:
    text = read(ROOT, "dockit-sync-manifest.yml").decode()
    files = dict(re.findall(r"^- path: ([\w./-]+) +(strategy: (?:copy|yaml-merge)) *$", text, re.M))
    expected = re.findall(r"^ *- +path:.*strategy: *(?:copy|yaml-merge) *$", text, re.M)
    if not files or len(files) != len(expected):
        raise ValueError("unrecognized central sync manifest")
    return files


def exceptions(project: Path) -> set[str]:
    rows = read(project, PRESERVE, optional=True).decode().splitlines()
    keep = {line.strip() for line in rows if line.strip() and not line.startswith("#")}
    if keep - managed().keys():
        raise ValueError(f"{PRESERVE} accepts only exact copy or yaml-merge paths")
    return keep


def policy(project: Path) -> tuple[bool, set[str]]:
    config = read(project, CONFIG, optional=True).decode()
    modes = []
    excluded = set()
    in_entry = False
    listing = False
    for raw in config.splitlines():
        line = raw.partition("#")[0].rstrip()
        if not line:
            continue
        if not line.startswith(" "):
            if line.startswith("adoption_mode:"):
                modes.append(line.partition(":")[2].strip().strip("\"'"))
            if line.startswith("exclude_sections:") and line != "exclude_sections:":
                raise ValueError(f"use a block list for exclude_sections in {CONFIG}")
            listing = line == "exclude_sections:"
            in_entry = False
        elif listing and line.lstrip().startswith("- "):
            if in_entry:
                key = line.lstrip()[2:].strip().strip("\"'")
                if not re.fullmatch(r"[\w-]+", key):
                    raise ValueError(f"invalid excluded section in {CONFIG}")
                excluded.add(key)
        elif listing:
            name = line.strip()
            if not re.fullmatch(r"[\w./-]+:", name):
                raise ValueError(f"use an unquoted filename and block list in {CONFIG}")
            in_entry = name == ENTRY + ":"
    if modes not in ([], ["full"], ["partial"]):
        raise ValueError(f"invalid or ambiguous adoption_mode in {CONFIG}")
    return modes == ["partial"], excluded


def blocks(data: bytes) -> list[tuple[str, bytes]]:
    pairs = re.findall(rb"^<!-- DOCKIT-TEMPLATE:START ([\w-]+) -->\n(.*?)^<!-- DOCKIT-TEMPLATE:END \1 -->$",
                       data, re.M | re.S)
    return [(name.decode(), body) for name, body in pairs]


def sections(data: bytes, *, partial: bool = False) -> dict[str, bytes]:
    result = dict(blocks(data))
    if (not result and not partial) or any(
            len(re.findall(rb"^<!-- DOCKIT-TEMPLATE:" + mark + rb" ", data, re.M)) != len(result)
            for mark in (b"START", b"END")):
        raise ValueError(f"check missing, nested, duplicate or unpaired sections in {ENTRY}")
    return result


def canonical(data: bytes) -> bytes:
    return b"\n".join(line.rstrip(b" \t") for line in data.split(b"\n")).rstrip(b"\n")


def targets(data: bytes) -> set[tuple[bytes, bytes]]:
    return set(re.findall(rb"^ *- path: *(\S+) +marker: *([\w-]+)", data, re.M))


def compare(project: Path) -> dict:
    version = read(ROOT, "VERSION").decode().strip()
    if not VERSION.fullmatch(version):
        raise ValueError("invalid toolkit version")
    keep = exceptions(project)
    partial, excluded = policy(project)
    expected, actual = sections(read(ROOT, ENTRY)), sections(read(project, ENTRY), partial=partial)
    hashes = {}
    mismatches = []
    for key, body in sorted(expected.items()):
        if key in excluded or (partial and key not in actual):
            continue
        if key not in actual or canonical(actual[key]) != canonical(body):
            mismatches.append(ENTRY + ":" + key)
        hashes[ENTRY + ":" + key] = hashlib.sha256(canonical(body)).hexdigest()
    for path in sorted(managed().keys() - keep):
        template = read(ROOT, path)
        adopter = read(project, path, optional=True)
        if path == MANIFEST:
            if not targets(template) or not targets(template) <= targets(adopter):
                mismatches.append(path)
            template = repr(sorted(targets(template))).encode()
        else:
            if path.endswith(".md"):
                template = MARKER.sub(b"<!-- doc-version -->", template)
                adopter = MARKER.sub(b"<!-- doc-version -->", adopter)
            if template != adopter or not (project / path).is_file():
                mismatches.append(path)
        hashes[path] = hashlib.sha256(template).hexdigest()
    if mismatches:
        raise ValueError("managed content differs: " + ", ".join(mismatches))
    return {"schema": 1, "version": version, "mode": "partial" if partial else "full",
            "owner_files": sorted(keep), "excluded_sections": sorted(excluded),
            "managed_sha256": hashlib.sha256(json.dumps(hashes, sort_keys=True).encode()).hexdigest()}


def stamp(project: Path) -> dict:
    record = json.loads(read(project, STAMP))
    fields = {"schema", "version", "mode", "source", "managed_sha256", "owner_files", "excluded_sections"}
    if (not isinstance(record, dict) or set(record) != fields or record["schema"] != 1
            or record["mode"] not in ("full", "partial")
            or not isinstance(record["version"], str) or not VERSION.fullmatch(record["version"])
            or not isinstance(record["source"], str) or not OID.fullmatch(record["source"])
            or not re.fullmatch("[0-9a-f]{64}", str(record["managed_sha256"]))
            or any(not isinstance(record[key], list) or not all(isinstance(s, str) for s in record[key])
                   for key in ("owner_files", "excluded_sections"))):
        raise ValueError("invalid adoption record")
    return record


def check(project: Path) -> dict:
    record = stamp(project)
    current = read(ROOT, "VERSION").decode().strip()
    if not VERSION.fullmatch(current):
        raise ValueError("invalid central version")
    recorded = record["version"]
    if current != recorded:
        status = "behind" if tuple(map(int, recorded.split("."))) < tuple(map(int, current.split("."))) else "ahead"
    else:
        try:
            verified = compare(project)
        except ValueError as error:
            return dict(status="drifted", adopted=recorded, central=current, reason=str(error))
        status = "current" if record == dict(verified, source=record["source"]) else "drifted"
    return dict(status=status, adopted=recorded, central=current, mode=record.get("mode"),
                source=record["source"], owner_files=record.get("owner_files"))


def git(*args: str, payload: bytes | None = None) -> bytes:
    return subprocess.check_output(["git", "--no-optional-locks", "--no-replace-objects",
                                    "-C", str(ROOT), *args], input=payload)


def clean_source() -> str:
    rev = git("rev-parse", "HEAD").decode().strip()
    if git("status", "--porcelain", "--untracked-files=normal"):
        raise ValueError("use a clean central checkout to record a sync")
    return rev


def source_record(project: Path) -> dict:
    return dict(compare(project), source=clean_source())


def comparable(path: str, data: bytes) -> bytes:
    data = data.replace(b"\r\n", b"\n")
    return MARKER.sub(b"<!-- doc-version -->", data) if path.endswith(".md") else data


def conflicts(project: Path, selected: set[str], selectors: str = "") -> list[str]:
    """Only replace known template copies. A clone's private state is not ownership."""
    check = {}
    for path in sorted(selected):
        data = read(project, path, optional=True)
        if path in {ENTRY, MANIFEST} or not (project / path).exists():
            continue
        if comparable(path, data) != comparable(path, read(ROOT, path)):
            check[path] = comparable(path, data)
    changed_sections = {}
    if ENTRY in selected and (project / ENTRY).exists():
        expected = sections(read(ROOT, ENTRY))
        excluded = policy(project)[1]
        requested = selectors.splitlines()
        # Missing sections are valid on an older adopter. Ambiguous boundaries
        # can hide an edited inner block from even a single-section selector.
        for name, body in sections(read(project, ENTRY), partial=True).items():
            if (name not in expected or name in excluded or
                    (requested and ENTRY not in requested and ENTRY + ":" + name not in requested)):
                continue
            if canonical(body) != canonical(expected[name]):
                changed_sections[name] = canonical(body)
    if not check and not changed_sections:
        return []
    paths = set(check) | ({ENTRY} if changed_sections else set())
    history = git("log", "--no-renames", "--raw", "--format=", "--no-abbrev", "HEAD", "--", *sorted(paths))
    versions = {path: set() for path in paths}
    for line in history.splitlines():
        if line.startswith(b":"):
            meta, name = line.split(b"\t", 1)
            oid = meta.split()[3]
            if oid.strip(b"0") and name.decode() in versions:
                versions[name.decode()].add(oid)
    # A single batch also handles docs whose version marker belongs to the project.
    objects = sorted(set().union(*versions.values()))
    stream = io.BytesIO(git("cat-file", "--batch", payload=b"".join(k + b"\n" for k in objects)))
    known = {}
    for oid in objects:
        actual, kind, size = stream.readline().split()
        if actual != oid or kind != b"blob":
            raise ValueError("unexpected template object")
        known[oid] = stream.read(int(size))
        if stream.read(1) != b"\n":
            raise ValueError("incomplete template object")
    for oid in versions.get(ENTRY, ()):
        for name, body in blocks(known[oid].replace(b"\r\n", b"\n")):
            if name in changed_sections and canonical(body) == changed_sections[name]:
                del changed_sections[name]
        if not changed_sections:
            break
    unknown = [p for p, data in check.items()
               if not any(data == comparable(p, known[oid]) for oid in versions[p])]
    return unknown + [ENTRY + ":" + name for name in sorted(changed_sections)]


def preflight(project: Path, selectors: str, applying: bool) -> None:
    keep = exceptions(project)
    partial, excluded = policy(project)
    paths = set(managed()) | {ENTRY}
    if selectors:
        paths &= {line.split(":", 1)[0] for line in selectors.splitlines()}
    else:
        read(project, STAMP, optional=True)
        if (project / STAMP).exists():
            record = stamp(project)
            current = read(ROOT, "VERSION").decode().strip()
            if tuple(map(int, current.split("."))) < tuple(map(int, record["version"].split("."))):
                raise ValueError("project records a newer toolkit. Do not downgrade")
        if applying:
            clean_source()
    print("mode:" + ("partial" if partial else "full"))
    for name in sorted(keep):
        print(name)
    for key in sorted(excluded):
        print("exclude:" + key)
    for path in conflicts(project, paths - keep, selectors):
        print("conflict:" + path)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--project", type=Path, required=True)
    choice = parser.add_mutually_exclusive_group()
    choice.add_argument("--emit", action="store_true", help="print a record for the full sync transaction")
    choice.add_argument("--preflight", action="store_true", help="validate paths and list owner files")
    parser.add_argument("--selectors", default="", help=argparse.SUPPRESS)
    parser.add_argument("--applying", action="store_true", help=argparse.SUPPRESS)
    args = parser.parse_args()
    project = args.project.resolve(strict=True)
    if args.preflight:
        preflight(project, args.selectors, args.applying)
        return 0
    if args.emit:
        print(json.dumps(source_record(project), indent=2))
        return 0
    result = check(project)
    print(json.dumps(result))
    return 0 if result["status"] == "current" else 3


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (OSError, RuntimeError, subprocess.SubprocessError, ValueError) as error:
        print(f"DocKit adoption unverified: {error}", file=sys.stderr)
        sys.exit(1)
