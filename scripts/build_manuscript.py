"""Build the manuscript with verified auxiliary-file and final-log convergence."""
from pathlib import Path

from weaponized.reporting.latex import build_manuscript


if __name__ == "__main__":
    root = Path(__file__).resolve().parents[1]
    reports = {name: build_manuscript(root, name=name) for name in ("main", "revised_paper", "revised_supplement")}   # the supplement reads the numbering of the paper
    print({name: {"passed": r["passed"], "passes": len(r["passes"])} for name, r in reports.items()})
    raise SystemExit(not all(r["passed"] for r in reports.values()))
