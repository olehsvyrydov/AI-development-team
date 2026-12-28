#!/usr/bin/env bash
#
# AI Dev Team — universal installer
# Sets up the framework for Claude Code, Cursor, Kiro, and/or VS Code (Copilot).
#
# Usage:
#   ./install.sh                                  # interactive
#   ./install.sh --editors=claude,cursor          # non-interactive
#   ./install.sh --editors=all --scope=project --preset=solo
#   ./install.sh --link                           # symlink content (dev mode)
#   ./install.sh --dry-run                        # print actions, change nothing
#   ./install.sh --uninstall                      # remove what we installed
#   ./install.sh --yes                            # accept defaults (CI)
#
# Flags:
#   --editors=claude,cursor,kiro,vscode|all   which editors to wire up
#   --scope=project|user                      project (./) or global (~/.claude); default project
#   --preset=solo|small-team|parallel-team|regulated  workflow preset; default solo
#   --link                                    symlink the content instead of copying (dev)
#   --dry-run                                 show actions only
#   --yes / -y                                non-interactive; accept defaults
#   --uninstall                               remove installed content + editor configs
#   --help / -h                               this help
#
set -euo pipefail

SOURCE_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
BOLD=$'\033[1m'; DIM=$'\033[2m'; GREEN=$'\033[0;32m'; BLUE=$'\033[0;34m'; YELLOW=$'\033[1;33m'; RED=$'\033[0;31m'; NC=$'\033[0m'

EDITORS=""; SCOPE="project"; PRESET="solo"; DRY_RUN=0; ASSUME_YES=0; LINK=0; UNINSTALL=0

log()  { printf '%s\n' "$*"; }
info() { printf '%s%s%s\n' "$BLUE" "$*" "$NC"; }
ok()   { printf '%s✓%s %s\n' "$GREEN" "$NC" "$*"; }
warn() { printf '%s!%s %s\n' "$YELLOW" "$NC" "$*"; }
die()  { printf '%s✗ %s%s\n' "$RED" "$*" "$NC" >&2; exit 1; }

# run a mutating command (or just print it under --dry-run). Args passed directly — no eval.
run() { if [ "$DRY_RUN" = 1 ]; then printf '%s[dry-run]%s %s\n' "$DIM" "$NC" "$*"; else "$@"; fi; }

# print the leading comment block (after the shebang), stripping the '# ' prefix
show_help() { awk 'NR==1{next} /^#/{sub(/^# ?/,"");print;next} {exit}' "${BASH_SOURCE[0]}"; }

parse_args() {
  for arg in "$@"; do
    case "$arg" in
      --editors=*) EDITORS="${arg#*=}" ;;
      --scope=*)   SCOPE="${arg#*=}" ;;
      --preset=*)  PRESET="${arg#*=}" ;;
      --link)      LINK=1 ;;
      --dry-run)   DRY_RUN=1 ;;
      --yes|-y)    ASSUME_YES=1 ;;
      --uninstall) UNINSTALL=1 ;;
      --help|-h)   show_help; exit 0 ;;
      *) die "Unknown option: $arg (try --help)" ;;
    esac
  done
  [ "$EDITORS" = "all" ] && EDITORS="claude,cursor,kiro,vscode"
  case "$SCOPE" in project|user) ;; *) die "--scope must be project or user" ;; esac
  case "$PRESET" in solo|small-team|parallel-team|regulated) ;; *) die "--preset must be solo, small-team, parallel-team, or regulated" ;; esac
  # fail fast on unknown editor names (typos)
  local e
  for e in ${EDITORS//,/ }; do
    case "$e" in claude|cursor|kiro|vscode) ;; *) die "Unknown editor: '$e' (valid: claude, cursor, kiro, vscode, all)" ;; esac
  done
}

has_editor() { case ",$EDITORS," in *",$1,"*) return 0 ;; *) return 1 ;; esac; }

prompt_editors() {
  [ -n "$EDITORS" ] && return
  if [ "$ASSUME_YES" = 1 ]; then EDITORS="claude"; return; fi
  log "${BOLD}Which editors should I wire up?${NC} (space-separated numbers, or 'a' for all)"
  log "  1) Claude Code   2) Cursor   3) Kiro   4) VS Code (Copilot)"
  read -r -p "Choose [1]: " ans; ans="${ans:-1}"
  [ "$ans" = "a" ] && { EDITORS="claude,cursor,kiro,vscode"; return; }
  local sel=""
  for n in $ans; do case "$n" in
    1) sel="$sel,claude" ;; 2) sel="$sel,cursor" ;; 3) sel="$sel,kiro" ;; 4) sel="$sel,vscode" ;;
  esac; done
  EDITORS="${sel#,}"; [ -z "$EDITORS" ] && EDITORS="claude"
}

