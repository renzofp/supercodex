#!/bin/bash
set -eu
repo=$(cd "$(dirname "$0")" && pwd -L)
third_party_skills=(correct domain-modeling grill-me grill-with-docs)
fail() { echo "$*" >&2; exit 1; }
usage() {
    fail "Usage: bash install.sh [--git-rules] | bash install.sh --context-hook [--dry-run] | bash install.sh --claude | bash install.sh [--claude] --project PATH [--dry-run] [--yes]"
}

context_hook=false
claude=false
git_rules=false
project=
dry_run=false
yes=false
while (( $# )); do
    case "$1" in
        --context-hook) if "$context_hook"; then usage; fi; context_hook=true ;;
        --claude) if "$claude"; then usage; fi; claude=true ;;
        --git-rules) git_rules=true ;;
        --project)
            [[ -z "$project" && -n "${2:-}" && "${2:-}" != -* ]] || usage
            project=$2
            shift
            ;;
        --dry-run) dry_run=true ;;
        --yes) yes=true ;;
        *) usage ;;
    esac
    shift
done

installer_python() {
    local python=python3 check="import tomllib" needs="Python 3.11+"
    if [[ -d "$repo/.venv" ]]; then
        python="$repo/.venv/bin/python"
        [[ -x "$python" ]] || fail "Incomplete Supercodex .venv. Follow Python setup in README.md."
    fi
    if "$claude"; then
        check="import tomllib, yaml"
        needs="$needs and PyYAML"
    fi
    "$python" -B -c "$check" >/dev/null 2>&1 ||
        fail "Installation requires $needs. Follow Python setup in README.md (requirements.txt)."
    printf '%s\n' "$python"
}

hook_python() {
    local python
    for python in python3 /opt/homebrew/bin/python3 python3.11 python3.12 python3.13 python3.14 python3.15; do
        if "$python" -IB -c 'import tomllib' >/dev/null 2>&1; then
            printf '%s\n' "$python"
            return
        fi
    done
    return 1
}

if "$context_hook"; then
    if "$claude" || "$git_rules" || "$yes" || [[ -n "$project" ]]; then usage; fi
    python=$(hook_python) || fail "Context hook installation requires Python 3.11+."
    if "$dry_run"; then set -- --dry-run; fi
    exec "$python" -IB "$repo/hooks/install_context.py" "$@"
fi

if [[ -n "$project" ]]; then
    if "$git_rules"; then usage; fi
    python=$(installer_python)
    set -- --project "$project"
    if "$claude"; then set -- --claude "$@"; fi
    if "$dry_run"; then set -- "$@" --dry-run; fi
    if "$yes"; then set -- "$@" --yes; fi
    exec "$python" -B "$repo/project_install.py" "$@" -- "${third_party_skills[@]}"
fi

if "$dry_run" || "$yes"; then usage; fi
if "$claude"; then
    if "$git_rules"; then usage; fi
    echo "Claude-only installation leaves Git ignores unchanged. Files in .supercodex/handoffs/ may be staged." >&2
    python=$(installer_python)
    exec "$python" -B "$repo/claude/install.py" "${third_party_skills[@]}"
fi

codex_home=${CODEX_HOME:-"$HOME/.codex"}
third_party="$repo/third-party-skills"

global_excludes_file() (
    unset GIT_DIR GIT_WORK_TREE GIT_CONFIG GIT_CONFIG_PARAMETERS
    export GIT_CONFIG_NOSYSTEM=1 GIT_CONFIG_COUNT=0
    git -C / config --includes --path --get core.excludesFile || {
        [[ $? == 1 ]] || exit 1
        printf '%s/git/ignore\n' "${XDG_CONFIG_HOME:-$HOME/.config}"
    }
)

