#!/usr/bin/env bash
set -euo pipefail

cat >package.json <<'EOF'
{ "name": "app", "private": true, "dependencies": { "react": "^19.0.0", "react-dom": "^19.0.0" } }
EOF
mkdir -p src
cat >src/Plans.tsx <<'EOF'
type Plan = { id: string; name: string; priceCents: number; currency: "USD" | "EUR" | "JPY"; renewsOn: string };

export function Plans({ plans }: { plans: Plan[] }) {
  return (
    <ul>
      {plans.map(plan => (
        <li key={plan.id}>{plan.name}</li>
      ))}
    </ul>
  );
}
EOF
