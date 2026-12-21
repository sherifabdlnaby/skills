#!/usr/bin/env bash
set -euo pipefail

cat >package.json <<'EOF'
{ "name": "app", "private": true, "dependencies": { "react": "^19.0.0", "react-dom": "^19.0.0" } }
EOF
mkdir -p src/api
cat >src/api/members.ts <<'EOF'
import { db } from "../db";

export async function GET() {
  const rows = await db.member.findMany();
  return Response.json(rows.map(row => ({ id: row.id, name: row.name, email: row.email })));
}
EOF
mkdir -p src
cat >src/Members.tsx <<'EOF'
export function Members({ members }) {
  return <ul>{members.map(member => <li key={member.id}>{member.name}</li>)}</ul>;
}
EOF
