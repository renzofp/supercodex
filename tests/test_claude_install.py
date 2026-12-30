import hashlib
import json
import os
import shlex
import subprocess
import sys
import unittest
from contextlib import contextmanager
from pathlib import Path

import yaml

import test_codex_install
from test_codex_install import AUTOMATIC, MANUAL, ROLES, fixture, snapshot


@contextmanager
def claude_fixture(*, default=False, profile="claude"):
    with fixture() as f:
        if default:
            del f.env["CLAUDE_CONFIG_DIR"]
        else:
            f.env["CLAUDE_CONFIG_DIR"] = str(f.root / profile)
        f.claude = Path(f.env.get("CLAUDE_CONFIG_DIR", f.home / ".claude"))
        f.plugin = f.claude / "skills/supercodex"
        f.state = f.claude / ".supercodex.json"
        yield f


def install_claude(f, *args, check=True):
    for key in ("HOME", "CLAUDE_CONFIG_DIR", "CODEX_HOME", "XDG_CONFIG_HOME",
                "GIT_CONFIG_GLOBAL", "TMPDIR"):
        if key in f.env:
            Path(f.env[key]).resolve().relative_to(f.root)
    f.repo.resolve().relative_to(f.root)
    for path in f.root.rglob("*"):
        if path.is_symlink():
            path.resolve().relative_to(f.root)
    env = dict(f.env, PYTHONNOUSERSITE="1", PYTHONDONTWRITEBYTECODE="1")
    env["PATH"] = os.pathsep.join((str(f.root / "bin"), str(Path(sys.executable).parent), f.env["PATH"]))
    env["PYTHONPATH"] = os.pathsep.join((str(f.root / "inject"), str(Path(yaml.__file__).resolve().parents[1])))
    return subprocess.run(
        ["/bin/bash", "install.sh", *(args or ("--claude",))],
        cwd=f.repo, env=env, check=check, capture_output=True, text=True, timeout=30,
    )


def block_command(f, name):
    path = f.root / "bin" / name
    path.parent.mkdir(exist_ok=True)
    path.write_text('echo called > "$HOME/unexpected-command"\nexit 90\n')
    path.chmod(0o700)


def inject(f, source, module="sitecustomize"):
    directory = f.root / "inject"
    directory.mkdir(exist_ok=True)
    (directory / f"{module}.py").write_text(source)


def detect_staging(f):
    inject(f, """
import sys
from pathlib import Path

def audit(event, args):
    if event == "os.mkdir" and Path(args[0]).name == ".supercodex-update":
        Path("staging-attempt").touch()

sys.addaudithook(audit)
""")


