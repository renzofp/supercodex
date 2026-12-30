# Claude Code installation and recovery

For [project installations](../README.md#install-in-a-directory), use `bash install.sh --claude --project PATH`. The profile paths and recovery steps below apply only to user-wide installations.

Use `bash install.sh --claude` alone from a trusted Supercodex checkout with Python 3.11+ and PyYAML. Follow [Python setup](../README.md#python-setup) to use the checkout's `.venv` without activation. The installer never installs prerequisites. See [permissions](../README.md#claude-code-permissions) if Claude cannot read the checkout.

Paths below are relative to `${CLAUDE_CONFIG_DIR:-$HOME/.claude}`. Keep this profile separate from the checkout, Codex and `~/.agents`. The installer leaves settings, permissions and Git ignores alone. **Claude-only users may stage `.supercodex/handoffs/` accidentally.** Check staged files before committing.

| Path | Contents |
| --- | --- |
| `skills/supercodex/` | Generated plugin. It reads workflows and policies from the original checkout. |
| `.supercodex.json` | Resolved checkout path and SHA-256 hashes of the installed files. |
| `.supercodex-update/` | Temporary workspace and lock. Only one installation can use it at a time. |

Before writing, the installer checks skills, agents, rules and commands recursively, including linked folders. It stops if it cannot inspect a folder or if a link points into these managed paths or to an entire home or profile. Inspect the reported path before retrying.

Use `bash install.sh` to share the original workflows with Codex. Linking Codex to the generated Claude plugin can expose manual skills as automatic choices.

## Update or remove

- **Update or move the checkout.** Rerun the command from the intended checkout after moving it or changing metadata, the skill list, roles or generator code. Start a fresh Claude session. Edits to workflow bodies and policies need only a fresh session.
- **Concurrent changes.** The lock coordinates installers. Avoid editing generated files or starting Claude during replacement. There is a brief gap between moving the existing plugin aside and putting the new one in place.
- **Local edits or conflicts.** Inspect the reported path. Preserve local work separately and put intended changes in the source checkout. Never overwrite unrelated files or edit the ownership record to force an update.
- **Remove.** With Claude closed and no update in progress, confirm the record belongs to this installation. Move the plugin and its matching record together to a private backup outside the profile. Verify removal in a fresh session before discarding the backup. Keep the shared checkout for Codex.

## Interrupted update

First confirm the installer has stopped. Close Claude and back up the plugin, ownership record and entire update directory outside the profile, including any `previous`, `next` and `state.json` entries. Keep missing paths absent.

1. Compare the live plugin's exact file list and SHA-256 hashes with `.supercodex.json`. If they match, keep that pair. An interruption can leave a lock after publication.
2. If only `.supercodex-update/previous` matches that record, move any unmatched plugin aside and restore `previous` to `skills/supercodex`. For an interrupted first install with no record, set aside any output you can identify as yours. Stop if ownership is unclear or neither copy matches an existing record.
3. Move the remaining update directory out of the profile. Rerun the installer from the intended checkout. Confirm `/supercodex:help` works in a fresh session before discarding backups.
