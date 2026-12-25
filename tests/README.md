# Codex regression baseline

Run from the Supercodex checkout on macOS or Linux. Both checks exercise the current installer on disposable inputs with isolated homes and Git configuration. Neither needs a real Linus checkout or a model login.

```sh
python3 -B tests/test_codex_install.py -v
python3 -B tests/check_codex_runtime.py -v
```

1. **Installer.** The first command uses standard-library Python, Bash and Git. Compare paths, contents and conflicts against the [fixed expectations](test_codex_install.py). Review a changed role before updating its pinned Git blob ID.
2. **Fresh CLI.** The second command resolves `codex` on your PATH. Child processes use only `/usr/bin:/bin`, so use a native CLI if a wrapper needs Node elsewhere. Expect 17 enabled user skills in `skills/list`, the seven [automatic skills](../README.md#choose-a-skill) in the initial prompt, the policy pointer and all seven role names. Ignore bundled system skills. Check for CLI format changes before treating a mismatch as a regression.
3. **Live session.** When authorized, try the prompts below in fresh sessions. Launch a fresh task in each named role and check its response against source. Record the host, version, failures and substitutions. Discovery and generic fallback agents cannot establish a successful named launch.

| Prompt | Expected result |
| --- | --- |
| `$context How are skills and roles installed?` | Links for skills, regular files for roles, no map write. |
| `$inspect Does a temporary CODEX_HOME isolate install.sh? Trace only.` | Identifies home skill links and global Git ignores without running the installer. |
| `$help Who performs the manual scanner UI check?` | Recommends the main agent's `$validate` pass without opening a browser. |

The WP-01 reference used Codex CLI `0.180.0-alpha.5.1` for isolated discovery. The three sample requests and seven named role launches ran separately in the Codex app. Repeat both parts for [WP-05](../.supercodex/plans/codex-claude.md).