# ---- content install -------------------------------------------------------
# Destination for the framework content (skills/commands/workflow/templates).
content_dir() {
  if [ "$SCOPE" = user ]; then printf '%s/.claude' "$HOME"; else printf '%s/.claude' "$PWD"; fi
}

# ---- what the installer wrote ----------------------------------------------
# The record tells the installer's own files from a person's. A line is a checksum: with the path
# below the content folder for the framework's files, alone for every other file, so that the
# record names no place on the machine.
STAMP="$(date +%Y%m%d%H%M%S)-$$"
record_path() { printf '%s/.ai-dev-team-written' "$(content_dir)"; }
checksums() { (cd "$1" && find "$2" -type f -exec cksum {} +); } # folder, folder below it
# The paths of the checksum lines on stdin that are among the known lines, or with -v are not.
# The known lines are a file for grep: as an argument they would outgrow what one may hold.
matching() { { grep "$1" -xFf <(printf '%s\n' "$2") || [ $? = 1 ]; } | cut -d' ' -f3-; }
was_written_here() { [ -f "$1" ] && [ -f "$(record_path)" ] && grep -qxF "$(cksum < "$1")" "$(record_path)"; }

keep_a_copy() {
  local copy="$1.bak-$STAMP"
  if [ "$DRY_RUN" = 1 ]; then warn "$1 is not as the installer left it; a copy would be kept in $copy"; return 0; fi
  cp -RpP "$1" "$copy"
  warn "$1 is not as the installer left it; a copy is in $copy"
}

carries_our_text() {
  [ -f "$1" ] && grep -qE "AI Dev Team — agent & workflow instructions|the framework needs none by default" "$1" 2>/dev/null
}

remove_file() {
  [ -e "$1" ] || [ -L "$1" ] || return 0
  was_written_here "$1" || keep_a_copy "$1"
  run rm -f "$1"
}

is_checkout_content() { # the claude/ folder beside this installer or an earlier one of it
  [ "$(basename "$1")" = claude ] && grep -qE '^# AI Dev(elopment)? Team .*[Ii]nstaller$' "$1/../install.sh" 2>/dev/null
}

# A link of --link leads into a checkout. When the checkout is gone, only the record still knows it.
link_line() { printf 'link %s' "$(readlink "$1" | cksum)"; }
is_link_of_ours() {
  local target
  if [ -f "$(record_path)" ] && grep -qxF "$(link_line "$1")" "$(record_path)"; then return 0; fi
  target="$(cd -P "$1" 2>/dev/null && pwd)" && is_checkout_content "$(dirname "$target")"
}

# ~/.claude can itself be a link to the claude/ folder of a checkout (an older --link made it so).
# Removing folders through that link deletes the checkout.
refuse_linked_checkout() {
  [ -L "$1" ] || return 0
  local target
  target="$(cd -P "$1" 2>/dev/null && pwd)" \
    || die "$1 is a link to a folder that does not exist ($(readlink "$1")). Remove the link or create the folder, then run this again."
  is_checkout_content "$target" || return 0
  die "$1 is a link to a checkout of the framework ($target). Remove the link first (rm \"$1\"), then run this again."
}

# Copies of content go beside the content folders: inside skills/ or commands/ they could be loaded.
kept_folder() { printf '%s/ai-dev-team.bak-%s' "$(content_dir)" "$STAMP"; }
set_aside() { # path below the content folder
  if [ -L "$(content_dir)/$1" ]; then info "$(content_dir)/$1 is a link to $(readlink "$(content_dir)/$1")"; fi
  [ "$DRY_RUN" = 1 ] && return 0
  mkdir -p "$(dirname "$(kept_folder)/$1")"
  mv "$(content_dir)/$1" "$(kept_folder)/$1"
}

