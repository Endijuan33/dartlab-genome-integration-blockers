#!/usr/bin/env bash
# One-command reproducibility: bash run_all.sh
set -euo pipefail
cd "$(dirname "$0")"
export PYTHONDONTWRITEBYTECODE=1
python3 repro.py > logs/repro-before.log
TMP="$(mktemp -d)"; trap 'rm -rf "$TMP"' EXIT
cp -r ../repo "$TMP/repo"
cd "$TMP/repo"
for p in "$OLDPWD"/patches/*.diff; do git apply "$p"; done
cd "$OLDPWD"
python3 repro.py "$TMP/repo/engines/six-engine-preview" > logs/repro-after-patches.log
(cd "$TMP/repo/engines/six-engine-preview" && python3 -m unittest discover -s . -p 'test_*.py' > "$OLDPWD/logs/unittest-after-patches.log" 2>&1)
echo "== before =="; cat logs/repro-before.log
echo "== after patches =="; cat logs/repro-after-patches.log
echo "== unit tests after patches =="; tail -5 logs/unittest-after-patches.log
python3 verify.py
