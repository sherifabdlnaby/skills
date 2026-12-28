# A browser from the shell

For an agent with no browser tool. It needs `node` and Chrome, and starts with an empty profile, so a page behind a sign-in asks for it. `capture` stands for
`uv run <capture-skill-dir>/scripts/capture.py`, written in full in each call.

One call takes every screenshot and makes the pictures:

```sh
export CHROME_DEVTOOLS_SESSION_ID=3f7a; D=$(mktemp -d); cp <capture-skill-dir>/scripts/page.js "$D"
cat > "$D/shots.sh" <<'END'
save() { chrome-devtools evaluate_script --pageId 2 --sourcePath $D/page.js --filePath $D/$1.json; chrome-devtools take_screenshot 2 --fullPage --filePath $D/$1.png; }
act() { chrome-devtools evaluate_script "$1" --pageId 2; }
chrome-devtools start --no-usage-statistics --no-performance-crux
chrome-devtools new_page http://localhost:3000/orders
chrome-devtools emulate 2 --viewport 1040x640x2 --colorScheme light
save 1
act '() => [...document.querySelectorAll("button")].find(b => b.innerText == "Refund").click()'
save 2
chrome-devtools navigate_page 2 --url http://localhost:3000/reports
save 3
chrome-devtools stop
END
export D; npm exec -y --package=chrome-devtools-mcp -c "bash $D/shots.sh" > "$D/log" 2>&1; grep -iE "error|fail" "$D/log"
capture batch --style ink --look "$D/look.png" <<END
shot $D/1.png -o out/1.png --point 'text=Refund:Start here'
shot $D/2.png -o out/2.png --point 'text=Reason:New field'
shot $D/3.png -o out/3.png --bare
END
```

- **Read `$D/look.png` in the same message.**
- **The session ID is four hex digits of your own.** A long one, such as a UUID, makes a socket path that macOS refuses, and `start` fails with exit code 1.
- **The first page you open has the ID 2.**
- **`save` waits by itself** until the page has settled, so add no `sleep`.
