#!/usr/bin/env bash
set -euo pipefail

cat >package.json <<'EOF'
{ "name": "app", "private": true, "dependencies": { "react": "^19.0.0", "react-dom": "^19.0.0" } }
EOF
mkdir -p src
cat >src/types.ts <<'EOF'
export type Member = { id: string; name: string; email: string };
EOF
mkdir -p src
cat >src/Members.tsx <<'EOF'
import type { Member } from "./types";

export function Members({ members }: { members: Member[] }) {
  return <ul>{members.map(member => <li key={member.id}>{member.name}</li>)}</ul>;
}
EOF
