# Project pre-push gates

LLM-DocKit supplies a portable Git hook and an installer. The project owns the
policy in `scripts/project-pre-push-gate.sh`; ForgeOS may supply that policy for
cross-project platform precedence. The hook does not decide whether a review is
independent or whether an owner receipt is valid.

The hook runs only when a push updates `refs/heads/main` or
`refs/heads/master`. It invokes the committed gate once for each default-branch
ref, passing that ref's four-field Git tuple on stdin and the remote name and
URL as arguments. It runs from the project root. The project gate must check
the proposed commit OID and remote identity and fail closed for absent or
stale evidence. The hook requires a clean checkout whose `HEAD` is the
proposed OID, so a gate or helper cannot read unstaged/untracked work. A failed gate
must return nonzero, which makes the Git push fail before transfer.
The DocKit hook itself refuses malformed ref lines, non-commit source OIDs and
deletion of `main` or `master`.

A project opts in by committing `scripts/project-pre-push-gate.sh` and
`docs/llm/PROJECT_PRE_PUSH_GATE_REQUIRED`. The latter may be a short note
naming the owner policy. The hook reads marker and gate presence from both the
proposed and previous remote commits. It refuses to decide if the remote commit
is not available locally; fetch first. Deleting the marker or gate in a later
commit therefore does not silently disable the hook. It executes the regular
file gate blob from the proposed commit, capped at 16 KiB, and rejects CR
bytes. Add `scripts/project-pre-push-gate.sh text eol=lf` to the adopter's
`.gitattributes`. Installing with `--require-gate` pins the gate blob from
`HEAD` in checkout-local Git config and sets `dockit.prePushRequired=true`;
review and commit the gate before installation. A changed gate needs an
explicitly reviewed reinstallation before its first push.

When this opt-in marker exists, `bump-version.sh` prepends the current
`doc-version` marker to `docs/llm/HANDOFF.md` instead of replacing historical
markers. The old HANDOFF remains a byte-exact suffix, including CRLF when
present. An existing HANDOFF may have status above its old marker; the bump
preserves that layout as historical bytes. Agents must add the new current
status block below the new first-line marker and above the preserved history,
and keep review evidence traceable; the version bump alone does not
write a current handoff.
If the project enforces singleton current-state or Trace anchors, declare
`handoff_history_boundary` in `.dockit-config.yml` and place that exact
delimiter after the new closed active block and before the unchanged old
HANDOFF. A missing or misplaced delimiter fails validation. Source review
still checks the old bytes as an exact suffix.

Install or verify in each clone that publishes this project:

```sh
sh scripts/dockit-install-pre-push-hook.sh --require-gate
sh scripts/dockit-install-pre-push-hook.sh --check --require-gate
```

The installer refuses to overwrite an unmanaged existing `pre-push` hook or
to edit a configured `core.hooksPath` directory. `--check` requires both exact
bytes, executable mode and its installed blob pin; reinstalling restores the
executable bit. The installer refuses symlink sources and targets. Resolve
those cases by composing the existing hook explicitly and testing the actual
Git push. Syncing DocKit source files does not install a Git hook. A stale
hook is detected by `--check`; re-run the installer after a reviewed update.

This is a local publication guard. Git hooks can be omitted on another clone,
disabled with `--no-verify` or `core.hooksPath`, or bypassed by a direct remote
API. Record installation coverage per publishing host and never claim
server-enforced protection from a local hook. CI triggered by `push` detects
issues after publication; it is not a substitute for this pre-publication
check. Do not create a temporary branch or PR solely to satisfy this hook.
