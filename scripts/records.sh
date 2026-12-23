#!/usr/bin/env bash
# Keeps every run on a branch of its own, so that the main branch stays clean.
#
#   scripts/records.sh open             puts that branch in ./records
#   scripts/records.sh uploads          puts the attached files in ./uploads
#   scripts/records.sh keep "message"   saves what changed there
set -euo pipefail

branch=trial-runs-2
# The login goes with each command. It is never written to disk.
login="AUTHORIZATION: basic $(printf 'x-access-token:%s' "$GH_TOKEN" | base64 -w0)"

remote() {
  git -c "http.https://github.com/.extraheader=$login" "$@"
}

case "$1" in
  open)
    # An error here ends the job, so that it never looks like "no runs yet".
    found=$(remote ls-remote --heads origin "$branch")
    if [ -n "$found" ]; then
      remote fetch --quiet origin "$branch"
      git worktree add --quiet -B "$branch" records FETCH_HEAD
    else
      git worktree add --quiet --orphan -b "$branch" records
    fi
    ;;
  uploads)
    # What people attached to their requests. Without the branch, nobody has yet.
    if [ -n "$(remote ls-remote --heads origin factory-uploads)" ]; then
      remote fetch --quiet --depth 1 origin factory-uploads
      git worktree add --quiet --detach uploads FETCH_HEAD
    fi
    ;;
  keep)
    cd records
    git add --all
    if git diff --cached --quiet; then
      exit 0
    fi
    git -c user.name="github-actions[bot]" \
      -c user.email="41898282+github-actions[bot]@users.noreply.github.com" \
      commit --quiet --message "$2"
    remote push --quiet origin "HEAD:$branch"
    ;;
  *)
    echo "Use: records.sh open, uploads, or keep \"message\"" >&2
    exit 2
    ;;
esac
