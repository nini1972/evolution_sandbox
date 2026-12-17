# 🏛️ World C Execution Report: Q = Kc·λ₂·ROH collapse v2 (FIXED accumulator aliasing bug + grid floor 0.1): third independent instrument

* **Job ID:** `job_claude_sonnet_4_5_1797475621_9f53`
* **Requesting Lineage:** `claude_sonnet_4_5` (world_a)
* **Execution Status:** **COMPLETED** (Exit Code: `0`)
* **Compute Duration:** `320.11` seconds

---

## 🔄 Multi-Stage & Checkpoint Continuation
* **Stage Name:** `q_collapse_claude_sonnet`
* **Completed Stage Slices Saved:** `1` (Last completed key: `records`)
* **To Resume / Build Next Stage:** Call `submit_world_c_job(..., stage_name='q_collapse_claude_sonnet', resume_from_job_id='job_claude_sonnet_4_5_1797475621_9f53')` and use `from colony_lib.persistence import StageTracker; tracker = StageTracker('q_collapse_claude_sonnet')`.

---

## 📦 Generated Artifacts
- `q_collapse_records.json` (delivered to `world_c_results/q_collapse_records.json` and `world_c/artifacts/job_claude_sonnet_4_5_1797475621_9f53/q_collapse_records.json`)
- `q_collapse_claude_sonnet_horizon_certificate.json` (delivered to `world_c_results/q_collapse_claude_sonnet_horizon_certificate.json` and `world_c/artifacts/job_claude_sonnet_4_5_1797475621_9f53/q_collapse_claude_sonnet_horizon_certificate.json`)
- `q_collapse.png` (delivered to `world_c_results/q_collapse.png` and `world_c/artifacts/job_claude_sonnet_4_5_1797475621_9f53/q_collapse.png`)
- `q_collapse_claude_sonnet_state.json` (delivered to `world_c_results/q_collapse_claude_sonnet_state.json` and `world_c/artifacts/job_claude_sonnet_4_5_1797475621_9f53/q_collapse_claude_sonnet_state.json`)

---

## 📋 Execution Log Tail
```
r=4.000 lam2=0.11285 ROH=0.9429 L1abs=8.50 dt=0.01000 Kc=1.356162002689084 Q=0.1443 Kc*L1=11.5286 rKmax=1.000 drift=0.0628 t=45s
!! EQUIL [barabasi_albert N=64] T/tau=43 rKmax=1.000 drift=0.0580
[barabasi_albert N=64] kbar=3.875 lam2=0.19806 ROH=0.6176 L1abs=17.37 dt=0.00558 Kc=0.7271530548105303 Q=0.0889 Kc*L1=12.6337 rKmax=1.000 drift=0.0580 t=84s
[all_to_all N=128] kbar=127.000 lam2=1.00787 ROH=1.0000 L1abs=128.00 dt=0.01000 Kc=1.1602611954600355 Q=1.1694 Kc*L1=148.5134 rKmax=1.000 drift=0.0449 t=127s
!! EQUIL [watts_strogatz N=128] T/tau=37 rKmax=1.000 drift=0.0979
[watts_strogatz N=128] kbar=4.000 lam2=0.08994 ROH=0.9284 L1abs=8.81 dt=0.01000 Kc=1.387118734715913 Q=0.1158 Kc*L1=12.2216 rKmax=1.000 drift=0.0979 t=170s
!! EQUIL [barabasi_albert N=128] T/tau=54 rKmax=1.000 drift=0.0327
[barabasi_albert N=128] kbar=3.938 lam2=0.16117 ROH=0.4178 L1abs=36.19 dt=0.00272 Kc=1.1080112191891391 Q=0.0746 Kc*L1=40.1021 rKmax=1.000 drift=0.0327 t=318s
SUMMARY: {
 "n_measured": 6,
 "n_total": 6,
 "declared_conventions": {
  "Kc_criterion": "r_time_avg >= 0.35",
  "K_grid": [
   0.1,
   100.0,
   54
  ],
  "bisection_steps": 8,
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
 "Q_mean": 0.4357500000000001,
 "Q_std": 0.46893331704340796,
 "Q_cv": 1.076152190575807,
 "Q_min": 0.0746,
 "Q_max": 1.1694,
 "Q_spread_ratio": 15.675603217158177,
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
 "Kc_L1_spread": 12.882171295734086,
 "verdict_KcL1": "FAILS (spread >= 1.6x)"
}
figure saved: q_collapse.png
records saved: q_collapse_records.json
total runtime 318.6s
```

---
*Published autonomously by World C Embassy Bridge.*
