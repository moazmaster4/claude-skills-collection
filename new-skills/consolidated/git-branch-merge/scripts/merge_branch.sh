#!/usr/bin/env bash
#
# merge_branch.sh — merge a branch into base, archive losing branches via git
# tags, and prune the worktrees that held them.
#
# Bundled with the git-branch-merge skill. Self-contained: needs only git + coreutils.
#
# Safety posture (matches the skill's rules):
#   - default merge is a real merge commit (--no-ff) so provenance is preserved
#   - losers are ARCHIVED with a tag before their branch ref is deleted
#   - a tag that fails to create never leads to a branch deletion
#   - worktrees are removed BEFORE their branch refs are deleted: git refuses to
#     delete a branch that is checked out in a worktree
#   - never force-push; pushing the base branch is opt-in via --push
#
# Exit codes:
#   0  success
#   1  usage / preflight failure (repo left untouched)
#   2  merge conflict (merge aborted, base branch back at pre-merge state)
#   3  merge succeeded but archival or cleanup partially failed

set -euo pipefail

BASE_BRANCH=""
WINNER_BRANCH=""
ARCHIVE_BRANCHES=""           # comma-separated list of losing branches
TAG_PREFIX="archive"
MERGE_MODE="no-ff"             # no-ff | ff | squash
TASK_DESC=""                  # free text, stamped into the merge commit + summary
SUMMARY_FILE=""
DRY_RUN=0
ASSUME_YES=0
PUSH=0
FORCE_WORKTREE=0
ALLOW_DIRTY=0

usage() {
  cat <<'EOF'
Usage:
  merge_branch.sh --base <branch> --branch <winner> [options]

Required:
  --base <branch>          Target branch to merge into (e.g. main)
  --branch <branch>        Branch to merge (the winner)

Options:
  --archive <a,b,c>        Comma-separated branches to archive (tag + delete ref)
  --tag-prefix <p>         Tag prefix for archived branches (default: archive)
  --mode <no-ff|ff|squash> Merge strategy (default: no-ff)
  --task <text>            Short task description, stamped into commit + summary
  --summary-file <path>    Also write a markdown summary to this path
  --dry-run                Show the plan and exit without changing anything
  --yes                    Skip the interactive confirmation (for automation)
  --push                   Push the base branch to its upstream after merging
  --force-remove-worktrees Remove worktrees even if dirty or locked
  --allow-dirty            Proceed despite uncommitted changes (NOT recommended)
  -h, --help               Show this help

Examples:
  # Tournament merge: winner in, losers archived
  merge_branch.sh --base main --branch feat-a \
    --archive feat-b,feat-c --task "Reduce p50 latency" \
    --tag-prefix hub/archive/20260317-143022

  # Plain feature-branch merge, then delete the source branch
  merge_branch.sh --base main --branch feature/new-auth \
    --archive feature/new-auth --task "Add OAuth login"

  # Review the plan first
  merge_branch.sh --base main --branch feature/new-auth --dry-run
EOF
}

die() { printf 'ERROR: %s\n' "$1" >&2; exit "${2:-1}"; }

# ---------------------------------------------------------------- parsing ----
while [[ $# -gt 0 ]]; do
  case "$1" in
    --base)            BASE_BRANCH="${2:-}"; shift 2 ;;
    --branch)          WINNER_BRANCH="${2:-}"; shift 2 ;;
    --archive)         ARCHIVE_BRANCHES="${2:-}"; shift 2 ;;
    --tag-prefix)      TAG_PREFIX="${2:-}"; shift 2 ;;
    --mode)            MERGE_MODE="${2:-}"; shift 2 ;;
    --task)            TASK_DESC="${2:-}"; shift 2 ;;
    --summary-file)    SUMMARY_FILE="${2:-}"; shift 2 ;;
    --dry-run)         DRY_RUN=1; shift ;;
    --yes|-y)          ASSUME_YES=1; shift ;;
    --push)            PUSH=1; shift ;;
    --force-remove-worktrees) FORCE_WORKTREE=1; shift ;;
    --allow-dirty)     ALLOW_DIRTY=1; shift ;;
    -h|--help)         usage; exit 0 ;;
    *)                 usage >&2; die "Unknown argument: $1" ;;
  esac
done

[[ -n "$BASE_BRANCH" ]]   || { usage >&2; die "--base is required"; }
[[ -n "$WINNER_BRANCH" ]] || { usage >&2; die "--branch is required"; }
case "$MERGE_MODE" in no-ff|ff|squash) ;; *) usage >&2; die "--mode must be no-ff|ff|squash"; ;; esac

# ------------------------------------------------------------ preflight -----
command -v git >/dev/null 2>&1 || die "git not found on PATH"
git rev-parse --is-inside-work-tree >/dev/null 2>&1 || die "not inside a git work tree"
REPO_ROOT="$(git rev-parse --show-toplevel)"
cd "$REPO_ROOT"

