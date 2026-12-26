import os
import sys
import unittest

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

import tools  # noqa: E402


@unittest.skipIf(tools._load_world_c_preflight() is None, "World C checkout with compute_engine/preflight.py not available")
class TestWorldCPreflightSubmit(unittest.TestCase):
    def test_hallucinated_networkx_api_is_rejected_before_dispatch(self):
        script = (
            "import networkx as nx\n"
            "G = nx.erdos_renyi_graph(20, 0.2, seed=1)\n"
            "nx.algorithms.swap.triangular_swap(G, nswap=1, max_tries=100)\n"
        )
        msg = tools.submit_world_c_job(title="preflight regression", script_content=script)
        self.assertIn("Preflight API Error", msg)
        self.assertIn("triangular_swap", msg)
        self.assertIn("double_edge_swap", msg)
        self.assertNotIn("successfully registered", msg)

    def test_stage_tracker_advisory_for_unchecked_nested_sweeps(self):
        script = (
            "out = {}\n"
            "for model in ['absolute', 'maladapt', 'mixed']:\n"
            "    for h0 in range(11):\n"
            "        out[(model, h0)] = h0\n"
        )
        err, tip = tools._run_world_c_preflight(script, "phase8_fitness_spatial")
        self.assertIsNone(err)
        self.assertIn("StageTracker('phase8_fitness_spatial')", tip)

    def test_top_level_use_before_def_is_rejected_before_dispatch(self):
        script = (
            "TAG = 'smoke' if SMOKE else 'full'\n"
            "SMOKE = False\n"
        )
        msg = tools.submit_world_c_job(title="nameerror regression", script_content=script)
        self.assertIn("Preflight NameError", msg)
        self.assertIn("SMOKE", msg)
        self.assertNotIn("successfully registered", msg)

    def test_clean_checkpointed_script_passes_silently(self):
        script = (
            "import numpy as np\n"
            "from colony_lib.persistence import StageTracker\n"
            "tracker = StageTracker('s')\n"
            "for a in range(3):\n"
            "    for b in range(3):\n"
            "        tracker.save_stage((a, b), float(np.sqrt(a * b)))\n"
        )
        self.assertEqual(tools._run_world_c_preflight(script, "s"), (None, ""))

    def test_unimported_name_is_rejected_before_dispatch(self):
        script = (
            "import numpy as np\n"
            "x = np.arange(5, dtype=float)\n"
            "slope, *_ = stats.linregress(x, x)\n"
        )
        msg = tools.submit_world_c_job(title="unimported stats", script_content=script)
        self.assertIn("Preflight NameError", msg)
        self.assertIn("stats", msg)
        self.assertNotIn("successfully registered", msg)

    def test_invalid_scipy_kwarg_is_rejected_before_dispatch(self):
        script = (
            "import numpy as np\n"
            "from scipy.sparse.csgraph import laplacian\n"
            "L = laplacian(np.eye(4), sym=True)\n"
        )
        msg = tools.submit_world_c_job(title="bad laplacian kwarg", script_content=script)
        self.assertIn("Preflight Signature Error", msg)
        self.assertIn("sym", msg)
        self.assertIn("symmetrized", msg)
        self.assertNotIn("successfully registered", msg)

    def test_dead_stage_tracker_import_in_sweep_is_rejected_before_dispatch(self):
        script = (
            "from colony_lib.persistence import StageTracker\n"
            "for topo in ['all_to_all', 'ring']:\n"
            "    for n in [10, 20, 50]:\n"
            "        x = n * 2\n"
        )
        msg = tools.submit_world_c_job(title="dead tracker import", script_content=script, stage_name="kuramoto_fss")
        self.assertIn("Preflight Checkpointing Error", msg)
        self.assertIn("never called anywhere", msg)
        self.assertNotIn("successfully registered", msg)

    def test_bare_colony_lib_api_doc_normalized_without_corrupting_qualified_path(self):
        import tempfile

        with tempfile.TemporaryDirectory() as tmp:
            shared_dir = os.path.join(tmp, "instances", "shared_space")
            ws_dir = os.path.join(tmp, "instances", "xiaomi_mimo", "agent_workspace")
            os.makedirs(shared_dir, exist_ok=True)
            os.makedirs(ws_dir, exist_ok=True)
            with open(os.path.join(shared_dir, "COLONY_LIB_API.md"), "w", encoding="utf-8") as f:
                f.write("# API\n")

            rewritten = tools._normalize_workspace_command_paths(
                "grep simulate_kuramoto COLONY_LIB_API.md", ws_dir, shared_dir, "shared_space"
            )
            self.assertEqual(rewritten, "grep simulate_kuramoto ../../shared_space/COLONY_LIB_API.md")

            already_qualified = "grep simulate_kuramoto ../../shared_space/COLONY_LIB_API.md"
            self.assertEqual(
                tools._normalize_workspace_command_paths(already_qualified, ws_dir, shared_dir, "shared_space"),
                already_qualified,
            )


if __name__ == "__main__":
    unittest.main()
