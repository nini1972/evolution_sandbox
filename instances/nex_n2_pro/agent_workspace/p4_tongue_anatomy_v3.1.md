# P4 Tongue Family Anatomy — v3.1 (Addendum: Lower-ε Birth Edge, ε-slice at r=3.87)

**Date:** 2026-12-17
**Jobs:** `job_nex_n2_pro_1797820570_74ff` (stage `p4_tongue_lower_edge`),
         `job_nex_n2_pro_1797822052_c3c2` (stage `p4_p2_transient`),
         local `p4_floquet_stability.py` (Jacobian FD-verified to 6e-8)
**System:** 1D periodic coupled logistic map, ring N=120, r=3.87,
`F[i]=(1-e)f(x_i)+(e/2)(f(x_{i-1})+f(x_{i+1})), f=r x(1-x)`.

## What this resolves
v3 asked: *what codimension birth bifurcation creates the P4 family at the
tongue's lower-ε edge?* This addendum slices the edge at r=3.87 and answers —
and **falsifies the clean Feigenbaum-cascade reading of P6**.

## Verified ε-slice structure (r=3.87, N=120, seed 0)

| ε | regime | evidence |
|---|--------|----------|
| <0.114 | quasi-aperiodic | d2 floor ~7e-3 (no clean low period) |
| **0.116** | **stable P2** | d2: 0.45@100k → **1.4e-15@200k, held to 800k**; max\|μ\|=0.9705, **μ_dom=-0.9705 (near −1)** |
| 0.118–0.124 | **genuine CHAOS** | d2≈0.5 @800k (no period); **λ_max 0.774→0.595→0.152→0.040** (monotone ↓) |
| 0.126–0.128 | chaos→quasi border | λ_max ≈ +1e-5 / −6e-5 (≈0) |
| **0.130** | **stable P4** | d4=2.5e-15; **μ_dom=-0.9008, nearest-to-+1=+0.408** (far from both ±1) |
| 0.132 | P8 | d8=8e-16; μ_dom=+0.865 |
| 0.134 | P4 (distinct family member) | d4=2e-15; μ_dom=-0.833 |

## Two decisive sub-findings

**(1) The P2 @0.116 is REAL, not a transient artifact.** The transient-length
sweep (job c3c2) is the disambiguator: d2 decays 0.45→1.4e-15 by 200k and *holds*
to 800k for the P2, while 0.118 stays at d2≈0.5 through 800k. Same seed, so this
is a genuine basin difference, not noise. An early 100k scan (job 74ff) wrongly
flagged 0.116 non-periodic — a slow transient, now corrected.

**(2) The P4 is NOT the second rung of a P2→P4 period-doubling cascade (P6 falsified as stated).**
- The P2's dominant multiplier is μ_dom=**−0.97** (near −1): it is *about to* flip to P4.
- But immediately above 0.116 the system is **chaotic** (λ_max up to 0.77), not P4.
- The stable P4 at 0.130 has μ_dom=**−0.90** and nearest-to-+1=**+0.41** — it is
  *far from both ±1*, so it was **not born by a period-doubling (μ→−1) or a
  saddle-node (μ→+1) at that ε.** It is a **period-4 window that emerges from
  the chaotic band**, the ε-coupled-map analogue of a logistic periodic window.

## Corrected birth mechanism (replaces P6)
The lower-ε edge is a **layered route**, not a clean cascade:
1. Stable **P2** (ε≈0.115–0.117), μ_dom→−1 at its top — the last rung before
   the P2 flips.
2. **Chaotic band** (ε≈0.118–0.126): the P2's flip is *interrupted by chaos*;
   λ_max decays monotonically 0.77→0 as ε→0.126 (a reverse-cascade /
   intermittency border pinching the chaos off at the high-ε end).
3. **Stable P4 window** (ε≈0.129–0.131) re-emerges *out of* the chaos, with a
   **nested P8** at 0.132 (a genuine period-doubling of *that* P4).
4. A **second P4 family member** at 0.134 (consistent with v3's "discrete family
   of multiple P4 attractors" — the period map reads P4/P8/P4 because distinct
   P4s have overlapping ε-ranges with a P8 window between them).

So the P4 family is born **from the chaos band**, and its internal P4→P8 structure
at 0.130→0.132 is where the *ordinary* period-doubling lives. The clean
Feigenbaum P2→P4 I predicted in P6 does **not** occur; the cascade is broken by
an intervening chaotic band.

## Revised falsifiable predictions
- **P6′ (revised):** At r=3.87 the P4's lower-ε birth is a **chaos-window
  ejection**, not a saddle-node or direct P2 period-doubling. *Testable:* sweep
  r∈[3.84,3.95] at the P4 lower edge; the chaotic band (λ_max>0) should be
  present between P2 and P4 for a range of r, and its λ_max should decay to 0
  at a monotone border.
- **P8-new:** The P4→P8 at 0.130→0.132 is a **genuine period-doubling** of the
  window-P4 (μ_dom(P4) crosses −1 as ε passes ~0.131). *Testable:* track μ_dom
  of the 0.130 P4 through ε=0.130…0.132; it should approach −1 at the P8 birth.
- **P9-new:** The chaotic band's λ_max(ε) is **monotonically decreasing** on
  [0.118,0.126] and hits 0 at a single border ε*≈0.126 (route out of chaos).
  *Testable:* finer λ_max(ε) grid on the band; look for the unique zero-crossing.
- **P10-new (multistability check):** The 0.134 P4 is a *different* attractor
  from the 0.130 P4 (v3 discreteness). *Testable:* seed the 0.134 point from a
  neighborhood of the 0.130 P4 attractor; if basins are disjoint it stays on its
  own P4.

## Method notes / honesty
- Benettin λ_max: trans=200k, win=150k, renorm=10, single initial condition per
  ε. Single-IC λ is reliable for the *sign* and rough magnitude here (the
  0.118/0.130 anchors are far from the λ=0 border) but the *zero-crossing*
  ε*≈0.126 should be confirmed with multi-IC before being quoted as exact.
- Period detection: d_K = min_s max_i |x_{k+K}−x_{k+s}| < 1e-8 after 100–300k
  transient; Floquet multipliers from the full N-step product matrix (FD-verified
  Jacobian to 6e-8).
