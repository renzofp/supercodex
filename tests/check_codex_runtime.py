import json
import os
import re
import shutil
import signal
import subprocess
import unittest
from pathlib import Path

from test_codex_install import AUTOMATIC, MANUAL, ROLES, fixture


def send(server, method, params, request_id=None):
    message = {"method": method, "params": params}
    if request_id is not None:
        message["id"] = request_id
    server.stdin.write(json.dumps(message) + "\n")
    server.stdin.flush()
    if request_id is None:
        return
    for line in server.stdout:
        reply = json.loads(line)
        if reply.get("id") == request_id:
            if "error" in reply:
                raise RuntimeError(reply["error"])
            return reply["result"]
    raise RuntimeError(f"Codex app-server stopped during {method}")


def list_skills(command, target, env):
    with subprocess.Popen([*command, "app-server", "--stdio"], cwd=target, env=env,
                          stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True,
                          start_new_session=True) as server:
        def timed_out(signum, frame):
            raise subprocess.TimeoutExpired(server.args, 30)

        try:
            previous = signal.signal(signal.SIGALRM, timed_out)
            try:
                signal.alarm(30)
                send(server, "initialize", {
                    "clientInfo": {"name": "supercodex_check", "version": "1.0.0"},
                    "capabilities": {"experimentalApi": True},
                }, 1)
                send(server, "initialized", {})
                result = send(server, "skills/list", {"cwds": [str(target)], "forceReload": True}, 2)
                server.stdin.close()
            finally:
                signal.alarm(0)
                signal.signal(signal.SIGALRM, previous)
            server.wait(timeout=5)
        except BaseException:
            try:
                os.killpg(server.pid, signal.SIGKILL)
            except ProcessLookupError:
                pass
            except PermissionError:
                if server.poll() is None:
                    raise
            raise
        return result


class CodexRuntimeTests(unittest.TestCase):
    def test_discovery(self):
        executable = shutil.which("codex")
        self.assertIsNotNone(executable, "Codex CLI required")
        command = [Path(executable).absolute(), "-c", "check_for_update_on_startup=false",
                   "-c", 'cli_auth_credentials_store="file"']
        with fixture() as f:
            f.install()
            target = f.root / "target"
            target.mkdir()
            prompt = subprocess.run([*command, "debug", "prompt-input", "What is this project?"],
                                    cwd=target, env=f.env, stdin=subprocess.DEVNULL,
                                    stdout=subprocess.PIPE, check=True, timeout=30)
            messages = json.loads(prompt.stdout)
            text = "\n".join(part["text"] for message in messages if message["type"] == "message"
                             for part in message["content"] if "text" in part)
            guide = (f.codex / "AGENTS.md").read_text().strip()
            self.assertTrue(guide)
            self.assertIn(guide, text)
            alias, = re.findall(rf"^- `(r\d+)` = `{re.escape(str(f.skills))}`$", text, re.MULTILINE)
            entries = [line for line in text.splitlines() if f"(file: {alias}/" in line]
            self.assertCountEqual(entries, [f"- {name}: (file: {alias}/{name}/SKILL.md)"
                                            for name in AUTOMATIC])
            spawn, = (sub for message in messages for tool in message.get("tools", [])
                      for sub in tool.get("tools", []) if sub.get("name") == "spawn_agent")
            roles = spawn["parameters"]["properties"]["agent_type"]["description"].splitlines()
            for name in ROLES:
                self.assertIn(f"{name}: {{", roles)

            data, = list_skills(command, target, f.env)["data"]
            self.assertEqual(data["errors"], [])
            users = [s for s in data["skills"] if s["scope"] == "user"]
            self.assertCountEqual(
                [(s["name"], s["path"], s["enabled"]) for s in users],
                [(name, str((f.skills / name / "SKILL.md").resolve(strict=True)), True)
                 for name in AUTOMATIC | MANUAL],
            )


if __name__ == "__main__":
    unittest.main()
