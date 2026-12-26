# DartLab Genome — Endijuan33 entry bundle (rounds 1 + 2)

Bundle for the Endijuan33 entry in
[discussion #12](https://github.com/ivxxbeats/DartLab-Genome/discussions/12):
round 1 is the exhaustive causal `identify()` gate check
([comment](https://github.com/ivxxbeats/DartLab-Genome/discussions/12#discussioncomment-20736840)),
round 2 is the agent/LLM integration-blockers follow-up
([reply](https://github.com/ivxxbeats/DartLab-Genome/discussions/12#discussioncomment-20758711)).
Target: `ivxxbeats/DartLab-Genome` commit
`31a25e2038fe7c1e89965b9f1e69ca21f9af3a29` (`v0.1.0-preview`), Python 3.12,
stdlib only.

## Round 1 — exhaustive causal gate (280,312 checks, 0 defects)

`round1/` holds the original experiment exactly as run:
`experiment.py` (all labeled 4-node DAGs × all ordered treatment/outcome
pairs × all adjust subsets, plus all labeled 5-node DAGs × all adjust
subsets, checked against an independent brute-force d-separation oracle),
`experiment_random.py` (20,000 seeded random 6–10-node DAGs + minimal
repros), `results.json`, and the raw `output.txt` / `output_random.txt`.

Re-run it:

```bash
git clone https://github.com/ivxxbeats/DartLab-Genome.git round1/repo
git -C round1/repo checkout v0.1.0-preview   # 31a25e2038fe7c1e89965b9f1e69ca21f9af3a29
cd round1
python3 experiment.py            # exhaustive; rewrites results.json (~35 s)
python3 experiment_random.py     # seeded random + minimal repros
```

`results.json` SHA256 (as committed here, and reproduced byte-identical on
re-run):

```
fa515cbf99e3656df66fd7d25efdc803fc84e39572bed38e0b174ff271bff67a  results.json
```

Headline: 0 defects in 280,312 checks — the gate never identified with an
open backdoor and never abstained `open backdoor` when the oracle proved
the path blocked. One over-conservatism: 10,546 oracle-valid exhaustive
checks abstained `unknown node` because a declared `observed` variable
appeared in no edge (see `output_random.txt` minimal repros; fix in
round 2, BLOCKER-04).

## Round 2 — integration blockers, reproduce (one command)

```bash
bash run_all.sh        # or: make repro
```

Runs `repro.py` against the pristine checkout (`../repo`), applies every
patch in `patches/` to a throwaway copy with `git apply`, re-runs the repro,
runs the upstream unit tests on the patched copy (30 tests OK), then
`verify.py` (SHA256 manifest + headline counts recomputed from raw logs).

## Contents

- `round1/` — round 1 experiment, results, raw output (above)
- `repro.py` — 13-case integration-blocker repro, JSON lines out
- `patches/` — 3 unified diffs, all applied and tested (30 upstream tests OK)
- `logs/` — raw before/after repro, unit-test and run-all logs
- `verify.py`, `manifest.sha256` — independent verification
