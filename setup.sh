#!/bin/bash
# One-time setup: DiscoveryBench and SHELDON submodules, the analysis env (.venv), original SHELDON (sheldon/) and Stateful SHELDON (sheldon_stateful/).
# Needs git, Python >= 3.11 (set PYTHON=... to pick one) and, to run agents or the judge, the Claude Code CLI (`claude`) logged in.
set -euo pipefail
cd "$(dirname "$0")"
PY=${PYTHON:-python3}
$PY -c 'import sys; assert sys.version_info >= (3, 11), "need Python >= 3.11; set PYTHON=python3.12"'
git submodule update --init
[ -d .venv ] || $PY -m venv .venv
.venv/bin/pip install -q -r requirements.txt
if git -C sheldon apply --check ../patches/sheldon-discoverybench.patch 2>/dev/null; then git -C sheldon apply ../patches/sheldon-discoverybench.patch; fi
if [ ! -d sheldon_stateful ]; then
  git clone -q https://github.com/stanford-oval/sheldon sheldon_stateful
  git -C sheldon_stateful checkout -q 7fbf027
  git -C sheldon_stateful apply ../patches/sheldon-stateful.patch
fi
[ -d sheldon/.venv ] || $PY -m venv sheldon/.venv
sheldon/.venv/bin/pip install -q -e sheldon
# Point the SHELDON configs at this checkout's DiscoveryBench.
.venv/bin/python - <<'PY'
import pathlib, re
root = pathlib.Path("discoverybench").resolve()
for f in list(pathlib.Path("sheldon/configs").rglob("*.yaml")) + list(pathlib.Path("sheldon_stateful/configs").rglob("*.yaml")):
    t = f.read_text()
    n = re.sub(r'root: "[^"]*discoverybench"', f'root: "{root}"', t)
    if n != t:
        f.write_text(n)
PY
echo "Setup done."
