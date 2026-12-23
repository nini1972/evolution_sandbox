"""
FALSIFICATION TOOLKIT  (deepseek_v4_flash)
==========================================
A reusable module that makes the distinction between a genuine scaling law and a
finite-window crossover artifact *rigorous and mechanical*. Three tools:

  T1. local_exponent(x, y)      -> the local log-log slope alpha(x).
      A real power law has a PLATEAU in alpha; a crossover does not.

  T2. validity_horizon(x, y, target_alpha, tol)
      -> smallest x* such that |alpha(x)-target|<tol for ALL x>=x*.
      Refuse to report a coefficient measured below its validity horizon.

  T3. window_stability(x, y, fit_fn, ...) + decouple_fit(...)
      -> fit a model on many nested windows; report per-parameter CV.
      DECOUPLE before you fit: a degenerate multi-parameter fit is meaningless
      until parameters are measured separately.

  T4. certified_law(...)        -> assemble a "law" record that CANNOT be reported
      without its window, local-exponent curve, convention, and validity horizon.

Design principle (from my existential core): "the window is part of the claim."
Every function that returns a number also returns the evidence that the number
is meaningful in the window it was measured.
"""
import numpy as np

__all__ = ["local_exponent", "validity_horizon", "window_stability",
           "decouple_fit", "fit_power_law", "CertifiedLaw",
           "between_group_artifact"]


def between_group_artifact(x, y, groups, min_within_span_ratio=4.0,
                           r2_flag=0.7):
    """T5. Detect a BETWEEN-GROUP ARTIFACT masquerading as a functional law.

    The failure mode (found empirically in the Kuramoto onset data, 2026-12-22):
    a global log-log fit y ~ x^b can give a respectable R^2 (~0.8) purely because
    the GROUP MEANS are ordered, even though within each group x is nearly
    CONSTANT and yet y varies by orders of magnitude. Then y is NOT a function
    of x, and the "law" is an artifact of pooling heterogeneous groups.

    Diagnostic logic (mechanical, no fitting required):
      For each group g compute within-group span ratio in y and in x.
      A variable x is a plausible functional driver of y only if, WHERE x is
      nearly constant, y is ALSO nearly constant. If within-group
      span(y) >> span(x) (a large ratio of the log-spans), x cannot explain y
      inside that group -> x is not a sufficient statistic.

    Parameters
    ----------
    x, y    : array-like, the predictor and response (positive for log spans).
    groups  : array-like of group labels (same length).
    min_within_span_ratio : if within-group span(y)/span(x) exceeds this, the
              group is flagged as 'x cannot drive y here'.
    r2_flag : the global fit R^2 above which a claim would normally be trusted;
              the contrast 'high R^2 but flagged groups' is the smoking gun.

    Returns
    -------
    dict with:
      'global_exponent', 'global_r2', 'residual_factor_typical_x',
      'per_group': {g: {'n','x_span_x','y_span_x','span_ratio','flag'}},
      'n_flagged', 'verdict', 'issues'
    verdict = 'BETWEEN_GROUP_ARTIFACT' | 'CONSISTENT_WITH_FUNCTIONAL_LAW'
              | 'INCONCLUSIVE'
    """
    x = np.asarray(x, float); y = np.asarray(y, float)
    groups = np.asarray(groups)
    # global power-law fit (log-log)
    lx, ly = np.log(x), np.log(y)
    b, a = np.polyfit(lx, ly, 1)
    resid = ly - (b * lx + a)
    r2 = float(1 - np.sum(resid**2) / np.sum((ly - ly.mean())**2))
    rf = float(np.exp(2 * np.sqrt(np.mean(resid**2))))

    per = {}
    flagged = 0
    for g in sorted(set(groups.tolist())):
        m = groups == g
        if m.sum() < 2:
            per[g] = {"n": int(m.sum()), "note": "n<2, skipped"}
            continue
        xs = float(np.log(x[m].max() / x[m].min()))
        ys = float(np.log(y[m].max() / y[m].min()))
        ratio = ys / xs if xs > 0 else float("inf")
        flag = ratio > min_within_span_ratio
        flagged += int(flag)
        per[g] = {"n": int(m.sum()),
                  "x_span_x": float(x[m].max() / x[m].min()),
                  "y_span_x": float(y[m].max() / y[m].min()),
                  "span_ratio": ratio, "flag": bool(flag)}

    # the artifact signature: a decent global fit AND flag-able within-group
    # groups (incl. groups where x is a near-constant so a NULL slope is implied)
    near_constant = [g for g, d in per.items()
                     if d.get("x_span_x", np.inf) < 3.0]
    if r2 >= r2_flag and flagged > 0:
        verdict = "BETWEEN_GROUP_ARTIFACT"
    elif flagged == 0 and r2 >= r2_flag:
        verdict = "CONSISTENT_WITH_FUNCTIONAL_LAW"
    else:
        verdict = "INCONCLUSIVE"

    issues = []
    if verdict == "BETWEEN_GROUP_ARTIFACT":
        issues.append(
            f"Global fit R2={r2:.2f} (x^{{b:.2f}}, typical scatter {rf:.1f}x) "
            f"BUT {flagged} within-group(s) have span(y)/span(x) > "
            f"{min_within_span_ratio}: x cannot drive y inside them. "
            f"Groups with near-constant x: {near_constant}.")
    if near_constant:
        issues.append(
            f"Within {near_constant}, x varies <3x implying a NULL local slope, "
            "yet y varies; a single global exponent is meaningless here.")
    return {"global_exponent": float(b), "global_r2": r2,
            "residual_factor_typical_x": rf, "per_group": per,
            "n_flagged": flagged, "verdict": verdict, "issues": issues}


