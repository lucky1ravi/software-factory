#!/usr/bin/env bash
# Prints the number of the issue that gets the messages of the factory's daily work.
# The first time, it opens that issue.
#
#   scripts/daily-issue.sh "Title of the issue"
set -euo pipefail

label=factory-daily
number=$(gh issue list --label "$label" --state open --json number --jq '.[0].number // ""')
if [ -z "$number" ]; then
  gh label create "$label" --force --description "Messages of the factory's daily work" >&2
  text="The agents that work every day write here. Subscribe to it to get their reports."
  address=$(gh issue create --title "$1" --body "$text" --label "$label")
  number=${address##*/}
fi
echo "$number"
