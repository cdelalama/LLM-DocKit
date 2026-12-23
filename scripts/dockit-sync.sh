#!/bin/sh
# dockit-sync.sh -- Sync LLM-DocKit template files to downstream projects.
# Reads dockit-sync-manifest.yml for file strategies.
#
# Usage: scripts/dockit-sync.sh [options]
#
# Options:
#   --dry-run          Show changes without applying (DEFAULT)
#   --apply            Apply changes
#   --init-state       Bootstrap: adopt current state as baseline
#   --untracked-existing-adoption
#                      With --init-state, preserve unknown prior template identity
#   --project PATH     Sync a single project
#   --all              Sync all .dockit-enabled projects
#   --src-root PATH    Root directory for projects (default: ~/src)
#   --only SELECTOR    Sync only a manifest path or path:section (repeatable)
#   --pinned-copy FROM TO
#                      Sync selected copy-strategy helpers between approved Git commits
#   --force            Overwrite even with conflicts
#   --git-branch       Create git branch before applying
#   --json             Report in JSON format
#   --restore TS       Restore backup by timestamp
#
# This script runs ONLY from LLM-DocKit root. It is NOT copied to downstream.

set -e
# Repository discovery must be tied to --project, never inherited from a
# caller's unrelated Git command or hook environment.
unset GIT_DIR GIT_WORK_TREE GIT_COMMON_DIR GIT_INDEX_FILE \
    GIT_OBJECT_DIRECTORY GIT_ALTERNATE_OBJECT_DIRECTORIES GIT_NAMESPACE

# ============================================================================
# Constants
# ============================================================================

SYNC_TOOL_VERSION="1.3.0"
SUPPORTED_SCHEMA_VERSION="1"
DOCKIT_DIR_NAME=".dockit"

# ============================================================================
# Globals (set during init)
# ============================================================================

DOCKIT_ROOT=""
MANIFEST=""
TEMPLATE_VERSION=""
TEMPLATE_REF=""

# Mode flags
MODE="dry-run"           # dry-run | apply | init-state | restore
PROJECT_PATH=""
SYNC_ALL=false
SRC_ROOT="$HOME/src"
FORCE=false
GIT_BRANCH=false
JSON_OUTPUT=false
RESTORE_TS=""
ONLY_SELECTORS=""
PIN_FROM=""
PIN_TO=""
UNTRACKED_EXISTING_ADOPTION=false

# Runtime
TMPDIR=""
LOCK_PATH=""
BACKUP_DIR=""
BACKUP_MANIFEST=""
HAS_CONFLICTS=false
CURRENT_PROJECT=""
LOCK_ERROR_DETAIL=""
PROJECT_GIT_DIR=""

# Counters (per-project, reset in sync_project)
COUNT_UPDATED=0
COUNT_NEW=0
COUNT_SKIPPED=0
COUNT_CONFLICT=0
COUNT_ERROR=0

# Global exit code (accumulates across --all)
GLOBAL_EXIT=0

# JSON accumulator (newline-separated lines)
JSON_ENTRIES=""

# ============================================================================
# Utility functions
# ============================================================================

die() {
    echo "ERROR: $*" >&2
    exit 1
}

warn() {
    echo "WARN: $*" >&2
}

info() {
    if ! $JSON_OUTPUT; then
        echo "$*"
    fi
}

json_escape() {
    printf '%s' "$1" | sed 's/\\/\\\\/g; s/"/\\"/g'
}

append_only_selector() {
    _selector="$1"
    if [ -z "$ONLY_SELECTORS" ]; then
        ONLY_SELECTORS="$_selector"
    else
        ONLY_SELECTORS="$ONLY_SELECTORS
$_selector"
    fi
}

# Return success when a manifest path is in the selected scope. A whole-file
# selector and any path:section selector both select the manifest entry.
entry_is_selected() {
    _relpath="$1"
    [ -z "$ONLY_SELECTORS" ] && return 0

    while IFS= read -r _selector; do
        [ "$_selector" = "$_relpath" ] && return 0
        case "$_selector" in
            "$_relpath":*) return 0 ;;
        esac
    done <<EOF
$ONLY_SELECTORS
EOF
    return 1
}

# Return success only for an exact whole-file selector.
path_is_selected_as_whole() {
    _relpath="$1"
    [ -z "$ONLY_SELECTORS" ] && return 0

    while IFS= read -r _selector; do
        [ "$_selector" = "$_relpath" ] && return 0
    done <<EOF
$ONLY_SELECTORS
EOF
    return 1
}

# Return success when a section is selected directly or through its whole file.
section_is_selected() {
    _relpath="$1"
    _section_id="$2"
    [ -z "$ONLY_SELECTORS" ] && return 0

    while IFS= read -r _selector; do
        [ "$_selector" = "$_relpath" ] && return 0
        [ "$_selector" = "$_relpath:$_section_id" ] && return 0
    done <<EOF
$ONLY_SELECTORS
EOF
    return 1
}

# Validate every selector against the current manifest before touching any
# downstream project. Section selectors are valid only for section-merge files.
validate_only_selectors() {
    [ -z "$ONLY_SELECTORS" ] && return 0

    if [ "$MODE" = "init-state" ] || [ "$MODE" = "restore" ]; then
        die "--only cannot be combined with --$MODE"
    fi

    _selector_entries="$TMPDIR/selector_entries.txt"
    parse_manifest "$MANIFEST" "$_selector_entries"

    while IFS= read -r _selector; do
        [ -n "$_selector" ] || die "--only requires a non-empty selector"

        case "$_selector" in
            *:*)
                _selector_path=${_selector%%:*}
                _selector_section=${_selector#*:}
                [ -n "$_selector_path" ] && [ -n "$_selector_section" ] || \
                    die "Invalid --only selector: $_selector"
                _selector_strategy=$(awk -v path="$_selector_path" '$1 == path { print $2; exit }' "$_selector_entries")
                [ -n "$_selector_strategy" ] || die "Unknown --only path: $_selector_path"
                [ "$_selector_strategy" = "section-merge" ] || \
                    die "Section selector requires section-merge strategy: $_selector"
                grep -qxF "<!-- DOCKIT-TEMPLATE:START $_selector_section -->" \
                    "$DOCKIT_ROOT/$_selector_path" 2>/dev/null || \
                    die "Unknown --only section: $_selector"
                ;;
            *)
                _selector_strategy=$(awk -v path="$_selector" '$1 == path { print $2; exit }' "$_selector_entries")
                [ -n "$_selector_strategy" ] || die "Unknown --only path: $_selector"
                [ "$_selector_strategy" != "skip" ] || \
                    die "--only cannot select a project-specific skip path: $_selector"
                ;;
        esac
    done <<EOF
$ONLY_SELECTORS
EOF
}

# Detect hash command (sha256sum or shasum -a 256)
detect_hash_cmd() {
    if command -v sha256sum >/dev/null 2>&1; then
        HASH_CMD="sha256sum"
    elif command -v shasum >/dev/null 2>&1; then
        HASH_CMD="shasum -a 256"
    else
        die "No sha256 hash command found (need sha256sum or shasum)"
    fi
}

# Canonical hash: strip CR, trailing whitespace, trailing newlines, then hash
normalize_and_hash() {
    tr -d '\r' | sed 's/[[:space:]]*$//' | awk 'NR>1{print prev} {prev=$0} END{if(NR>0) printf "%s", prev}' | $HASH_CMD | awk '{print $1}'
}

# Hash a file with normalization
hash_file() {
    normalize_and_hash < "$1"
}

# ============================================================================
# Manifest lint and parse
# ============================================================================

lint_manifest() {
    _manifest="$1"

    # Reject tabs
    if awk '/\t/ { found=1; exit } END { exit !found }' "$_manifest" 2>/dev/null; then
        die "Manifest contains tabs (only spaces allowed): $_manifest"
    fi

    # Validate schema_version is present and supported
    _schema=$(grep '^schema_version:' "$_manifest" 2>/dev/null | head -1 | sed 's/^schema_version:[[:space:]]*//' | tr -d '[:space:]')
    if [ -z "$_schema" ]; then
        die "Manifest missing schema_version: $_manifest"
    fi
    if [ "$_schema" != "$SUPPORTED_SCHEMA_VERSION" ]; then
        die "Unsupported schema_version: $_schema (expected: $SUPPORTED_SCHEMA_VERSION)"
    fi

    # Validate entry format (tolerant of leading whitespace)
    _entry_regex='^[[:space:]]*-[[:space:]]*path:[[:space:]]*[^[:space:]]+[[:space:]]+strategy:[[:space:]]*(copy|skip|section-merge|yaml-merge)[[:space:]]*$'
    _lint_errors=""
    _lint_tmpfile="$TMPDIR/lint_entries.txt"
    grep '^[[:space:]]*-[[:space:]]*path:' "$_manifest" > "$_lint_tmpfile" || true
    while IFS= read -r _line; do
        if ! echo "$_line" | grep -qE "$_entry_regex"; then
            _lint_errors="${_lint_errors}  Invalid entry: $_line
"
        fi
    done < "$_lint_tmpfile"
    if [ -n "$_lint_errors" ]; then
        die "Manifest lint errors in $_manifest:
$_lint_errors"
    fi

    # Reject duplicate paths
    _dups=$(grep '^[[:space:]]*-[[:space:]]*path:' "$_manifest" | \
        sed 's/^[[:space:]]*-[[:space:]]*path:[[:space:]]*//' | \
        sed 's/[[:space:]]*strategy:.*//' | sort | uniq -d)
    if [ -n "$_dups" ]; then
        die "Duplicate paths in manifest: $_dups"
    fi
}

