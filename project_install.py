import argparse
import hashlib
import json
import os
import re
import shutil
import stat
import subprocess
import sys
from contextlib import ExitStack
from pathlib import Path

if sys.version_info < (3, 11):
    sys.exit("Project installation requires Python 3.11+.")

import tomllib

SOURCE = Path(__file__).resolve(strict=True).parent
PLUGIN = Path(".claude/skills/supercodex")
SKILLS = Path(".agents/skills")
ROLES = Path(".codex/agents")
SKIP = {"node_modules", "vendor", "venv", "env", "__pycache__", "dist", "build",
        "target", "coverage", "out", "generated", "Pods", "bower_components"}
PREFIX = "Read and apply the Supercodex working agreements at "


def regular(path):
    info = path.lstat()
    if not stat.S_ISREG(info.st_mode) or info.st_nlink != 1:
        raise ValueError(f"Expected a regular unlinked file: {path}")
    return path.read_bytes()


def discover(root):
    submodules = set()
    for folder, dirs, files in os.walk(root, onerror=raise_error):
        path = Path(folder)
        marker = path / ".git"
        if marker.is_symlink() or path in submodules:
            print(f"Skip {path} (redirected Git marker or submodule)")
            dirs.clear()
            continue
        if ".git" in files and "/modules/" in regular(marker).decode().replace("\\", "/"):
            print(f"Skip {path} (submodule)")
            dirs.clear()
            continue
        if path == root or ".git" in dirs or ".git" in files:
            yield path
            if ".gitmodules" in files:
                for line in regular(path / ".gitmodules").decode().splitlines():
                    match = re.match(r'^\s*path\s*=\s*("[^"]*"|[^#;]+)', line, re.I)
                    if match:
                        submodules.add(path / match[1].strip().strip('"'))
        dirs.sort()
        for name in dirs.copy():
            if name.startswith(".") or name in SKIP or (path / name).is_symlink():
                dirs.remove(name)
                if name != ".git":
                    print(f"Skip {path / name} (hidden, dependency, output or link)")


def raise_error(error):
    raise error


def inventory(adaptations, claude):
    if claude:
        from claude import install
        return {PLUGIN: install.render(SOURCE, adaptations)}
    for name in ("README.md", "instructions/worktrees.md", "third-party-skills/LICENSE",
                 "third-party-skills/correct/LICENSE", "third-party-skills/grilling/INTERVIEW.md",
                 "third-party-skills/domain-modeling/ADR-FORMAT.md",
                 "third-party-skills/domain-modeling/GLOSSARY-FORMAT.md"):
        path = SOURCE / name
        if path.resolve(strict=True) != path or not regular(path):
            raise ValueError(f"Invalid resource: {path}")
    workflows = [p.parent for p in SOURCE.glob("[!.]*/SKILL.md")]
    workflows.extend(SOURCE / "third-party-skills" / name for name in adaptations)
    outputs = {}
    for folder in workflows:
        if not re.fullmatch("[a-z][a-z0-9-]*", folder.name) or SKILLS / folder.name in outputs:
            raise ValueError(f"Invalid or duplicate skill: {folder}")
        for file in (folder / "SKILL.md", folder / "agents/openai.yaml"):
            if file.resolve(strict=True) != file or not regular(file):
                raise ValueError(f"Invalid source: {file}")
        outputs[SKILLS / folder.name] = str(folder)
    for role in (SOURCE / "agents").glob("*.toml"):
        data = regular(role)
        if role.resolve(strict=True) != role or tomllib.loads(data.decode())["name"] != role.stem:
            raise ValueError(f"Invalid role: {role}")
        outputs[ROLES / role.name] = data
    required = {"architect", "backend", "behavior_validator", "change_auditor",
                "debugger", "frontend", "security_reviewer"}
    missing = required - {path.stem for path in outputs if path.parent == ROLES}
    if missing:
        raise ValueError(f"Missing roles: {sorted(missing)}")
    for metadata in SOURCE.glob("[!.]*/agents/openai.yaml"):
        if SKILLS / metadata.parent.parent.name not in outputs:
            raise ValueError(f"Missing workflow for {metadata}")
    return outputs


