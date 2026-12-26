"""Check the claim register against the evidence beside it. This code only reads."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path
import re
import subprocess

REGISTER = "manuscript/claims.json"
FIELDS = {"claim", "classification", "evidence", "sha256"}


def check_register(claims, read) -> dict:
    """`read(path)` returns the bytes of an evidence file or raises FileNotFoundError."""
    problems = []
    if not isinstance(claims, list) or not claims:
        return dict(passed=False, claims=0, distinct_evidence_files=0, problems=[dict(problem="the claim register is empty or not a list")])
    for position, claim in enumerate(claims):
        if set(claim) != FIELDS:
            problems.append(dict(position=position, problem="unexpected fields"))
            continue
        path, digest = claim["evidence"], claim["sha256"]
        row = dict(position=position, evidence=path)
        if Path(path).is_absolute() or ".." in Path(path).parts:
            problems.append(row | dict(problem="evidence lies outside the repository"))
        elif not isinstance(digest, str) or not re.fullmatch("[0-9a-f]{64}", digest):
            problems.append(row | dict(problem="malformed digest"))
        else:
            try:
                found = hashlib.sha256(read(path)).hexdigest()
            except FileNotFoundError:
                problems.append(row | dict(problem="evidence is missing"))
                continue
            if found != digest:
                problems.append(row | dict(problem="digest does not match the evidence", registered=digest, found=found))
    return dict(passed=not problems, claims=len(claims), distinct_evidence_files=len({c.get("evidence") for c in claims}), problems=problems)


def check_working_tree(root: Path) -> dict:
    root = Path(root)
    return check_register(json.loads((root/REGISTER).read_text()), lambda path: (root/path).read_bytes())


def check_commit(root: Path, revision: str = "HEAD") -> dict:
    """The same check on files as committed, so later edits or a rebuild cannot hide a stale digest."""
    def read(path):
        shown = subprocess.run(["git", "show", f"{revision}:{path}"], cwd=root, capture_output=True)
        if shown.returncode:
            raise FileNotFoundError(path)
        return shown.stdout
    return check_register(json.loads(read(REGISTER)), read) | dict(revision=revision)


MANIFEST = "outputs/run_manifest.json"


def committed_files(root: Path, revision: str = "HEAD") -> dict:
    """SHA256 of every file in a commit, read from the object store and not from the working tree."""
    listing = subprocess.run(["git", "ls-tree", "-r", "-z", revision], cwd=root, capture_output=True, check=True).stdout
    entries = []
    for row in listing.split(b"\0"):
        if row:
            head, path = row.split(b"\t", 1)
            if head.split()[1] == b"blob":
                entries.append((head.split()[2], path.decode()))
    out = {}
    with subprocess.Popen(["git", "cat-file", "--batch"], cwd=root, stdin=subprocess.PIPE, stdout=subprocess.PIPE) as batch:
        for blob, path in entries:
            batch.stdin.write(blob + b"\n")
            batch.stdin.flush()
            left = int(batch.stdout.readline().split()[2])
            digest = hashlib.sha256()
            while left:
                part = batch.stdout.read(min(left, 1 << 20))
                digest.update(part)
                left -= len(part)
            batch.stdout.read(1)
            out[path] = digest.hexdigest()
        batch.stdin.close()
    return out


def left_out(path: str) -> bool:
    """What the release manifest does not list: logs, leftovers of LaTeX, and manifests, of which the current one cannot hold its own digest."""
    return Path(path).name == Path(MANIFEST).name or Path(path).suffix in {".aux", ".log", ".out", ".fls", ".fdb_latexmk", ".blg", ".bbl", ".toc"}


def check_manifest(registered: dict, found: dict) -> dict:
    """Compare the release manifest with every file of the release. A file that is listed and not present is reported, never assumed."""
    changed = sorted(p for p, digest in registered.items() if p in found and found[p] != digest)
    absent = sorted(p for p in registered if p not in found)
    unlisted = sorted(p for p in found if p not in registered and not left_out(p))
    return dict(passed=bool(registered) and not changed and not unlisted, listed=len(registered), matched=len(registered) - len(changed) - len(absent),
                changed=changed, listed_but_not_in_release=absent, unlisted=unlisted)


def check_release(root: Path, revision: str = "HEAD") -> dict:
    """Every file named in the committed manifest against the bytes in the same commit."""
    found = committed_files(root, revision)
    shown = subprocess.run(["git", "show", f"{revision}:{MANIFEST}"], cwd=root, capture_output=True, check=True).stdout
    return check_manifest(json.loads(shown)["file_sha256"], found) | dict(revision=revision)