# Parse manifest into tmpfile: "path strategy" per line
parse_manifest() {
    _manifest="$1"
    _output="$2"
    grep '^[[:space:]]*-[[:space:]]*path:' "$_manifest" | \
        sed 's/^[[:space:]]*-[[:space:]]*path:[[:space:]]*//' | \
        sed 's/[[:space:]]*strategy:[[:space:]]*/\t/' | \
        sed 's/[[:space:]]*$//' | \
        tr '\t' ' ' > "$_output"
}

# ============================================================================
# Lock management
# ============================================================================

acquire_lock() {
    _project_root="$1"
    _dockit_dir="$PROJECT_GIT_DIR/$DOCKIT_DIR_NAME"
    _candidate_lock="$_dockit_dir/sync.lock"
    LOCK_ERROR_DETAIL=""

    if ! mkdir -p "$_dockit_dir"; then
        LOCK_ERROR_DETAIL="cannot create lock directory: $_dockit_dir"
        return 1
    fi

    if [ -f "$_candidate_lock" ]; then
        _lock_pid=$(cat "$_candidate_lock" 2>/dev/null || echo "")
        if [ -n "$_lock_pid" ] && kill -0 "$_lock_pid" 2>/dev/null; then
            LOCK_ERROR_DETAIL="locked by active PID $_lock_pid"
            return 1
        else
            warn "Stale lock found (PID: $_lock_pid not running). Removing."
            rm -f "$_candidate_lock"
        fi
    fi

    if ! echo "$$" > "$_candidate_lock"; then
        LOCK_ERROR_DETAIL="cannot write lock file: $_candidate_lock"
        return 1
    fi
    LOCK_PATH="$_candidate_lock"
}

release_lock() {
    if [ -n "$LOCK_PATH" ] && [ -f "$LOCK_PATH" ]; then
        rm -f "$LOCK_PATH"
    fi
    LOCK_PATH=""
}

# ============================================================================
# Backup and restore
# ============================================================================

# Create backup dir, returns path via BACKUP_DIR global
create_backup_dir() {
    _project_root="$1"
    _ts=$(date +%Y%m%d_%H%M%S)
    _backups_root="$PROJECT_GIT_DIR/$DOCKIT_DIR_NAME/backups"
    mkdir -p "$_backups_root"
    # Never truncate a previous run's manifest when two applies share a second.
    BACKUP_DIR=$(mktemp -d "$_backups_root/$_ts.XXXXXX")
    BACKUP_MANIFEST="$BACKUP_DIR/backup-manifest.txt"
    : > "$BACKUP_MANIFEST"
}

# Record a file in the backup manifest and copy if it exists
backup_file() {
    _project_root="$1"
    _relpath="$2"
    _fullpath="$_project_root/$_relpath"

    if [ -f "$_fullpath" ]; then
        # File exists -> UPDATED
        _backup_dest="$BACKUP_DIR/$_relpath"
        mkdir -p "$(dirname "$_backup_dest")"
        cp -p "$_fullpath" "$_backup_dest"
        echo "UPDATED $_relpath" >> "$BACKUP_MANIFEST"
    else
        # File doesn't exist -> NEW
        echo "NEW $_relpath" >> "$BACKUP_MANIFEST"
    fi
}

# Rollback using backup manifest
rollback() {
    _project_root="$1"
    _backup_dir="$2"
    _manifest_file="$_backup_dir/backup-manifest.txt"

    if [ ! -f "$_manifest_file" ]; then
        warn "No backup manifest found at $_manifest_file"
        return 1
    fi

    info "Rolling back changes..."
    while IFS=' ' read -r _action _relpath; do
        case "$_action" in
            UPDATED)
                _src="$_backup_dir/$_relpath"
                _dst="$_project_root/$_relpath"
                if [ -f "$_src" ]; then
                    mkdir -p "$(dirname "$_dst")"
                    cp -p "$_src" "$_dst"
                    info "  Restored: $_relpath"
                else
                    warn "  Backup file missing: $_src"
                fi
                ;;
            NEW)
                _dst="$_project_root/$_relpath"
                if [ -f "$_dst" ]; then
                    rm -f "$_dst"
                    info "  Removed (was new): $_relpath"
                fi
                ;;
            *)
                warn "  Unknown backup action: $_action $_relpath"
                ;;
        esac
    done < "$_manifest_file"
    info "Rollback complete."
}

# Restore a specific backup by timestamp
restore_backup() {
    _project_root="$1"
    _timestamp="$2"
    _backup_dir="$PROJECT_GIT_DIR/$DOCKIT_DIR_NAME/backups/$_timestamp"

    if [ ! -d "$_backup_dir" ]; then
        warn "Backup not found: $_backup_dir"
        return 1
    fi

    rollback "$_project_root" "$_backup_dir"
}

# Retire only this run's empty scaffold. Earlier backups have unknown custody;
# successful sync is not authority to erase another run's rollback evidence.
cleanup_backups() {
    if [ -n "$BACKUP_DIR" ] && [ -f "$BACKUP_MANIFEST" ]; then
        if [ ! -s "$BACKUP_MANIFEST" ]; then
            rm -f "$BACKUP_MANIFEST"
            rmdir "$BACKUP_DIR" || warn "This run's empty backup directory contains unexpected material; retained: $BACKUP_DIR"
        else
            warn "Rollback backup retained: $BACKUP_DIR; owner: adopter; review at acceptance of this sync. Earlier backups are unchanged; retirement requires the owner's custody decision."
        fi
    fi
}

# ============================================================================
# State management
# ============================================================================

read_state_version() {
    _state_file="$1"
    if [ -f "$_state_file" ]; then
        grep '^template_version:' "$_state_file" 2>/dev/null | head -1 | \
            sed 's/^template_version:[[:space:]]*//' | tr -d '"' | tr -d "'" | tr -d '[:space:]'
    fi
}

read_state_ref() {
    _state_file="$1"
    if [ -f "$_state_file" ]; then
        grep '^template_ref:' "$_state_file" 2>/dev/null | head -1 | \
            sed 's/^template_ref:[[:space:]]*//' | tr -d '"' | tr -d "'" | tr -d '[:space:]'
    fi
}

flatten_state_hashes() {
    _state_file="$1"
    _flat_file="$2"

    awk '
        /^section_hashes:[[:space:]]*$/ { in_hashes=1; next }
        in_hashes && /^  [^[:space:]][^:]*:[[:space:]]*$/ {
            current_file=$0
            sub(/^  /, "", current_file)
            sub(/:[[:space:]]*$/, "", current_file)
            next
        }
        in_hashes && /^    [^[:space:]][^:]*:[[:space:]]*/ {
            line=$0
            sub(/^    /, "", line)
            section=line
            sub(/:.*/, "", section)
            hash=line
            sub(/^[^:]*:[[:space:]]*/, "", hash)
            gsub(/\042/, "", hash)
            gsub(/\047/, "", hash)
            if (current_file != "" && section != "" && hash != "") {
                print current_file, section, hash
            }
        }
    ' "$_state_file" > "$_flat_file"
}

state_hashes_format_valid() {
    _state_file="$1"

    awk '
        /^[[:space:]]*section_hashes:/ {
            if ($0 != "section_hashes:" || seen_hashes) bad=1
            seen_hashes=1
            in_hashes=1
            next
        }
        in_hashes && /^  [^[:space:]][^:]*:[[:space:]]*$/ {
            have_file=1
            next
        }
        in_hashes && /^    [^[:space:]][^:]*:[[:space:]]*/ && have_file {
            value=$0
            sub(/^    [^:]*:[[:space:]]*/, "", value)
            sub(/[[:space:]]*$/, "", value)
            if (value ~ /^".*"$/) {
                sub(/^"/, "", value)
                sub(/"$/, "", value)
            } else if (value ~ /^\047.*\047$/) {
                sub(/^\047/, "", value)
                sub(/\047$/, "", value)
            }
            if (length(value) != 64 || value ~ /[^0-9a-f]/) bad=1
            else entries += 1
            next
        }
        in_hashes && /^[[:space:]]*$/ { next }
        in_hashes { bad=1 }
        END {
            if (seen_hashes && entries == 0) bad=1
            exit bad
        }
    ' "$_state_file"
}

# Read a section hash from state.yml
# Usage: read_section_hash state_file filename section_id
read_section_hash() {
    _state_file="$1"
    _filename="$2"
    _section_id="$3"

    if [ ! -f "$_state_file" ]; then
        return
    fi

    # Simple line-based parse: look for "    section_id: hash" after "  filename:"
    _in_file=false
    while IFS= read -r _line; do
        case "$_line" in
            *"$_filename:"*)
                _in_file=true
                ;;
            *":"*)
                if $_in_file; then
                    _key=$(echo "$_line" | sed 's/^[[:space:]]*//' | sed 's/:.*//')
                    _val=$(echo "$_line" | sed 's/^[^:]*:[[:space:]]*//' | tr -d '"' | tr -d "'")
                    if [ "$_key" = "$_section_id" ]; then
                        echo "$_val"
                        return
                    fi
                    # If we hit a non-indented key, we left the file section
                    case "$_line" in
                        "  "*)  ;;  # still indented, continue
                        *)  _in_file=false ;;
                    esac
                fi
                ;;
        esac
    done < "$_state_file"
}

