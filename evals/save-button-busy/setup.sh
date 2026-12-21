#!/usr/bin/env bash
set -euo pipefail

cat >package.json <<'EOF'
{ "name": "app", "private": true, "dependencies": { "react": "^19.0.0", "react-dom": "^19.0.0" } }
EOF
mkdir -p src
cat >src/Settings.tsx <<'EOF'
import { useState } from "react";
import { saveSettings } from "./api";

export function Settings({ initial }) {
  const [name, setName] = useState(initial.name);
  return (
    <form onSubmit={async e => { e.preventDefault(); await saveSettings({ name }); }}>
      <label htmlFor="name">Workspace name</label>
      <input id="name" value={name} onChange={e => setName(e.target.value)} />
      <button type="submit">Save changes</button>
      <button type="button">Cancel</button>
    </form>
  );
}
EOF
