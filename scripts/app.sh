#!/usr/bin/env bash
# The only place where the factory uses its login for the apps' repositories.
#
#   scripts/app.sh get <repo> <branch> <folder>       the app's code, without history
#   scripts/app.sh propose <repo> <base> <branch>     the change in ./pull as a pull
#                                                     request. Prints its address and
#                                                     its commit
#   scripts/app.sh merge <address> <commit>           merges a pull request, if this is
#                                                     still its last commit
#   scripts/app.sh create <repo> <folder>             a new app's private repository,
#                                                     with the files of the folder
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
  create)
    owner=${2%/*}
    start="Start from the factory's starter kit"
    if ! gh api "repos/$2" --silent 2>/dev/null; then
      make=user/repos
      if [ "$(gh api "users/$owner" --jq .type)" = Organization ]; then
        make=orgs/$owner/repos
      fi
      gh api "$make" --method POST -f name="${2#*/}" -F private=true --silent
    fi
    if [ -n "$(remote ls-remote --heads "https://github.com/$2.git")" ]; then
      # An earlier try may have got this far. Anything else is left alone.
      copy=$(mktemp -d)
      remote clone --quiet --branch main "https://github.com/$2.git" "$copy"
      if [ "$(git -C "$copy" log --format=%s)" = "$start" ]; then
        exit 0
      fi
      echo "$2 has files already, so it is left alone." >&2
      exit 1
    fi
    git -C "$3" init --quiet -b main
    git -C "$3" add --all
    git -C "$3" -c user.name="github-actions[bot]" \
      -c user.email="41898282+github-actions[bot]@users.noreply.github.com" \
      commit --quiet --message "$start"
    remote -C "$3" push --quiet "https://github.com/$2.git" main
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
    echo "Use: app.sh get, app.sh propose, app.sh merge or app.sh create" >&2
    exit 2
    ;;
esac
