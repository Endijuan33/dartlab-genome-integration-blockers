#!/usr/bin/env python3
"""Integration-blocker repro for DartLab Genome six-engine-preview @31a25e2.
Usage: python3 repro.py [engine_dir]   (default: ../../repo/engines/six-engine-preview)
Prints one JSON object per case. Exit 0 always (findings are data, not failures).
"""
import json, sys, pathlib
engine = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else pathlib.Path(__file__).resolve().parents[1] / "repo/engines/six-engine-preview"
sys.path.insert(0, str(engine))
from queue_mm1 import queue
from ramsey import ramsey
from connectivity import graph
from regret_matching import regret
from push_sum import push_sum
from causal import estimate, identify

def proto(**kw):
    p = dict(treatment='t', outcome='y', estimand='ATE', selection='unselected',
             confounders=[], mediators=[], colliders=[], adjust=[],
             observed=['t', 'y'], edges=[['t', 'y']])
    p.update(dict.fromkeys(['consistency','exchangeability','measurement',
                            'temporal_order','no_interference','positivity'], True))
    p.update(kw); return p

CASES = [
 ("BLOCKER-01a queue servers=2 ignored", lambda: queue({'arrival_rate':8,'service_rate':5,'servers':2})),
 ("BLOCKER-01b ramsey colors=3 ignored", lambda: ramsey({'nodes':5,'colors':3})),
 ("BLOCKER-01c graph directed ignored", lambda: graph({'nodes':2,'edges':[[0,1]],'directed':True})),
 ("BLOCKER-01d regret minimize ignored", lambda: regret({'payoffs':[[3,0],[0,1]],'steps':100,'minimize':True})),
 ("BLOCKER-01e push_sum weights ignored", lambda: push_sum({'initial':[0,10],'edges':[[0,1],[1,0]],'steps':50,'weights':[10,1]})),
 ("BLOCKER-01f causal effect=ATT ignored", lambda: estimate(proto(effect='ATT'), [{'t':0,'y':1},{'t':1,'y':4}])),
 ("BLOCKER-02a regret steps=1 no converged flag", lambda: regret({'payoffs':[[3,0],[0,1]],'steps':1})),
 ("BLOCKER-02b push_sum disconnected no status", lambda: push_sum({'initial':[0,100],'edges':[],'steps':100})),
 ("BLOCKER-03 causal estimate vs ipw n=2", lambda: estimate(proto(), [{'t':0,'y':1},{'t':1,'y':4}])),
 ("BLOCKER-04 causal edgeless declared treatment", lambda: identify(proto(observed=['t','y','z'], edges=[['z','y']]))),
 ("BLOCKER-05 causal abstain shape", lambda: estimate(proto(estimand='ate'), [{'t':0,'y':1},{'t':1,'y':4}])),
 ("NEGATIVE-01 queue rho>=1 honest", lambda: queue({'arrival_rate':5,'service_rate':5})),
 ("NEGATIVE-02 ramsey nodes=6", lambda: ramsey({'nodes':6})),
]
for name, fn in CASES:
    try:
        out = {"case": name, "result": fn()}
    except Exception as e:
        out = {"case": name, "raised": f"{type(e).__name__}: {e}"}
    print(json.dumps(out, sort_keys=True, allow_nan=False))
