#!/usr/bin/env bash
# Installs the GitHub Copilot command-line tool on a GitHub machine. It needs Node 22.
set -euo pipefail

# The version whose options the factory uses.
npm install --global --no-fund --no-audit @github/copilot@1.0.129
