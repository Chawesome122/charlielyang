"""Figures must not depend on fonts that only one machine has."""

import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def test_scripts_started_in_the_repository_use_the_bundled_font():
    code = "import matplotlib as m; from matplotlib import font_manager as f; print(m.rcParams['font.family'], f.findfont('DejaVu Sans'))"
    out = subprocess.run([sys.executable, "-c", code], cwd=ROOT, capture_output=True, text=True, check=True).stdout
    assert out.startswith("['DejaVu Sans']") and "mpl-data" in out


def test_no_output_figure_embeds_another_text_font():
    allowed = (b"DejaVu", b"Cmr10", b"Cmmi10", b"Cmsy10", b"Cmex10", b"STIX")
    for path in sorted((ROOT / "outputs").rglob("*.pdf")):
        names = [line.split(b"/BaseFont /")[1].split()[0] for line in path.read_bytes().split(b"\n") if b"/BaseFont /" in line]
        assert all(any(a in n for a in allowed) for n in names), (path, names)
