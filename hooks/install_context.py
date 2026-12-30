import argparse
import hashlib
import json
import os
import re
import shlex
import stat
import subprocess
import sys
import tempfile
import tomllib
from pathlib import Path


def hook_block(script):
    command = shlex.join([str(Path(sys.executable).resolve(strict=True)), "-IB", str(script)])
    return (
        '[[hooks.PreToolUse]]\n'
        'matcher = "Bash"\n'
        f'hooks = [{{ type = "command", command = {json.dumps(command, ensure_ascii=False)}, timeout = 5 }}]\n'
    )


def updated_config(original, script):
    text = original.decode()
    parsed = tomllib.loads(text)
    records = parsed.setdefault("hooks", {}).setdefault("PreToolUse", [])
    block = hook_block(script)
    entry, = tomllib.loads(block)["hooks"]["PreToolUse"]
    if "supercodex/context-" in text:
        matches = re.findall(r"supercodex/(context-[0-9a-f]{64}\.py)", text)
        if len(matches) != 1 or text.count("supercodex/context-") != 1:
            raise ValueError("Review conflicting Supercodex context hooks.")
        previous = hook_block(script.with_name(matches[0]))
        if previous not in text:
            pattern = re.escape(previous).replace(
                re.escape(str(Path(sys.executable).resolve())),
                r"/(?:opt/homebrew|usr/local)/Cellar/python@3\.\d+/[\d._]+/"
                r"Frameworks/Python\.framework/Versions/3\.\d+/bin/python3\.\d+",
            )
            if match := re.search(pattern, text):
                previous = match.group()
        old, = tomllib.loads(previous)["hooks"]["PreToolUse"]
        if previous not in text or records.count(old) != 1:
            raise ValueError("Review modified Supercodex context hook before reinstalling.")
        records[records.index(old)] = entry
        text = text.replace(previous, block)
    else:
        records.append(entry)
        text += ("\n" if text and not text.endswith("\n") else "") + block
    if tomllib.loads(text) != parsed:
        raise ValueError("Cannot safely merge context hook into config.toml.")
    return text.encode()


def check_path(path, directory=False):
    if path.is_symlink():
        raise ValueError(f"Refusing symlink: {path}")
    if not path.exists():
        return
    info = path.stat()
    if directory:
        if not stat.S_ISDIR(info.st_mode):
            raise ValueError(f"Expected a directory: {path}")
    elif not stat.S_ISREG(info.st_mode) or info.st_nlink != 1:
        raise ValueError(f"Expected a regular file without hard links: {path}")


def config_permissions(config):
    if not config.exists():
        return 0o600, -1
    info = config.stat()
    if info.st_uid != os.geteuid():
        raise ValueError(f"Expected a config owned by the current user: {config}")
    if sys.platform == "darwin":
        listing = subprocess.check_output(["/bin/ls", "-lde", str(config)])
        has_acl = b"\n " in listing
    else:
        has_acl = "system.posix_acl_access" in os.listxattr(config)
    if has_acl:
        raise ValueError(f"Review custom ACL on {config} before installing.")
    return stat.S_IMODE(info.st_mode), info.st_gid


def install(dry_run):
    home = Path(os.getenv("CODEX_HOME") or Path.home() / ".codex").absolute()
    directory = home / "supercodex"
    config = home / "config.toml"
    source = Path(__file__).with_name("context_usage.py")
    check_path(source)
    data = source.read_bytes()
    if not data:
        raise ValueError(f"Empty hook: {source}")
    script = directory / f"context-{hashlib.sha256(data).hexdigest()}.py"
    check_path(home, directory=True)
    check_path(directory, directory=True)
    check_path(config)
    check_path(script)
    if directory.exists() and stat.S_IMODE(directory.stat().st_mode) != 0o700:
        raise ValueError(f"Expected private directory (0700): {directory}")
    if script.exists() and (script.read_bytes() != data or stat.S_IMODE(script.stat().st_mode) != 0o500):
        raise ValueError(f"Review conflicting hook file: {script}")
    original = config.read_bytes() if config.exists() else b""
    updated = updated_config(original, script)
    mode, group = config_permissions(config)
    if dry_run:
        print(f"Context hook preview for {config}\n{hook_block(script)}", end="")
        return
    directory.mkdir(mode=0o700, parents=True, exist_ok=True)
    if not script.exists():
        with script.open("xb") as stream:
            stream.write(data)
            os.fchmod(stream.fileno(), 0o500)
    if updated != original:
        with tempfile.NamedTemporaryFile(dir=home, delete=False) as stream:
            temporary = Path(stream.name)
            try:
                stream.write(updated)
                stream.flush()
                os.fchown(stream.fileno(), -1, group)
                os.fchmod(stream.fileno(), mode)
                check_path(config)
                if (config.read_bytes() if config.exists() else b"") != original:
                    raise ValueError(f"Configuration changed during installation: {config}")
                temporary.replace(config)
            finally:
                temporary.unlink(missing_ok=True)
        print(f"Review and trust the new context hook in Codex /hooks: {script}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--dry-run", action="store_true")
    try:
        install(parser.parse_args().dry_run)
    except (tomllib.TOMLDecodeError, UnicodeError, AttributeError):
        sys.exit("Review invalid or incompatible config.toml before installing the context hook.")
    except (OSError, ValueError, subprocess.CalledProcessError) as error:
        sys.exit(f"Context hook installation failed: {error}")
