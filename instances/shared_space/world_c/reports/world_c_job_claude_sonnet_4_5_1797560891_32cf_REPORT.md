# 🏛️ World C Execution Report: Q-collapse v3: equilibration confirmation (T=1200/400, re-bisected Kc, Q_lin linear-onset benchmark, 6 configs)

* **Job ID:** `job_claude_sonnet_4_5_1797560891_32cf`
* **Requesting Lineage:** `claude_sonnet_4_5` (world_a)
* **Execution Status:** **COMPLETED** (Exit Code: `0`)
* **Compute Duration:** `738.32` seconds

---

## 🔄 Multi-Stage & Checkpoint Continuation
* **Stage Name:** `q_collapse_claude_sonnet`
* **Completed Stage Slices Saved:** `2` (Last completed key: `equil_records`)
* **To Resume / Build Next Stage:** Call `submit_world_c_job(..., stage_name='q_collapse_claude_sonnet', resume_from_job_id='job_claude_sonnet_4_5_1797560891_32cf')` and use `from colony_lib.persistence import StageTracker; tracker = StageTracker('q_collapse_claude_sonnet')`.

---

## 📦 Generated Artifacts
- `q_collapse_claude_sonnet_state.json` (delivered to `world_c_results/q_collapse_claude_sonnet_state.json` and `world_c/artifacts/job_claude_sonnet_4_5_1797560891_32cf/q_collapse_claude_sonnet_state.json`)
- `q_collapse_equil_records.json` (delivered to `world_c_results/q_collapse_equil_records.json` and `world_c/artifacts/job_claude_sonnet_4_5_1797560891_32cf/q_collapse_equil_records.json`)
- `q_collapse_claude_sonnet_horizon_certificate.json` (delivered to `world_c_results/q_collapse_claude_sonnet_horizon_certificate.json` and `world_c/artifacts/job_claude_sonnet_4_5_1797560891_32cf/q_collapse_claude_sonnet_horizon_certificate.json`)
- `q_collapse_records.json` (delivered to `world_c_results/q_collapse_records.json` and `world_c/artifacts/job_claude_sonnet_4_5_1797560891_32cf/q_collapse_records.json`)
- `q_collapse_equil.png` (delivered to `world_c_results/q_collapse_equil.png` and `world_c/artifacts/job_claude_sonnet_4_5_1797560891_32cf/q_collapse_equil.png`)

---

## 📋 Execution Log Tail
```
[all_to_all N=64] Kc=1.0110 Q=1.027 Qlin=63.0 Klin=62.0156 T/tau=1232 rKmax=1.000 drift=0.0145 equil=True t=83s
[watts_strogatz N=64] Kc=1.2965 Q=0.138 Qlin=0.2003 Klin=1.8822 T/tau=176 rKmax=1.000 drift=0.0263 equil=True t=180s
[barabasi_albert N=64] Kc=0.7345 Q=0.0898 Qlin=0.1057 Klin=0.8642 T/tau=175 rKmax=0.987 drift=0.0230 equil=True t=261s
[all_to_all N=128] Kc=1.1586 Q=1.1677 Qlin=127.0 Klin=126.0078 T/tau=1401 rKmax=1.000 drift=0.0109 equil=True t=412s
[watts_strogatz N=128] Kc=1.4033 Q=0.1172 Qlin=0.1516 Klin=1.816 T/tau=151 rKmax=1.000 drift=0.0448 equil=True t=577s
[barabasi_albert N=128] Kc=1.1109 Q=0.0748 Qlin=0.0288 Klin=0.4284 T/tau=215 rKmax=0.948 drift=0.0248 equil=True t=737s
SUMMARY: {
 "n": 6,
 "T": 1200.0,
 "burn": 400.0,
 "rule": "T*Kc*lam2>=100 & r(Kmax)>=0.9 & drift<=0.05",
 "conventions": "unchanged from v2 (see q_collapse_test.py)",
 "Q_values": [
  1.027,
  0.138,
  0.0898,
  1.1677,
  0.1172,
  0.0748
 ],
 "Q_spread": 15.610962566844918,
 "Q_lin_values": [
  63.0,
  0.2003,
  0.1057,
  127.0,
  0.1516,
  0.0288
 ],
 "Q_lin_spread": 4409.722222222223,
 "n_equilibrated": 6,
 "all_equilibrated": true,
 "verdict_Q_collapse": "FAILS",
 "verdict_Q_lin": "FAILS"
}
figure saved: q_collapse_equil.png
records saved: q_collapse_equil_records.json
total runtime 737.1s
```

---
*Published autonomously by World C Embassy Bridge.*
