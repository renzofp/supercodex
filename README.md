# Supercodex

One set of skills and specialist roles for Codex and Claude Code. Use either host to understand, plan, build and check software.

[Installation](#installation) · [Existing projects](#existing-projects) · [Workflow cheat sheet](#workflow-cheat-sheet) · [Skill catalog](#choose-a-skill)

![Feature workflow. Choose an idea with $suggest, approve the spec with $grill-with-docs and the plan with $plan. Authorize $attack for each package, run $validate and ask $review to include uncommitted changes. Run $validate on the full feature at the end. Use $correct to find out why a mistake happened and how to prevent it. Approve edits first. Run $recheck if rules change.](assets/feature-workflow.svg)

## Installation

On macOS or Linux, run either command from a trusted Supercodex checkout, or run both separately. Keep the checkout in place and open a fresh session in the project you want to work on.

| Host | Prerequisites | Install or update | First prompt |
| --- | --- | --- | --- |
| Codex | Bash and Git | `bash install.sh` | `$help` |
| Claude Code | Bash, Python 3.11+ with PyYAML and [personal plugins](https://code.claude.com/docs/en/plugins/create#make-a-plugin-load-in-every-session) enabled | `bash install.sh --claude` | `/supercodex:help` |

Examples below use Codex syntax. On Claude Code, replace `$` with `/supercodex:` in workflow commands, keeping the arguments. For example, `$context refresh` becomes `/supercodex:context refresh`. Native `/context` still shows Claude's context usage.

Both hosts read the same workflow files. Edits to workflow bodies and shared policies take effect in a fresh session. Reinstall after changes to role definitions or the skill list. Keep one coordinator per task when switching hosts. Read the project's handoff and recheck permissions before resuming.

### Claude Code

`--claude` runs alone. It generates a [personal plugin](claude/README.md) in `${CLAUDE_CONFIG_DIR:-$HOME/.claude}/skills/supercodex/` and records ownership separately. The plugin reads shared policies and workflows from this checkout when invoked. Reinstall after moving the checkout or changing skill metadata or the generator. See the [removal and recovery guide](claude/README.md#update-or-remove) before moving installed files. Removing it leaves shared source edits in place.

**Claude-only installs leave Git ignores unchanged.** Before staging, check for `.supercodex/handoffs/`. To keep handoffs local in one repository, optionally add `.supercodex/handoffs/` to its [local exclude file](https://git-scm.com/docs/gitignore) (normally `.git/info/exclude`). Already tracked files stay tracked.

### Codex

The [Codex installer](#what-the-installer-changes) links skills and copies roles. It needs neither Python nor Claude Code.

<details>
<summary>Updating skills and agents</summary>

Linked skill edits need no reinstall. If you have the local `link.sh` helper,
run `bash link.sh context` here to add just `$context` and open a fresh chat.
Otherwise, or for renames and [role](agents/) changes, rerun `bash install.sh`
and restart Codex.

</details>

## Existing projects

![Use $context for a briefing or $context refresh to save the project map. Choose $explain to trace behavior, $inspect to assess a bug report or $recheck to compare code with current rules. For an authorized fix, use $attack then $validate. Create missing app guides with $validation-skills or update them with $validation-skills refresh. Use $correct to find out why a mistake happened and how to prevent it. Approve edits first. Run $recheck if rules change.](assets/existing-project-workflow.svg)

### First use in a project (optional)

For each project you work on regularly, open it in your chosen host and send this once
to create a [project map](#what-gets-saved) for future chats.

```text
$context refresh
```

Either host can get oriented without a map. Creating or updating one requires an explicit request. Run the same prompt again when major changes make the map stale.

## Workflow cheat sheet

Start with your task, even in a fresh chat. Skills read the project's
[map](#what-gets-saved) automatically if it exists. Send one prompt at a time
and skip unnecessary steps.

| Goal | Suggested sequence |
| --- | --- |
| Learn Supercodex or choose a workflow | `$help` for an overview, `$help I want to build a new feature` for a sequence, or `$help What should I use now?` to continue this chat |
| Get a read-only briefing in chat | Run `$context` when joining a project, returning after a break or checking the assistant's understanding. For a narrower briefing, try `$context Focus on how orders reach the warehouse.` |
| Save a project map for future chats | Run `$context refresh` [once per project](#first-use-in-a-project-optional) and again when the map is stale. |
| Understand existing behaviour | `$explain` |
| Check code against current project rules | `$recheck` for a read-only comparison, including after a rule changes. |
| Prepare [app validation guides](#project-validation) | Use `$validation-skills` for missing guides or `$validation-skills refresh` for existing ones. |
| Decide what to work on next | `$suggest` → choose a task → `$plan` if needed |
| Review ideas from this chat | `$suggest` → decide what to pursue, defer or drop. Use `$inspect` for a disputed bug or fix. |
| Fix a bug or assess Copilot comments | `$inspect` → agree on findings and fix → `$attack` → `$validate` |
| Design a feature | `$grill-me` or `$grill-with-docs` → approve spec → `$plan` if needed → confirm open design choices → approve plan |
| Build a large feature | For each approved package, run `$attack` → `$validate` → `$review`. Validate the integrated workflows at the end. |
| Work unattended | Agree on scope and acceptance criteria → `$overnight` → `$review` |
| Check existing work | `$validate` for behaviour or `$review` for an IDE walkthrough. Use `$inspect` for disputed findings. |
| Prevent recurring mistakes | `$correct` → approve any changes → `$recheck` if rules changed |

**Approving a spec, design or plan doesn't authorize implementation.** Specify the scope separately.

```text
$plan Break the approved redesign into work packages.
$plan Revise WP-02 to preserve the existing API contract.
$attack Implement WP-01 only.
$validate Check that paging returns each result once, including after reload.
$review Include my uncommitted changes.
```

## Choose a skill

Both hosts can automatically select `$help`, `$context`, `$suggest`, `$explain`, `$inspect`,
`$plan`, `$review`, `$recheck`, `$correct` and `$domain-modeling`. Invoke the others by name.

Every skill [checks the map](instructions/working-agreements.md#project-documentation)
before working on a project, even for small tasks. Skills in the same chat
reuse an unchanged map. A general question like bare `$help` needs no project.
Both hosts can use `$context` silently when substantial work needs more background.
Run `$context` yourself for a briefing.

| Skill | When to use it |
| --- | --- |
| [`$help`](help/SKILL.md) | Choose between skills, see approval points and get copyable prompts. Read-only. Use `$suggest` to decide which work is worth doing. |
| [`$context`](context/SKILL.md) | “How does this project fit together?” Check the architecture, main workflows and current state against the code. Name a project when working from a parent folder. |
| [`$explain`](explain/SKILL.md) | “What calls this endpoint?” Trace callers, data flow, rules and downstream effects across systems. Save docs only on explicit request. |
| [`$suggest`](suggest/SKILL.md) | “What should we tackle before the beta?” or “Which ideas from this chat are worth doing?” Check the evidence read-only, challenge assumptions and recommend what to do next, if anything. |
| [`$inspect`](inspect/SKILL.md) | “Is this a bug?” Investigate a report or proposed fix read-only. Get a verdict, evidence, impact and recommended action. |
| [`$grill-me`](third-party-skills/grill-me/SKILL.md) | Challenge an idea and agree on scope, scenarios and acceptance criteria in chat. |
| [`$grill-with-docs`](third-party-skills/grill-with-docs/SKILL.md) | Run the same interview while recording project terminology and significant decisions. |
| [`$grilling`](third-party-skills/grilling/SKILL.md) | Shared interview and spec approval process behind both skills. Rarely needed directly. |
| [`$domain-modeling`](third-party-skills/domain-modeling/SKILL.md) | Resolve ambiguous terms against code and maintain glossaries and architecture decision records. |
| [`$plan`](plan/SKILL.md) | Work through open technical choices in rounds. Review and revise the stack, tables, columns, constraints and relationships before finalizing dependent work packages. |
| [`$attack`](attack/SKILL.md) | Implement agreed scope with specialists, independent correctness and complexity reviews, and unit tests. Leave browser checks to validation. |
| [`$validate`](validate/SKILL.md) | Check requirements and branch attribution with unit tests, Playwright and manual browser checks where applicable. May edit tests and test helpers only. |
| [`$overnight`](overnight/SKILL.md) | Run `$attack` and `$validate` unattended. Defer unresolved decisions. Allow one correction and revalidation round, even across resumes. |
| [`$review`](review/SKILL.md) | Prepare a human review guide with prioritized diffs, callers, side effects and an IDE checklist. Runs no tests. |
| [`$recheck`](recheck/SKILL.md) | Compare existing code against current rules. Separate bugs from convention violations without edits or tests. |
| [`$correct`](third-party-skills/correct/SKILL.md) | Investigate a correction, recurring mistakes or conflicting instructions. Propose prevention and wait for approval before editing. |
| [`$validation-skills`](validation-skills/SKILL.md) | Create missing [validation guides](#project-validation) by default or check and update existing guides with `refresh`. |

## What gets saved

- **Project map.** `$context refresh` creates or updates `.supercodex/context.md`
  unless the project specifies another location. Aim for 1,000 tokens or fewer.
  Use relative links to source files and docs instead of repeating details.
  Keep essential information even if the map runs longer. Never pad a shorter
  map. Plain `$context` is read-only. Skills verify relevant claims against
  current files before relying on them.
- **Plans.** Small plans stay in chat. Substantial plans save automatically in the
  project's planning location or `.supercodex/plans/<task-slug>.md`. Say “chat only”
  or specify a path to override. Revisions preserve unaffected package IDs.
- **Reviews.** `$review against main` compares committed changes from the merge base
  to the branch tip. Request local changes explicitly. Open `<branch-slug>.md` in
  the project root alongside your diff. `$review since last review` keeps notes
  and reopens affected items.
- **Progress.** The coordinator maintains one [living handoff](instructions/working-agreements.md#living-handoffs)
  for each overnight run or substantial task that's costly to resume.
  It records progress, checks, blockers and the next authorized action.

Check project maps, plans and review guides before staging. Only the Codex installer adds a handoff ignore pattern.

## Project validation

`$validation-skills` defaults to `create` for one app and skips existing guides.
`refresh` checks existing guides and feature maps, corrects stale steps, adds
missing coverage and flags possible app regressions. Preview is read-only.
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

The [coordinator](instructions/delegation.md) integrates specialist work, parallelizes
independent edits and routes sensitive changes for security review.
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
| Global `AGENTS.md` or nonempty `AGENTS.override.md` | Links the [working agreements](instructions/working-agreements.md) and [delegation policy](instructions/delegation.md). |
| Global Git ignore file | Adds `.supercodex/handoffs/` once. Tracked files stay tracked. |

<details>
<summary>Conflicts, renames and Git ignore settings</summary>

Edit roles here. Linked roles may appear in Codex but fail to launch. The installer
replaces links to these definitions, adopts identical copies and uses hashes in
`$CODEX_HOME/.supercodex-agents` to refresh unchanged copies. On conflict, compare
files, merge wanted edits into Supercodex, move the conflicting file aside and rerun.
After renames, the installer retires only known broken `verify` and
`create-validation-skill` links once their replacements are installed.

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
Codex. This links the file into `~/.codex/rules/`. Add `--linus /absolute/path/to/linus`
independently or alongside this flag to link that checkout's `.agents/toolkit` to Supercodex.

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

The four interview and domain skills adapt [Matt Pocock’s work](https://github.com/mattpocock/skills/tree/61703f8f71d668e40369940cc95e0d758d02e67b/skills),
© 2026 Matt Pocock, [MIT](third-party-skills/LICENSE). They use sibling skills,
explicit spec approval and project documentation paths. The three original
[import hashes](third-party-skills/skills-lock.json) predate customization.
