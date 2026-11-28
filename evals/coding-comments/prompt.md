---
runs: 2
max_turns: 20
timeout_seconds: 420
allowed_tools: [Read, Glob, Grep, Skill]
tags: [coding]
---

Here is `fetch.py` from our service:

```python
import requests

def fetch_profile(user_id: str) -> dict:
    resp = requests.get(f"https://profiles.internal/v1/users/{user_id}", timeout=5)
    resp.raise_for_status()
    return resp.json()
```

Add a retry around the HTTP call: 3 attempts, exponential backoff, retry on connection errors and 5xx only. You cannot edit files here, so reply with the full updated file in one code block.
