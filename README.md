# Supercodex

One set of skills and specialist roles for Codex and Claude Code. Use either host to understand, plan, build and check software.

[Installation](#installation) · [Verify your installation](#verify-your-installation) · [Existing projects](#existing-projects) · [Workflow cheat sheet](#workflow-cheat-sheet) · [Skill catalog](#choose-a-skill)

Start with `$help` to choose a workflow or `$help check` to inspect your installation.
For everyday questions use `$explain` to trace behavior, `$inspect` to judge a claim
or check rules, and `$suggest` to decide what to do next.

## Installation

For a user-wide installation on macOS or Linux, run either command from a trusted Supercodex checkout, or run both separately. Keep the checkout in place and open a fresh session in the project you want to work on.

| Host | Prerequisites | Install or update | First prompt |
| --- | --- | --- | --- |
| Codex | Bash and Git | `bash install.sh` | `$help` |
| Claude Code | Bash, Python 3.11+ with PyYAML and [personal plugins](https://code.claude.com/docs/en/plugins/create#make-a-plugin-load-in-every-session) enabled | `bash install.sh --claude` | `/supercodex:help` |

Examples below use Codex syntax. On Claude Code, replace `$` with `/supercodex:` in workflow commands, keeping the arguments. For example, `$context refresh` becomes `/supercodex:context refresh`. Native `/context` still shows Claude's context usage.

Both hosts read the same workflow files. Edits to workflow bodies and shared policies take effect in a fresh session. Reinstall after changes to role definitions or the skill list. Keep one coordinator per task when switching hosts. Read the project's handoff and recheck permissions before resuming.

**Upgrading to 15 skills.** Rerun the install command for each host you use.
`$inspect` now handles the former `$recheck` workflow. Use `$grill-me` or
`$grill-with-docs` for the [shared interview](third-party-skills/grilling/INTERVIEW.md).
The former `$grilling` command is now an internal guide. Codex retires matching obsolete
links after installing replacements. Claude regenerates the command list.
[Verify your installation](#verify-your-installation) after upgrading.

### Python setup

For project installs and Claude Code, run this once from the Supercodex checkout
with Python 3.11 or newer. On Apple Silicon with Homebrew you can substitute
`/opt/homebrew/bin/python3.12` for `python3` in both commands.

```sh
python3 -m venv --without-pip .venv
python3 -m pip --python .venv/bin/python install -r requirements.txt
```

This uses the base interpreter's pip (22.3+) to install PyYAML only inside
`.venv`. Rerun the second command when [requirements.txt](requirements.txt)
changes. A standard venv with its own pip works too.

`install.sh` uses the checkout's `.venv/bin/python` without activation. If
`.venv` is absent it uses `python3` on PATH. Only Claude requires PyYAML.
The installer never installs dependencies. The user-wide Codex context hook
keeps its separate interpreter selection.

### Install in a directory

Use `--project PATH` to install in an existing directory and the Git repositories
beneath it. Both scoped modes require Python 3.11+. Claude also needs PyYAML and
support for trusted project plugins. Run from the Supercodex checkout.

```sh
bash install.sh --project ~/workspace --dry-run
bash install.sh --project ~/workspace
bash install.sh --claude --project ~/workspace
```

Review the listed roots before confirming. Use `--yes` for unattended installs
in a trusted workspace. Rerun the same command after cloning another repository,
moving the checkout or updating the toolkit. The installer skips directory links,
hidden folders, submodules and common dependency and build folders. The workspace
root and each discovered Git root receive their own installation, including the
toolkit repo itself if it is inside the workspace.

| Host | Project files |
| --- | --- |
| Codex | Skill links in `.agents/skills/`, role copies in `.codex/agents/` and a local `AGENTS.md` when no guide applies |
| Claude Code | Generated plugin in `.claude/skills/supercodex/` and a local `CLAUDE.md` when absent |

The installer previews changes and checks for conflicts across all roots before
writing. Each host records ownership in its own `.supercodex.json` under
`.codex/` or `.claude/`. Keep machine-specific files out of shared commits.
In ordinary Git checkouts, scoped installs append exact generated paths to
`.git/info/exclude`. Project guides stay in control. If a guide already exists,
add any desired policy links yourself. On upgrade, the installer removes a
legacy policy suffix only when the file exactly matches the indexed content
plus that recorded suffix. Other edits are preserved. After customizing a
generated guide, rerun setup to release its local exclusion.

Review and unstage any previously staged generated files before upgrading.
The installer never updates the index. Select the Git root when targeting
a repository. Linked worktrees need matching shared excludes in advance.
If Git still lists generated files, the installer rolls back that host's changes.
Scoped installs leave global settings and Git ignores alone. Existing global installs stay
active and can cause duplicate skills. Run `$help check` or
`/supercodex:help check` in a fresh trusted session to check both scopes.

If an update stops, preserve the host's `.supercodex-update/` directory and
installation record. Once no installer is running, compare `previous/` with
the live paths and the record before restoring backups. Resolve local changes
before retrying. Never discard a backup or edit the record to force an update.

### Claude Code

Without `--project`, `--claude` generates a [personal plugin](claude/README.md) in `${CLAUDE_CONFIG_DIR:-$HOME/.claude}/skills/supercodex/` and records ownership separately. The plugin reads shared policies and workflows from this checkout when invoked. Reinstall after moving the checkout or changing skill metadata or the generator. See the [removal and recovery guide](claude/README.md#update-or-remove) before moving installed files. Removing it leaves shared source edits in place.

**Claude-only installs leave Git ignores unchanged.** Before staging, check for `.supercodex/handoffs/`. To keep handoffs local in one repository, optionally add `.supercodex/handoffs/` to its [local exclude file](https://git-scm.com/docs/gitignore) (normally `.git/info/exclude`). Already tracked files stay tracked.

### Codex

The global [Codex installer](#what-the-installer-changes) links skills and copies roles.
With Python 3.11+ it also installs the [coordinator context hook](#coordinator-context-hook).
Otherwise it warns and skips the hook.
Project and Claude installs leave Codex user settings alone.

#### Coordinator context hook

To preview or install just the user hook, run these from the checkout with Python 3.11+.

```sh
bash install.sh --context-hook --dry-run
bash install.sh --context-hook
```

The hook reads the current session transcript locally only for
`echo supercodex-context`. Follow the [verification steps](#verify-your-installation)
to review and trust it. The hook reports usage and `$attack` decides whether to delegate.

<details>
<summary>Updating skills and agents</summary>

For project installs, rerun the same scoped command. For global installs, linked skill edits need no reinstall. If you have the local `link.sh` helper,
run `bash link.sh context` here to add just `$context` and open a fresh chat.
Otherwise, or for renames and [role](agents/) changes, rerun `bash install.sh`
and restart Codex.

</details>

### Verify your installation

After installing or updating, open a fresh trusted session at the project root
in each host you use. Claude Code looks for the project plugin where you start it.

- [ ] **Codex** — Run `$help check`.
- [ ] **Claude Code** — Run `/supercodex:help check`.
- [ ] **Inventory** — Expect 15 skills and seven specialist roles. Check for missing, duplicate or stale entries. Explicit-only skills may be absent from the automatic list.
- [ ] **Codex hook, if installed** — Open **Settings → Hooks** or `/hooks`. Find the `PreToolUse` command under `$CODEX_HOME/supercodex/` (default `~/.codex/supercodex/`). Review the [helper](hooks/context_usage.py) and trust it only if you approve. Recheck trust after a hook update.
- [ ] **Live hook check** — Send this prompt in a fresh Codex chat after trusting the hook.

```text
Run echo supercodex-context as a standalone exec_command.
On Desktop, use the following as the entire functions.exec call.
text(await tools.exec_command({cmd:"echo supercodex-context"}))
Report the fresh Supercodex context hook message, including usage and the delegation decision.
```

A successful reading starts with `Supercodex context usage.total_tokens=` and
reports `Continue locally.` below 50% or `Delegate.` at 50% or above.
The shell echo alone proves nothing about hook delivery. If the message is
missing or usage is unknown, check the hook path and trust, then retry in a
fresh chat. Codex `$attack` delegates edits without a trusted reading.

## Existing projects

![Use $context for a briefing, $context check to assess the map and $context refresh to save it. Trace behavior with $explain, assess bugs and rules with $inspect or identify coverage gaps with $validate check. Authorize $attack before running $validate. Use $validation-skills to create missing guides, check to report gaps or refresh to update them. Use $correct to investigate mistakes and approve edits separately.](assets/existing-project-workflow.svg)

### First use in a project (optional)

For each project you work on regularly, open it in your chosen host and send this once
to create a [project map](#what-gets-saved) for future chats.

```text
$context refresh
```

Either host can get oriented without a map. Creating or updating one requires an explicit request. Run the same prompt again when major changes make the map stale.

## Workflow cheat sheet

Send one command at a time. A bare command uses the current conversation,
supplied material and active project. If a necessary target is unclear, expect
a focused question. Prior discussion alone never authorizes extra work.

- **Default** performs the task in the catalog below.
- **`check`** assesses current evidence and reports gaps and recommended
  changes in chat. No file writes, tests, reproductions or repairs.
- **`refresh`** updates the existing document or guide in place. It preserves
  human notes and decisions. Only `$context refresh` also creates a missing map.

Use these operations only where listed. Keep any target after the operation,
as in `$plan check WP-02` or `/supercodex:plan check WP-02`.

| Goal | Example |
| --- | --- |
| Understand behavior or assess a report | `$explain Who calls this endpoint?` or `$inspect Is this screenshot evidence of a bug?` |
| Audit changed rules | `$inspect Check this implementation against the updated project rules.` |
| Check a saved map before updating | `$context check` → `$context refresh` |
| Choose and design a feature | `$suggest` → choose an idea → `$grill-me` or `$grill-with-docs` → approve the spec |
| Revisit a plan | `$plan check` → resolve open decisions → `$plan refresh` |
| Implement a fix | `$inspect` → agree on a fix → `$attack` → `$validate` |
| Work unattended | Agree on scope and acceptance criteria → `$overnight` → optional `$review` |
| Check coverage before running tests | `$validate check` → `$validate` |
| Maintain app guides | `$validation-skills check` → `$validation-skills refresh` |
| Prevent repeated assistant mistakes | `$correct` → approve any edits → `$inspect` for affected rules |

### Large feature example

![Choose an idea with $suggest, agree on a spec with $grill-with-docs and approve a $plan. Authorize $attack for each package, run $validate and use $review for a guide including local edits from this task. Validate the whole feature. Use $plan check to find gaps without edits, $plan refresh to update the plan and $review refresh to preserve review notes. Use $correct to investigate mistakes and $inspect to check revised rules.](assets/feature-workflow.svg)

Skip unnecessary steps. Verify the integrated workflow after the last package.
**Approving a spec, design or plan doesn't authorize implementation.** Specify the scope separately.

```text
$plan Break the approved redesign into work packages.
$plan Revise WP-02 to preserve the existing API contract.
$attack Implement WP-01 only.
$validate Run the paging tests and verify each result appears once after reload.
$review Include my uncommitted changes.
```

## Choose a skill

Both hosts support 15 public skills. Nine allow automatic selection.
The six marked **explicit** require a direct request. A command can be
installed even when it is absent from the automatic list.

| Skill | Default when invoked alone | `check` assesses | `refresh` updates |
| --- | --- | --- | --- |
| [`$help`](help/SKILL.md) | Introduce common tasks or recommend the next prompt in this chat | Installation and discovery | — |
| [`$context`](context/SKILL.md) | Brief me on the current project or focus | Project map accuracy and gaps | Project map, creating it if missing |
| [`$explain`](explain/SKILL.md) | Explain the current subject, callers and data flow | — | — |
| [`$inspect`](inspect/SKILL.md) | Assess the current subject, impact and relevant rules read-only. Ask for a compliance audit to check every applicable rule in scope. | — | — |
| [`$suggest`](suggest/SKILL.md) | Evaluate current ideas or recommend the next worthwhile step | — | — |
| [`$grill-me`](third-party-skills/grill-me/SKILL.md) **explicit** | Interview me about the current idea and agree on a spec in chat | — | — |
| [`$grill-with-docs`](third-party-skills/grill-with-docs/SKILL.md) **explicit** | Interview me and maintain design documentation | Existing spec against decisions and requirements | Existing spec |
| [`$domain-modeling`](third-party-skills/domain-modeling/SKILL.md) | Resolve project terminology and record agreed terms and decisions | Glossary and decision consistency | Existing terms and decision records |
| [`$plan`](plan/SKILL.md) | Resolve technical choices and plan the agreed objective in verifiable packages | Dependencies, progress, requirements and gaps | Existing plan, preserving stable IDs |
| [`$attack`](attack/SKILL.md) **explicit** | Check coordinator context, implement the authorized task, review by risk and run unit tests | — | — |
| [`$validate`](validate/SKILL.md) **explicit** | Verify current work against requirements, including applicable live checks | Coverage and available results without execution | — |
| [`$overnight`](overnight/SKILL.md) **explicit** | Start or resume agreed implementation and validation unattended, with one correction round across resumes | — | — |
| [`$review`](review/SKILL.md) | Write a human IDE walkthrough of the current change | Guide accuracy and topics to reopen | Existing review guide |
| [`$correct`](third-party-skills/correct/SKILL.md) | Investigate the latest assistant mistake and propose prevention. Wait for approval before edits. | — | — |
| [`$validation-skills`](validation-skills/SKILL.md) **explicit** | Create missing validation guides for the current app | Guide accuracy and workflow coverage | Existing guides and feature maps |

Skills [check the project map](instructions/working-agreements.md#project-documentation)
if present and reuse it while unchanged. Explicit `$context` gives a briefing.
General help needs no project.

## What gets saved

- **Project map.** `$context refresh` creates or updates `.supercodex/context.md`
  unless the project specifies another location. Aim for 1,000 tokens or fewer.
  Use relative links to source files and docs instead of repeating details.
  Keep essential information even if the map runs longer. Never pad a shorter
  map. Plain `$context` is read-only. Skills verify relevant claims against
  current files before relying on them.
- **Plans.** New small plans stay in chat. New substantial plans save automatically in the
  project's planning location or `.supercodex/plans/<task-slug>.md`. Say “chat only”
  or specify a path to override. Refresh preserves the current location and unaffected package IDs.
- **Reviews.** `$review against main` compares changes from the merge base
  to the branch tip. For committed changes only, say so explicitly.
  By default the guide also covers identifiable local changes from the active
  task. Request other local changes explicitly. Open `<branch-slug>.md` in
  the project root alongside your diff. `$review since last review` keeps notes
  and reopens affected items.
- **Design docs.** `$grill-me` keeps the spec in chat. `$grill-with-docs`
  uses the project's spec location or asks where to save it. Domain modeling
  uses the project's glossary and decision register.
- **Verification.** `$validate` may add tests, fixtures or test helpers, never
  product fixes. Use `$validate existing tests only` to run just existing tests.
  App guides live in the project as described below.
- **Progress.** The coordinator maintains one [living handoff](instructions/working-agreements.md#living-handoffs)
  for each overnight run or substantial task that's costly to resume.
  It records progress, checks, blockers and the next authorized action.

Check project maps, plans and review guides before staging. Only the Codex installer adds a handoff ignore pattern.

## Project validation

`$validation-skills` defaults to `create` for one app and skips existing guides.
`refresh` checks existing guides and feature maps, corrects stale steps, adds
missing coverage and flags possible app regressions.
Use `check` for an evidence-based assessment. Preview lists targets only.
Batch writes wait for your selection, even when you request all apps.

```text
$validation-skills
$validation-skills create for the search app
$validation-skills refresh pagination in the search app
$validation-skills refresh all apps under ~/projects, preview only
```

Version each app's `.agents/skills/validate-<app>/` in its repository.
`$validate` and `$overnight` automatically read matching guides, skip ambiguous
matches and fill gaps from code and tests. Both hosts read these guides as files in the active project. You can use `/supercodex:validate` without registering an app command in Claude.

## Coordination and permissions

The [coordinator](instructions/delegation.md) normally implements directly.
Delegate when separate work or expertise helps. Every change gets a self-review.
Material behavior risks require independent correctness review, meaningful
complexity risks require scope review, and sensitive access changes require
security review. Stricter workflows such as `$overnight` keep their own requirements.

[`$attack`](attack/SKILL.md#coordinator-context) hands implementation and fixes
to a fresh agent at **50% or more of the coordinator's usable context window**.
Codex also delegates without a fresh, trusted [hook](#coordinator-context-hook)
reading below 50%. Claude Code uses signs of context pressure if usage is unavailable.

`context_explorer` requires separate jbcontext setup. Claude uses the seven `supercodex:<role>` agents with the session model. Its five read-only roles can use Read, Glob and Grep. The coordinator supplies authorized command evidence. The two implementation roles inherit the session's tools.

Project restrictions apply. Skills grant no Git or deployment permissions.
Creating or removing [worktrees](instructions/worktrees.md) requires explicit
approval, even overnight.

## What the installer changes

`bash install.sh` uses local files. `CODEX_HOME` overrides `~/.codex`.

| Destination | Change |
| --- | --- |
| `~/.agents/skills/` | Links all skills to this checkout. |
| `~/.codex/agents/` | Copies seven [specialist roles](agents/) as regular TOML files. |
| `~/.codex/config.toml` and `~/.codex/supercodex/` | Registers a Bash `PreToolUse` hook and copies its versioned script when Python 3.11+ is available. Leaves trust decisions to you. |
| Global `AGENTS.md` or nonempty `AGENTS.override.md` | Links the [working agreements](instructions/working-agreements.md) and [delegation policy](instructions/delegation.md). |
| Global Git ignore file | Adds `.supercodex/handoffs/` once. Tracked files stay tracked. |

<details>
<summary>Conflicts, renames and Git ignore settings</summary>

Edit roles here. Linked roles may appear in Codex but fail to launch. The installer
replaces links to these definitions, adopts identical copies and uses hashes in
`$CODEX_HOME/.supercodex-agents` to refresh unchanged copies. On conflict, compare
files, merge wanted edits into Supercodex, move the conflicting file aside and rerun.
After renames, the installer retires only known obsolete `verify`, `create-validation-skill`,
`recheck` and `grilling` links once their replacements are installed.

The installer respects `core.excludesFile`, falling back to
`$XDG_CONFIG_HOME/git/ignore` or `~/.config/git/ignore`. Setting the file to
`/dev/null` skips the ignore update.

</details>

## Optional Git rules

### Claude Code permissions

The installer leaves settings and permissions alone. If access to the shared checkout is blocked, review the path Claude reports. To allow workflow reads across projects, replace `~/projectsplus/supercodex` with your trusted checkout path in each rule. The Git examples are independent of that read grant. Merge only the entries you want into the matching lists in your Claude user settings (`~/.claude/settings.json` by default), preserving existing rules and hooks.

```json
{
  "permissions": {
    "allow": [
      "Read(~/projectsplus/supercodex/README.md)",
      "Read(~/projectsplus/supercodex/instructions/*.md)",
      "Read(~/projectsplus/supercodex/*/SKILL.md)",
      "Read(~/projectsplus/supercodex/third-party-skills/*/*.md)"
    ],
    "ask": ["Bash(git commit *)", "Bash(git push *)", "Bash(git reset *)"],
    "deny": ["Bash(git reset --hard *)"]
  }
}
```

[Claude checks deny before ask and allow](https://code.claude.com/docs/en/permissions). These read rules cover the catalog, policies, skills and format guides. They grant no access to the checkout's handoffs. Other settings can grant additional access. The Bash rules prompt for direct commits, pushes and resets, and block `git reset --hard` with or without trailing arguments. They match specific command forms. For example, the push rule misses `git -C repo push`.

### Codex Git rules

Review [git.rules](rules/git.rules), run `bash install.sh --git-rules` and restart
Codex. This global-only option links the file into `~/.codex/rules/`.

Outside the sandbox, [Codex rules](https://developers.openai.com/codex/rules/)
forbid the `git reset --hard` prefix and prompt for listed commands such as
`git push`. Prefixes like `git -C repo push` differ. Check a match without running Git.

```sh
codex execpolicy check --rules rules/git.rules -- git push origin main
```

## Third-party skills and attribution

[`$correct`](third-party-skills/correct/SKILL.md) adapts
[Lauren Tan’s pstack skill](https://github.com/cursor/plugins/blob/main/pstack/skills/correct/SKILL.md),
© 2026 Lauren Tan, [MIT](third-party-skills/correct/LICENSE).
It separates investigation from approved changes and leaves lint and CI setup to the project.

The interview and domain workflows, including the internal guide, adapt [Matt Pocock’s work](https://github.com/mattpocock/skills/tree/61703f8f71d668e40369940cc95e0d758d02e67b/skills),
© 2026 Matt Pocock, [MIT](third-party-skills/LICENSE). They use relative references,
explicit spec approval and project documentation paths. The three original
[import hashes](third-party-skills/skills-lock.json) predate customization.
