import json
import re
import tomllib
from collections.abc import Iterable
from pathlib import Path

import yaml


READ_ONLY_TOOLS = "Read, Glob, Grep"
ROLE_TOOLS = {
    "architect": READ_ONLY_TOOLS,
    "backend": None,
    "behavior_validator": READ_ONLY_TOOLS,
    "change_auditor": READ_ONLY_TOOLS,
    "debugger": READ_ONLY_TOOLS,
    "frontend": None,
    "security_reviewer": READ_ONLY_TOOLS,
}


class UniqueKeyLoader(yaml.SafeLoader):
    bool_values = {"true": True, "false": False}

    def construct_mapping(self, node, deep=False):
        result = super().construct_mapping(node, deep=deep)
        if len(result) != len(node.value):
            raise yaml.YAMLError("Duplicate mapping key")
        return result


def source(root, relative):
    path = root / relative
    if not path.is_relative_to(root) or path.resolve(strict=True) != path:
        raise ValueError(f"Redirected source file: {path}")
    if not path.is_file() or not path.stat().st_size:
        raise ValueError(f"Invalid source file: {path}")
    if not str(path).isprintable() or any(char in str(path) for char in "$`"):
        raise ValueError(f"Unsafe source path: {path}")
    return path


def mapping(text, path):
    try:
        data = yaml.load(text, Loader=UniqueKeyLoader)
    except (yaml.YAMLError, KeyError) as error:
        raise ValueError(f"Invalid YAML: {path}") from error
    if not isinstance(data, dict):
        raise ValueError(f"Expected YAML mapping: {path}")
    return data


def metadata(data, name, workflows):
    description = data.get("description")
    if data.get("name") != name or not isinstance(description, str) or not description.strip():
        raise ValueError(f"Invalid metadata for {name}")
    description = re.sub(
        r"(?<![\w./-])\$([\w-]+)(?![\w/-]|\.\w)",
        lambda match: f"/supercodex:{match[1]}" if match[1] in workflows else match[0],
        description,
    )
    return {"name": name, "description": description}


def document(fields, body):
    text = "---\n" + yaml.safe_dump(fields, sort_keys=False, width=10000) + "---\n\n" + body
    if re.search(r"!\s*`|```\s*!|\$ARGUMENTS|\$CLAUDE_|\$\d|\$\{|\$\(", text):
        raise ValueError(f"Unsafe template in {fields['name']}")
    return text


def guidance(paths):
    files = "\n".join(f"- {json.dumps(str(path), ensure_ascii=False)}" for path in paths)
    return f"""Read and follow the active target project's applicable instructions, including AGENTS.md.
Pass the project's restrictions to every delegate. Keep the active target project as your scope.
Before starting, use Read to read each of these files afresh and follow their instructions.

{files}

If a required file is missing or access is denied, report the blocked path and stop.
Do not expand permissions, change settings, rewrite project files to resolve conflicts or search for another copy.
Resolve relative references from the original files and project paths from the active target project.
"""


def misplaced_policy(config):
    pending = [config.get("interface"), config.get("dependencies")]
    seen = set()
    while pending:
        value = pending.pop()
        if id(value) in seen:
            continue
        seen.add(id(value))
        if isinstance(value, dict):
            if value.keys() & {"policy", "allow_implicit_invocation"}:
                return True
            pending.extend(value.values())
        elif isinstance(value, list):
            pending.extend(value)
        elif isinstance(value, (set, tuple)):
            return True
    return False


