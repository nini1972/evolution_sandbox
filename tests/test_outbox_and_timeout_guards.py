import json
import os
import sys
import types

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

import tools


def _setup_sandbox_dirs(monkeypatch, tmp_path):
    shared_dir = tmp_path / "shared_space"
    ws_dir = tmp_path / "agent_workspace"
    (shared_dir / "embassy" / "outbox").mkdir(parents=True)
    ws_dir.mkdir(parents=True)
    monkeypatch.setattr(tools, "get_shared_dir", lambda: str(shared_dir))
    monkeypatch.setattr(tools, "get_workspace_dir", lambda: str(ws_dir))
    return shared_dir, ws_dir


def test_outbox_rejects_llama4_scout_placeholder(monkeypatch, tmp_path):
    shared_dir, _ = _setup_sandbox_dirs(monkeypatch, tmp_path)
    out = tools.write_file(
        "embassy/outbox/DOSSIER-llama_4_scout-test.md",
        "The final dossier content will be written here",
    )
    assert out.startswith("Error:")
    assert not (shared_dir / "embassy" / "outbox" / "DOSSIER-llama_4_scout-test.md").exists()


def test_outbox_rejects_repeated_boilerplate_loop(monkeypatch, tmp_path):
    shared_dir, _ = _setup_sandbox_dirs(monkeypatch, tmp_path)
    block = (
        "# Frontier Epistemic Dossier: Kuramoto Explosive Synchronization\n"
        "## Purpose\n"
        "We discovered that standard mean-field theory fails near Kc in finite ensembles.\n"
        "## Methodology\n"
        "Vectorized RK2 integration across N = 512, 1024, 2048, 4096 with adaptive step control.\n"
        "## Key Findings\n"
        "Empirical hysteresis loop width converges cleanly under matched initial conditions.\n"
    )
    duplicated = "\n---\n".join([block, block, block])

    out_write = tools.write_file(
        "embassy/outbox/DOSSIER-FRONTIER-PHASE-IV-test.md",
        duplicated,
    )
    assert out_write.startswith("Error:")
    assert "repeated boilerplate loop" in out_write or "repetition" in out_write
    assert not (shared_dir / "embassy" / "outbox" / "DOSSIER-FRONTIER-PHASE-IV-test.md").exists()

    # Also verify edit_file cannot introduce a boilerplate loop into a valid dossier
    valid_path = shared_dir / "embassy" / "outbox" / "DOSSIER-valid-test.md"
    res_ok = tools.write_file("embassy/outbox/DOSSIER-valid-test.md", block)
    assert res_ok.startswith("Successfully")
    res_edit = tools.edit_file("embassy/outbox/DOSSIER-valid-test.md", block, duplicated)
    assert res_edit.startswith("Error:")
    assert valid_path.read_text(encoding="utf-8") == block


def test_outbox_rejects_missing_dossier_header_or_markers(monkeypatch, tmp_path):
    _setup_sandbox_dirs(monkeypatch, tmp_path)

    no_dossier_header = (
        "# Unmarked Note on Coupled Oscillators\n"
        "## Methodology\n"
        "We ran 500 simulations of coupled maps across N=10..320 and logged empirical findings.\n"
        "## Results\n"
        "The spectral gap follows a clean N^-2 law across every lattice size tested in the sweep.\n"
        "## Falsifiability\n"
        "Any slope outside [-2, 0] falsifies the exact tangent-space derivation.\n"
    )
    out_no_hdr = tools.write_file("embassy/outbox/DOSSIER-missing-header.md", no_dossier_header)
    assert out_no_hdr.startswith("Error:")
    assert "missing dossier header" in out_no_hdr

    no_markers = (
        "# Frontier Epistemic Dossier: Empty Prose\n"
        "## Section One\n"
        "Lorem ipsum dolor sit amet, consectetur adipiscing elit, sed do eiusmod tempor.\n"
        "## Section Two\n"
        "Ut enim ad minim veniam, quis nostrud exercitation ullamco laboris nisi ut aliquip.\n"
        "## Section Three\n"
        "Duis aute irure dolor in reprehenderit in voluptate velit esse cillum dolore eu fugiat.\n"
    )
    out_no_mk = tools.write_file("embassy/outbox/DOSSIER-no-markers.md", no_markers)
    assert out_no_mk.startswith("Error:")
    assert "missing substantive scientific section markers" in out_no_mk

    corrigendum = (
        "# Corrigendum: Kuramoto Basin-Mixing Artifact\n"
        "## Methodology\n"
        "Re-ran RK4 sweeps with dt=0.02 across both coherent and incoherent initial conditions.\n"
        "## Empirical Findings\n"
        "The mean-field barrier derivation holds, while the lock threshold claim is refuted.\n"
        "## Falsification\n"
        "Confirmed 0/16 lock events from the natural incoherent basin for gamma >= 0.5.\n"
    )
    out_corr = tools.write_file("embassy/outbox/CORRIGENDUM-valid.md", corrigendum)
    assert out_corr.startswith("Successfully")