write_state() {
    _project_root="$1"
    _mode="$2"
    _section_hashes_file="$3"  # optional: tmpfile with "filename section_id hash" lines

    _state_file="$PROJECT_GIT_DIR/$DOCKIT_DIR_NAME/state.yml"
    mkdir -p "$(dirname "$_state_file")"

    _now=$(date -u +%Y-%m-%dT%H:%M:%SZ 2>/dev/null || date +%Y-%m-%dT%H:%M:%SZ)

    _state_template_version="$TEMPLATE_VERSION"
    _state_template_ref="$TEMPLATE_REF"
    if [ "$_mode" = "init-state" ] && $UNTRACKED_EXISTING_ADOPTION; then
        _state_template_version="pre-registration"
        _state_template_ref="untracked-existing-adoption"
    fi

    _state_tmp="$TMPDIR/state_new.yml"
    cat > "$_state_tmp" <<STATEEOF
# .git/.dockit/state.yml -- auto-generated by dockit-sync.sh. Do not edit.
template_version: "$_state_template_version"
template_ref: "$_state_template_ref"
last_sync_at: "$_now"
last_sync_mode: "$_mode"
sync_tool_version: "$SYNC_TOOL_VERSION"
STATEEOF

    # Append section hashes if provided
    if [ -n "$_section_hashes_file" ] && [ -f "$_section_hashes_file" ] && [ -s "$_section_hashes_file" ]; then
        echo "section_hashes:" >> "$_state_tmp"
        _current_file=""
        while IFS=' ' read -r _sf _sid _shash; do
            if [ "$_sf" != "$_current_file" ]; then
                echo "  $_sf:" >> "$_state_tmp"
                _current_file="$_sf"
            fi
            echo "    $_sid: \"$_shash\"" >> "$_state_tmp"
        done < "$_section_hashes_file"
    fi

    cp "$_state_tmp" "$_state_file"
}

# Merge selected section baselines while preserving the adopter's full-template
# identity. This prevents a narrow policy rollout from claiming full currency
# without sacrificing future conflict detection for the section just applied.
write_state_selective() {
    _project_root="$1"
    _selected_hashes_file="$2"
    _state_file="$PROJECT_GIT_DIR/$DOCKIT_DIR_NAME/state.yml"

    if [ ! -f "$_state_file" ]; then
        warn "Selective state merge requires an existing state file: $_state_file"
        return 1
    fi
    [ -s "$_selected_hashes_file" ] || return 0

    if ! state_hashes_format_valid "$_state_file"; then
        warn "Selective state merge rejected malformed section_hashes in $_state_file"
        return 1
    fi

    _preserved_version=$(read_state_version "$_state_file")
    _preserved_ref=$(read_state_ref "$_state_file")
    if [ -z "$_preserved_version" ] || [ -z "$_preserved_ref" ]; then
        warn "Selective state merge requires template_version and template_ref in $_state_file"
        return 1
    fi

    _existing_hashes="$TMPDIR/state_existing_hashes.txt"
    _merged_hashes="$TMPDIR/state_merged_hashes.txt"
    flatten_state_hashes "$_state_file" "$_existing_hashes"
    cp "$_existing_hashes" "$_merged_hashes"

    while IFS=' ' read -r _sf _sid _shash; do
        _merge_tmp="$TMPDIR/state_hash_merge.tmp"
        awk -v file="$_sf" -v section="$_sid" -v hash="$_shash" '
            $1 == file && $2 == section {
                print file, section, hash
                replaced=1
                next
            }
            { print }
            END {
                if (!replaced) print file, section, hash
            }
        ' "$_merged_hashes" > "$_merge_tmp"
        mv "$_merge_tmp" "$_merged_hashes"
    done < "$_selected_hashes_file"

    LC_ALL=C sort -k1,1 -k2,2 "$_merged_hashes" > "$_merged_hashes.sorted"
    mv "$_merged_hashes.sorted" "$_merged_hashes"

    _now=$(date -u +%Y-%m-%dT%H:%M:%SZ 2>/dev/null || date +%Y-%m-%dT%H:%M:%SZ)
    _state_tmp="$TMPDIR/state_selective_new.yml"
    cat > "$_state_tmp" <<STATEEOF
# .git/.dockit/state.yml -- auto-generated by dockit-sync.sh. Do not edit.
template_version: "$_preserved_version"
template_ref: "$_preserved_ref"
last_sync_at: "$_now"
last_sync_mode: "apply-selective"
sync_tool_version: "$SYNC_TOOL_VERSION"
STATEEOF

    if [ -s "$_merged_hashes" ]; then
        echo "section_hashes:" >> "$_state_tmp"
        _current_file=""
        while IFS=' ' read -r _sf _sid _shash; do
            if [ "$_sf" != "$_current_file" ]; then
                echo "  $_sf:" >> "$_state_tmp"
                _current_file="$_sf"
            fi
            echo "    $_sid: \"$_shash\"" >> "$_state_tmp"
        done < "$_merged_hashes"
    fi

    cp "$_state_tmp" "$_state_file"
}

# ============================================================================
# Config reading (.dockit-config.yml)
# ============================================================================

# Both tools consume the same parsed project policy, including partial mode.
is_section_excluded() {
    grep -Fqx "exclude:$3" "$_preserved"
}

# ============================================================================
# Report functions
# ============================================================================

report_entry() {
    _file="$1"
    _status="$2"
    _detail="$3"

    if $JSON_OUTPUT; then
        _json_project=$(json_escape "$CURRENT_PROJECT")
        _json_file=$(json_escape "$_file")
        _json_status=$(json_escape "$_status")
        _json_detail=$(json_escape "$_detail")
        _json_line="{\"project\": \"$_json_project\", \"file\": \"$_json_file\", \"status\": \"$_json_status\", \"detail\": \"$_json_detail\"}"
        if [ -z "$JSON_ENTRIES" ]; then
            JSON_ENTRIES="$_json_line"
        else
            JSON_ENTRIES="$JSON_ENTRIES
$_json_line"
        fi
    else
        printf "  %-40s %-10s %s\n" "$_file" "$_status" "$_detail"
    fi

    case "$_status" in
        UPDATED)  COUNT_UPDATED=$((COUNT_UPDATED + 1)) ;;
        NEW)      COUNT_NEW=$((COUNT_NEW + 1)) ;;
        SKIPPED)  COUNT_SKIPPED=$((COUNT_SKIPPED + 1)) ;;
        CONFLICT) COUNT_CONFLICT=$((COUNT_CONFLICT + 1)) ;;
        ERROR)    COUNT_ERROR=$((COUNT_ERROR + 1)) ;;
    esac
}

print_summary() {
    if ! $JSON_OUTPUT; then
        echo ""
        echo "Summary: $COUNT_UPDATED updated, $COUNT_NEW new, $COUNT_SKIPPED skipped, $COUNT_CONFLICT conflicts, $COUNT_ERROR errors"
    fi
}

print_json_report() {
    echo "["
    if [ -n "$JSON_ENTRIES" ]; then
        printf '%s\n' "$JSON_ENTRIES" | awk '
            NR == 1 { print "  " $0; next }
            { print "  ," $0 }
        '
    fi
    echo "]"
}

# ============================================================================
# Sync strategies
# ============================================================================

normalize_project_doc_version() {
    _project_root="$1"
    _relpath="$2"
    # Shell/Python fixtures may quote a doc-version marker as test data. Only
    # copied documents own a downstream document version.
    case "$_relpath" in
        *.md) ;;
        *) return 0 ;;
    esac
    _target_file="$_project_root/$_relpath"
    _version_file="$_project_root/VERSION"

    [ -f "$_target_file" ] || return 0
    [ -f "$_version_file" ] || return 0
    grep -q '<!-- doc-version:' "$_target_file" 2>/dev/null || return 0

    _project_version=$(head -1 "$_version_file" | tr -d '[:space:]')
    echo "$_project_version" | grep -qE '^[0-9]+\.[0-9]+\.[0-9]+$' || return 0

    _tmp_normalized=$(mktemp)
    sed "s/<!-- doc-version: [0-9][0-9]*\.[0-9][0-9]*\.[0-9][0-9]* -->/<!-- doc-version: $_project_version -->/" \
        "$_target_file" > "$_tmp_normalized"
    if cmp -s "$_target_file" "$_tmp_normalized"; then
        rm -f "$_tmp_normalized"
    else
        cat "$_tmp_normalized" > "$_target_file"
        rm -f "$_tmp_normalized"
    fi
}

# Copy strategy: overwrite downstream with template version
sync_copy() {
    _project_root="$1"
    _relpath="$2"
    _template_file="$DOCKIT_ROOT/$_relpath"
    _downstream_file="$_project_root/$_relpath"

    if [ ! -f "$_template_file" ]; then
        report_entry "$_relpath" "ERROR" "template file not found"
        return
    fi

    if [ -n "$PIN_TO" ] && ! verify_pinned_copy "$_project_root" "$_relpath"; then
        HAS_CONFLICTS=true
        report_entry "$_relpath" "CONFLICT" "local bytes differ from the approved managed baseline"
        return
    fi

    if [ ! -f "$_downstream_file" ]; then
        # New file
        if [ "$MODE" = "apply" ]; then
            backup_file "$_project_root" "$_relpath"
            mkdir -p "$(dirname "$_downstream_file")"
            cp -p "$_template_file" "$_downstream_file"
            normalize_project_doc_version "$_project_root" "$_relpath"
        fi
        report_entry "$_relpath" "NEW" "will be created from template"
        return
    fi

    # Compare actual copies. Never strip whitespace from executable content.
    case "$_relpath" in
        *.md)
            mkdir -p "$TMPDIR/normalized/$(dirname "$_relpath")"
            cp "$_template_file" "$TMPDIR/normalized/$_relpath"
            if [ -f "$_project_root/VERSION" ]; then
                cp "$_project_root/VERSION" "$TMPDIR/normalized/VERSION"
                (normalize_project_doc_version "$TMPDIR/normalized" "$_relpath")
            fi
            _expected_copy="$TMPDIR/normalized/$_relpath"
            ;;
        *) _expected_copy="$_template_file" ;;
    esac
    if cmp -s "$_expected_copy" "$_downstream_file"; then
        report_entry "$_relpath" "SKIPPED" "already up to date"
        return
    fi

    # Different -> update
    if [ "$MODE" = "apply" ]; then
        backup_file "$_project_root" "$_relpath"
        cp -p "$_template_file" "$_downstream_file"
        normalize_project_doc_version "$_project_root" "$_relpath"
    fi
    report_entry "$_relpath" "UPDATED" "template changed"
}

