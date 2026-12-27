import hashlib
import os
import shutil
import subprocess
import tempfile
import unittest
from contextlib import contextmanager
from pathlib import Path


SOURCE = Path(__file__).resolve().parents[1]
AUTOMATIC = {
    "context", "correct", "domain-modeling", "explain", "help",
    "inspect", "plan", "review", "suggest",
}
MANUAL = {
    "attack", "grill-me", "grill-with-docs", "overnight", "validate", "validation-skills",
}
ADAPTATIONS = {"correct", "domain-modeling", "grill-me", "grill-with-docs"}
ROLES = {
    "architect": "b995ea43551c1aa66d86d2b3134ee35d1dcbc785",
    "backend": "5005452e82c6911a320c423ba7c7c5825eb3a34e",
    "behavior_validator": "41a198fbdd8600bbd043946e48a738cdcb828d8c",
    "change_auditor": "61112f956fe1cd45f32bdda4bead81b94671b0ac",
    "debugger": "745c1ab791ae318a4202eaf8d731a236be948c4b",
    "frontend": "033bc0a3a9fa3011d700b21f2c8841b4b0100e95",
    "security_reviewer": "45276fcd70440927dd2132db3bc29426b61c5a0f",
}


class InstallerFixture:
    def __init__(self, root):
        self.root = root
        self.repo = root / "source checkout"
        self.home = root / "home"
        self.skills = self.home / ".agents/skills"
        self.linus = root / "fake linus"
        self.ignore = root / "custom excludes"
        self.config = root / "gitconfig"
        self.git_settings = f'[core]\n    excludesFile = "{self.ignore}"\n'
        self.env = {
            "PATH": "/usr/bin:/bin",
            "LC_ALL": "C",
            "HOME": str(self.home),
            "CODEX_HOME": str(root / "codex"),
            "CLAUDE_CONFIG_DIR": str(root / "claude"),
            "XDG_CONFIG_HOME": str(root / "xdg"),
            "GIT_CONFIG_GLOBAL": str(self.config),
            "GIT_CONFIG_NOSYSTEM": "1",
            "GIT_CONFIG_COUNT": "0",
            "TMPDIR": str(root / "tmp"),
        }
        (root / "tmp").mkdir()
        self.home.mkdir()
        agreements = self.linus / "docs/agents/working-agreements.md"
        agreements.parent.mkdir(parents=True)
        agreements.write_text("Fixture agreements\n")
        self.config.write_text(self.git_settings)
        for pattern in (
            "README.md", "claude/*.py",
            "install.sh", "rules/git.rules", "instructions/*.md", "agents/*.toml",
            "[!.]*/SKILL.md", "[!.]*/agents/openai.yaml", "third-party-skills/LICENSE",
            "third-party-skills/correct/LICENSE", "third-party-skills/*/*.md",
            "third-party-skills/*/agents/openai.yaml",
        ):
            for source in SOURCE.glob(pattern):
                source.resolve(strict=True).relative_to(SOURCE)
                target = self.repo / source.relative_to(SOURCE)
                target.parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(source, target)

    @property
    def codex(self):
        return Path(self.env.get("CODEX_HOME") or Path(self.env["HOME"]) / ".codex")

    @property
    def agents(self):
        return self.codex / "agents"

    def install(self, *, linus=False, git_rules=False, check=True):
        self.repo.resolve().relative_to(self.root)
        self.codex.resolve().relative_to(self.root)
        for key in ("HOME", "CLAUDE_CONFIG_DIR", "XDG_CONFIG_HOME",
                    "GIT_CONFIG_GLOBAL", "TMPDIR"):
            Path(self.env[key]).resolve().relative_to(self.root)
        for path in self.root.rglob("*"):
            if path.is_symlink():
                path.resolve().relative_to(self.root)
        if Path(self.env["GIT_CONFIG_GLOBAL"]).read_text() != self.git_settings:
            raise ValueError("Unexpected Git configuration")
        excludes = subprocess.run(
            ["git", "-C", "/", "config", "--includes", "--path", "--get", "core.excludesFile"],
            cwd=self.repo, env=self.env, check=True, capture_output=True, timeout=10,
        )
        if excludes.stdout != os.fsencode(self.ignore) + b"\n":
            raise ValueError("Unexpected Git excludes file")
        args = ["/bin/bash", "install.sh"]
        if linus:
            self.linus.resolve().relative_to(self.root)
            args.extend(["--linus", str(self.linus)])
        if git_rules:
            args.append("--git-rules")
        return subprocess.run(args, cwd=self.repo, env=self.env, check=check,
                              capture_output=True, text=True, timeout=30)


