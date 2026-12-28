#!/usr/bin/env bash
set -euo pipefail

cat >settings.html <<'EOF'
<!doctype html><html lang="en"><title>Settings</title><h1>Settings</h1><form><label>Name <input name="name"></label><button>Save</button></form></html>
EOF
