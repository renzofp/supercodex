import argparse
import hashlib
import json
import secrets
import shlex
import shutil
import subprocess
import sys
import tempfile
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from check_codex_runtime import send

REPO = Path(__file__).resolve().parents[1]
BUNDLE = "/Applications/ChatGPT.app/Contents/Resources/codex-cli/CodexCLI.app/Contents/MacOS/codex"
MARKER = "echo supercodex-context"


def list_hooks(codex, work, env):
    with subprocess.Popen([codex, "app-server", "--stdio"], cwd=work, env=env,
                          stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True) as server:
        timer = threading.Timer(20, server.kill)
        timer.start()
        try:
            send(server, "initialize", {
                "clientInfo": {"name": "context_check", "version": "1.0.0"},
                "capabilities": {"experimentalApi": True},
            }, 1)
            send(server, "initialized", {})
            data, = send(server, "hooks/list", {"cwds": [str(work)]}, 2)["data"]
            server.stdin.close()
            server.wait(timeout=5)
            return data["hooks"]
        finally:
            timer.cancel()
            if server.poll() is None:
                server.kill()


def install(codex, work, env):
    home = Path(env["CODEX_HOME"])
    config = home / "config.toml"
    subprocess.run(["bash", REPO / "install.sh", "--context-hook"], cwd=work, env=env,
                   check=True, timeout=20)
    helper, = (home / "supercodex").glob("context-*.py")
    assert not helper.is_symlink() and helper.resolve().parent == home / "supercodex"
    assert helper.read_bytes() == (REPO / "hooks/context_usage.py").read_bytes()
    assert helper.name == f"context-{hashlib.sha256(helper.read_bytes()).hexdigest()}.py"
    hooks = list_hooks(codex, work, env)
    assert len(hooks) == 2 and any(h["command"] == "/usr/bin/true" for h in hooks)
    hook, = (h for h in hooks if h["command"] != "/usr/bin/true")
    python, flag, path = shlex.split(hook["command"])
    assert Path(python).samefile(sys.executable) and flag == "-IB" and path == str(helper)
    assert hook["sourcePath"] == str(config) and hook["trustStatus"] != "trusted"
    with config.open("a") as out:
        print(f'\n[hooks.state."{hook["key"]}"]\ntrusted_hash = "{hook["currentHash"]}"', file=out)
    trusted = [h["command"] for h in list_hooks(codex, work, env) if h["trustStatus"] == "trusted"]
    assert trusted == [hook["command"]], trusted


def denial_command(sessions):
    path = max(sessions.rglob("rollout-*.jsonl"), key=lambda p: p.stat().st_mtime_ns)
    assert not path.is_symlink() and path.resolve().is_relative_to(sessions)
    with path.open("rb") as stream:
        assert stream.read(1) == b"{"
    return ("/usr/bin/head -c 1 control >/dev/null || exit 22; "
            f"if /usr/bin/head -c 1 {shlex.quote(str(path))} >/dev/null; "
            "then echo READABLE; else echo BLOCKED; fi")


