#!/usr/bin/env bash
# skill-collector-quickstart.sh — detect installed coding CLIs and install the top-scored
# matched GitHub skill into the first detected tool.
# Merged from: cli-skill-collector (curated "Quick start (full workflow)").
#
# Requires: curl, python3, OMNIROUTE_BASE_URL and OMNIROUTE_API_KEY exported.
# OmniRoute must be running (default http://localhost:20128).
# The /api/skills/collect/* endpoints require a management-scoped key.

set -euo pipefail

BASE="${OMNIROUTE_BASE_URL:-http://localhost:20128}"
AUTH_HEADER="Authorization: Bearer ${OMNIROUTE_API_KEY:?OMNIROUTE_API_KEY is required}"

# 1. Detect installed tools and matched skills
DETECT=$(curl -s -H "$AUTH_HEADER" "$BASE/api/skills/collect/detect")

# 2. Pick the top matched skill for the first installed tool
TOOL=$(echo "$DETECT" | python3 -c "import sys,json;d=json.load(sys.stdin);print(d['installedToolIds'][0] if d['installedToolIds'] else '')")
SKILL=$(echo "$DETECT" | python3 -c "import sys,json;d=json.load(sys.stdin);ms=d.get('matchedSkills',[]);print(ms[0]['repo'] if ms else '')")

if [ -z "$TOOL" ] || [ -z "$SKILL" ]; then
  echo "No installed tool or matched skill found. Nothing to do."
  echo "Installed tools: $(echo "$DETECT" | python3 -c "import sys,json;d=json.load(sys.stdin);print(d.get('installedToolIds',[]))")"
  exit 0
fi

echo "Detected tool: $TOOL"
echo "Top matched skill: $SKILL"

# 3. Install (plans the path per target tool; you do the file sync with curl + cp)
curl -s -X POST "$BASE/api/skills/collect/install" \
  -H "$AUTH_HEADER" \
  -H "Content-Type: application/json" \
  -d "{\"repoName\": \"$SKILL\", \"targets\": [\"$TOOL\"]}"

echo
echo "Planned install for '$SKILL' -> '$TOOL'."
echo "Now sync the files, then verify with:"
echo "  ls -la ~/.codex/skills/imported-github/*/SKILL.md   # codex"
echo "  ls -la ~/.claude/skills/imported-github/*/SKILL.md  # claude"
