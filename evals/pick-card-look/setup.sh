#!/usr/bin/env bash
set -euo pipefail

cat >card.html <<'EOF'
<!doctype html><html lang="en"><title>Booking card</title><style>.card{max-width:340px;padding:20px;border:1px solid #ddd;border-radius:8px}</style><article class="card"><h2>Table for four</h2><p>Friday, 15 January at 19:30</p><button>Confirm booking</button> <button>Change</button></article></html>
EOF
