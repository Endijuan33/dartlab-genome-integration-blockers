#!/usr/bin/env python3
"""Exhaustive test of DartLab Genome causal identify() backdoor gate.

Oracle (independent): Pearl backdoor criterion via brute-force simple-path
enumeration in the graph with outgoing treatment edges deleted.
  Z is a valid backdoor set iff
   (a) no member of Z is a descendant of treatment, and
   (b) every simple path between treatment and outcome in the
       outgoing-edges-deleted graph is blocked by Z, where a path is blocked
       iff it contains a non-collider in Z, or a collider that is not in Z
       and has no descendant in Z.

Engine expectation: IDENTIFIED_UNDER_ASSUMPTIONS iff oracle-valid, except
documented/protocol abstentions classified separately:
   - 'reverse temporal order' when outcome is an ancestor of treatment
   - 'unknown node' when treatment/outcome/adjust node appears in no edge
   - 'post-treatment adjustment' when Z contains a descendant (oracle-invalid)

Coverage: all labeled DAGs on 4 nodes x all ordered (treatment,outcome)
pairs x all adjust subsets; all labeled DAGs on 5 nodes with distinguished
treatment=0,outcome=1 (covers all ordered pairs up to relabeling) x all
adjust subsets. Stdlib only, deterministic.
"""
import itertools, json, sys, time
from collections import Counter, defaultdict

sys.path.insert(0, "repo/engines/six-engine-preview")
import causal  # engine under test (local, authorized)

ASSUMPTIONS = dict(consistency=True, exchangeability=True, measurement=True,
                   temporal_order=True, no_interference=True, positivity=True)

def all_dags(n):
    pairs = [(i, j) for i in range(n) for j in range(n) if i != j]
    for mask in range(1 << len(pairs)):
        edges = [pairs[k] for k in range(len(pairs)) if mask >> k & 1]
        # acyclicity via Kahn
        indeg = [0]*n; adj = defaultdict(list)
        for u, v in edges:
            adj[u].append(v); indeg[v] += 1
        stack = [i for i in range(n) if indeg[i] == 0]; seen = 0
        while stack:
            u = stack.pop(); seen += 1
            for v in adj[u]:
                indeg[v] -= 1
                if indeg[v] == 0: stack.append(v)
        if seen == n:
            yield edges

def descendants(edges, src):
    adj = defaultdict(list)
    for u, v in edges: adj[u].append(v)
    out, stack = set(), [src]
    while stack:
        u = stack.pop()
        for v in adj[u]:
            if v not in out:
                out.add(v); stack.append(v)
    return out

def ancestors_of(edges, node):
    return {u for u in range(10) if node in descendants(edges, u)}

def oracle_valid(edges, t, y, z):
    """Backdoor criterion by simple-path enumeration (outgoing t edges cut)."""
    if z & descendants(edges, t):
        return False
    cut = [(u, v) for u, v in edges if u != t]
    undirected = defaultdict(list)
    directed = set(cut)
    for u, v in cut:
        undirected[u].append(v); undirected[v].append(u)
    desc_cache = {}
    def has_desc_in_z(c):
        if c not in desc_cache:
            desc_cache[c] = bool(descendants(edges, c) & z)
        return desc_cache[c]
    # enumerate simple paths t -> y
    def dfs(path):
        u = path[-1]
        if u == y:
            return path_blocked(path)
        for v in undirected[u]:
            if v not in path:
                if not dfs(path + [v]):
                    return False
        return True
    def path_blocked(path):
        for i in range(1, len(path)-1):
            a, b, c = path[i-1], path[i], path[i+1]
            collider = (a, b) in directed and (c, b) in directed
            if collider:
                if b not in z and not has_desc_in_z(b):
                    return True   # closed collider blocks
            else:
                if b in z:
                    return True   # conditioned non-collider blocks
        return False
    return dfs([t])

def protocol(n, edges, t, y, z):
    names = [f"n{i}" for i in range(n)]
    return dict(treatment=names[t], outcome=names[y], estimand="ATE",
                selection="unselected", confounders=[], mediators=[],
                colliders=[], adjust=[names[i] for i in sorted(z)],
                observed=names,
                edges=[[names[u], names[v]] for u, v in edges],
                **ASSUMPTIONS)

def run(n, fixed_pair=None):
    cats = Counter(); examples = {}
    dags = 0; checks = 0
    for edges in all_dags(n):
        dags += 1
        nodes_in_edges = {x for e in edges for x in e}
        pairs = [fixed_pair] if fixed_pair else \
            [(t, y) for t in range(n) for y in range(n) if t != y]
        for t, y in pairs:
            rest = [i for i in range(n) if i not in (t, y)]
            y_anc_of_t = t in descendants(edges, y)
            for r in range(len(rest)+1):
                for z_tuple in itertools.combinations(rest, r):
                    z = set(z_tuple); checks += 1
                    res = causal.identify(protocol(n, edges, t, y, z))
                    valid = oracle_valid(edges, t, y, z)
                    isolated = not ({t, y} | z) <= nodes_in_edges
                    if res["status"] == "IDENTIFIED_UNDER_ASSUMPTIONS":
                        cat = "identified_valid" if valid else "DEFECT_identified_but_open_backdoor"
                    else:
                        reason = res["reason"]
                        if reason == "post-treatment adjustment":
                            cat = "abstain_post_treatment_oracle_invalid" if not valid \
                                  else "DEFECT_post_treatment_but_valid"
                        elif reason == "reverse temporal order":
                            cat = "abstain_reverse_temporal" if y_anc_of_t \
                                  else "DEFECT_reverse_but_not_ancestor"
                        elif reason == "unknown node":
                            cat = ("abstain_unknown_node_isolated_valid" if isolated and valid
                                   else "abstain_unknown_node_isolated_invalid" if isolated
                                   else "DEFECT_unknown_node_not_isolated")
                        elif reason == "open backdoor":
                            cat = "abstain_open_backdoor_oracle_invalid" if not valid \
                                  else "DEFECT_open_backdoor_but_blocked"
                        else:
                            cat = f"abstain_other:{reason}"
                    cats[cat] += 1
                    if cat.startswith("DEFECT") or cat.startswith("abstain_unknown"):
                        examples.setdefault(cat, []).append(
                            dict(edges=edges, t=t, y=y, z=sorted(z), result=res,
                                 oracle_valid=valid))
    return dict(n=n, dags=dags, checks=checks, categories=dict(cats),
                examples={k: v[:5] for k, v in examples.items()},
                example_counts={k: len(v) for k, v in examples.items()})

if __name__ == "__main__":
    t0 = time.time()
    out = {}
    out["4node_all_pairs"] = run(4)
    print(json.dumps(out["4node_all_pairs"], indent=1, default=str))
    print(f"# 4-node elapsed {time.time()-t0:.1f}s", flush=True)
    out["5node_fixed_pair"] = run(5, fixed_pair=(0, 1))
    print(json.dumps(out["5node_fixed_pair"], indent=1, default=str))
    print(f"# total elapsed {time.time()-t0:.1f}s")
    with open("results.json", "w") as f:
        json.dump(out, f, indent=1, default=str)
