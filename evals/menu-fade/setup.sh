#!/usr/bin/env bash
set -euo pipefail

cat >package.json <<'EOF'
{ "name": "app", "private": true, "dependencies": { "react": "^19.0.0", "react-dom": "^19.0.0" } }
EOF
mkdir -p src
cat >src/AccountMenu.tsx <<'EOF'
import { useState } from "react";
import "./account-menu.css";

export function AccountMenu() {
  const [open, setOpen] = useState(false);
  return (
    <div className="account">
      <button type="button" aria-expanded={open} onClick={() => setOpen(!open)}>Account</button>
      {open && (
        <ul className="menu">
          <li><a href="/settings">Settings</a></li>
          <li><a href="/billing">Billing</a></li>
          <li><button type="button">Sign out</button></li>
        </ul>
      )}
    </div>
  );
}
EOF
mkdir -p src
cat >src/account-menu.css <<'EOF'
.account { position: relative; }
.menu { position: absolute; top: 100%; right: 0; margin: 4px 0 0; padding: 4px; list-style: none; background: #fff; border: 1px solid #ddd; border-radius: 8px; }
EOF
