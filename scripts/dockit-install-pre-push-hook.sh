#!/bin/sh
# Install or check the LLM-DocKit Git pre-push hook in one worktree.

set -eu

SCRIPT_DIR=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
SOURCE=$SCRIPT_DIR/pre-push-hook.sh
PROJECT=.
CHECK=0
REQUIRE_GATE=0
GATE=scripts/project-pre-push-gate.sh

usage() {
    echo "Usage: $0 [--project PATH] [--check] [--require-gate]" >&2
}

while [ "$#" -gt 0 ]; do
    case "$1" in
        --project) PROJECT=${2:?--project requires a path}; shift 2 ;;
        --check) CHECK=1; shift ;;
        --require-gate) REQUIRE_GATE=1; shift ;;
        -h|--help) usage; exit 0 ;;
        *) usage; exit 2 ;;
    esac
done

PROJECT=$(CDPATH= cd -- "$PROJECT" && pwd)
PROJECT=$(git -C "$PROJECT" rev-parse --show-toplevel 2>/dev/null) || {
    echo "ERROR: project is not a Git worktree: $PROJECT" >&2
    exit 1
}
[ -f "$SOURCE" ] && [ ! -L "$SOURCE" ] || {
    echo "ERROR: hook source is missing or symlinked" >&2
    exit 1
}

if git -C "$PROJECT" config --get core.hooksPath >/dev/null 2>&1; then
    echo "ERROR: core.hooksPath is configured; inspect that shared hook directory manually" >&2
    exit 1
fi

HOOK=$(cd "$PROJECT" && git rev-parse --git-path hooks/pre-push)
case "$HOOK" in
    /*|[A-Za-z]:/*) ;;
    *) HOOK=$PROJECT/$HOOK ;;
esac
[ ! -L "$HOOK" ] || {
    echo "ERROR: existing pre-push hook is a symlink; refusing to alter it" >&2
    exit 1
}

SOURCE_BLOB=$(git hash-object --no-filters -- "$SOURCE")
GATE_BLOB=
if [ "$REQUIRE_GATE" -eq 1 ]; then
    GATE_MODE=$(git -C "$PROJECT" ls-tree HEAD -- "$GATE" | awk 'NR == 1 {print $1}')
    case "$GATE_MODE" in
        100644|100755) ;;
        *) echo "ERROR: required project gate is not a committed regular file" >&2; exit 1 ;;
    esac
    GATE_BLOB=$(git -C "$PROJECT" rev-parse --verify "HEAD:$GATE")
fi

PIN=$(git -C "$PROJECT" config --local --get dockit.prePushHookBlob || true)
if [ "$CHECK" -eq 1 ]; then
    if [ ! -f "$HOOK" ] || [ ! -x "$HOOK" ] || ! cmp -s "$SOURCE" "$HOOK" ||
       [ "$PIN" != "$SOURCE_BLOB" ]; then
        echo "ERROR: managed pre-push hook is missing, unpinned or stale: $HOOK" >&2
        exit 1
    fi
    if [ "$REQUIRE_GATE" -eq 1 ]; then
        REQUIRED=$(git -C "$PROJECT" config --local --bool --get dockit.prePushRequired) || {
            echo "ERROR: dockit.prePushRequired is missing or invalid" >&2
            exit 1
        }
        INSTALLED_GATE=$(git -C "$PROJECT" config --local --get dockit.prePushGateBlob) || {
            echo "ERROR: required project gate has no installed blob pin" >&2
            exit 1
        }
        if [ "$REQUIRED" != true ] || [ "$INSTALLED_GATE" != "$GATE_BLOB" ]; then
            echo "ERROR: required project gate config differs from HEAD" >&2
            exit 1
        fi
    fi
    echo "PASS: managed pre-push hook matches $SOURCE"
    exit 0
fi

if [ -e "$HOOK" ]; then
    if ! cmp -s "$SOURCE" "$HOOK"; then
        ACTUAL=$(git hash-object --no-filters -- "$HOOK")
        if [ -z "$PIN" ] || [ "$PIN" != "$ACTUAL" ]; then
            echo "ERROR: existing hook has no matching installed blob pin: $HOOK" >&2
            exit 1
        fi
    fi
fi

if [ ! -e "$HOOK" ] || ! cmp -s "$SOURCE" "$HOOK"; then
    HOOK_DIR=$(dirname "$HOOK")
    mkdir -p "$HOOK_DIR"
    TEMP=$(mktemp "$HOOK_DIR/.pre-push.XXXXXX")
    trap 'rm -f "$TEMP"' EXIT
    trap 'exit 1' HUP INT TERM
    cp "$SOURCE" "$TEMP"
    chmod 755 "$TEMP"
    mv -f "$TEMP" "$HOOK"
    trap - EXIT HUP INT TERM
else
    chmod 755 "$HOOK"
fi

git -C "$PROJECT" config --local dockit.prePushHookBlob "$SOURCE_BLOB"
if [ "$REQUIRE_GATE" -eq 1 ]; then
    git -C "$PROJECT" config --local dockit.prePushGateBlob "$GATE_BLOB"
    git -C "$PROJECT" config --local dockit.prePushRequired true
fi
echo "PASS: managed pre-push hook installed at $HOOK"
