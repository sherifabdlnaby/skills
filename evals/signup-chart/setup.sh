#!/usr/bin/env bash
set -euo pipefail

cat >package.json <<'EOF'
{ "name": "app", "private": true, "dependencies": { "react": "^19.0.0", "react-dom": "^19.0.0", "recharts": "^3.0.0" } }
EOF
mkdir -p src
cat >src/Dashboard.tsx <<'EOF'
export function Dashboard({ signups }) {
  return (
    <main>
      <h1>Dashboard</h1>
    </main>
  );
}
EOF
