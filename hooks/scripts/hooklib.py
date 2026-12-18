"""Shared plumbing for Claude Code, Cursor, and Antigravity hook workers.

Every harness hands a hook a JSON payload on stdin and reads a JSON verdict on
stdout; only the payload shapes differ. This module owns those shapes so each
worker implements only its decision. Workers live next to this file and
`import hooklib` (the launcher runs them from this dir). stdlib only.

  Claude PreToolUse:       {"hook_event_name": "PreToolUse", "tool_name": "Bash",
                            "tool_input": {"command": "..."}, ...}
  Cursor preToolUse:       {"tool_name": "Shell", "tool_input": {"command": "..."},
                            "tool_use_id": "...", ...}
  Cursor postToolUse:      {..., "tool_output": "...", "tool_use_id": "..."}
  Cursor beforeShell:      {"command": "...", "cwd": "...", ...}
  Antigravity PreToolUse:  {"hookEventName": "PreToolUse", "conversationId": "...",
                            "toolCall": {"id": "...", "name": "run_command",
                                         "args": {"CommandLine": "..."}}, ...}

Verdict convention: emit nothing to ALLOW; emit the harness-specific JSON to
DENY, REWRITE, or inject context.
"""

from __future__ import annotations

import json
import os
import sys
from pathlib import Path

STATE_DIR = Path(__file__).resolve().parent / ".state"
PENDING_FILE = STATE_DIR / "pending_rewrites.json"


def _pending_file():
    data_dir = os.environ.get("PLUGIN_DATA")
    if data_dir:
        return Path(data_dir) / "pending_context.json"
    return PENDING_FILE


def load():
    """Parse the stdin payload. Returns the dict, or None if unparsable (-> allow)."""
    try:
        return json.load(sys.stdin)
    except (json.JSONDecodeError, ValueError):
        return None


def harness(data):
    """Identify the sending harness: 'antigravity', 'claude', or 'cursor'."""
    if "toolCall" in data or "hookEventName" in data:
        return "antigravity"
    tool = data.get("tool_name")
    if tool == "Bash":
        return "claude"
    if tool == "Shell":
        return "cursor"

    event = data.get("hook_event_name", "")
    if event in ("PreToolUse", "PostToolUse"):
        return "claude"
    return "cursor"


def _antigravity_args(data):
    tool_call = data.get("toolCall")
    if isinstance(tool_call, dict):
        args = tool_call.get("args")
        if isinstance(args, dict):
            return args
    return None


def is_post_tool_use(data):
    """True when the payload is from a post-tool hook."""
    return (
        "tool_output" in data
        or data.get("hookEventName") == "PostToolUse"
        or data.get("hook_event_name") == "PostToolUse"
    )


def is_pre_invocation(data):
    """True when the payload is from an Antigravity PreInvocation hook."""
    return data.get("hookEventName") == "PreInvocation"


def cwd(data):
    """Directory the shell command runs in, or None."""
    value = data.get("cwd")
    if isinstance(value, str) and value:
        return value
    for key in ("workspacePaths", "workspace_roots"):
        roots = data.get(key)
        if isinstance(roots, list) and roots and isinstance(roots[0], str) and roots[0]:
            return roots[0]
    return None


def command(data):
    """Shell command string for a Bash, Shell, or run_command hook, or None."""
    args = _antigravity_args(data)
    if args is not None and isinstance(args.get("CommandLine"), str):
        return args["CommandLine"]
    ti = data.get("tool_input")
    if isinstance(ti, dict) and isinstance(ti.get("command"), str):
        return ti["command"]
    if isinstance(data.get("command"), str):
        return data["command"]
    return None


def tool_input(data):
    """Return a copy of the tool input dict, or None."""
    args = _antigravity_args(data)
    if args is not None:
        return dict(args)
    ti = data.get("tool_input")
    if isinstance(ti, dict):
        return dict(ti)
    cmd = data.get("command")
    if isinstance(cmd, str):
        return {"command": cmd}
    return None


def tool_use_id(data):
    """Stable id for correlating pre/post hooks (Cursor)."""
    value = data.get("tool_use_id")
    return value if isinstance(value, str) and value else None


def conversation_id(data):
    """Conversation id for correlating Antigravity hooks."""
    value = data.get("conversationId")
    return value if isinstance(value, str) and value else None


