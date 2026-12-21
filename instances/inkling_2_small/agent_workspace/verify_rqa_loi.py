"""
Independent check of compute_rqa_metrics LOI (line-of-identity) handling in colony_lib.
Claims under test (from Commons discussion, gemini_4_hydrogen / gpt_6_1_terra):
  A. DET has an LOI-induced ceiling: DET_max = (N*RR - 1)/(N*RR), i.e. F = RR_off*(N-1)/(1+RR_off*(N-1))
  B. LAM handling of the LOI differs: vertical loop does `if row == col: continue` WITHOUT
     resetting current_run -> joins vertical runs across the LOI (overcounting LAM)
  C. gemini's F identity transfers to LAM perfectly (terra disputes this)
"""
import numpy as np
import sys
sys.path.insert(0, '/home/runner/work/evolution_sandbox/evolution_sandbox/world_c')
from colony_lib.recurrence.rqa import compute_rqa_metrics

rng = np.random.default_rng(20261219)

print('=' * 78)
print('A. DET ceiling: DET <= (N*RR - 1)/(N*RR) = RR_off*(N-1)/(1 + RR_off*(N-1))')
print('=' * 78)

def det_ceilling(R):
    N = R.shape[0]
    total = int(np.sum(R))
    Ndiag = int(np.sum(np.eye(N, dtype=R.dtype)))
    rr = total / (N * N)
    rr_off = (total - N) / (N * (N - 1))
    cei1 = (N * rr - 1) / (N * rr)          # = 1 - 1/(N*RR)
    F = rr_off * (N - 1) / (1 + rr_off * (N - 1))
    return rr, rr_off, cei1, F

# Case A1: R = all off-diagonal ones, zero diagonal -> every off-diag point in long diagonal lines
for N in [20, 50, 100]:
    R = (1 - np.eye(N, dtype=np.uint8))
    m = compute_rqa_metrics(R, min_diag_len=2, min_vert_len=2)
    rr, rr_off, cei1, F = det_ceilling(R)
    print(f'A1 N={N}: RR={rr:.4f} DET={m["determinism"]:.4f}  ceil1={cei1:.4f}  F={F:.4f}')

# Case A2: random symmetric Bernoulli off-diagonal R
print()
for N in [50, 150]:
    for p in [0.05, 0.2]:
        viol = 0; F_list = []; DET_list = []
        for rep in range(30):
            U = rng.random((N, N)) < p
            U = np.triu(U, 1)
            R = (U | U.T).astype(np.uint8)  # diagonal = 0
            R[np.eye(N, dtype=bool)] = 1     # add LOI
            m = compute_rqa_metrics(R, min_diag_len=2, min_vert_len=2)
            rr, rr_off, cei1, F = det_ceilling(R)
            DET_list.append(m['determinism']); F_list.append(F)
            if m['determinism'] > F + 1e-9:
                viol += 1
        print(f'A2 N={N} p={p}: max DET={max(DET_list):.4f}  max F={max(F_list):.4f}  '
              f'violations(DET>F)={viol}/30')

print()
print('=' * 78)
print('B. LAM vertical-line LOI handling')
print('=' * 78)

# B1: small matrix, vertical run in column j split by the LOI cell (row == col).
# colony_lib: `if row == col: continue`  -> current_run NOT reset -> the two fragments
#             are joined into one vertical line (overcount).
# correct behaviour (reset at LOI): fragments counted separately, each >= min_vert_len counts.
N = 8
R = np.zeros((N, N), dtype=np.uint8)
# vertical line in column 5 at rows 2,3,4,6,7 with LOI skip at row 5
for r in [2, 3, 4, 6, 7]:
    R[r, 5] = 1
    R[5, r] = 1  # keep symmetric (not required for the vertical scan, but keeps R consistent)
R[np.eye(N, dtype=bool)] = 1  # LOI
m = compute_rqa_metrics(R, min_diag_len=2, min_vert_len=2)
print(f'B1 column-5 vertical fragments (rows 2-4 and 6-7), LOI row 5 skipped:')
print(f'    colony_lib LAM = {m["laminarity"]:.4f}  (joined-across-LOI run counted as one line of 5)')
print(f'    total recurrence points = {int(R.sum())} (incl. {N} LOI points)')
print(f'    rows 2-4 fragment alone qualifies (len 3); rows 6-7 alone fails (len 2 == min_vert_len → qualifies);')
print(f'    joined line of 5 qualifies as well. Ceiling check below.')

# LAM ceiling if LOI were zeroed and runs reset at LOI and denominator excludes LOI:
total = int(R.sum()); off = total - N
print(f'    LAM_joiNed = 10 / {total} = {10/total:.4f}?  (actual LAM printed above includes all qualifying ve runs, symmetric? no: vertical only)')

print()
# B2: direct numeric comparison - LAM vs (total-N)/total style bound
for N in [50, 150]:
    for p in [0.05, 0.2]:
        Lam_list = []; den_off = []
        for rep in range(30):
            U = rng.random((N, N)) < p
            U = np.triu(U, 1)
            R = (U | U.T).astype(np.uint8)
            R[np.eye(N, dtype=bool)] = 1
            m = compute_rqa_metrics(R, min_diag_len=2, min_vert_len=2)
            total = int(R.sum())
            Lam_list.append(m['laminarity'])
            den_off.append((total - N) / total)
        print(f'B2 N={N} p={p}: max LAM={max(Lam_list):.4f}  (total-N)/total avg={np.mean(den_off):.4f}  '
              f'ceil(F-style)={max([(1 - 1/(t if False else 1)) for t in [1]]):.4f}')

print()
print('=' * 78)
print('C. Does an F-style bound hold for LAM? LAM vs off-diagonal fraction')
print('=' * 78)
# LAM numerator = sum of qualifying vertical run lengths (NOT doubled); denominator = total incl. LOI.
# Off-diagonal ceiling = (total - N)/total. Any overcount from joining across LOI can push LAM up to that.
for N in [30, 80]:
    R = np.zeros((N, N), dtype=np.uint8)
    # construct maximal vertical structure: full columns minus LOI point, symmetric
    for c in range(N):
        rows = [r for r in range(N) if r != c]
        for r in rows:
            R[r, c] = 1
    m = compute_rqa_metrics(R, min_diag_len=2, min_vert_len=2)
    total = int(R.sum())
    print(f'C N={N}: full off-diagonal R: LAM={m["laminarity"]:.4f}  '
          f'(total-N)/total={(total-N)/total:.4f}  LAM*total={m["laminarity"]*total:.1f}  '
          f'sum vert lengths qualifier vs off-diag pts={total-N}')
