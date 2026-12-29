# -*- coding: utf-8 -*-
"""
Deterministic, stdlib+scipy reproduction for DartLab Genome v0.1.0-preview audits
submitted to poidh #1617 / #1618 by an AI agent (operator-authorised).

Experiments
  E1  regret_matching.regret: certificate bracketing vs an independent LP oracle (scipy HiGHS)
      on seeded random rectangular zero-sum games, 2..5 rows/cols, varied payoff scales.
  E2  queue_mm1.queue: exact-rational (Fraction) audit of stability and Wq across
      nextafter(m, 0) ULP-neighbours and random rate pairs over the documented domain.

Run:  python reproduce.py --out results/
"""
import argparse, json, math, os, platform, random, sys, time
from fractions import Fraction as F

ENG_DIR = os.environ.get("DARTLAB_ENGINE_DIR", r"D:\DSH666\poidh-bounty\preview-v0.1.0\engines\six-engine-preview")
sys.path.insert(0, ENG_DIR)
import regret_matching, queue_mm1  # noqa: E402

try:
    import numpy as np
    import scipy
    from scipy.optimize import linprog
except Exception as e:  # pragma: no cover
    raise SystemExit("scipy/numpy required: " + repr(e))


def lp_value(M):
    """Independent zero-sum value oracle (row player maximises; LP in HiGHS)."""
    A = np.array(M, dtype=float)
    r, c = A.shape
    cobj = np.zeros(r + 1)
    cobj[-1] = -1.0
    Aub = np.zeros((c, r + 1))
    for j in range(c):
        Aub[j, :r] = -A[:, j]
        Aub[j, -1] = 1.0
    Aeq = np.zeros((1, r + 1))
    Aeq[0, :r] = 1.0
    res = linprog(cobj, A_ub=Aub, b_ub=np.zeros(c), A_eq=Aeq, b_eq=[1.0],
                  bounds=[(0, None)] * r + [(None, None)], method="highs")
    if not res.success:
        return None
    return float(-res.fun)


def experiment_regret(seed=12345, games=500):
    rng = random.Random(seed)
    scales = [1, 3, 10, 100, 1000, 1e5, 1e7]
    rows = []
    exceptions = 0
    tested = 0
    violations = 0
    max_gap = 0.0
    t0 = time.time()
    while tested < games:
        r = rng.choice([2, 3, 4, 5])
        c = rng.choice([2, 3, 4, 5])
        scale = rng.choice(scales)
        M = [[rng.randint(-10, 10) * scale for _ in range(c)] for _ in range(r)]
        try:
            out = regret_matching.regret({"payoffs": M, "steps": 2000})
        except Exception:
            exceptions += 1
            continue
        v = lp_value(M)
        if v is None:
            continue
        tested += 1
        low, up = out["lower_value"], out["upper_value"]
        tol = 1e-6 * max(1.0, abs(v))
        ok = (low <= v + tol) and (up >= v - tol) and (out["duality_gap"] >= 0)
        if not ok:
            violations += 1
            rows.append({"M": M, "v_star": v, "lower": low, "upper": up})
        max_gap = max(max_gap, out["duality_gap"])
    return {
        "experiment": "E1 regret_matching bounds vs independent HiGHS LP",
        "seed": seed, "games_requested": games, "games_tested": tested,
        "exceptions_during_generation": exceptions, "certificate_violations": violations,
        "max_duality_gap_seen": max_gap, "elapsed_s": round(time.time() - t0, 2),
        "scales": scales, "steps_per_game": 2000, "violating_games": rows[:20],
    }


def experiment_queue(nextafter_pairs=200000, random_pairs=20000, seed=20261229):
    rng = random.Random(seed)
    false_unstable = []
    tested_ulp = 0
    t0 = time.time()
    for _ in range(nextafter_pairs):
        m = 10 ** rng.uniform(-9, 9)
        a = math.nextafter(m, 0.0)
        if a > 1e9 or a < 0 or m > 1e9:
            continue
        tested_ulp += 1
        r = queue_mm1.queue({"arrival_rate": a, "service_rate": m})
        if (a < m) != r["stable"]:
            false_unstable.append({"a": a, "m": m, "stable_engine": r["stable"]})
    max_rel = 0.0
    tested_rand = 0
    worst = None
    for _ in range(random_pairs):
        m = 10 ** rng.uniform(-9, 9)
        a = 10 ** rng.uniform(-9, 9)
        if a > 1e9 or m > 1e9:
            continue
        r = queue_mm1.queue({"arrival_rate": a, "service_rate": m})
        tested_rand += 1
        if r["stable"]:
            exact = F(a) / (F(m) * (F(m) - F(a)))
            rel = abs(F(r["mean_wait_queue"]) - exact) / exact
            if rel > max_rel:
                max_rel = rel
                worst = {"a": a, "m": m, "engine_wq": r["mean_wait_queue"], "exact_wq_float": float(exact), "rel_err": float(rel)}
        else:
            # just outside stability must report stable False and null moments
            if not (r["mean_wait_queue"] is None and r["mean_system_time"] is None):
                false_unstable.append({"a": a, "m": m, "issue": "unstable_with_moments"})
    return {
        "experiment": "E2 queue_mm1 exact Fraction audit",
        "seed": seed, "ulp_pairs_tested": tested_ulp,
        "stability_or_moment_mismatches": len(false_unstable), "mismatch_examples": false_unstable[:10],
        "random_rate_pairs_tested": tested_rand, "max_relative_error_Wq": float(max_rel),
        "worst_case": worst, "elapsed_s": round(time.time() - t0, 2),
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=os.path.join(os.path.dirname(os.path.abspath(__file__)), "results"))
    args = ap.parse_args()
    os.makedirs(args.out, exist_ok=True)
    meta = {"python": platform.python_version(), "platform": platform.platform(),
            "numpy": np.__version__, "scipy": scipy.__version__, "engine_dir": ENG_DIR,
            "engine_import": regret_matching.__file__}
    e1 = experiment_regret()
    e2 = experiment_queue()
    payload = {"meta": meta, "E1_regret_certificate_oracle": e1, "E2_queue_exact_ulp": e2}
    path = os.path.join(args.out, "audit_results.json")
    with open(path, "w", encoding="utf-8") as f:
        json.dump(payload, f, indent=2)
    print(json.dumps(payload, indent=2))


if __name__ == "__main__":
    main()
