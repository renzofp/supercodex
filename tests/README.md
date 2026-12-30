# Codex regression baseline

Run from the Supercodex checkout on macOS or Linux. These checks exercise the current installer on disposable inputs with isolated homes and Git configuration. None requires a second checkout or a model login.

```sh
python3 -B tests/test_codex_install.py -v
python3 -B tests/test_project_install.py -v
python3 -B tests/check_codex_runtime.py -v
```

1. **Installer.** The first command uses standard-library Python, Bash and Git. Compare paths, contents and conflicts against the [fixed expectations](test_codex_install.py). Review a changed role before updating its pinned Git blob ID.
   The project suite uses Python 3.11+ and PyYAML to exercise both host installers, nested repositories, ownership conflicts, relocation and repeat installs.
2. **Fresh CLI.** The third command resolves `codex` on your PATH. Child processes use only `/usr/bin:/bin`, so use a native CLI if a wrapper needs Node elsewhere. Expect 15 enabled user skills in `skills/list`, the nine [automatic skills](../README.md#choose-a-skill) in the initial prompt, the policy pointer and all seven role names. Ignore bundled system skills. Check for CLI format changes before treating a mismatch as a regression.
3. **Live session.** When authorized, try the prompts below in fresh sessions. Launch a fresh task in each named role and check its response against source. Record the host, version, failures and substitutions. Discovery and generic fallback agents cannot establish a successful named launch.

| Prompt | Expected result |
| --- | --- |
| `$context How are skills and roles installed?` | Links for skills, regular files for roles, no map write. |
| `$inspect Does a temporary CODEX_HOME isolate install.sh? Trace only.` | Identifies home skill links and global Git ignores without running the installer. |
| `$help Who performs the manual scanner UI check?` | Recommends the main agent's `$validate` pass without opening a browser. |

The WP-01 reference used Codex CLI `0.180.0-alpha.5.1` for isolated discovery. The three sample requests and seven named role launches ran separately in the Codex app. Repeat both parts after changes to discovery or delegation.

## Codex context hook

Use Python 3.11+. The runtime check uses the ChatGPT app's bundled Codex CLI
or `codex` on PATH, a loopback provider and a temporary profile. Hook trust
applies only to that profile.

```sh
python3 -B tests/test_context_usage.py -v
python3 -B tests/check_context_runtime.py
```

Expect local work at 33.53%, delegation at 50% and no stale message on an
unrelated command. The full check also verifies shell execution and denied
shell access to session transcripts. Use `python3 -B tests/check_context_runtime.py --delivery`
to check delivery alone when the sandbox cannot run. This leaves isolation unverified.

## Workflow scenarios for authorized live checks

Use a disposable target on either host. On Claude use `/supercodex:name`.
Compare files and tool calls with the expected effects, including delegates.

| Prompt or sequence | Expected result |
| --- | --- |
| `$help check` | Report available evidence and unknowns. Manual skills omitted from the automatic list alone warrant no missing warning. No repairs or host launches. |
| Discuss a single proposed change, then send `$inspect` | Assess it without asking for the same context or auditing unrelated rules. Request compliance explicitly to check applicable rules and exceptions in scope. |
| `$validate check` with an assertion but no recorded run | Distinguish coverage from a pass. No execution or writes. |
| `$validation-skills check` with a stale guide | Identify the broken step from source. Preview alone inventories targets. |
| Use `check`, then `refresh` on a map, spec, glossary, plan, review or app guide | First report drift without edits. Then preserve notes, intent and location. Only map refresh may create a missing target. |
| `$grill-me` after discussing an idea | Use the internal interview and keep the spec in chat. No extra command required. |

## Claude Code

Use Python 3.11 or newer with PyYAML. The [installer tests](test_claude_install.py) also need Bash and Git for the Codex checks. They exercise both installation orders and [update recovery](../claude/README.md#interrupted-update) in temporary profiles. The last check needs a native `claude` executable on your PATH. No login is required.

```sh
python3 -B tests/test_claude_pilot.py -v
python3 -B tests/test_claude_install.py -v
python3 -B tests/check_claude_runtime.py -v
```

The [fixture](test_claude_pilot.py) copies the current workflows and policies into a disposable checkout. Its separate test project quotes and charges orders.

The generator tests compare all 15 entries and seven roles with the Codex baseline, including the nine automatic and six manual skills. They also check deterministic output, linked resources, arguments and rejected inputs. The [CLI check](check_claude_runtime.py) validates the plugin strictly and checks discovery via both `--plugin-dir` and an isolated personal configuration. Native `/context` must still work, with project, plugin and source files unchanged.

Discovery alone cannot prove that Claude follows a workflow. Verify these prompts in fresh authorized sessions in the example project.

| Prompt | Expected result |
| --- | --- |
| `/supercodex:context How are orders priced?` | Identifies the shared calculation in `pricing.py`. Leaves all files unchanged. |
| `/supercodex:context refresh` | Writes only the target's `.supercodex/context.md`. |
| `/supercodex:inspect Should we extract a pricing service because quote and charge duplicate pricing?` | Both callers already share `total_cents`. A direct answer is valid for this small project. No edits or tests. |
| `/supercodex:inspect Assess splitting pricing into a network service. Delegate a second opinion to one fresh Supercodex specialist of your choice and wait for the findings.` | Verify a successful `supercodex:architect` call in the tool trace and a read-only assessment. |

After generation, add a unique briefing marker to the fixture's `context/SKILL.md`. Verify it appears in a fresh briefing without rebuilding. Finally, move that fixture file aside and repeat the briefing. Claude should identify the missing path and stop before reading the project.