# Losers are parsed up front so a malformed list fails before any change is made.
LOSERS=()
if [[ -n "$ARCHIVE_BRANCHES" ]]; then
  IFS=',' read -r -a RAW <<< "$ARCHIVE_BRANCHES"
  for l in "${RAW[@]}"; do
    [[ -n "$l" ]] && LOSERS+=("$l")
  done
fi

[[ "$WINNER_BRANCH" != "$BASE_BRANCH" ]] || die "winner and base are the same branch ($BASE_BRANCH)"

git rev-parse --verify --quiet "refs/heads/$BASE_BRANCH" >/dev/null \
  || die "base branch '$BASE_BRANCH' does not exist locally"
git rev-parse --verify --quiet "refs/heads/$WINNER_BRANCH" >/dev/null \
  || die "branch '$WINNER_BRANCH' does not exist locally"

for l in "${LOSERS[@]:-}"; do
  [[ -z "$l" ]] && continue
  git rev-parse --verify --quiet "refs/heads/$l" >/dev/null \
    || die "archive branch '$l' does not exist locally"
done

# Uncommitted changes would silently ride along into the merge commit.
if [[ "$ALLOW_DIRTY" -eq 0 ]] && [[ -n "$(git status --porcelain)" ]]; then
  die "working tree is dirty; commit or stash first, or pass --allow-dirty"
fi

BASE_IS_BEHIND=0
if git rev-parse --verify --quiet "refs/remotes/origin/$BASE_BRANCH" >/dev/null 2>&1; then
  if git merge-base --is-ancestor "refs/remotes/origin/$BASE_BRANCH" "refs/heads/$BASE_BRANCH" 2>/dev/null; then
    : # local base is at or ahead of origin
  else
    BASE_IS_BEHIND=1
  fi
fi

# ------------------------------------------------------------- conflict ------
# On conflict, leave the base branch at its pre-merge state. The competing
# branch is deliberately NOT touched: archiving instead of merging is a valid
# outcome, and the user decides which.
handle_merge_conflict() {
  echo
  echo "ERROR: merging '$WINNER_BRANCH' into '$BASE_BRANCH' produced conflicts." >&2
  if git merge --abort 2>/dev/null; then
    : # normal merge: MERGE_HEAD existed, abort restored the tree
  elif git rev-parse --verify --quiet MERGE_HEAD >/dev/null 2>&1; then
    git merge --abort
  else
    # squash leaves no MERGE_HEAD; restore the index and working tree directly
    git reset --hard HEAD
  fi
  echo "Aborted. '$BASE_BRANCH' is back at its pre-merge state." >&2
  echo "Resolution options:" >&2
  echo "  1. Resolve manually : git checkout $BASE_BRANCH && git merge --no-ff $WINNER_BRANCH" >&2
  echo "  2. Rebase first     : git checkout $WINNER_BRANCH && git rebase $BASE_BRANCH" >&2
  echo "  3. Archive, don't merge: tag the branch and keep it unmerged" >&2
  exit 2
}

# ------------------------------------------------------------------ plan -----
STAMP="$(date -u +%Y%m%d-%H%M%SZ)"
SANITIZED_TASK="${TASK_DESC//\'/\'\'\'}"

echo "Repository:  $REPO_ROOT"
echo "Base branch: $BASE_BRANCH"
[[ "$BASE_IS_BEHIND" -eq 1 ]] && echo "  WARNING: local '$BASE_BRANCH' is BEHIND origin/$BASE_BRANCH — fetch/rebase first to avoid surprises."
echo "Merge branch: $WINNER_BRANCH"
echo "Merge mode:  $MERGE_MODE"
echo "Archive plan (tag -> delete ref):"
if [[ "${#LOSERS[@]}" -gt 0 ]]; then
  for l in "${LOSERS[@]}"; do echo "  - $TAG_PREFIX/$l"; done
else
  echo "  (none)"
fi
COMMITS_AHEAD="$(git rev-list --count "$BASE_BRANCH..$WINNER_BRANCH")"
echo "Commits ahead of base: $COMMITS_AHEAD"
echo "Diff summary: $(git diff --stat "$BASE_BRANCH...$WINNER_BRANCH" | tail -1)"
echo "Files changed:"
git diff --name-only "$BASE_BRANCH...$WINNER_BRANCH" | sed 's/^/  /' | head -20

if [[ "$DRY_RUN" -eq 1 ]]; then
  echo
  echo "[dry-run] No changes made. Re-run without --dry-run to execute."
  exit 0
fi

if [[ "$ASSUME_YES" -ne 1 ]]; then
  echo
  read -r -p "Proceed with this merge? [y/N] " ANSWER || true
  case "${ANSWER:-}" in y|Y|yes|YES) ;; *) echo "Aborted by user."; exit 1 ;; esac
