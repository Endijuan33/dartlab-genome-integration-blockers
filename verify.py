#!/usr/bin/env python3
"""Verify manifest.sha256 and recompute headline counts from raw logs."""
import hashlib, json, pathlib, sys
root = pathlib.Path(__file__).resolve().parent
ok = True
for line in (root / "manifest.sha256").read_text().splitlines():
    if not line.strip(): continue
    digest, rel = line.split(None, 1)
    p = root / rel.strip().lstrip("*")
    actual = hashlib.sha256(p.read_bytes()).hexdigest() if p.exists() else "MISSING"
    status = "OK" if actual == digest else "MISMATCH"
    if status != "OK": ok = False
    print(f"{status} {rel.strip()}")
before = [json.loads(l) for l in (root/"logs/repro-before.log").read_text().splitlines() if l.startswith("{")]
after = [json.loads(l) for l in (root/"logs/repro-after-patches.log").read_text().splitlines() if l.startswith("{")]
print(f"repro cases before={len(before)} after={len(after)}")
print("unknown-key cases raised after patches:",
      sum(1 for c in after if c["case"].startswith("BLOCKER-01") and "raised" in c), "/ 6")
print("converged flags present after patches:",
      sum(1 for c in after if c["case"].startswith("BLOCKER-02") and c.get("result",{}).get("converged") is False), "/ 2 false")
lane_b = (root/"lanes/laneB.log").read_text()
print("laneB log bytes:", len(lane_b.encode()))
sys.exit(0 if ok else 1)
