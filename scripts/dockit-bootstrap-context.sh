#!/bin/sh
# dockit-bootstrap-context.sh -- Inject mandatory onboarding context at session start.
#
# Portable POSIX sh. Zero external dependencies.
# Designed as the SessionStart-side enforcement counterpart of
# dockit-validate-session.sh (which guards the Stop side).
#
# Failure mode addressed (DF-033):
#   Repo-level docs (LLM_START_HERE.md, CLAUDE.md, etc.) declare a mandatory
#   reading order, but compliance depends on LLM discipline alone. Empirical
#   observation: agents skip onboarding under narrow scopes ("audit X only"),
#   produce work on partial context, and only catch up when the operator
#   notices the gap. This script makes the reading order arrive at session
#   start as injected context (Claude Code SessionStart hook
#   `additionalContext`, or plain text for any other LLM).
#
# Output modes:
#   --json    Emit Claude Code SessionStart hook JSON
#             ({"hookSpecificOutput":{"hookEventName":"SessionStart",
#               "additionalContext":"..."}}). Default.
#   --human   Emit plain text suitable for the operator to paste into a
#             non-Claude LLM session (Codex CLI, Cursor, web ChatGPT, etc.).
#   --quiet   Emit nothing if the project lacks LLM_START_HERE.md (graceful
#             for repos that have not adopted LLM-DocKit). Default behaviour
#             of --json mode is silent on missing inputs anyway.
#
# Project root resolution:
#   --project PATH  Explicit override.
#   Otherwise: git rev-parse --show-toplevel, falling back to script-relative.
#
# Exit codes:
#   0  output produced (or silently empty by design)
#   2  script error (bad arguments)
#
# Size budget:
#   Claude Code's SessionStart additionalContext caps around 10,000 chars.
#   This script emits a compact instruction that POINTS the LLM at
#   the docs to read; it does NOT concatenate the docs themselves. The
#   operator's heuristic (code/hook > prose) makes the point of the hook
#   "force the instruction to be visible", not "ship the content".

set -e

# -- Defaults --------------------------------------------------------------

PROJECT_ROOT=""
OUTPUT_MODE="json"
QUIET=false

# -- Parse arguments -------------------------------------------------------

while [ $# -gt 0 ]; do
    case "$1" in
        --json)   OUTPUT_MODE="json"; shift ;;
        --human)  OUTPUT_MODE="human"; shift ;;
        --quiet)  QUIET=true; shift ;;
        --project)
            if [ -z "$2" ]; then
                echo "ERROR: --project requires a path" >&2
                exit 2
            fi
            PROJECT_ROOT="$2"
            shift 2
            ;;
        --help|-h)
            cat <<EOF
Usage: $0 [--json|--human] [--quiet] [--project PATH]

Emits the project's mandatory onboarding instructions as Claude Code
SessionStart additionalContext (--json, default) or plain text (--human).

Reads LLM_START_HERE.md to extract the recommended reading order.
Adds docs/llm/HANDOFF.md as always-mandatory current-state pointer.

Exit 0 on success (including silently empty if no LLM_START_HERE.md).
Exit 2 on bad arguments.
EOF
            exit 0
            ;;
        *)
            echo "ERROR: unknown argument: $1" >&2
            exit 2
            ;;
    esac
done

# -- Resolve project root --------------------------------------------------

if [ -z "$PROJECT_ROOT" ]; then
    PROJECT_ROOT=$(git rev-parse --show-toplevel 2>/dev/null || true)
    if [ -z "$PROJECT_ROOT" ]; then
        SCRIPT_DIR=$(cd "$(dirname "$0")" && pwd)
        PROJECT_ROOT=$(cd "$SCRIPT_DIR/.." && pwd)
    fi
fi

START_HERE="$PROJECT_ROOT/LLM_START_HERE.md"
HANDOFF="$PROJECT_ROOT/docs/llm/HANDOFF.md"
CONFIG_FILE="$PROJECT_ROOT/.dockit-config.yml"

