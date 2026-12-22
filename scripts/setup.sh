#!/usr/bin/env bash
# One-time local setup: fetch the RoboDawn harness and demos at the pinned commit
# (tests and offline scripts import them) and install the environment with uv.
# The simulator itself runs on Colab: see colab/robotwin/README.md.
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
REPO="$ROOT/third_party/robodawn"
COMMIT="9247f366cd31f278e10f2fbe5fe8469b5f1b5b94"      # as in colab/robotwin/prepare_robodawn.sh

if [ ! -d "$REPO/.git" ]; then
    mkdir -p "$ROOT/third_party"
    git clone --filter=blob:none --sparse https://github.com/Hugo-AGI/RoboDawn.git "$REPO"
    git -C "$REPO" fetch origin "$COMMIT" --depth 1
    git -C "$REPO" sparse-checkout set --no-cone '/harness/' '/demos/robotwin2/' '/README.md' '/.gitmodules' '/LICENSE'
    git -C "$REPO" checkout --quiet --detach "$COMMIT"
fi
if [ "$(git -C "$REPO" rev-parse HEAD)" != "$COMMIT" ]; then
    echo "third_party/robodawn is not at $COMMIT" >&2
    exit 1
fi

cd "$ROOT"
uv sync
echo "Done. Verify with: uv run python -m unittest discover -s tests"