ignore_file=$(global_excludes_file) || fail "Could not read global Git configuration."
handoff_pattern='.supercodex/handoffs/'
[[ "$ignore_file" == /* ]] || fail "Expected an absolute global Git ignore path: $ignore_file"
if [[ "$ignore_file" != /dev/null && ( -e "$ignore_file" || -L "$ignore_file" ) ]]; then
    [[ -f "$ignore_file" && -r "$ignore_file" ]] || fail "Cannot read Git ignore file: $ignore_file"
fi

for file in LICENSE correct/LICENSE grilling/INTERVIEW.md domain-modeling/ADR-FORMAT.md domain-modeling/GLOSSARY-FORMAT.md; do
    [[ -f "$third_party/$file" && -s "$third_party/$file" ]] || fail "Missing $third_party/$file"
done
for name in "${third_party_skills[@]}"; do
    for file in SKILL.md agents/openai.yaml; do
        [[ -s "$third_party/$name/$file" ]] || fail "Missing $third_party/$name/$file"
    done
done

# Check all destinations before installing links.
link_item() {
    local src="$1" dst="$2" parent
    parent=${dst%/*}
    [[ -e "$src" ]] || fail "Missing source: $src"
    if [[ ( -e "$parent" || -L "$parent" ) && ! -d "$parent" ]]; then
        fail "Expected a directory: $parent"
    fi
    if [[ "$dst" -ef "$src" ]]; then
        # Flatten old indirect links (for example via a company checkout).
        if [[ ! -L "$dst" || "$(readlink "$dst")" == "$src" ]]; then return; fi
    elif [[ -e "$dst" ]]; then
        fail "Existing path needs review: $dst"
    fi
    if [[ "$phase" == check ]]; then return; fi
    mkdir -p "$parent"
    if [[ -L "$dst" ]]; then
        ln -sfn "$src" "$dst"
    else
        ln -s "$src" "$dst"
    fi
    [[ "$dst" -ef "$src" ]]
    echo "$dst -> $src"
}

# Add one reference to existing guidance, preserving user content and overrides.
guide="$codex_home/AGENTS.md"
if [[ -s "$codex_home/AGENTS.override.md" ]]; then
    guide="$codex_home/AGENTS.override.md"
elif [[ ! -e "$guide" && -f "$codex_home/agents.md" ]]; then
    fail "Rename $codex_home/agents.md to AGENTS.md before installing."
fi
pointer="Read and apply the Supercodex working agreements at \`$repo/instructions/working-agreements.md\` and delegation policy at \`$repo/instructions/delegation.md\`."
if [[ -L "$guide" || ( -e "$guide" && ! -f "$guide" ) ]]; then fail "Review $guide before installing."; fi
if [[ -f "$guide" ]] && grep -Fq 'Read and apply the Supercodex working agreements at' "$guide" && ! grep -Fxq "$pointer" "$guide"; then
    fail "Update the existing Supercodex reference in $guide before reinstalling."
fi

agent_dir="$codex_home/agents"
manifest="$codex_home/.supercodex-agents"
if [[ -L "$agent_dir" || ( -e "$agent_dir" && ! -d "$agent_dir" ) || "$agent_dir" -ef "$repo/agents" ]]; then
    fail "Expected a separate directory for installed agents: $agent_dir"
fi
if [[ -L "$manifest" || ( -e "$manifest" && ! -f "$manifest" ) ]]; then
    fail "Review $manifest before installing."
fi

install_agent() {
    local src="$1" name="${1##*/}" dst="$agent_dir/${1##*/}" hash installed
    [[ -s "$src" && -f "$src" ]] || fail "Missing or empty role: $src"
    hash=$(git -C / hash-object --stdin < "$src")
    if [[ -L "$dst" ]]; then
        [[ "$dst" -ef "$src" ]] || fail "Unrelated agent link needs review: $dst"
    elif [[ -e "$dst" ]]; then
        [[ -f "$dst" ]] || fail "Expected a regular file: $dst"
        installed=$(git -C / hash-object --stdin < "$dst")
        if [[ "$installed" != "$hash" ]]; then
            [[ -f "$manifest" ]] && grep -Fxq "$installed $name" "$manifest" ||
                fail "Local agent differs from Supercodex. Review $dst against $src before reinstalling."
        fi
    fi
    if [[ "$phase" == check ]]; then return; fi
    if [[ "${installed:-}" != "$hash" || "$dst" -ef "$src" ]]; then
        tmp_agent=$(mktemp "$agent_dir/.supercodex.XXXXXX")
        cat "$src" > "$tmp_agent"
        [[ "$(git -C / hash-object --stdin < "$tmp_agent")" == "$hash" ]] || fail "Source changed during install: $src"
        mv -f "$tmp_agent" "$dst"
        tmp_agent=
        echo "Installed $dst from $src"
    fi
    printf '%s %s\n' "$hash" "$name" >> "$tmp_manifest"
}

install_handoff_ignore() {
    if [[ "$ignore_file" == /dev/null ]]; then
        echo "Global Git ignores disabled via /dev/null. Skipping handoff pattern." >&2
        return
    fi
    if [[ -f "$ignore_file" ]] && grep -Fxq -e "$handoff_pattern" -e "$handoff_pattern"$'\r' "$ignore_file"; then
        return
    fi
    mkdir -p "$(dirname "$ignore_file")"
    if [[ -s "$ignore_file" && -n "$(tail -c 1 "$ignore_file")" ]]; then
        printf '\n' >> "$ignore_file"
    fi
    printf '%s\n' "$handoff_pattern" >> "$ignore_file"
    echo "Added $handoff_pattern to $ignore_file"
}

tmp_agent=
tmp_manifest=
cleanup_agent_files() {
    local path
    for path in "$tmp_agent" "$tmp_manifest"; do
        if [[ -f "$path" ]]; then unlink "$path"; fi
    done
}
trap cleanup_agent_files EXIT
python=$(hook_python) || echo "Skipping context hook. Python 3.11+ required." >&2
for phase in check install; do
    if [[ -n "$python" ]]; then
        set --
        if [[ "$phase" == check ]]; then set -- --dry-run; fi
        "$python" -IB "$repo/hooks/install_context.py" "$@"
    fi
    if [[ "$phase" == install ]]; then install_handoff_ignore; fi
    for file in "$repo"/*/SKILL.md; do
        [ -s "$file" ] || continue
        skill=${file%/*}
        link_item "$skill" "$HOME/.agents/skills/${skill##*/}"
    done
    if [[ "$phase" == install ]]; then
        mkdir -p "$agent_dir"
        tmp_manifest=$(mktemp "$manifest.XXXXXX")
    fi
    for file in "$repo"/agents/*.toml; do
        install_agent "$file"
    done
    if [[ "$phase" == install ]]; then
        mv -f "$tmp_manifest" "$manifest"
        tmp_manifest=
    fi
    for name in "${third_party_skills[@]}"; do
        link_item "$third_party/$name" "$HOME/.agents/skills/$name"
    done
    if "$git_rules"; then link_item "$repo/rules/git.rules" "$codex_home/rules/git.rules"; fi
done
if [[ ! -f "$guide" ]] || ! grep -Fxq "$pointer" "$guide"; then
    printf '\n%s\n' "$pointer" >> "$guide"
    echo "Added toolkit reference to $guide"
fi

# Retire only obsolete Supercodex links after the replacement is installed.
old="$HOME/.agents/skills/verify"
if [[ -L "$old" && ! -e "$old/SKILL.md" && "$HOME/.agents/skills/validate" -ef "$repo/validate" ]]; then
    case "$(readlink "$old")" in
        "$repo/verify"|"$HOME/projectsplus/skills/verify") unlink "$old" ;;
    esac
fi
retire_skill_link() {
    local old="$HOME/.agents/skills/${1##*/}" source="$1" replacement
    shift
    [[ -L "$old" && ! -e "$old/SKILL.md" && ! -L "$old/SKILL.md" &&
       "$(readlink -n "$old" && printf /)" == "$source/" ]] || return 0
    for replacement in "$@"; do
        [[ -f "$replacement/SKILL.md" && -s "$replacement/SKILL.md" &&
           "$HOME/.agents/skills/${replacement##*/}" -ef "$replacement" ]] || return 0
    done
    unlink "$old"
}
retire_skill_link "$repo/create-validation-skill" "$repo/validation-skills"
retire_skill_link "$repo/recheck" "$repo/inspect"
retire_skill_link "$third_party/grilling" "$third_party/grill-me" "$third_party/grill-with-docs"
