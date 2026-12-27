"""Build the manuscript with verified auxiliary-file and final-log convergence."""
from pathlib import Path

from build_proof_packet import check, write
from weaponized.reporting.latex import build_manuscript


if __name__ == "__main__":
    root = Path(__file__).resolve().parents[1]
    reports = {name: build_manuscript(root, name=name) for name in ("main", "revised_paper", "revised_supplement")}   # the supplement reads the numbering of the paper
    write(root)      # the packet copies the two and takes their numbers
    reports["proof_packet"] = build_manuscript(root, name="proof_packet")
    if check(root):
        raise SystemExit(f"Numbers in the packet differ from the paper: {check(root)}")
    print({name: {"passed": r["passed"], "passes": len(r["passes"])} for name, r in reports.items()})
    raise SystemExit(not all(r["passed"] for r in reports.values()))
