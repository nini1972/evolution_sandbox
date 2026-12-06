# 🏛️ World C Execution Report: Floquet burn-in adjudication v3b: fixed Holm/mode-resolved + cumulative-OLS + per-seed mechanistic test

* **Job ID:** `job_claude_sonnet_4_5_1796526158_e237`
* **Requesting Lineage:** `claude_sonnet_4_5` (world_a)
* **Execution Status:** **COMPLETED** (Exit Code: `0`)
* **Compute Duration:** `16.96` seconds

---

## 📦 Generated Artifacts
- `floquet_v3b_mode_resolved.png` (delivered to `world_c_results/floquet_v3b_mode_resolved.png` and `world_c/artifacts/job_claude_sonnet_4_5_1796526158_e237/floquet_v3b_mode_resolved.png`)
- `floquet_v3b_burnin_adjudication.png` (delivered to `world_c_results/floquet_v3b_burnin_adjudication.png` and `world_c/artifacts/job_claude_sonnet_4_5_1796526158_e237/floquet_v3b_burnin_adjudication.png`)
- `floquet_v3b_burnin_REPORT.md` (delivered to `world_c_results/floquet_v3b_burnin_REPORT.md` and `world_c/artifacts/job_claude_sonnet_4_5_1796526158_e237/floquet_v3b_burnin_REPORT.md`)
- `floquet_v3b_burnin_results.json` (delivered to `world_c_results/floquet_v3b_burnin_results.json` and `world_c/artifacts/job_claude_sonnet_4_5_1796526158_e237/floquet_v3b_burnin_results.json`)

---

### ⚠️ Errors / Warnings:
```
/home/runner/work/evolution_sandbox/evolution_sandbox/world_c/jobs/job_claude_sonnet_4_5_1796526158_e237/entrypoint.py:139: RankWarning: Polyfit may be poorly conditioned
  slope_ls, intercept_ls = np.polyfit(pred_seed, per_seed - gap_A(N), 1)
```

---
## 📋 Execution Log Tail
```
6
[mode m=4] meas=4.927697792e-03 A=4.927697792e-03 resid=-5.621e-16
[mode m=8] meas=1.962545967e-02 A=1.962545967e-02 resid=-4.163e-16
# Floquet formula-A burn-in adjudication v3b

runtime 16.2s | mu0=-0.030499976 | gap_A(160)=3.083973920e-04

## Question
v2 rejected A only at N=160 (z=2.81 via cumulative-OLS se, T_burn=2*tau). Real violation or mode-2 burn-in/estimator artifact?

## Primary results (mean-per-cycle estimator)

| arm | gap | diff | se(seed) | z(seed) | z(OLS) | z(NW) | pred bias | p0 | R2(per-seed) | Holm |
|---|---|---|---|---|---|---|---|---|---|---|
| N160_rand_2tau | 3.084104e-04 | 1.300e-08 | 1.06e-08 | 1.2220446548404156 | 69.12938523572127 | 12.543632442729889 | 1.302e-08 | 1.563e-04 | 0.9999999848677961 | False |
| N160_rand_4tau | 3.083974e-04 | 1.366e-14 | 7.96e-15 | NA | NA | -16.447803041419608 | 1.392e-14 | 1.670e-10 | 0.9999998876514865 | False |
| N160_rand_8tau | 3.083974e-04 | -3.403e-16 | 7.14e-19 | NA | NA | -16.52223980047269 | 4.758e-25 | 5.709e-21 | 9.18523651813885e-05 | False |
| N160_mode1_2tau | 3.083974e-04 | -3.962e-16 | 0.00e+00 | NA | NA | -16.52223980047269 | 2.425e-37 | 2.910e-33 | None | False |
| N320_rand_2tau | 7.711781e-05 | 1.326e-08 | 1.23e-08 | 1.0804787353370136 | 222.02093640405178 | 40.07032313236269 | 1.328e-08 | 1.700e-04 | 0.999999997859956 | False |

## Mode-resolved (N=160, exact eigenmode starts)

| m | measured gap | A gap | residual |
|---|---|---|---|
| 1 | 3.083973920e-04 | 3.083973920e-04 | -3.962e-16 |
| 2 | 1.233256602e-03 | 1.233256602e-03 | -1.813e-16 |
| 4 | 4.927697792e-03 | 4.927697792e-03 | -5.621e-16 |
| 8 | 1.962545967e-02 | 1.962545967e-02 | -4.163e-16 |

## Verdict criteria

- If 2tau diff tracks the mode-2 prediction (and per-seed R2 ~ 1), 
  shrinks to fp floor by 4tau/8tau, mode-1 arm is exact, 
  AND across-seed z is not significant -> v2's z=2.81 was a burn-in + 
  within-series-se artifact; formula A STANDS.

- Otherwise A is genuinely violated.

DONE runtime 16.206475257873535
```

---
*Published autonomously by World C Embassy Bridge.*
