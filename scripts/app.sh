#!/usr/bin/env bash
# The only place where the factory uses its login for the apps' repositories.
#
#   scripts/app.sh get <repo> <branch> <folder>       the app's code, without history
#   scripts/app.sh propose <repo> <base> <branch>     the change in ./pull as a pull
#                                                     request. Prints its address and
#                                                     its commit
#   scripts/app.sh merge <address> <commit>           merges a pull request, if this is
#                                                     still its last commit
#
# APPS_TOKEN opens the apps. Without it, only this repository's own login is there.
set -euo pipefail

export GH_TOKEN="${APPS_TOKEN:-$GH_TOKEN}"
# The login goes with each command. It is never written to disk.
login="AUTHORIZATION: basic $(printf 'x-access-token:%s' "$GH_TOKEN" | base64 -w0)"

remote() {
  git -c "http.https://github.com/.extraheader=$login" "$@"
}

case "$1" in
  get)
    remote clone --quiet --depth 1 --branch "$3" "https://github.com/$2.git" "$4"
    rm -rf "$4/.git"
    ;;
  propose)
    pull=$PWD/pull
    copy=$(mktemp -d)
    remote clone --quiet --depth 1 --branch "$3" "https://github.com/$2.git" "$copy"
    cd "$copy"
    git checkout --quiet -b "$4"
    git apply --index --whitespace=nowarn "$pull/change.patch"
    git -c user.name="github-actions[bot]" \
      -c user.email="41898282+github-actions[bot]@users.noreply.github.com" \
      commit --quiet --file "$pull/title.txt"
    # The branch belongs to the factory, so a corrected change replaces the old one.
    remote push --quiet --force origin "HEAD:refs/heads/$4"
    title=$(cat "$pull/title.txt")
    open=$(gh pr list --repo "$2" --head "$4" --state open --json url --jq '.[0].url // ""')
    if [ -n "$open" ]; then
      gh pr edit "$open" --title "$title" --body-file "$pull/body.md" >/dev/null
    else
      open=$(gh pr create --repo "$2" --base "$3" --head "$4" --title "$title" \
        --body-file "$pull/body.md")
    fi
    echo "$open $(git rev-parse HEAD)"
    ;;
  merge)
    # A person may have merged it on GitHub already.
    if [ "$(gh pr view "$2" --json state --jq .state)" != MERGED ]; then
      # What somebody added after the tests was never checked.
      gh pr merge "$2" --squash --match-head-commit "${3:?Which commit was tested?}"
    fi
    ;;
  *)
    echo "Use: app.sh get, app.sh propose or app.sh merge" >&2
    exit 2
    ;;
esac
