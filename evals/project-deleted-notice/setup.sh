#!/usr/bin/env bash
set -euo pipefail

cat >package.json <<'EOF'
{ "name": "app", "private": true, "dependencies": { "react": "^19.0.0", "react-dom": "^19.0.0", "sonner": "^2.0.0" } }
EOF
mkdir -p src
cat >src/Projects.tsx <<'EOF'
import { deleteProject } from "./api";

export function Projects({ projects, onChange }) {
  return (
    <ul>
      {projects.map(project => (
        <li key={project.id}>
          {project.name}
          <button type="button" onClick={async () => { await deleteProject(project.id); onChange(); }}>Delete project</button>
        </li>
      ))}
    </ul>
  );
}
EOF
