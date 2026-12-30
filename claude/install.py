import sys

if sys.version_info < (3, 11):
    sys.exit("Claude installation requires Python 3.11+ and PyYAML.")

import hashlib
import json
import os
import re
import shutil
import stat
import unicodedata
from pathlib import Path

try:
    if __package__:
        from .generate import render, write_plugin
    else:
        from generate import render, write_plugin
except ImportError as error:
    sys.exit(f"Claude installation requires Python 3.11+ with PyYAML: {error}")


def present(path):
    try:
        path.lstat()
    except FileNotFoundError:
        return False
    return True


def directory(path):
    if not stat.S_ISDIR(path.lstat().st_mode):
        raise ValueError(f"Expected a directory without redirection: {path}")


def read_file(path):
    info = path.lstat()
    if not stat.S_ISREG(info.st_mode) or info.st_nlink != 1:
        raise ValueError(f"Expected a regular file without symlinks or hard links: {path}")
    return path.read_bytes()


def normalized(path):
    return Path(unicodedata.normalize("NFC", str(path)).casefold())


def aliases(path):
    return {normalized(path.absolute()), normalized(path.resolve())}


def reject_overlap(path, targets):
    if any(left.is_relative_to(right) or right.is_relative_to(left)
           for right in aliases(path) for left in targets):
        raise ValueError(f"Claude installation overlaps protected path {path}")


def check_discovery(folders, managed, plugin, protected):
    broad = set()
    for root in protected:
        resolved = normalized(root.resolve())
        broad.update((resolved, *resolved.parents))
    seen = set()
    pending = list(folders)
    while pending:
        path = pending.pop()
        try:
            info = path.lstat()
        except FileNotFoundError:
            continue
        if stat.S_ISLNK(info.st_mode):
            reject_overlap(path, managed)
            try:
                target = path.resolve(strict=True)
            except FileNotFoundError:
                continue
            if normalized(target) in broad:
                raise ValueError(f"Discovery link redirects to a protected root: {path}")
            path = target
            info = path.stat()
        identity = (info.st_dev, info.st_ino)
        if stat.S_ISDIR(info.st_mode) and identity not in seen and path != plugin:
            seen.add(identity)
            pending.extend(path.iterdir())


def profile(home, checkout):
    config = Path(os.getenv("CLAUDE_CONFIG_DIR") or home / ".claude")
    if present(config):
        directory(config)
    config_aliases = aliases(config)
    roots = {home / ".agents", home / ".codex"}
    if os.getenv("CODEX_HOME"):
        roots.add(Path(os.environ["CODEX_HOME"]))
    for root in roots | {checkout}:
        reject_overlap(root, config_aliases)
    config = config.resolve()
    if present(config / "skills"):
        directory(config / "skills")
    managed = {base / name for base in config_aliases
               for name in ("skills/supercodex", ".supercodex.json", ".supercodex-update")}
    codex_settings = ("config.toml", "AGENTS.md", "agents.md", "AGENTS.override.md", ".supercodex-agents")
    claude_settings = ("settings.json", "settings.local.json", "CLAUDE.md", ".claude.json")
    default = home / ".claude"
    if default.is_symlink() and normalized(default.resolve()) != normalized(config):
        reject_overlap(default, managed)
    profiles = roots | {config, default}
    settings = [home / ".claude.json"]
    for root in profiles:
        settings.extend(root / name for name in (codex_settings if root in roots else claude_settings))
    for path in settings:
        if present(path) and stat.S_ISLNK(path.lstat().st_mode):
            reject_overlap(path, managed)
    folders = (root / name for root in profiles for name in ("skills", "agents", "rules", "commands"))
    check_discovery(folders, managed, config / "skills/supercodex", profiles | {home})
    return config


