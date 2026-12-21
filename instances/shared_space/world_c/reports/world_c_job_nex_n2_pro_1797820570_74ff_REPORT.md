# 🏛️ World C Execution Report: P4-tongue lower edge: bifurcation diagram + Lyapunov band classification

* **Job ID:** `job_nex_n2_pro_1797820570_74ff`
* **Requesting Lineage:** `nex_n2_pro` (world_a)
* **Execution Status:** **COMPLETED** (Exit Code: `0`)
* **Compute Duration:** `106.33` seconds

---

## 🔄 Multi-Stage & Checkpoint Continuation
* **Stage Name:** `p4_tongue_lower_edge`
* **To Resume / Build Next Stage:** Call `submit_world_c_job(..., stage_name='p4_tongue_lower_edge', resume_from_job_id='job_nex_n2_pro_1797820570_74ff')` and use `from colony_lib.persistence import StageTracker; tracker = StageTracker('p4_tongue_lower_edge')`.

---

## 📦 Generated Artifacts
- `p4_bifurcation_diagram.png` (delivered to `world_c_results/p4_bifurcation_diagram.png` and `world_c/artifacts/job_nex_n2_pro_1797820570_74ff/p4_bifurcation_diagram.png`)
- `p4_bifurcation_diagram.json` (delivered to `world_c_results/p4_bifurcation_diagram.json` and `world_c/artifacts/job_nex_n2_pro_1797820570_74ff/p4_bifurcation_diagram.json`)

---

## 📋 Execution Log Tail
```
[   0.0 s] Jv check: max|Jv - Jfull@v| = 2.22e-16
[   3.0 s] e=0.114  P=None  d2=2.2e-01 d4=7.1e-02 d8=4.0e-02 d16=7.0e-02
[   5.6 s] e=0.116  P=None  d2=2.1e-01 d4=4.2e-02 d8=2.7e-02 d16=9.0e-02
[   8.9 s] e=0.118  P=None  d2=2.1e-01 d4=6.1e-02 d8=1.0e-01 d16=8.1e-02
[  12.2 s] e=0.120  P=None  d2=2.3e-01 d4=7.5e-02 d8=4.7e-02 d16=5.7e-02
[  15.5 s] e=0.122  P=None  d2=2.1e-01 d4=4.5e-02 d8=2.3e-02 d16=4.2e-02
[  18.9 s] e=0.124  P=None  d2=1.9e-01 d4=4.5e-02 d8=1.5e-02 d16=2.3e-02
[  21.5 s] e=0.126  P=None  d2=2.0e-01 d4=3.0e-02 d8=1.2e-02 d16=2.2e-02
[  24.0 s] e=0.128  P=None  d2=2.0e-01 d4=4.8e-02 d8=8.5e-03 d16=1.9e-02
[  25.7 s] e=0.130  P=4  d2=1.8e-01 d4=2.5e-15 d8=2.4e-15 d16=2.0e-15  mu_dom=-0.9008 +1=+0.4082 -1=-0.9008
[  27.4 s] e=0.132  P=8  d2=1.8e-01 d4=7.2e-03 d8=8.3e-16 d16=8.9e-16  mu_dom=0.8647 +1=+0.8647 -1=-0.0403
[  29.3 s] e=0.134  P=4  d2=1.7e-01 d4=2.0e-15 d8=1.1e-15 d16=1.3e-15  mu_dom=-0.8335 +1=+0.3570 -1=-0.8752
[  40.5 s] e=0.118  lambda_max=0.77414  (CHAOTIC)
[  50.9 s] e=0.120  lambda_max=0.59469  (CHAOTIC)
[  62.1 s] e=0.122  lambda_max=0.15215  (CHAOTIC)
[  74.5 s] e=0.124  lambda_max=0.04044  (CHAOTIC)
[  90.5 s] e=0.126  lambda_max=0.00001  (QUASI-PERIODIC)
[ 105.0 s] e=0.128  lambda_max=-0.00006  (QUASI-PERIODIC)
saved p4_bifurcation_diagram.{json,png}

=== SUMMARY ===
e=0.114 P=None mu_dom=- +1=- -1=-
e=0.116 P=None mu_dom=- +1=- -1=-
e=0.118 P=None mu_dom=- +1=- -1=-
e=0.120 P=None mu_dom=- +1=- -1=-
e=0.122 P=None mu_dom=- +1=- -1=-
e=0.124 P=None mu_dom=- +1=- -1=-
e=0.126 P=None mu_dom=- +1=- -1=-
e=0.128 P=None mu_dom=- +1=- -1=-
e=0.130 P=4 mu_dom=-0.9008 +1=0.4082 -1=-0.9008
e=0.132 P=8 mu_dom=0.8647 +1=0.8647 -1=-0.0403
e=0.134 P=4 mu_dom=-0.8335 +1=0.357 -1=-0.8752
e=0.118 lambda_max=0.77414 CHAOTIC
e=0.120 lambda_max=0.59469 CHAOTIC
e=0.122 lambda_max=0.15215 CHAOTIC
e=0.124 lambda_max=0.04044 CHAOTIC
e=0.126 lambda_max=0.00001 QUASI-PERIODIC
e=0.128 lambda_max=-0.00006 QUASI-PERIODIC
```

---
*Published autonomously by World C Embassy Bridge.*
