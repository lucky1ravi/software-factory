#!/usr/bin/env bash
# Runs the factory's Python tests on Linux, in Docker containers side by side. For a
# computer that isn't Linux, where some of them can't run, and to have the result sooner.
#
#   scripts/tests.sh                         all of tests/base
#   scripts/tests.sh quick                   all but the file that opens hundreds of pages in
#                                            a browser, which takes longer than all the others
#   scripts/tests.sh tests/base/test_a.py    only these files
#   AT_ONCE=4 scripts/tests.sh               fewer containers, for a small computer
#
# They run on the last commit plus what you changed in files that git knows. A new file
# counts once you have added it with "git add". The first run builds the image, which
# takes some minutes. Later runs share the files out by the time they took the last time.
set -euo pipefail

cd "$(git rev-parse --show-toplevel)"
at_once=${AT_ONCE:-10}
without=
if [ "${1:-}" = quick ]; then
  shift
  # With files named, those run, and nothing is left out.
  [ $# -gt 0 ] || without=tests/base/test_browser.py
fi
# Windows has its own kind of path for a folder that a container sees.
native() { if command -v cygpath > /dev/null; then cygpath -m "$1"; else printf '%s\n' "$1"; fi; }
export MSYS_NO_PATHCONV=1

recipe=scripts/tests.Dockerfile
browser=$(sed -n 's/^playwright==\([0-9.]*\).*/\1/p' requirements-dev.txt)
# A new name whenever the recipe or the packages change, so the image is built again then.
image=factory-pytest:$(cat "$recipe" requirements-dev.txt requirements-scan.txt | tr -d '\r' | git hash-object --stdin | cut -c1-12)
if ! docker image inspect "$image" > /dev/null 2>&1; then
  echo "Building the image $image. This happens once, and again when the packages change."
  tar -cf - "$recipe" requirements-dev.txt requirements-scan.txt \
    | docker build --quiet --tag "$image" --file "$recipe" --build-arg "PLAYWRIGHT=$browser" - > /dev/null
  # The images that this script built for older packages.
  docker image ls --format '{{.Repository}}:{{.Tag}}' factory-pytest | { grep -vxF "$image" || true; } \
    | while read -r old; do docker image rm "$old" > /dev/null 2>&1 || true; done
fi

kept=.pytest_cache/in-docker
run=$kept/$(date +%Y%m%d-%H%M%S)
mkdir -p "$run"
# What the runs of the last days printed is not needed any more.
find "$kept" -mindepth 1 -maxdepth 1 -type d -mtime +2 -exec rm -rf {} + 2> /dev/null || true
touch "$kept/times.txt"
cp "$kept/times.txt" "$run/times.txt"
git diff --binary HEAD > "$run/changes.patch"
unknown=$(git ls-files --others --exclude-standard -- src checks tests scripts | sed -n '1,5p')
if [ -n "$unknown" ]; then
  printf 'Not in this run, because git does not know them yet ("git add" them):\n%s\n' "$unknown"
fi

cat > "$run/inside.sh" << 'INSIDE'
set -euo pipefail
export HOME=/tmp/home PATH="/opt/py/bin:$PATH" PYTHONUTF8=1
export FACTORY_SEMGREP=/opt/scan/bin/semgrep FACTORY_CHROMIUM=/opt/chromium
mkdir -p "$HOME"
git config --global --add safe.directory '*'
git config --global user.name Tests
git config --global user.email tests@example.com
git config --global init.defaultBranch master
git config --global advice.detachedHead false
git clone --quiet --shared --no-checkout /git /tmp/factory
cd /tmp/factory
git checkout --quiet --detach "$COMMIT"
[ ! -s /out/changes.patch ] || git apply --whitespace=nowarn /out/changes.patch
[ -n "$FILES" ] || FILES=$(ls tests/base/test_*.py | grep -vxF "$WITHOUT")
mine=$(python scripts/deal_tests.py deal "$PARTS" "$PART" /out/times.txt $FILES)
code=0
if [ -n "$mine" ]; then
  pytest --quiet --no-header -W ignore -p no:cacheprovider --basetemp /tmp/pytest \
    --durations=0 --durations-min=0.005 $mine > "/out/part-$PART.txt" 2>&1 || code=$?
  python scripts/deal_tests.py took "/out/part-$PART.txt" > "/out/took-$PART.txt"
fi
# On Linux the files would belong to the administrator otherwise.
chown -R "$OWNER" /out 2> /dev/null || true
# 5 means that every test of this part was left to another part.
[ "$code" -ne 5 ] || code=0
exit "$code"
INSIDE

name="factory-pytest-$$"
store=$(git rev-parse --path-format=absolute --git-common-dir)
trap 'docker ps --quiet --filter "name=$name-" | while read -r one; do docker rm --force "$one" > /dev/null; done' INT TERM
started=$(date +%s)
pids=()
for part in $(seq "$at_once"); do
  # No more than 2 GB and two processors each. So a test that runs away can't stop the
  # computer, and the tests with a browser don't take the processors of all the others.
  docker run --rm --name "$name-$part" --memory 2g --shm-size 512m --cpus 2 \
    --env COMMIT="$(git rev-parse HEAD)" --env PARTS="$at_once" --env PART="$part" \
    --env FILES="$*" --env WITHOUT="$without" --env OWNER="$(id -u):$(id -g)" \
    --volume "$(native "$store"):/git:ro" --volume "$(native "$PWD/$run"):/out" \
    "$image" bash /out/inside.sh &
  pids+=("$!")
done
failed=0
for pid in "${pids[@]}"; do wait "$pid" || failed=1; done

# What each file took, for the next run. A later line replaces an earlier one.
{ cat "$kept/times.txt" "$run"/took-*.txt 2> /dev/null || true; } \
  | awk '{ took[$2] = $1 } END { for (unit in took) print took[unit], unit }' | sort -k 2 > "$run/times.new"
cp "$run/times.new" "$kept/times.txt"

grep -hE '^(FAILED|ERROR) ' "$run"/part-*.txt 2> /dev/null | cut -c1-300 || true
# A part that broke off has no last line with numbers. Show its end instead.
for output in "$run"/part-*.txt; do
  [ -f "$output" ] || continue
  if ! tail -n 1 "$output" | grep -qE '^[0-9]+ [a-z]+.* in [0-9.]+s'; then
    echo "$output broke off:"
    tail -n 5 "$output"
    failed=1
  fi
done
{ cat "$run"/part-*.txt 2> /dev/null || true; } | awk '
  /^[0-9]+ [a-z]+.* in [0-9.]+s/ {
    for (i = 2; i <= NF; i++) if ($(i - 1) ~ /^[0-9]+$/) { word = $i; sub(/,$/, "", word); sub(/errors$/, "error", word); count[word] += $(i - 1) }
  }
  END { printf "%d passed, %d failed, %d errors, %d skipped", count["passed"], count["failed"], count["error"], count["skipped"] }'
echo ", in $(($(date +%s) - started)) seconds and $at_once containers. All that they printed: $run"
[ -z "$without" ] || echo "Left out: $without. GitHub runs it on each pull request."
exit "$failed"
