#!/usr/bin/env bash
set -euo pipefail

cat >package.json <<'EOF'
{ "name": "app", "private": true, "dependencies": { "react": "^19.0.0", "react-dom": "^19.0.0" } }
EOF
mkdir -p src
cat >src/Members.tsx <<'EOF'
import { useState } from "react";
import { toast } from "sonner";

export function Members({ members, onDelete, onInvite }) {
  const [loading, setLoading] = useState(false);
  const [open, setOpen] = useState(false);
  return (
    <div className="page">
      <h1>Team Members</h1>
      <p>Here you can manage your team members and their permissions.</p>
      <div className="btn" onClick={() => setOpen(true)}>Invite Member</div>
      <table>
        <thead><tr><th>Name</th><th>Seats</th><th>Last seen</th><th></th></tr></thead>
        <tbody>
          {members.map((m, i) => (
            <tr key={i} className="row">
              <td>{m.name}</td>
              <td>{m.seats} seat(s)</td>
              <td>{new Date(m.lastSeen).toLocaleDateString()}</td>
              <td className="actions"><span className="icon" onClick={() => { if (confirm("Are you sure?")) onDelete(m.id); }}>x</span></td>
            </tr>
          ))}
        </tbody>
      </table>
      {open && (
        <div className="modal">
          <h2>Invite Member</h2>
          <input placeholder="Enter your email address" />
          <button disabled={loading} onClick={async () => {
            setLoading(true);
            try { await onInvite(); toast("Success!"); } catch (e) { toast.error("Something went wrong: " + e.message); }
            setLoading(false);
          }}>{loading ? "Submitting..." : "Submit"}</button>
        </div>
      )}
    </div>
  );
}
EOF
mkdir -p src
cat >src/members.css <<'EOF'
.btn { background: #6d28d9; color: #fff; padding: 4px 8px; transition: all .3s; }
.btn:focus { outline: none; }
.row .actions { opacity: 0; }
.row:hover .actions { opacity: 1; }
.icon { width: 16px; height: 16px; cursor: pointer; }
.modal { position: fixed; inset: 0; height: 100vh; animation: pop .3s; }
@keyframes pop { from { transform: scale(0); } to { transform: scale(1); } }
EOF
