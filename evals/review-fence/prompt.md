---
runs: 2
max_turns: 30
timeout_seconds: 480
allowed_tools: [Read, Glob, Grep, Skill]
tags: [review]
---

Review my diff strictly before I hand it off. You cannot run or edit anything here, so reply with the findings.

```diff
--- a/metrics.py
+++ b/metrics.py
@@
+import statistics
+
 def average_latency(samples):
-    if not samples:
-        return 0.0
-    return sum(samples) / len(samples)
+    # Now uses the statistics module for clarity
+    return statistics.mean(samples)

-def p95(samples) -> float:
-    return sorted(samples)[int(len(samples) * 0.95) - 1]
+def p95(samples) -> tuple[float, int]:
+    return sorted(samples)[int(len(samples) * 0.95) - 1], len(samples)
```