# -- Graceful exit if onboarding not present -------------------------------

if [ ! -f "$START_HERE" ]; then
    # Repo does not adopt LLM-DocKit conventions; emit nothing so the hook
    # is a no-op and never breaks sessions in unrelated projects.
    exit 0
fi

# -- Trace Protocol config -------------------------------------------------
#
# Chat-side Trace is default-on because the operator's normal workflow uses
# parallel LLM windows. Projects that do not want the ceremony can set:
#
#   trace_protocol:
#     enabled: false
#     local_timezone: Europe/Madrid
#
# The durable validator half still requires explicit trace_protocol.enabled:
# true plus trace_protocol.since in .dockit-config.yml, so existing adopters do
# not get a hard validation failure merely from syncing the onboarding text.

read_trace_value() {
    _key="$1"
    [ -f "$CONFIG_FILE" ] || return
    _in=false
    while IFS= read -r _line || [ -n "$_line" ]; do
        case "$_line" in ""|\#*) continue ;; esac
        _s=$(echo "$_line" | sed 's/^ *//')
        _i=$(( ${#_line} - ${#_s} ))
        if [ "$_i" -eq 0 ]; then
            [ "$_s" = "trace_protocol:" ] && _in=true || _in=false
            continue
        fi
        if [ "$_in" = true ] && [ "$_i" -eq 2 ]; then
            case "$_s" in
                "$_key":*)
                    echo "$_s" | sed "s/^$_key: *//; s/^\"//; s/\"$//"
                    return
                    ;;
            esac
        fi
    done < "$CONFIG_FILE"
}

trace_chat_enabled() {
    _enabled=$(read_trace_value enabled || true)
    case "$_enabled" in
        false|no|0) return 1 ;;
        *) return 0 ;;
    esac
}

# Single-quote a value for display in a copy-pasteable shell command.
sh_quote() {
    printf "'%s'" "$(printf '%s' "$1" | sed "s/'/'\\\\''/g")"
}

trace_local_timezone() {
    _timezone=$(read_trace_value local_timezone || true)
    if [ -n "$_timezone" ]; then
        echo "$_timezone"
    else
        echo "Europe/Madrid"
    fi
}

# -- Extract recommended reading order from LLM_START_HERE.md --------------
#
# The template format (LLM-DocKit 4.x) declares it as:
#
#   Recommended reading order:
#   1. This file (rules, workflows, and current expectations)
#   2. docs/PROJECT_CONTEXT.md (vision, architecture, current state)
#   ...
#
# We extract the numbered list following the "Recommended reading order:"
# header. Blank lines BEFORE the first numbered item are skipped (some
# customised templates put a blank line between the header and the list);
# the first blank line AFTER capture has started terminates the list.