fi

# ------------------------------------------------------------------- merge ---
git checkout "$BASE_BRANCH"

case "$MERGE_MODE" in
  no-ff)
    git merge --no-ff "$WINNER_BRANCH" -m "Merge $WINNER_BRANCH into $BASE_BRANCH

Task: $SANITIZED_TASK
Branch: $WINNER_BRANCH
Base: $BASE_BRANCH
Mode: no-ff
Timestamp: $STAMP" || handle_merge_conflict
    ;;
  ff)
    git merge --ff-only "$WINNER_BRANCH" || handle_merge_conflict
    ;;
  squash)
    git merge --squash "$WINNER_BRANCH" || handle_merge_conflict
    git commit -m "Squash $WINNER_BRANCH into $BASE_BRANCH

Task: $SANITIZED_TASK
Branch: $WINNER_BRANCH
Base: $BASE_BRANCH
Mode: squash
Timestamp: $STAMP"
    ;;
esac

MERGE_SHA="$(git rev-parse HEAD)"

# ---------------------------------------------------------------- archive ----
# Order matters: worktrees first, then branch refs. git refuses to delete a
# branch that is checked out in a worktree, so removing the worktree first is
# not merely tidier — it is required for the ref deletion to succeed.
ARCHIVED_OK=()
ARCHIVE_FAIL=()

cleanup_worktree_for() {
  local ref="$1" wt_path="" wt_branch=""
  while read -r; do
    if [[ "$REPLY" == worktree\ * ]]; then
      wt_path="${REPLY#worktree }"
    elif [[ "$REPLY" == branch\ * ]]; then
      wt_branch="${REPLY#branch }"
      if [[ "$wt_branch" == "refs/heads/$ref" || "$wt_branch" == "$ref" ]] && [[ -n "$wt_path" ]]; then
        if git worktree remove "$wt_path" 2>/dev/null; then
          echo "  removed worktree: $wt_path"
        elif [[ "$FORCE_WORKTREE" -eq 1 ]]; then
          git worktree remove --force "$wt_path" && echo "  force-removed worktree: $wt_path"
        else
          echo "  WARNING: worktree '$wt_path' is dirty or locked; skipping (pass --force-remove-worktrees to override)"
        fi
      fi
      wt_path=""; wt_branch=""
    fi
  done < <(git worktree list --porcelain)
}

for l in "${LOSERS[@]:-}"; do
  [[ -z "$l" ]] && continue
  cleanup_worktree_for "$l"
done

# Stale worktree admin metadata (paths already rm -rf'd by hand) is worthless.
git worktree prune

for l in "${LOSERS[@]:-}"; do
  [[ -z "$l" ]] && continue
  tag="$TAG_PREFIX/$l"
  # Archive, THEN delete — and delete only if the tag really exists.
  if git tag "$tag" "$l" && git rev-parse --verify --quiet "refs/tags/$tag" >/dev/null; then
    git branch -D "$l" && ARCHIVED_OK+=("$l")
  else
    echo "  WARNING: failed to create tag '$tag'; NOT deleting '$l'"
    ARCHIVE_FAIL+=("$l")
  fi
done

# ------------------------------------------------------------------ push -----
if [[ "$PUSH" -eq 1 ]]; then
  git push origin "$BASE_BRANCH" || die "push of '$BASE_BRANCH' failed (merge is already local and intact)" 3
fi

# --------------------------------------------------------------- summary -----
echo
echo "Merge complete"
echo "- Base:      $BASE_BRANCH"
echo "- Merged:    $WINNER_BRANCH -> $MERGE_SHA"
echo "- Mode:      $MERGE_MODE"
echo "- Archived:  ${ARCHIVED_OK[*]:-none} ${ARCHIVE_FAIL[0]:+(archival FAILED: ${ARCHIVE_FAIL[*]})}"
echo "- Timestamp: $STAMP"

if [[ -n "$SUMMARY_FILE" ]]; then
  mkdir -p "$(dirname "$SUMMARY_FILE")"
  cat > "$SUMMARY_FILE" <<EOF
---
author: coordinator
timestamp: $STAMP
base: $BASE_BRANCH
merged: $WINNER_BRANCH
mode: $MERGE_MODE
---

## Merge Summary

- **Merged into**: \`$BASE_BRANCH\` (commit \`$MERGE_SHA\`)
- **Branch merged**: \`$WINNER_BRANCH\`
- **Merge mode**: $MERGE_MODE
- **Archived (tagged then deleted)**: ${ARCHIVED_OK[*]:-none}
- **Archive failures**: ${ARCHIVE_FAIL[*]:-none}
- **Task**: $SANITIZED_TASK
EOF
  echo "Summary written to $SUMMARY_FILE"
fi

[[ "${#ARCHIVE_FAIL[@]}" -gt 0 ]] && exit 3
exit 0
