# One Supercodex skill set for Codex and Claude Code

**Proposed for approval.** The agreed direction is one maintained set of skills, a local Claude Code plugin and unchanged Codex behavior. This plan authorizes no execution.

## What stays shared

- Keep the [17 workflows](../../README.md#choose-a-skill) in their current folders. Keep Codex frontmatter, `agents/openai.yaml`, [seven role TOMLs](../../agents/) and existing Codex paths intact. The [installer](../../install.sh) discovers 12 top-level skills and explicitly selects five adaptations. Reuse that inventory, including its licensing requirements.
- Keep one [delegation policy](../../instructions/delegation.md), [working agreement](../../instructions/working-agreements.md) and [worktree policy](../../instructions/worktrees.md). Separate host instructions from decisions about which role to use, permitted actions, independent review and fallbacks. Project restrictions always apply.
- Both hosts use the target project's maps, plans, handoffs and [app guides](../../validate/SKILL.md#optional-app-guidance). Preserve path checks and file formats. One coordinator owns a task at a time.

## Proposed Claude integration

Use `bash install.sh --claude` for a [personal plugin](https://code.claude.com/docs/en/plugins/create#make-a-plugin-load-in-every-session) in `${CLAUDE_CONFIG_DIR:-$HOME/.claude}/skills/supercodex/`. No marketplace, global instruction imports, permission grants or changes to consumer repositories. Supercodex policy loads with its workflows. Claude can still select the seven automatic skills.

| Generated inside the plugin | Source and behavior |
| --- | --- |
| `.claude-plugin/plugin.json` | Name `supercodex`. Use ordinary `skills/` and `agents/` discovery. No hooks or executable components. |
| `skills/<name>/SKILL.md` | Derive name and description from the original. Map [`allow_implicit_invocation: false`](https://learn.chatgpt.com/docs/build-skills) to [`disable-model-invocation: true`](https://code.claude.com/docs/en/skills#control-who-invokes-a-skill) for the same ten. An omitted policy defaults to automatic eligibility. Preserve arguments. No copied workflow bodies. |
| `agents/<role>.md` | Derive name, description and instructions from TOML. Use [Claude plugin roles](https://code.claude.com/docs/en/plugins/components#agents) with `model: inherit`. Keep Codex model and effort settings in TOML. Allow only `Read`, `Glob` and `Grep` for the five read-only roles. The coordinator supplies authorized command evidence. Neither implementation role gains permissions. |

Record the trusted checkout's resolved path at install time. Each entry point directs Claude to read the shared policies, Claude guidance and original workflow as files. Keep [declared components inside the plugin](https://code.claude.com/docs/en/plugins/loading#in-place-and-copied-plugins). Resolve resources relative to the original skill and project files from the active project. If access fails, report the blocked path and stop that workflow. Never expand permissions or search another checkout.

Workflow and policy edits should apply in a fresh session without regeneration. Reinstall Claude after metadata, inventory, role, generator or checkout-path changes. Use a small Claude-only Python 3.11+ helper with [tomllib](https://docs.python.org/3/library/tomllib.html) and [PyYAML](https://pyyaml.org/wiki/PyYAMLDocumentation) for safe parsing. Check prerequisites before writes. Never install dependencies automatically.

## Work packages

**Codex links are live.** Stage changes to linked workflows and policies in a disposable fixture through WP-05. Keep a task-local patch and original contents across sessions if needed. No second maintained tree or Git worktree. All checks below are proposed. Run only authorized checks and separate live sessions from offline checks.

### WP-01 · Capture Codex behavior before changes

**Backend with coordinator review. No dependencies.** Add focused installer fixtures and a short runtime checklist under `tests/`. Exercise the original installer in isolation before modifying it.

- Isolate `HOME`, `CODEX_HOME`, `CLAUDE_CONFIG_DIR`, `XDG_CONFIG_HOME` and `GIT_CONFIG_GLOBAL` together. Use a controlled [Git excludes file](https://git-scm.com/docs/git-config#Documentation/git-config.txt-coreexcludesFile), fake Linus checkout and no inherited user paths. Abort before writes if a destination escapes. A temporary `CODEX_HOME` alone leaves real skill links and Git ignores exposed.
- Record normalized link targets, role contents and hashes, policy pointer, ignores and conflicts from the original. Cover clean install, repeat, guidance overrides, occupied links, old aliases, `--linus` and `--git-rules` separately and together. Check linked role migration, identical adoption, managed update and refusal to overwrite local edits.
- Capture the 17 names, [seven automatic and ten manual](../../README.md#choose-a-skill), seven regular TOMLs, fresh Codex discovery, representative prompts and actual role launches. Keep expectations independent of the modified installer. Leave real configuration untouched.

### WP-02 · Prove live reads and delegation in Claude

**Backend owns the generator under `claude/`. Depends on WP-01.** Pilot `context`, `inspect` and `architect` only. In the source fixture, draft `instructions/claude.md` and scope the existing launch syntax to Codex. Map named roles to fresh Claude Agent calls using `supercodex:<role>`. Use a separate target project.

- Validate and load with [`--plugin-dir`](https://code.claude.com/docs/en/cli-reference), then prove personal discovery in a fresh isolated configuration without that flag. Check `/supercodex:context` is read-only, an authorized `refresh` writes only the target map and native `/context` still works. Explicit `/supercodex:inspect` must be able to select a fresh `supercodex:architect` without edits or tests.
- Change a harmless marker in the fixture's original workflow. A fresh invocation must see it without rebuilding. A denied or missing file must stop safely. If ordinary reads, discovery or role selection fail, stop rollout and revisit the design before editing shared files.

### WP-03 · Share the workflow wording and complete the plugin

**Depends on WP-02.** The coordinator refines the pilot guidance while backend completes generation. Keep [Codex's exact launch instructions](../../instructions/delegation.md#choose-roles) at their current policy path. Retain named roles, fresh assignments, independent reviews and fallback disclosure.

- Neutralize only host-specific wording in [attack](../../attack/SKILL.md), [validate](../../validate/SKILL.md), [inspect](../../inspect/SKILL.md), [overnight](../../overnight/SKILL.md), [grilling](../../third-party-skills/grilling/SKILL.md) and [domain-modeling](../../third-party-skills/domain-modeling/SKILL.md). Preserve Codex's `@Browser` pass and built-in Playwright fallback. On Claude, if standalone Playwright fails, use an authorized equivalent or report automation blocked. The coordinator separately exercises an authorized [live browser](https://code.claude.com/docs/en/chrome) or reports that pass blocked.
- Render workflow references and [help](../../help/SKILL.md) examples as `/supercodex:<name>` on Claude and `$name` on Codex. Preserve literal filenames and Codex metadata templates. Read the component instructions of explicitly requested compound workflows directly, including [overnight](../../overnight/SKILL.md#run-the-phases) and [grill-with-docs](../../third-party-skills/grill-with-docs/SKILL.md), without making their component skills automatic.
- Generate all 17 entries and seven roles. Check deterministic output, exact invocation lists, role restrictions, nested resources and arguments. Reject ambiguous names, missing metadata files, malformed policy and escaping sources. Quote paths and YAML safely. Never emit [dynamic shell commands](https://code.claude.com/docs/en/skills#inject-dynamic-context).
- Require the Claude entry points to check applicable project instructions, including `AGENTS.md` when [Claude loads only CLAUDE.md](https://code.claude.com/docs/en/memory#agentsmd). Pass project constraints to every delegate. Do not rewrite project files or global settings to resolve a conflict.

### WP-04 · Add opt-in installation and recovery

**Backend owns [install.sh](../../install.sh) and Claude installation. Depends on WP-03.** Dispatch `--claude` before Codex setup or Git access. Reject mixing it with Codex flags. Reuse the existing adaptation list. Keep plain installation and both original flags independent of Claude and Python.

- Before staging, reject overlapping Claude and Codex roots, aliases into managed paths, unrelated files and locally edited output. Validate staged files and track generated ownership and hashes separately. Preserve the last working plugin on failure. Document safe removal, interrupted update recovery and checkout moves.
- Repeat WP-01 in both installation orders. Claude-only installation must leave Codex, Git, Linus and other Claude settings untouched. Cover missing prerequisites, shared or redirected roots, interrupted replacement, repeat updates and a path with spaces. Warn Claude-only users that handoffs may be staged because this path leaves Git ignores untouched.

### WP-05 · Verify both hosts and document rollout

**Depends on WP-04.** Coordinator integrates fresh behavior, scope and security reviews. Update [README](../../README.md) with commands, prerequisites, edit and recovery rules, Claude-only handoff warning and optional local exclusion. Keep [Codex Git rules](../../rules/git.rules) unchanged. Document separate opt-in [Claude permission examples](https://code.claude.com/docs/en/permissions) and matching limits without editing settings.

| Run on both hosts in isolated projects | Required evidence |
| --- | --- |
| Discovery, help and permissions | All 17 entries, seven named roles and the same invocation split. Native Claude commands still work. No automatic implementation. Plan approval starts no work. Honor a project restriction found only in `AGENTS.md` alongside `CLAUDE.md`. |
| Context, interview and app guides | Read-only orientation, explicitly authorized refresh, nested resources, project-local outputs, skipped ambiguous and escaping guides. |
| Authorized implementation and verification | A specialist and fresh behavior and scope reviewers actually launch. A sensitive fixture selects security review. Verify unavailable-role disclosure, test-only validation writes and separate browser results even when Playwright fails. |
| Resume in the other host | Same target handoff and one-correction limit. Recheck current authority and project restrictions. With narrower permissions, defer blocked actions. A handoff never grants access. |

Record host versions, checks and gaps. Hold shared edits until the fixture passes the Codex comparison and Claude checks. Recheck source drift, apply only reviewed changes and confirm fresh Codex behavior. Disabling Claude cannot undo shared edits. On regression restore only those edits from WP-01 and recheck. Live installation, Git changes and publication require separate authorization.