def fingerprint(value):
    if isinstance(value, dict):
        return {name: fingerprint(text.encode()) for name, text in value.items()}
    if isinstance(value, bytes):
        return hashlib.sha256(value).hexdigest()
    return value


def inspect(path, relative):
    try:
        mode = path.lstat().st_mode
    except FileNotFoundError:
        return None
    if relative.parent == SKILLS and stat.S_ISLNK(mode):
        return os.readlink(path)
    if relative == PLUGIN and stat.S_ISDIR(mode):
        files = {}
        for folder, dirs, names in os.walk(path, onerror=raise_error):
            if not dirs and not names:
                raise ValueError(f"Unexpected empty plugin directory: {folder}")
            for name in dirs:
                if (Path(folder) / name).is_symlink():
                    raise ValueError(f"Redirected plugin entry: {folder}/{name}")
            for name in names:
                entry = Path(folder) / name
                files[str(entry.relative_to(path))] = regular(entry).decode()
        return files
    return regular(path)


def check_parents(root, relative):
    if root.resolve(strict=True) != root:
        raise ValueError(f"Redirected project: {root}")
    for parent in reversed(relative.parents):
        path = root / parent
        if path.is_symlink() or (path.exists() and not path.is_dir()):
            raise ValueError(f"Redirected or invalid destination: {path}")


def policy(root, claude):
    paths = []
    for name in ["working-agreements", "delegation"] + (["claude"] if claude else []):
        source = SOURCE / "instructions" / f"{name}.md"
        if source.resolve(strict=True) != source or not regular(source):
            raise ValueError(f"Invalid policy: {source}")
        paths.append("`" + os.path.relpath(source, root) + "`")
    line = PREFIX + paths[0] + " and delegation policy at " + paths[1]
    if claude:
        line += " and Claude guidance at " + paths[2] + ". Follow applicable AGENTS.md"
    return line + "."


def git(root, *args):
    env = {key: value for key, value in os.environ.items() if not key.startswith("GIT_")}
    env.update(GIT_OPTIONAL_LOCKS="0", GIT_NO_LAZY_FETCH="1", GIT_NO_REPLACE_OBJECTS="1")
    result = subprocess.run(["git", "--git-dir=.git", "--work-tree=.", "-c", "core.fsmonitor=false",
                             *args], cwd=root, env=env, capture_output=True)
    if result.returncode:
        raise ValueError(f"Cannot inspect {root}: {result.stderr.decode(errors='replace').strip()}")
    return result.stdout


def index_entries(root, paths):
    if not (root / ".git").exists():
        return {}
    entries = {}
    for item in git(root, "ls-files", "--stage", "-z", "--", *sorted(paths)).split(b"\0"):
        if not item:
            continue
        meta, name = item.split(b"\t", 1)
        mode, oid, stage = meta.split()
        path = Path(os.fsdecode(name))
        if stage != b"0" or mode not in (b"100644", b"100755"):
            raise ValueError(f"Conflicting index entry: {root / path}")
        entries[path] = oid.decode()
    return entries


def exclusions(root, paths, guide, old, record):
    marker = root / ".git"
    if not marker.exists():
        return {}
    if not marker.is_dir():
        print(f"Shared Git metadata at {root}. Review local excludes in the main checkout.", file=sys.stderr)
        return {}
    relative = Path(".git/info/exclude")
    check_parents(root, relative)
    before = inspect(root / relative, relative)
    data = before or b""
    prior = old.get("excluded_guide")
    if prior:
        if prior not in ("AGENTS.md", "CLAUDE.md") or prior != old.get("guide"):
            raise ValueError(f"Invalid guide exclusion at {root}")
        if Path(prior) not in paths:
            lines = data.splitlines(keepends=True)
            rule = f"/{prior}\n".encode()
            if lines.count(rule) == 1:
                lines.remove(rule)
                data = b"".join(lines)
    existing = set(data.splitlines())
    rules = [b"/" + path.as_posix().encode() for path in sorted(paths)]
    missing = [rule for rule in rules if rule not in existing]
    if guide in paths and (prior == str(guide) or b"/" + guide.name.encode() in missing):
        record["excluded_guide"] = str(guide)
    if not missing:
        return {} if data == (before or b"") else {relative: (before, data)}
    separator = b"\n" if data and not data.endswith(b"\n") else b""
    return {relative: (before, data + separator + b"\n".join(missing) + b"\n")}


