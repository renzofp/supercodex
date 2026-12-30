import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from uuid import uuid4


SOURCE = Path(__file__).resolve().parents[1] / "hooks/context_usage.py"
UNKNOWN = "Supercodex context usage unknown. Delegate."
MARKER = "echo supercodex-context"


def row(kind, **payload):
    return {"type": kind, "payload": payload}


def command(call="probe", name="exec_command", **arguments):
    return row("response_item", type="function_call", call_id=call, name=name,
               arguments=json.dumps(arguments or {"cmd": MARKER}))


def desktop(**overrides):
    payload = dict(type="custom_tool_call", call_id="outer", namespace="functions", name="exec",
                   input='text(await tools.exec_command({cmd:"echo supercodex-context"}))')
    return row("response_item", **{**payload, **overrides})


class ContextUsageTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.home = Path(temp.name).resolve()
        code = SOURCE.read_bytes()
        self.script = self.home / "supercodex" / f"context-{hashlib.sha256(code).hexdigest()}.py"
        self.script.parent.mkdir()
        self.script.write_bytes(code)
        self.root = self.home / "sessions" / "2026/12/30"
        self.root.mkdir(parents=True)
        self.session = str(uuid4())
        self.path = self.root / f"rollout-date-{self.session}.jsonl"
        self.event = {
            "session_id": self.session, "turn_id": "turn", "tool_use_id": "probe",
            "tool_name": "Bash", "hook_event_name": "PreToolUse",
            "transcript_path": str(self.path), "tool_input": {"command": MARKER},
        }
        self.meta = row("session_meta", id=self.session, cwd="secret")
        self.start = row("event_msg", type="task_started", turn_id="turn", model_context_window=258400)

    def usage(self, used=86637, **overrides):
        payload = dict(session_id=self.session, thread_id=self.session, turn_id="turn",
                       usage={"total_tokens": used}, turn_token_usage={"total_tokens": 999999},
                       thread_token_usage={"total_tokens": 777777})
        return row("token_usage_record", **{**payload, **overrides})

    def write(self, *rows):
        self.path.write_text("".join(json.dumps(r) + "\n" for r in (self.meta, self.start, *rows)))

    def invoke(self):
        result = subprocess.run(
            [sys.executable, "-IB", str(self.script)], input=json.dumps(self.event),
            capture_output=True, text=True, check=True, cwd=self.home,
            env={"CODEX_HOME": str(self.home / "secret")}, timeout=5,
        )
        self.assertEqual(result.stderr, "")
        self.assertNotIn("secret", result.stdout)
        if not result.stdout:
            return None
        output = json.loads(result.stdout)
        message = output["hookSpecificOutput"]["additionalContext"]
        self.assertEqual(output, {"hookSpecificOutput": {
            "hookEventName": "PreToolUse", "additionalContext": message}})
        return message

    def test_usage_and_exact_threshold(self):
        self.write(row("response_item", type="message", content="secret"), command(), self.usage())
        self.assertEqual(self.invoke(), "Supercodex context usage.total_tokens=86637, "
                         "model_context_window=258400, usage=33.53%. Continue locally.")
        for used, expected in [(129199, "<50%. Continue locally"), (129200, "50.00%. Delegate"),
                               (129201, "50.00%. Delegate")]:
            self.write(command(name="shell_command", command=MARKER), self.usage(used))
            self.assertIn(f"usage={expected}.", self.invoke())

    def test_desktop_probe(self):
        self.event["tool_use_id"] = f"exec-{uuid4()}"
        probe = desktop()
        del probe["payload"]["namespace"]
        self.write(probe, self.usage())
        self.assertEqual(self.invoke(), "Supercodex context usage.total_tokens=86637, "
                         "model_context_window=258400, usage=33.53%. Continue locally.")
        history = [desktop(), self.usage(), row("response_item", type="message", role="developer",
                                              content=[{"type": "input_text", "text": UNKNOWN}]),
                   row("response_item", type="custom_tool_call_output", call_id="outer"),
                   row("event_msg", type="token_count")]
        self.write(*history)
        self.assertEqual(self.invoke(), UNKNOWN)
        for used, expected in [(129199, "<50%. Continue locally"), (129200, "50.00%. Delegate"),
                               (129201, "50.00%. Delegate")]:
            self.event["tool_use_id"] = f"exec-{uuid4()}"
            self.write(*history, desktop(call_id="next", input=(
                'text(await tools.exec_command({ cmd: "echo supercodex-context" }));')), self.usage(used))
            self.assertIn(f"usage={expected}.", self.invoke())

    def test_desktop_requires_standalone_current_probe(self):
        self.write(desktop(), self.usage())
        for call in ("probe", "exec-", "exec-secret", str(uuid4())):
            self.event["tool_use_id"] = call
            self.assertEqual(self.invoke(), UNKNOWN)
        self.event["tool_use_id"] = f"exec-{uuid4()}"
        marker = desktop()["payload"]["input"]
        extra = row("response_item", type="message", role="developer")
        for records in (
            [desktop(name="other"), self.usage()],
            [desktop(namespace="other"), self.usage()],
            [desktop(call_id=""), self.usage()],
            [desktop(call_id=self.event["tool_use_id"]), self.usage()],
            [desktop(input=marker + ";other()"), self.usage()],
            [desktop(input="other();" + marker), self.usage()],
            [desktop(input=marker.replace(MARKER, MARKER + " && true")), self.usage()],
            [desktop(input=marker.replace("cmd:", "tty:true,cmd:")), self.usage()],
            [desktop(input=MARKER), self.usage()],
            [command("other"), desktop(), self.usage()],
            [command("other"), command("other"),
             row("response_item", type="function_call_output", call_id="other"), desktop(), self.usage()],
            [command("other"), row("response_item", type="custom_tool_call_output", call_id="other"),
             desktop(), self.usage()],
            [desktop(call_id="other"), row("response_item", type="function_call_output", call_id="other"),
             desktop(), self.usage()],
            [desktop(), desktop(call_id="other"), self.usage()],
            [desktop(), command("other"), self.usage()],
            [self.usage(), desktop()],
            [desktop(), extra, self.usage()],
            [desktop(), self.usage(), extra],
            [desktop(), self.usage(), self.usage()],
            [desktop(), self.usage(), row("compacted")],
            [desktop(), self.usage(), self.start],
            [desktop(), self.usage(True)],
            [desktop(), self.usage(turn_id="other")],
            [desktop(), self.usage(thread_id="other")],
            [desktop(), self.usage(session_id="other")],
        ):
            with self.subTest(records=records):
                self.write(*records)
                self.assertEqual(self.invoke(), UNKNOWN)

    def test_unrelated_events_are_silent(self):
        for command_text in (MARKER + " ", MARKER + " && true", None):
            self.event["tool_input"]["command"] = command_text
            self.assertIsNone(self.invoke())
        self.event["tool_input"]["command"] = MARKER
        self.event["tool_name"] = "Read"
        self.assertIsNone(self.invoke())

    def test_invalid_measurements(self):
        self.assertEqual(self.invoke(), UNKNOWN)
        for value in (True, -1, 0, "secret", None, 2.5):
            self.write(command(), self.usage(value))
            self.assertEqual(self.invoke(), UNKNOWN)
            self.start["payload"]["model_context_window"] = value
            self.write(command(), self.usage())
            self.assertEqual(self.invoke(), UNKNOWN)
            self.start["payload"]["model_context_window"] = 258400
        with self.path.open("a") as stream:
            stream.write("{secret")
        self.assertEqual(self.invoke(), UNKNOWN)

    def test_legacy_turn_and_nested_call(self):
        self.write(row("response_item", type="custom_tool_call", call_id="outer", input=MARKER),
                   self.usage())
        self.assertEqual(self.invoke(), UNKNOWN)
        current = self.start
        self.start = row("event_msg", type="task_started", turn_id="older")
        self.write(row("response_item", type="function_call"), current, command(), self.usage())
        self.assertIn("33.53%. Continue locally.", self.invoke())

    def test_deeply_nested_transcript_fails_closed(self):
        self.write(command(), self.usage())
        with self.path.open("a") as stream:
            stream.write('{"type":"response_item","payload":' + "[" * 5000 + '"secret"' + "]" * 5000 + "}\n")
        self.assertEqual(self.invoke(), UNKNOWN)

    def test_identity(self):
        for field in ("session_id", "thread_id", "turn_id"):
            self.write(command(), self.usage(**{field: "secret"}))
            self.assertEqual(self.invoke(), UNKNOWN)
        self.meta["payload"]["id"] = str(uuid4())
        self.write(command(), self.usage())
        self.assertEqual(self.invoke(), UNKNOWN)
        self.event["session_id"] = self.meta["payload"]["id"]
        self.assertEqual(self.invoke(), UNKNOWN)

    def test_paths(self):
        self.write(command(), self.usage())
        outside = self.home / "secret/sessions" / self.path.name
        outside.parent.mkdir(parents=True)
        self.path.rename(outside)
        self.path.symlink_to(outside)
        (self.root / "link").symlink_to(outside.parent)
        for path in (self.path, outside, self.root / ".." / "30" / outside.name,
                     self.root / "link" / outside.name):
            self.event["transcript_path"] = str(path)
            self.assertEqual(self.invoke(), UNKNOWN)
        self.path.unlink()
        os.link(outside, self.path)
        self.event["transcript_path"] = str(self.path)
        self.assertEqual(self.invoke(), UNKNOWN)

    def test_stale_or_parallel(self):
        for records in (
            [self.usage(), command()],
            [command("other"), self.usage(), command(), self.usage()],
            [command(), command("other"), self.usage()],
            [command(), self.usage(), command("other")],
            [command(), self.usage(), self.usage()],
            [command(), self.usage(), row("response_item", type="function_call_output", call_id="probe")],
            [command(), self.usage(), row("event_msg", type="task_complete")],
            [command(), self.usage(), row("event_msg", type="turn_aborted")],
            [command(), self.usage(), self.start],
            [command(cmd=MARKER + " && true"), self.usage()],
            [command(name="secret"), self.usage()],
            [command(), self.usage(), self.meta],
        ):
            self.write(*records)
            self.assertEqual(self.invoke(), UNKNOWN)
        self.start["payload"]["turn_id"] = "other"
        self.write(command(), self.usage())
        self.assertEqual(self.invoke(), UNKNOWN)

    def test_compaction_needs_new_call_and_measurement(self):
        for reset in (row("compacted"), row("event_msg", type="context_compacted")):
            self.write(command(), self.usage(), reset)
            self.assertEqual(self.invoke(), UNKNOWN)
            self.write(command("old"), self.usage(200000),
                       row("response_item", type="function_call_output", call_id="old"),
                       reset, command(), self.usage())
            self.assertIn("33.53%. Continue locally.", self.invoke())


if __name__ == "__main__":
    unittest.main()
