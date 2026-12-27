"""The packet for a mathematical reader repeats the paper word for word, and the candidate abstract is the paper's."""

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "src"), str(ROOT / "scripts")]

import build_proof_packet as packet  # noqa: E402

PAPER, SUPPLEMENT, PACKET = ((ROOT / f"manuscript/{n}.tex").read_text() for n in ("revised_paper", "revised_supplement", "proof_packet"))
LABEL = re.compile(r"(\\(?:eq)?ref){(?:[PS]-)?([^}]+)}")
COUNTER = re.compile(r"\\setcounter{(?:equation|theorem|corollary|table)}{\d+}(?:%\n)?")


def plain(text):
    return re.sub(r"\s+", " ", LABEL.sub(r"\1{\2}", COUNTER.sub("", text)))


def test_statements_and_proofs_are_the_paper_s():
    mine, sources = plain(PACKET), plain(PAPER) + plain(SUPPLEMENT)
    labels = ["thm:separate", "thm:erosion", "thm:forms", "thm:weak", "cor:turn", "cor:norm", "thm:baseline", "thm:Smany"]
    for label in labels:
        found = re.search(rf"\\begin{{(theorem|corollary)}}\[[^\]]*\]\\label{{{label}}}.*?\\end{{\1}}", mine)
        assert found and found.group(0) in sources, label
    for start in ("\\emph{(a) One optimum for", "\\emph{(b) Paths settle for", "\\emph{One norm for both players.}", "\\emph{Implicit function theorem.}", "\\emph{Existence.} Let"):
        piece = mine[mine.index(start):][:600]
        assert piece in sources, start


def test_the_packet_is_current():
    """Rebuilding it from the paper and supplement as they are gives the saved file."""
    saved = packet.TARGET.read_text()
    if all((ROOT / f"manuscript/{n}.aux").exists() for n in ("revised_paper", "revised_supplement")):
        try:
            assert packet.write(ROOT).replace("@@S@@", "") == saved
        finally:
            packet.TARGET.write_text(saved)
    pieces = [m.group(0) for m in re.finditer(r"\\begin{proof}.*?\\end{proof}", PACKET, re.S)]
    assert all(plain(p) in plain(PAPER) + plain(SUPPLEMENT) for p in pieces)


def test_numbers_agree_after_a_build():
    if (ROOT / "manuscript/proof_packet.aux").exists():
        assert packet.check(ROOT) == {}


def test_the_packet_claims_no_human_check():
    assert "no human has checked these proofs" in PACKET and "None of these results. The trade records" in PACKET


def test_candidate_abstract_is_the_paper_s():
    abstract = re.search(r"\\begin{abstract}(.*?)\\end{abstract}", PAPER, re.S).group(1).strip()
    page = (ROOT / "docs/submission_statements_template.md").read_text()
    assert "> " + abstract in page
    assert page.count("[author") >= 20 and "Not submitted, not approved" in page
