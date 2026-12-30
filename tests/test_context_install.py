import hashlib
import os
from pathlib import Path
import shlex
import shutil
import stat
import subprocess
import sys
import tempfile
import tomllib
import unittest


SOURCE = Path(__file__).resolve().parents[1]


class ContextInstallTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name).resolve()
        self.repo = self.root / "source"
        self.source = self.repo / "hooks/context_usage.py"
        self.source.parent.mkdir(parents=True)
        for name in ("install.sh", "hooks/context_usage.py", "hooks/install_context.py"):
            shutil.copyfile(SOURCE / name, self.repo / name)
        self.home = self.root / "owner's $home"
        self.directory = self.home / "supercodex"
        self.config = self.home / "config.toml"

    def invoke(self, *options, success=True):
        env = {"HOME": str(self.root), "CODEX_HOME": str(self.home),
               "PATH": f"{Path(sys.executable).parent}:/usr/bin:/bin"}
        result = subprocess.run(
            ["/bin/bash", "install.sh", "--context-hook", *options], env=env,
            cwd=self.repo, capture_output=True, text=True, timeout=10,
        )
        self.assertEqual(result.returncode == 0, success, result.stderr)
        return result.stdout

    def script(self):
        return self.directory / f"context-{hashlib.sha256(self.source.read_bytes()).hexdigest()}.py"

    def test_preview_and_exclusive_options(self):
        self.assertIn(str(self.script().name), self.invoke("--dry-run"))
        for args in (("--claude",), ("--project", "."), ("--git-rules",), ("--yes",)):
            self.invoke(*args, success=False)
        self.assertEqual(list(self.root.iterdir()), [self.repo])

    def test_preserve_repeat_upgrade(self):
        self.home.mkdir()
        initial = (
            b'[features]\r\nhooks = true\r\n[[hooks.PreToolUse]]\r\nmatcher = "Bash"\r\n'
            b'hooks = [{type = "command", command = "jbcontext"}]\r\n'
            b'[hooks.state."existing:0:0"]\r\ntrusted_hash = "preserved"'
        )
        self.config.write_bytes(initial)
        self.config.chmod(0o640)
        self.invoke()
        installed = self.config.read_bytes()
        self.assertTrue(installed.startswith(initial))
        self.assertEqual(stat.S_IMODE(self.config.stat().st_mode), 0o640)
        self.assertEqual(stat.S_IMODE(self.directory.stat().st_mode), 0o700)
        script = self.script()
        self.assertEqual(stat.S_IMODE(script.stat().st_mode), 0o500)
        self.assertFalse(script.is_symlink())
        self.assertEqual(script.read_bytes(), self.source.read_bytes())
        previous, current = tomllib.loads(installed.decode())["hooks"]["PreToolUse"]
        self.assertEqual(previous["hooks"][0]["command"], "jbcontext")
        self.assertEqual(current["matcher"], "Bash")
        hook, = current["hooks"]
        self.assertEqual(hook["timeout"], 5)
        python, flag, path = shlex.split(hook["command"])
        self.assertTrue(Path(python).is_absolute())
        self.assertEqual((flag, path), ("-IB", str(script)))
        self.invoke()
        self.assertEqual(self.config.read_bytes(), installed)
        self.source.write_bytes(self.source.read_bytes() + b"\n")
        self.invoke()
        self.assertEqual(self.config.read_bytes(), installed.replace(script.name.encode(), self.script().name.encode()))
        self.assertTrue(script.exists())
        self.assertTrue(self.script().exists())

    def test_upgrade_homebrew_python(self):
        self.invoke()
        original = self.config.read_text()
        hook, = tomllib.loads(original)["hooks"]["PreToolUse"][0]["hooks"]
        executable = shlex.split(hook["command"])[0]
        old = "/opt/homebrew/Cellar/python@3.12/3.12.4_1/Frameworks/Python.framework/Versions/3.12/bin/python3.12"
        self.config.write_text(original.replace(shlex.quote(executable), old))
        self.invoke()
        self.assertEqual(self.config.read_text(), original)

    def test_refuse_modified_block(self):
        self.invoke()
        original = self.config.read_bytes()
        for edited in (original.replace(b"timeout = 5", b"timeout = 7"), original * 2, b"invalid"):
            self.config.write_bytes(edited)
            self.invoke(success=False)
            self.assertEqual(self.config.read_bytes(), edited)

    def test_refuse_symlinks_and_conflicts(self):
        self.home.mkdir()
        self.directory.mkdir(mode=0o700)
        for target in (self.script(), self.config):
            target.symlink_to(self.root / "elsewhere")
            self.invoke(success=False)
            self.assertTrue(target.is_symlink())
            target.unlink()
        self.script().write_text("conflict")
        self.invoke(success=False)
        self.assertEqual(self.script().read_text(), "conflict")
        self.assertFalse(self.config.exists())