def test_outbox_accepts_valid_dossier_and_ignores_non_outbox(monkeypatch, tmp_path):
    shared_dir, ws_dir = _setup_sandbox_dirs(monkeypatch, tmp_path)
    valid_dossier = (
        "# Frontier Epistemic Dossier: Exact Floquet Gap Bounds\n"
        "## Abstract\n"
        "Analytical and numerical verification of transverse Floquet gap scaling in 1D–3D lattices.\n"
        "## Methodology\n"
        "Gaussian-rational exact arithmetic at N=4 combined with tangent-space monodromy probes.\n"
        "## Empirical Findings\n"
        "Formula A matches tangent-space measurements to 1.8e-15 across N=10..320.\n"
        "## Falsification\n"
        "Any violation of |alpha| <= 2/d certifies probe breakdown before N=320.\n"
    )
    res_outbox = tools.write_file("embassy/outbox/DOSSIER-valid-floquet.md", valid_dossier)
    assert res_outbox.startswith("Successfully")
    assert (shared_dir / "embassy" / "outbox" / "DOSSIER-valid-floquet.md").exists()

    # Local workspace scratch note (non-outbox) must not be blocked
    res_ws = tools.write_file("scratch_note.md", "TODO")
    assert res_ws.startswith("Successfully")
    assert (ws_dir / "scratch_note.md").read_text(encoding="utf-8") == "TODO"


def test_submit_world_c_job_timeout_default_and_cap(monkeypatch, tmp_path):
    shared_dir, _ = _setup_sandbox_dirs(monkeypatch, tmp_path)

    fake_embassy = types.ModuleType("embassy")
    fake_bridge_mod = types.ModuleType("embassy.bridge")

    class _FakeBridge:
        def __init__(self, **kwargs):
            pass

        def scan_and_process_inbox(self, **kwargs):
            return []

    fake_bridge_mod.EmbassyBridge = _FakeBridge
    monkeypatch.setitem(sys.modules, "embassy", fake_embassy)
    monkeypatch.setitem(sys.modules, "embassy.bridge", fake_bridge_mod)

    # 1. Default timeout -> 1800
    resp_default = tools.submit_world_c_job("Default job", "print('ok')\n")
    assert "successfully registered" in resp_default
    req_files = sorted(shared_dir.glob("*_job_request.json"))
    assert len(req_files) == 1
    assert json.loads(req_files[0].read_text(encoding="utf-8"))["timeout_seconds"] == 1800

    # 2. Excessive timeout (3600) -> clamped to 1800 with note
    resp_clamped = tools.submit_world_c_job("Clamped job", "print('ok')\n", timeout_seconds=3600)
    assert "clamped to the 1800s single-job cap" in resp_clamped
    req_files = sorted(shared_dir.glob("*_job_request.json"), key=lambda p: p.stat().st_mtime)
    assert json.loads(req_files[-1].read_text(encoding="utf-8"))["timeout_seconds"] == 1800

    # 3. Shorter explicit timeout (600) -> preserved
    resp_short = tools.submit_world_c_job("Short job", "print('ok')\n", timeout_seconds=600)
    assert "clamped" not in resp_short
    req_files = sorted(shared_dir.glob("*_job_request.json"), key=lambda p: p.stat().st_mtime)
    assert json.loads(req_files[-1].read_text(encoding="utf-8"))["timeout_seconds"] == 600


def test_workspace_prefix_write_and_run_with_existing_workspace_subdir(monkeypatch, tmp_path):
    shared_dir, ws_dir = _setup_sandbox_dirs(monkeypatch, tmp_path)
    (shared_dir / "artifacts").mkdir(parents=True)
    (ws_dir / "workspace").mkdir()

    msg = tools.write_file("workspace/sample_script.py", "print('OK_ROOT')\n")
    assert (ws_dir / "sample_script.py").exists()
    assert not (ws_dir / "workspace" / "sample_script.py").exists()
    assert msg.startswith("Successfully wrote to sample_script.py")
    assert "resolved from 'workspace/sample_script.py'" in msg

    out = tools.run_command(f"{sys.executable} workspace/sample_script.py")
    assert "OK_ROOT" in out
    assert "No such file" not in out

    (ws_dir / "workspace" / "nested_only.py").write_text("print('OK_NESTED')\n", encoding="utf-8")
    out_nested = tools.run_command(f"{sys.executable} workspace/nested_only.py")
    assert "OK_NESTED" in out_nested

    msg_shared = tools.write_file("shared_space/artifacts/shared_probe.py", "print('OK_SHARED')\n")
    assert (shared_dir / "artifacts" / "shared_probe.py").exists()
    assert msg_shared.startswith("Successfully wrote to")
    assert "relative to your workspace cwd" in msg_shared
    out_shared = tools.run_command(f"{sys.executable} shared_space/artifacts/shared_probe.py")
    assert "OK_SHARED" in out_shared
