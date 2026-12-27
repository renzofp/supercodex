import json
import re
import shutil
import sys
import tomllib
import unittest
from contextlib import contextmanager

import yaml

from test_codex_install import ADAPTATIONS, AUTOMATIC, MANUAL, ROLES, SOURCE, fixture, snapshot

sys.path.insert(0, str(SOURCE))
from claude.generate import generate


@contextmanager
def pilot():
    with fixture() as f:
        target = f.root / "target project"
        target.mkdir()
        (target / "README.md").write_text("Checkout quotes and charges orders in cents.\n")
        (target / "pricing.py").write_text(
            "def total_cents(items):\n"
            "    return sum(unit_cents * quantity for unit_cents, quantity in items)\n"
        )
        (target / "checkout.py").write_text(
            "import pricing\n\n"
            "def quote(items):\n"
            "    return pricing.total_cents(items)\n\n"
            "def charge(items):\n"
            "    return pricing.total_cents(items)\n"
        )
        plugin = f.root / "plugin"
        generate(f.repo, plugin, ADAPTATIONS)
        yield f, target, plugin


def document(path):
    _, fields, body = path.read_text().split("---\n", 2)
    return yaml.safe_load(fields), body


class ClaudePilotTests(unittest.TestCase):
    def test_components(self):
        with pilot() as (f, target, plugin):
            files = snapshot(plugin)
            self.assertEqual({str(p) for p, data in files.items() if data is not None}, {
                ".claude-plugin/plugin.json",
                *(f"agents/{role}.md" for role in ROLES),
                *(f"skills/{name}/SKILL.md" for name in AUTOMATIC | MANUAL),
            })
            self.assertFalse(any(p.is_symlink() for p in plugin.rglob("*")))
            self.assertEqual(json.loads((plugin / ".claude-plugin/plugin.json").read_text()), {
                "name": "supercodex",
                "version": "0.1.0",
                "author": {"name": "Supercodex contributors"},
                "description": "Shared Supercodex skills and specialist roles for Claude Code.",
            })

            for path in plugin.rglob("*.md"):
                self.assertNotRegex(path.read_text(), r"!\s*`|```\s*!", path)
            second = f.root / "second"
            before = snapshot(f.repo)
            generate(f.repo, second, reversed(sorted(ADAPTATIONS)))
            self.assertEqual(snapshot(second), files)
            self.assertEqual(snapshot(f.repo), before)

    def assert_policies(self, repo, body):
        self.assertIn("AGENTS.md", body)
        self.assertIn("active target project", body)
        self.assertIn("restrictions to every delegate", body)
        self.assertIn("stop", body)
        for name in ("working-agreements", "delegation", "claude"):
            policy = repo / "instructions" / f"{name}.md"
            self.assertIn(json.dumps(str(policy)), body)
            self.assertNotIn(policy.read_text().strip(), body)

    def test_skill_entries(self):
        with pilot() as (f, target, plugin):
            for name in AUTOMATIC | MANUAL:
                base = f.repo / "third-party-skills" if name in ADAPTATIONS else f.repo
                workflow = base / name / "SKILL.md"
                expected, original = document(workflow)
                expected["description"] = re.sub(
                    r"\$([a-z-]+)", r"/supercodex:\1", expected["description"],
                )
                if name in MANUAL:
                    expected["disable-model-invocation"] = True
                fields, body = document(plugin / "skills" / name / "SKILL.md")
                self.assertEqual(fields, expected)
                self.assert_policies(f.repo, body)
                self.assertIn(json.dumps(str(workflow)), body)
                self.assertNotIn(original.strip(), body)
                self.assertEqual(body.count("$ARGUMENTS"), 1)

    def test_original_resources(self):
        with pilot() as (f, target, plugin):
            for name, resources in {
                "help": ["../README.md"],
                "domain-modeling": ["./ADR-FORMAT.md", "./GLOSSARY-FORMAT.md"],
                "grill-me": ["../grilling/INTERVIEW.md"],
                "grill-with-docs": ["../grilling/INTERVIEW.md", "../domain-modeling/SKILL.md"],
            }.items():
                _, body = document(plugin / "skills" / name / "SKILL.md")
                self.assertIn("relative", body)
                base = f.repo / "third-party-skills" if name in ADAPTATIONS else f.repo
                workflow = base / name / "SKILL.md"
                for link in resources:
                    self.assertIn(link, workflow.read_text())
                    self.assertTrue((workflow.parent / link).is_file(), link)

    def test_roles(self):
        with pilot() as (f, target, plugin):
            for name in ROLES:
                role = tomllib.loads((f.repo / f"agents/{name}.toml").read_text())
                fields, body = document(plugin / f"agents/{name}.md")
                expected = {"name": name, "description": role["description"], "model": "inherit"}
                if name not in {"backend", "frontend"}:
                    expected["tools"] = "Read, Glob, Grep"
                self.assertEqual(fields, expected)
                self.assertIn(role["developer_instructions"].strip(), body)
                self.assert_policies(f.repo, body)

    def test_quoted_paths_and_yaml(self):
        with fixture() as f:
            repo = f.repo.rename(f.root / 'a "quoted" checkout')
            alias = f.root / "checkout alias"
            alias.symlink_to(repo)
            workflow = repo / "context/SKILL.md"
            description = 'Explain "quotes": #1, $context.md and $HOME'
            workflow.write_text(f"---\nname: context\ndescription: {json.dumps(description)}\n---\nBody")
            plugin = f.root / "plugin"
            generate(alias, plugin, ADAPTATIONS)
            fields, body = document(plugin / "skills/context/SKILL.md")
            self.assertEqual(fields["description"], description)
            self.assertIn(json.dumps(str(workflow)), body)

    def assert_rejected(self, f, adaptations=ADAPTATIONS):
        before = snapshot(f.root)
        with self.assertRaises((ValueError, OSError)):
            generate(f.repo, f.root / "new", adaptations)
        self.assertEqual(snapshot(f.root), before)

    def test_changed_invocation_policy(self):
        with fixture() as f:
            for name, flag in (("context", "false"), ("inspect", "true")):
                path = f.repo / name / "agents/openai.yaml"
                path.write_text(f"policy:\n  allow_implicit_invocation: {flag}\n")
            plugin = f.root / "plugin"
            generate(f.repo, plugin, ADAPTATIONS)
            context, _ = document(plugin / "skills/context/SKILL.md")
            inspect, _ = document(plugin / "skills/inspect/SKILL.md")
            self.assertIs(context["disable-model-invocation"], True)
            self.assertNotIn("disable-model-invocation", inspect)

    def test_reject_misplaced_invocation_policy(self):
        for content in (
            "dependencies: {policy: {allow_implicit_invocation: false}}",
            "dependencies: {tools: [{allow_implicit_invocation: false}]}",
            "interface: {nested: [{policy: {allow_implicit_invocation: false}}]}",
            "dependencies: &deps {tools: [{policy: false}, *deps]}",
        ):
            with self.subTest(content=content), fixture() as f:
                (f.repo / "attack/agents/openai.yaml").write_text(content)
                self.assert_rejected(f)

    def test_reject_redirected_workflow(self):
        for relative, moved in (("help/SKILL.md", "help.md"), ("help", ".moved")):
            with self.subTest(relative=relative), fixture() as f:
                path = f.repo / relative
                target = path.rename(f.repo / moved)
                path.symlink_to(target)
                self.assert_rejected(f)

    def test_reject_missing_roles(self):
        for name in ROLES:
            with self.subTest(name=name), fixture() as f:
                (f.repo / f"agents/{name}.toml").unlink()
                self.assert_rejected(f)

    def test_reject_unknown_role(self):
        with fixture() as f:
            role = (f.repo / "agents/backend.toml").read_text()
            (f.repo / "agents/extra.toml").write_text(role.replace("backend", "extra"))
            self.assert_rejected(f)

    def test_reject_ambiguous_inventory(self):
        with fixture() as f:
            for extra in ("grill-me", "grilling", "../inspect"):
                with self.subTest(extra=extra):
                    self.assert_rejected(f, [*ADAPTATIONS, extra])
            shutil.copytree(f.repo / "third-party-skills/grill-me", f.repo / "grill-me")
            self.assert_rejected(f)

    def test_reject_malformed_metadata(self):
        with fixture() as f:
            for relative, replacements in {
                "inspect/agents/openai.yaml": [
                    "policy: false", "policy: {}", "policy: {allow_implicit_invocation: 'false'}",
                    "policy: {allow_implicit_invocation: yes}", "policy: {allow_implicit_invocation: 0}",
                    "policy: {allow_implicit_invocaton: false}",
                ],
                "inspect/SKILL.md": [
                    "no frontmatter", "---\nname: other\ndescription: Inspect\n---\n",
                    "---\nname: inspect\n---\n",
                    "---\nname: inspect\ndescription: '!`echo unsafe`'\n---\n",
                    "---\nname: inspect\ndescription: '$ARGUMENTS'\n---\n",
                ],
                "agents/backend.toml": ["", 'name = "backend"\ndescription = "Empty instructions"'],
            }.items():
                path = f.repo / relative
                original = path.read_bytes()
                for replacement in replacements:
                    with self.subTest(relative=relative, content=replacement):
                        path.write_text(replacement)
                        self.assert_rejected(f)
                path.write_bytes(original)

    def test_reject_unsafe_checkout_paths(self):
        with fixture() as f:
            for name in ("unsafe\npath", "$ARGUMENTS", "!`echo unsafe`"):
                with self.subTest(name=name):
                    f.repo = f.repo.rename(f.root / name)
                    self.assert_rejected(f)

    def test_reject_duplicate_invocation_policy_before_writing(self):
        with pilot() as (f, target, plugin):
            settings = f.repo / "attack/agents/openai.yaml"
            original = settings.read_text()
            for prefix in ("", "policy:\n"):
                with self.subTest(prefix=prefix):
                    settings.write_text(original + "\n" + prefix + "  allow_implicit_invocation: true\n")
                    destination = f.root / ("duplicate-policy" if prefix else "duplicate-flag")
                    with self.assertRaisesRegex(ValueError, "Invalid YAML"):
                        generate(f.repo, destination, ADAPTATIONS)
                    self.assertFalse(destination.exists())

    def test_reject_unsafe_destinations(self):
        with pilot() as (f, target, plugin):
            alias = f.root / "alias"
            alias.symlink_to(f.repo)
            before = snapshot(f.root)
            for destination in (target, plugin, f.repo / "out", alias / "out"):
                with self.subTest(destination=destination):
                    with self.assertRaises((ValueError, OSError)):
                        generate(f.repo, destination, ADAPTATIONS)
                    self.assertEqual(snapshot(f.root), before)

    def test_reject_missing_and_escaping_sources(self):
        with fixture() as f:
            for relative in (
                "context/agents/openai.yaml", "third-party-skills/grilling/INTERVIEW.md",
                "instructions/claude.md", "third-party-skills/correct/LICENSE",
                "third-party-skills/LICENSE", "third-party-skills/domain-modeling/ADR-FORMAT.md",
                "third-party-skills/grill-me/agents/openai.yaml", "README.md",
                "inspect/SKILL.md", "agents/backend.toml",
            ):
                with self.subTest(relative=relative):
                    path = f.repo / relative
                    external = path.rename(f.root / "external")
                    self.assert_rejected(f)
                    path.symlink_to(external)
                    self.assert_rejected(f)
                    path.unlink()
                    external.rename(path)


if __name__ == "__main__":
    unittest.main()