class ClaudeInstallTests(unittest.TestCase):
    def assert_rejected(self, f, *args, before_staging=True):
        if before_staging:
            detect_staging(f)
        before = snapshot(f.root)
        result = install_claude(f, *args, check=False)
        self.assertNotEqual(result.returncode, 0, result.stdout)
        self.assertTrue(result.stderr)
        self.assertEqual(snapshot(f.root), before)
        return result.stderr

    def assert_plugin(self, f):
        self.assertEqual({p.name for p in (f.plugin / "skills").iterdir()}, AUTOMATIC | MANUAL)
        self.assertEqual({p.stem for p in (f.plugin / "agents").glob("*.md")}, ROLES.keys())
        state = json.loads(f.state.read_text())
        self.assertEqual(state["checkout"], str(f.repo))
        self.assertEqual(state["files"], {
            str(path): hashlib.sha256(data).hexdigest()
            for path, data in snapshot(f.plugin).items() if data is not None
        })
        self.assertIn(str(f.repo / "context/SKILL.md"), (f.plugin / "skills/context/SKILL.md").read_text())
        self.assertFalse((f.claude / ".supercodex-update").exists())

    def test_default_install_and_repeat_without_git(self):
        with claude_fixture(default=True) as f:
            block_command(f, "git")
            f.claude.mkdir()
            (f.claude / "settings.json").write_text('{"theme":"dark"}')
            (f.claude / "skills/other").mkdir(parents=True)
            before = snapshot(f.root)
            result = install_claude(f)
            self.assertIn(".supercodex/handoffs/", result.stderr)
            self.assertIn("staged", result.stderr)
            self.assert_plugin(f)
            installed = snapshot(f.root)
            self.assertEqual({
                p: data for p, data in installed.items()
                if not (f.root / p).is_relative_to(f.plugin) and f.root / p != f.state
            }, before)
            detect_staging(f)
            before_repeat = snapshot(f.root)
            install_claude(f)
            self.assertEqual(snapshot(f.root), before_repeat)

    def test_checkout_python_preferred_without_activation(self):
        with claude_fixture() as f:
            block_command(f, "python3")
            local = f.repo / ".venv/bin/python"
            local.parent.mkdir(parents=True)
            local.write_text(f'exec {shlex.quote(sys.executable)} "$@"\n')
            local.chmod(0o700)
            target = f.root / "workspace"
            target.mkdir()
            for flags in ((), ("--claude",)):
                install_claude(f, *flags, "--project", str(target), "--dry-run")
            install_claude(f)
            self.assert_plugin(f)
            self.assertFalse((f.home / "unexpected-command").exists())
            local.unlink()
            self.assertIn("Incomplete Supercodex .venv", self.assert_rejected(f))

    def test_both_orders(self):
        codex = test_codex_install.CodexInstallTests()
        for first in ("claude", "codex"):
            with self.subTest(first=first), claude_fixture(profile="separate Claude") as f:
                if first == "claude":
                    install_claude(f)
                    original = snapshot(f.claude)
                local = f.repo / ".venv/bin/python"
                local.parent.mkdir(parents=True)
                local.write_text('echo called > "$HOME/unexpected-command"\nexit 90\n')
                local.chmod(0o700)
                conflict = f.skills / "help"
                conflict.parent.mkdir(parents=True)
                conflict.symlink_to(f.home)
                before = snapshot(f.root)
                result = f.install(check=False)
                self.assertEqual(result.returncode, 1)
                self.assertEqual(result.stderr, f"Existing path needs review: {conflict}\n")
                self.assertEqual(snapshot(f.root), before)
                conflict.unlink()
                codex.assert_install(f)
                rules = f.codex / "rules/git.rules"
                self.assertFalse(os.path.lexists(rules))
                codex.assert_install(f, git_rules=True)
                self.assertEqual(os.readlink(rules), str(f.repo / "rules/git.rules"))
                self.assertFalse((f.home / "unexpected-command").exists())
                if first == "claude":
                    self.assertEqual(snapshot(f.claude), original)
                else:
                    self.assertFalse(f.claude.exists())
                local.unlink()
                local.parent.rmdir()
                local.parent.parent.rmdir()
                paths = (f.home, f.codex, f.root / "xdg", f.repo)
                before = [snapshot(path) for path in paths]
                install_claude(f)
                self.assertEqual([snapshot(path) for path in paths], before)
                self.assertEqual(f.config.read_text(), f.git_settings)
                self.assertEqual(f.ignore.read_text(), ".supercodex/handoffs/\n")
                self.assert_plugin(f)

    def test_invalid_scope_rejected_before_dispatch(self):
        with claude_fixture() as f:
            block_command(f, "git")
            block_command(f, "python3")
            for args in (
                ("--project",), ("--project", ""), ("--project", "--claude"),
                ("--project", ".", "--project", "."), ("--dry-run",), ("--yes",),
                ("--git-rules", "--project", "."), ("--project", ".", "--git-rules"),
                ("--project", ".", "--unknown"), ("--unknown",),
            ):
                for host in ((), ("--claude",)):
                    with self.subTest(host=host, args=args):
                        self.assertIn("Usage", self.assert_rejected(f, *host, *args))

    def test_mixed_options_and_missing_dependencies(self):
        with claude_fixture() as f:
            block_command(f, "git")
            for flags in (("--git-rules",), ("--unknown",), ("--claude",)):
                self.assert_rejected(f, "--claude", *flags)
                self.assert_rejected(f, *flags, "--claude")
            inject(f, 'raise ModuleNotFoundError("No module named yaml")\n', "yaml")
            self.assertIn("PyYAML", self.assert_rejected(f))
        with claude_fixture() as f:
            inject(f, "import sys\nsys.version_info = (3, 10, 0)\n")
            self.assertIn("3.11", self.assert_rejected(f, before_staging=False))
        with claude_fixture() as f:
            (f.repo / "third-party-skills/LICENSE").unlink()
            self.assertIn("LICENSE", self.assert_rejected(f))
        with claude_fixture() as f:
            (f.repo / "third-party-skills/grilling/INTERVIEW.md").unlink()
            self.assertIn("INTERVIEW.md", self.assert_rejected(f))

    def test_retired_skills_removed_on_update(self):
        with claude_fixture() as f:
            for name in ("recheck", "grilling"):
                directory = f.repo / name
                (directory / "agents").mkdir(parents=True)
                (directory / "SKILL.md").write_text(f"---\nname: {name}\ndescription: Legacy skill\n---\n")
                (directory / "agents/openai.yaml").write_text("{}\n")
            install_claude(f)
            for name in ("recheck", "grilling"):
                self.assertTrue((f.plugin / "skills" / name / "SKILL.md").is_file())
                (f.repo / name).rename(f.root / name)
            install_claude(f)
            self.assert_plugin(f)

    def test_update_and_checkout_move(self):
        with claude_fixture(profile="custom profile") as f:
            install_claude(f)
            role = f.repo / "agents/backend.toml"
            role.write_text(role.read_text().replace('description = "', 'description = "Updated '))
            install_claude(f)
            self.assertIn("Updated ", (f.plugin / "agents/backend.md").read_text())
            f.repo = f.repo.rename(f.root / "new checkout")
            install_claude(f)
            self.assert_plugin(f)

    def test_unsafe_roots(self):
        for target in ("codex", "codex/sub", "home/.agents/skills", "home/.codex", "source checkout"):
            with self.subTest(target=target), claude_fixture() as f:
                f.env["CLAUDE_CONFIG_DIR"] = str(f.root / target)
                self.assert_rejected(f)
        with claude_fixture() as f:
            f.env["CODEX_HOME"] = str(f.claude / "nested")
            self.assert_rejected(f)

    def test_redirected_paths(self):
        for source, target in (
            ("claude", "codex"), ("codex", "claude"),
            ("claude/skills", "home/.agents/skills"), ("home/.agents/skills", "claude/skills"),
            ("claude/skills/supercodex", "other"), ("claude/.supercodex.json", "other"),
        ):
            with self.subTest(source=source), claude_fixture() as f:
                link = f.root / source
                link.parent.mkdir(parents=True, exist_ok=True)
                (f.root / target).mkdir(parents=True, exist_ok=True)
                link.symlink_to(f.root / target)
                self.assert_rejected(f)

    def test_redirected_default_profile(self):
        with claude_fixture() as f:
            link = f.home / ".claude"
            link.symlink_to(f.plugin)
            self.assertIn(str(link), self.assert_rejected(f))
        with claude_fixture() as f:
            (f.home / ".claude").symlink_to(f.claude)
            install_claude(f)
            self.assert_plugin(f)

    def test_discovery_link_to_home(self):
        with claude_fixture() as f:
            f.skills.mkdir(parents=True)
            link = f.skills / "team"
            link.symlink_to(f.home)
            self.assertIn(str(link), self.assert_rejected(f))

    def test_shared_checkout(self):
        with claude_fixture() as f:
            shared = f.root / "shared"
            (shared / "references").mkdir(parents=True)
            f.repo = f.repo.rename(shared / "supercodex")
            (shared / "references/workflows").symlink_to(f.repo)
            f.skills.mkdir(parents=True)
            (f.skills / "team").symlink_to(shared)
            install_claude(f)
            self.assert_plugin(f)

    def test_dangling_aliases_to_managed_files(self):
        for source, target in (
            ("home/.agents/skills/custom/SKILL.md", "skills/context/SKILL.md"),
            ("home/.agents/skills/custom/agents/openai.yaml", "agents/backend.md"),
            ("home/.agents/skills/team/supercodex", "skills"),
            ("home/.agents/skills/custom/references/guide.md", "agents/backend.md"),
            ("codex/skills/team/addon", "skills/attack"),
            ("claude/commands/existing.md", "skills/attack/SKILL.md"),
            ("claude/agents/team/custom.md", "agents/backend.md"),
            ("claude/rules/team/always.md", "skills/attack/SKILL.md"),
            ("claude/settings.json", None),
            ("codex/config.toml", None),
            ("codex/agents.md", "agents/backend.md"),
        ):
            with self.subTest(source=source), claude_fixture() as f:
                link = f.root / source
                link.parent.mkdir(parents=True)
                link.symlink_to(f.plugin / target if target else f.state)
                self.assert_rejected(f)

    def test_linked_skill_group(self):
        for group in ("team", "team/bundle"):
            with self.subTest(group=group), claude_fixture() as f:
                shared = f.root / "shared/pack"
                shared.mkdir(parents=True)
                link = f.skills / group
                link.parent.mkdir(parents=True)
                link.symlink_to(shared)
                (shared / "supercodex").symlink_to(f.plugin / "skills")
                self.assertIn("overlaps protected path", self.assert_rejected(f))

    def test_linked_skill_aliases_before_update(self):
        for relative in ("references/guide.md", "agents/openai.yaml"):
            with self.subTest(relative=relative), claude_fixture() as f:
                install_claude(f)
                f.repo = f.repo.rename(f.root / "new checkout")
                other = f.root / "shared"
                link = other / relative
                link.parent.mkdir(parents=True)
                (other / "SKILL.md").write_text("Shared workflow")
                f.skills.mkdir(parents=True)
                (f.skills / "custom").symlink_to(other)
                link.symlink_to(f.plugin / "agents/backend.md")
                self.assertIn("overlaps protected path", self.assert_rejected(f))

    def test_unrelated_shared_skill(self):
        with claude_fixture(default=True) as f:
            other = f.claude / "skills/other"
            other.mkdir(parents=True)
            (other / "SKILL.md").write_text("Shared workflow")
            f.skills.mkdir(parents=True)
            link = f.skills / "custom"
            link.symlink_to(other)
            (other / "loop").symlink_to(f.skills)
            install_claude(f)
            self.assert_plugin(f)
            self.assertEqual(os.readlink(link), str(other))
            self.assertEqual((link / "SKILL.md").read_text(), "Shared workflow")

    def test_unreadable_discovery_directory(self):
        with claude_fixture() as f:
            blocked = f.skills / "custom/references"
            blocked.mkdir(parents=True)
            detect_staging(f)
            with (f.root / "inject/sitecustomize.py").open("a") as output:
                output.write(f"""
def deny(event, args):
    if event in ("os.listdir", "os.scandir") and args[0] == {str(blocked)!r}:
        raise PermissionError("blocked references")

sys.addaudithook(deny)
""")
            self.assertIn("blocked references", self.assert_rejected(f, before_staging=False))

    def test_conflicts_before_staging(self):
        for conflict in ("unowned", "edited", "extra", "lock", "hardlink", "symlink"):
            with self.subTest(conflict=conflict), claude_fixture() as f:
                install_claude(f)
                role = f.plugin / "agents/backend.md"
                if conflict == "unowned":
                    f.state.unlink()
                elif conflict == "edited":
                    role.write_text("local changes")
                elif conflict == "extra":
                    (f.plugin / ".hidden").touch()
                elif conflict == "lock":
                    (f.claude / ".supercodex-update").mkdir()
                elif conflict == "hardlink":
                    (f.root / "other").hardlink_to(role)
                else:
                    role.symlink_to(role.rename(f.root / "other"))
                self.assert_rejected(f)

    def test_damaged_staged_file_preserves_existing_install(self):
        with claude_fixture() as f:
            install_claude(f)
            f.repo = f.repo.rename(f.root / "moved")
            with (f.repo / "claude/generate.py").open("a") as output:
                output.write("""
original = write_plugin

def write_plugin(destination, files):
    original(destination, files)
    (destination / "agents/backend.md").write_text("truncated")
""")
            self.assertIn("backend.md", self.assert_rejected(f, before_staging=False))

    def test_changed_file_at_publication_rolls_back(self):
        for target in ("next/agents/backend.md", "state.json"):
            with self.subTest(target=target), claude_fixture() as f:
                install_claude(f)
                f.repo = f.repo.rename(f.root / "moved")
                inject(f, f"""
import sys
from pathlib import Path

def damage(event, args):
    if event == "os.rename" and Path(args[0]).name == "next" and Path(args[1]).name == "supercodex":
        (Path(args[0]).parent / "{target}").write_text("truncated")

sys.addaudithook(damage)
""")
                self.assertIn(Path(target).name, self.assert_rejected(f, before_staging=False))

    def test_interrupted_publication_and_rollback(self):
        for failure in ('raise OSError("injected failure")', 'os._exit(87)'):
            with self.subTest(failure=failure), claude_fixture() as f:
                install_claude(f)
                original = snapshot(f.claude)
                f.repo = f.repo.rename(f.root / "moved")
                inject(f, f"""
import os
import sys
from pathlib import Path

def fail_publication(event, args):
    if event == "os.rename" and Path(args[1]).name == ".supercodex.json":
        {failure}

sys.addaudithook(fail_publication)
""")
                result = install_claude(f, check=False)
                self.assertNotEqual(result.returncode, 0)
                (f.root / "inject/sitecustomize.py").unlink()
                if failure.startswith("raise"):
                    self.assertIn("injected failure", result.stderr)
                else:
                    self.assertEqual(result.returncode, 87)
                    self.assert_rejected(f)
                    update = f.claude / ".supercodex-update"
                    f.plugin.rename(f.root / "interrupted")
                    (update / "previous").rename(f.plugin)
                    update.rename(f.root / "saved update")
                self.assertEqual(snapshot(f.claude), original)
                install_claude(f)
                self.assert_plugin(f)


if __name__ == "__main__":
    unittest.main()