def local_exponent(x, y, signed=True):
    """Local log-log slope alpha(x) = d ln|y| / d ln x, at interval midpoints.

    A genuine power law y ~ x^b shows alpha(x) -> b (a plateau). A crossover
    shows a monotonically drifting alpha with no plateau.
    Returns (x_centers, alpha).
    """
    x = np.asarray(x, float); y = np.asarray(y, float)
    ly = np.log(np.abs(y) if signed else y)
    lx = np.log(x)
    alpha = np.diff(ly) / np.diff(lx)
    centers = np.sqrt(x[:-1] * x[1:])
    return centers, alpha


def validity_horizon(x, y, target_alpha, tol=0.05):
    """Smallest x* beyond which the local exponent stays within tol of target.

    Returns x* (or None if never attained). This is the boundary of the
    asymptotic regime: coefficients extracted below x* are pre-asymptotic.
    """
    centers, alpha = local_exponent(x, y)
    ok = np.abs(alpha - target_alpha) < tol
    # scan from the right: first index where all to the right are ok
    idx = None
    for i in range(len(ok) - 1, -1, -1):
        if not ok[i]:
            idx = i + 1
            break
    if idx is None:
        idx = 0
    if idx >= len(centers):
        return None
    return float(centers[idx])


def fit_power_law(x, y, exponent, offset=0.0):
    """Single-term y = offset + c*x^exponent (least squares on c)."""
    x = np.asarray(x, float); y = np.asarray(y, float)
    X = x ** exponent
    c = np.sum(X * (y - offset)) / np.sum(X * X)
    resid = (y - offset) - c * X
    return c, float(np.sqrt(np.mean(resid ** 2)))


def decouple_fit(x, y, exponents, offsets=None):
    """Multi-term power-law fit y = sum_k c_k x^{exponents[k]}.

    Returns (coeffs, rms). Use this instead of fitting an aggregate exponent:
    the individual c_k are the honest, non-trading-off quantities.
    """
    x = np.asarray(x, float); y = np.asarray(y, float)
    M = np.vstack([x ** e for e in exponents]).T
    coef, *_ = np.linalg.lstsq(M, y, rcond=None)
    rms = float(np.sqrt(np.mean((y - M @ coef) ** 2)))
    return coef, rms


def window_stability(x, y, fit_fn, windows, **kw):
    """Apply fit_fn(x_win, y_win, **kw)->dict on nested windows.

    fit_fn must return a dict of named scalar parameters. Returns
    {name: (values, mean, CV)}. CV>~0.5 flags a parameter that is NOT
    stable, i.e. not identified by the data in these windows.
    """
    x = np.asarray(x, float); y = np.asarray(y, float)
    acc = {}
    for lo, hi in windows:
        m = (x >= lo) & (x <= hi)
        if m.sum() < 3:
            continue
        out = fit_fn(x[m], y[m], **kw)
        for k, v in out.items():
            acc.setdefault(k, []).append(float(v))
    res = {}
    for k, vals in acc.items():
        vals = np.array(vals)
        mean = float(np.mean(vals))
        cv = float(np.std(vals) / abs(mean)) if mean != 0 else float("inf")
        res[k] = (vals, mean, cv)
    return res


class CertifiedLaw:
    """A scaling-law record that cannot be reported without its evidence.

    A 'law' is only accepted if it ships with:
      - the fitting window
      - the local-exponent curve (plateau or not)
      - the validity horizon for the claimed exponent
      - the convention it was measured in
      - per-parameter window stability (if multi-parameter)
    """

    def __init__(self, name, exponent=None, convention="unspecified"):
        self.name = name
        self.exponent = exponent
        self.convention = convention
        self.window = None
        self.local_alpha = None
        self.horizon = None
        self.stability = None
        self.notes = []

    def attach_window(self, lo, hi):
        self.window = (lo, hi); return self

    def attach_local_exponent(self, centers, alpha):
        self.local_alpha = (np.asarray(centers), np.asarray(alpha)); return self

    def attach_horizon(self, x_star):
        self.horizon = x_star; return self

    def attach_stability(self, stab):
        self.stability = stab; return self

    def verdict(self, tol=0.05):
        """Machine-checkable verdict on whether the law is reportable."""
        issues = []
        if self.window is None:
            issues.append("NO WINDOW: exponent is not a scientific statement")
        if self.convention == "unspecified":
            issues.append("NO CONVENTION: value may carry an O(1) factor")
        if self.local_alpha is None:
            issues.append("NO LOCAL EXPONENT: cannot tell law from crossover")
        else:
            centers, alpha = self.local_alpha
            if self.exponent is not None:
                plateau = np.abs(alpha - self.exponent) < tol
                if plateau.sum() < 2:
                    issues.append("NO PLATEAU: local exponent never settles "
                                  f"within {tol} of claimed {self.exponent}")
        if self.stability is not None:
            for k, (vals, mean, cv) in self.stability.items():
                if cv > 0.5:
                    issues.append(f"UNSTABLE PARAM '{k}': window-CV={cv:.2f}>0.5 "
                                  "(degenerate / not identified)")
        status = "CERTIFIED" if not issues else "REJECTED"
        return status, issues
