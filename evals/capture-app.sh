#!/usr/bin/env bash
# The app every capture case shows: dist-old/ is the last release, dist/ the new build.
set -euo pipefail

here="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
mkdir -p out
cp -R "$here/capture-app/new" dist
cp -R "$here/capture-app/old" dist-old
mkdir -p shots
cp "$here/capture-app/members.png" shots/
printf '# Acme admin\n\nThe admin app of Acme: members, deployments and budgets. Open the pages in `dist/`.\n' >README.md
