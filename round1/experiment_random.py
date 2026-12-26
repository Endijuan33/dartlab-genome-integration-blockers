#!/usr/bin/env python3
"""Seeded random larger DAGs (6-10 nodes) vs same oracle + minimal repros."""
import itertools, json, random, sys
from collections import Counter
sys.path.insert(0, ".")
from experiment import oracle_valid, protocol, descendants
sys.path.insert(0, "repo/engines/six-engine-preview")
import causal

rng = random.Random(20261225)
cats = Counter(); defects = []
for trial in range(20000):
    n = rng.choice([6, 7, 8, 9, 10])
    order = list(range(n)); rng.shuffle(order)
    pos = {v: i for i, v in enumerate(order)}
    p = rng.choice([0.15, 0.25, 0.4])
    edges = [(u, v) for u in range(n) for v in range(n)
             if pos[u] < pos[v] and rng.random() < p]
    t, y = rng.sample(range(n), 2)
    rest = [i for i in range(n) if i not in (t, y)]
    z = {i for i in rest if rng.random() < 0.4}
    if len(z) > 8: continue
    res = causal.identify(protocol(n, edges, t, y, z))
    valid = oracle_valid(edges, t, y, z)
    nodes_in_edges = {x for e in edges for x in e}
    isolated = not ({t, y} | z) <= nodes_in_edges
    y_anc = t in descendants(edges, y)
    if res["status"] == "IDENTIFIED_UNDER_ASSUMPTIONS":
        cat = "identified_valid" if valid else "DEFECT_identified_but_open"
    elif res["reason"] == "unknown node" and isolated:
        cat = "abstain_unknown_isolated_valid" if valid else "abstain_unknown_isolated_invalid"
    elif res["reason"] == "reverse temporal order" and y_anc:
        cat = "abstain_reverse_temporal"
    elif res["reason"] in ("post-treatment adjustment", "open backdoor") and not valid:
        cat = f"abstain_{res['reason']}_oracle_invalid"
    else:
        cat = f"DEFECT_other:{res}"
    cats[cat] += 1
    if cat.startswith("DEFECT"):
        defects.append(dict(n=n, edges=edges, t=t, y=y, z=sorted(z), result=res, valid=valid))
print(json.dumps(dict(trials=sum(cats.values()), categories=dict(cats),
                      defects=defects[:5]), indent=1, default=str))

# Minimal repros of the isolated-node over-conservatism
print("\n# minimal repros")
cases = {
  "randomized treatment, no t->y edge in declared DAG (t isolated)":
    protocol(3, [(2, 1)], 0, 1, set()),
  "valid adjustment plus one edgeless baseline covariate in adjust set":
    protocol(4, [(2, 0), (2, 1), (0, 1)], 0, 1, {2, 3}),
  "same without the edgeless covariate":
    protocol(4, [(2, 0), (2, 1), (0, 1)], 0, 1, {2}),
}
for name, proto in cases.items():
    print(name, "->", causal.identify(proto))
