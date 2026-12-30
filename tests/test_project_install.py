import subprocess
import unittest
from pathlib import Path

from test_claude_install import inject, install_claude
from test_codex_install import ADAPTATIONS, AUTOMATIC, MANUAL, ROLES, fixture, snapshot


HOSTS = ("codex", "claude")


def git(f, root, *args):
    return subprocess.run(["git", *args], cwd=root, env=f.env, check=True, capture_output=True).stdout


def init(f, root, *args):
    root.mkdir(parents=True, exist_ok=True)
    git(f, root, "init", "-q", *args)


def mtimes(root):
    return {p: p.lstat().st_mtime_ns for p in root.rglob("*") if p.is_symlink() or p.is_file()}


class ProjectInstallTests(unittest.TestCase):
    def install(self, f, project, host, *flags, reject=False):
        project.resolve(strict=True).relative_to(f.root)
        before = snapshot(f.root)
        args = ("--claude",) if host == "claude" else ()
        result = install_claude(f, *args, "--project", str(project), *flags, check=False)
        self.assertEqual(result.returncode == 0, not reject, result.stdout + result.stderr)
        after = snapshot(f.root)
        if reject or "--dry-run" in flags:
            self.assertEqual(after, before)
        else:
            for path in before.keys() | after.keys():
                if not (f.root / path).is_relative_to(project):
                    self.assertEqual(before.get(path, False), after.get(path, False), path)
        return result.stdout + result.stderr

    def assert_installed(self, f, target, host):
        self.assertTrue((target / f".{host}/.supercodex.json").is_file())
        if host == "codex":
            skills = target / ".agents/skills"
            agents = target / ".codex/agents"
            for name in AUTOMATIC | MANUAL:
                base = f.repo / "third-party-skills" if name in ADAPTATIONS else f.repo
                self.assertTrue((skills / name).is_symlink())
                self.assertEqual((skills / name).resolve(strict=True), base / name)
            for name in ROLES:
                role = agents / f"{name}.toml"
                self.assertFalse(role.is_symlink())
                self.assertEqual(role.read_bytes(), (f.repo / "agents" / role.name).read_bytes())
            workflow = (skills / "grill-me/SKILL.md").resolve(strict=True)
        else:
            plugin = target / ".claude/skills/supercodex"
            self.assertEqual({p.name for p in (plugin / "skills").iterdir()}, AUTOMATIC | MANUAL)
            self.assertEqual({p.stem for p in (plugin / "agents").glob("*.md")}, ROLES.keys())
            workflow = f.repo / "third-party-skills/grill-me/SKILL.md"
            self.assertIn(str(workflow), (plugin / "skills/grill-me/SKILL.md").read_text())
        self.assertIn("../grilling/INTERVIEW.md", workflow.read_text())
        self.assertTrue((workflow.parent / "../grilling/INTERVIEW.md").is_file())

    def test_preview_install_repeat_and_discover_new_repositories(self):
        with fixture() as f:
            root = f.root / "personal workspace"
            repo = root / "service/current"
            init(f, root)
            init(f, repo)
            nested = repo / "nested"
            init(f, nested, "--separate-git-dir", str(f.root / "git metadata"))
            info = f.root / "git metadata/info"
            info.mkdir(exist_ok=True)
            (info / "exclude").write_text("/.agents/\n/.codex/\n/.claude/\n/AGENTS.md\n/CLAUDE.md\n")
            skipped = [root / directory / "child" for directory in
                       ("vendor", "node_modules", "dist", "__pycache__", ".hidden", ".git")]
            external = f.root / "external"
            for path in [*skipped, external]:
                (path / ".git").mkdir(parents=True)
            (root / "linked").symlink_to(external)
            local = repo / ".agents/skills/local/SKILL.md"
            local.parent.mkdir(parents=True)
            local.write_text("Local validation\n")
            limits = repo / ".codex/config.toml"
            limits.parent.mkdir()
            limits.write_text("[agents]\nmax_threads = 3\n")
            for name in ("AGENTS.override.md", "CLAUDE.md"):
                (repo / name).write_text("Local policy\n")
            for host in HOSTS:
                preview = self.install(f, root, host, "--dry-run")
                self.assertIn(str(nested), preview)
                for path in skipped:
                    self.assertNotIn(str(path.parent), preview)
                self.assertNotIn(str(root / "linked"), preview)
                self.install(f, root, host, "--yes")
                for target in (root, repo, nested):
                    self.assert_installed(f, target, host)
                for path in skipped:
                    self.assertEqual(snapshot(path), {Path(".git"): None})
                before = mtimes(root)
                self.install(f, root, host, "--yes")
                self.assertEqual(before, mtimes(root))
            self.assertEqual(local.read_text(), "Local validation\n")
            self.assertEqual(limits.read_text(), "[agents]\nmax_threads = 3\n")
            for name in ("AGENTS.override.md", "CLAUDE.md"):
                text = (repo / name).read_text()
                self.assertEqual(text, "Local policy\n")
            new = root / "new"
            init(f, new)
            for host in HOSTS:
                self.install(f, root, host, "--yes")
                self.assert_installed(f, new, host)

    def test_local_excludes_preserve_status_and_user_files(self):
        with fixture() as f:
            repo = f.root / "clean repo"
            init(f, repo)
            exclude = repo / ".git/info/exclude"
            exclude.write_bytes(b"/my-local-file")
            status = ("status", "--porcelain", "-uall")
            before = git(f, repo, *status)
            for host in HOSTS:
                self.install(f, repo, host, "--dry-run")
                self.install(f, repo, host, "--yes")
                self.assertEqual(git(f, repo, *status), before)
                self.assert_installed(f, repo, host)
            self.assertTrue(exclude.read_bytes().startswith(b"/my-local-file\n"))
            for name in (".codex/config.toml", ".agents/skills/custom", ".claude/settings.json"):
                (repo / name).write_text("personal")
                self.assertIn(name.encode(), git(f, repo, *status))
            before = mtimes(repo)
            for host in HOSTS:
                self.install(f, repo, host, "--yes")
            self.assertEqual(before, mtimes(repo))

    def test_preserve_index_and_edited_guides(self):
        with fixture() as f:
            repo = f.root / "project"
            init(f, repo)
            for host, name in zip(HOSTS, ("AGENTS.md", "CLAUDE.md")):
                guide = repo / name
                guide.write_bytes(b"original\n")
                git(f, repo, "add", name)
                guide.write_bytes(b"my edits\n")
                before = git(f, repo, "status", "--porcelain", "-uall")
                self.install(f, repo, host, "--yes")
                self.assertEqual(guide.read_bytes(), b"my edits\n")
                self.assertEqual(git(f, repo, "status", "--porcelain", "-uall"), before)
                self.assertNotIn(b"/" + name.encode() + b"\n", (repo / ".git/info/exclude").read_bytes())

    def test_migrate_only_exact_legacy_suffix(self):
        with fixture() as f:
            repo = f.root / "project"
            init(f, repo)
            for host, name in zip(HOSTS, ("AGENTS.md", "CLAUDE.md")):
                guide = repo / name
                self.install(f, repo, host, "--yes")
                policy = guide.read_bytes()
                original = b"original\n"
                guide.write_bytes(original)
                git(f, repo, "add", "-f", name)
                edited = original if host == "codex" else b"changed\n"
                guide.write_bytes(edited + b"\n\n" + policy)
                self.install(f, repo, host, "--yes")
                expected = original if host == "codex" else edited + b"\n\n" + policy
                self.assertEqual(guide.read_bytes(), expected)
                self.assertEqual(git(f, repo, "show", ":" + name), original)

    def test_refuse_redirected_exclude_and_staged_output(self):
        with fixture() as f:
            repo = f.root / "project"
            init(f, repo)
            exclude = repo / ".git/info/exclude"
            exclude.unlink(missing_ok=True)
            exclude.symlink_to(f.ignore)
            self.install(f, repo, "codex", "--yes", reject=True)
            exclude.unlink()
            self.install(f, repo, "codex", "--yes")
            git(f, repo, "add", "-f", ".agents/skills/help")
            self.install(f, repo, "codex", "--yes", reject=True)

    def test_customized_guide_becomes_visible(self):
        with fixture() as f:
            repo = f.root / "project"
            init(f, repo)
            self.install(f, repo, "codex", "--yes")
            guide = repo / "AGENTS.md"
            guide.write_text("Personal instructions")
            self.install(f, repo, "codex", "--yes")
            self.assertEqual(guide.read_text(), "Personal instructions")
            self.assertIn(b"?? AGENTS.md", git(f, repo, "status", "--porcelain"))

    def test_ignore_override_rolls_back(self):
        with fixture() as f:
            repo = f.root / "project"
            init(f, repo)
            (repo / ".gitignore").write_text("!/AGENTS.md\n")
            result = self.install(f, repo, "codex", "--yes", reject=True)
            self.assertIn("Git still reports", result)
            child = repo / "child"
            child.mkdir()
            self.install(f, child, "codex", "--yes", reject=True)

    def test_global_or_unknown_flags_rejected_before_writes(self):
        with fixture() as f:
            project = f.root / "project"
            project.mkdir()
            for host in HOSTS:
                for flag in ("--git-rules", "--unknown"):
                    self.install(f, project, host, "--yes", flag, reject=True)

    def test_nested_conflict_blocks_entire_scope(self):
        for host, name in (("codex", ".agents/skills/inspect"), ("claude", ".claude/skills/supercodex")):
            with self.subTest(host=host), fixture() as f:
                project = f.root / "workspace"
                child = project / "child"
                init(f, child)
                foreign = child / name
                foreign.mkdir(parents=True)
                self.install(f, project, host, "--yes", reject=True)
                foreign.rmdir()
                foreign.parent.rmdir()
                foreign.parent.symlink_to(f.home)
                self.install(f, project, host, "--yes", reject=True)

    def test_modified_managed_files_block_reinstall(self):
        for host, name in (("codex", ".codex/agents/backend.toml"),
                           ("claude", ".claude/skills/supercodex/agents/backend.md")):
            with self.subTest(host=host), fixture() as f:
                project = f.root / "project"
                project.mkdir()
                self.install(f, project, host, "--yes")
                (project / name).write_text("Local edits\n")
                self.install(f, project, host, "--yes", reject=True)

    def test_install_in_source_checkout(self):
        with fixture() as f:
            for host in HOSTS:
                self.install(f, f.repo, host, "--yes")
                self.assert_installed(f, f.repo, host)

    def test_unrecognized_interrupted_update_is_preserved(self):
        for host in HOSTS:
            with self.subTest(host=host), fixture() as f:
                project = f.root / "project"
                lock = project / f".{host}/.supercodex-update"
                lock.mkdir(parents=True)
                (lock / "unknown").write_text("Pending recovery\n")
                self.install(f, project, host, "--yes", reject=True)

    def test_redirected_global_profile(self):
        for host in HOSTS:
            with self.subTest(host=host), fixture() as f:
                root = f.root / "workspace"
                (root / f".{host}").mkdir(parents=True)
                (f.home / f".{host}").symlink_to(root / f".{host}")
                self.install(f, root, host, "--yes", reject=True)

    def test_incomplete_checkout(self):
        for missing in ("third-party-skills/grilling/INTERVIEW.md", "agents/backend.toml"):
            with self.subTest(missing=missing), fixture() as f:
                (f.repo / missing).unlink()
                target = f.root / "workspace"
                target.mkdir()
                for host in HOSTS:
                    self.install(f, target, host, "--yes", reject=True)

    def test_roll_back_after_second_project_fails(self):
        with fixture() as f:
            root = f.root / "workspace"
            init(f, root / "second")
            (root / "AGENTS.md").write_text("Preserve this guide")
            inject(f, """
import sys
from pathlib import Path

def interrupt(event, args):
    if event == "os.rename" and Path(args[1]).parts[-2:] == ("second", "AGENTS.md"):
        raise OSError("Simulated publication failure")

sys.addaudithook(interrupt)
""")
            result = self.install(f, root, "codex", "--yes", reject=True)
            self.assertIn("Simulated publication failure", result)

    def test_relocate_source(self):
        with fixture() as f:
            project = f.root / "project"
            project.mkdir()
            for host in HOSTS:
                self.install(f, project, host, "--yes")
            f.repo = f.repo.rename(f.root / "new checkout")
            for host in HOSTS:
                self.install(f, project, host, "--yes")
                self.assert_installed(f, project, host)


if __name__ == "__main__":
    unittest.main()