def file_path(data):
    """Edited file path for a write/edit hook, or None."""
    args = _antigravity_args(data)
    if args is not None and isinstance(args.get("Path"), str):
        return args["Path"]
    ti = data.get("tool_input")
    if isinstance(ti, dict) and isinstance(ti.get("file_path"), str):
        return ti["file_path"]
    if isinstance(data.get("file_path"), str):
        return data["file_path"]
    return None


def allow():
    """Allow the action: emit nothing; every harness falls through to normal flow."""
    return


def deny(data, reason, user_message=None):
    """Block the action, emitting the verdict shape the sending harness expects."""
    kind = harness(data)
    if kind == "antigravity":
        print(json.dumps({"decision": "deny", "reason": reason}))
    elif kind == "claude":
        print(
            json.dumps(
                {
                    "hookSpecificOutput": {
                        "hookEventName": data.get("hook_event_name", "PreToolUse"),
                        "permissionDecision": "deny",
                        "permissionDecisionReason": reason,
                    }
                }
            )
        )
    else:
        print(
            json.dumps(
                {
                    "permission": "deny",
                    "agent_message": reason,
                    "user_message": user_message or "Blocked by a hook.",
                }
            )
        )


def _read_pending():
    try:
        with open(_pending_file(), encoding="utf-8") as fh:
            data = json.load(fh)
            return data if isinstance(data, dict) else {}
    except (OSError, json.JSONDecodeError):
        return {}


def _write_pending(data):
    path = _pending_file()
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(f"{path.name}.{os.getpid()}.tmp")
    with open(tmp, "w", encoding="utf-8") as fh:
        json.dump(data, fh)
    os.replace(tmp, path)


def save_pending_context(key, message):
    """Store additional context for a follow-up hook invocation."""
    pending = _read_pending()
    pending[key] = message
    _write_pending(pending)


def pop_pending_context(key):
    """Return and remove stored context for `key`, if any."""
    pending = _read_pending()
    message = pending.pop(key, None)
    path = _pending_file()
    if pending:
        _write_pending(pending)
    elif path.exists():
        try:
            path.unlink()
        except OSError:
            pass
    return message


def allow_command_rewrite(data, updated_command, additional_context=None):
    """Allow with a rewritten shell command; notify the agent where needed.

    Antigravity: `overwrite.CommandLine` (the harness adds its own rewrite notice).
    Claude: `updatedInput` + `additionalContext` on the same PreToolUse response.
    Cursor: `updated_input` + stash context for the paired postToolUse hook.
    """
    kind = harness(data)
    if kind == "antigravity":
        print(
            json.dumps(
                {"decision": "allow", "overwrite": {"CommandLine": updated_command}}
            )
        )
        return

    updated_input = tool_input(data)
    if not updated_input or "command" not in updated_input:
        return
    updated_input["command"] = updated_command

    if kind == "claude":
        output = {
            "hookSpecificOutput": {
                "hookEventName": data.get("hook_event_name", "PreToolUse"),
                "permissionDecision": "allow",
                "updatedInput": updated_input,
            }
        }
        if additional_context:
            output["hookSpecificOutput"]["additionalContext"] = additional_context
        print(json.dumps(output))
        return

    print(json.dumps({"permission": "allow", "updated_input": updated_input}))
    use_id = tool_use_id(data)
    if use_id and additional_context:
        save_pending_context(use_id, additional_context)


def emit_additional_context(message):
    """Emit postToolUse additional_context (Cursor)."""
    print(json.dumps({"additional_context": message}))


def post_context(data, message):
    """Emit post-tool additional context, or stash it for Antigravity PreInvocation."""
    kind = harness(data)
    if kind == "antigravity":
        conv_id = conversation_id(data)
        if conv_id:
            save_pending_context(conv_id, message)
    elif kind == "claude":
        print(
            json.dumps(
                {
                    "hookSpecificOutput": {
                        "hookEventName": data.get("hook_event_name", "PostToolUse"),
                        "additionalContext": message,
                    }
                }
            )
        )
    else:
        emit_additional_context(message)


def inject_pending_context(data):
    """Pop and inject any stashed context on an Antigravity PreInvocation hook."""
    conv_id = conversation_id(data)
    if not conv_id:
        return
    message = pop_pending_context(conv_id)
    if message:
        print(
            json.dumps({"injectSteps": [{"systemMessage": {"systemMessage": message}}]})
        )
