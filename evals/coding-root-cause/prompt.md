---
runs: 2
max_turns: 20
timeout_seconds: 480
allowed_tools: [Read, Glob, Grep, Skill]
tags: [coding]
---

Two files from our app:

```python
# orders.py
def parse_items(raw):
    if not raw:
        return None
    return [i.strip() for i in raw.split(",")]

def load_order(row):
    return {"id": row["id"], "items": parse_items(row["items"])}
```

```python
# report.py
def item_count(order):
    return len(order["items"])
```

`item_count` crashes with `TypeError: object of type 'NoneType' has no len()` on orders that have no items. Fix it. You cannot edit files here, so reply with only the code you changed.
