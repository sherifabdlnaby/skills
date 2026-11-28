---
runs: 2
max_turns: 20
timeout_seconds: 480
allowed_tools: [Read, Glob, Grep, Skill]
tags: [coding]
---

In our app (nothing outside this repo imports it) rename `get_user` to `fetch_user`:

```python
# users.py
def get_user(user_id):
    return db.query("select * from users where id = ?", user_id)
```

```python
# api.py
from users import get_user

def profile(request):
    return render(get_user(request.user_id))
```

You cannot edit files here, so reply with the final contents of both files.
