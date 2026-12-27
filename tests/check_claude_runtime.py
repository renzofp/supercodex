import json
import shutil
import subprocess
import unittest
from pathlib import Path

from test_claude_install import install_claude
from test_claude_pilot import pilot
from test_codex_install import AUTOMATIC, MANUAL, ROLES, snapshot


class ClaudeRuntimeTests(unittest.TestCase):
    def test_plugin_and_personal_discovery(self):
        executable = shutil.which("claude")
        self.assertIsNotNone(executable, "Claude Code CLI required")
        claude = Path(executable).absolute()
        with pilot() as (f, target, plugin):
            env = dict(f.env, CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC="1", DISABLE_AUTOUPDATER="1")
            before = {path: snapshot(path) for path in (target, f.repo, plugin)}

            def run(*args):
                result = subprocess.run(
                    [claude, *args], cwd=target, env=env, stdin=subprocess.DEVNULL,
                    capture_output=True, text=True, timeout=30,
                )
                self.assertEqual(result.returncode, 0, result.stderr or result.stdout)
                return result.stdout

            skills = {f"supercodex:{name}" for name in AUTOMATIC | MANUAL}
            agents = {f"supercodex:{name}" for name in ROLES}
            config = f.root / "personal"
            personal = config / "skills" / "supercodex"
            for path in (plugin, personal):
                args = ["--plugin-dir", plugin]
                if path == personal:
                    f.env["CLAUDE_CONFIG_DIR"] = env["CLAUDE_CONFIG_DIR"] = str(config)
                    install_claude(f)
                    args = []
                validation = json.loads(run("plugin", "validate", path, "--strict", "--json"))
                self.assertTrue(validation["success"], validation)
                self.assertCountEqual(validation["provides"]["skills"], skills)
                self.assertCountEqual(validation["provides"]["agents"], agents)
                output = run(*args, "-p", "--output-format", "stream-json", "--verbose",
                             "--no-session-persistence", "--strict-mcp-config",
                             "--tools", "Read,Glob,Grep,Agent", "--", "/context")
                events = [json.loads(line) for line in output.splitlines()]
                init = next(event for event in events if event.get("subtype") == "init")
                for key, expected in (("slash_commands", skills), ("skills", skills), ("agents", agents)):
                    names = [s for s in init[key] if s.startswith("supercodex:")]
                    self.assertCountEqual(names, expected, key)
                self.assertIn("context", init["slash_commands"])
                paths = [p["path"] for p in init["plugins"] if p["name"] == "supercodex"]
                self.assertEqual(paths, [str(path)])
                self.assertEqual(events[-1]["type"], "result")
                self.assertFalse(events[-1]["is_error"])
                self.assertIn("Context Usage", events[-1]["result"])
                for original, files in before.items():
                    self.assertEqual(snapshot(original), files)
                self.assertEqual(snapshot(path), before[plugin])


if __name__ == "__main__":
    unittest.main()
