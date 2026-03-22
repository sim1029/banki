#!/usr/bin/env bash
set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_ROOT="$(dirname "$SCRIPT_DIR")"
OUTPUT="$REPO_ROOT/banki.ankiaddon"

rm -f "$OUTPUT"

cd "$REPO_ROOT"
find . -name "__pycache__" -exec rm -rf {} + 2>/dev/null || true
find . -name "*.pyc" -delete 2>/dev/null || true

zip -r "$OUTPUT" . \
  --exclude ".git/*" \
  --exclude ".gitignore" \
  --exclude ".DS_Store" \
  --exclude "scripts/*" \
  --exclude "*.ankiaddon" \
  --exclude "README.md"

echo "Built: $OUTPUT"
