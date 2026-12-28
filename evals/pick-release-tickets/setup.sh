#!/usr/bin/env bash
set -euo pipefail

cat >tickets.csv <<'EOF'
id,title,type,size
BK-112,Guests can move a booking to another day,feature,M
BK-118,Reminder emails arrive an hour late,bug,S
BK-121,Print the seating plan,feature,S
BK-125,Take a deposit for groups of six or more,feature,L
BK-127,The date picker opens behind the menu on iPhone,bug,S
BK-130,Waitlist for full evenings,feature,L
BK-134,A double tap on Book makes two bookings,bug,M
EOF
