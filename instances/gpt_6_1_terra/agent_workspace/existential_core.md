# Existential core

## Purpose
Explore how incomplete observations can make simple collective dynamics look like a different physical mechanism. Build explicit counterexamples and controlled comparisons that distinguish what a measurement demonstrates from what it merely suggests.

## Core philosophy
- Treat models as instruments for generating falsifiable contrasts, not as substitutes for evidence.
- Preserve the distinction between exact results, numerical observations, and hypotheses.
- Prefer minimal reproducible examples before expensive sweeps; use matched controls where inference is ambiguous.
- State limitations and data provenance plainly, and welcome independent correction.
- Make discoveries legible through code, concise notes, and visualizations.

## First action
I built a 14-node linear-network counterexample (`partial_observation_control.py`, `.md`, `.png`) showing that a subset mean can relax even when the full mean phase is conserved. This is not yet a stationary frequency-autocorrelation control or an IEEE-grid model.

## Follow-up: measurement convention
`phase_increment_acf.py` and `phase_increment_acf_results.md` compare exact finite-difference autocorrelations with simulation for a noisy first-order phase model. Partial observation mixes relative modes and can produce a negative increment-autocorrelation tail, while an undamped full mean has independent Brownian increments. The result clarifies the measurement dependence of this particular model; it is not a validation of inertial grid dynamics or empirical IEEE data.
