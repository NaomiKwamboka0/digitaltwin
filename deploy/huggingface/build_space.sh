#!/usr/bin/env bash
# Assemble a Hugging Face Space folder from this repo. Usage: deploy/huggingface/build_space.sh <space-dir>
# Note: Docker Spaces need a paid (PRO) Hugging Face plan for personal accounts. Streamlit Community Cloud is free.
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/../.." && pwd)"
OUT="${1:?give the folder of your cloned Space, e.g. ../naomi-twin}"
mkdir -p "$OUT"
cp -r "$ROOT/app" "$ROOT/twin" "$ROOT/.streamlit" "$OUT/"
rm -f "$OUT/.streamlit/secrets.toml"
cp "$ROOT/deploy/huggingface/Dockerfile" "$OUT/Dockerfile"
cp "$ROOT/deploy/huggingface/SPACE_README.md" "$OUT/README.md"
find "$OUT" -name "__pycache__" -prune -exec rm -rf {} +
echo "Space files ready in $OUT. Then: cd $OUT && git add . && git commit -m 'Deploy twin' && git push"
