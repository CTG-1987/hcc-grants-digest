#!/usr/bin/env bash
# Publish a weekly digest. Usage: ./publish.sh FRAGMENT.html YYYY-MM-DD [--no-push]
# See README.md for the fragment format.
set -euo pipefail
cd "$(dirname "$0")"
exec python3 publish.py "$@"