def instructions(root, claude, old, tracked, generated):
    guide = Path("CLAUDE.md" if claude else "AGENTS.md")
    override = Path("AGENTS.override.md")
    if not claude and inspect(root / override, override):
        guide = override
    current = inspect(root / guide, guide)
    line = policy(root, claude)
    previous = old.get("policy", line)
    if not isinstance(previous, str) or not previous.startswith(PREFIX) or len(previous.splitlines()) != 1:
        raise ValueError(f"Invalid policy record: {root}")
    managed = old.get("guide") == str(guide)
    updated = current
    owner = ""
    if guide in tracked:
        if managed and previous == line and current and current.endswith((line + "\n").encode()):
            original = git(root, "cat-file", "blob", tracked[guide])
            if current == original + (b"\n\n" if original else b"") + (line + "\n").encode():
                updated = original
    elif guide.name != "AGENTS.override.md" and (
            current is None or (managed and current == (previous + "\n").encode())):
        updated = (line + "\n").encode()
        generated.add(guide)
        owner = str(guide)
    return guide, current, updated, line, owner


def plan(root, outputs, claude):
    config = Path(".claude" if claude else ".codex")
    state = config / ".supercodex.json"
    lock = config / ".supercodex-update"
    for relative in (*outputs, state):
        check_parents(root, relative)
    if os.path.lexists(root / lock):
        raise ValueError(f"Active or interrupted update. Check backups before recovery: {root / lock}")
    data = inspect(root / state, state)
    old = json.loads(data) if data is not None else {}
    if data is not None and (not isinstance(old, dict) or
            old.keys() - {"excluded_guide"} != {"checkout", "files", "guide", "policy"} or
            not isinstance(old["files"], dict) or not isinstance(old["checkout"], str)
            or not Path(old["checkout"]).is_absolute()):
        raise ValueError(f"Invalid ownership record: {root / state}")
    owned = old.get("files", {})
    if owned.keys() - {str(name) for name in outputs}:
        raise ValueError(f"Review obsolete managed paths in {root / state}")
    generated = {state}
    for relative, output in outputs.items():
        if isinstance(output, dict):
            generated.update(relative / name for name in output)
        else:
            generated.add(relative)
    guides = {Path("CLAUDE.md")} if claude else {Path("AGENTS.md"), Path("AGENTS.override.md")}
    tracked = index_entries(root, generated | guides)
    conflicts = generated.intersection(tracked)
    if conflicts:
        raise ValueError(f"Tracked installer destination, review staged files: {root / min(conflicts)}")
    guide, current, updated, line, owner = instructions(root, claude, old, tracked, generated)
    changes = {}
    for relative, output in outputs.items():
        path = root / relative
        before = inspect(path, relative)
        if str(relative) in owned:
            if type(before) is not type(output) or fingerprint(before) != owned[str(relative)]:
                raise ValueError(f"Modified managed path: {path}")
        elif before is not None:
            raise ValueError(f"Unowned destination: {path}")
        if before != output:
            changes[relative] = before, output
    if current != updated:
        changes[guide] = current, updated
    record = {"checkout": str(SOURCE), "guide": owner, "policy": line,
              "files": {str(k): fingerprint(v) for k, v in outputs.items()}}
    changes.update(exclusions(root, generated, guide, old, record))
    encoded = (json.dumps(record, indent=2, sort_keys=True) + "\n").encode()
    if data != encoded:
        changes[state] = data, encoded
    return lock, changes


def materialize(destination, value):
    if isinstance(value, dict):
        from claude.generate import write_plugin
        write_plugin(destination, value)
    elif isinstance(value, str):
        destination.symlink_to(value)
    else:
        destination.write_bytes(value)


def create_parents(root, relative, created):
    for parent in reversed(relative.parents):
        path = root / parent
        if not path.exists():
            path.mkdir()
            created.append(path)