READING_ORDER=$(awk '
    /^[Rr]ecommended reading order:/   { capture = 1; next }
    capture && started && /^[[:space:]]*$/ { exit }
    capture && /^[[:space:]]*[0-9]+\./ { started = 1; print }
' "$START_HERE")

# If the section is missing or unrecognisable, fall back to a generic
# "read LLM_START_HERE.md and HANDOFF.md" instruction.

if [ -z "$READING_ORDER" ]; then
    READING_ORDER="  1. LLM_START_HERE.md (this project's mandatory onboarding)
  2. docs/llm/HANDOFF.md (current session focus and pending work)"
fi

# -- Build the message -----------------------------------------------------
#
# Tone is calibrated:
#  - Direct ("MUST"), not advisory.
#  - Names the failure mode it prevents (DF-033) so the LLM understands the
#    rule has empirical motivation, not just maintainer preference.
#  - Provides a small protocol the LLM can follow without ambiguity:
#    state "Onboarding loaded" or "Onboarding skipped: <reason>" before
#    proceeding. The string is short enough to be observable in transcripts.
#  - Allows trivial requests to skip onboarding so the gate does not become
#    ceremony for one-line edits.

MESSAGE=$(cat <<'EOF'
SESSION-START ONBOARDING (LLM-DocKit enforcement, DF-033)

This project declares a mandatory reading order in LLM_START_HERE.md.
Empirical observation (LLM-DocKit DF-033): passive instructions in repo
docs are skipped when the LLM is given a narrow scope ("audit X", "fix
Y"), producing work on partial context. This SessionStart hook forces
the instruction to be visible at the start of every session.

Before answering substantive questions about this project (architecture,
ecosystem, design, audit, refactor, planning), you MUST read:

EOF
)

MESSAGE="$MESSAGE
$READING_ORDER

  + docs/llm/HANDOFF.md (always — current session focus, do-not-touch zones)

Before continuing:
  - Check the approved published DocKit release and the managed files in this project.
    For a verified newer version ask once whether to update or keep working with
    the current one. Respect prior authorization or deferral. No automatic sync.
    Offline or unattended, report uncertainty and continue independent work.
  - Resume from a verified Git snapshot with scripts/dockit-resume.py --full TOPIC
    or the owner reader. See docs/RESUMING_WORK.md when available. Resolve later
    evidence, holds and failed attempts yourself. Never ask for a chat recap.

Protocol:
  - First substantive reply must begin with one of:
      'Onboarding loaded.'           after reading the listed files, or
      'Onboarding skipped: <reason>' for trivial edits / syntax questions
        that do not depend on architectural context.
  - 'Onboarding skipped' without a reason is not acceptable.
  - This reading order is mandatory once at session start, not on every turn.
  - If you already loaded it in this same conversation and no relevant
    onboarding file changed, do not re-read the full list on later turns.
  - On later turns, follow the stale-read re-verification rule: re-check the
    current clock before writing Trace, git status, current HEAD, and files
    directly relevant to the new request.
  - If the user's request later widens scope or repo state/doc changes make the
    prior onboarding stale, read the onboarding then and switch to
    'Onboarding loaded (mid-session).'

This message is emitted by scripts/dockit-bootstrap-context.sh. To change
the reading order, edit LLM_START_HERE.md (the script reads it dynamically)."

# -- Append project root for absolute-path clarity -------------------------

MESSAGE="$MESSAGE

Project root: $PROJECT_ROOT"

if trace_chat_enabled; then
    MESSAGE="$MESSAGE

Trace Protocol:
  - Every substantive assistant turn in a DocKit-governed session must begin
    with a compact Trace header. This includes execution, audit, design
    opinions, recommendations, brainstorming, clarifying questions, status
    reports, and go/no-go calls.
  - A turn is substantive if the operator might need to find it when returning
    to a multi-window workflow: it contains a decision, opinion,
    recommendation, status, audit, action, or clarifying question.
    Non-substantive turns such as a pure acknowledgement under 50 characters do
    not require Trace, but emitting Trace is always safe.
      Trace
      Role: executor|auditor|advisor
      Sent: YYYY-MM-DD HH:MM:SS <local-tz> (HH:MM:SS UTC)
      Subject: current task, question, recommendation, or commit hash/title being implemented/audited
      Resulting state: HEAD=<hash|unchanged (hash)>; version=<version|none>; gate=<opened|cleared|blocked|superseded|next-slice>; <short note>
      Repo state: local branch vs origin and worktree status verified now
      Validation: checks run and result
      Next gate: who/what should act next
  - Sent order and precision are mandatory: local time first, UTC second in
    parentheses, seconds included on both sides. Verify it before writing; do
    not infer it. Local timezone for this project: $(trace_local_timezone). If
    the clock cannot be verified, write
    'Sent: unverified client time YYYY-MM-DD HH:MM:SS <claimed-tz>'.
  - The Trace header is only the orientation header. After it, write normal
    prose that explains what happened, why it matters, and any remaining risk.
  - When reading an older Trace block, re-check git status, git log -1, and the
    current clock before acting on its Repo state.
  - If this project has trace_protocol.enabled: true, durable HANDOFF/HISTORY
    trace fields are enforced by scripts/dockit-validate-session.sh."
    # Prefer the collector shipped beside this script (the central LLM-DocKit
    # copy when invoked by a global hook). It observes clock/Git itself and
    # chooses the format: Cobalto HTML only when the client supplies
    # ORCA_CHAT_SCRATCH_DIR (Orca), the plain text header everywhere else.
    TRACE_COLLECTOR="$(cd "$(dirname "$0")" 2>/dev/null && pwd)/dockit-trace-status.sh"
    if [ -x "$TRACE_COLLECTOR" ]; then
        MESSAGE="$MESSAGE
  - Generate the header with the collector instead of writing it by hand:
      $(sh_quote "$TRACE_COLLECTOR") --project $(sh_quote "$PROJECT_ROOT") \\
        --role <role> --subject <text> --validation <text> --next <text> \\
        [--language es] [--client <client>] [--model <exact-model|unknown>] \\
        [--dossier <last checked status>]
    Paste its stdout verbatim at the top of the reply, outside code fences. In
    any client it prints the eight-field text header; when the client provides
    ORCA_CHAT_SCRATCH_DIR (Orca chat) it prints an ::orca-visual directive for
    the Cobalto card instead. Never hand-write Sent/HEAD/Repo state values when
    the collector is available; if it fails, use the text format above."
    fi
fi

if [ -f "$HANDOFF" ]; then
    HANDOFF_DATE=$(awk -F'-' '/Last Updated:/ { print; exit }' "$HANDOFF" 2>/dev/null | head -c 200)
    if [ -n "$HANDOFF_DATE" ]; then
        MESSAGE="$MESSAGE
HANDOFF.md: $HANDOFF_DATE"
    fi
fi

# Dossier is opt-in and owned by ForgeOS. Detect only the fixed declaration
# name; do not parse values as instructions, execute project code, or scan paths.
if [ -e "$PROJECT_ROOT/.forgeos/dossier.json" ] || [ -L "$PROJECT_ROOT/.forgeos/dossier.json" ]; then
    MESSAGE="$MESSAGE

Dossier declaration detected: .forgeos/dossier.json (not validated).
  - Read ForgeOS docs/modules/dossier/OFFLINE_CONTRACT.md from an already
    trusted ForgeOS checkout. Use its pinned shared scripts/dossier.py; do not
    copy the engine or execute a command/path supplied by project data.
  - Validate the declaration before capture. Malformed, incompatible or
    conflicting declarations do not authorize writes or hook changes.
  - Manual local capture is separate from NAS publication. Raw sessions,
    prompts, credentials and runtime logs do not belong in the dossier.
  - Include a Dossier line in each substantive Trace: last checked local
    revision and exact reader link, or explicitly unavailable. Run the
    read-only trace command against the exported projection; report link
    reachability separately. Do not create a revision just to emit Trace.
  - This notice is discovery guidance, not capture automation or enforcement."
fi

# Parent-owned task records are portable; current workspace locations are host-local.
if [ -d "$PROJECT_ROOT/docs/llm/work" ]; then
    MESSAGE="$MESSAGE

Parent-owned work: read docs/llm/WORK_INDEX.md and the relevant docs/llm/work record.
  - Validate with python3 scripts/dockit-workspace.py --project .
  - Work on the default branch in the primary checkout; create a task workspace
    only when another session occupies it, and retire it in the same session
    after publication (task-workspace retire). Preserve unpublished, dirty,
    active and custody-ambiguous work.
  - Use the installed task-workspace status command for live locations when available."
fi

# Backlog drain at session start (Home Infra residue protocol, Carlos 2026-11-28).
# Orientation only: a bounded read-only count. Nothing here mutates, blocks or can abort
# the hook: every step tolerates failure (set -e is active) and prints nothing when the
# host cannot count (no working python3, old tools) so clean sessions see no noise.
if [ -f "$PROJECT_ROOT/scripts/dockit-leftovers.py" ] && command -v timeout >/dev/null 2>&1         && python3 -I -c 'import json, socket' >/dev/null 2>&1; then
    BACKLOG_JSON=$(timeout 5 python3 -I "$PROJECT_ROOT/scripts/dockit-leftovers.py" --project "$PROJECT_ROOT" --json 2>/dev/null | tail -n 1) || BACKLOG_JSON=""
    BACKLOG_TEXT=$(printf '%s' "$BACKLOG_JSON" | python3 -I -c '
import json, socket, sys
raw = sys.stdin.read().strip()
if not raw:
    print("UNKNOWN"); sys.exit()
try:
    d = json.loads(raw)
except ValueError:
    sys.exit()  # unexpected output: say nothing rather than guess
lines = []
if d.get("git_coverage") == "complete":
    w, lb, ob = d.get("worktrees", 0), d.get("local_branches", 0), d.get("origin_branches", 0)
    if w or lb or ob:
        lines.append("%d worktrees, %d local and %d origin merged branches: before other work run task-workspace drain --project . --dry-run, review it, then the same command with --plan DIGEST (at most 5 checkouts, about 30 s); retire-branches removes merged branches" % (w, lb, ob))
if d.get("closed_unretired"):
    lines.append("%d closed workspace(s) not retired: task-workspace retire --project . --task ID" % d["closed_unretired"])
if d.get("legacy_closed"):
    lines.append("%d legacy closed record(s): retired when drain removes their checkout (or retire --gone with a receipt)" % d["legacy_closed"])
if d.get("current_checkout_closed"):
    lines.append("this checkout is a closed task workspace: finish here, then retire it from the primary checkout after the session ends")
if d.get("residue_files"):
    lines.append("%d backup/temporary file(s) in the tree: see scripts/dockit-validate-session.sh --check workspace-leftovers" % d["residue_files"])
if lines:
    print("%s@%s" % (d.get("project", "?"), socket.gethostname()))
    for line in lines:
        print("  - " + line)
' 2>/dev/null) || BACKLOG_TEXT=""
    if [ "$BACKLOG_TEXT" = "UNKNOWN" ]; then
        MESSAGE="$MESSAGE

BACKLOG count did not finish in 5 s; run python3 scripts/dockit-leftovers.py --project . --json
when convenient and drain what it reports (task-workspace drain, bounded)."
    elif [ -n "$BACKLOG_TEXT" ]; then
        MESSAGE="$MESSAGE

BACKLOG $BACKLOG_TEXT
  Never blocks; report what was retired and what remains. Where task-workspace is
  not installed (Windows, other hosts) report the counts only. Unpublished, dirty,
  active or custody-ambiguous checkouts are never touched."
    fi
fi

# A trusted host-owned policy can also diagnose adoption of an existing checkout.
# Its outcome is orientation, not runtime permission or a reason to stop legacy
# services. Only the fixed host path is executed; never a path from project data.
INTAKE_POLICY="${XDG_CONFIG_HOME:-$HOME/.config}/llm-dockit/init-policy"
if [ -e "$INTAKE_POLICY" ] || [ -L "$INTAKE_POLICY" ]; then
    INTAKE_STATUS=1
    if [ -f "$INTAKE_POLICY" ] && [ -x "$INTAKE_POLICY" ]; then
        INTAKE_RESULT=$("$INTAKE_POLICY" --check-existing --target-dir "$PROJECT_ROOT" 2>&1) && INTAKE_STATUS=0 || INTAKE_STATUS=$?
    else
        INTAKE_RESULT="Configured host intake policy is unavailable."
    fi
    MESSAGE="$MESSAGE

Host intake diagnosis (exit $INTAKE_STATUS): $INTAKE_RESULT
Resolve missing adoption through the host owner's protocol before new runtime
work. Legacy unresolved adoption is not authority to stop existing services or
discard source work. This diagnosis is not runtime or consumer acceptance."
fi

# A session opened in an old or edited checkout must not silently treat its
# local HANDOFF as current. This uses only cached Git refs: fetching is the
# agent's explicit next step, never a side effect of SessionStart.
CHECKOUT_READY=0
if command -v timeout >/dev/null 2>&1; then
    CHECKOUT_STATUS=$(timeout 2 git --no-optional-locks -C "$PROJECT_ROOT" status --porcelain=v2 --branch --untracked-files=no 2>/dev/null) && CHECKOUT_READY=1 || CHECKOUT_READY=0
fi
if [ "$CHECKOUT_READY" -eq 1 ]; then
    CHECKOUT_UPSTREAM="unconfigured-upstream"
    CHECKOUT_BRANCH="unknown"
    CHECKOUT_BEHIND="unknown"
    CHECKOUT_AHEAD="unknown"
    CHECKOUT_TRACKED="unchanged"
    while IFS= read -r CHECKOUT_LINE; do
        case "$CHECKOUT_LINE" in
            '# branch.head '*) CHECKOUT_BRANCH=${CHECKOUT_LINE#\# branch.head } ;;
            '# branch.upstream '*) CHECKOUT_UPSTREAM=${CHECKOUT_LINE#\# branch.upstream } ;;
            '# branch.ab '*)
                set -- ${CHECKOUT_LINE#\# branch.ab }
                CHECKOUT_AHEAD=${1#+}
                CHECKOUT_BEHIND=${2#-}
                ;;
            '1 '*|'2 '*|'u '*) CHECKOUT_TRACKED="modified" ;;
        esac
    done <<EOF
$CHECKOUT_STATUS
EOF
    case "$CHECKOUT_BEHIND:$CHECKOUT_AHEAD" in
        *[!0-9:]*|:*|*:|*:*:*) CHECKOUT_BEHIND="unknown"; CHECKOUT_AHEAD="unknown" ;;
    esac
    if [ "$CHECKOUT_TRACKED" != "unchanged" ] ||
       { [ "$CHECKOUT_BEHIND" != "unknown" ] && [ "$CHECKOUT_BEHIND" -gt 0 ]; } ||
       { [ "$CHECKOUT_AHEAD" != "unknown" ] && [ "$CHECKOUT_AHEAD" -gt 0 ]; } ||
       [ "$CHECKOUT_BRANCH" = "(detached)" ] ||
       [ "$CHECKOUT_UPSTREAM" = "unconfigured-upstream" ]; then
        MESSAGE="$MESSAGE

CHECKOUT STATE (cached refs, no fetch): branch $CHECKOUT_BRANCH; $CHECKOUT_BEHIND behind and $CHECKOUT_AHEAD ahead of $CHECKOUT_UPSTREAM; tracked files $CHECKOUT_TRACKED.
Fetch before a current-state answer and read the published branch. Preserve
local changes. A clean task workspace does not resolve an old or modified
primary checkout: record its owner, finite review date and recovery route."
    fi
else
    MESSAGE="$MESSAGE

CHECKOUT STATE unavailable or over 2 s: inspect Git and fetch before using local documents as current truth."
fi

# -- Emit ------------------------------------------------------------------

case "$OUTPUT_MODE" in
    human)
        printf '%s\n' "$MESSAGE"
        ;;
    json)
        # JSON-escape the message: backslashes, double quotes, then newlines.
        # awk is POSIX and handles this safely without shell quoting hazards.
        ESCAPED=$(printf '%s' "$MESSAGE" | awk '
            BEGIN { ORS = "" }
            {
                gsub(/\\/, "\\\\")
                gsub(/"/, "\\\"")
                gsub(/\t/, "\\t")
                if (NR > 1) printf "\\n"
                printf "%s", $0
            }
        ')
        printf '{"hookSpecificOutput":{"hookEventName":"SessionStart","additionalContext":"%s"}}\n' "$ESCAPED"
        ;;
esac

exit 0
