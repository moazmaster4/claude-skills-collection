#!/bin/bash
# scripts/scan_history.sh
# Post-incident: scan ENTIRE git history for leaked secrets.
#
# Source: merged from env-secrets-manager (references/validation-detection-rotation.md).
# WARNING: `git log --all -p` rehydrates every blob — slow on large repos and
# prints secrets to your terminal. Prefer gitleaks/trufflehog for verified scans:
#   gitleaks detect --source . --log-opts="--all" --report-path report.json
#   trufflehog git file://. --only-verified --json

set -uo pipefail

PATTERNS=(
  "AKIA[0-9A-Z]{16}"
  "sk_live_[0-9a-zA-Z]{24}"
  "sk_test_[0-9a-zA-Z]{24}"
  "-----BEGIN.*PRIVATE KEY-----"
  "AIza[0-9A-Za-z_-]{35}"
  "ghp_[A-Za-z0-9]{36}"
  "xox[baprs]-[0-9A-Za-z]{10,}"
)

for pattern in "${PATTERNS[@]}"; do
  echo "Scanning for: $pattern"
  git log --all -p --no-color 2>/dev/null | \
    grep -n "$pattern" | \
    grep "^+" | \
    grep -v "^+++" | \
    head -10
done
