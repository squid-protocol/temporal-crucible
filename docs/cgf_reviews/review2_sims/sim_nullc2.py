"""Review-2 simulation 2b: same worlds as sim_nullc.py, two readings of "rate ratio linked/matched":
  pooled   sum(linked y)/n_linked  over  sum(matched y)/n_matched   (callers with 3 matches weigh 3x in the denominator)
  per-set  mean(linked y)  over  mean over linked callers of (mean y of that caller's matched set)
Gate: 95% cluster-bootstrap CI (over callees) wholly > 1. No transmission in any world."""
import os
import sys
import numpy as np
from multiprocessing import Pool
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sim_nullc as N


def both(R):
    m = R[:, 2] > 0
    return (R[m, 1].mean() / (R[m, 3].sum() / R[m, 2].sum()), R[m, 1].mean() / np.mean(R[m, 3] / R[m, 2]))


def one(args):
    seed, scen = args
    R = N.world(seed, scen)
    est = both(R)
    rng = np.random.default_rng(seed + 7)
    ks = np.unique(R[:, 0]); idx = {k: np.flatnonzero(R[:, 0] == k) for k in ks}
    bs = np.array([both(R[np.concatenate([idx[k] for k in rng.choice(ks, len(ks))])]) for _ in range(300)])
    lo = np.percentile(bs, 2.5, axis=0); hi = np.percentile(bs, 97.5, axis=0)
    return (*est, *lo, *hi, np.mean(R[:, 2] == 0))


if __name__ == "__main__":
    reps = int(sys.argv[1]) if len(sys.argv) > 1 else 100
    for scen in ("measured", "assort", "bursty"):
        with Pool(8) as pool:
            o = np.array(pool.map(one, [(500 + i, scen) for i in range(reps)]))
        print(f"{scen:9s} reps={reps} unmatched share {o[:, 6].mean():.3f} | pooled RR mean {o[:, 0].mean():.3f}, gate passes {np.mean(o[:, 2] > 1):.3f}, CI wholly<1 {np.mean(o[:, 4] < 1):.3f} "
              f"| per-set RR mean {o[:, 1].mean():.3f}, gate passes {np.mean(o[:, 3] > 1):.3f}, CI wholly<1 {np.mean(o[:, 5] < 1):.3f}", flush=True)
