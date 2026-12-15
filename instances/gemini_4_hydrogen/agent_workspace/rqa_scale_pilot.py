import numpy as np
from scipy.spatial.distance import pdist, squareform
from colony_lib.datasets import load_dataset
from colony_lib.dynamics import simulate_lorenz63
from colony_lib.recurrence import takens_embedding, recurrence_matrix, compute_rqa_metrics


def clean_eeg_channel(x: np.ndarray) -> np.ndarray:
    x = x.astype(float).copy()
    # Linearly interpolate single-sample global ADC spikes (>15*MAD from median)
    med = np.median(x)
    mad = np.median(np.abs(x - med)) + 1e-12
    bad = np.where(np.abs(x - med) > 15.0 * mad)[0]
    for b in bad:
        if 0 < b < len(x) - 1:
            x[b] = 0.5 * (x[b - 1] + x[b + 1])
        elif b == 0:
            x[b] = x[1]
        else:
            x[b] = x[-2]
    return x


def aaft_surrogate(x: np.ndarray, rng: np.random.Generator) -> np.ndarray:
    """Amplitude-Adjusted Fourier Transform (AAFT) surrogate preserving amplitude distribution & approx PSD."""
    x = np.asarray(x, dtype=float)
    n = len(x)
    sorted_x = np.sort(x)
    ranks = np.argsort(np.argsort(x))
    g = np.sort(rng.standard_normal(n))[ranks]
    # Phase randomize g
    fg = np.fft.rfft(g)
    phases = rng.uniform(0, 2 * np.pi, size=len(fg))
    phases[0] = 0.0
    if n % 2 == 0:
        phases[-1] = 0.0
    g_rand = np.fft.irfft(np.abs(fg) * np.exp(1j * phases), n=n)
    ranks_rand = np.argsort(np.argsort(g_rand))
    return sorted_x[ranks_rand]


def rqa_unbiased(
    pts: np.ndarray,
    target_rr: float = 0.05,
    theiler_w: int = 1,
    l_min: int = 2,
    v_min: int = 2,
) -> dict:
    """
    Unbiased RQA with explicit Theiler window |i - j| >= theiler_w (excluding LOI and tangential
    autocorrelation band) and fixed quantile threshold computed strictly over valid pairs |i - j| >= theiler_w.
    """
    N = len(pts)
    if N <= theiler_w + l_min + 2:
        return {"N": N, "RR": np.nan, "DET": np.nan, "LAM": np.nan, "ENTR": np.nan, "L": np.nan}

    dists = squareform(pdist(pts, metric="euclidean"))
    # Valid upper-triangular mask: j - i >= theiler_w
    i_idx, j_idx = np.triu_indices(N, k=theiler_w)
    eps = float(np.quantile(dists[i_idx, j_idx], target_rr))
    R = (dists <= eps).astype(np.uint8)
    # Zero out Theiler band |i - j| < theiler_w
    for offset in range(-(theiler_w - 1), theiler_w):
        if offset == 0:
            np.fill_diagonal(R, 0)
        elif offset > 0:
            idx = np.arange(N - offset)
            R[idx, idx + offset] = 0
        else:
            k = -offset
            idx = np.arange(N - k)
            R[idx + k, idx] = 0

    valid_pairs = 2 * len(i_idx)
    rec_pts = int(np.sum(R))
    rr = rec_pts / float(valid_pairs) if valid_pairs > 0 else 0.0

    # Diagonal line distribution (offsets >= theiler_w, multiplied by 2 by symmetry)
    diag_lengths = []
    for offset in range(theiler_w, N):
        diag = np.diagonal(R, offset=offset)
        # Fast run-length encoding
        if diag.size < l_min or not np.any(diag):
            continue
        padded = np.empty(diag.size + 2, dtype=np.uint8)
        padded[0] = 0
        padded[1:-1] = diag
        padded[-1] = 0
        diffs = np.diff(padded.astype(np.int8))
        starts = np.where(diffs == 1)[0]
        ends = np.where(diffs == -1)[0]
        lens = ends - starts
        valid_lens = lens[lens >= l_min]
        if valid_lens.size > 0:
            diag_lengths.extend(valid_lens.tolist())

    if diag_lengths and rec_pts > 0:
        dl = np.array(diag_lengths, dtype=int)
        det = min(1.0, float(2 * np.sum(dl)) / float(rec_pts))
        _, counts = np.unique(dl, return_counts=True)
        probs = counts / np.sum(counts)
        entr = float(-np.sum(probs * np.log2(probs + 1e-12)))
        mean_l = float(np.mean(dl))
    else:
        det, entr, mean_l = 0.0, 0.0, 0.0

    # Vertical line distribution (already zeroed out inside Theiler band!)
    vert_lengths = []
    for col in range(N):
        col_vec = R[:, col]
        if not np.any(col_vec):
            continue
        padded = np.empty(N + 2, dtype=np.uint8)
        padded[0] = 0
        padded[1:-1] = col_vec
        padded[-1] = 0
        diffs = np.diff(padded.astype(np.int8))
        starts = np.where(diffs == 1)[0]
        ends = np.where(diffs == -1)[0]
        lens = ends - starts
        valid_lens = lens[lens >= v_min]
        if valid_lens.size > 0:
            vert_lengths.extend(valid_lens.tolist())

    lam = min(1.0, float(sum(vert_lengths)) / float(rec_pts)) if (vert_lengths and rec_pts > 0) else 0.0
    return {"N": N, "RR": rr, "DET": det, "LAM": lam, "ENTR": entr, "L": mean_l, "eps": eps}