# Remove the framework's files from one content folder. A file the framework does not have stays;
# one it has, but with another text, is set aside. OWN_FILES counts what stays.
OWN_FILES=0
clear_content() { # skills | commands | templates | workflow
  local folder="$1" dest from known foreign links path changed=0
  dest="$(content_dir)"; from="$SOURCE_DIR/claude"; OWN_FILES=0
  if [ -L "$dest/$folder" ]; then
    if ! is_link_of_ours "$dest/$folder"; then
      if [ "$UNINSTALL" = 1 ]; then info "$dest/$folder is a link of your own and stays"; return 0; fi
      keep_a_copy "$dest/$folder"
    fi
    run rm -f "$dest/$folder"
    return 0
  fi
  [ -d "$dest/$folder" ] || return 0
  known="$(checksums "$from" "$folder"; if [ -f "$(record_path)" ]; then cat "$(record_path)"; fi)"
  foreign="$(checksums "$dest" "$folder" | matching -v "$known")"
  links="$(cd "$dest" && find "$folder" -type l)"
  while IFS= read -r path; do
    [ -n "$path" ] || continue
    if [ -e "$from/$path" ]; then set_aside "$path"; changed=$((changed + 1)); else OWN_FILES=$((OWN_FILES + 1)); fi
  done <<LIST
$foreign
$links
LIST
  if [ "$changed" -gt 0 ]; then
    if [ "$DRY_RUN" = 1 ]; then warn "$dest/$folder: $changed file(s) not as the installer left them; a copy would be kept in $(kept_folder)"
    else warn "$dest/$folder: $changed file(s) not as the installer left them; a copy is in $(kept_folder)"; fi
  fi
  if [ "$DRY_RUN" = 1 ]; then printf '%s[dry-run]%s remove the files of the framework from %s\n' "$DIM" "$NC" "$dest/$folder"; return 0; fi
  checksums "$dest" "$folder" | matching -h "$known" | while IFS= read -r path; do rm -f "$dest/$path"; done
  find "$dest/$folder" -depth -type d -exec rmdir {} \; 2>/dev/null || true
}

install_content() {
  local dest; dest="$(content_dir)"
  refuse_linked_checkout "$dest"
  # Prerequisite: the framework content must be present next to this script
  local d
  for d in skills commands templates workflow; do
    [ -d "$SOURCE_DIR/claude/$d" ] || die "Framework content not found: $SOURCE_DIR/claude/$d — run install.sh from a full checkout of the repo."
  done
  # Guard: don't silently replace existing content (especially ~/.claude in user scope)
  if [ "$DRY_RUN" != 1 ] && [ "$ASSUME_YES" != 1 ]; then
    local existing="" d
    for d in skills commands templates workflow; do [ -e "$dest/$d" ] && existing="$existing $d"; done
    if [ -n "$existing" ]; then
      warn "$dest already has:$existing. The files of the framework in them are replaced; a changed one is copied first, and files of your own stay."
      read -r -p "Continue? [y/N] " c; case "$c" in y|Y) ;; *) die "Aborted." ;; esac
    fi
  fi
  info "Installing framework content → $dest"
  run mkdir -p "$dest"
  for d in skills commands templates workflow; do
    clear_content "$d"
    if [ "$LINK" = 1 ]; then
      if [ "$OWN_FILES" -gt 0 ]; then # beside it, so that relative links in it still lead somewhere
        warn "$dest/$d becomes a link; $OWN_FILES file(s) of your own go to $dest/$d.bak-$STAMP"
        run mv "$dest/$d" "$dest/$d.bak-$STAMP"
      fi
      run ln -s "$SOURCE_DIR/claude/$d" "$dest/$d"
      if [ "$DRY_RUN" != 1 ]; then { link_line "$dest/$d"; echo; } >> "$(record_path)"; fi
    else
      if [ "$OWN_FILES" -gt 0 ]; then info "$dest/$d: $OWN_FILES file(s) that are not part of this version stay"; fi
      run mkdir -p "$dest/$d"
      run cp -R "$SOURCE_DIR/claude/$d/." "$dest/$d/"
      if [ "$DRY_RUN" != 1 ]; then checksums "$SOURCE_DIR/claude" "$d" >> "$(record_path)"; fi
    fi
  done
  # The active preset is set via the workflow OVERRIDE (workflow-engine reads it first),
  # NOT the shipped default — so this works even when the content is symlinked.
  # Only the preset VALUE is set; the inline comment stays.
  sed -E "s/^(preset:[[:space:]]*)[A-Za-z-]+/\\1$PRESET/" "$SOURCE_DIR/claude/workflow/workflow.yaml" | write_file "$(override_path)"
  ok "Content installed; preset '$PRESET' written to $(override_ref)"
}

# relative path from project root to the content dir, for editor configs
content_ref() { if [ "$SCOPE" = user ]; then printf '~/.claude'; else printf '.claude'; fi; }

