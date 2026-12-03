#!/bin/sh
# LLM-DocKit managed pre-push hook v1
# Dispatch a proposed default-branch commit to its committed project gate.

set -eu

PROJECT_ROOT=$(git rev-parse --show-toplevel 2>/dev/null) || {
    echo "ERROR: pre-push outside a Git worktree" >&2
    exit 1
}
cd "$PROJECT_ROOT"

GATE=scripts/project-pre-push-gate.sh
REQUIRED=docs/llm/PROJECT_PRE_PUSH_GATE_REQUIRED
REF_LINES=$(cat)
[ -n "$REF_LINES" ] || exit 0

while read -r local_ref local_oid remote_ref remote_oid extra; do
    if [ -z "$local_ref" ] || [ -z "$local_oid" ] ||
       [ -z "$remote_ref" ] || [ -z "$remote_oid" ] || [ -n "$extra" ]; then
        echo "ERROR: malformed Git pre-push ref line" >&2
        exit 1
    fi
done <<EOF
$REF_LINES
EOF

MAIN_LINES=$(printf '%s\n' "$REF_LINES" |
    awk '$3 == "refs/heads/main" || $3 == "refs/heads/master"')
[ -n "$MAIN_LINES" ] || exit 0

if git config --local --get dockit.prePushRequired >/dev/null 2>&1; then
    CONFIG_REQUIRED=$(git config --local --bool --get dockit.prePushRequired 2>/dev/null) || {
        echo "ERROR: invalid dockit.prePushRequired configuration" >&2
        exit 1
    }
else
    STATUS=$?
    [ "$STATUS" -eq 1 ] || {
        echo "ERROR: cannot read local pre-push configuration" >&2
        exit 1
    }
    CONFIG_REQUIRED=false
fi

if [ "$CONFIG_REQUIRED" = true ]; then
    GATE_PIN=$(git config --local --get dockit.prePushGateBlob 2>/dev/null) || {
        echo "ERROR: required project gate has no installed blob pin" >&2
        exit 1
    }
    case "$GATE_PIN" in
        ""|*[!0-9a-f]*)
            echo "ERROR: required project gate has an invalid blob pin" >&2
            exit 1 ;;
    esac
    [ "${#GATE_PIN}" -eq 40 ] || {
        echo "ERROR: required project gate has an invalid blob pin" >&2
        exit 1
    }
else
    GATE_PIN=
fi

CR=$(printf '\r')
while read -r local_ref local_oid remote_ref remote_oid; do
    case "$local_oid" in
        *[!0]*) ;;
        *) echo "ERROR: refusing deletion of $remote_ref" >&2; exit 1 ;;
    esac
    if [ "$(git cat-file -t "$local_oid" 2>/dev/null || true)" != commit ]; then
        echo "ERROR: proposed source is not a local commit: $local_oid" >&2
        exit 1
    fi
    if [ "$(git rev-parse --verify "$local_ref^{commit}" 2>/dev/null || true)" != "$local_oid" ]; then
        echo "ERROR: Git local ref does not resolve to proposed OID" >&2
        exit 1
    fi

    REQUIRED_FOR_REF=$CONFIG_REQUIRED
    case "$remote_oid" in
        *[!0]*)
            if [ "$(git cat-file -t "$remote_oid" 2>/dev/null || true)" != commit ]; then
                echo "ERROR: remote OID is not local; fetch before pushing: $remote_oid" >&2
                exit 1
            fi
            if git cat-file -e "$remote_oid:$REQUIRED" 2>/dev/null ||
               git cat-file -e "$remote_oid:$GATE" 2>/dev/null; then
                REQUIRED_FOR_REF=true
            fi
            ;;
    esac
    if git cat-file -e "$local_oid:$REQUIRED" 2>/dev/null ||
       git cat-file -e "$local_oid:$GATE" 2>/dev/null; then
        REQUIRED_FOR_REF=true
    fi
    [ "$REQUIRED_FOR_REF" = true ] || continue

    MODE=$(git ls-tree "$local_oid" -- "$GATE" | awk 'NR == 1 {print $1}')
    case "$MODE" in
        100644|100755) ;;
        *) echo "ERROR: required project gate is not a regular Git blob" >&2; exit 1 ;;
    esac
    if [ -L "$GATE" ]; then
        echo "ERROR: project gate must not be a symlink" >&2
        exit 1
    fi
    GATE_BLOB=$(git rev-parse --verify "$local_oid:$GATE")
    if [ -n "$GATE_PIN" ] && [ "$GATE_BLOB" != "$GATE_PIN" ]; then
        echo "ERROR: project gate differs from installed reviewed blob pin" >&2
        exit 1
    fi
    GATE_SIZE=$(git cat-file -s "$GATE_BLOB")
    if [ "$GATE_SIZE" -lt 1 ] || [ "$GATE_SIZE" -gt 16384 ]; then
        echo "ERROR: project gate must be 1..16384 bytes" >&2
        exit 1
    fi
    if [ "$(git rev-parse HEAD)" != "$local_oid" ]; then
        echo "ERROR: proposed source is not this checkout's HEAD" >&2
        exit 1
    fi
    DIRTY=$(git status --porcelain --untracked-files=normal --ignore-submodules=none 2>/dev/null) || {
        echo "ERROR: cannot inspect project checkout status" >&2
        exit 1
    }
    if [ -n "$DIRTY" ]; then
        echo "ERROR: project checkout is dirty or has untracked files" >&2
        exit 1
    fi
    GATE_CODE=$(git cat-file blob "$GATE_BLOB") || exit 1
    case "$GATE_CODE" in
        *"$CR"*) echo "ERROR: committed project gate contains CR bytes" >&2; exit 1 ;;
    esac

    # Execute the proposed Git blob, not mutable checkout bytes. Give each
    # default-branch ref its own bounded invocation and exact Git tuple.
    printf '%s %s %s %s\n' "$local_ref" "$local_oid" "$remote_ref" "$remote_oid" |
        sh -c -- "$GATE_CODE" "$GATE" "$@" || exit 1
done <<EOF
$MAIN_LINES
EOF
