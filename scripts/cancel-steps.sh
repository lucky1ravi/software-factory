#!/usr/bin/env bash
# Cancels agents that are at work, for one issue or for all of them.
#
#   scripts/cancel-steps.sh 7
#   scripts/cancel-steps.sh all
set -euo pipefail

runs=$(for flow in factory.yml build-ahead.yml; do
  gh run list --workflow "$flow" --limit 100 \
    --json databaseId,displayTitle,status \
    --jq '.[] | select(.status != "completed") | "\(.databaseId) \(.displayTitle)"'
done)

while read -r id title; do
  if [[ -z "$id" || "$id" == "$GITHUB_RUN_ID" ]]; then
    continue
  fi
  if [[ "$1" != all && "$title" != "Issue $1" ]]; then
    continue
  fi
  # Runs without an agent are left alone. They may hold a command that waits its turn.
  agents=$(gh run view "$id" --json jobs \
    --jq '[.jobs[] | select(.name == "agent" and .status != "completed")] | length')
  if [ "$agents" -gt 0 ]; then
    gh run cancel "$id"
  fi
done <<<"$runs"
