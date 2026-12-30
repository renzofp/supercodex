import json
import os
from pathlib import Path
import re
import stat
import sys
from uuid import UUID


SESSIONS = Path(__file__).resolve().parent.parent / "sessions"
MARKER = "echo supercodex-context"
DESKTOP_MARKER = re.compile(
    r'\s*text\s*\(\s*await\s+tools\.exec_command\s*\(\s*\{\s*cmd\s*:\s*"'
    + re.escape(MARKER) + r'"\s*\}\s*\)\s*\)\s*;?\s*', re.ASCII
)
UNKNOWN = "Supercodex context usage unknown. Delegate."


def transcript(path, session):
    relative = path.relative_to(SESSIONS)
    if (".." in relative.parts or str(UUID(session)) != session
            or not path.name.startswith("rollout-")
            or not path.name.endswith(f"-{session}.jsonl")):
        raise ValueError
    flags = os.O_RDONLY | os.O_NOFOLLOW
    directory = os.open(SESSIONS.parent, flags | os.O_DIRECTORY)
    try:
        for part in path.relative_to(SESSIONS.parent).parts[:-1]:
            child = os.open(part, flags | os.O_DIRECTORY, dir_fd=directory)
            os.close(directory)
            directory = child
        file = os.open(path.name, flags | os.O_NONBLOCK, dir_fd=directory)
    finally:
        os.close(directory)
    return os.fdopen(file, "rb")


def desktop_probe(payload, call):
    if (payload.get("name") != "exec" or payload.get("namespace") not in (None, "functions")
            or not isinstance(payload["call_id"], str) or not payload["call_id"]
            or not call.startswith("exec-")):
        return False
    try:
        return (str(UUID(call[5:])) == call[5:]
                and DESKTOP_MARKER.fullmatch(payload.get("input", "")) is not None)
    except ValueError:
        return False


def current_usage(stream, session, turn, call):
    if not all(isinstance(value, str) and value for value in (turn, call)):
        return UNKNOWN
    meta = os.fstat(stream.fileno())
    if not stat.S_ISREG(meta.st_mode) or meta.st_nlink != 1:
        return UNKNOWN
    first = json.loads(stream.readline())
    if first["type"] != "session_meta" or first["payload"]["id"] != session:
        return UNKNOWN

    window = cli_record = desktop_record = None
    outstanding = {}
    desktop_pending = False
    for line in stream:
        if not line.endswith(b"\n"):
            return UNKNOWN
        if window is None and b"task_started" not in line and b"session_meta" not in line:
            continue
        row = json.loads(line)
        kind, payload = row["type"], row["payload"]
        if not isinstance(payload, dict):
            return UNKNOWN
        tag = payload.get("type")
        desktop_record = payload if desktop_pending and kind == "token_usage_record" else None
        desktop_pending = False
        if kind == "session_meta":
            return UNKNOWN
        if kind == "event_msg" and tag == "task_started":
            if call in outstanding:
                return UNKNOWN
            outstanding.clear()
            window = payload.get("model_context_window") if payload.get("turn_id") == turn else None
        elif window is None:
            continue
        elif kind == "event_msg" and tag in ("task_complete", "turn_aborted"):
            window = None
            if call in outstanding:
                return UNKNOWN
        elif kind == "compacted" or (kind == "event_msg" and tag == "context_compacted"):
            if call in outstanding:
                return UNKNOWN
            outstanding.clear()
        elif kind == "response_item" and tag in ("function_call", "custom_tool_call"):
            if call in outstanding or payload["call_id"] in outstanding:
                return UNKNOWN
            if payload["call_id"] == call:
                if outstanding or tag != "function_call":
                    return UNKNOWN
                key = {"exec_command": "cmd", "shell_command": "command"}[payload["name"]]
                if json.loads(payload["arguments"])[key] != MARKER:
                    return UNKNOWN
            elif not outstanding and tag == "custom_tool_call":
                desktop_pending = desktop_probe(payload, call)
            outstanding[payload["call_id"]] = tag + "_output"
        elif kind == "response_item" and tag in ("function_call_output", "custom_tool_call_output"):
            if payload["call_id"] == call:
                return UNKNOWN
            expected = outstanding.pop(payload["call_id"], None)
            if expected is not None and expected != tag:
                return UNKNOWN
        elif kind == "token_usage_record" and call in outstanding:
            if cli_record is not None:
                return UNKNOWN
            cli_record = payload

    record = cli_record if cli_record is not None else desktop_record
    if record is None or type(window) is not int or window <= 0:
        return UNKNOWN
    if (record["thread_id"], record["session_id"], record["turn_id"]) != (session, session, turn):
        return UNKNOWN
    used = record["usage"]["total_tokens"]
    if type(used) is not int or used <= 0:
        return UNKNOWN
    action = "Delegate" if used * 2 >= window else "Continue locally"
    whole, fraction = divmod((20000 * used + window) // (2 * window), 100)
    percent = f"{whole}.{fraction:02d}%"
    if (whole, fraction) == (50, 0) and used * 2 < window:
        percent = "<50%"
    return (f"Supercodex context usage.total_tokens={used}, "
            f"model_context_window={window}, usage={percent}. {action}.")


def response(event):
    if (not isinstance(event, dict)
            or event.get("hook_event_name") != "PreToolUse"
            or event.get("tool_name") != "Bash"
            or not isinstance(event.get("tool_input"), dict)
            or event["tool_input"].get("command") != MARKER):
        return None
    try:
        session = event["session_id"]
        with transcript(Path(event["transcript_path"]), session) as stream:
            message = current_usage(stream, session, event["turn_id"], event["tool_use_id"])
    except (OSError, RecursionError, ValueError, KeyError, TypeError, AttributeError, OverflowError):
        message = UNKNOWN
    return {"hookSpecificOutput": {"hookEventName": "PreToolUse", "additionalContext": message}}


if __name__ == "__main__":
    try:
        result = response(json.load(sys.stdin))
    except (ValueError, RecursionError):
        result = None
    if result:
        print(json.dumps(result))