@contextmanager
def fixture():
    with tempfile.TemporaryDirectory(prefix="supercodex-", dir="/tmp") as directory:
        yield InstallerFixture(Path(directory).resolve())


def snapshot(root):
    return {
        path.relative_to(root): os.readlink(path) if path.is_symlink()
        else path.read_bytes() if path.is_file() else None
        for path in root.rglob("*")
    }


class CatalogTests(unittest.TestCase):
    def test_public_operations(self):
        catalog = (SOURCE / "README.md").read_text().split("## Choose a skill", 1)[1].split("\n## ", 1)[0]
        rows = [line.split("|")[1:-1] for line in catalog.splitlines() if line.startswith("| [`$")]
        self.assertEqual(len(rows), len(AUTOMATIC | MANUAL))
        refresh = {"context", "plan", "review", "domain-modeling", "grill-with-docs", "validation-skills"}
        for name in AUTOMATIC | MANUAL:
            with self.subTest(name=name):
                base = SOURCE / "third-party-skills" if name in ADAPTATIONS else SOURCE
                path = base / name / "SKILL.md"
                link = f"[`${name}`]({path.relative_to(SOURCE)})"
                row, = [row for row in rows if link in row[0]]
                label, default, check, update = (cell.strip() for cell in row)
                self.assertEqual("**explicit**" in label, name in MANUAL)
                self.assertTrue(default)
                body = path.read_text()
                for mode, cell, supported in (
                    ("check", check, name in refresh | {"help", "validate"}),
                    ("refresh", update, name in refresh),
                ):
                    self.assertEqual(cell != "—", supported, mode)
                    if supported:
                        self.assertIn(f"`${name} {mode}`", body)


