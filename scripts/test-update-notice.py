#!/usr/bin/env python3
"""Tests for dockit-update-notice.py. Fixtures live in one self-removing temp dir."""

from __future__ import annotations

import json
import os
import shlex
import shutil
import subprocess
import sys
import tempfile
import tomllib
from pathlib import Path

SOURCE = Path(__file__).resolve().parent / "dockit-update-notice.py"
FAILS = 0


def check(name: str, cond: bool, detail: str = "") -> None:
    global FAILS
    print(f"{'PASS' if cond else 'FAIL'}: {name}{'' if cond else ' -- ' + detail[:400]}")
    FAILS += 0 if cond else 1


def main() -> int:
    tmp = Path(tempfile.mkdtemp(prefix="dockit-notice-test-"))
    try:
        root = tmp / "dock it"  # space: commands must be quoted
        (root / "scripts").mkdir(parents=True)
        script = root / "scripts" / "dockit-update-notice.py"
        shutil.copy2(SOURCE, script)
        version = root / "VERSION"
        version.write_text("1.0.0\n")
        proj = tmp / "proj"
        (proj / ".git" / ".dockit").mkdir(parents=True)
        (proj / "LLM_START_HERE.md").write_text("x\n")
        (proj / ".dockit-enabled").write_text("")
        (proj / ".git" / ".dockit" / "state.yml").write_text("template_version: 0.9.0\n")
        plain = tmp / "plain"
        plain.mkdir()
        env = dict(os.environ, XDG_STATE_HOME=str(tmp / "state"), GIT_CEILING_DIRECTORIES=str(tmp))
        state = tmp / "state" / "LLM-DocKit" / "update-notice.json"

        def run(*args: str, data: str = "", extra: dict | None = None, cwd: Path = tmp) -> subprocess.CompletedProcess:
            return subprocess.run([sys.executable, "-I", str(script), *args], input=data,
                                  capture_output=True, text=True, env={**env, **(extra or {})}, cwd=cwd)

        def hook(event: str, session: str, cwd: Path, raw: str | None = None, run_cwd: Path = tmp, **kw) -> str:
            data = raw if raw is not None else json.dumps({"session_id": session, "cwd": str(cwd)})
            r = run("hook", "--event", event, data=data, cwd=run_cwd, **kw)
            check(f"hook {event} exits 0", r.returncode == 0, r.stderr)
            return r.stdout

        # A fresh session reports lag already present in an adopted checkout.
        check("start reports existing adoption lag", "checkout at 0.9.0" in hook("start", "s1", proj))
        check("same version prompt silent", hook("prompt", "s1", proj) == "")
        mtime = state.stat().st_mtime_ns
        hook("prompt", "s1", proj)
        check("unchanged prompt does not rewrite state", state.stat().st_mtime_ns == mtime)

        # Missing baseline without an install record: silent (no false notice).
        check("unseen session outside grace silent", hook("prompt", "nobase", proj) == "")

        # Change, then recurring SessionStart (resume/compact) must not consume it.
        version.write_text("1.1.0\n")
        resumed = json.dumps({"session_id": "s1", "cwd": str(proj), "source": "resume"})
        resumed_notice = hook("start", "s1", proj, raw=resumed)
        check("resume checks template and published-source freshness",
              "checkout at 0.9.0" in resumed_notice and "could not be verified" in resumed_notice,
              resumed_notice)
        out = hook("prompt", "s1", proj)
        check("notice survives recurring SessionStart", "from 1.0.0 to 1.1.0" in out, out)
        check("reload command quoted", "'" in out and "dockit-bootstrap-context.sh' --human --project" in out, out)
        check("template lag reported without syncing", "at 0.9.0" in out and "operator-gated" in out, out)
        check("notice fires once", hook("prompt", "s1", proj) == "")

        def git(path: Path, *args: str) -> str:
            executable = "/usr/bin/git" if sys.platform.startswith("linux") else "git"
            result = subprocess.run([executable, "-C", str(path), *args], env=env,
                                    check=True, capture_output=True, text=True)
            return result.stdout.strip()

        git(root, "init", "-qb", "main")
        managed = "scripts/dockit-leftovers.py"
        (root / "dockit-sync-manifest.yml").write_text(f"schema_version: 1\nfiles:\n- path: {managed} strategy: copy\n")
        (root / managed).write_text("approved\n")
        git(root, "add", "dockit-sync-manifest.yml", managed, "VERSION")
        git(root, "-c", "user.name=Test", "-c", "user.email=test@example.invalid", "commit", "-qm", "approved")
        pin = git(root, "rev-parse", "HEAD")
        git(root, "update-ref", "refs/remotes/origin/main", pin)
        linked = tmp / "linked"
        git(root, "worktree", "add", "--detach", str(linked), pin)
        (linked / "LLM_START_HERE.md").write_text("x\n")
        (linked / ".dockit-enabled").touch()
        git_dir = Path(git(linked, "rev-parse", "--absolute-git-dir"))
        (git_dir / ".dockit").mkdir()
        (git_dir / ".dockit" / "state.yml").write_text("template_version: 0.8.0\n")
        check("start reads the actual linked checkout's state", "checkout at 0.8.0" in hook("start", "linked", linked))
        status = ("adoption-status", "--project", str(linked), "--revision", pin, managed)
        check("pinned managed helper bytes read back", run(*status).returncode == 0)
        (linked / managed).write_text("local edit\n")
        stale = run(*status)
        check("local managed edit remains stale and intact", stale.returncode == 3
              and json.loads(stale.stdout)["stale"] == [managed]
              and (linked / managed).read_text() == "local edit\n", stale.stdout)
        check("outside-manifest paths rejected", run(*status, "VERSION").returncode == 1)

        sync = root / "scripts" / "dockit-sync.sh"
        shutil.copy2(SOURCE.with_name(sync.name), sync)
        adoption = sync.with_name("dockit-adoption.py")
        shutil.copy2(SOURCE.with_name(adoption.name), adoption)
        git(root, "add", sync.as_posix(), adoption.as_posix())
        (root / managed).write_text("new approved\n")
        git(root, "add", managed)
        git(root, "-c", "user.name=Test", "-c", "user.email=test@example.invalid", "commit", "-qm", "upgrade")
        newer = git(root, "rev-parse", "HEAD")
        git(root, "update-ref", "refs/remotes/origin/main", newer)
        sync_options = ("--pinned-copy", pin, newer, "--project", str(linked), "--only", managed)

        def pinned_sync(mode: str) -> subprocess.CompletedProcess:
            return subprocess.run(["sh", str(sync), mode, *sync_options], env=env, capture_output=True, text=True)

        conflict = pinned_sync("--apply")
        check("pinned sync protects local managed edits", conflict.returncode != 0
              and (linked / managed).read_text() == "local edit\n", conflict.stdout + conflict.stderr)
        (linked / managed).write_text("approved\n")
        dry = pinned_sync("--dry-run")
        check("pinned sync dry run leaves old bytes in place", dry.returncode == 0
              and (linked / managed).read_text() == "approved\n", dry.stdout + dry.stderr)
        applied = pinned_sync("--apply")
        check("pinned sync applies the approved copy", applied.returncode == 0
              and (linked / managed).read_text() == "new approved\n", applied.stdout + applied.stderr)
        check("pinned adopted bytes read back", run("adoption-status", "--project", str(linked),
                                                    "--revision", newer, managed).returncode == 0)

        # Non-DocKit prompt must not consume the change.
        hook("start", "s2", proj)
        version.write_text("1.2.0\n")
        check("non-DocKit prompt silent", hook("prompt", "s2", plain) == "")
        out = hook("prompt", "s2", proj)
        check("notice delivered back in DocKit project", "from 1.1.0 to 1.2.0" in out, out)

        # Install grace: pre-install sessions get one honestly worded notice.
        claude = tmp / "settings.json"
        claude.write_text(json.dumps({"model": "x", "hooks": {
            "SessionStart": [{"hooks": [{"type": "command", "command": "other"}]}]}}, indent=2) + "\n")
        os.chmod(claude, 0o640)
        r = run("install", "--claude-settings", str(claude))
        check("install exits 0", r.returncode == 0, r.stderr)
        out = hook("prompt", "pre-install", proj)
        check("pre-install session notified as may-be-older", "may be older" in out and "changed from" not in out, out)
        check("pre-install session then silent", hook("prompt", "pre-install", proj) == "")
        check("malformed input silent", hook("prompt", "", proj, raw="not json") == "")

        # Relative XDG_STATE_HOME is ignored (no state inside the project).
        fake_home = tmp / "home"
        fake_home.mkdir()
        hook("start", "rel", proj, extra={"XDG_STATE_HOME": "relative-state", "HOME": str(fake_home)}, run_cwd=proj)
        check("relative XDG ignored", not (proj / "relative-state").exists()
              and (fake_home / ".local" / "state" / "LLM-DocKit" / "update-notice.json").exists())

        # Claude: keep foreign siblings, mode, idempotency, exact removal.
        cdata = json.loads(claude.read_text())
        check("claude keeps foreign hook", cdata["hooks"]["SessionStart"][0]["hooks"][0]["command"] == "other")
        check("claude mode preserved", (claude.stat().st_mode & 0o777) == 0o640)
        before = claude.read_text()
        r = run("install", "--claude-settings", str(claude))
        check("claude install idempotent", claude.read_text() == before and "unchanged" in r.stdout, r.stdout)
        cdata = json.loads(claude.read_text())
        cdata["hooks"]["UserPromptSubmit"][0]["hooks"].append({"type": "command", "command": "sibling"})
        claude.write_text(json.dumps(cdata, indent=2) + "\n")
        run("uninstall", "--claude-settings", str(claude))
        cdata = json.loads(claude.read_text())
        check("claude uninstall keeps sibling handler",
              cdata["hooks"]["UserPromptSubmit"] == [{"hooks": [{"type": "command", "command": "sibling"}]}], json.dumps(cdata))
        check("claude uninstall removes owned", "dockit-update-notice" not in claude.read_text())
        backups = list(tmp.glob("settings.json.bak.*"))
        check("unique backups per write", len(backups) == 2 and len({b.name for b in backups}) == 2, str(backups))

        # Codex: round trip, foreign tables inside the block, trust table between events.
        codex = tmp / "config.toml"
        original = '[features]\nhooks = true\n\n[hooks.state]\n\n[hooks.state."a:session_start:0:0"]\nenabled = true\n'
        codex.write_text(original)
        run("install", "--codex-config", str(codex))
        tomllib.loads(codex.read_text())
        check("codex block appended", "UserPromptSubmit.hooks" in codex.read_text())
        before = codex.read_text()
        r = run("install", "--codex-config", str(codex))
        check("codex install idempotent", codex.read_text() == before and "unchanged" in r.stdout, r.stdout)
        run("uninstall", "--codex-config", str(codex))
        check("codex round trip byte-identical", codex.read_text() == original, codex.read_text())

        run("install", "--codex-config", str(codex))
        text = codex.read_text()
        text = text.replace("[[hooks.UserPromptSubmit]]",
                            '[hooks.state."b:user_prompt_submit:0:0"]\nenabled = true\n\n[[hooks.UserPromptSubmit]]', 1)
        text = text.replace("# --- LLM-DocKit Codex update-notice hooks: END ---",
                            '[[hooks.UserPromptSubmit]]\n\n[[hooks.UserPromptSubmit.hooks]]\ntype = "command"\ncommand = "foreign"\n'
                            "# --- LLM-DocKit Codex update-notice hooks: END ---")
        codex.write_text(text)
        run("install", "--codex-config", str(codex))
        parsed = tomllib.loads(codex.read_text())
        cmds = [h["command"] for g in parsed["hooks"]["UserPromptSubmit"] for h in g["hooks"]]
        check("codex reinstall does not duplicate", sum("dockit-update-notice" in c for c in cmds) == 1, str(cmds))
        run("uninstall", "--codex-config", str(codex))
        parsed = tomllib.loads(codex.read_text())
        cmds = [h["command"] for g in parsed.get("hooks", {}).get("UserPromptSubmit", []) for h in g["hooks"]]
        check("codex uninstall keeps foreign handler", cmds == ["foreign"], str(cmds))
        check("codex uninstall keeps trust table between events",
              "b:user_prompt_submit:0:0" in parsed["hooks"]["state"], codex.read_text())
        check("codex uninstall leaves no markers", "update-notice hooks" not in codex.read_text())
        check("no temp files left", not list(tmp.glob(".*dockit-tmp*")))

        # Uninstall never creates absent targets.
        r = run("uninstall", "--claude-settings", str(tmp / "absent.json"), "--codex-config", str(tmp / "absent.toml"))
        check("uninstall skips absent targets", not (tmp / "absent.json").exists() and not (tmp / "absent.toml").exists(), r.stdout)


        # Round-2 cases. Grace: a no-op reinstall keeps installed_at; resume/outside stay eligible.
        meta_before = json.loads(state.read_text())["__meta__"]
        run("install", "--claude-settings", str(claude))
        check("reinstall keeps install time", json.loads(state.read_text())["__meta__"] == meta_before)
        data = json.dumps({"session_id": "pre-resume", "cwd": str(proj), "source": "resume"})
        resumed_notice = hook("start", "pre-resume", proj, raw=data)
        check("pre-install resume checks freshness without moving its baseline",
              "could not be verified" in resumed_notice and "may be older" not in resumed_notice,
              resumed_notice)
        check("pre-install outside DocKit silent", hook("prompt", "pre-resume", plain) == "")
        out = hook("prompt", "pre-resume", proj)
        check("pre-install resume still notified later", "may be older" in out, out)
        data = json.dumps({"session_id": "fresh", "cwd": str(proj), "source": "startup"})
        hook("start", "fresh", proj, raw=data)
        check("fresh session after install silent", hook("prompt", "fresh", proj) == "")

        # A notice that fails to build stays eligible: unreadable optional metadata must not block it.
        hook("start", "utf", proj)
        (proj / ".git" / ".dockit" / "state.yml").write_bytes(b"template_version: \xff\xfe\n")
        version.write_text("1.3.0\n")
        out = hook("prompt", "utf", proj)
        check("notice delivered despite bad template metadata", "to 1.3.0" in out, out)
        (proj / ".git" / ".dockit" / "state.yml").write_text("template_version: 0.9.0\n")

        # Codex formatting variants: inline comments, compact '=', commented headers.
        codex2 = tmp / "fmt.toml"
        codex2.write_text("[features]\nhooks = true\n")
        run("install", "--codex-config", str(codex2))
        t = codex2.read_text().replace("command = ", "command=").replace("timeout = 5", "timeout = 5 # mine")
        t = t.replace("[[hooks.UserPromptSubmit.hooks]]", "[[hooks.UserPromptSubmit.hooks]] # handler")
        t += '\n[[hooks.UserPromptSubmit]] # foreign parent\n\n[[ hooks.UserPromptSubmit.hooks ]] # foreign\ntype = "command"\ncommand = "foreign2"\n'
        codex2.write_text(t)
        r = run("install", "--codex-config", str(codex2))
        parsed = tomllib.loads(codex2.read_text())
        cmds = [h["command"] for g in parsed["hooks"]["UserPromptSubmit"] for h in g["hooks"]]
        check("reformatted owned handler not duplicated", sum("dockit-update-notice" in c for c in cmds) == 1, r.stderr + str(cmds))
        run("uninstall", "--codex-config", str(codex2))
        parsed = tomllib.loads(codex2.read_text())
        ups = parsed["hooks"]["UserPromptSubmit"]
        check("foreign handler keeps array structure", isinstance(ups, list) and [h["command"] for g in ups for h in g["hooks"]] == ["foreign2"], str(ups))
        check("no owned handler left", "dockit-update-notice" not in codex2.read_text())

        # Permissions under restrictive and permissive umasks, and symlinked settings.
        for umask, mode in ((0o022, 0o600), (0o077, 0o640)):
            f = tmp / f"perm-{mode:o}.json"
            f.write_text("{}\n")
            os.chmod(f, mode)
            subprocess.run(["sh", "-c", f"umask {umask:o}; exec \"$@\"", "sh", sys.executable, "-I", str(script),
                            "install", "--claude-settings", str(f)], env=env, capture_output=True)
            bak = next(tmp.glob(f"perm-{mode:o}.json.bak.*"))
            check(f"mode {mode:o} kept under umask {umask:o}", (f.stat().st_mode & 0o777) == mode
                  and (bak.stat().st_mode & 0o777) == mode, f"{f.stat().st_mode:o} {bak.stat().st_mode:o}")
        real_target = tmp / "backing.json"
        real_target.write_text("{}\n")
        link = tmp / "link.json"
        link.symlink_to(real_target)
        run("install", "--claude-settings", str(link))
        check("symlink preserved and target edited", link.is_symlink() and "dockit-update-notice" in real_target.read_text())


        # Round-3 cases.
        q = tmp / "quoted.toml"
        q.write_text('[features]\nhooks = true\nwhen = 2026-11-27T00:00:00Z\n\n[hooks.state."t"]\nenabled = true\n')
        r1 = run("install", "--codex-config", str(q))
        t = q.read_text().replace("[[hooks.SessionStart.hooks]]", '[[hooks."SessionStart".hooks]]')
        q.write_text(t)
        r2 = run("install", "--codex-config", str(q))
        r3 = run("uninstall", "--codex-config", str(q))
        check("quoted keys and TOML datetimes handled", r1.returncode == r2.returncode == r3.returncode == 0
              and "dockit-update-notice" not in q.read_text(), r1.stderr + r2.stderr + r3.stderr)
        inline = tmp / "inline.toml"
        cmd = json.dumps(f"python3 -I {shlex.quote(str(script))} hook --event prompt")
        inline.write_text(f'[hooks]\nUserPromptSubmit = [{{hooks = [{{type = "command", command = {cmd}}}]}}]\n')
        r = run("uninstall", "--codex-config", str(inline))
        check("inline owned hook refused, not silently kept", r.returncode == 1 and "by hand" in r.stderr, r.stdout + r.stderr)
        def counts(data: dict) -> list[int]:
            hooks = data.get("hooks", {})
            return [sum("dockit-update-notice" in h.get("command", "") for g in hooks.get(k, []) for h in g["hooks"])
                    for k in ("SessionStart", "UserPromptSubmit")]

        def strip_empty(data: dict) -> dict:
            hooks = {k: v for k, v in data.get("hooks", {}).items() if v}
            return {**{k: v for k, v in data.items() if k != "hooks"}, **({"hooks": hooks} if hooks else {})}

        for i, case in enumerate(({"hooks": {}}, {"hooks": {"SessionStart": []}}, {"hooks": {"UserPromptSubmit": []}})):
            empty = tmp / f"empty{i}.json"
            empty.write_text(json.dumps(case) + "\n")
            r1 = run("install", "--claude-settings", str(empty))
            after = json.loads(empty.read_text())
            r2 = run("uninstall", "--claude-settings", str(empty))
            check(f"claude empty container case {i}", r1.returncode == 0 and counts(after) == [1, 1] and r2.returncode == 0
                  and strip_empty(json.loads(empty.read_text())) == strip_empty(case), r1.stderr + r2.stderr + empty.read_text())
        for i, body in enumerate(("[hooks]\n", "[hooks]\nSessionStart = []\n", "[hooks]\nUserPromptSubmit = [] # x\nSessionStart = []\n")):
            etoml = tmp / f"empty{i}.toml"
            etoml.write_text(body)
            r1 = run("install", "--codex-config", str(etoml))
            after = tomllib.loads(etoml.read_text())
            r2 = run("uninstall", "--codex-config", str(etoml))
            check(f"codex empty container case {i}", r1.returncode == 0 and counts(after) == [1, 1] and r2.returncode == 0
                  and "dockit-update-notice" not in etoml.read_text(), r1.stderr + r2.stderr + etoml.read_text())
        sys.path.insert(0, str(script.parent))
        import importlib.util
        spec = importlib.util.spec_from_file_location("notice_mod", script)
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        try:
            mod.verify({"hooks": {"state": {"x": {"enabled": True}}}}, {"hooks": {"state": {"x": {"enabled": 1}}}}, False)
            check("verify is type-sensitive", False)
        except ValueError:
            check("verify is type-sensitive", True)


        # Timeouts are advisory. A hung reader must not leave a helper alive.
        import contextlib
        import io
        import time
        from unittest.mock import patch

        stalled = tmp / "stalled"
        stalled.mkdir()
        (stalled / "git").write_text("#!/bin/sh\n(sleep 1 && echo leaked >\"$LEAK\") &\nwait\n")
        (stalled / "git").chmod(0o700)
        leak = tmp / "leaked"
        with patch.dict(os.environ, PATH=str(stalled) + ":" + os.environ["PATH"],
                        LEAK=str(leak), XDG_STATE_HOME=str(tmp / "budget")):
            def timed_hook(cwd, source="startup"):
                msg = json.dumps(dict(session_id="test-budget", cwd=str(cwd), source=source))
                started = time.monotonic()
                with patch.object(sys, "stdin", io.StringIO(msg)), contextlib.redirect_stdout(io.StringIO()) as buf:
                    result = mod.main(["hook", "--event", "start"])
                return result, time.monotonic() - started, buf.getvalue()

            with patch.object(mod, "HOOK_BUDGET", 0.18):
                rc, elapsed, out = timed_hook(proj)
                check("a hung Git process triggers the manual route", rc == 0 and elapsed < 5
                      and "unverified" in out and "check-sources --project" in out)
            time.sleep(1.1)
            check("the timed-out child group is gone", not leak.exists())

        with patch.dict(os.environ, HOME=str(tmp / "fake-launcher")):
            wrapper = Path.home() / ".local/bin/git"
            wrapper.parent.mkdir(parents=True)
            wrapper.write_text("#!/bin/sh\nexit 1\n")
            wrapper.chmod(0o700)
            helper = Path.home() / ".local/libexec/home-infra/dev-git.py"
            helper.parent.mkdir(parents=True)
            helper.write_text("# disposable policy")
            with patch.dict(os.environ, PATH=str(wrapper.parent) + ":" + os.environ["PATH"]):
                mod.read_git.cache_clear()
                check("unrecognized Git launchers stay on PATH", mod.read_git() == "git")
                if os.access("/usr/bin/git", os.X_OK):
                    with patch.object(mod, "DEV_GIT_LAUNCHER", mod.hashlib.sha256(wrapper.read_bytes()).hexdigest()), \
                            patch.object(mod, "DEV_GIT_POLICY", mod.hashlib.sha256(helper.read_bytes()).hexdigest()):
                        mod.read_git.cache_clear()
                        check("matching launcher and policy enable native reads", mod.read_git() == "/usr/bin/git")
                        helper.write_text("# changed policy")
                        mod.read_git.cache_clear()
                        check("changed policy disables native reads", mod.read_git() == "git")
                mod.read_git.cache_clear()
        check("hook fast path rejects writes", not mod.hook_read(("fetch", "origin"))
              and not mod.hook_read(("show", "HEAD:VERSION")))

        # Only a well-identified commit on the actual main branch counts.
        def reference(name, letter):
            return dict(nameWithOwner="cdelalama/" + name, ref=dict(
                name="main", prefix="refs/heads/", target=dict(__typename="Commit", oid=letter * 40)))

        def read_pair(payload):
            with patch.dict(os.environ, GH_HOST="invalid", GH_DEBUG="api", GITHUB_TOKEN="fixture",
                            GIT_CONFIG_GLOBAL="stray"), patch.object(
                    mod, "read_command", return_value=json.dumps(payload).encode()) as read:
                result = mod.github_heads()
                cmd, _, runtime = read.call_args.args
                assert cmd == ["/usr/bin/gh", "api", "--hostname", "github.com", "graphql",
                               "-f", "query=" + mod.GITHUB_MAINS]
                assert read.call_args.kwargs["cwd"] == mod.DOCKIT_ROOT
                assert not {"GH_HOST", "GH_DEBUG", "GITHUB_TOKEN", "GIT_CONFIG_GLOBAL"}.intersection(runtime)
                assert runtime["GH_PROMPT_DISABLED"] == "1"
                return result

        refs = dict(dockit=reference("LLM-DocKit", "a"), forgeos=reference("forgeos", "b"))
        check("both exact main commit IDs in one fixed read",
              read_pair(dict(data=refs)) == {"LLM-DocKit": "a" * 40, "ForgeOS": "b" * 40})
        for path, value in [(("nameWithOwner",), "other/LLM-DocKit"),
                            (("ref", "name"), "master"), (("ref", "prefix"), "refs/tags/"),
                            (("ref", "target", "oid"), "abc"), (("ref", "target", "__typename"), "Tag")]:
            altered = json.loads(json.dumps(refs))
            item = altered["dockit"]
            for field in path[:-1]:
                item = item[field]
            item[path[-1]] = value
            check("reject incorrect " + ".".join(path), read_pair(dict(data=altered)) == {"ForgeOS": "b" * 40})
        check("partial errors isolate the affected toolkit",
              read_pair(dict(data=refs, errors=[{"path": ["forgeos", "ref"]}])) == {"LLM-DocKit": "a" * 40})
        check("unattributed API errors never verify a release",
              not read_pair(dict(data=refs, errors=[{}])) and not read_pair(None))
        with patch.object(mod, "read_command", side_effect=subprocess.TimeoutExpired("test", 0.1)):
            check("GitHub timeouts do not establish any revision", not mod.github_heads())
        with patch.object(mod, "DOCKIT_ROOT", Path.home() / "src/LLM-DocKit"), \
                patch.object(mod, "read_git", return_value="/usr/bin/git"), \
                patch.object(mod.shutil, "which", return_value="/usr/bin/gh"), \
                patch.object(mod, "github_heads", return_value={}) as fetch_pair, \
                mod.ThreadPoolExecutor(max_workers=2) as pool:
            specs = mod.toolkits()
            check("manual route remains on Git", mod.shared_read(specs, pool) is None)
            with patch.object(mod, "HOOK_DEADLINE", time.monotonic() + 2):
                with patch.object(mod, "require_approved_origin", side_effect=ValueError("alternate origin")):
                    check("paired API read cannot bypass a changed origin",
                          mod.shared_read(specs, pool) is None and not fetch_pair.called)
                with patch.object(mod, "require_approved_origin") as origin:
                    job = mod.shared_read(specs, pool)
                    if Path("/usr/bin/gh").resolve() == Path("/usr/bin/gh"):
                        check("paired read first verifies both origins",
                              job is not None and job.result() == {} and origin.call_count == 2 and fetch_pair.call_count == 1)
        with patch.object(mod, "_IMPORT_TIME", time.monotonic() - 0.5):
            check("the budget includes startup", mod.process_start() <= mod._IMPORT_TIME)
        with patch.object(Path, "read_bytes", side_effect=OSError("no proc")):
            check("clock fallback is portable", mod.process_start() == mod._IMPORT_TIME)

        with tempfile.TemporaryDirectory(prefix="notice source ", dir=tmp) as path:
            base = Path(path)
            donor, main, project = base / "remote", base / "primary", base / "project with spaces"
            for repo in (donor, project):
                repo.mkdir()
                git(repo, "init", "-qb", "main")
                git(repo, "config", "user.name", "Toolkit test")
                git(repo, "config", "user.email", "toolkit@example.invalid")
            (donor / "VERSION").write_text("2.0.0\n")
            git(donor, "add", ".")
            git(donor, "commit", "-qm", "approved")
            git(base, "clone", "-q", str(donor), str(main))
            (main / "scripts").mkdir()
            checker = SOURCE.with_name("dockit-adoption.py")
            shutil.copyfile(checker, main / "scripts" / checker.name)
            record = dict(schema=1, mode="full", version="1.0.0", source="a" * 40,
                          owner_files=[], excluded_sections=[], managed_sha256="b" * 64)
            (project / "LLM_START_HERE.md").write_text("test\n")
            (project / ".dockit-enabled").touch()
            receipt = project / ".dockit-version.json"
            receipt.write_text(json.dumps(record))
            git(project, "add", ".")
            git(project, "commit", "-qm", "adopt")
            linked_project = base / "other checkout"
            git(project, "worktree", "add", "-q", "--detach", str(linked_project), "HEAD")
            (project / "docs").mkdir()
            spec = ("LLM-DocKit", main, str(donor))
            missing = ("ForgeOS", base / "missing", "unknown")
            with patch.dict(os.environ, XDG_STATE_HOME=str(base / "private")), \
                    patch.object(mod, "DOCKIT_ROOT", main), \
                    patch.object(mod, "SCRIPT", main / "scripts" / SOURCE.name), \
                    patch.object(mod, "toolkits", lambda: (spec, missing)):
                offer = "¿Actualizo DocKit de 1.0.0 a 2.0.0"
                rc, elapsed, out = timed_hook(project / "docs")
                check("verified lag prompts despite unavailable ForgeOS",
                      rc == 0 and elapsed < 5 and offer in out and "already approved" in out
                      and "ForgeOS:" in out and json.loads(receipt.read_text()) == record, out)
                with mod.State():
                    rc, elapsed, out = timed_hook(project)
                    check("busy lock is bounded and never grants a decision",
                          rc == 0 and elapsed < 5 and "unverified" in out and offer not in out, out)
                with mod.State(), patch.object(mod, "check_published_toolkits", side_effect=lambda **kw: print("offered")):
                    check("a later lock failure cannot retract a delivered result",
                          timed_hook(project)[2] == "offered\n")
                    check("a known non-project gets no lock warning", timed_hook(plain)[2] == "")
                (main / "VERSION").write_text("3.0.0\n")
                out = timed_hook(project)[2]
                check("uncommitted toolkit VERSION cannot authorize an offer",
                      "¿Actualizo" not in out and "unverified" in out and "central source is current" not in out)
                (main / "VERSION").write_text("2.0.0\n")
                git(main, "config", "url." + str(base / "elsewhere") + ".insteadOf", str(donor))
                out = timed_hook(project)[2]
                check("a rewritten effective origin is unverified",
                      offer not in out and "unverified" in out and "central source is current" not in out)
                git(main, "config", "--unset-all", "url." + str(base / "elsewhere") + ".insteadOf")
                git(main, "remote", "set-url", "origin", str(base / "elsewhere"))
                out = timed_hook(project)[2]
                check("a different configured origin is unverified", offer not in out and "unverified" in out)
                git(main, "remote", "set-url", "origin", str(donor))
                mod.defer(project, "2.0.0")
                out = timed_hook(linked_project, "resume")[2]
                check("resume respects an explicit per-clone release deferral",
                      offer not in out and "deferred for the clone" in out)
                (donor / "VERSION").write_text("2.1.0\n")
                git(donor, "commit", "-qam", "newer")
                out = timed_hook(project)[2]
                check("remote ahead of central checkout precludes offer",
                      "¿Actualizo" not in out and "unverified" in out and "differs from GitHub" in out)
                git(main, "pull", "--ff-only")
                with contextlib.redirect_stdout(io.StringIO()) as buf, patch.object(mod, "toolkits", lambda: (spec,)):
                    status = mod.main(["check-sources", "--project", str(project)])
                check("manual route offers and signals a newer release",
                      status == 3 and "¿Actualizo DocKit de 1.0.0 a 2.1.0" in buf.getvalue())
                with patch.object(mod, "toolkit_status", lambda: ("", ["unknown source"])), \
                        contextlib.redirect_stdout(io.StringIO()) as output:
                    mod.emit_toolkit_notice("test-budget")
                    mod.emit_toolkit_notice("test-budget")
                check("failure warning is shown once", output.getvalue().count("unknown source") == 1)
                with mod.State() as st:
                    check("failed comparison is not saved", "toolkits/test-budget" not in st.data)

            # A project hook sees the declared root even from another directory.
            settings = json.loads((SOURCE.parents[1] / ".claude/settings.json").read_bytes())
            (project / "scripts").mkdir()
            for item, name, mode in zip(settings["hooks"]["SessionStart"][0]["hooks"],
                                        ("bootstrap-context", "session-gate"), ("--json", "--start")):
                helper = project / "scripts" / ("dockit-" + name + ".sh")
                helper.write_text('test "$1" = "$MODE" && test "$2" = "--project" && '
                                  'test "$3" = "$CLAUDE_PROJECT_DIR" && echo received\n')
                result = subprocess.run(["sh", "-c", item["command"]], cwd=project / "docs", capture_output=True,
                                        env={**env, "CLAUDE_PROJECT_DIR": str(project), "MODE": mode})
                check(name + " is rooted even with spaces",
                      result.returncode == 0 and result.stdout == b"received\n" and item["timeout"] == 15)

        # A published source update is safe to apply only to the clean primary.
        with tempfile.TemporaryDirectory(prefix="toolkit-refresh-", dir=tmp) as fixture:
            fixture = Path(fixture)
            upstream, central = fixture / "upstream", fixture / "central"
            upstream.mkdir()
            git(upstream, "init", "-qb", "main")
            git(upstream, "config", "user.name", "Toolkit test")
            git(upstream, "config", "user.email", "toolkit@example.invalid")
            (upstream / "VERSION").write_text("1.0.0\n")
            (upstream / "scripts").mkdir()
            (upstream / "scripts" / "task-workspace.py").write_text("old helper\n")
            git(upstream, "add", ".")
            git(upstream, "commit", "-qm", "initial")
            old = git(upstream, "rev-parse", "HEAD")
            git(fixture, "clone", "-q", str(upstream), str(central))
            (upstream / "VERSION").write_text("2.0.0\n")
            (upstream / "scripts" / "task-workspace.py").write_text("new helper\n")
            git(upstream, "commit", "-qam", "update")
            latest = git(upstream, "rev-parse", "HEAD")
            mock_helper = fixture / "installed-task-workspace.py"
            mock_helper.write_text("old helper\n")
            mod.FORGEOS_HELPER = mock_helper
            mod.toolkits = lambda: (("ForgeOS", central, str(upstream)),)
            check("activation check finds remote drift before fetching",
                  mod.check_published_toolkits() == 3 and git(central, "rev-parse", "HEAD") == old
                  and git(central, "rev-parse", "origin/main") == old)
            check("fetch-only updates the observed ref but preserves the checkout",
                  mod.refresh_sources(False) == 0 and git(central, "rev-parse", "HEAD") == old
                  and git(central, "rev-parse", "origin/main") == latest)
            _, messages = mod.toolkit_status()
            check("notice distinguishes lagging ForgeOS source from the installed helper",
                  len(messages) == 2 and "central source" in messages[0] and "installed task-workspace" in messages[1])
            (central / "VERSION").write_text("local edit\n")
            check("refresh preserves a dirty central checkout",
                  mod.refresh_sources(True) == 0 and git(central, "rev-parse", "HEAD") == old
                  and (central / "VERSION").read_text() == "local edit\n")
            (central / "VERSION").write_text("1.0.0\n")
            check("refresh fast-forwards a clean central checkout",
                  mod.refresh_sources(True) == 0 and git(central, "rev-parse", "HEAD") == latest
                  and mock_helper.read_text() == "old helper\n")
            check("activation check recognizes a current source", mod.check_published_toolkits() == 0)
            _, messages = mod.toolkit_status()
            check("updated source does not imply installed helper activation",
                  len(messages) == 1 and "installed task-workspace" in messages[0])
            git(central, "remote", "set-url", "origin", str(fixture / "unapproved"))
            check("refresh refuses a changed toolkit origin", mod.refresh_sources(True) == 1)
            check("activation check reports unverified for a changed origin",
                  mod.check_published_toolkits() == 1)

        # Partial multi-target failure keeps the grace record.
        st_home = tmp / "state2"
        good = tmp / "good.json"
        good.write_text("{}\n")
        bad = tmp / "bad.toml"
        bad.write_text("not = = toml\n")
        r = run("install", "--claude-settings", str(good), "--codex-config", str(bad), extra={"XDG_STATE_HOME": str(st_home)})
        meta = json.loads((st_home / "LLM-DocKit" / "update-notice.json").read_text()).get("__meta__", {})
        check("partial install keeps grace record", r.returncode == 1 and "installed_at" in meta, r.stderr)

        # Closed stdout must not consume the notice.
        hook("start", "pipe", proj)
        version.write_text("1.4.0\n")
        proc = subprocess.Popen([sys.executable, "-I", str(script), "hook", "--event", "prompt"], stdin=subprocess.PIPE,
                                stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, env=env, cwd=tmp, text=True)
        proc.stdout.close()
        proc.communicate(json.dumps({"session_id": "pipe", "cwd": str(proj)}))
        out = hook("prompt", "pipe", proj)
        check("notice retried after closed stdout", "to 1.4.0" in out, out)

        # Real configs (read-only): simulate on copies, require byte-identical round trip.
        for real in (Path.home() / ".claude" / "settings.json", Path.home() / ".codex" / "config.toml",
                     Path.home() / ".codex-lamanoriega" / "config.toml"):
            if not real.exists():
                continue
            copy = tmp / f"real-{real.parent.name}-{real.name}"
            shutil.copy2(real, copy)
            flag = "--claude-settings" if real.suffix == ".json" else "--codex-config"
            orig = copy.read_bytes()
            r1 = run("install", flag, str(copy))
            r2 = run("uninstall", flag, str(copy))
            check(f"real {real} round trip", r1.returncode == r2.returncode == 0
                  and (copy.read_bytes() == orig or json.loads(copy.read_bytes() or b"{}") == json.loads(orig or b"{}")
                       if real.suffix == ".json" else copy.read_bytes() == orig), r1.stderr + r2.stderr)
    finally:
        shutil.rmtree(tmp)
    check("fixtures removed", not tmp.exists())
    print(f"{'ALL PASS' if FAILS == 0 else f'{FAILS} FAILED'}")
    return 1 if FAILS else 0


if __name__ == "__main__":
    sys.exit(main())
