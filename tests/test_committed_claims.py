"""A stale claim register must be seen in a fresh checkout, before a rebuild replaces it."""

import hashlib
import importlib.util
import json
from pathlib import Path
import shutil
import subprocess
import sys

import pytest

from weaponized.reporting.committed_claims import MANIFEST, check_commit, check_register, check_release, check_working_tree

ROOT = Path(__file__).resolve().parents[1]
STALE = "a8442c4"   # the release whose container run failed on this digest


def has_commit(name):
    return shutil.which("git") and subprocess.run(["git", "cat-file", "-e", f"{name}^{{commit}}"], cwd=ROOT, capture_output=True).returncode == 0


def load(name):
    spec = importlib.util.spec_from_file_location(name, ROOT/f"scripts/{name}.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def small_repository(folder, digest=None):
    (folder/"manuscript").mkdir(parents=True)
    (folder/"evidence.csv").write_text("a,b\n1,2\n")
    digest = digest or hashlib.sha256((folder/"evidence.csv").read_bytes()).hexdigest()
    (folder/"manuscript/claims.json").write_text(json.dumps([dict(claim="c", classification="x", evidence="evidence.csv", sha256=digest)]))
    return folder


def test_edit_after_the_register_was_written_is_reported_and_not_repaired(tmp_path):
    root = small_repository(tmp_path/"r")
    assert check_working_tree(root)["passed"]
    register = (root/"manuscript/claims.json").read_bytes()
    (root/"evidence.csv").write_text("a,b\n1,3\n")
    result = check_working_tree(root)
    assert not result["passed"] and result["problems"][0]["evidence"] == "evidence.csv"
    assert (root/"manuscript/claims.json").read_bytes() == register


@pytest.mark.parametrize("change, problem", [
    (dict(evidence="../outside.csv"), "outside"), (dict(evidence="absent.csv"), "missing"), (dict(sha256="abc"), "malformed"), (dict(extra=1), "unexpected fields")])
def test_other_defects_are_reported(tmp_path, change, problem):
    root = small_repository(tmp_path/"r")
    claims = json.loads((root/"manuscript/claims.json").read_text())
    claims[0].update(change)
    result = check_register(claims, lambda p: (root/p).read_bytes())
    assert not result["passed"] and problem in result["problems"][0]["problem"]


def test_an_empty_register_does_not_pass():
    assert not check_register([], lambda p: b"")["passed"]


def test_the_historical_failure_is_found_from_its_commit():
    if not has_commit(STALE):
        pytest.skip("this copy has no Git history")
    result = check_commit(ROOT, STALE)
    assert [p["evidence"] for p in result["problems"]] == ["metadata/empirical_state_bridge.csv"]


def test_the_current_commit_validates_its_own_register():
    """Reads committed files, so neither a rebuild in this run nor a local edit can hide a stale digest."""
    if has_commit("HEAD"):
        assert check_commit(ROOT)["problems"] == []
    else:   # disconnected image: the pipeline checked the copied files before its first step
        run = json.loads((ROOT/".cache/replication_progress.json").read_text())
        assert run["claims_before"]["problems"] == []


def test_both_pipelines_check_before_they_rebuild():
    pipeline = (ROOT/"scripts/replicate.py").read_text()
    body = pipeline[pipeline.index("def main"):]
    assert body.index('claim_check("before any rebuild"') < body.index("subprocess.run([sys.executable, *command]")
    assert 'and claims_before["passed"]' in body and 'passed &= claims_after["passed"]' in body
    container = (ROOT/"scripts/container_extension_check.py").read_text()
    assert container.index("committed = check_working_tree(ROOT)") < container.index('"scripts/replicate.py"], cwd=ROOT')
    assert "and committed['passed']" in container


def test_each_run_gets_its_own_log_folder(tmp_path, monkeypatch):
    replicate = load("replicate")
    monkeypatch.setattr(replicate, "ROOT", tmp_path)
    first, second = replicate.new_log_folder(), replicate.new_log_folder()
    assert first != second and first.parent == tmp_path/"outputs/diagnostics/replication_runs"


def test_earlier_logs_are_no_longer_a_write_target():
    for path in ("scripts/replicate.py", "src/weaponized/reporting/latex.py"):
        code = "\n".join(line.split("#")[0] for line in (ROOT/path).read_text().splitlines())
        assert 'outputs/diagnostics/replication_logs"' not in code and 'f"replication_logs/' not in code


def test_no_historical_log_is_deleted():
    if not has_commit("63b12d8"):
        pytest.skip("this copy has no Git history")
    names = subprocess.run(["git", "ls-tree", "-r", "--name-only", "63b12d8", "--", "outputs/diagnostics", "docs/handoffs", "audit"], cwd=ROOT, capture_output=True, text=True, check=True).stdout.splitlines()
    assert len(names) > 1000 and [n for n in names if not (ROOT/n).exists()] == []


def test_command_line_exit_code():
    if not has_commit(STALE):
        pytest.skip("this copy has no Git history")
    assert subprocess.run([sys.executable, "scripts/check_committed_claims.py", "--revision", STALE], cwd=ROOT, capture_output=True).returncode == 1


def _repository(folder, files):
    for path, text in files.items():
        (folder/path).parent.mkdir(parents=True, exist_ok=True)
        (folder/path).write_text(text)
    for command in (["init", "-q"], ["add", "-A"], ["-c", "user.name=t", "-c", "user.email=t@example.invalid", "commit", "-qm", "x"]):
        subprocess.run(["git", *command], cwd=folder, check=True)


@pytest.mark.skipif(not shutil.which("git"), reason="needs git")
def test_release_manifest_is_compared_with_committed_bytes(tmp_path):
    files = {"outputs/a.csv": "1\n", "manuscript/p.tex": "text\n"}
    digest = {p: hashlib.sha256(t.encode()).hexdigest() for p, t in files.items()}

    def result(name, change, registered=digest):
        folder = tmp_path/name
        folder.mkdir()
        _repository(folder, files | change | {MANIFEST: json.dumps(dict(file_sha256=registered))})
        for path in files:
            (folder/path).write_text(files[path])   # a clean working copy must not hide what was committed
        return check_release(folder)

    assert result("clean", {})["passed"]
    assert result("stale", {"outputs/a.csv": "2\n"})["changed"] == ["outputs/a.csv"]
    assert result("added", {"outputs/b.csv": "2\n"})["unlisted"] == ["outputs/b.csv"]
    outside = result("outside", {"certificates/c.json": "{}\n", "NOTES.md": "x\n", "outputs/run.log": "x\n", "outputs/old/run_manifest.json": "{}\n"})
    assert outside["unlisted"] == ["NOTES.md", "certificates/c.json"] and not outside["passed"]        # no folder is exempt. Logs and older manifests are
    gone = result("absent", {}, digest | {"data/raw/x.pdf": "0" * 64})
    assert gone["listed_but_not_in_release"] == ["data/raw/x.pdf"] and gone["passed"]
    assert not result("empty", {}, {})["passed"]
