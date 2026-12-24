#!/usr/bin/env bash
# SessionStart hook: get the latest from GitHub (plugins.py pull), load every repo
# plugin and the shared settings (plugins.py load), then name any mod
# still under ~/.claude/dev-mods that hasn't been adopted. Quiet when there's nothing to say.
dev="${DEV_MODS:-$HOME/.claude/dev-mods}"
repo="$(cd "$(dirname "$0")/.." && pwd)"

python3 "$repo/scripts/plugins.py" pull
python3 "$repo/scripts/plugins.py" load

pending=()
for manifest in "$dev"/*/*/.claude-plugin/plugin.json; do
  [ -f "$manifest" ] || continue
  pending+=("$(dirname "$(dirname "$manifest")")")
done
[ ${#pending[@]} -eq 0 ] && exit 0

echo "Mods not yet in the claude-skills repo (see ~/.claude/CLAUDE.md, Mods):"
for mod in "${pending[@]}"; do echo "  $mod"; done
echo "Once a mod works, adopt it with: $repo/scripts/adopt-mod.sh <mod folder>"