verify_pinned_copy() {
    # Preserve edits even if committed, ignored, or skipped by Git's stat cache.
    _pin_path="$1/$2"
    [ ! -L "$1/scripts" ] && [ ! -L "$_pin_path" ] &&
        [ ! -L "$DOCKIT_ROOT/scripts" ] && [ ! -L "$DOCKIT_ROOT/$2" ] || return 1
    _pin_status=$(git -C "$1" status --porcelain --untracked-files=all -- "$2") || return 1
    [ -z "$_pin_status" ] || return 1
    git --no-replace-objects -C "$DOCKIT_ROOT" show "$PIN_TO:$2" > "$TMPDIR/pin-target" || return 1
    cmp -s "$DOCKIT_ROOT/$2" "$TMPDIR/pin-target" || return 1
    if [ ! -e "$_pin_path" ]; then
        ! git -C "$1" ls-files --error-unmatch -- "$2" >/dev/null 2>&1
        return
    fi
    [ -f "$_pin_path" ] || return 1
    if cmp -s "$_pin_path" "$TMPDIR/pin-target"; then
        return 0
    fi
    git --no-replace-objects -C "$DOCKIT_ROOT" show "$PIN_FROM:$2" > "$TMPDIR/pin-base" 2>/dev/null &&
        cmp -s "$_pin_path" "$TMPDIR/pin-base"
}

# Write DST as the copy of SRC that section-merge reads, and set SM_EOL to the
# line-ending style to write back. A file with LF template markers is read as
# it is (SM_EOL=lf), exactly as before. A file whose lines all end in CRLF, or
# whose template markers do, is read without the CR so that markers and headings
# compare independently of line endings; SM_EOL then names its prevailing style.
section_merge_view() {
    _smv_src="$1"
    _smv_dst="$2"
    _smv_cr=$(printf '\r')
    SM_EOL=lf
    cp "$_smv_src" "$_smv_dst"
    _smv_cr_lines=$(grep -c "$_smv_cr\$" "$_smv_src" 2>/dev/null) || true
    [ "$_smv_cr_lines" = "0" ] && return 0
    _smv_lines=$(awk 'END { print NR }' "$_smv_src")
    if [ "$_smv_cr_lines" != "$_smv_lines" ] \
        && ! grep -q "^<!-- DOCKIT-TEMPLATE:[A-Z]* .* -->$_smv_cr\$" "$_smv_src" 2>/dev/null; then
        return 0
    fi
    sed "s/$_smv_cr\$//" "$_smv_src" > "$_smv_dst"
    [ "$((_smv_cr_lines * 2))" -ge "$_smv_lines" ] && SM_EOL=crlf
    if [ "$_smv_cr_lines" != "$_smv_lines" ]; then
        warn "Mixed line endings around template markers in $_smv_src; a changed file is written with $SM_EOL endings"
    fi
    return 0
}

# Decide whether the line equal to TEXT (trailing blanks ignored) in FILE can
# anchor an inserted section. Prints its line number, or "0 <reason>".
# Deliberately not a Markdown parser: the heading must occur exactly once among
# all raw lines, and any doubt about what precedes it is a refusal, so the
# caller falls back to the footer placement.
anchor_line() {
    DOCKIT_TEXT="$2" awk '
        function refuse(why) { if (reason == "") reason = why }
        {
            line = $0
            sub(/[ \t]+$/, "", line)
            if (line == ENVIRON["DOCKIT_TEXT"]) {
                count++
                if (count == 1) {
                    at = NR
                    if (fence_len) refuse("it follows a code fence that is not closed")
                    if (comment_open) refuse("it follows an HTML comment that is not closed")
                    if (depth) refuse("it is inside a managed section")
                    if (NR > 1 && previous != "") refuse("it is not preceded by a blank line")
                }
            }
            if (count) next
            previous = line

            # Code fences: only plain fence lines, opened and closed in pairs.
            if (index(line, "```") || index(line, "~~~")) {
                text = line
                n = 0
                while (n < 3 && substr(text, 1, 1) == " ") { text = substr(text, 2); n++ }
                mark = substr(text, 1, 1)
                n = 0
                while (substr(text, n + 1, 1) == mark) n++
                rest = substr(text, n + 1)
                if ((mark != "`" && mark != "~") || n < 3 || index(rest, "`") || index(rest, "~"))
                    refuse("line " NR " has a code fence marker that is not a plain fence line")
                else if (!fence_len) { fence_mark = mark; fence_len = n }
                else if (mark == fence_mark && n >= fence_len && rest == "") fence_len = 0
                else refuse("line " NR " has a fence marker inside an open code fence")
            }

            # HTML that can hold literal text.
            lower = tolower(line)
            if (lower ~ /<(pre|code|script|style|textarea|xmp)/ || index(line, "<?") || index(lower, "<![cdata["))
                refuse("line " NR " has an HTML element that can hold literal text")
            text = line
            while (1) {
                if (!comment_open) {
                    i = index(text, "<!--"); if (!i) break
                    text = substr(text, i + 4); comment_open = 1
                } else {
                    i = index(text, "-->"); if (!i) break
                    text = substr(text, i + 3); comment_open = 0
                }
            }

            # Managed sections: a depth counter; nesting or a stray END is doubt.
            if (line ~ /<!-- DOCKIT-[A-Z-]+:START/) {
                if (depth) refuse("line " NR " opens a managed section inside another")
                depth++
            } else if (line ~ /<!-- DOCKIT-[A-Z-]+:END/) {
                if (depth) depth--
                else refuse("line " NR " closes a managed section that is not open")
            }
        }
        END {
            if (count != 1) print "0 it occurs " count + 0 " times (exactly one needed)"
            else if (reason != "") print "0 " reason
            else print at
        }
    ' "$1"
}

# A fallback is not permission to insert into an unfinished example/comment.
# Check the insertion point (0 means EOF), independently of anchor ambiguity.
insertion_context_safe() {
    awk -v stop="$2" '
        {
            if (stop && NR == stop) exit
            line = $0
            sub(/[ \t]+$/, "", line)
            lower = tolower(line)
            if (fence_len) {
                text = line; spaces = 0
                while (spaces < 3 && substr(text, 1, 1) == " ") { text = substr(text, 2); spaces++ }
                n = 0; while (substr(text, n + 1, 1) == fence_mark) n++
                if (n >= fence_len && substr(text, n + 1) == "") fence_len = 0
                next
            }
            if (raw_tag != "") {
                if (lower ~ ("</" raw_tag "[ \t]*>")) raw_tag = ""
                next
            }
            if (raw_end != "") {
                if (index(line, raw_end)) raw_end = ""
                next
            }
            # Remove complete comments before considering Markdown fences.
            text = line; outside = ""
            while (1) {
                if (comment_open) {
                    at = index(text, "-->")
                    if (!at) { text = ""; break }
                    text = substr(text, at + 3); comment_open = 0
                } else {
                    at = index(text, "<!--")
                    if (!at) { outside = outside text; break }
                    outside = outside substr(text, 1, at - 1)
                    text = substr(text, at + 4); comment_open = 1
                }
            }
            lower = tolower(outside)
            if (index(lower, "<![cdata[")) {
                raw_end = "]]>"
                if (index(outside, raw_end)) raw_end = ""
                next
            }
            if (index(outside, "<?")) {
                raw_end = "?>"
                if (index(outside, raw_end)) raw_end = ""
                next
            }
            if (match(lower, /<(pre|code|script|style|textarea|xmp)([ \t>]|$)/)) {
                raw_tag = substr(lower, RSTART + 1, RLENGTH - 1)
                sub(/[ \t>].*$/, "", raw_tag)
                if (lower ~ ("</" raw_tag "[ \t]*>")) raw_tag = ""
            }
            text = outside; spaces = 0
            while (spaces < 3 && substr(text, 1, 1) == " ") { text = substr(text, 2); spaces++ }
            mark = substr(text, 1, 1)
            n = 0; while (substr(text, n + 1, 1) == mark && n < length(text)) n++
            rest = substr(text, n + 1)
            # Backticks in the info string make this inline text, not a fence.
            if ((mark == "`" || mark == "~") && n >= 3 && !(mark == "`" && index(rest, "`"))) {
                fence_mark = mark; fence_len = n
            }
        }
        END { exit (fence_len || comment_open || raw_tag != "" || raw_end != "") ? 1 : 0 }
    ' "$1"
}

# Print the number of the first line equal to TEXT (trailing blanks ignored)
# that is outside every DOCKIT START/END pair in FILE, or 0. With unbalanced
# markers every occurrence counts.
unmanaged_line() {
    DOCKIT_TEXT="$2" awk '
        {
            line = $0
            sub(/[ \t]+$/, "", line)
            if (line ~ /<!-- DOCKIT-[A-Z-]+:START/) { if (depth) bad = 1; depth++; next }
            if (line ~ /<!-- DOCKIT-[A-Z-]+:END/) { if (depth) depth--; else bad = 1; next }
            if (line == ENVIRON["DOCKIT_TEXT"]) {
                if (!any) any = NR
                if (!depth && !free) free = NR
            }
        }
        END { print (bad || depth) ? any + 0 : free + 0 }
    ' "$1"
}

