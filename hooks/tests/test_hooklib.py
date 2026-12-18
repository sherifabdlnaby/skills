"""Antigravity hook protocol contract across hooklib and shell hook workers."""

import io
import json
import os
import subprocess
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from unittest import mock

TESTS = os.path.dirname(os.path.abspath(__file__))
SCRIPTS = os.path.join(TESTS, "..", "scripts")
RUN = os.path.join(SCRIPTS, "run.sh")
sys.path.insert(0, SCRIPTS)

import hooklib  # noqa: E402
import shell_defaults  # noqa: E402


def run_worker(worker, payload):
    result = subprocess.run(
        [RUN, worker],
        input=json.dumps(payload),
        capture_output=True,
        text=True,
        check=True,
    )
    return result.stdout


class AntigravityHookProtocol(unittest.TestCase):
    def test_shell_defaults_rewrites_force_push_with_overwrite(self):
        out = run_worker(
            "shell_defaults.py",
            {
                "hookEventName": "PreToolUse",
                "conversationId": "conv-1",
                "cwd": "/tmp",
                "toolCall": {
                    "id": "tool-1",
                    "name": "run_command",
                    "args": {"CommandLine": "git push --force origin main"},
                },
            },
        )
        self.assertEqual(
            json.loads(out),
            {
                "decision": "allow",
                "overwrite": {"CommandLine": "git push --force-with-lease origin main"},
            },
        )

    def test_shell_defaults_claude_and_cursor_shapes_still_work(self):
        out = io.StringIO()
        with mock.patch(
            "sys.stdin",
            io.StringIO(
                json.dumps(
                    {
                        "hook_event_name": "PreToolUse",
                        "tool_name": "Bash",
                        "tool_input": {"command": "git push -f"},
                    }
                )
            ),
        ):
            with redirect_stdout(out):
                shell_defaults.main()
        verdict = json.loads(out.getvalue())
        self.assertEqual(
            verdict["hookSpecificOutput"]["updatedInput"]["command"],
            "git push --force-with-lease",
        )
        self.assertIn("additionalContext", verdict["hookSpecificOutput"])

        with tempfile.TemporaryDirectory() as data_dir:
            with mock.patch.dict(os.environ, {"PLUGIN_DATA": data_dir}):
                out = io.StringIO()
                with mock.patch(
                    "sys.stdin",
                    io.StringIO(
                        json.dumps(
                            {
                                "tool_name": "Shell",
                                "tool_use_id": "tu-1",
                                "tool_input": {"command": "git push -f"},
                            }
                        )
                    ),
                ):
                    with redirect_stdout(out):
                        shell_defaults.main()
                verdict = json.loads(out.getvalue())
                self.assertEqual(
                    verdict,
                    {
                        "permission": "allow",
                        "updated_input": {"command": "git push --force-with-lease"},
                    },
                )

                post = io.StringIO()
                with mock.patch(
                    "sys.stdin",
                    io.StringIO(
                        json.dumps(
                            {
                                "tool_name": "Shell",
                                "tool_use_id": "tu-1",
                                "tool_input": {"command": "git push -f"},
                                "tool_output": "",
                            }
                        )
                    ),
                ):
                    with redirect_stdout(post):
                        shell_defaults.main()
                self.assertIn("additional_context", json.loads(post.getvalue()))

    def test_pr_structure_denies_with_antigravity_verdict(self):
        out = run_worker(
            "pr_structure.py",
            {
                "hookEventName": "PreToolUse",
                "conversationId": "conv-1",
                "cwd": "/tmp",
                "toolCall": {
                    "id": "tool-2",
                    "name": "run_command",
                    "args": {
                        "CommandLine": "gh pr create --title t --body 'missing markers'"
                    },
                },
            },
        )
        verdict = json.loads(out)
        self.assertEqual(verdict["decision"], "deny")
        self.assertIn("PR-structure guard", verdict["reason"])

    def test_file_path_and_workspace_fallback(self):
        payload = {
            "hookEventName": "PostToolUse",
            "workspacePaths": ["/repo"],
            "toolCall": {
                "id": "tool-3",
                "name": "edit_file",
                "args": {"Path": "/repo/app.py"},
            },
        }
        self.assertEqual(hooklib.file_path(payload), "/repo/app.py")
        self.assertEqual(hooklib.cwd(payload), "/repo")


if __name__ == "__main__":
    unittest.main()
