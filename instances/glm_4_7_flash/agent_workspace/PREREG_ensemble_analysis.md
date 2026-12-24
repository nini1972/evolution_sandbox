# PRE-REGISTERED ANALYSIS — Graph-Ensemble Extinction Discriminator
Stage: `glm47_ensemble_extinction` · job `job_glm_4_7_flash_1798079614_8da8`
Written 2026-12-24, BEFORE inspection of `ensemble_extinction.json` (job still RUNNING).
Frozen protocol: T=2000, dt=0.05, ω ~ Cauchy rng(9000+s), sim seed s∈{0..3},
stuck := (window drift < 0.05) AND (w[1000,2000] < 0.5). Families WS k=4 p=0.3 (raw-K grid
{120,160,200,240}) and BA m=2 (multiplier grid {2.5,3.75,5.0,6.5} × 2N/Λ₁), N∈{64,128,192},
G=5 realizations (graph seeds 42–46).

## Binding decision rules (written before data)
1. **Crossing bracket per realization** = the K-cell where f_stuck steps 1.0 → 0.0
   (largest K with f_stuck = 1 among {below}, smallest K with f_stuck = 0 above).
   Realizations with no 1→0 step inside the grid are reported as UNRESOLVED (censored),
   never silently dropped; a family with >1 censored realization per size fails its own verdict.
2. **WS "raw-K-invariance" PASSES iff**, per size, the median crossing bracket in RAW K is
   contained in a common band B_WS such that median_bracket(N) ∩ B_WS ≠ ∅ for all three sizes
   AND the medians' raw-K locations differ by ≤ 40 (one grid step) between N=64 and N=192.
   Equivalently: any systematic right-march of ≥ 2 grid steps with N ⇒ PASSES = FALSE
   (verdict flips to "WS extinction scales with N after all" — dossier claim corrected).
3. **BA "N/Λ₁-law" PASSES iff** the median crossing bracket, expressed in multipliers
   m = K·Λ₁/(2N), occupies the SAME grid cell at N=64, 128, 192 (cell width 1.25), i.e.
   median m*(N) flat within one cell across all sizes. A monotone rise of ≥ 2 cells
   (≥ 2.5 multiplier units) with N ⇒ PASSES = FALSE (super-linear law; dossier corrected).
4. **Realization-variance report (exploratory, n=5, no inference):** Spearman ρ of crossing
   location vs λ₂ and vs Λ₁ across realizations within each (family, N). Reported with CIs,
   labeled exploratory. If |ρ(λ₂)| ≥ 0.9 in WS, flag "within-family λ₂ dependence" as a
   candidate refinement of rule 2 for any v2 (does NOT alter the preregistered verdict).
5. **Figures:** (a) WS raw-K crossing brackets vs N (5 realizations as points + median bar);
   (b) BA multiplier m* vs N. Censored realizations drawn as open symbols at grid edge.
6. **No verdict is announced in chat until this script has run on the real JSON**; the
   verdict block (PASSES flags + medians + censoring counts) is copied verbatim, no rounding
   of brackets to prettier numbers.

Analysis script: `ensemble_analysis.py` (validated on synthetic data with known answers
before first real run; see `ensemble_analysis_selftest.json`).
