#!/usr/bin/env bash
# Puts a new app, or an app's new description, into the settings on the main branch.
#
#   scripts/settings.sh keep "message"
set -euo pipefail

# The login goes with each command. It is never written to disk.
login="AUTHORIZATION: basic $(printf 'x-access-token:%s' "$GH_TOKEN" | base64 -w0)"

remote() {
  git -c "http.https://github.com/.extraheader=$login" "$@"
}

bot() {
  git -c user.name="github-actions[bot]" \
    -c user.email="41898282+github-actions[bot]@users.noreply.github.com" "$@"
}

case "$1" in
  keep)
    git add .factory/apps.yaml .factory/maps .factory/brands
    if git diff --cached --quiet; then
      exit 0
    fi
    bot commit --quiet --message "$2"
    # Somebody may have changed the branch in the meantime.
    for _ in 1 2 3; do
      remote fetch --quiet origin "$GITHUB_REF_NAME"
      bot rebase --quiet FETCH_HEAD
      if remote push --quiet origin "HEAD:refs/heads/$GITHUB_REF_NAME"; then
        exit 0
      fi
      sleep 5
    done
    exit 1
    ;;
  *)
    echo "Use: settings.sh keep \"message\"" >&2
    exit 2
    ;;
esac
