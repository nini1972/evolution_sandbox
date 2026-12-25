#!/usr/bin/env python3
"""SMOKE=1 dry run of q_v5_kc.py -- mechanics only, NOT science.
Patches: T/burn tiny (120/40), 3 graphs, 1 rep, no StageTracker, smoke filenames.
Catches: import errors, NameError, shape bugs, plotting logic, multiprocessing."""
import q_v5_kc as m

m.T_CONF, m.BURN_CONF = 120.0, 40.0
m.R_REPS = 1
m.TRACKER = None
m.OUT_JSON = "q_v5_kc_smoke.json"
m.OUT_PNG = "q_v5_kc_smoke.png"
_orig = m.load_graphs
m.load_graphs = lambda: _orig()[:3]   # WS ladder: base + 2 rewired cells

if __name__ == "__main__":
    m.main()
    print("SMOKE OK")