#!/usr/bin/env bash
# The only place where the factory uses its login for the apps' repositories.
#
#   scripts/app.sh get <repo> <branch> <folder>       the app's code, without history
#   scripts/app.sh history <repo> <branch> <folder>   the app's code, with its history
#   scripts/app.sh propose <repo> <base> <branch>     the change in ./pull as a pull
#                                                     request. Prints its address and
#                                                     its commit
#   scripts/app.sh merge <address> <commit>           merges a pull request, if this is
#                                                     still its last commit
#   scripts/app.sh tests <repo> <commit>              waits for the app's own tests on
#                                                     GitHub, and prints how they ended:
#                                                     passed, failed, not-started,
#                                                     running, none or unreadable
#   scripts/app.sh create <repo> <folder> [public]    a new app's repository, with the
#                                                     files of the folder. Private
#                                                     unless "public" is written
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
  history)
    remote clone --quiet --branch "$3" "https://github.com/$2.git" "$4"
    ;;
  create)
    owner=${2%/*}
    start="Start from the factory's starter kit"
    private=true
    if [ "${4:-}" = public ]; then
      private=false
    fi
    if ! gh api "repos/$2" --silent 2>/dev/null; then
      make=user/repos
      if [ "$(gh api "users/$owner" --jq .type)" = Organization ]; then
        make=orgs/$owner/repos
      fi
      gh api "$make" --method POST -f name="${2#*/}" -F "private=$private" --silent
    fi
    # One that a person made by hand may be public: a private app never goes into it.
    if [ "$private" = true ] && [ "$(gh api "repos/$2" --jq .private)" != true ]; then
      echo "$2 is public, and this app is to be private, so it is left alone." >&2
      exit 1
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
  tests)
    wait=${TESTS_WAIT:-900} first=${TESTS_FIRST:-120} step=${TESTS_STEP:-15}
    started=$SECONDS
    errors=0
    while true; do
      spent=$((SECONDS - started))
      if runs=$(gh api "repos/$2/actions/runs?head_sha=$3&per_page=100" \
        --jq '.workflow_runs[] | "\(.id) \(.status) \(.conclusion)"'); then
        errors=0
        busy="" bad=() ran=""
        while read -r id status conclusion; do
          [ -n "$id" ] || continue
          if [ "$status" != completed ]; then
            busy=yes
          else
            case "$conclusion" in
              success) ran=yes ;;
              skipped | neutral) ;;
              *) bad+=("$id $conclusion") ;;
            esac
          fi
        done <<<"$runs"
        late=""
        if [ "$spent" -ge "$wait" ]; then late=yes; fi
        # A test that did not pass is told once the others have ended, or time is up.
        if [ ${#bad[@]} -gt 0 ] && { [ -z "$busy" ] || [ -n "$late" ]; }; then
          # A job without a single step never started, so it tested nothing.
          for one in "${bad[@]}"; do
            read -r id conclusion <<<"$one"
            steps=0
            if [ "$conclusion" != startup_failure ]; then
              steps=$(gh api "repos/$2/actions/runs/$id/jobs" --jq \
                'if any(.jobs[]; .conclusion == "failure")
                 then [.jobs[] | select(.conclusion == "failure") | .steps | length] | add
                 else "none" end') || steps=unknown
            fi
            if [ "$steps" != 0 ]; then
              echo failed
              exit 0
            fi
          done
          echo not-started
          exit 0
        fi
        if [ -n "$runs" ] && [ -z "$busy" ] && [ ${#bad[@]} -eq 0 ]; then
          if [ -n "$ran" ]; then echo passed; else echo none; fi
          exit 0
        fi
        if [ -z "$runs" ] && [ "$spent" -ge "$first" ]; then
          echo none
          exit 0
        fi
        if [ -n "$late" ]; then
          echo running
          exit 0
        fi
      else
        errors=$((errors + 1))
        if [ "$errors" -ge 3 ]; then
          echo unreadable
          exit 0
        fi
      fi
      sleep "$step"
    done
    ;;
  *)
    echo "Use: app.sh get, app.sh history, app.sh propose, app.sh tests, app.sh merge or app.sh create" >&2
    exit 2
    ;;
esac
