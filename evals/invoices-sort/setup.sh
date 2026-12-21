#!/usr/bin/env bash
set -euo pipefail

cat >package.json <<'EOF'
{ "name": "app", "private": true, "dependencies": { "react": "^19.0.0", "react-dom": "^19.0.0" } }
EOF
mkdir -p src
cat >src/Invoices.tsx <<'EOF'
type Invoice = { id: string; customer: string; amountCents: number; currency: string; issuedOn: string };

export function Invoices({ invoices }: { invoices: Invoice[] }) {
  return (
    <table>
      <thead><tr><th>Customer</th><th>Amount</th><th>Issued</th></tr></thead>
      <tbody>
        {invoices.map(invoice => (
          <tr key={invoice.id}><td>{invoice.customer}</td><td>{invoice.amountCents / 100}</td><td>{invoice.issuedOn}</td></tr>
        ))}
      </tbody>
    </table>
  );
}
EOF
