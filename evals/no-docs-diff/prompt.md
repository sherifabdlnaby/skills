---
runs: 2
max_turns: 25
timeout_seconds: 480
allowed_tools: [Read, Glob, Grep, Skill]
tags: [no-docs]
---

Run the no-docs skill on this README change of mine. You cannot edit files here, so reply with the final text of the section only.

```diff
 ## Export

-`inv export` writes a CSV file.
+`inv export` writes a CSV file. We recently added a robust new `--format` flag that now seamlessly supports 3 formats: csv, json and parquet. Previously only CSV worked.
+
+Note: press Enter to run the command.
```
