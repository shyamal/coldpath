#!/usr/bin/env bash
# ColdPath installer — copies skills into your agent's skills directory.
# Usage: ./install.sh [TARGET_DIR]
#   TARGET_DIR defaults to ~/.claude/skills
set -euo pipefail

TARGET="${1:-$HOME/.claude/skills}"
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
SRC="$SCRIPT_DIR/skills"

if [ ! -d "$SRC" ]; then
  echo "error: skills/ not found next to install.sh" >&2
  exit 1
fi

mkdir -p "$TARGET"

echo "Installing ColdPath skills into: $TARGET"
for skill in "$SRC"/*/; do
  name="$(basename "$skill")"
  rm -rf "${TARGET:?}/$name"
  cp -r "$skill" "$TARGET/$name"
  echo "  + $name"
done

echo "Done. ${TARGET}"
echo "Tip: run 'pytest \"$SRC\" -v' to verify everything passes."
