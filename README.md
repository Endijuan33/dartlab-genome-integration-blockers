# DartLab Genome — integration blockers follow-up (round 2)

Follow-up bundle to the Endijuan33 comment in discussion #12
(exhaustive causal `identify()` gate check, 280,312 cases). This round adds
agent/LLM integration blockers, tested patches, and one-command reproduction.
Target: `ivxxbeats/DartLab-Genome` commit
`31a25e2038fe7c1e89965b9f1e69ca21f9af3a29` (`v0.1.0-preview`).

## Reproduce (one command)

```bash
bash run_all.sh        # or: make repro
```

Runs `repro.py` against the pristine checkout (`../repo`), applies every
patch in `patches/` to a throwaway copy with `git apply`, re-runs the repro,
runs the upstream unit tests on the patched copy, then `verify.py`
(SHA256 manifest + headline counts recomputed from raw logs).

## Contents

- `COMMENT-FINAL.md` — ready-to-paste GitHub follow-up comment (English)
- `repro.py` — 13-case integration-blocker repro, JSON lines out
- `patches/` — 3 unified diffs, all applied and tested (30 upstream tests OK)
- `logs/` — raw before/after repro, unit-test and run-all logs
- `lanes/` — lane notes: competitor positioning/docs, 116-case engine
  experiment, causal/packaging analysis
- `verify.py`, `manifest.sha256` — independent verification

Nothing here has been published; the comment is a draft for the maintainer
thread pending the author's decision.