class CodexInstallTests(unittest.TestCase):
    def test_escape_rejected_before_install(self):
        with fixture() as f, tempfile.TemporaryDirectory(dir="/tmp") as other:
            outside = Path(other).resolve()
            (f.home / ".agents").symlink_to(outside)
            before = snapshot(f.root)
            with self.assertRaises(ValueError):
                f.install()
            self.assertEqual(snapshot(f.root), before)
            self.assertEqual(snapshot(outside), {})

    def assert_roles(self, f, *, baseline=False):
        self.assertEqual({p.name for p in f.agents.iterdir()}, {role + ".toml" for role in ROLES})
        manifest = []
        for role in sorted(ROLES):
            name = role + ".toml"
            src = f.repo / "agents" / name
            dst = f.agents / name
            self.assertTrue(dst.is_file() and not dst.is_symlink() and not dst.samefile(src), name)
            data = src.read_bytes()
            self.assertEqual(dst.read_bytes(), data, name)
            digest = hashlib.sha1(f"blob {len(data)}\0".encode() + data).hexdigest()
            if baseline:
                self.assertEqual(digest, ROLES[role], name)
            manifest.append(f"{digest} {name}\n")
        self.assertEqual((f.codex / ".supercodex-agents").read_text(), "".join(manifest))

    def assert_install(self, f, **flags):
        source = snapshot(f.repo)
        f.install(**flags)
        self.assertEqual(snapshot(f.repo), source)
        self.assertEqual({p.name for p in f.skills.iterdir()}, AUTOMATIC | MANUAL)
        for name in AUTOMATIC | MANUAL:
            skill = f.skills / name
            base = f.repo / "third-party-skills" if name in ADAPTATIONS else f.repo
            self.assertEqual(os.readlink(skill), str(base / name))
            frontmatter = (skill / "SKILL.md").read_text().split("---", 2)[1]
            self.assertIn(f"name: {name}", frontmatter.splitlines())
            lines = (skill / "agents/openai.yaml").read_text().splitlines()
            settings = [line for line in lines if "allow_implicit_invocation" in line]
            if name in MANUAL:
                self.assertEqual(lines.count("policy:"), 1, name)
                self.assertEqual(settings, ["  allow_implicit_invocation: false"], name)
                self.assertEqual(lines.index(settings[0]), lines.index("policy:") + 1, name)
            else:
                self.assertEqual(settings, [], name)
        self.assert_roles(f, baseline=True)
        self.assertEqual((f.codex / "AGENTS.md").read_text(), self.pointer(f))
        self.assertEqual(f.ignore.read_text(), ".supercodex/handoffs/\n")
        self.assertFalse((f.root / "claude").exists())
        self.assertFalse((f.root / "xdg").exists())
        unused = f.home / ".codex" if "CODEX_HOME" in f.env else f.root / "codex"
        self.assertFalse(unused.exists())

    def test_clean_and_repeat(self):
        with fixture() as f:
            self.assert_install(f)
            internal = f.repo / "third-party-skills/grilling"
            self.assertFalse((internal / "SKILL.md").exists())
            self.assertFalse((internal / "agents/openai.yaml").exists())
            before = snapshot(f.root)
            f.install()
            self.assertEqual(snapshot(f.root), before)

    def pointer(self, f):
        return (
            f"\nRead and apply the Supercodex working agreements at `{f.repo}/instructions/working-agreements.md` "
            f"and delegation policy at `{f.repo}/instructions/delegation.md`.\n"
        )

    def test_guidance_and_existing_ignore(self):
        for content in ("", "Local override"):
            with self.subTest(content=content), fixture() as f:
                f.codex.mkdir()
                guide = f.codex / "AGENTS.md"
                override = f.codex / "AGENTS.override.md"
                guide.write_text("Local guidance")
                override.write_text(content)
                f.ignore.write_text("*.cache")
                f.install()
                f.install()
                self.assertEqual(guide.read_text(), "Local guidance" + ("" if content else self.pointer(f)))
                self.assertEqual(override.read_text(), content + (self.pointer(f) if content else ""))
                self.assertEqual(f.ignore.read_text(), "*.cache\n.supercodex/handoffs/\n")

    def test_optional_links(self):
        for linus, rules in ((False, False), (True, False), (False, True), (True, True)):
            with self.subTest(linus=linus, rules=rules), fixture() as f:
                if not linus and not rules:
                    del f.env["CODEX_HOME"]
                self.assert_install(f, linus=linus, git_rules=rules)
                for link, target, enabled in (
                    (f.linus / ".agents/toolkit", f.repo, linus),
                    (f.codex / "rules/git.rules", f.repo / "rules/git.rules", rules),
                ):
                    if enabled:
                        self.assertEqual(os.readlink(link), str(target))
                    else:
                        self.assertFalse(os.path.lexists(link))

    def test_alias_cleanup(self):
        for original in ("repo", "home", "unrelated", "live"):
            with self.subTest(original=original), fixture() as f:
                f.skills.mkdir(parents=True)
                verify = f.skills / "verify"
                create = f.skills / "create-validation-skill"
                base = f.root if original == "unrelated" else f.repo
                verify.symlink_to((f.home / "projectsplus/skills" if original == "home" else base) / verify.name)
                create.symlink_to(base / create.name)
                if original == "live":
                    for alias in (verify, create):
                        alias.resolve().mkdir(exist_ok=True)
                        (alias / "SKILL.md").write_text("Legacy skill\n")
                f.install()
                for alias in (verify, create):
                    if original in ("unrelated", "live"):
                        self.assertEqual(os.readlink(alias), str(base / alias.name))
                        if original == "live":
                            self.assertEqual((alias / "SKILL.md").read_text(), "Legacy skill\n")
                    else:
                        self.assertFalse(os.path.lexists(alias))
                for name in ("validate", "validation-skills"):
                    self.assertTrue((f.skills / name).samefile(f.repo / name))

    def test_retired_skills(self):
        for original in ("repo", "unrelated", "live", "local"):
            with self.subTest(original=original), fixture() as f:
                f.skills.mkdir(parents=True)
                for relative in ("recheck", "third-party-skills/grilling"):
                    link = f.skills / Path(relative).name
                    if original != "local":
                        link.symlink_to((f.root if original == "unrelated" else f.repo) / relative)
                    if original in ("local", "live"):
                        link.resolve().mkdir(exist_ok=True)
                        (link / "SKILL.md").write_text("Existing workflow\n")
                if original == "repo":
                    self.assert_install(f)
                else:
                    before = snapshot(f.skills)
                    source = snapshot(f.repo)
                    f.install()
                    self.assertEqual(snapshot(f.repo), source)
                    after = snapshot(f.skills)
                    for path, value in before.items():
                        self.assertEqual(after[path], value)

    def test_missing_replacement_keeps_recheck(self):
        with fixture() as f:
            f.skills.mkdir(parents=True)
            old = f.skills / "recheck"
            old.symlink_to(f.repo / "recheck")
            (f.repo / "inspect/SKILL.md").unlink()
            f.install()
            self.assertEqual(os.readlink(old), str(f.repo / "recheck"))

    def test_missing_interview_aborts_before_writes(self):
        with fixture() as f:
            interview = f.repo / "third-party-skills/grilling/INTERVIEW.md"
            interview.unlink()
            before = snapshot(f.root)
            result = f.install(check=False)
            self.assertEqual(result.returncode, 1)
            self.assertIn(str(interview), result.stderr)
            self.assertEqual(snapshot(f.root), before)

    def test_occupied_links_abort_before_writes(self):
        for destination in ("home/.agents/skills/help", "fake linus/.agents/toolkit", "codex/rules/git.rules"):
            with self.subTest(destination=destination), fixture() as f:
                link = f.root / destination
                link.parent.mkdir(parents=True)
                link.symlink_to(f.home)
                before = snapshot(f.root)
                result = f.install(linus=True, git_rules=True, check=False)
                self.assertEqual(result.returncode, 1)
                self.assertEqual(result.stderr, f"Existing path needs review: {link}\n")
                self.assertEqual(snapshot(f.root), before)

    def test_role_migration_adoption_update_and_conflict(self):
        with fixture() as f:
            f.agents.mkdir(parents=True)
            linked = f.agents / "backend.toml"
            adopted = f.agents / "architect.toml"
            linked.symlink_to(f.repo / "agents" / linked.name)
            source = f.repo / "agents" / adopted.name
            shutil.copyfile(source, adopted)
            inode = adopted.stat().st_ino
            f.install()
            self.assert_roles(f)
            self.assertEqual(adopted.stat().st_ino, inode)
            source.write_bytes(source.read_bytes() + b"\n")
            f.install()
            self.assert_roles(f)
            adopted.write_bytes(adopted.read_bytes() + b"\n")
            before = snapshot(f.root)
            result = f.install(check=False)
            self.assertEqual(result.returncode, 1)
            self.assertEqual(
                result.stderr,
                f"Local agent differs from Supercodex. Review {adopted} against {source} before reinstalling.\n",
            )
            self.assertEqual(snapshot(f.root), before)


if __name__ == "__main__":
    unittest.main()
