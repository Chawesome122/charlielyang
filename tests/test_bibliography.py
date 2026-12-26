"""The bibliography survives a rebuild. A release run once dropped four entries that had been added to the generated file by hand."""
import importlib.util
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MANUSCRIPT = ROOT / "manuscript"


def generated():
    spec = importlib.util.spec_from_file_location("build_citation_audit", ROOT / "scripts/build_citation_audit.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module.build()[1]


def keys(text):
    return re.findall(r"(?m)^@\w+\{([^,\s]+),", text)


def test_the_generated_bibliography_is_what_its_script_writes():
    assert (MANUSCRIPT / "references.bib").read_text() == generated()


def test_every_cited_key_has_one_entry_after_a_rebuild():
    known = keys(generated()) + keys((MANUSCRIPT / "primary_sources.bib").read_text())
    assert len(known) == len(set(known))
    for name in ("main", "revised_paper", "revised_supplement"):
        text = re.sub(r"(?<!\\\\)%.*", "", (MANUSCRIPT / f"{name}.tex").read_text())
        cited = {key.strip() for group in re.findall(r"\\cite[a-z]*\*?(?:\[[^\]]*\])*\{([^}]*)\}", text) for key in group.split(",")}
        assert cited and not cited - set(known), (name, sorted(cited - set(known)))