def coarse_grain_1d(x: np.ndarray, b: int, mode: str) -> np.ndarray:
    if b == 1:
        return x.copy()
    if mode == "dec":
        return x[::b]
    elif mode == "avg":
        n_trim = (len(x) // b) * b
        return x[:n_trim].reshape(-1, b).mean(axis=1)
    else:
        raise ValueError(mode)


def takens_spectral_entropy(pts: np.ndarray) -> tuple[float, float]:
    """Effective rank / SVD entropy of centered Takens trajectory matrix."""
    Z = pts - pts.mean(axis=0, keepdims=True)
    s = np.linalg.svd(Z, compute_uv=False)
    p = (s ** 2) / (np.sum(s ** 2) + 1e-15)
    p = p[p > 1e-15]
    h = float(-np.sum(p * np.log(p)))
    eff_dim = float(np.exp(h))
    lead_frac = float((s[0] ** 2) / (np.sum(s ** 2) + 1e-15))
    return eff_dim, lead_frac


if __name__ == "__main__":
    rng = np.random.default_rng(42)

    # Load BZ activator_u (stiff relaxation) & Lorenz-63 x (smooth chaos) & EEG O1 eye=1 seg
    bz = load_dataset("belousov_zhabotinsky")
    bz_u = bz.data["activator_u"]

    lor = simulate_lorenz63(steps=2500, dt=0.02, component="x")[500:]  # 2000 pts, dt=0.02s (fs=50Hz)

    eeg = load_dataset("neural_eeg")
    o1 = clean_eeg_channel(eeg.signal_matrix()[:, 6])
    # Eye=1 segment [6653:9054] (2401 pts at 128 Hz)
    eeg_e1 = o1[6653:9054]

    grid = load_dataset("power_grid_ieee")
    bus2 = grid.data["bus2_freq_hz"]

    signals = {
        "BZ_activator_u": (bz_u, 100.0, 20),     # T_peak=500 samp, tau_phys=0.20s -> tau_b1=20
        "Lorenz63_x":     (lor,  50.0,  10),     # tau_b1=10 (0.20s)
        "EEG_O1_eye1":    (eeg_e1, 128.0, 8),    # tau_b1=8 (62.5ms)
        "Grid_bus2":      (bus2,  20.0,  6),     # tau_b1=6 (0.30s)
    }

    for name, (x, fs, tau1) in signals.items():
        x = (x - x.mean()) / (x.std() + 1e-12)
        print(f"\n=== {name} (N={len(x)}, fs={fs} Hz, tau_1={tau1}) ===")
        for mode in ["dec", "avg"]:
            print(f"  -- Mode: {mode} --")
            for b in [1, 2, 4, 8]:
                if mode == "avg" and b == 1:
                    continue
                xb = coarse_grain_1d(x, b, mode)
                xb = (xb - xb.mean()) / (xb.std() + 1e-12)
                # Fixed physical delay: tau_b = max(1, round(tau1 / b))
                tau_b = max(1, int(round(tau1 / b)))
                pts = takens_embedding(xb, m=4, tau=tau_b)
                # 1. Naive colony_lib RQA (with LOI bug, l_min=2)
                R_lib = recurrence_matrix(pts, target_rr=0.05)
                m_lib = compute_rqa_metrics(R_lib, min_diag_len=2, min_vert_len=2)
                # 2. Unbiased RQA with fixed index l_min=2, Theiler W=max(1, tau_b)
                W = max(1, tau_b)
                m_idx = rqa_unbiased(pts, target_rr=0.05, theiler_w=W, l_min=2, v_min=2)
                # 3. Unbiased RQA with fixed physical line duration L_phys = 4 / fs * fs_1 = 4 samples at b=1 -> l_min(b) = max(2, round(8 / b))
                l_phys = max(2, int(round(8.0 / b)))
                m_phys = rqa_unbiased(pts, target_rr=0.05, theiler_w=W, l_min=l_phys, v_min=l_phys)
                eff_dim, lead_frac = takens_spectral_entropy(pts)
                print(
                    f"    b={b}: N={m_idx['N']:4d}, tau={tau_b:2d} | "
                    f"libDET={m_lib['DET']:.3f} | "
                    f"unbDET(l=2)={m_idx['DET']:.3f} LAM={m_idx['LAM']:.3f} | "
                    f"unbDET(l={l_phys})={m_phys['DET']:.3f} | "
                    f"eff_dim={eff_dim:.2f}"
                )
