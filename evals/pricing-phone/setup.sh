#!/usr/bin/env bash
set -euo pipefail

cat >package.json <<'EOF'
{ "name": "app", "private": true, "dependencies": { "react": "^19.0.0", "react-dom": "^19.0.0" } }
EOF
mkdir -p src
cat >src/Pricing.tsx <<'EOF'
import "./pricing.css";

export function Pricing({ plans }) {
  return (
    <main className="page">
      <h1>Pricing</h1>
      <div className="plans">{plans.map(plan => <section key={plan.id} className="plan"><h2>{plan.name}</h2><p>{plan.blurb}</p></section>)}</div>
      <footer className="buy"><a href="/checkout">Choose a plan</a></footer>
    </main>
  );
}
EOF
mkdir -p src
cat >src/pricing.css <<'EOF'
.page { width: 1200px; height: 100vh; margin: 0 auto; display: flex; flex-direction: column; }
.plans { display: flex; gap: 24px; flex: 1; }
.plan { width: 380px; padding: 24px; border: 1px solid #ddd; border-radius: 12px; }
.buy { padding: 16px; }
EOF