def verify(plugin, files):
    directory(plugin)
    expected = {Path(name) for name in files}
    expected.update(parent for name in files for parent in Path(name).parents if parent != Path("."))
    pending = [plugin]
    while pending:
        for path in pending.pop().iterdir():
            relative = path.relative_to(plugin)
            if relative not in expected:
                raise ValueError(f"Unexpected plugin entry: {path}")
            expected.remove(relative)
            if str(relative) in files:
                if hashlib.sha256(read_file(path)).hexdigest() != files[str(relative)]:
                    raise ValueError(f"Modified plugin file: {path}")
            else:
                directory(path)
                pending.append(path)
    if expected:
        raise ValueError(f"Missing plugin entry: {plugin / min(expected)}")


def record(checkout, files):
    return (json.dumps({"checkout": checkout, "files": files}, sort_keys=True, indent=2) + "\n").encode()


def verify_update(plugin, files, pending, data):
    verify(plugin, files)
    if read_file(pending) != data:
        raise ValueError(f"Invalid staged ownership record: {pending}")


def installed(plugin, state):
    if not present(state):
        if present(plugin):
            raise ValueError(f"Unowned plugin: {plugin}")
        return None
    data = read_file(state)
    owner = json.loads(data)
    if isinstance(owner, dict) and owner.keys() == {"checkout", "files"}:
        checkout, files = owner["checkout"], owner["files"]
        if (
            isinstance(checkout, str) and Path(checkout).is_absolute()
            and isinstance(files, dict) and ".claude-plugin/plugin.json" in files
            and all(re.fullmatch(r"\.claude-plugin/plugin\.json|skills/[a-z][a-z0-9-]*/SKILL\.md|agents/[a-z_]+\.md", name)
                    for name in files)
            and data == record(checkout, files)
        ):
            verify(plugin, files)
            return owner
    raise ValueError(f"Invalid ownership record: {state}")


def install(checkout, config, adaptations):
    plugin = config / "skills/supercodex"
    state = config / ".supercodex.json"
    update = config / ".supercodex-update"
    previous = update / "previous"
    staged = update / "next"
    pending = update / "state.json"
    recovery = f"Check for an active or interrupted update in {update}. Preserve backups and verify ownership before recovery."
    if present(update):
        raise ValueError(recovery)
    old = installed(plugin, state)
    generated = render(checkout, adaptations)
    files = {name: hashlib.sha256(text.encode()).hexdigest() for name, text in generated.items()}
    data = record(str(checkout), files)
    if old and data == record(old["checkout"], old["files"]):
        return
    update.mkdir(mode=0o700, parents=True)
    try:
        write_plugin(staged, generated)
        with pending.open("xb") as output:
            output.write(data)
        verify_update(staged, files, pending, data)
        plugin.parent.mkdir(exist_ok=True)
        directory(plugin.parent)
        if installed(plugin, state) != old:
            raise ValueError(f"Plugin changed during installation: {plugin}")
        committing = False
        try:
            if old:
                os.replace(plugin, previous)
            os.replace(staged, plugin)
            verify_update(plugin, files, pending, data)
            committing = True
            os.replace(pending, state)
        except (OSError, ValueError, KeyboardInterrupt):
            if not committing or present(pending):
                if not present(staged) and present(plugin):
                    os.replace(plugin, staged)
                if present(previous):
                    os.replace(previous, plugin)
            raise
        if old:
            verify(previous, old["files"])
            shutil.rmtree(previous)
    finally:
        if present(previous) or (present(pending) and not present(staged)):
            print(recovery, file=sys.stderr)
        else:
            if present(staged):
                shutil.rmtree(staged)
            pending.unlink(missing_ok=True)
            update.rmdir()


if __name__ == "__main__":
    try:
        root = Path(__file__).resolve(strict=True).parents[1]
        config = profile(Path(os.environ["HOME"]), root)
        install(root, config, sys.argv[1:])
        print(f"Installed {config / 'skills/supercodex'} from {root}")
    except (OSError, ValueError, RuntimeError) as error:
        sys.exit(f"Claude installation failed: {error}")
