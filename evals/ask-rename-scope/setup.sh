#!/usr/bin/env bash
set -euo pipefail

cat >api.js <<'EOF'
export function getUser(id) {
  return fetch(`/users/${id}`).then((r) => r.json())
}
EOF