# Section-merge strategy: replace content between DOCKIT-TEMPLATE markers
sync_section_merge() {
    _project_root="$1"
    _relpath="$2"
    _template_file="$DOCKIT_ROOT/$_relpath"
    _downstream_file="$_project_root/$_relpath"
    _state_file="$PROJECT_GIT_DIR/$DOCKIT_DIR_NAME/state.yml"
    _adoption_mode=$(sed -n 's/^mode://p' "$_preserved")

    if [ ! -f "$_template_file" ]; then
        report_entry "$_relpath" "ERROR" "template file not found"
        return
    fi

    if [ ! -f "$_downstream_file" ]; then
        if [ -n "$ONLY_SELECTORS" ] && ! path_is_selected_as_whole "$_relpath"; then
            report_entry "$_relpath" "ERROR" "cannot create a missing file from a section-only selector"
            return
        fi
        # No downstream file: copy entire template
        if [ "$MODE" = "apply" ]; then
            backup_file "$_project_root" "$_relpath"
            mkdir -p "$(dirname "$_downstream_file")"
            cp -p "$_template_file" "$_downstream_file"
        fi
        report_entry "$_relpath" "NEW" "will be created from template"

        _new_sids="$TMPDIR/new_file_sections.txt"
        grep '<!-- DOCKIT-TEMPLATE:START ' "$_template_file" 2>/dev/null | \
            sed 's/.*<!-- DOCKIT-TEMPLATE:START //' | sed 's/ -->.*//' > "$_new_sids" || true
        while IFS= read -r _sid; do
            _start_marker="<!-- DOCKIT-TEMPLATE:START $_sid -->"
            _end_marker="<!-- DOCKIT-TEMPLATE:END $_sid -->"
            _new_content="$TMPDIR/new_file_${_sid}.txt"
            awk -v start="$_start_marker" -v end="$_end_marker" '
                $0 == start { capture=1; next }
                $0 == end   { capture=0; next }
                capture { print }
            ' "$_template_file" > "$_new_content"
            _new_hash=$(hash_file "$_new_content")
            echo "$_relpath $_sid $_new_hash" >> "$TMPDIR/all_section_hashes.txt"
        done < "$_new_sids"
        return
    fi

    # Get section IDs from template
    _tmpl_sections="$TMPDIR/tmpl_sections.txt"
    grep '<!-- DOCKIT-TEMPLATE:START ' "$_template_file" 2>/dev/null | \
        sed 's/.*<!-- DOCKIT-TEMPLATE:START //' | sed 's/ -->.*//' > "$_tmpl_sections" || true

    if [ ! -s "$_tmpl_sections" ]; then
        report_entry "$_relpath" "SKIPPED" "no template markers found"
        return
    fi

    # Check for unknown IDs in downstream (not in template)
    _down_sections="$TMPDIR/down_sections.txt"
    grep '<!-- DOCKIT-TEMPLATE:START ' "$_downstream_file" 2>/dev/null | \
        sed 's/.*<!-- DOCKIT-TEMPLATE:START //' | sed 's/ -->.*//' > "$_down_sections" || true

    if [ -z "$ONLY_SELECTORS" ] || path_is_selected_as_whole "$_relpath"; then
        while IFS= read -r _dsid; do
            if ! grep -qx "$_dsid" "$_tmpl_sections"; then
                if is_section_excluded "$_project_root" "$_relpath" "$_dsid"; then
                    continue
                fi
                if [ "$_adoption_mode" = "full" ]; then
                    report_entry "$_relpath" "ERROR" "unknown section in downstream: $_dsid"
                    return
                else
                    warn "Unknown section in downstream $_relpath: $_dsid"
                fi
            fi
        done < "$_down_sections"
    fi

    # Process each template section
    _file_changed=false
    _working_file="$TMPDIR/section_merge_work.md"
    section_merge_view "$_downstream_file" "$_working_file"
    _working_eol=$SM_EOL
    _hashes_file="$TMPDIR/section_hashes.txt"
    : > "$_hashes_file"

    while IFS= read -r _sid; do
        if ! section_is_selected "$_relpath" "$_sid"; then
            continue
        fi

        # Check exclusion
        if is_section_excluded "$_project_root" "$_relpath" "$_sid"; then
            if [ -n "$ONLY_SELECTORS" ]; then
                report_entry "$_relpath:$_sid" "SKIPPED" "excluded by .dockit-config.yml"
            fi
            continue
        fi

        _start_marker="<!-- DOCKIT-TEMPLATE:START $_sid -->"
        _end_marker="<!-- DOCKIT-TEMPLATE:END $_sid -->"

        # Extract template section content/block once. Missing-section handling
        # for full adopters uses the full block, including markers, to onboard
        # newly-added template sections into older downstream files.
        _tmpl_content="$TMPDIR/tmpl_${_sid}.txt"
        awk -v start="$_start_marker" -v end="$_end_marker" '
            $0 == start { capture=1; next }
            $0 == end   { capture=0; next }
            capture { print }
        ' "$_template_file" > "$_tmpl_content"

        _tmpl_block="$TMPDIR/tmpl_block_${_sid}.txt"
        awk -v start="$_start_marker" -v end="$_end_marker" '
            $0 == start { capture=1 }
            capture { print }
            $0 == end { capture=0 }
        ' "$_template_file" > "$_tmpl_block"

        _tmpl_hash=$(hash_file "$_tmpl_content")

        # Check markers exist in downstream
        _start_count=$(grep -c "^$_start_marker$" "$_working_file" 2>/dev/null) || true
        _end_count=$(grep -c "^$_end_marker$" "$_working_file" 2>/dev/null) || true

        if [ "$_start_count" = "0" ] || [ "$_end_count" = "0" ]; then
            if [ "$_start_count" = "0" ] && [ "$_end_count" = "0" ] && [ "$_adoption_mode" = "full" ]; then
                _inserted="$TMPDIR/section_inserted_${_sid}.md"
                _footer_marker="<!-- DOCKIT-TEMPLATE:START footer -->"

                # A local section that already carries this heading outside any
                # managed section would be duplicated: report it, insert nothing.
                _own_heading=$(awk 'NR > 1 && NF { print; exit }' "$_tmpl_block")
                case "$_own_heading" in
                    '#'*)
                        _own=$(unmanaged_line "$_working_file" "$_own_heading")
                        if [ "$_own" != "0" ]; then
                            report_entry "$_relpath" "ERROR" "unmarked local section '$_own_heading' at line $_own collides with template section $_sid; merge or remove it, or exclude the section in .dockit-config.yml"
                            return
                        fi
                        ;;
                esac

                # Keep the template's position only when it is unambiguous: a
                # section that directly follows a Markdown heading is inserted
                # after that heading when anchor_line accepts it. Any doubt
                # keeps the footer placement and says why.
                _anchor=$(awk -v start="$_start_marker" '
                    $0 == start { print prev; exit }
                    NF { prev = $0 }
                ' "$_template_file")
                case "$_anchor" in '#'*) ;; *) _anchor="" ;; esac
                _anchor_line=0
                if [ -n "$_anchor" ]; then
                    _found=$(anchor_line "$_working_file" "$_anchor")
                    case "$_found" in
                        "0 "*) warn "Section $_sid in $_relpath: not placed under '$_anchor' because ${_found#0 }; using the footer placement instead" ;;
                        *) _anchor_line=$_found ;;
                    esac
                fi

                if [ "$_anchor_line" != "0" ]; then
                    awk -v at="$_anchor_line" -v bfile="$_tmpl_block" '
                        { print }
                        NR == at {
                            print ""
                            while ((getline l < bfile) > 0) print l
                            close(bfile)
                        }
                    ' "$_working_file" > "$_inserted"
                elif [ "$_sid" != "footer" ] && grep -q "^$_footer_marker$" "$_working_file" 2>/dev/null; then
                    _footer_line=$(awk -v marker="$_footer_marker" '$0 == marker { print NR; exit }' "$_working_file")
                    if ! insertion_context_safe "$_working_file" "$_footer_line"; then
                        report_entry "$_relpath" "ERROR" "cannot insert section $_sid: footer is inside an unclosed code fence, HTML comment or literal element; repair the source context first"
                        return
                    fi
                    awk -v marker="$_footer_marker" -v bfile="$_tmpl_block" '
                        $0 == marker && !inserted {
                            while ((getline l < bfile) > 0) print l
                            close(bfile)
                            print ""
                            inserted = 1
                        }
                        { print }
                    ' "$_working_file" > "$_inserted"
                else
                    if ! insertion_context_safe "$_working_file" 0; then
                        report_entry "$_relpath" "ERROR" "cannot append section $_sid: file ends inside an unclosed code fence, HTML comment or literal element; repair the source context first"
                        return
                    fi
                    {
                        cat "$_working_file"
                        printf '\n'
                        cat "$_tmpl_block"
                    } > "$_inserted"
                fi

                cp "$_inserted" "$_working_file"
                echo "$_relpath $_sid $_tmpl_hash" >> "$_hashes_file"
                _file_changed=true
                if [ -n "$ONLY_SELECTORS" ]; then
                    report_entry "$_relpath:$_sid" "UPDATED" "section inserted"
                fi
                continue
            fi

            if [ "$_adoption_mode" = "full" ]; then
                report_entry "$_relpath" "ERROR" "malformed markers for section: $_sid"
                return
            else
                if [ -n "$ONLY_SELECTORS" ]; then
                    report_entry "$_relpath:$_sid" "SKIPPED" "no markers (partial adopter)"
                else
                    warn "Missing markers for section $_sid in $_relpath (partial mode: skipping)"
                fi
                continue
            fi
        fi

        if [ "$_start_count" != "1" ] || [ "$_end_count" != "1" ]; then
            report_entry "$_relpath" "ERROR" "duplicate markers for section: $_sid"
            return
        fi

        # Extract content between markers from downstream
        _down_content="$TMPDIR/down_${_sid}.txt"
        awk -v start="$_start_marker" -v end="$_end_marker" '
            $0 == start { capture=1; next }
            $0 == end   { capture=0; next }
            capture { print }
        ' "$_working_file" > "$_down_content"

        # Compute hashes
        _down_hash=$(hash_file "$_down_content")

        # Record hash for state
        echo "$_relpath $_sid $_tmpl_hash" >> "$_hashes_file"

        # Already in sync?
        if [ "$_tmpl_hash" = "$_down_hash" ]; then
            if [ -n "$ONLY_SELECTORS" ]; then
                report_entry "$_relpath:$_sid" "SKIPPED" "section already current"
            fi
            continue
        fi

        # Conflict detection
        _stored_hash=$(read_section_hash "$_state_file" "$_relpath" "$_sid")

        if [ -n "$_stored_hash" ]; then
            # We have a baseline. Check if downstream was locally modified
            if [ "$_down_hash" != "$_stored_hash" ] && [ "$_down_hash" != "$_tmpl_hash" ]; then
                # Downstream changed AND template changed -> CONFLICT
                if ! $FORCE; then
                    HAS_CONFLICTS=true
                    report_entry "$_relpath:$_sid" "CONFLICT" "local and template both changed"
                    continue
                fi
                warn "Forcing update of conflicting section: $_sid in $_relpath"
            fi
        fi

        # Replace section content in working file
        _replaced="$TMPDIR/section_replaced.md"
        awk -v start="$_start_marker" -v end="$_end_marker" -v tfile="$_tmpl_content" '
            $0 == start { print; while ((getline l < tfile) > 0) print l; close(tfile); skip=1; next }
            $0 == end   { skip=0; print; next }
            !skip { print }
        ' "$_working_file" > "$_replaced"
        cp "$_replaced" "$_working_file"
        _file_changed=true
        if [ -n "$ONLY_SELECTORS" ]; then
            report_entry "$_relpath:$_sid" "UPDATED" "section merged"
        fi

    done < "$_tmpl_sections"

    # Apply changes if file was modified
    if $_file_changed; then
        if [ "$MODE" = "apply" ]; then
            backup_file "$_project_root" "$_relpath"
            if [ "$_working_eol" = "crlf" ]; then
                sed "s/\$/$(printf '\r')/" "$_working_file" > "$_downstream_file"
            else
                cp "$_working_file" "$_downstream_file"
            fi
        fi
        if [ -z "$ONLY_SELECTORS" ]; then
            report_entry "$_relpath" "UPDATED" "sections merged"
        fi
    else
        if [ -n "$ONLY_SELECTORS" ]; then
            : # selected sections reported individually
        elif [ "$COUNT_CONFLICT" -gt 0 ]; then
            : # conflicts already reported per-section
        else
            report_entry "$_relpath" "SKIPPED" "all sections up to date"
        fi
    fi

    # Save hashes for state writing
    if [ -s "$_hashes_file" ]; then
        cat "$_hashes_file" >> "$TMPDIR/all_section_hashes.txt"
    fi
}

