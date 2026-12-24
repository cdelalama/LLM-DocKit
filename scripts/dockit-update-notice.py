#!/usr/bin/env python3
"""dockit-update-notice.py -- Tell running agent sessions that LLM-DocKit changed.

Central-only operator tool (like dockit-sync-check.sh): it runs from the
canonical LLM-DocKit checkout and is NOT copied to downstream projects.

Hook mode (called by Claude Code / Codex CLI hooks; JSON event on stdin):

  dockit-update-notice.py hook --event start    record a baseline for an unseen session
  dockit-update-notice.py hook --event prompt   compare and notify once per change

On every prompt the hook compares this checkout's VERSION with the version
recorded for the session. Unchanged: no output and no write (beyond a refresh
of the session's timestamp at most once a day). Changed: one short notice tells
the agent to reload the central onboarding, and the baseline advances only when
that notice is delivered inside a DocKit project. Recurring SessionStart events
(resume, compaction) never move an existing baseline.

Sessions that began before notices were installed have no baseline. Within the
first INSTALL_GRACE_DAYS after `install`, their first prompt gets one notice
worded as "may be newer" (the session's loaded version is unknown); afterwards
a missing baseline is recorded silently.

At project session start or resume, the hook compares local commits with the
published main refs of the two approved toolkit repositories. On DEV,
the trusted GitHub CLI can resolve both in one fixed read. Other hosts
and manual checks keep the Git route. No fetch or installation. Prompt hooks use cached local state. The explicit
refresh-sources command fetches updates and can fast-forward clean central
checkouts with --apply. Project templates and installed ForgeOS helpers retain
their separate adoption and activation checks.

State: one bounded JSON file plus one persistent lock under
$XDG_STATE_HOME/LLM-DocKit/ (absolute XDG value only; default ~/.local/state).
Entries unused for 30 days are pruned. No per-request files are created.

Install mode (idempotent; unique backups; atomic replace; aborts on a
concurrent change):

  dockit-update-notice.py install   [--claude-settings PATH]... [--codex-config PATH]...
  dockit-update-notice.py uninstall [--claude-settings PATH]... [--codex-config PATH]...

Codex skips new or changed hooks until they are trusted in /hooks; installation
cannot and does not bypass that review.
"""

from __future__ import annotations

import fcntl
import hashlib
import json
import os
import re
import shlex
import shutil
import signal
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from functools import lru_cache
from pathlib import Path

_IMPORT_TIME = time.monotonic()
SCRIPT = Path(__file__).resolve()
DOCKIT_ROOT = SCRIPT.parent.parent
DAY = 24 * 3600
MAX_AGE_SECONDS = 30 * DAY
INSTALL_GRACE_DAYS = 7
BEGIN = "# --- LLM-DocKit Codex update-notice hooks: BEGIN ---"
END = "# --- LLM-DocKit Codex update-notice hooks: END ---"
EVENTS = (("start", "SessionStart"), ("prompt", "UserPromptSubmit"))
META = "__meta__"
PUBLISHED = "refs/remotes/origin/main"
FORGEOS_HELPER = Path(".local/libexec/forgeos/task-workspace.py")


def hook_command(event: str) -> str:
    return f"python3 -I {shlex.quote(str(SCRIPT))} hook --event {event}"


OWNED = {hook_command(e) for e, _ in EVENTS}


# -- hook ---------------------------------------------------------------------

def state_dir() -> Path:
    base = os.environ.get("XDG_STATE_HOME", "")
    root = Path(base) if base and os.path.isabs(base) else Path.home() / ".local" / "state"
    return root / "LLM-DocKit"


# Neither client waits beyond five seconds. The hook process handles one
# event. Its wall budget includes root discovery, remote reads and state.
HOOK_DEADLINE: float | None = None
HOOK_BUDGET = 3.4


def remaining(seconds: float) -> float:
    if HOOK_DEADLINE is None:
        return seconds
    left = HOOK_DEADLINE - time.monotonic()
    if left <= 0.02:
        raise TimeoutError("session-entry budget exhausted")
    return min(seconds, left)


def read_command(command: list[str], seconds: float, env: dict | None = None,
                 *, codes: tuple[int, ...] = (0,), cwd: Path | None = None) -> bytes:
    """Bound a read and its private group, including Git transport helpers."""
    wait = remaining(seconds)
    with subprocess.Popen(command, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                          env=env, start_new_session=True, cwd=cwd, stdin=subprocess.DEVNULL) as child:
        try:
            out, _ = child.communicate(timeout=remaining(wait))
        except (subprocess.TimeoutExpired, TimeoutError):
            try:
                os.killpg(child.pid, signal.SIGKILL)
            except ProcessLookupError:
                pass
            child.wait()
            raise
        if child.returncode not in codes:
            raise subprocess.CalledProcessError(child.returncode, command)
        return out


DEV_GIT_LAUNCHER = "b80d6e75f92ad3fdf834b3e69ef2487d89db6fb5e5342838d1a4c5cf69c11ef7"
DEV_GIT_POLICY = "104ea4580b174ba4e11f7542224dfa4c82327741bcc6284ebc2ec9d98d6eabcd"


@lru_cache(maxsize=1)
def read_git() -> str:
    """Use the verified DEV launcher's own Git for fixed hook reads only."""
    launcher = Path.home() / ".local/bin/git"
    helper = Path.home() / ".local/libexec/home-infra/dev-git.py"
    if shutil.which("git") == str(launcher) and os.access("/usr/bin/git", os.X_OK):
        try:
            if (not launcher.is_symlink() and not helper.is_symlink()
                    and hashlib.sha256(launcher.read_bytes()).hexdigest() == DEV_GIT_LAUNCHER
                    and hashlib.sha256(helper.read_bytes()).hexdigest() == DEV_GIT_POLICY):
                return "/usr/bin/git"
        except OSError:
            pass
    return "git"


