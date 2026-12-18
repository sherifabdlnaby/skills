"""Wire-format adapters for Claude Code, Cursor, and Antigravity hook workers."""

from __future__ import annotations

import hashlib
import json
import os
import sys
import time
from pathlib import Path

STATE_DIR = Path(__file__).resolve().parent / ".state"


def _pending_dir():
    data_dir = os.environ.get("PLUGIN_DATA")
    if data_dir:
        return Path(data_dir) / "pending"
    return STATE_DIR / "pending"


def _bucket_dir(key):
    digest = hashlib.sha256(key.encode("utf-8")).hexdigest()
    return _pending_dir() / digest


def load():
    try:
        return json.load(sys.stdin)
    except (json.JSONDecodeError, ValueError):
        return None


def harness(data):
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
    return (
        "tool_output" in data
        or data.get("hookEventName") == "PostToolUse"
        or data.get("hook_event_name") == "PostToolUse"
    )


def is_pre_invocation(data):
    return data.get("hookEventName") == "PreInvocation"


def cwd(data):
    value = data.get("cwd")
    if isinstance(value, str) and value:
        return value
    for key in ("workspacePaths", "workspace_roots"):
        roots = data.get(key)
        if isinstance(roots, list) and roots and isinstance(roots[0], str) and roots[0]:
            return roots[0]
    return None


def command(data):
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
    value = data.get("tool_use_id")
    if isinstance(value, str) and value:
        return value
    tool_call = data.get("toolCall")
    if isinstance(tool_call, dict):
        call_id = tool_call.get("id")
        if isinstance(call_id, str) and call_id:
            return call_id
    return None


def conversation_id(data):
    value = data.get("conversationId")
    return value if isinstance(value, str) and value else None


def file_path(data):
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


def save_pending_context(key, message, item_id=None):
    bucket = _bucket_dir(key)
    bucket.mkdir(parents=True, exist_ok=True)
    stem = f"{time.time_ns():020d}-{os.getpid()}"
    if item_id:
        stem = f"{stem}-{hashlib.sha256(item_id.encode('utf-8')).hexdigest()[:12]}"
    target = bucket / f"{stem}.txt"
    tmp = bucket / f".{stem}.tmp"
    tmp.write_text(message, encoding="utf-8")
    os.replace(tmp, target)


def pop_pending_contexts(key):
    bucket = _bucket_dir(key)
    try:
        entries = sorted(
            p
            for p in bucket.iterdir()
            if p.suffix == ".txt" and not p.name.startswith(".")
        )
    except FileNotFoundError:
        return []

    messages = []
    seen = set()
    for entry in entries:
        try:
            text = entry.read_text(encoding="utf-8")
            entry.unlink()
        except OSError:
            continue
        if text and text not in seen:
            seen.add(text)
            messages.append(text)

    try:
        bucket.rmdir()
    except OSError:
        pass
    return messages


def pop_pending_context(key):
    messages = pop_pending_contexts(key)
    return "\n\n".join(messages) if messages else None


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
    print(json.dumps({"additional_context": message}))


def post_context(data, message):
    kind = harness(data)
    if kind == "antigravity":
        # Antigravity PostToolUse cannot inject context; stash for the next PreInvocation.
        conv_id = conversation_id(data)
        if conv_id:
            save_pending_context(conv_id, message, item_id=tool_use_id(data))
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
    conv_id = conversation_id(data)
    if not conv_id:
        return
    messages = pop_pending_contexts(conv_id)
    if messages:
        print(
            json.dumps(
                {
                    "injectSteps": [
                        {"systemMessage": {"systemMessage": msg}} for msg in messages
                    ]
                }
            )
        )