# YAML-merge strategy for version-sync-manifest.yml
sync_yaml_merge() {
    _project_root="$1"
    _relpath="$2"
    _template_file="$DOCKIT_ROOT/$_relpath"
    _downstream_file="$_project_root/$_relpath"

    if [ ! -f "$_template_file" ]; then
        report_entry "$_relpath" "ERROR" "template file not found"
        return
    fi

    if [ ! -f "$_downstream_file" ]; then
        if [ "$MODE" = "apply" ]; then
            backup_file "$_project_root" "$_relpath"
            mkdir -p "$(dirname "$_downstream_file")"
            cp -p "$_template_file" "$_downstream_file"
        fi
        report_entry "$_relpath" "NEW" "will be created from template"
        return
    fi

    # Keep every owner entry and comment in place. Insert missing targets only.
    _merged="$TMPDIR/yaml_merged.yml"
    if ! awk '
        FNR == NR && /^ *- path:/ { wanted[$3] = $5; rows[++n] = $0; names[n] = $3; next }
        FNR == NR { next }
        /^targets:/ { headers++ }
        /^ *- path:/ {
            if ($3 in wanted && $5 != wanted[$3]) bad = 1
            present[$3] = 1
        }
        { line[++count] = $0 }
        END {
            if (bad || headers != 1) exit 1
            for (i = 1; i <= count; i++) {
                print line[i]
                if (line[i] ~ /^targets:/)
                    for (j = 1; j <= n; j++)
                        if (!(names[j] in present)) print rows[j]
            }
        }
    ' "$_template_file" "$_downstream_file" > "$_merged"; then
        report_entry "$_relpath" "ERROR" "check target markers, or keep the project manifest in .dockit-preserve"
        return
    fi

    # Compare result with current downstream
    _merged_hash=$(hash_file "$_merged")
    _down_hash=$(hash_file "$_downstream_file")

    if [ "$_merged_hash" = "$_down_hash" ]; then
        report_entry "$_relpath" "SKIPPED" "already up to date"
        return
    fi

    if [ "$MODE" = "apply" ]; then
        backup_file "$_project_root" "$_relpath"
        cp "$_merged" "$_downstream_file"
    fi
    report_entry "$_relpath" "UPDATED" "entries merged"
}

# ============================================================================
# Post-sync validation
# ============================================================================

validate_project() {
    _project_root="$1"
    _validation_phase=${2:-post-sync}

    # Gating: all 3 prerequisites must exist
    if [ ! -x "$_project_root/scripts/check-version-sync.sh" ]; then
        warn "Skipping $_validation_phase validation: scripts/check-version-sync.sh not found or not executable"
        return 0
    fi
    if [ ! -f "$_project_root/VERSION" ]; then
        warn "Skipping $_validation_phase validation: VERSION file not found"
        return 0
    fi
    if [ ! -f "$_project_root/docs/version-sync-manifest.yml" ]; then
        warn "Skipping $_validation_phase validation: docs/version-sync-manifest.yml not found"
        return 0
    fi

    _validation_output="$TMPDIR/validation_$(basename "$_project_root").txt"
    info "Running $_validation_phase validation..."
    if (cd "$_project_root" && ./scripts/check-version-sync.sh) >"$_validation_output" 2>&1; then
        if ! $JSON_OUTPUT; then
            cat "$_validation_output"
        fi
        info "$_validation_phase validation passed."
        return 0
    else
        warn "$_validation_phase validation FAILED."
        sed 's/^/  /' "$_validation_output" >&2
        return 1
    fi
}

# ============================================================================
# Git branch creation
# ============================================================================

create_git_branch() {
    _project_root="$1"
    if [ -n "$ONLY_SELECTORS" ]; then
        _branch_name="dockit-sync-$TEMPLATE_VERSION-selective"
    else
        _branch_name="dockit-sync-$TEMPLATE_VERSION"
    fi

    if (cd "$_project_root" && git rev-parse --verify "$_branch_name" >/dev/null 2>&1); then
        if [ -n "$ONLY_SELECTORS" ]; then
            _branch_name="dockit-sync-${TEMPLATE_VERSION}-selective-$(date +%Y%m%d%H%M%S)"
        else
            _branch_name="dockit-sync-${TEMPLATE_VERSION}-$(date +%Y%m%d%H%M%S)"
        fi
    fi

    info "Creating git branch: $_branch_name"
    (cd "$_project_root" && git checkout -b "$_branch_name")
}

# ============================================================================
# Project discovery
# ============================================================================

find_projects() {
    _src_root="$1"
    _projects_file="$2"
    : > "$_projects_file"

    for _d in "$_src_root"/*/; do
        if [ -f "$_d/.dockit-enabled" ] &&
           (cd "$_d" && git rev-parse --is-inside-work-tree 2>/dev/null | grep -qx true); then
            # Store realpath
            _rpath=$(cd "$_d" && pwd)
            echo "$_rpath" >> "$_projects_file"
        fi
    done
}

# ============================================================================
# Init state (bootstrap)
# ============================================================================

do_init_state() {
    _project_root="$1"
    _state_file="$PROJECT_GIT_DIR/$DOCKIT_DIR_NAME/state.yml"

    info "Initializing sync state for: $_project_root"

    _target_version="$TEMPLATE_VERSION"
    _target_ref="$TEMPLATE_REF"
    if $UNTRACKED_EXISTING_ADOPTION; then
        _target_version="pre-registration"
        _target_ref="untracked-existing-adoption"
    fi

    if [ -f "$_state_file" ]; then
        _existing_version=$(read_state_version "$_state_file")
        _existing_ref=$(read_state_ref "$_state_file")
        if { [ "$_existing_version" = "pre-registration" ] || \
             [ "$_target_version" = "pre-registration" ]; } \
           && { [ "$_existing_version" != "$_target_version" ] || \
                [ "$_existing_ref" != "$_target_ref" ]; }; then
            _identity_change="$_existing_version / $_existing_ref -> $_target_version / $_target_ref"
            if ! $FORCE; then
                warn "Refusing to replace sync identity $_identity_change; rerun with --force only after verifying provenance"
                return 1
            fi
            warn "Replacing sync identity $_identity_change because --force was supplied"
        fi
    fi

    # Compute section hashes for current state (if markers exist)
    _hashes_file="$TMPDIR/init_section_hashes.txt"
    : > "$_hashes_file"

    _entries_file="$TMPDIR/init_entries.txt"
    parse_manifest "$MANIFEST" "$_entries_file"

    while read -r _relpath _strategy; do
        if [ "$_strategy" = "section-merge" ]; then
            _downstream_file="$_project_root/$_relpath"
            _template_file="$DOCKIT_ROOT/$_relpath"

            if [ ! -f "$_downstream_file" ] || [ ! -f "$_template_file" ]; then
                continue
            fi

            _init_view="$TMPDIR/init_view.md"
            section_merge_view "$_downstream_file" "$_init_view" 2>/dev/null

            # Get section IDs from template
            _init_sids="$TMPDIR/init_sids.txt"
            grep '<!-- DOCKIT-TEMPLATE:START ' "$_template_file" 2>/dev/null | \
                sed 's/.*<!-- DOCKIT-TEMPLATE:START //' | sed 's/ -->.*//' > "$_init_sids" || true

            while IFS= read -r _sid; do
                _start_marker="<!-- DOCKIT-TEMPLATE:START $_sid -->"
                _end_marker="<!-- DOCKIT-TEMPLATE:END $_sid -->"

                # Check if downstream has these markers
                if grep -q "^$_start_marker$" "$_init_view" 2>/dev/null && \
                   grep -q "^$_end_marker$" "$_init_view" 2>/dev/null; then
                    _content="$TMPDIR/init_content_${_sid}.txt"
                    awk -v start="$_start_marker" -v end="$_end_marker" '
                        $0 == start { capture=1; next }
                        $0 == end   { capture=0; next }
                        capture { print }
                    ' "$_init_view" > "$_content"
                    _hash=$(hash_file "$_content")
                    echo "$_relpath $_sid $_hash" >> "$_hashes_file"
                fi
            done < "$_init_sids"
        fi
    done < "$_entries_file"

    # Write state (no files modified)
    write_state "$_project_root" "init-state" "$_hashes_file"
    info "State initialized. No project files were modified."
    if $UNTRACKED_EXISTING_ADOPTION; then
        info "Template identity recorded as pre-registration / untracked-existing-adoption."
    fi
    info "State written to: $_state_file"
}