# The active workflow override — what workflow-engine resolves FIRST
# (./.aidevteam/workflow.yaml > ~/.aidevteam/workflow.yaml > the shipped default).
override_path() { if [ "$SCOPE" = user ]; then printf '%s/.aidevteam/workflow.yaml' "$HOME"; else printf '%s/.aidevteam/workflow.yaml' "$PWD"; fi; }
override_ref()  { if [ "$SCOPE" = user ]; then printf '~/.aidevteam/workflow.yaml'; else printf '.aidevteam/workflow.yaml'; fi; }

# ---- editor configs --------------------------------------------------------
write_file() { # path; the text comes on stdin
  local path="$1" text
  text="$(cat; printf .)"; text="${text%.}"
  if [ -e "$path" ] || [ -L "$path" ]; then
    was_written_here "$path" || printf '%s' "$text" | cmp -s - "$path" || keep_a_copy "$path"
  fi
  if [ "$DRY_RUN" = 1 ]; then printf '%s[dry-run]%s write %s\n' "$DIM" "$NC" "$path"; return 0; fi
  mkdir -p "$(dirname "$path")"
  if [ -L "$path" ]; then rm -f "$path"; fi # what the link points to stays as it is
  printf '%s' "$text" > "$path"
  cksum < "$path" >> "$(record_path)"
}

