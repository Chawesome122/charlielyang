"""Validate the claim register as it stands, before anything is rebuilt. Nothing is repaired here.

With --revision the files are read from a Git commit instead of the working folder.
With --release every file in the commit's own run manifest is compared too, so an output,
figure, table or manuscript that no longer matches its registered bytes is found.
With --out the result is saved. A mismatch gives exit code 1.
"""
import argparse
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/"src"))

from weaponized.reporting.committed_claims import check_commit, check_release, check_working_tree  # noqa: E402


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--revision")
    parser.add_argument("--release", action="store_true", help="also check the run manifest of the commit (HEAD unless --revision is given)")
    parser.add_argument("--out", type=Path)
    args = parser.parse_args()
    result = check_commit(ROOT, args.revision) if args.revision else check_working_tree(ROOT)
    if args.release:
        manifest = check_release(ROOT, args.revision or "HEAD")
        result = result | dict(manifest=manifest, passed=result["passed"] and manifest["passed"])
    text = json.dumps(result, indent=1)
    if args.out:
        (ROOT/args.out).write_text(text + "\n")
    print(text)
    return 0 if result["passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