# ============================================================================
# Main sync logic for one project
# ============================================================================

# sync_project returns 0 on success, 1 on failure.
# It never calls die() -- errors are reported and accumulated.
sync_project() {
    _project_root="$1"
    _project_name=$(basename "$_project_root")
    CURRENT_PROJECT="$_project_name"
    PROJECT_GIT_DIR=$(git -C "$_project_root" rev-parse --absolute-git-dir 2>/dev/null) || PROJECT_GIT_DIR=""
    _actual_root=$(git -C "$_project_root" rev-parse --show-toplevel 2>/dev/null) || _actual_root=""
    _requested_root=$(cd "$_project_root" 2>/dev/null && pwd -P) || _requested_root=""
    _state_file="$PROJECT_GIT_DIR/$DOCKIT_DIR_NAME/state.yml"
    _project_failed=false

    COUNT_UPDATED=0
    COUNT_NEW=0
    COUNT_SKIPPED=0
    COUNT_CONFLICT=0
    COUNT_ERROR=0
    HAS_CONFLICTS=false

    info ""
    info "=== Syncing: $_project_name ($MODE) ==="

    if [ -z "$PROJECT_GIT_DIR" ] || [ ! -d "$PROJECT_GIT_DIR" ] ||
       [ ! -e "$_requested_root/.git" ] ||
       [ -z "$_requested_root" ] || [ "$_actual_root" != "$_requested_root" ]; then
        report_entry "__project__" "ERROR" "not a git repository"
        return 1
    fi

    # Acquire lock
    if ! acquire_lock "$_project_root"; then
        report_entry "__project__" "ERROR" \
            "${LOCK_ERROR_DETAIL:-lock acquisition failed}"
        return 1
    fi

    # Handle --restore (before state check)
    if [ "$MODE" = "restore" ]; then
        if ! restore_backup "$_project_root" "$RESTORE_TS"; then
            report_entry "__project__" "ERROR" "backup not found: $RESTORE_TS"
            release_lock
            return 1
        fi
        release_lock
        return
    fi

    # Handle --init-state
    if [ "$MODE" = "init-state" ]; then
        if ! do_init_state "$_project_root"; then
            report_entry "__project__" "ERROR" "state initialization refused"
            release_lock
            return 1
        fi
        release_lock
        return
    fi

    # Require state (unless init-state)
    if [ ! -f "$_state_file" ]; then
        _common_git_dir=$(git -C "$_project_root" rev-parse --path-format=absolute --git-common-dir 2>/dev/null) || _common_git_dir=""
        if [ -n "$_common_git_dir" ] && [ "$_common_git_dir" != "$PROJECT_GIT_DIR" ]; then
            report_entry "__project__" "ERROR" "no per-worktree sync state; review custody, then use --init-state --untracked-existing-adoption if appropriate"
        else
            report_entry "__project__" "ERROR" "no sync state; run --init-state first"
        fi
        release_lock
        return 1
    fi

    # Parse manifest entries
    _entries_file="$TMPDIR/entries.txt"
    parse_manifest "$MANIFEST" "$_entries_file"

    # The central helper reads paths and policy only. Never source project config.
    _adoption_tool="$DOCKIT_ROOT/scripts/dockit-adoption.py"
    _preserved="$TMPDIR/preserved"
    set -- --project "$_project_root" --preflight --selectors "$ONLY_SELECTORS"
    if [ "$MODE" = "apply" ]; then set -- "$@" --applying; fi
    if ! python3 -I "$_adoption_tool" "$@" > "$_preserved"; then
        report_entry "__project__" "ERROR" "check project policy, paths, release record and central checkout"
        release_lock
        return 1
    fi

    while IFS= read -r _issue; do
        case "$_issue" in
            conflict:*)
                HAS_CONFLICTS=true
                report_entry "${_issue#conflict:}" "CONFLICT" "unknown local content. Review ownership, exclude_sections or .dockit-preserve before replacement"
                ;;
        esac
    done < "$_preserved"
    if $HAS_CONFLICTS; then
        print_summary
        release_lock
        return 1
    fi

    # Selective rollout should not be blamed for validation drift that already
    # existed. Classify and leave that adopter byte-identical.
    if [ -n "$ONLY_SELECTORS" ]; then
        if ! validate_project "$_project_root" "pre-sync"; then
            report_entry "__project__" "SKIPPED" "pre-existing validation failure"
            print_summary
            release_lock
            return 0
        fi
    fi

    # Create backup if applying
    if [ "$MODE" = "apply" ]; then
        create_backup_dir "$_project_root"
    fi

    # Create git branch if requested
    if $GIT_BRANCH && [ "$MODE" = "apply" ]; then
        if ! create_git_branch "$_project_root"; then
            report_entry "__project__" "ERROR" "failed to create sync branch"
            cleanup_backups "$_project_root"
            release_lock
            return 1
        fi
    fi

    # Initialize section hashes accumulator
    : > "$TMPDIR/all_section_hashes.txt"

    # Process each manifest entry
    while read -r _relpath _strategy; do
        if ! entry_is_selected "$_relpath"; then
            continue
        fi

        if grep -Fqx "$_relpath" "$_preserved"; then
            if [ -n "$ONLY_SELECTORS" ]; then
                report_entry "$_relpath" "ERROR" "project-owned path in .dockit-preserve"
            else
                report_entry "$_relpath" "SKIPPED" "project-owned path in .dockit-preserve"
            fi
            continue
        fi

        case "$_strategy" in
            skip)
                report_entry "$_relpath" "SKIPPED" "project-specific"
                ;;
            copy)
                sync_copy "$_project_root" "$_relpath"
                ;;
            section-merge)
                sync_section_merge "$_project_root" "$_relpath"
                ;;
            yaml-merge)
                sync_yaml_merge "$_project_root" "$_relpath"
                ;;
            *)
                report_entry "$_relpath" "ERROR" "unknown strategy: $_strategy"
                ;;
        esac
    done < "$_entries_file"

    # Check for unforced conflicts -> rollback
    if $HAS_CONFLICTS && ! $FORCE; then
        if [ "$MODE" = "apply" ] && [ -n "$BACKUP_DIR" ]; then
            warn "Conflicts detected without --force. Rolling back all changes."
            rollback "$_project_root" "$BACKUP_DIR"
            _project_failed=true
            report_entry "__project__" "ERROR" "rolled back: conflicts"
        else
            _project_failed=true
        fi
    fi

    # Rollback on errors in apply mode
    if [ "$COUNT_ERROR" -gt 0 ] && ! $_project_failed \
        && [ "$MODE" = "apply" ] && [ -n "$BACKUP_DIR" ]; then
        warn "Errors detected. Rolling back all changes."
        rollback "$_project_root" "$BACKUP_DIR"
        _project_failed=true
        report_entry "__project__" "ERROR" "rolled back: sync error"
    fi

    # Post-sync validation (only on apply, only if no errors/conflicts)
    if [ "$MODE" = "apply" ] && ! $_project_failed; then
        if ! validate_project "$_project_root" "post-sync"; then
            if [ -n "$BACKUP_DIR" ]; then
                warn "Validation failed. Rolling back all changes."
                rollback "$_project_root" "$BACKUP_DIR"
            fi
            _project_failed=true
            report_entry "__project__" "ERROR" "rolled back: post-sync validation failure"
        fi
    fi

    if [ "$MODE" = "dry-run" ] && ! $_project_failed && [ -z "$ONLY_SELECTORS" ]; then
        if [ ! -f "$_project_root/.dockit-version.json" ]; then
            report_entry ".dockit-version.json" "NEW" "verify the adopted release after applying"
        elif ! python3 -I "$_adoption_tool" --project "$_project_root" >/dev/null 2>&1; then
            report_entry ".dockit-version.json" "UPDATED" "verify managed content before updating the record"
        fi
    fi

    # A full marker-based adoption must survive a fresh clone. Never advance
    # a receipt for a selective update, a dry run or a failed transaction.
    if [ "$MODE" = "apply" ] && ! $_project_failed && [ -z "$ONLY_SELECTORS" ] &&
        [ -f "$_project_root/.dockit-enabled" ]; then
        _stamp=".dockit-version.json"
        if python3 -I "$_adoption_tool" --project "$_project_root" >/dev/null 2>&1; then
            report_entry "$_stamp" "SKIPPED" "already verified for this release"
        elif ! python3 -I "$_adoption_tool" --project "$_project_root" --emit > "$TMPDIR/release.json"; then
            _project_failed=true
        elif ! cmp -s "$TMPDIR/release.json" "$_project_root/$_stamp"; then
            backup_file "$_project_root" "$_stamp"
            if ! cp "$TMPDIR/release.json" "$_project_root/$_stamp"; then
                _project_failed=true
            else
                report_entry "$_stamp" "UPDATED" "verified adoption record"
            fi
        fi
        if $_project_failed; then
            rollback "$_project_root" "$BACKUP_DIR"
            report_entry "__project__" "ERROR" "rolled back: unverified full adoption"
        fi
    fi

    # Write state only on full success (no errors, no conflicts, no validation failure)
    if [ "$MODE" = "apply" ] && ! $_project_failed && [ -z "$ONLY_SELECTORS" ]; then
        _hashes_arg=""
        if [ -s "$TMPDIR/all_section_hashes.txt" ]; then
            _hashes_arg="$TMPDIR/all_section_hashes.txt"
        fi
        write_state "$_project_root" "apply" "$_hashes_arg"
    elif [ "$MODE" = "apply" ] && ! $_project_failed; then
        if [ -s "$TMPDIR/all_section_hashes.txt" ]; then
            _state_before="$TMPDIR/state_before_selective.yml"
            cp "$_state_file" "$_state_before"
            if ! write_state_selective "$_project_root" "$TMPDIR/all_section_hashes.txt"; then
                warn "Selective state merge failed. Rolling back all changes."
                cp "$_state_before" "$_state_file"
                if [ -n "$BACKUP_DIR" ]; then
                    rollback "$_project_root" "$BACKUP_DIR"
                fi
                _project_failed=true
                report_entry "__project__" "ERROR" "rolled back: selective state merge failure"
            fi
        fi
        if ! $_project_failed \
            && { [ "$COUNT_UPDATED" -gt 0 ] || [ "$COUNT_NEW" -gt 0 ]; }; then
            warn "Selective sync updated selected baselines but preserved template_version/template_ref; run a full sync before claiming the adopter is current."
        fi
    fi

    # Cleanup old backups
    if [ "$MODE" = "apply" ]; then
        cleanup_backups "$_project_root"
    fi

    # Print summary
    print_summary

    if [ "$MODE" = "apply" ] && ! $_project_failed \
        && { [ "$COUNT_UPDATED" -gt 0 ] || [ "$COUNT_NEW" -gt 0 ]; }; then
        warn "Sync applied successfully. Review, validate, commit and publish the resulting changes before declaring the task complete; report any actual publication blocker."
    fi

    # Release lock
    release_lock

    # Return failure if errors or unforced conflicts
    if $_project_failed || [ "$COUNT_ERROR" -gt 0 ]; then
        return 1
    fi
    return 0
}

