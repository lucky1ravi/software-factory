#!/usr/bin/env bash
# Installs Claude Code on a GitHub machine, with the program that keeps its login
# away from the commands that an agent runs.
set -euo pipefail

# The version that the start command was tested with.
npm install --global --no-fund --no-audit @anthropic-ai/claude-code@2.1.355

sudo apt-get update -qq
sudo apt-get install -y -qq --no-install-recommends bubblewrap socat
# Ubuntu 24.04 stops bubblewrap otherwise. Anthropic's own GitHub action does the same.
sudo sysctl --quiet -w kernel.apparmor_restrict_unprivileged_userns=0
# If it can't work, end here and not in the middle of an agent's step.
bwrap --ro-bind / / --unshare-pid --proc /proc true