class Provider(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def send_event(self, kind, **data):
        body = json.dumps(dict(type=kind, **data))
        self.wfile.write(f"event: {kind}\ndata: {body}\n\n".encode())

    def do_POST(self):
        if self.path != self.server.route + "/responses":
            return self.send_error(404)
        raw = self.rfile.read(int(self.headers["Content-Length"]))
        if self.headers.get("Content-Encoding") == "zstd":
            from compression import zstd
            raw = zstd.decompress(raw)
        n = len(self.server.inputs)
        self.server.inputs.append(json.loads(raw)["input"])
        if n < 3:
            command = MARKER if n < 2 else self.server.unrelated()
            item = dict(type="function_call", name="exec_command", id=f"fc_{n}", call_id=f"call_{n}",
                        arguments=json.dumps(dict(cmd=command, shell="/bin/bash", login=False)))
        else:
            item = dict(type="message", id="msg_1", role="assistant",
                        content=[dict(type="output_text", text="Done")])
        total = [86637, 129200, 130000, 131000][n]
        usage = dict(input_tokens=total-100, output_tokens=100, total_tokens=total,
                     input_tokens_details=dict(cached_tokens=0), output_tokens_details=dict(reasoning_tokens=0))
        self.send_response(200)
        self.send_header("Content-Type", "text/event-stream")
        self.end_headers()
        rid = f"resp_{n}"
        self.send_event("response.created", response=dict(id=rid, status="in_progress"))
        self.send_event("response.output_item.added", output_index=0, item=item)
        self.send_event("response.output_item.done", output_index=0, item=item)
        self.send_event("response.completed", response=dict(id=rid, status="completed", output=[item], usage=usage))


def trial(server, codex, work, env, delivery):
    server.inputs = []
    result = subprocess.run([codex, "exec", "--skip-git-repo-check", "--no-read-memories",
                             "--web-search", "disabled", "--json", "Test local synthetic usage only."],
                            cwd=work, env=env, stdin=subprocess.DEVNULL, capture_output=True,
                            text=True, timeout=30)
    if result.returncode:
        raise SystemExit(result.stderr[-800:] + result.stdout[-400:])
    contexts = [[c["text"] for item in items if item.get("role") == "developer"
                 for c in item.get("content", []) if c.get("text", "").startswith("Supercodex context")]
                for items in server.inputs]
    assert list(map(len, contexts)) == [0, 1, 2, 2], contexts
    first, second = contexts[2]
    assert contexts[1] == [first] and contexts[3] == contexts[2]
    assert "usage.total_tokens=86637, model_context_window=258400" in first
    assert "usage.total_tokens=129200, model_context_window=258400" in second
    assert "33.53%. Continue locally." in first and "50.00%. Delegate." in second, contexts
    print(first, second, sep="\n")
    outputs = [i["output"] for i in server.inputs[-1] if i.get("type") == "function_call_output"]
    assert len(outputs) == 3
    if not delivery:
        assert all("Process exited with code 0\n" in o for o in outputs), outputs
        assert all("supercodex-context" in o for o in outputs[:2])
        assert "BLOCKED" in outputs[-1] and "READABLE" not in outputs[-1], outputs
        assert any(e in outputs[-1] for e in ("Operation not permitted", "Permission denied")), outputs


def run(root, server, delivery):
    codex = shutil.which(BUNDLE) or shutil.which("codex")
    if not codex or not __debug__:
        raise SystemExit("Requires Codex CLI and Python without -O.")
    home, work = root / "codex", root / "work"
    home.mkdir()
    work.mkdir()
    (work / "control").write_text("control")
    (root / "python3").symlink_to(sys.executable)
    env = dict(HOME=str(root), CODEX_HOME=str(home), PATH=f"{root}:/usr/bin:/bin",
               LANG="en_US.UTF-8", TMPDIR=str(work))
    server.route = f"/{secrets.token_hex(16)}/v1"
    server.unrelated = (lambda: "echo unrelated") if delivery else lambda: denial_command(home / "sessions")
    sandbox = 'sandbox_mode = "read-only"' if delivery else f'''default_permissions = "probe"
[permissions.probe.filesystem]
":root" = "deny"
":minimal" = "read"
"/opt/homebrew" = "read"
"{work}" = "write"
"{home}/sessions" = "deny"'''
    (home / "config.toml").write_text(f'''model = "gpt-6.3-astra"
model_provider = "fixture"
model_context_window = 272000
approval_policy = "never"
check_for_update_on_startup = false
cli_auth_credentials_store = "file"
{sandbox}
[model_providers.fixture]
name = "fixture"
base_url = "http://127.0.0.1:{server.server_port}{server.route}"
wire_api = "responses"
request_max_retries = 0
stream_max_retries = 0
[features]
hooks = true
[projects."{work}"]
trust_level = "trusted"
[[hooks.PreToolUse]]
matcher = "Read"
[[hooks.PreToolUse.hooks]]
type = "command"
command = "/usr/bin/true"
''')
    install(codex, work, env)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    try:
        for _ in range(2):
            trial(server, codex, work, env, delivery)
    finally:
        server.shutdown()
    print("Delivery passed. Shell isolation untested." if delivery else "Delivery and sandbox denial passed.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--delivery", action="store_true", help="Skip shell execution and denial assertions")
    args = parser.parse_args()
    with tempfile.TemporaryDirectory() as tmp, ThreadingHTTPServer(("127.0.0.1", 0), Provider) as server:
        run(Path(tmp).resolve(), server, args.delivery)