# ============================================================================
# Argument parsing
# ============================================================================

parse_args() {
    while [ $# -gt 0 ]; do
        case "$1" in
            --dry-run)
                MODE="dry-run"
                ;;
            --apply)
                MODE="apply"
                ;;
            --init-state)
                MODE="init-state"
                ;;
            --untracked-existing-adoption)
                UNTRACKED_EXISTING_ADOPTION=true
                ;;
            --restore)
                MODE="restore"
                shift
                if [ -z "$1" ]; then
                    die "--restore requires a timestamp argument"
                fi
                RESTORE_TS="$1"
                ;;
            --project)
                shift
                if [ -z "$1" ]; then
                    die "--project requires a path argument"
                fi
                PROJECT_PATH="$1"
                ;;
            --all)
                SYNC_ALL=true
                ;;
            --src-root)
                shift
                if [ -z "$1" ]; then
                    die "--src-root requires a path argument"
                fi
                SRC_ROOT="$1"
                ;;
            --only)
                shift
                if [ -z "$1" ]; then
                    die "--only requires a selector argument"
                fi
                append_only_selector "$1"
                ;;
            --pinned-copy)
                [ "$#" -ge 3 ] && [ -n "$2" ] && [ -n "$3" ] ||
                    die "--pinned-copy requires FROM and TO commits"
                PIN_FROM=$2
                PIN_TO=$3
                shift 2
                ;;
            --force)
                FORCE=true
                ;;
            --git-branch)
                GIT_BRANCH=true
                ;;
            --json)
                JSON_OUTPUT=true
                ;;
            -h|--help)
                awk 'NR == 1 { next } /^# This script runs/ { exit } /^#/ { sub(/^# ?/, ""); print }' "$0"
                exit 0
                ;;
            *)
                die "Unknown option: $1"
                ;;
        esac
        shift
    done

    # Validate: must specify --project or --all
    if [ -z "$PROJECT_PATH" ] && ! $SYNC_ALL; then
        die "Must specify --project PATH or --all"
    fi

    if $UNTRACKED_EXISTING_ADOPTION; then
        if [ "$MODE" != "init-state" ]; then
            die "--untracked-existing-adoption requires --init-state"
        fi
        if [ -z "$PROJECT_PATH" ] || $SYNC_ALL; then
            die "--untracked-existing-adoption requires one --project, not --all"
        fi
    fi

    if [ -n "$PIN_FROM$PIN_TO" ]; then
        [ -n "$PROJECT_PATH" ] && ! $SYNC_ALL && ! $FORCE && ! $GIT_BRANCH && [ -n "$ONLY_SELECTORS" ] ||
            die "--pinned-copy requires one project and explicit --only paths without --force or --git-branch"
        for _pin in "$PIN_FROM" "$PIN_TO"; do
            printf '%s\n' "$_pin" | grep -Exq '[0-9a-f]{40}' ||
                die "--pinned-copy needs two full Git commits"
        done
    fi
}

verify_pinned_source() {
    [ -n "$PIN_TO" ] || return 0
    _pin_head=$(git -C "$DOCKIT_ROOT" rev-parse --verify HEAD) || die "Cannot read DocKit HEAD"
    [ "$_pin_head" = "$PIN_TO" ] &&
        git --no-replace-objects -C "$DOCKIT_ROOT" merge-base --is-ancestor "$PIN_TO" refs/remotes/origin/main &&
        git --no-replace-objects -C "$DOCKIT_ROOT" merge-base --is-ancestor "$PIN_FROM" "$PIN_TO" ||
        die "--pinned-copy needs the approved published DocKit checkout and its recorded baseline"
    _pin_status=$(git -C "$DOCKIT_ROOT" status --porcelain --untracked-files=no) || die "Cannot inspect DocKit checkout"
    [ -z "$_pin_status" ] || die "--pinned-copy requires clean DocKit source"
    while IFS= read -r _pin_path; do
        printf '%s\n' "$_pin_path" | grep -Exq 'scripts/[a-zA-Z0-9_-]+\.(py|sh)' &&
            grep -Fxq "$_pin_path copy" "$TMPDIR/selector_entries.txt" ||
            die "--pinned-copy needs whole copy-strategy helpers"
    done <<EOF
$ONLY_SELECTORS
EOF
}

# ============================================================================
# Main
# ============================================================================

main() {
    # Determine DOCKIT_ROOT
    DOCKIT_ROOT=$(cd "$(dirname "$0")/.." && pwd)

    # Validate we're in LLM-DocKit
    if [ ! -f "$DOCKIT_ROOT/VERSION" ]; then
        die "VERSION file not found. Are you running from LLM-DocKit root?"
    fi

    MANIFEST="$DOCKIT_ROOT/dockit-sync-manifest.yml"
    if [ ! -f "$MANIFEST" ]; then
        die "dockit-sync-manifest.yml not found at $DOCKIT_ROOT"
    fi

    # Create temp dir with cleanup trap
    TMPDIR=$(mktemp -d)
    trap 'rm -rf "$TMPDIR"; release_lock' EXIT INT TERM

    # Lint manifest (validates schema_version, tabs, entries, duplicates)
    lint_manifest "$MANIFEST"

    # Read template version and git ref
    TEMPLATE_VERSION=$(head -1 "$DOCKIT_ROOT/VERSION" | tr -d '[:space:]')
    TEMPLATE_REF=$(cd "$DOCKIT_ROOT" && git rev-parse --short HEAD 2>/dev/null || echo "unknown")

    # Detect hash command
    detect_hash_cmd

    # Parse arguments
    parse_args "$@"
    validate_only_selectors
    verify_pinned_source

    info "LLM-DocKit Sync v$SYNC_TOOL_VERSION"
    info "Template: v$TEMPLATE_VERSION ($TEMPLATE_REF)"
    info "Mode: $MODE"
    if [ -n "$ONLY_SELECTORS" ]; then
        info "Scope: selective"
        while IFS= read -r _selector; do
            info "  - $_selector"
        done <<EOF
$ONLY_SELECTORS
EOF
    fi
    info ""

    # Build project list
    if [ -n "$PROJECT_PATH" ]; then
        # Single project
        _abs_path=$(cd "$PROJECT_PATH" 2>/dev/null && pwd) || die "Project path not found: $PROJECT_PATH"
        if [ ! -f "$_abs_path/.dockit-enabled" ]; then
            die "Project does not have .dockit-enabled: $_abs_path"
        fi
        if ! sync_project "$_abs_path"; then
            GLOBAL_EXIT=1
        fi
    else
        # All projects (best-effort: continue on failure, report at end)
        _projects_file="$TMPDIR/projects.txt"
        find_projects "$SRC_ROOT" "$_projects_file"

        if [ ! -s "$_projects_file" ]; then
            die "No .dockit-enabled projects found in $SRC_ROOT"
        fi

        _project_count=$(wc -l < "$_projects_file" | tr -d '[:space:]')
        info "Found $_project_count project(s) with .dockit-enabled"

        _failed_projects=""
        while IFS= read -r _proj; do
            if ! sync_project "$_proj"; then
                GLOBAL_EXIT=1
                _failed_projects="$_failed_projects $(basename "$_proj")"
            fi
        done < "$_projects_file"

        if [ -n "$_failed_projects" ]; then
            echo "" >&2
            echo "FAILED projects:$_failed_projects" >&2
        fi
    fi

    if $JSON_OUTPUT; then
        print_json_report
    fi

    exit "$GLOBAL_EXIT"
}

main "$@"
