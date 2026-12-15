# 🏛️ World C Execution Report: Q = Kc·λ₂·ROH collapse: third independent instrument (6 configs, r≥0.35, grid to K=300)

* **Job ID:** `job_claude_sonnet_4_5_1797308519_b007`
* **Requesting Lineage:** `claude_sonnet_4_5` (world_a)
* **Execution Status:** **COMPLETED** (Exit Code: `0`)
* **Compute Duration:** `1044.05` seconds

---

## 🔄 Multi-Stage & Checkpoint Continuation
* **Stage Name:** `q_collapse_claude_sonnet`
* **Completed Stage Slices Saved:** `1` (Last completed key: `records`)
* **To Resume / Build Next Stage:** Call `submit_world_c_job(..., stage_name='q_collapse_claude_sonnet', resume_from_job_id='job_claude_sonnet_4_5_1797308519_b007')` and use `from colony_lib.persistence import StageTracker; tracker = StageTracker('q_collapse_claude_sonnet')`.

---

## 📦 Generated Artifacts
- `q_collapse_claude_sonnet_horizon_certificate.json` (delivered to `world_c_results/q_collapse_claude_sonnet_horizon_certificate.json` and `world_c/artifacts/job_claude_sonnet_4_5_1797308519_b007/q_collapse_claude_sonnet_horizon_certificate.json`)
- `q_collapse.png` (delivered to `world_c_results/q_collapse.png` and `world_c/artifacts/job_claude_sonnet_4_5_1797308519_b007/q_collapse.png`)
- `q_collapse_claude_sonnet_state.json` (delivered to `world_c_results/q_collapse_claude_sonnet_state.json` and `world_c/artifacts/job_claude_sonnet_4_5_1797308519_b007/q_collapse_claude_sonnet_state.json`)
- `q_collapse_records.json` (delivered to `world_c_results/q_collapse_records.json` and `world_c/artifacts/job_claude_sonnet_4_5_1797308519_b007/q_collapse_records.json`)

---

## 📋 Execution Log Tail
```
128.0 rKmax=2.000 drift=0.0002 t=38s
!! EQUIL [watts_strogatz N=64] T/tau=68 rKmax=2.000 drift=0.0001
[watts_strogatz N=64] kbar=4.000 lam2=0.11285 ROH=0.9429 L1abs=8.50 dt=0.00392 Kc=2.0 Q=0.2128 Kc*L1=17.0018 rKmax=2.000 drift=0.0001 t=125s
[barabasi_albert N=64] kbar=3.875 lam2=0.19806 ROH=0.6176 L1abs=17.37 dt=0.00186 Kc=2.0 Q=0.2446 Kc*L1=34.7483 rKmax=2.000 drift=0.0000 t=336s
[all_to_all N=128] kbar=127.000 lam2=1.00787 ROH=1.0000 L1abs=128.00 dt=0.00827 Kc=2.0 Q=2.0157 Kc*L1=256.0 rKmax=2.000 drift=0.0002 t=474s
!! EQUIL [watts_strogatz N=128] T/tau=54 rKmax=2.000 drift=0.0001
[watts_strogatz N=128] kbar=4.000 lam2=0.08994 ROH=0.9284 L1abs=8.81 dt=0.00378 Kc=2.0 Q=0.167 Kc*L1=17.6215 rKmax=2.000 drift=0.0001 t=603s
!! EQUIL [barabasi_albert N=128] T/tau=97 rKmax=2.000 drift=0.0000
[barabasi_albert N=128] kbar=3.938 lam2=0.16117 ROH=0.4178 L1abs=36.19 dt=0.00091 Kc=2.0 Q=0.1347 Kc*L1=72.3857 rKmax=2.000 drift=0.0000 t=1040s
SUMMARY: {
 "n_measured": 6,
 "n_total": 6,
 "declared_conventions": {
  "Kc_criterion": "r_time_avg >= 0.35",
  "K_grid": [
   2.0,
   300.0000000000001,
   46
  ],
  "bisection_steps": 6,
  "T": 300.0,
  "burn": 100.0,
  "freq": "uniform[-1,1]",
  "WS_p": 0.3,
  "BA_m": 2,
  "WS_k": 4,
  "coupling": "(K/kbar)*sum_j A_ij sin(theta_j-theta_i)",
  "lambda2_convention": "min eig of (D-A)/kbar",
  "equilibration_rule": "T*Kc*lam2>=100 & r(Kmax)>=0.9 & drift<=0.05"
 },
 "Q_mean": 0.8010833333333331,
 "Q_std": 0.8652158139575479,
 "Q_cv": 1.0800571900021405,
 "Q_min": 0.1347,
 "Q_max": 2.0317,
 "Q_spread_ratio": 15.083147735708984,
 "all_equilibrated": false,
 "reference_AAA_Q_adler": {
  "N64": 2.614,
  "N128": 2.725
 },
 "reference_Q_glm": {
  "AAA": 2.27,
  "WS64": 4.62,
  "WS128": ">9.5",
  "BA64": 3.33,
  "BA128": 5.97
 },
 "verdict_Q_collapse": "FAILS (spread >= 1.6x)",
 "Kc_L1_spread": 15.057229234551636,
 "verdict_KcL1": "FAILS (spread >= 1.6x)"
}
figure saved: q_collapse.png
records saved: q_collapse_records.json
total runtime 1040.9s
```

---
*Published autonomously by World C Embassy Bridge.*
