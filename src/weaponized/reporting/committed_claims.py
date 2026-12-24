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