def hook_read(args: tuple[str, ...]) -> bool:
    return args in {
        ("rev-parse", "--show-toplevel"), ("rev-parse", "--absolute-git-dir"),
        ("rev-parse", "--path-format=absolute", "--git-common-dir"),
        ("rev-parse", "HEAD"), ("rev-parse", "HEAD", PUBLISHED),
        ("config", "--local", "--get-all", "remote.origin.url"),
        ("remote", "get-url", "--all", "origin"),
        ("ls-remote", "--exit-code", "origin", "refs/heads/main"),
    } or (len(args) == 2 and args[0] == "show" and
          bool(re.fullmatch(r"[a-f0-9]{40}:(VERSION|scripts/task-workspace\.py)", args[1])))


class State:
    """Exclusive lock around the session-baseline file."""

    def __init__(self) -> None:
        self.dir = state_dir()
        self.path = self.dir / "update-notice.json"

    def __enter__(self) -> "State":
        self.dir.mkdir(parents=True, exist_ok=True)
        self.lock = open(self.dir / "update-notice.lock", "a+", encoding="utf-8")
        try:
            stop = time.monotonic() + remaining(0.35 if HOOK_DEADLINE is not None else 4)
            while True:
                try:
                    fcntl.flock(self.lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
                    break
                except BlockingIOError:
                    if time.monotonic() >= stop:
                        raise TimeoutError("notice state is in use")
                    time.sleep(0.01)
        except BaseException:
            self.lock.close()
            raise
        try:
            data = json.loads(self.path.read_text(encoding="utf-8"))
            self.data = data if isinstance(data, dict) else {}
        except (OSError, ValueError):
            self.data = {}
        return self

    def save(self) -> None:
        now = int(time.time())
        self.data = {
            k: v for k, v in self.data.items()
            if k == META or (isinstance(v, dict) and now - int(v.get("t", 0)) < MAX_AGE_SECONDS)
        }
        tmp = self.path.with_name(self.path.name + ".tmp")
        tmp.write_text(json.dumps(self.data, sort_keys=True), encoding="utf-8")
        os.replace(tmp, self.path)

    def __exit__(self, *exc: object) -> None:
        self.lock.close()


def central_version() -> str:
    try:
        return (DOCKIT_ROOT / "VERSION").read_text(encoding="utf-8").splitlines()[0].strip()
    except (OSError, IndexError):
        return ""


def dockit_project(cwd: str) -> Path | None:
    root: Path | None = None
    try:
        out = git_output(Path(cwd), "rev-parse", "--show-toplevel")
        root = Path(os.fsdecode(out.rstrip(b"\n")))
    except (TimeoutError, subprocess.TimeoutExpired):
        if HOOK_DEADLINE is not None:
            raise
    except (OSError, subprocess.SubprocessError):
        pass
    root = root or (Path(cwd) if cwd else None)
    return root if root is not None and (root / "LLM_START_HERE.md").is_file() else None


def git_output(root: Path, *args: str, timeout: float = 3) -> bytes:
    env = {key: value for key, value in os.environ.items() if not key.upper().startswith("GIT_")}
    env.update(GIT_OPTIONAL_LOCKS="0", GIT_NO_REPLACE_OBJECTS="1", GIT_TERMINAL_PROMPT="0")
    if HOOK_DEADLINE is not None:
        if not hook_read(args):
            raise ValueError("unexpected Git operation at session entry")
        return read_command([read_git(), "-C", str(root), *args], timeout, env)
    return subprocess.run(["git", "-C", str(root), *args], capture_output=True, timeout=timeout,
                          check=True, env=env).stdout


def template_version(root: Path) -> str:
    try:
        git_dir = root / ".git"
        if git_dir.is_file():
            git_dir = Path(os.fsdecode(git_output(root, "rev-parse", "--absolute-git-dir").rstrip(b"\n")))
        for line in (git_dir / ".dockit" / "state.yml").read_text(encoding="utf-8").splitlines():
            if line.startswith("template_version:"):
                version = line.split(":", 1)[1].strip().strip("\"'")
                return version if re.fullmatch(r"[0-9]+\.[0-9]+\.[0-9]+|pre-registration", version) else ""
    except (OSError, ValueError, subprocess.SubprocessError):
        pass
    return ""


def adoption_status(root: Path, revision: str, paths: list[str]) -> int:
    """Compare only copy-strategy helpers required by this operation."""
    try:
        if not re.fullmatch(r"[a-f0-9]{40}", revision):
            raise ValueError("use the full approved DocKit commit")
        git_output(DOCKIT_ROOT, "merge-base", "--is-ancestor", revision, "refs/remotes/origin/main")
        manifest = git_output(DOCKIT_ROOT, "show", f"{revision}:dockit-sync-manifest.yml").decode()
        copied = set(re.findall(r"^\s*- path: ([\w./-]+) +strategy: copy\s*$", manifest, re.MULTILINE))
        root = root.resolve(strict=True)
        if Path(os.fsdecode(git_output(root, "rev-parse", "--show-toplevel").rstrip(b"\n"))) != root:
            raise ValueError("use the actual checkout root")
        if not (root / ".dockit-enabled").is_file():
            raise ValueError("checkout has no DocKit adoption marker")

        stale = []
        for path in sorted(set(paths)):
            if not path.startswith("scripts/") or path not in copied or ".." in Path(path).parts:
                raise ValueError(f"{path}: expected a copy-strategy helper in the pinned manifest")
            expected = git_output(DOCKIT_ROOT, "show", f"{revision}:{path}")
            target = root / path
            if target.resolve() != target or not target.is_file() or target.read_bytes() != expected:
                stale.append(path)
        print(json.dumps({"checkout": str(root), "required_revision": revision,
                          "paths": sorted(set(paths)), "status": "stale" if stale else "current", "stale": stale}))
        return 3 if stale else 0
    except (OSError, ValueError, RuntimeError, subprocess.SubprocessError) as error:
        print(json.dumps({"checkout": str(root), "required_revision": revision,
                          "status": "unverified", "reason": str(error)}))
        return 1


def project_key(root: Path) -> str:
    """Private, per-clone decision shared by linked worktrees."""
    common = git_output(root, "rev-parse", "--path-format=absolute", "--git-common-dir")
    return hashlib.sha256(common.rstrip(b"\n")).hexdigest()


def deferred(root: Path, version: str, loaded: dict | None = None) -> bool:
    key = project_key(root)
    if loaded is not None:
        return loaded.get(META, {}).get("deferred", {}).get(key) == version
    with State() as state:
        return state.data.get(META, {}).get("deferred", {}).get(key) == version


def defer(root: Path, version: str) -> None:
    root = root.resolve(strict=True)
    if (dockit_project(str(root)) != root or not (root / ".dockit-enabled").is_file()
            or not re.fullmatch(r"[0-9]+\.[0-9]+\.[0-9]+", version) or version != central_version()):
        raise ValueError("use an adopted project and the exact central release")
    key = project_key(root)
    with State() as state:
        state.data.setdefault(META, {}).setdefault("deferred", {})[key] = version
        state.save()


def checkout_version(root: Path) -> tuple[str, str]:
    record = root / ".dockit-version.json"
    if record.is_symlink():
        return "", "unverified"
    if not record.exists():
        return template_version(root), "local state only"
    try:
        # Only the trusted central checker may read an untrusted adopter.
        checker = SCRIPT.with_name("dockit-adoption.py")
        if HOOK_DEADLINE is not None and record.stat().st_size <= 65536:
            # A different version only requires a valid record. Load the
            # trusted checker, never a project module. Leave no bytecode.
            import importlib.util
            if checker.is_symlink() or not checker.is_file():
                raise ValueError("central checker is unavailable")
            spec = importlib.util.spec_from_file_location("dockit_adoption", checker)
            if spec is None or spec.loader is None:
                raise ValueError("central checker cannot be loaded")
            module = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(module)
            receipt = module.stamp(root)
            current = central_version()
            if module.VERSION.fullmatch(current) and current != receipt["version"]:
                old = receipt["version"]
                behind = tuple(map(int, old.split("."))) < tuple(map(int, current.split(".")))
                return old, "behind" if behind else "ahead"
        command = [sys.executable, "-I", "-S", str(checker),
                   "--project", str(root)]
        data = json.loads(read_command(command, 2.3 if HOOK_DEADLINE is not None else 12, codes=(0, 3)))
        if data.get("central") == central_version():
            return data["adopted"], data["status"]
    except (OSError, ValueError, KeyError, ImportError, RecursionError, subprocess.SubprocessError):
        pass
    return "", "unverified"


def update_action(root: Path, old: str, new: str, status: str, verified: bool, *, loaded: dict | None = None) -> str:
    # Instructions for an agent, never a sync or a decision on the operator's behalf.
    if status == "current" and old == new:
        return ""
    if status == "ahead":
        return "Project is newer than the central source. Verify the approved revision. Do not downgrade."
    if status == "drifted":
        return f"Recorded DocKit {old}, managed files differ. Review local changes before a sync."
    if status != "current":
        try:
            if deferred(root, new, loaded):
                return "This release was deferred for the clone. Continue compatible work without asking again."
        except (OSError, ValueError, subprocess.SubprocessError) as error:
            if HOOK_DEADLINE is not None and isinstance(error, (TimeoutError, subprocess.TimeoutExpired)):
                raise
            return "Unverified choice. Check the prior operator decision and approved version before proposing a change."
    if status != "behind" or not verified:
        return ("Check the published release and the actual project files first. "
                "If a newer release is verified, ask once before proceeding unless already decided. "
                "Never infer an update or a downgrade from an unverified comparison.")
    later = shlex.join([str(SCRIPT), "defer", "--project", str(root), "--version", new])
    return (f"Identify the project and summarize the dry run in one sentence. "
            f"Before continuing, ask once in the operator's language unless already approved or deferred: "
            f"¿Actualizo DocKit de {old} a {new} en este proyecto o seguimos con {old}? "
            "Wait for the choice before changing files. With prior approval, proceed without asking again. "
            f"For a deferral use {later} and continue compatible work. Unattended runs report only.")


def notice(root: Path, old: str | None, new: str, loaded: dict | None = None) -> str:
    bootstrap = shlex.quote(str(DOCKIT_ROOT / "scripts" / "dockit-bootstrap-context.sh"))
    if old:
        head = f"LLM-DocKit update notice: the central DocKit instructions changed from {old} to {new} during this session."
    else:
        head = (f"LLM-DocKit update notice: central DocKit is now {new}; this session began before update "
                "notices were installed, so its loaded instructions may be older.")
    lines = [
        head,
        f"Reload them once now: {bootstrap} --human --project {shlex.quote(str(root))}",
        "Follow the reloaded rules from this turn on (for example, generate Trace with the collector it names).",
    ]
    tv, status = checkout_version(root)
    if (root / ".dockit-enabled").is_file() and (tv != new or status != "current"):
        sync = shlex.quote(str(DOCKIT_ROOT / "scripts" / "dockit-sync.sh"))
        lines.append(
            f"This project records a template at {tv or 'unrecorded'} ({status}). "
            f"template sync is operator-gated (dry run: {sync} --dry-run --project {shlex.quote(str(root))})."
        )
        lines.append(update_action(root, tv, new, status, False, loaded=loaded))
    return "\n".join(lines)


def fallback(root: Path | None = None) -> None:
    project = shlex.quote(str(root)) if root else '"$PWD"'
    print("DocKit update check unverified. Before continuing, run "
          f"python3 -I {shlex.quote(str(SCRIPT))} check-sources --project {project}. "
          "If a newer release is verified, explain the impact and ask once unless already "
          "approved or deferred. If offline or unattended, report the gap and continue compatible work.",
          flush=True)


def startup_adoption_notice(root: Path, verified: bool, result: tuple[str, str]) -> None:
    version = central_version()
    adopted, status = result
    if version and (adopted != version or status != "current"):
        sync = shlex.quote(str(DOCKIT_ROOT / "scripts" / "dockit-sync.sh"))
        action = update_action(root, adopted, version, status, verified)
        print(f"LLM-DocKit checkout at {adopted or 'unrecorded'}; local central copy at {version} ({status}). "
              "Resolve the owner-approved revision before an operation that needs updated managed files. "
              f"Inspect the affected checkout with {sync} --dry-run --project {shlex.quote(str(root))}.",
              flush=True)
        print(action, flush=True)
    if not verified or not version or status == "unverified":
        if HOOK_DEADLINE is not None:
            fallback(root)
        else:
            print("Unverified. Check the trusted source, project and recorded choices before proceeding.")
    elif status == "current" and HOOK_DEADLINE is None:
        print(f"DocKit {version}: project managed files are current.")


def toolkits() -> tuple[tuple[str, Path, str], ...]:
    return (
        ("LLM-DocKit", DOCKIT_ROOT, "https://github.com/cdelalama/LLM-DocKit.git"),
        ("ForgeOS", DOCKIT_ROOT.parent / "forgeos", "https://github.com/cdelalama/forgeos.git"),
    )


def require_approved_origin(root: Path, origin: str, timeout: float = 3) -> None:
    if not (root / ".git").is_dir() or root.resolve() != root:
        raise ValueError("the primary checkout is unavailable")
    configured = git_output(root, "config", "--local", "--get-all", "remote.origin.url",
                            timeout=timeout).decode().splitlines()
    effective = git_output(root, "remote", "get-url", "--all", "origin",
                           timeout=timeout).decode().splitlines()
    if configured != [origin] or effective != [origin]:
        raise ValueError("origin differs from the approved toolkit repository")


GITHUB_MAINS = """query {
  dockit: repository(owner:"cdelalama", name:"LLM-DocKit") {
    nameWithOwner ref(qualifiedName:"refs/heads/main") { name prefix target { __typename oid } }
  }
  forgeos: repository(owner:"cdelalama", name:"forgeos") {
    nameWithOwner ref(qualifiedName:"refs/heads/main") { name prefix target { __typename oid } }
  }
}"""


def github_heads() -> dict[str, str]:
    """One bounded read for the two fixed DEV sources. No project data is sent."""
    env = {k: v for k, v in os.environ.items()
           if not k.upper().startswith(("GH_", "GIT_", "GITHUB_"))}
    env.update(GH_PROMPT_DISABLED="1", GH_NO_UPDATE_NOTIFIER="1",
               GH_NO_EXTENSION_UPDATE_NOTIFIER="1", GIT_TERMINAL_PROMPT="0")
    result = {}
    try:
        raw = read_command(["/usr/bin/gh", "api", "--hostname", "github.com", "graphql",
                            "-f", "query=" + GITHUB_MAINS], 2.6, env, codes=(0, 1), cwd=DOCKIT_ROOT)
        response = json.loads(raw)
        errors = response.get("errors", [])
        if not isinstance(errors, list):
            return {}
        for alias, label in (("dockit", "LLM-DocKit"), ("forgeos", "ForgeOS")):
            name = "cdelalama/" + ("LLM-DocKit" if alias == "dockit" else "forgeos")
            other = "forgeos" if alias == "dockit" else "dockit"
            if any(not isinstance(e, dict) or not isinstance(e.get("path"), list)
                   or e["path"][:1] != [other] for e in errors):
                continue
            try:
                repo = response["data"][alias]
                ref = repo["ref"]
                oid = ref["target"]["oid"]
                if (repo["nameWithOwner"] == name and ref["name"] == "main"
                        and ref["prefix"] == "refs/heads/" and ref["target"]["__typename"] == "Commit"
                        and re.fullmatch(r"[a-f0-9]{40}", oid)):
                    result[label] = oid
            except (KeyError, TypeError):
                continue
    except (OSError, ValueError, AttributeError, subprocess.SubprocessError):
        return {}
    return result


def shared_read(specs, pool):
    """Use only the system CLI alongside the known DEV Git route."""
    if (HOOK_DEADLINE is None or DOCKIT_ROOT != Path.home() / "src/LLM-DocKit"
            or read_git() != "/usr/bin/git" or shutil.which("gh") != "/usr/bin/gh"
            or Path("/usr/bin/gh").resolve() != Path("/usr/bin/gh")
            or [spec[2] for spec in specs] != ["https://github.com/cdelalama/LLM-DocKit.git",
                                             "https://github.com/cdelalama/forgeos.git"]):
        return None
    local = [pool.submit(require_approved_origin, root, origin) for _, root, origin in specs]
    if any(job.exception() for job in local):
        # The other origin may still be verifiable independently.
        return None
    return pool.submit(github_heads)


def compare_published_toolkit(spec: tuple[str, Path, str], shared=None) -> tuple[str, int]:
    label, root, origin = spec
    try:
        if shared is None:
            require_approved_origin(root, origin)
        head = git_output(root, "rev-parse", "HEAD").decode().strip()
        if shared is None:
            response = git_output(root, "ls-remote", "--exit-code", "origin", "refs/heads/main",
                                  timeout=2.65 if HOOK_DEADLINE is not None else 15).decode().strip()
            published, ref = response.split("\t")
        else:
            published, ref = shared.result().get(label, ""), "refs/heads/main"
        if ref != "refs/heads/main" or not all(re.fullmatch(r"[a-f0-9]{40}", oid)
                                              for oid in (head, published)):
            raise ValueError("invalid publication response")
        if head == published and label == "LLM-DocKit":
            version = git_output(root, "show", head + ":VERSION").decode().strip()
            if (not re.fullmatch(r"[0-9]+\.[0-9]+\.[0-9]+", version)
                    or version != (root / "VERSION").read_text(encoding="utf-8").strip()
                    or git_output(root, "rev-parse", "HEAD").decode().strip() != head):
                raise ValueError("central DocKit identity changed")
    except (OSError, ValueError, subprocess.SubprocessError):
        return f"{label}: current GitHub revision could not be verified.", 1
    if head == published:
        return f"{label}: central source is current at {head[:12]}.", 0
    return (f"{label}: central checkout {head[:12]} differs from GitHub main "
            f"{published[:12]}. Check and refresh the approved central source before dependent work.", 3)


def check_published_toolkits(quiet: bool = False, project: Path | None = None) -> int:
    active = (project is not None and project != DOCKIT_ROOT
              and (project / ".dockit-enabled").is_file())
    version = central_version()
    with ThreadPoolExecutor(max_workers=4) as pool:
        specs = toolkits()
        adoption = pool.submit(checkout_version, project) if active else None
        shared = shared_read(specs, pool)
        jobs = [pool.submit(compare_published_toolkit, spec, shared) for spec in specs]
        # A slow ForgeOS response must not delay the DocKit choice.
        central = jobs[0].result()
        verified = central[1] == 0 and bool(version) and central_version() == version
        if not verified and not central[1]:
            central = ("Central toolkit changed during verification. Check again.", 1)
        if central[1] or not quiet:
            print(central[0], flush=True)
        if adoption is not None and project is not None:
            result = adoption.result()
            startup_adoption_notice(project, verified and central_version() == version, result)
        results = [central] + [job.result() for job in jobs[1:]]
    for message, code in results[1:]:
        if code or not quiet:
            print(message, flush=True)
    codes = [code for _, code in results]
    if adoption is not None:
        if not verified or result[1] in ("unverified", "local state only"):
            codes.append(1)
        elif result[1] != "current":
            codes.append(3)
    return 1 if 1 in codes else max(codes, default=0)


def refresh_sources(apply: bool) -> int:
    """Keep central source current without modifying adopter checkouts or installed tools."""
    status = 0
    for label, root, origin in toolkits():
        try:
            require_approved_origin(root, origin)
            git_output(root, "fetch", "--no-tags", "--no-recurse-submodules", "--no-write-fetch-head", "origin",
                       f"+refs/heads/main:{PUBLISHED}", timeout=35)
            published = git_output(root, "rev-parse", PUBLISHED).decode().strip()
            head = git_output(root, "rev-parse", "HEAD").decode().strip()
            if head != published and apply:
                branch = git_output(root, "symbolic-ref", "--quiet", "HEAD").decode().strip()
                if branch != "refs/heads/main" or git_output(root, "status", "--porcelain"):
                    print(f"{label}: latest {published[:12]}; local work preserved at {head[:12]}.")
                    continue
                git_output(root, "merge-base", "--is-ancestor", head, published)
                git_output(root, "merge", "--ff-only", "--no-overwrite-ignore", published, timeout=20)
                head = git_output(root, "rev-parse", "HEAD").decode().strip()
            print(f"{label}: checkout {head[:12]}; published {published[:12]}.")
        except (OSError, ValueError, subprocess.SubprocessError) as error:
            # Never include subprocess stderr, which may contain a transport credential.
            print(f"{label}: refresh could not be verified ({type(error).__name__}).", file=sys.stderr)
            status = 1
    return status


def toolkit_status() -> tuple[str, list[str]]:
    revisions = []
    messages = []
    failed = False
    for label, root, _ in toolkits():
        if not (root / ".git").exists():
            continue
        try:
            head, published = git_output(root, "rev-parse", "HEAD", PUBLISHED, timeout=1).decode().splitlines()
            version = git_output(root, "show", f"{published}:VERSION", timeout=1).decode().strip()
            if not re.fullmatch(r"[0-9]+\.[0-9]+\.[0-9]+", version):
                raise ValueError("invalid version marker")
            revisions.append(f"{label}/{head}/{published}")
            if head != published:
                messages.append(f"{label}: central source {head[:12]} differs from fetched "
                                f"{version} ({published[:12]}). Use the approved central refresh.")
            if label == "ForgeOS":
                helper = Path.home() / FORGEOS_HELPER
                if helper.is_file() and helper.read_bytes() != git_output(
                    root, "show", f"{published}:scripts/task-workspace.py", timeout=1
                ):
                    messages.append(f"ForgeOS: installed task-workspace differs from fetched "
                                    f"{version} ({published[:12]}). Verify the reviewed activation "
                                    "before replacing the installed helper.")
        except (OSError, ValueError, subprocess.SubprocessError):
            messages.append(f"{label}: installed and fetched source could not be compared.")
            failed = True
    return ("" if failed else "|".join(revisions + messages)), messages


def emit_toolkit_notice(session: str) -> None:
    stamp, messages = toolkit_status()
    if not stamp:
        if messages:
            # One advisory per session. A failed read is never a reference
            # revision and must not consume a later verified change.
            with State() as state:
                key = f"toolkit-warning/{session}"
                if key not in state.data:
                    print("\n".join(messages), flush=True)
                    state.data[key] = {"t": int(time.time())}
                    state.save()
        return
    key = f"toolkits/{session}"
    with State() as state:
        seen = state.data.get(key)
        if isinstance(seen, dict) and seen.get("v") == stamp:
            return
        if messages:
            print("\n".join(messages), flush=True)
        elif seen:
            print("Central toolkit sources changed. Reload the current project instructions before dependent work.",
                  flush=True)
        state.data[key] = {"t": int(time.time()), "v": stamp}
        state.save()


def run_hook(event: str) -> int:
    try:
        payload = json.load(sys.stdin)
    except (OSError, ValueError):
        return 0
    if not isinstance(payload, dict) or not payload.get("session_id"):
        return 0
    session = str(payload["session_id"])
    cwd = str(payload.get("cwd") or os.getcwd())
    # SessionStart source: startup/clear begin with current instructions;
    # resume/compact continue an older session. Missing means startup.
    source = str(payload.get("source") or "startup")
    fresh_start = source in ("startup", "clear")
    try:
        root = dockit_project(cwd)
        if root is not None:
            if event == "start" and (fresh_start or source == "resume"):
                check_published_toolkits(quiet=True, project=root)
            elif event == "prompt":
                emit_toolkit_notice(session)
    except (OSError, ValueError, subprocess.SubprocessError):
        if event == "start":
            fallback()
        return 0

    # A busy session baseline after the check cannot invalidate its result.
    now = int(time.time())

    # Phase 1 (locked, cheap): is anything due?
    with State() as st:
        version = central_version()
        if not version:
            return 0
        entry = st.data.get(session)
        if isinstance(entry, dict):
            seen = entry.get("v")
            if seen == version or event == "start":
                if now - int(entry.get("t", 0)) > DAY:
                    entry["t"] = now
                    st.save()
                return 0  # unchanged, or a recurring SessionStart: never move the baseline
        else:
            seen = None
            meta = st.data.get(META) if isinstance(st.data.get(META), dict) else {}
            in_grace = now - int(meta.get("installed_at", 0)) < INSTALL_GRACE_DAYS * DAY
            if (event == "start" and fresh_start) or not in_grace:
                st.data[session] = {"v": version, "t": now}
                st.save()
                return 0
            if event == "start":
                return 0  # pre-install session resumed/compacted: stay eligible for one notice

    # Phase 2: reuse the project resolved at entry.
    if root is None:
        return 0  # nothing recorded: the notice arrives once back in a DocKit project

    # Phase 3 (locked): build first, then commit delivery once.
    with State() as st:
        version = central_version()
        current = st.data.get(session)
        current_seen = current.get("v") if isinstance(current, dict) else None
        if not version or current_seen == version or current_seen != seen:
            return 0
        message = notice(root, seen, version, st.data)
        sys.stdout.write(message + "\n")
        sys.stdout.flush()  # raises if the client did not accept it: baseline stays, retry later
        st.data[session] = {"v": version, "t": now}
        st.save()
    return 0


# -- install / uninstall ------------------------------------------------------
#
# Cooperating installers from this checkout serialize on one lock. An external editor that does
# not take it can still race in the short window between the final comparison
# and the atomic rename; every write keeps a unique backup for that case.

class ConfigChanged(RuntimeError):
    pass


def install_lock():
    # Lock this script file itself: shared by every installer run from this
    # checkout regardless of XDG_STATE_HOME, and creates no extra file.
    fh = open(SCRIPT, "rb")
    fcntl.flock(fh, fcntl.LOCK_EX)
    return fh


def target_of(path: Path) -> Path:
    return path.resolve() if path.is_symlink() else path  # edit the backing file, keep the link


def write_atomic(path: Path, original: bytes | None, text: str) -> str:
    """Back up and atomically replace; abort if the file changed under us."""
    if (path.read_bytes() if path.exists() else None) != original:
        raise ConfigChanged("changed while editing; nothing written")
    mode = path.stat().st_mode & 0o777 if path.exists() else 0o600
    note = ""
    if original is not None:
        stamp = time.strftime("%Y%m%dT%H%M%SZ", time.gmtime())
        n = 0
        while True:
            dest = path.with_name(f"{path.name}.bak.{stamp}" + (f".{n}" if n else ""))
            try:
                fd = os.open(dest, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
                break
            except FileExistsError:
                n += 1
        with os.fdopen(fd, "wb") as fh:
            os.fchmod(fh.fileno(), mode)  # created 0600, then exactly the original mode
            fh.write(original)
        note = f" (backup {dest})"
    tmp = path.with_name(f".{path.name}.dockit-tmp.{os.getpid()}")
    fd = os.open(tmp, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    with os.fdopen(fd, "w", encoding="utf-8") as fh:
        os.fchmod(fh.fileno(), mode)
        fh.write(text)
    if (path.read_bytes() if path.exists() else None) != original:
        tmp.unlink()
        raise ConfigChanged("changed while editing; nothing written")
    os.replace(tmp, path)
    return note


def tagged(value: object) -> object:
    """Type-sensitive, JSON-free comparable form (bool vs int, TOML datetimes)."""
    if isinstance(value, dict):
        return ("dict", tuple(sorted((k, tagged(v)) for k, v in value.items())))
    if isinstance(value, list):
        return ("list", tuple(tagged(v) for v in value))
    return (type(value).__name__, repr(value))


def owned_view(data: object) -> object:
    """Config with owned handlers removed, compared type-sensitively.

    Empty hook containers are equivalent to absent ones, so installing into a
    pre-existing empty `hooks`/event container verifies, and uninstall may drop
    a container its own removal emptied without counting as a foreign change.
    """
    if not isinstance(data, dict):
        return tagged(data)
    data = dict(data)
    hooks = data.get("hooks")
    if isinstance(hooks, dict):
        hooks = dict(hooks)
        for _, key in EVENTS:
            groups = hooks.get(key)
            if not isinstance(groups, list):
                continue
            kept_groups = []
            for g in groups:
                if isinstance(g, dict) and isinstance(g.get("hooks"), list):
                    kept = [h for h in g["hooks"] if not (isinstance(h, dict) and h.get("command") in OWNED)]
                    if len(kept) != len(g["hooks"]):
                        if not kept:
                            continue
                        g = {**g, "hooks": kept}
                kept_groups.append(g)
            if kept_groups:
                hooks[key] = kept_groups
            else:
                del hooks[key]
        if hooks:
            data["hooks"] = hooks
        else:
            del data["hooks"]
    return tagged(data)


def owned_count(data: object) -> dict[str, int]:
    hooks = data.get("hooks", {}) if isinstance(data, dict) else {}
    out = {}
    for _, key in EVENTS:
        groups = hooks.get(key, []) if isinstance(hooks, dict) else []
        out[key] = sum(1 for g in groups if isinstance(g, dict) and isinstance(g.get("hooks"), list)
                       for h in g["hooks"] if isinstance(h, dict) and h.get("command") in OWNED)
    return out


def verify(before: object, after: object, install: bool) -> None:
    """Refuse any edit that changes something other than the owned handlers."""
    if owned_view(before) != owned_view(after):
        raise ValueError("edit would change hooks or settings this tool does not own; nothing written")
    want = 1 if install else 0
    if any(n != want for n in owned_count(after).values()):
        raise ValueError(f"expected {want} owned handler per event after edit; nothing written")


def edit_claude(path: Path, install: bool) -> str:
    target = target_of(path)
    if not target.exists() and not install:
        return f"absent, skipped: {path}"
    original = target.read_bytes() if target.exists() else None
    data = json.loads(original) if original else {}
    if not install and not any(owned_count(data).values()):
        return f"unchanged: {path}"
    had_hooks = isinstance(data.get("hooks"), dict)
    hooks = data.get("hooks", {}) if had_hooks else {}
    removed_any = False
    for event, key in EVENTS:
        groups, removed = [], False
        for group in hooks.get(key, []):
            if isinstance(group, dict) and isinstance(group.get("hooks"), list):
                kept = [h for h in group["hooks"] if not (isinstance(h, dict) and h.get("command") in OWNED)]
                if len(kept) != len(group["hooks"]):
                    removed = True
                    if not kept:
                        continue
                    group = {**group, "hooks": kept}
            groups.append(group)
        if install:
            groups.append({"hooks": [{"type": "command", "command": hook_command(event), "timeout": 5}]})
        if groups or (key in hooks and not removed):
            hooks[key] = groups
        elif key in hooks:
            del hooks[key]
        removed_any = removed_any or removed
    if hooks or (had_hooks and not removed_any):
        data["hooks"] = hooks
    else:
        data.pop("hooks", None)
    text = json.dumps(data, indent=2, ensure_ascii=False) + "\n"
    if original is not None and original.decode("utf-8") == text:
        return f"unchanged: {path}"
    verify(json.loads(original) if original else {}, json.loads(text), install)
    note = write_atomic(target, original, text)
    return f"{'installed' if install else 'removed'}: {path}{note}"


HEADER_RE = re.compile(r"^\s*(\[\[?)\s*([^\]#]+?)\s*(\]\]?)\s*(?:#.*)?$")


def header_of(line: str) -> str:
    m = HEADER_RE.match(line)
    if not m:
        return ""
    key = ".".join(part.strip().strip('"').strip("'") for part in m.group(2).split("."))
    return f"{m.group(1)}{key}{m.group(3)}"


def toml_chunks(lines: list[str]) -> list[list[str]]:
    """Split into [preamble, table1, ...]; each chunk starts at its header line."""
    chunks: list[list[str]] = [[]]
    for line in lines:
        if header_of(line):
            chunks.append([line])
        else:
            chunks[-1].append(line)
    return chunks


def is_owned_handler(chunk: list[str]) -> bool:
    import tomllib
    if not chunk or header_of(chunk[0]) not in {f"[[hooks.{k}.hooks]]" for _, k in EVENTS}:
        return False
    try:
        body = tomllib.loads("\n".join(["[[h]]", *chunk[1:]]))
        return body["h"][0].get("command") in OWNED
    except (tomllib.TOMLDecodeError, KeyError, IndexError):
        return False


def blank(lines: list[str]) -> bool:
    return all(not l.strip() or l.strip().startswith("#") for l in lines)


def strip_codex(text: str) -> str:
    # Different central installations can share one profile. Their human
    # markers have identical labels. Only remove labels around our handlers.
    lines = text.splitlines()
    start = None
    remove = set()
    for i, line in enumerate(lines):
        if line.strip() == BEGIN:
            start = i
        if start is not None and line.strip() == END:
            if any(is_owned_handler(part) for part in toml_chunks(lines[start + 1:i])):
                remove.update((start, i))
                if lines[start + 1].strip() == "# Managed by LLM-DocKit scripts/dockit-update-notice.py (central-only).":
                    remove.add(start + 1)
            start = None
    lines = [line for i, line in enumerate(lines) if i not in remove]
    chunks = toml_chunks(lines)
    out = [chunks[0]]
    i = 1
    while i < len(chunks):
        ch = chunks[i]
        if is_owned_handler(ch):
            out.append([line for line in ch[1:] if line.strip().startswith("#")])
            i += 1
            continue
        header = header_of(ch[0])
        parent = next((k for _, k in EVENTS if header == f"[[hooks.{k}]]"), None)
        if parent and blank(ch[1:]) and i + 1 < len(chunks) and is_owned_handler(chunks[i + 1]):
            nxt = header_of(chunks[i + 2][0]) if i + 2 < len(chunks) else ""
            if nxt != f"[[hooks.{parent}.hooks]]":  # no foreign sibling handler under this parent
                out.append([line for line in ch[1:] + chunks[i + 1][1:] if line.strip().startswith("#")])
                i += 2
                continue
        out.append(ch)
        i += 1
    flat = [l for ch in out for l in ch]
    while flat and not flat[-1].strip():
        flat.pop()
    return "\n".join(flat) + ("\n" if flat else "")


INLINE_EMPTY_RE = re.compile(r"^\s*[\"']?(SessionStart|UserPromptSubmit)[\"']?\s*=\s*\[\s*\]\s*(?:#.*)?$")


def drop_inline_empty_events(text: str) -> str:
    """Remove `Event = []` under [hooks] so [[hooks.Event]] can be appended (empty == absent)."""
    chunks = toml_chunks(text.splitlines())
    for ch in chunks[1:]:
        if header_of(ch[0]) == "[hooks]":
            ch[1:] = [l for l in ch[1:] if not INLINE_EMPTY_RE.match(l)]
    flat = [l for ch in chunks for l in ch]
    return "\n".join(flat) + ("\n" if flat else "")


def edit_codex(path: Path, install: bool) -> str:
    import tomllib
    target = target_of(path)
    if not target.exists() and not install:
        return f"absent, skipped: {path}"
    original = target.read_bytes() if target.exists() else None
    text = original.decode("utf-8") if original else ""
    before = tomllib.loads(text)
    if not install and BEGIN not in text and not any(owned_count(before).values()):
        return f"unchanged: {path}"
    new = strip_codex(text)
    if install:
        new = drop_inline_empty_events(new)
        block = ["", BEGIN, "# Managed by LLM-DocKit scripts/dockit-update-notice.py (central-only)."]
        for event, key in EVENTS:
            block += [f"[[hooks.{key}]]", "", f"[[hooks.{key}.hooks]]", 'type = "command"',
                      f"command = {json.dumps(hook_command(event))}", "timeout = 5", ""]
        block[-1] = END
        new = new.rstrip("\n") + "\n" + "\n".join(block) + "\n"
    if new == text:
        if not install and any(owned_count(before).values()):
            raise ValueError("owned hook is in a TOML form this tool did not write; remove it by hand")
        if install:
            verify(before, before, True)
        return f"unchanged: {path}"
    verify(before, tomllib.loads(new), install)  # parses, and only owned handlers differ
    note = write_atomic(target, original, new)
    suffix = "; trust both hooks in Codex /hooks before they run" if install else ""
    return f"{'installed' if install else 'removed'}: {path}{note}{suffix}"


def record_install() -> None:
    with State() as st:
        meta = st.data.get(META) if isinstance(st.data.get(META), dict) else {}
        if "installed_at" not in meta:  # a repeated install never restarts the grace window
            st.data[META] = {**meta, "installed_at": int(time.time())}
            st.save()


def process_start() -> float:
    try:
        # Field 22, counted after the last ')' in comm. Linux start ticks
        # and CLOCK_BOOTTIME share the same epoch including suspend time.
        record = Path("/proc/self/stat").read_bytes()
        ticks = int(record.rsplit(b") ", 1)[1].split()[19])
        age = time.clock_gettime(time.CLOCK_BOOTTIME) - ticks / os.sysconf("SC_CLK_TCK")
        return min(_IMPORT_TIME, time.monotonic() - max(age, 0.0))
    except (AttributeError, OSError, ValueError, IndexError, ZeroDivisionError):
        return _IMPORT_TIME


def hook_entry(event: str, started: float) -> int:
    global HOOK_DEADLINE
    HOOK_DEADLINE = started + HOOK_BUDGET
    try:
        return run_hook(event)
    except Exception:  # an advisory cannot block a client or leak transport errors
        return 0
    finally:
        HOOK_DEADLINE = None


def main(argv: list[str]) -> int:
    if len(argv) == 3 and argv[:2] == ["hook", "--event"] and argv[2] in ("start", "prompt"):
        return hook_entry(argv[2], process_start() if __name__ == "__main__" else time.monotonic())
    import argparse
    import tomllib
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    sub = parser.add_subparsers(dest="cmd", required=True)
    hook = sub.add_parser("hook")
    hook.add_argument("--event", choices=[e for e, _ in EVENTS], required=True)
    later = sub.add_parser("defer", help="record an explicit operator deferral for this clone and release")
    later.add_argument("--project", required=True, type=Path)
    later.add_argument("--version", required=True)
    adoption = sub.add_parser("adoption-status", help="read back scoped managed helpers against an approved commit")
    adoption.add_argument("--project", required=True, type=Path)
    adoption.add_argument("--revision", required=True)
    adoption.add_argument("paths", nargs="+")
    check = sub.add_parser("check-sources", help="compare central checkouts with GitHub main. 0 matches, 1 unknown, 3 differs")
    check.add_argument("--project", help="also check a project and report its upgrade choice")
    refresh = sub.add_parser("refresh-sources", help="fetch the two approved central toolkit sources")
    refresh.add_argument("--apply", action="store_true", help="fast-forward clean primary toolkit checkouts")
    for name in ("install", "uninstall"):
        p = sub.add_parser(name)
        p.add_argument("--claude-settings", action="append", default=[], type=Path)
        p.add_argument("--codex-config", action="append", default=[], type=Path)
    args = parser.parse_args(argv)
    if args.cmd == "hook":
        return hook_entry(args.event, process_start() if __name__ == "__main__" else time.monotonic())
    if args.cmd == "defer":
        try:
            defer(args.project, args.version)
            return 0
        except (OSError, ValueError, subprocess.SubprocessError) as error:
            print(f"Deferral not recorded: {error}", file=sys.stderr)
            return 1
    if args.cmd == "adoption-status":
        return adoption_status(args.project, args.revision, args.paths)
    if args.cmd == "check-sources":
        root = dockit_project(args.project) if args.project else None
        if args.project and (not root or not (root / ".dockit-enabled").is_file()):
            print("Unverified. Resolve the project and its adoption marker before proposing an update.")
            return 1
        return check_published_toolkits(project=root)
    if args.cmd == "refresh-sources":
        return refresh_sources(args.apply)
    install = args.cmd == "install"
    if not args.claude_settings and not args.codex_config:
        parser.error("give at least one --claude-settings or --codex-config")
    status = 0
    if install:
        record_install()  # before any hook can activate, so a partial failure keeps the grace window
    with install_lock():
        for fn, paths in ((edit_claude, args.claude_settings), (edit_codex, args.codex_config)):
            for path in paths:
                try:
                    print(fn(path, install))
                except (ConfigChanged, ValueError, UnicodeDecodeError, tomllib.TOMLDecodeError) as exc:
                    print(f"ERROR: {path}: {exc}", file=sys.stderr)
                    status = 1
    return status


if __name__ == "__main__":
    sys.dont_write_bytecode = True
    sys.exit(main(sys.argv[1:]))
