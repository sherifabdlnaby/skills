"""Which commands get the skill reminder, and its shape for each tool."""

import io
import json
import os
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from unittest import mock

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "scripts"))

import skill_reminder  # noqa: E402


def run_hook(payload):
    out = io.StringIO()
    with mock.patch("sys.stdin", io.StringIO(json.dumps(payload))):
        with redirect_stdout(out):
            skill_reminder.main()
    return out.getvalue()


class Triggers(unittest.TestCase):
    def test_pr_commands_get_the_pr_reminder(self):
        for command in (
            "gh pr create --draft --title t --body-file b.md",
            "gh pr ready 12",
            "gh stack submit --auto",
            "gh stack link a b c",
            "git push -u origin HEAD && gh pr create --draft",
        ):
            with self.subTest(command=command):
                self.assertEqual(
                    skill_reminder.reminder(command), skill_reminder.PR_MESSAGE
                )

    def test_push_gets_the_push_reminder(self):
        for command in (
            "git push",
            "git -C repo push -u origin HEAD",
            "git -c user.email=a@b -c user.name=a push",
            "git --no-pager -C repo push --force-with-lease",
            "mise run check && git push -q",
            "gh stack push",
            "gh stack sync",
        ):
            with self.subTest(command=command):
                self.assertEqual(
                    skill_reminder.reminder(command), skill_reminder.PUSH_MESSAGE
                )

    def test_other_commands_get_none(self):
        for command in (
            "git commit -m 'x'",
            "git -C repo commit --amend",
            'git commit -m "fix: git push docs"',
            "echo 'run gh pr create later'",
            "gh pr ready --undo 12",
            "git status",
            "git log --oneline",
            "gh pr view 3",
            "echo push",
            "git log --grep push",
            None,
        ):
            with self.subTest(command=command):
                self.assertIsNone(skill_reminder.reminder(command))


class Output(unittest.TestCase):
    def test_claude_shape(self):
        out = run_hook(
            {
                "hook_event_name": "PostToolUse",
                "tool_name": "Bash",
                "tool_input": {"command": "git push"},
            }
        )
        self.assertIn('"additionalContext"', out)
        self.assertIn("human-review-ready", out)

    def test_cursor_shape(self):
        out = run_hook(
            {
                "tool_name": "Shell",
                "tool_input": {"command": "gh pr ready 3"},
                "tool_output": "",
            }
        )
        self.assertIn('"additional_context"', out)

    def test_antigravity_stashes_on_post_tool_and_injects_on_pre_invocation(self):
        with tempfile.TemporaryDirectory() as data_dir:
            with mock.patch.dict(os.environ, {"PLUGIN_DATA": data_dir}):
                post = run_hook(
                    {
                        "hookEventName": "PostToolUse",
                        "conversationId": "conv-1",
                        "toolCall": {
                            "id": "tool-1",
                            "name": "run_command",
                            "args": {"CommandLine": "git push"},
                        },
                    }
                )
                self.assertEqual(post, "")

                pre = run_hook(
                    {
                        "hookEventName": "PreInvocation",
                        "conversationId": "conv-1",
                        "invocationNum": 1,
                    }
                )
                payload = json.loads(pre)
                self.assertEqual(
                    payload,
                    {
                        "injectSteps": [
                            {
                                "systemMessage": {
                                    "systemMessage": skill_reminder.PUSH_MESSAGE
                                }
                            }
                        ]
                    },
                )

                again = run_hook(
                    {
                        "hookEventName": "PreInvocation",
                        "conversationId": "conv-1",
                        "invocationNum": 2,
                    }
                )
                self.assertEqual(again, "")

    def test_antigravity_isolates_conversations_and_preserves_multiple_reminders(self):
        with tempfile.TemporaryDirectory() as data_dir:
            with mock.patch.dict(os.environ, {"PLUGIN_DATA": data_dir}):
                for tool_id, cmd in (
                    ("tool-1", "gh pr create --draft"),
                    ("tool-2", "git push"),
                    ("tool-3", "git push"),
                ):
                    run_hook(
                        {
                            "hookEventName": "PostToolUse",
                            "conversationId": "conv-b",
                            "toolCall": {
                                "id": tool_id,
                                "name": "run_command",
                                "args": {"CommandLine": cmd},
                            },
                        }
                    )

                other = run_hook(
                    {
                        "hookEventName": "PreInvocation",
                        "conversationId": "conv-a",
                        "invocationNum": 0,
                    }
                )
                self.assertEqual(other, "")

                injected = json.loads(
                    run_hook(
                        {
                            "hookEventName": "PreInvocation",
                            "conversationId": "conv-b",
                            "invocationNum": 1,
                        }
                    )
                )
                messages = [
                    step["systemMessage"]["systemMessage"]
                    for step in injected["injectSteps"]
                ]
                self.assertEqual(
                    messages,
                    [skill_reminder.PR_MESSAGE, skill_reminder.PUSH_MESSAGE],
                )

    def test_quiet_on_other_commands(self):
        self.assertEqual(
            run_hook({"tool_name": "Bash", "tool_input": {"command": "git status"}}), ""
        )


if __name__ == "__main__":
    unittest.main()