def verify_exclusions(root, lock):
    if not (root / ".git").exists():
        return
    state = lock.parent / ".supercodex.json"
    record = json.loads(regular(root / state))
    paths = {state}
    if record["guide"]:
        paths.add(Path(record["guide"]))
    for name, value in record["files"].items():
        if isinstance(value, dict):
            paths.update(Path(name) / child for child in value)
        else:
            paths.add(Path(name))
    visible = git(root, "ls-files", "--others", "--exclude-standard", "-z", "--", *sorted(paths))
    if visible:
        raise ValueError(f"Git still reports generated files at {root}. Check ignore overrides and shared excludes.")


def apply(plans):
    created = []
    stages = []
    rollback = ExitStack()
    try:
        for root, (lock, changes) in plans.items():
            if not changes:
                continue
            check_parents(root, lock)
            staging = root / lock
            create_parents(root, lock, created)
            staging.mkdir(mode=0o700)
            stages.append(staging)
            for relative, (before, output) in changes.items():
                check_parents(root, relative)
                target = root / relative
                if inspect(target, relative) != before:
                    raise ValueError(f"Destination changed since preview: {target}")
                pending = staging / "next" / relative
                pending.parent.mkdir(parents=True, exist_ok=True)
                materialize(pending, output)
                if before is not None:
                    backup = staging / "previous" / relative
                    backup.parent.mkdir(parents=True, exist_ok=True)
                    if isinstance(before, bytes) and isinstance(output, bytes):
                        pending.chmod(stat.S_IMODE(target.lstat().st_mode), follow_symlinks=False)
                    target.rename(backup)
                    rollback.callback(backup.rename, target)
                create_parents(root, relative, created)
                pending.rename(target)
                rollback.callback(target.rename, pending)
        for root, (lock, _) in plans.items():
            verify_exclusions(root, lock)
    except BaseException:
        try:
            rollback.close()
        except BaseException as error:
            paths = ", ".join(map(str, stages))
            raise RuntimeError(f"Rollback failed ({error}). Staging retained at {paths}") from error
        for staging in stages:
            shutil.rmtree(staging)
        for path in reversed(created):
            path.rmdir()
        raise
    for staging in stages:
        shutil.rmtree(staging)


def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("--project", required=True, type=Path)
    parser.add_argument("--claude", action="store_true")
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--yes", action="store_true")
    parser.add_argument("adaptations", nargs="+")
    args = parser.parse_args()
    root = args.project.resolve(strict=True)
    if not (root / ".git").exists() and any(os.path.lexists(parent / ".git") for parent in root.parents):
        raise ValueError(f"Choose the repository root instead of a subdirectory: {root}")
    home = Path.home().resolve()
    profiles = [(home / name).resolve() for name in (".agents", ".codex", ".claude")]
    profiles.extend(Path(os.environ[key]).resolve() for key in ("CODEX_HOME", "CLAUDE_CONFIG_DIR")
                    if os.environ.get(key))
    profiles.extend((p / folder).resolve() for p in profiles.copy() for folder in ("agents", "skills"))
    if not root.is_dir() or home.is_relative_to(root) or any(
            root.is_relative_to(p) or p.is_relative_to(root) or
            (p.exists() and (any(p.samefile(parent) for parent in (root, *root.parents)) or
                             any(root.samefile(parent) for parent in p.parents if parent.exists()))) for p in profiles):
        raise ValueError(f"Choose a project directory outside global profiles: {root}")
    outputs = inventory(args.adaptations, args.claude)
    plans = {}
    for target in discover(root):
        if not str(target).isprintable() or "`" in str(target):
            raise ValueError(f"Unsupported project path: {target!r}")
        plans[target] = plan(target, outputs, args.claude)
        changes = plans[target][1]
        print(f"{target}: {', '.join(map(str, changes)) or 'up to date'}")
    if not plans:
        raise ValueError(f"No eligible project at {root}")
    if args.dry_run or not any(changes for _, changes in plans.values()):
        return
    if not args.yes and (not sys.stdin.isatty() or input("Install in the listed projects? [y/N] ").lower() not in ("y", "yes")):
        sys.exit("No changes made. Use --yes to confirm a reviewed scope.")
    apply(plans)
    print("Installed. Open a fresh trusted session in the target project.")


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, RuntimeError, KeyError, ImportError) as error:
        sys.exit(f"Project installation failed: {error}")
