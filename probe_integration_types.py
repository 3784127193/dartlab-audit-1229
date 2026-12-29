# -*- coding: utf-8 -*-
"""Integration probes: how six stdlib-only engines behave when fed values that come out of
ordinary scientific Python workflows (numpy scalars, bools, dict subclasses, generators)."""
import sys, json
sys.path.insert(0, r"D:\DSH666\poidh-bounty\preview-v0.1.0\engines\six-engine-preview")
import regret_matching, push_sum, ramsey, connectivity, queue_mm1, causal
import numpy as np

report = []

def probe(name, fn):
    try:
        r = fn()
        report.append({"probe": name, "outcome": "accepted", "result": str(r)[:160]})
        print(f"[ACCEPT] {name} -> {str(r)[:120]}")
    except Exception as e:
        report.append({"probe": name, "outcome": "raised", "exc": type(e).__name__, "msg": str(e)[:160]})
        print(f"[RAISE ] {name} -> {type(e).__name__}: {e}")

# numpy scalars from np.array / np.mean etc.
probe("queue: numpy.float64 rates", lambda: queue_mm1.queue({"arrival_rate": np.float64(2.0), "service_rate": np.float64(3.0)}))
probe("queue: numpy.int64 rates", lambda: queue_mm1.queue({"arrival_rate": np.int64(2), "service_rate": np.int64(3)}))
probe("regret: numpy matrix values", lambda: regret_matching.regret({"payoffs": [[np.int64(1), np.int64(0)], [np.int64(0), np.int64(1)]], "steps": 10}))
probe("regret: numpy.int64 steps", lambda: regret_matching.regret({"payoffs": [[1, 0], [0, 1]], "steps": np.int64(10)}))
probe("push_sum: numpy float initial", lambda: push_sum.push_sum({"initial": [np.float64(1.0), np.float64(2.0)], "edges": [[0, 1]], "steps": 3}))
probe("push_sum: numpy int64 edges", lambda: push_sum.push_sum({"initial": [1.0, 2.0], "edges": [[np.int64(0), np.int64(1)]], "steps": 3}))
probe("connectivity: numpy int64 nodes", lambda: connectivity.graph({"nodes": np.int64(3), "edges": [[0, 1]]}))
probe("connectivity: numpy int64 edge ids", lambda: connectivity.graph({"nodes": 3, "edges": [[np.int64(0), np.int64(1)]]}))
probe("ramsey: numpy.int64 nodes", lambda: ramsey.ramsey({"nodes": np.int64(3)}))
probe("causal: numpy int treatment row", lambda: causal.estimate({
    "treatment": "T", "outcome": "Y", "estimand": "ATE", "selection": "unselected",
    "confounders": ["C"], "mediators": [], "colliders": [], "adjust": ["C"],
    "observed": ["T", "Y", "C"], "edges": [["C", "T"], ["C", "Y"], ["T", "Y"]],
    "consistency": True, "exchangeability": True, "measurement": True, "temporal_order": True,
    "no_interference": True, "positivity": True,
}, [{"T": np.int64(1), "Y": np.float64(2.5), "C": np.int64(0)}, {"T": np.int64(0), "Y": np.float64(1.0), "C": np.int64(0)}]))

# bool as int in strict type() checks (type(True) is bool not int)
probe("queue: bool rate", lambda: queue_mm1.queue({"arrival_rate": True, "service_rate": 2}))
probe("regret: bool payoff (True/False as 1/0)", lambda: regret_matching.regret({"payoffs": [[True, False], [False, True]], "steps": 5}))
# tuple instead of list
probe("connectivity: tuple edges", lambda: connectivity.graph({"nodes": 3, "edges": ((0, 1), (1, 2))}))
probe("queue: int-string rate", lambda: queue_mm1.queue({"arrival_rate": "2", "service_rate": 3}))
probe("causal: numpy bool assumption flag", lambda: causal.identify({
    "treatment": "T", "outcome": "Y", "estimand": "ATE", "selection": "unselected",
    "confounders": [], "mediators": [], "colliders": [], "adjust": [],
    "observed": ["T", "Y"], "edges": [["T", "Y"]],
    "consistency": np.True_, "exchangeability": True, "measurement": True, "temporal_order": True,
    "no_interference": True, "positivity": True,
}))

with open(r"D:\DSH666\dartlab-work\results\integration_probes.json", "w", encoding="utf-8") as f:
    json.dump(report, f, indent=2)
print("\nsaved", len(report), "probes")
