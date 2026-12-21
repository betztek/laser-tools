#!/usr/bin/env bash
# Install pinned Python deps once per requirements.txt change.
set -euo pipefail
cd "$(dirname "$0")/../.."
stamp=/tmp/laser-tools-reqs.sha
sum=$(sha256sum requirements.txt | cut -d' ' -f1)
if [ "$(cat "$stamp" 2>/dev/null)" != "$sum" ]; then
  pip install -q -r requirements.txt && echo "$sum" > "$stamp"
fi
