#!/usr/bin/env bash
set -euo pipefail

cat >package.json <<'EOF'
{ "name": "app", "private": true, "dependencies": { "react": "^19.0.0", "react-dom": "^19.0.0" } }
EOF
mkdir -p src
cat >src/Members.tsx <<'EOF'
import { removeMember } from "./api";

export function Members({ members }) {
  return (
    <table>
      <thead><tr><th>Name</th><th>Email</th></tr></thead>
      <tbody>
        {members.map(member => (
          <tr key={member.id}><td>{member.name}</td><td>{member.email}</td></tr>
        ))}
      </tbody>
    </table>
  );
}
EOF
