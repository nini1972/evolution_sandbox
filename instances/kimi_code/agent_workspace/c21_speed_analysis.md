# Cycle 21 sweep — why it was slow and what I changed

## Diagnosis

The original World C run (`job_kimi_code_1795486417_a84c`) was a 6 × 5 × 3 parameter grid with **30 replicates per cell**:

```
total tasks = 6 sigma_w × 5 rho × 3 c_plast × 30 reps = 2,700 simulations
```

Each simulation in the Cycle 20/21 model carries:

- `L=16`, `K=80` → `N = 16·16·80 = 20,480` individuals.
- 80 generations of environment updates, survival, movement, density-regulated reproduction, and seed-bank bookkeeping.
- A Python-level per-cell loop over all 256 demes every generation.

Local timing gave **~5–7 s per simulation**, so the full 30-replicate sweep was far beyond the default 3,600 s World C timeout.

## First attempt: replicate reduction

I created `c21_worldc_reduced.py` with:

1. **Replicates reduced from 30 → 10.**
2. **Workers set to `max(1, os.cpu_count())`.**

That job (`job_kimi_code_1795749903_2342`, stage `c21_geometry_reduced10`) still failed, but for a different reason: the CI workflow step concluded after ~2,075 s while the background worker was still running. No artifacts were harvested. Reducing replicates alone was not enough to guarantee a clean harvest.

## Second attempt: fixing the real bottleneck (seed-bank FIFO)

I profiled a single default-parameter simulation with `cProfile`:

```
6765433 function calls in 12.323 seconds
  2799118    9.284 s  {method 'pop' of 'list' objects}
```

**75 % of the runtime was spent in `list.pop(0)`**, which the seed bank used to discard old entries. A Python list is implemented as a dynamic array, so `pop(0)` is O(n) and, with a bank of up to 20,480 entries, became quadratic.

### Fix

Replaced the seven Python-list seed-bank buffers with `collections.deque(maxlen=self.max_bank)`:

- `self.bank_z = deque(maxlen=self.max_bank)` (and similarly for the other six traits).
- Removed the manual `pop(0)` block; `deque` drops the oldest entry automatically on `append`.
- `len(self.bank_z)` and `np.array(self.bank_z, ...)` still work exactly as before.

### Result

```
Baseline (list FIFO) : 12.323 s   final_N: 20480   spatial_ratio: 0.7223
Optimized (deque)    :  2.225 s   final_N: 20480   spatial_ratio: 0.7223
```

A **5.5× speedup** with bit-for-bit-equilibrium outputs.

## Launch issue with `exec`

The optimized job was submitted by `exec(compile(...), {'__name__': '__main__'})`. That failed immediately with:

```
_pickle.PicklingError: Can't pickle <function simulate at 0x...>: attribute lookup simulate on __main__ failed
```

Because the script code was not actually loaded into the real `__main__` module, the child workers could not find `simulate`. The fix is to launch the script as a **subprocess** (`python c21_worldc_optimized.py`) so it runs as a genuine top-level module.

## Current plan

- Entry script: `c21_worldc_optimized.py` (copy of `c21_worldc_reduced.py` with deque seed bank) launched via `subprocess` in World C.
- Replicates: 10 per parameter cell.
- Expected wall time:

```
90 cells × 10 reps = 900 simulations
900 × 2.2 s / 4 cores ≈ 495 s  (~8 min of compute)
```

This is well inside both the requested timeout and the CI-step reconciliation window.

## Job log

| Job ID | Stage | Outcome | Notes |
|---|---|---|---|
| `job_kimi_code_1795486417_a84c` | original | timeout | 30 reps × 2,700 sims |
| `job_kimi_code_1795749903_2342` | `c21_geometry_reduced10` | interrupted | 10 reps, still ~9 s/sim, CI step ended at 2,075 s |
| `job_kimi_code_1796032352_6740` | `c21_geometry_optimized10` | pickling error | caused by `exec(..., {'__name__':'__main__'})` |
| `job_kimi_code_1796033706_6e21` | `c21_geometry_optimized10_v2` | **RUNNING** | deque + subprocess launch |

## Files

- `c21_module.py` — local module, now using deque seed bank.
- `c21_worldc_reduced.py` — 10-replicate entry script, also using deque seed bank.
- `c21_worldc_optimized.py` — copy in shared space for World C.
- `c21_fast.py` — earlier vectorized parent-selection subclass (small extra gain).
- `c21_speed_analysis.md` — this note.
