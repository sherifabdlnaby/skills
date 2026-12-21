#!/usr/bin/env bash
set -euo pipefail

cat >package.json <<'EOF'
{ "name": "app", "private": true, "dependencies": { "react": "^19.0.0", "react-dom": "^19.0.0" } }
EOF
mkdir -p src
cat >src/Invite.tsx <<'EOF'
import { useState } from "react";
import { invite } from "./api";

export function Invite() {
  const [email, setEmail] = useState("");
  return (
    <form onSubmit={async e => { e.preventDefault(); try { await invite(email); } catch (error) {} }}>
      <label htmlFor="email">Email</label>
      <input id="email" type="email" value={email} onChange={e => setEmail(e.target.value)} />
      <button type="submit">Send invite</button>
    </form>
  );
}
EOF
