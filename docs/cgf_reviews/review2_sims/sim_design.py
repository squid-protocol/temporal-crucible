"""Review-2 simulation 3: three design artefacts in the CGF primary, each with NO difference in transmission by kind.
Synthetic data only; outcomes independent across rows so the model-based SE is valid.

  timing     both kinds transmit the callee's change to 30% of callers; kind A callers are mostly adapted IN the
             event commit, kind B callers mostly afterwards. O2 = "changes 1-90 days later and not in the event commit".
  inherit_drop   callers in a descendant class change more (logOR 0.7) whatever the call kind; 'inherited' kind exists
             only for descendants. Model WITHOUT the descends covariate (what a collinearity drop leaves).
  inherit_keep   same world, descends covariate kept; the kind coefficient is identified only by the few object-kind
             callers that sit in a descendant class (share q of descendants).
  mixed_only one contrast where only a share s of strata hold both kinds: how much information is left.
"""
import os
import sys
import numpy as np
from multiprocessing import Pool
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import clogit as C


def gen(seed, scen, par):
    rng = np.random.default_rng(seed)
    S = 1500
    ev, X, y = [], [], []
    for s in range(S):
        n = int(min(3 + rng.zipf(1.9), 30))
        if scen == "timing":
            kind = (rng.random(n) < 0.5).astype(float)
            transmit = rng.random(n) < 0.30
            atomic = transmit & (rng.random(n) < np.where(kind == 1, 0.2, 0.7))
            lagged = (transmit & ~atomic) | (rng.random(n) < 0.10)
            yy = (lagged & ~atomic).astype(float)
            xx = kind[:, None]
        elif scen in ("inherit_drop", "inherit_keep"):
            desc = (rng.random(n) < 0.15).astype(float)
            inh = desc * (rng.random(n) >= par)  # share par of descendants call through another object
            p = 1 / (1 + np.exp(-(-1.5 + 0.7 * desc)))
            yy = (rng.random(n) < p).astype(float)
            xx = inh[:, None] if scen == "inherit_drop" else np.column_stack([inh, desc])
        else:  # mixed_only: true logOR 0.405 (OR 1.5); only share par of strata have both kinds
            if rng.random() < par:
                kind = (rng.random(n) < 0.5).astype(float)
            else:
                kind = np.full(n, float(rng.random() < 0.5))
            p = 1 / (1 + np.exp(-(-1.5 + 0.405 * kind)))
            yy = (rng.random(n) < p).astype(float)
            xx = kind[:, None]
        ev += [s] * n; X.append(xx); y.append(yy)
    return np.array(ev), np.vstack(X), np.concatenate(y)


def one(args):
    seed, scen, par = args
    ev, X, y = gen(seed, scen, par)
    Xp, yp, mask, rows = C.pack(ev, X, y)
    try:
        beta, U, bread, _ = C.fit(Xp, yp, mask)
    except Exception:
        return (np.nan, np.nan)
    return beta[0], np.sqrt(bread[0, 0])


def main():
    reps = int(sys.argv[1]) if len(sys.argv) > 1 else 200
    for scen, par in (("timing", 0), ("inherit_drop", 0.03), ("inherit_keep", 0.03), ("inherit_keep", 0.005),
                      ("mixed_only", 1.0), ("mixed_only", 0.05), ("mixed_only", 0.01)):
        with Pool(10) as pool:
            out = np.array(pool.map(one, [(900 + i, scen, par) for i in range(reps)]))
        b, se = out[:, 0], out[:, 1]
        ok = np.isfinite(b) & np.isfinite(se) & (se > 0) & (se < 50)
        z = b[ok] / se[ok]
        print(f"{scen:13s} par={par:<6} reps={ok.sum()}/{reps} mean logOR={np.mean(b[ok]):+.3f} (OR {np.exp(np.mean(b[ok])):.2f}) "
              f"median SE={np.median(se[ok]):.3f} -> min detectable OR at 80% ~ {np.exp(2.8 * np.median(se[ok])):.2f}; "
              f"CI wholly > 1 in {np.mean(z > 1.96):.3f}; wholly < 1 in {np.mean(z < -1.96):.3f}", flush=True)


if __name__ == "__main__":
    main()