instructions_body() {
  local ref ovref; ref="$(content_ref)"; ovref="$(override_ref)"
  cat <<EOF
# AI Dev Team — agent & workflow instructions

This project uses the **AI Dev Team** framework. Specialist agent personas and a
proportional workflow live in \`$ref/\`.

**Before any development task and before every handoff**, consult the workflow:
\`$ref/skills/workflow-engine/SKILL.md\` (it classifies the change, decides which
approval gates apply, and may refuse to proceed past an unmet gate). Preset: **$PRESET**.

- **Roster (15 core + specialists):** \`$ref/commands/agents.md\`
- **Pick the right agent when domains overlap:** \`$ref/skills/disambiguation.md\`
- **Agent personas:** \`$ref/skills/**/SKILL.md\` — load the relevant one; it self-routes
  to deep \`references/\` (and, for multi-stack roles, to the matching tech reference).
- Tickets/docs are **file-based by default**; Jira/Confluence/MCP are optional overlays.
- The active workflow **and preset** are controlled by the override \`$ovref\`
  (resolved first; falls back to \`$ref/workflow/workflow.yaml\`).
EOF
}

# write the instructions file, but don't clobber a pre-existing file that isn't ours
write_instructions() {
  local path="$1"
  if [ "$DRY_RUN" != 1 ] && [ "$ASSUME_YES" != 1 ] && [ -f "$path" ] \
     && ! grep -q "AI Dev Team — agent & workflow instructions" "$path" 2>/dev/null; then
    warn "$path exists and isn't AI Dev Team-managed."
    read -r -p "Overwrite it? [y/N] " c; case "$c" in y|Y) ;; *) warn "Kept your $path (skipped)."; return 0 ;; esac
  fi
  instructions_body | write_file "$path"
}

emit_agents_and_claude() {
  # AGENTS.md (project root) — read by Cursor/Kiro/VS Code; mirrors CLAUDE.md.
  # Emit it for any of those editors, or for a project-scoped install.
  if [ "$SCOPE" = project ] || has_editor cursor || has_editor kiro || has_editor vscode; then
    write_instructions "$PWD/AGENTS.md"; ok "AGENTS.md (project root)"
  fi
  if has_editor claude; then
    if [ "$SCOPE" = user ]; then
      write_instructions "$HOME/.claude/CLAUDE.md"; ok "~/.claude/CLAUDE.md"
    else
      write_instructions "$PWD/CLAUDE.md"; ok "CLAUDE.md (project root)"
    fi
  fi
}

emit_cursor() {
  has_editor cursor || return 0
  { printf -- '---\ndescription: AI Dev Team agents & workflow\nalwaysApply: true\n---\n\n'; instructions_body; } \
    | write_file "$PWD/.cursor/rules/ai-dev-team.mdc"
  ok ".cursor/rules/ai-dev-team.mdc"
}

emit_kiro() {
  has_editor kiro || return 0
  instructions_body | write_file "$PWD/.kiro/steering/ai-dev-team.md"
  ok ".kiro/steering/ai-dev-team.md"
}

emit_vscode() {
  has_editor vscode || return 0
  # copilot-instructions.md is a generic filename — don't clobber a non-managed one
  write_instructions "$PWD/.github/copilot-instructions.md"
  ok ".github/copilot-instructions.md"
}

emit_mcp() {
  # A template of optional MCP overlays (the framework needs none by default).
  # Written as .mcp.json.example for project scope — copy to .mcp.json to enable.
  [ "$SCOPE" = project ] || return 0
  write_file "$PWD/.mcp.json.example" <<EOF
{
  "// note": "Optional MCP overlays — the framework needs none by default. Copy to .mcp.json and fill in. Ready-made per-backend overlays live in $(content_ref)/workflow/adapters/mcp/ (see $(content_ref)/workflow/adapters/README.md).",
  "mcpServers": {
    "atlassian": { "type": "http", "url": "https://mcp.atlassian.com/v1/mcp" }
  }
}
EOF
  ok ".mcp.json.example (optional overlays)"
}

# ---- uninstall -------------------------------------------------------------
do_uninstall() {
  warn "This removes what the installer wrote (scope: $SCOPE): the framework's files in $(content_dir)/{skills,commands,templates,workflow}, the editor configs and $(override_ref). A changed file is copied first, and files of your own stay."
  if [ "$DRY_RUN" != 1 ] && [ "$ASSUME_YES" != 1 ]; then
    read -r -p "Continue? [y/N] " c; case "$c" in y|Y) ;; *) die "Aborted." ;; esac
  fi
  local dest d f; dest="$(content_dir)"
  refuse_linked_checkout "$dest"
  for d in skills commands templates workflow; do
    clear_content "$d"
    if [ "$OWN_FILES" -gt 0 ]; then info "$dest/$d: $OWN_FILES file(s) that are not part of this version stay"; fi
  done
  # the workflow override (+ its dir if now empty)
  remove_file "$(override_path)"
  [ "$DRY_RUN" = 1 ] || rmdir "$(dirname "$(override_path)")" 2>/dev/null || true
  # In a project, a file is the installer's when it is in the record or, at project scope, carries its text.
  for f in "$PWD/AGENTS.md" "$PWD/CLAUDE.md" "$PWD/.github/copilot-instructions.md" \
           "$PWD/.cursor/rules/ai-dev-team.mdc" "$PWD/.kiro/steering/ai-dev-team.md" "$PWD/.mcp.json.example"; do
    if was_written_here "$f"; then remove_file "$f"
    elif carries_our_text "$f"; then
      if [ "$SCOPE" = project ]; then remove_file "$f"
      else info "$f stays: it is not as this installation wrote it, or belongs to one in the project (--scope=project)"; fi
    fi
  done
  if [ "$SCOPE" = user ] && carries_our_text "$HOME/.claude/CLAUDE.md"; then remove_file "$HOME/.claude/CLAUDE.md"; fi
  run rm -f "$(record_path)"
  ok "Uninstalled."
}

# ---- main ------------------------------------------------------------------
main() {
  parse_args "$@"
  log "${BOLD}AI Dev Team installer${NC}  ${DIM}(source: $SOURCE_DIR)${NC}"
  [ "$DRY_RUN" = 1 ] && warn "DRY RUN — no changes will be made"
  [ "$UNINSTALL" = 1 ] && { do_uninstall; exit 0; }

  prompt_editors
  info "Editors: ${EDITORS:-none}   Scope: $SCOPE   Preset: $PRESET   Mode: $([ "$LINK" = 1 ] && echo symlink || echo copy)"
  [ -n "$EDITORS" ] || die "No editors selected."

  install_content
  emit_agents_and_claude
  emit_cursor
  emit_kiro
  emit_vscode
  emit_mcp
  if [ "$DRY_RUN" != 1 ]; then sort -u -o "$(record_path)" "$(record_path)"; fi

  log ""
  ok "${BOLD}Done.${NC}"
  if has_editor claude; then
    log "  • Claude Code: restart it, then try ${BOLD}/agents${NC}."
    log "  • Optional advanced backends (Python venvs, Multi-LLM and Atlassian MCP servers): ${BOLD}scripts/setup-claude-backends.sh${NC}"
  fi
  has_editor cursor && log "  • Cursor: rules in .cursor/rules/ + AGENTS.md are active on next session."
  has_editor kiro   && log "  • Kiro: steering in .kiro/steering/ + AGENTS.md are active."
  has_editor vscode && log "  • VS Code: .github/copilot-instructions.md + AGENTS.md are active."
  log "  • Workflow preset is ${BOLD}$PRESET${NC} — edit $(override_ref) to change."
}

main "$@"