def skill(root, policies, name, workflows):
    directory = workflows[name]
    workflow = source(root, directory / "SKILL.md")
    lines = workflow.read_text(encoding="utf-8").splitlines()
    if not lines or lines[0] != "---" or "---" not in lines[1:]:
        raise ValueError(f"Missing frontmatter: {workflow}")
    end = lines.index("---", 1)
    fields = metadata(mapping("\n".join(lines[1:end]), workflow), name, workflows)
    settings = source(root, directory / "agents/openai.yaml")
    config = mapping(settings.read_text(encoding="utf-8"), settings)
    policy = config.get("policy", {"allow_implicit_invocation": True})
    interface = config.get("interface", {})
    if (
        config.keys() - {"interface", "dependencies", "policy"}
        or not isinstance(interface, dict)
        or misplaced_policy(config)
        or not isinstance(policy, dict)
        or policy.keys() != {"allow_implicit_invocation"}
        or not isinstance(policy["allow_implicit_invocation"], bool)
    ):
        raise ValueError(f"Invalid invocation policy: {settings}")
    if not policy["allow_implicit_invocation"]:
        fields["disable-model-invocation"] = True
    return document(fields, guidance([*policies, workflow])) + "\nUser arguments: $ARGUMENTS\n"


def agent(root, policies, path, workflows):
    name = path.stem
    role = tomllib.loads(source(root, path).read_text(encoding="utf-8"))
    fields = metadata(role, name, workflows)
    fields["model"] = "inherit"
    if ROLE_TOOLS[name] is not None:
        fields["tools"] = ROLE_TOOLS[name]
    instructions = role.get("developer_instructions")
    if not isinstance(instructions, str) or not instructions.strip():
        raise ValueError(f"Missing {name} instructions")
    return document(fields, guidance(policies) + "\n" + instructions)


def inventory(root, adaptations):
    workflows = {path.parent.name: path.parent for path in root.glob("[!.]*/SKILL.md")}
    for settings in root.glob("[!.]*/agents/openai.yaml"):
        if settings.parent.parent.name not in workflows:
            raise ValueError(f"Missing workflow for {settings}")
    for name in adaptations:
        if name in workflows:
            raise ValueError(f"Duplicate skill name: {name}")
        workflows[name] = root / "third-party-skills" / name
    for name in workflows:
        if not re.fullmatch(r"[a-z][a-z0-9-]*", name):
            raise ValueError(f"Invalid skill name: {name}")
    return workflows


def render(source_root: Path, adaptations: Iterable[str]):
    root = source_root.resolve(strict=True)
    policies = [
        source(root, f"instructions/{name}.md")
        for name in ("working-agreements", "delegation", "claude")
    ]
    for resource in (
        "README.md", "instructions/worktrees.md", "third-party-skills/LICENSE",
        "third-party-skills/correct/LICENSE", "third-party-skills/domain-modeling/ADR-FORMAT.md",
        "third-party-skills/domain-modeling/GLOSSARY-FORMAT.md", "third-party-skills/grilling/INTERVIEW.md",
    ):
        source(root, resource)
    manifest = {
        "name": "supercodex",
        "version": "0.1.0",
        "author": {"name": "Supercodex contributors"},
        "description": "Shared Supercodex skills and specialist roles for Claude Code.",
    }
    files = {".claude-plugin/plugin.json": json.dumps(manifest) + "\n"}
    workflows = inventory(root, adaptations)
    for name in sorted(workflows):
        files[f"skills/{name}/SKILL.md"] = skill(root, policies, name, workflows)
    roles = sorted((root / "agents").glob("[!.]*.toml"))
    names = {path.stem for path in roles}
    if names != ROLE_TOOLS.keys():
        raise ValueError(f"Missing or unclassified roles: {sorted(names ^ ROLE_TOOLS.keys())}")
    for path in roles:
        files[f"agents/{path.stem}.md"] = agent(root, policies, path, workflows)
    return files


def generate(source_root: Path, destination: Path, adaptations: Iterable[str]):
    if destination.resolve().is_relative_to(source_root.resolve(strict=True)):
        raise ValueError("Place the plugin outside its source checkout")
    write_plugin(destination, render(source_root, adaptations))


def write_plugin(destination, files):
    destination.mkdir()
    for relative, text in files.items():
        path = destination / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("x", encoding="utf-8") as output:
            output.write(text)
