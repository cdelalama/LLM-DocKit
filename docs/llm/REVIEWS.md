## 2026-12-24 - DocKit 4.34.4 project startup and standalone validation

Codex authored the changes. Independent `claude-opus-5-6` at high
effort reviewed source, operator guidance and supplied results. R62
advised on timing and packaging. R63 flagged the workflow inherited by
new projects. A real scaffold fixture confirmed the issue. Central CI
keeps the executable requirement. New projects retain standalone
validation without the central initializer tests. R64 returned
SOURCE_GO and COMMON_GO for `9985418ba0312b1a859aafab6672b65895bd3f5e` before this receipt.

- Strict capture R63 `44a0abe808a2f3edfe07ae608d0d2b2ba74bb730ecab9f8c6281c36277eccdaf`
- Strict capture R64 `f824daaa4bacb05d09d694cc2ed01f0fce301c457a55d7035fcce75529a7c4a1`
- Owner candidate `61bd2e3979e7b4efff726e27086f2b805c372feb280dcc7eba92872db4be2cda`

The author ran the 161 central validator checks and the scaffold
exercise from this exact tree in a clean fixture. The portable record
identified that fixture commit. The same validator reported 105 passes
standalone and 106 with a non-executable normalizer. These totals include
legacy scaffold skips. Central-only sync tests report SKIP separately.
Missing, non-executable and empty negative fixtures failed as intended.

Ten checkout tests passed, including two added after the eight noted
in the handoff. The initializer now refuses relative host configuration
paths before writing. Its five tests, recovery, adoption, ShellCheck,
Stop and notice checks passed. Slow Stop workers required a repeat
at the same deadline. A slow probe leaves a manual check. Client
activation, individual upgrades and runtime remain separate.

## 2026-12-24 - DocKit 4.34.3 session timing

Independent `claude-opus-5-6` at high effort reviewed this Codex source,
the operator text and supplied evidence. R38 advised on timing after six
of forty DEV entry checks exceeded five seconds. With the Git-only timing
prototype, thirteen of twenty checks needed manual verification. The
paired read needed it once in twenty trials. R39 returned SOURCE_GO and
COMMON_GO on `eb24b191ea30bdc54d495d8c280523ec5e58c5ed` before this receipt.
R39 strict capture
`e6dfb4b6575b2dd064661a2dba906252817e4131c36c1b0e361dabb324be711c`.
Owner source-only packet
`16a8475f6d7339ea9d3c33585ab464aac82804bdf1ceb540fd8e749a0d605273`.

Session and version checks passed. The author verified 133 notice checks,
161 validator tests, 16 adoption tests, 26 recovery tests and the stop and
bootstrap suites. Live delivery requires a separate check on the installed
client. Timing depends on host load, including the time to start Python.
No edited user commands, new trust, adopter or runtime approval.

## 2026-12-24 - DocKit 4.34.2 session entry

Codex authored the changes. Independent `claude-opus-5-6` at high effort
reviewed the supplied changes, checks and operator text. R35 advised on
the five-second deadline. R36 reviewed the initial patch. R37 returned
SOURCE_GO and COMMON_GO for `be0698f05830b526d51e06ca773e71ada53d5d8a` before this
receipt. R37 strict capture
`d52ea78c937687120e772d4ba92e94ebbf665fce6fb0d211824915992cb2a2da`.
Owner source-only packet
`528aac5487f37a80eb4815f5597d163ba26f88c76cd0801be568660b0790c632`.

Session validation passed. The author verified 119 notice checks, 161
validator tests, 16 adoption tests, 26 recovery tests and the bootstrap
and stop suites. One stop fixture exceeded its four-second start window.
The unchanged suite passed on repeat. Report live timing separately.
A verified upgrade
decision remains supervised. Check trusted commands in each client and
preserved files in each project. No adopter, trust or runtime approval.

Keep the pre-commit version-check exit handling, path exclusions and
`update_triggers` evaluation open for separate review. During supervised
adoption inspect project configuration and run the version check directly.

## 2026-12-24 - DocKit 4.34.1 continuity review

Codex authored the fix. Independent `claude-opus-5-6` at high effort
returned SOURCE_GO for tree `d543611fb4cb7c9496f38e87734c5f7d374f06b4` before this
receipt. Round 29 capture
`a55820124ca98c7b7c5aa9ddad8f88714ac68049a8333cbccc3adc5a4a045590`.
Source-only packet
`275a62de17c095b10885f4ea000351dfe9d5e28654543a51922c4dd7215e8f37`.

Session validation passed. All 161 validator tests and 26 recovery tests
passed. The author also tested deletion of a real local record named after
the literal `LLM-DocKit ` qualifier. The check rejected it. Only missing
files named with that qualifier or the suffix `when present` or `if present`
can skip the inferred requirement. Explicit topic routes remain required.
Review covered supplied source and evidence. No client or adopter acceptance.

## 2026-12-23 - DocKit 4.34.0 independent source receipt

Codex authored the changes. Independent reviewer `claude-opus-5-6`
at high effort returned SOURCE_GO in rounds 25 to 27. The final tree before
this receipt was `943d23f5c5aa2ea7a5e9f648583f98696e532a7f`.
The source-only packet was
`d75ad826d4e3a7759ea02c8c7a00c126c9594ef66a25e294a5c4f24ae99adaab`.
Round 27 capture `031442db9f989f441167fff634ad57eb918c169298a9f87a6370ac03019c4c00`.
Round 28 confirmed the outstanding evidence,
capture `21ed67118b12ec0cbce53764c659d18035a6469807d4468e46257674e2094460`.

On that tree, 161 validator tests passed with zero failures. The output has
two additional lines for spacing and the summary. Session validation exited
zero with five warnings. Recovery passed 22 tests and adoption passed 16.
The selective conflict test checks the entry, state, absence of the portable
record and the sync counters. Two Stop fixtures missed readiness on the
first run. All four passed on an unchanged retry. The cause is unconfirmed.
Delivery tests passed with the fixture clock isolated. The reviewer assessed
supplied evidence. Each adopter and client needs separate verification.

## 2026-12-23 - D-043 recovery and version choice

The Codex author obtained independent advice from `claude-opus-5-6` at high
effort. Round 22 supported separate evidence for adoption, scope and delivery.
Round 23 returned NO_GO on the initial source. The candidate now protects
unrecognized copies, shares one partial-mode policy, honors deferrals across
legacy state, install and session reload, and completes the release version.
The reader warns on a missing target and continues with recoverable evidence.
Strict validation still rejects a newly broken route.
Round 24 accepted the prior published documentation range separately. Its
NO_GO on the upgrade identified a first-registration hazard. A local state
file could make an unknown section look approved. The corrected preflight
compares selected sections against template history before writes, including
in a fresh clone. Preserve intentional local wording through explicit exclusions.
Review does not establish
delivery to a client, a project or a runtime.

## 2026-12-22 - Advisory and independent review selection

Opus 5.6 high (`claude-opus-5-6`, verified assistant and usage metadata,
tools disabled) returned GO on the source diff of tree
`7a9762b32b466bfe68cea469944ea367d7a312a7` before this receipt.
Packet `1249c96e5278db67560dc3f3278c01e239d2a1cdfdff22806af946c9aa819f0f`.
Receipt `d8baf9d81f13a5ae298d53aa62161373d5f5cccf1194614f4f2b64038d95abda`. The reviewer
assessed the supplied text, not the live hosts. The operator decision is
dated 2026-12-21 UTC and the record follows local time in Paris. The full
managed block retains 5.5 only as the general default and mentions Fable
only in the prohibition on fallback. D-024 refers to this toolkit.

## 2026-12-11 - Session-entry source freshness review

Exact Fable 5.2 gave SOURCE_GO on the version check, unchanged client commands,
tested remote ref lookup and timer removal in native round 177. The documentation
and release version record the operator's correction. The source review did not
run tests. Existing profile round-trip failures are unchanged. Actual DEV
startup and resume were verified separately through Codex.

## 2026-12-11 - Dual toolkit refresh source and DEV activation

Claude Fable 5.2, exact native model `claude-fable-5-2`, returned SOURCE_GO on
release code `b340754` and DEV_TIMER_GO subject to documenting automatic central
script activation, Home Infra service registration, linger, dirty-tree control,
and rollback. Strict native capture R175 retains the source review. The scoped
documentation amendment `df91ae1` records the activation boundary. Gemini CLI
requested Hydrogen (`gemini-4-hydrogen-high`) and returned SOURCE_GO and
DEV_TIMER_GO on the diff, without independent serving-model metadata or test
execution. Neon timed out and supplied no verdict. Both source copies and
published refs matched after the first real timer run. The early live Codex
startup and a real isolated dirty Git control supplied independent checks of
notice delivery and checkout preservation. No fleet-wide activation is inferred.

## 2026-12-09 - LLM-DocKit 4.30.1 publication record (Opus 5.5)

Claude Opus 5.5 (`claude-opus-5-5`, high requested) reviewed the exact staged
administrative closeout tree `f91b347fa03c34598d16cbfecd88e001af1232f9`
over published `a7d2fbb` in read-only mode and returned GO (Orca dispatch
`ctx_cb6dbcff116b`). The six reviewed paths recorded the published source,
kept prior HANDOFF and HISTORY bytes as exact suffixes, added one idea
reconciliation and exported the managed validation workspace's own closed
record. No version bump is required for this administrative record. The
reviewer identified only the missing LLM_START_HERE.md path in the HISTORY
Files list; the executor added that path, this review entry and the factual
review status before the final commit. The reviewer did not repeat local
validation or verify the source prepush packet hash. The final proposed commit
must pass the published ForgeOS source-only gate on its own OID before push;
adopter installation, Home source observation and runtime remain separate.

## 2026-12-09 - 4.30.1 checkout warning source review

Codex authored the SessionStart checkout warning and primary-custody rule.
Independent reviewer Claude Opus 5.5 (`claude-opus-5-5`, high requested and
reported by the dispatch) inspected staged tree `99f67683` and returned
SOURCE_NO_GO for an optional Git index write, an unbounded status call and
ambiguous disposal authority. Codex corrected those and added a no-index-write
regression, two-second timeout and explicit hold-owner authority. The narrow
Opus follow-up rejected `1100b1c` because it rewrote the prior HANDOFF and
returned SOURCE_GO for `ed258885`, whose prior HANDOFF is a byte-exact suffix.
The reviewer ran three focused checkout tests, version sync and DocKit
validation. It did not qualify downstream hook installation, remote freshness,
NAS runtime or a ticket upload. Dispatches: `ctx_8036372aaed0` and
`ctx_6540e468ff69`.

## 2026-12-03 - 4.30.0 publication and documentary delta

The reviewed source was published by normal fast-forward at
`a4c829e56d399a388e8c59affe282ba6c44b4b12` on main. ForgeOS 0.55
prepush returned `SOURCE_ONLY_UNMAPPED` for packet SHA-256
`5749463832b3483d92b67e0bb028d97235075f2406de53c721360392b6a2ef3f`
with `matched_rules=[]`, Home Infra baseline
`2dc0697c3fcf0c59724bdc02bccd5c4a3987b657`, and exact D-043
DEV OpenClaw local-only evidence. There is no owner host review/test receipt
for a source-only non-applicable host change.

Exact first-party `claude-opus-5-5`, high effort requested, reviewed the
three-file documentary delta from unpublished `e7d1675` to the final
source commit `a4c829e` and returned DELTA_GO in native session
`735a8884-0894-48a7-8c1e-2ce951a2c65a`. CLI `modelUsage` confirmed
canonical model/provider `claude-opus-5-5`/`firstParty`, no fallback or
permission denial; the reviewer could not independently verify effort.
The first call reached a five-turn limit without a verdict; a resumed
tool-free call returned DELTA_GO based on its already inspected diff.
It verified the 4.29.0 suffixes and that only HANDOFF, HISTORY and REVIEWS
changed after the formal source review. It did not independently rerun
the final prepush packet or broad smoke.

Author checks on the final source tree: Windows and DEV staged trees matched;
version sync 10/10; DocKit orientation, handoff shape and Trace 3/3;
explicit idea baseline with the ForgeOS project mapping PASS; all three
original 4.29.0 documentary files remained byte-exact suffixes. DEV and
Windows primary checkouts matched the remote main after publication.
Neon XHigh returned NO_VERDICT as recorded below. This source receipt does
not accept downstream installation, shared Dossier delivery or runtime.
Dossier=no_change.

## 2026-12-03 - D-041 4.30.0 owner packet and final source review

Codex/GPT authored the candidate. Exact `claude-opus-5-5` via first-party
Claude Code CLI with `--effort high` requested returned SOURCE_GO on the
frozen 21-path staged diff SHA-256
`b4b817976ff9065f0ba63c0cd591cba3dc18641f4227db76a5bd1ed09dbd74fe`
and tree `97fc46659e49607f6051ca5f67deef370d8721cf`.
The reviewer independently recomputed the three historical suffixes and
ForgeOS 0.55 candidate packet SHA-256
`40cc8a84acd3a6146db4618b15d07643ace9e9bd084da476ebd8777ca4f42915`
against published Home Infra `2dc0697c3fcf0c59724bdc02bccd5c4a3987b657`.
The packet reports source-only `llm-dockit`, no mapped hosts or matched
rules, and exact D-043 DEV OpenClaw local-only evidence. The review found no
source-code correction. Native session
`486b8b7a-7984-47d6-8016-aaf7fa9dcf6e`; CLI JSON `modelUsage`
confirmed canonical model `claude-opus-5-5`, provider `firstParty`,
4,617 thinking tokens, no fallback or permission denial. The reviewer
could not verify its own effort setting. It did not rerun broad smoke.

A further exact `gemini-4-neon-xhigh` XHigh packet attempt under Antigravity
CLI returned no response when headless `read_file` permission was denied.
Conversation `147d43b5-f6fe-4370-ab17-40009c0c4f5a`; the CLI reported
no raw runtime model ID or review verdict. This is NO_VERDICT, alongside the
two prior timeouts below; no model substitution or Neon approval is claimed.

The active HANDOFF wording was corrected after the frozen packet because
Home Infra had already admitted the 4.29.0 baseline. That documentary delta
requires a new exact candidate packet and narrow independent check before
publication. No owner host review/test receipt is owed for this source-only
packet with `matched_rules=[]`; ForgeOS 0.55 refuses an unexpected receipt.
Project source publication, Home Infra 4.30.0 registry reconciliation and
adopter installation remain separate. Dossier=no_change.

## 2026-12-03 - D-041 HANDOFF history continuity 4.30.0

Author: Codex/GPT. Independent reviewer: exact `claude-opus-5-5` via
first-party Claude Code CLI, `--effort high` requested; JSON `modelUsage`
confirmed canonical model and provider, with no fallback. Native session:
`aa0c9c2e-8452-4e4b-8b87-fbc685920a98`. The reviewer could not confirm
its own effort setting. R1 advisory GO on staged SHA `86363ad271214b4f771737b16c6906d640c90e1319b205f32ba2345847ec45f9`
found three low/medium corrections: GNU-only mode lookup after version writes,
Trace treating a fenced boundary as active, and overly broad validator prose.
After correction, R2 delta GO checked staged SHA `99f703c4113752f5d611a98f5603d08aa63a1ae9a288332f335da33058b0a72d`
twice. R1 verified the HANDOFF/HISTORY historical suffixes. R2 verified
HEAD/main parity, 20 staged paths and no unstaged changes, handoff-shape and
Trace PASS, and version-sync 10/10. The R3 documentary review on staged SHA
`e680c6cd51724ea7fec9debf2a30fd1f27da06cd6dfa9b606e308538c10c72b4`
re-verified all three HANDOFF/HISTORY/REVIEWS suffixes. R2 and R3 were
advisory before the Home Infra owner packet, not a
formal SOURCE_GO. It read the new test logic but did not run the full smoke.

Google Neon was requested as `gemini-4-neon-xhigh` at XHigh through the
Antigravity CLI. The tool-enabled review on R2 (`43606ea6-dff1-4a87-a9ac-706ea81d951c`)
timed out after 600 seconds without a response. One short packet-only attempt
(`80b9a1b5-f41f-458e-9205-d03307c92f7c`) timed out after 120 seconds.
Neither returned a verdict, a raw runtime model ID, or a filesystem rehash;
there is **no Neon GO** and no silent model substitution was observed.
The coordinator independently confirmed the R2 SHA and 20/0/0 stage before
and after these attempts. A later Neon review is optional when that route
recovers; the required different-family review is supplied by Opus.

Source checks by the author: gated LF and CRLF HANDOFF and manifest cases,
read-only 0444 mode, simulated BSD/macOS mode, unavailable-mode and missing
HANDOFF no-partial-write cases, idempotence, legacy non-opt-in behavior,
Trace boundary and fenced/quoted examples, and copied-script byte parity
PASS. Isolated strict-shape matrix 5/5 PASS; full DocKit validator 0 FAIL with
3 documented candidate warnings; version-sync 10/10 PASS; shell syntax, Python
AST and diff check PASS. The broad Windows smoke has the same eight failures
as a clean published 4.29.0 clone and aborts before later shape fixtures; no
all-smoke PASS is claimed. DEV Linux and real macOS were not exercised.

Residual: Home Infra must first admit the already published DocKit 4.29.0
baseline, then assess this 4.30.0 source-only candidate. No downstream hook,
project sync, runtime or deployment is accepted by this source review.
Dossier=no_change. Native private review evidence remains with the operator;
this repository records the conclusions and their limits.

## 2026-12-03 - Pre-push publication guard 4.29.0

Author: Codex/GPT. Source review used exact `claude-opus-5-5` via first-party
Claude CLI, high effort requested; JSON `modelUsage` confirmed canonical model,
provider and 4,827 thinking tokens, with no fallback. Google Neon review used
`gemini-4-neon-xhigh` with XHigh requested; the prior stream on the same runtime
confirmed `init.model`, but the final R6 JSON did not print raw init metadata.
Its native conversation was `1e21b334-5f57-4fe7-9f66-af3f7ff284af`.
The Opus native session was `4e158f19-d73c-4767-87ed-28e676f180c1`.
Private native evidence remains in Carlos/Codex custody for review by
2026-12-10 23:59Z; it is not copied into this repository.

Both reviewers initially returned NO_GO on local bypasses. The corrections
bind the proposed and previous remote commit, reject missing/invalid pins,
nonregular or empty gate blobs, CR and symlinks, malformed refs, failed status,
dirty checkout and non-HEAD source. Opus R6 and Neon R6 returned GO on the
final code delta through staged tree `060f67d825c611dff833fc966b9dd850811758d3`.
The reviews covered scripts/tests and pointed changes, not a fresh full prose
audit or server-side GitHub protection.

Native source checks: 15 focused Git cases pass on Windows (one executable-bit
case skipped by NTFS) and on DEV Linux (one linked-worktree fixture skipped by
the managed-workspace policy). DEV scratch was removed and verified absent.
The DocKit validator, version sync, shell syntax and diff check pass. The broad
validator smoke remains FAIL on both clean 4.28.1 and this 4.29.0 candidate
on this Windows host with the same five session-identity and three sync-fixture
failures; no all-smoke PASS is claimed.

Residual: local hooks can be bypassed or absent; ignored files are outside the
status check; helper code called by a project gate needs its own published pin.
ForgeOS and adopter installation are separate acceptance gates. Dossier=no_change.

## 2026-11-29 - Orca Trace presentation 4.28.1

Author: Codex/GPT. Independent reviewer: exact `claude-opus-5-5`, high effort,
read-only DEV CLI with JSON modelUsage metadata verified. R1 NO-GO found a
hard-coded Spanish flag in the generic example, inconsistent placement wording,
and conflated forced text with `auto` fallback. The source was corrected.
R2 GO checked the updated diff against the working tree and collector code;
it required the HISTORY entry before commit. Raw caller-side transcripts and
prompts: `docs/operations/TRACE_HTML_PROTOCOL_REVIEW_2026-11-29.json` and
`docs/operations/TRACE_HTML_PROTOCOL_REVIEW_R2_2026-11-29.json`.
The unchanged collector's 32 rendering tests and 141 validator smoke cases
passed on the DEV Linux source baseline; the candidate documentation validator,
version sync and diff check passed on Windows. The Windows rendering suite
cannot invoke `/bin/sh` through native Python and is not a source regression.

## 2026-11-28 - Session-start backlog 4.28.0

Author: Claude Code (claude-opus-5-5). Independent reviewer: Codex (account
carlos@lamanoriega.com, gpt-6-sol), read-only. R1 NO-GO: a Microsoft Store python3
alias could abort the hook under set -e; Git 2.35 made clean projects report unknown
coverage; the block ignored closed, legacy and residue counts. R2 NO-GO: JSON omitted a
closed current checkout. All applied; R3 GO. The drain command itself is ForgeOS 0.50.3
(reviewed separately, code R6 GO).

## 2026-11-27 - Failure-learning source 4.26.0

Independent Claude `claude-opus-5-5`/high reviewed the exact DocKit source in
three rounds. R1 and R2 returned NO_GO: a deleted tracked register could be
misreported as unadopted, and the new closure check needed a discriminating
repeatable test. The validator now fails on a register present at HEAD or HEAD^
but missing in the worktree; `scripts/test-learning.py` exercises unadopted,
deleted, malformed, duplicate, unsupported-close, outside-project and valid
close states. R3 returned SOURCE_GO after the path-escape fixture was changed
to use a real outside file. Four focused and 140 validator-smoke tests passed locally; the reviewer did
not run them. Strict CAP-001 v2 accepted the native final round under session
`0c983c66-f049-4200-bdf9-747e74dd34d4`, manifest SHA-256
`e98f9052130cc151f57192c86111dc7569871e7b869c210a76e7a1fd93ac424e`.
Hook status is unknown with zero recorded errors; this does not invalidate the
independently accepted round. Home Infra adoption and runtime client evidence
are separate.

## 2026-11-27 - Cobalto 4.24.0 and local Dossier L15

Codex/GPT resumed the interrupted candidate on 8bc8437. Independent read-only
review covered tree 05c4c0f4ffbaa00a4a5212c93481b22bf095dc79, the actual
generated card and the Spanish draft in all five local reader views. The packet
includes the source diff, 32 Trace tests, four Chromium cases, documentation
validator output and the private L14 preservation baseline.

Claude Code ran `claude --safe-mode --permission-mode plan --tools Read,Glob,Grep
--allowedTools Read Glob Grep --add-dir <repository> --no-chrome
--model claude-opus-5-5 --effort high --session-id 62112e0c-fc64-4ae9-8ed5-d98c1f6eeedf
--print --output-format json` from the private packet directory. Returned
firstParty canonical model `claude-opus-5-5` produced 13,453 output tokens. Native
metadata records auxiliary Haiku usage separately. Strict CAP-001 v2 accepted
manifest c02c8c6571838fa42da6a5152126c6632d29c55480ce82c6ebc9edd2e1bc5a2b.
Hook outcome unknown, zero recorded errors.

SOURCE_GO required a passing full final smoke and an explicit ideas check from
8bc8437 before commit. The final smoke passed 140/140, including actual
init and sync renders. The explicit-baseline ideas check passed without warnings.
CURATION_GO covered the two published source pins,
refreshed observation time, five-section readback and bounded factual receipts.
The reviewer suggested identifying the Orca task chat explicitly for returning
readers. Both author and reviewer inspected the generated card and Ahora.
Carlos's personal readback and downstream adoption remain unverified.

## 2026-11-26 - Integrated 4.23.0 source and Dossier R2

This current verdict supersedes the pending disposition of the earlier inherited
candidate below; all original NO APTO/NO_GO findings remain historical evidence.
Codex adopted and corrected the inherited candidate under Carlos's explicit
authority. Exact `claude-opus-5-5`, high effort, firstParty canonical metadata
verified in native session `03a1a734-ece6-43ce-9476-82f94a93463e`, returned
SOURCE_GO conditional on the frozen full smoke, 13 Trace tests, 8 publication
tests, ordinary documentation checks and the live post-push publication gate.
R1's backup-fixture and scaffold-contamination blockers are resolved in source.
The complete test result is recorded in the operation receipt before publication;
this conditional verdict alone is not a passing test or a published release.

CURATION_GO requires the two exact source-attribution corrections recorded in
the private draft packet, real published source pins and observed cleanup counts.
Local capture/readback remains separate from paused shared-reader recovery and
actual Orca client readback. Preserve all eleven earlier snapshots. The reviewed
operator view includes all five real-reader sections. No runtime deployment or
old retirement plan is approved by this verdict.

Strict installed CAP-001 v2 round 2 accepted manifest
`61be49219eb1d34c0bfc3b511f461b0f8e430793c704815687e2d0fd5fd2ffcd`.
Hook outcome unknown, zero recorded errors for this explicit round. Source and
Dossier corrections, exact packet and original native evidence remain in private
owner custody. Nonblocking limitations include native Windows timeout acceptance
and a detached descendant retaining a pipe beyond the owned Git process group.

## 2026-11-26 - Leave no residue (D-034, 4.23.0 candidate): NO APTO twice, corrected, round 3 pending

Author: Claude Code, claude-fable-5-2. Candidate: the `leave-no-residue`
section, `docs/LEAVE_NO_RESIDUE.md`, the residue-file warning in
`scripts/dockit-leftovers.py` and heading-anchored insertion in
`scripts/dockit-sync.sh`. No GO exists for it.

Earlier round, on the rule text only, as drafted for Home Infra (revision 1):
Codex CLI 0.172.0, model gpt-6.2-astra, reasoning effort high (CLI banner),
instructed read-only. Verdict NO APTO (not fit). Blocking finding on the rule:
it ordered agents to expire copies, remove versions older than N-1 and reduce
evidence to a summary, which can destroy a rollback or the original that proves
an incident; an unreferenced volume may hold data. The author accepted it and
wrote revision 2 (removal limited to the task's own authorized disposables;
custody, backup, rollback and history prevail; the deployment step moved to the
host's deploy procedure). That round's other findings concern Home Infra
scripts and runbooks and are recorded there.

Round 1 on this candidate: Codex CLI 0.172.0, model gpt-6.2-astra, reasoning
effort high, session 01a2197f-4b46-72e2-aa59-d67783f1bb93, on the uncommitted
diff of 21 files against f7b469a (plain text: not a commit of this candidate).
Verdict NO APTO (not fit), four blockers, all accepted:

1. `scripts/dockit-sync.sh` heading-anchored insertion counted raw lines: the
   reviewer reproduced the rule landing inside a fenced code example and inside
   another managed block, where a later update of the outer block would delete
   it; an unmarked local section with the same heading could be duplicated.
2. `scripts/dockit-sync.sh` marker detection (older than this candidate, but
   this release distributes through it): a CRLF file that already carried the
   section got a second LF copy, kept by the next pass.
3. `scripts/dockit-leftovers.py`: a finding such as a non-ASCII `.tmp` name
   returned 3 under UTF-8 and 1 under `PYTHONIOENCODING=ascii` (the validator
   turned the encoding error into FAIL); `text=True` could lose all coverage on
   a name with undecodable bytes.
4. `scripts/dockit-leftovers.py`: the warning said "remove them", against the
   rule's custody point for files of other or unknown origin.

Improvements raised: quoted allow-list paths containing " #" were truncated; the
Git listing was loaded whole. The reviewer found the rule text, CHANGELOG,
HANDOFF, HISTORY and D-034 consistent by reading and did not rerun the suite.

Author's corrections, not yet reviewed: anchor accepted only outside fenced code
blocks and managed marker pairs, exactly once, otherwise footer placement with a
warning; a same-heading unmarked local section is an ERROR, nothing inserted;
CRLF files are compared without the CR and written back as CRLF; file names are
read as bytes, streamed, escaped on output; the warning asks for origin and
authorization first; quoted allow-list paths. Smoke after corrections: 119 PASS /
1 pre-existing host-admission FAIL.

Round 2 on this candidate: same CLI, model and effort, session
01a21998-a7f5-75f0-8018-3655a43d4bbd, on the corrected uncommitted diff.
Verdict NO APTO (not fit): blockers 2, 3 and 4 resolved, blocker 1 still open.
The reviewer reproduced the rule landing inside an example again: a line of
inline code delimited by three backticks, then an unlabelled fence holding the
heading (two applies returned 0); the heading inside `<pre>`; and the outer
context lost when a nested managed block closed. Improvement: the same-heading
conflict should count only unmanaged occurrences (a false conflict was
reproduced with the title inside managed content) and stay an ERROR. Verified by
the reviewer as unchanged: an LF file with every section byte-identical,
`--init-state`, the partial adopter, both CRLF cases.

Author's corrections after round 2, not yet reviewed: the fence tracker is
replaced by a deliberately conservative rule, not a Markdown parser. The section
goes under the heading only when the heading occurs exactly once among all raw
lines, is preceded by a blank line, and nothing before it raises doubt: only
plain, paired fence lines; no pre, code, script, style, textarea or xmp element,
processing instruction or CDATA; no HTML comment left open; managed markers
balanced without nesting, at depth zero. Anything else keeps the footer
placement with a warning that names the reason. The conflict check counts
unmanaged occurrences only. Smoke after corrections: 129 PASS / 1 pre-existing
host-admission FAIL.

Open: round 3 on the corrected candidate. This entry records no GO.

## 2026-11-23 - Workspaces clean up behind themselves (Home Infra D-030)

Author: Claude Code, claude-opus-5-5. Independent reviewer: Codex CLI 0.171.0,
model gpt-6.2-astra (high), read-only sandbox, material supplied inline because
the sandbox could not run commands. Scope: ForgeOS `task-workspace retire` /
`retire-branches` / `create --reason --detach`, DocKit `workspace-leftovers`
(`scripts/dockit-leftovers.py`) and the Home Infra D-030 text.

Twelve rounds. Round 1 could not read the files (sandbox). Rounds 2-11
returned NO-GO or GO-with-required-fixes with concrete findings, all fixed with
regressions: origin-advertised default and
exact OIDs instead of stale local refs; ref-free fetch so dry runs change
nothing; exact-OID leases and `update-ref --no-deref`; explicit
`local:/origin:REF=OID` branch selectors; archive refs for superseded HEADs;
journaled intents with resume bound to the persisted intent and origin URL;
mount-table, nested-repository, skip-worktree, private-ref, in-progress
operation, graft/replace and symbolic-ref refusals; project-accredited build
output; protocol-v2 ref-type evidence; archives for commits reachable only from
HEAD/branch/remote-tracking reflogs or ORIG_HEAD; signed ignored-tree contents
and a required reviewed `--plan` digest; private-looking files in caches block;
Git and ledger evaluated independently in the checker; self-checkout case
resolved in D-030. Round 12: GO. ForgeOS 46 tests PASS; DocKit smoke 103 PASS /
1 pre-existing host-admission FAIL unrelated to this change.

Residuals, documented: a non-cooperating writer could write between the final
HEAD/signature read and `git worktree remove` (commits stay recoverable with
fsck until gc); Git push cannot condition on ref type in the final instant.

## 2026-11-22 - Native budget and remaining subprocess reduction (4.21.7)

Exact claude-opus-5-5/high, native session
2489a64c-1fa5-4e8c-9cdc-429c65020992, granted SOURCE_GO for the final candidate,
including the measured fifteen-second supervisor/twenty-second hook decision.
Strict round 6 capture accepted, manifest
21703c9c0d737dbc065c746a12d8f33f6982bdd2075260ac95fb4588ea459b67.
Final snapshot bytes match the review. Twenty configuration differential cases,
three persistent config tests, twelve exact version-check regressions and four
process lifecycle tests passed. Existing echo-sensitive config behavior and
unreadable-marker diagnostics are preserved; the version scratch file is gone.

Native OCTA Home Infra: 8.140s ALLOW; Barcience: 6.844s BLOCK for two existing
date errors; both zero owned survivors. DEV: 13.397s ALLOW, requiring additional
normal-load measurements because its margin is small. These are observations,
not universal duration guarantees. Install the 4.21.7 supervisor and twenty-second
hook setting together. Green hosted CI, controlled restoration and a five-minute
OCTA observation remain required. No photo, backup, NAS or unrelated data cleanup
is authorized by this receipt. Review and failed-attempt evidence stay private.

## 2026-11-22 - Real-owner Stop budget follow-up (4.21.6)

Author: Codex. Exact claude-opus-5-5, high effort, reviewed the final
implementation and operator view. Round 4 SOURCE_GO; native session
70f331fe-0b17-48f9-8906-3a4163c39482, result is_error=false, strict capture
accepted with manifest
f3e3ef4d588789cb2e7d41e9460ef7d99a76db00a70b78470119fe8742595405.
The earlier hold is resolved by disabling Git signature display for machine
metadata, failing closed on reference listing errors, and confirming the
project-path/interpreter guards. Six Trace regressions and 18 existing Trace
cases pass; ten old/new differential cases match. Idea tests total 18 passes.
Final native Windows fixture: full Stop 2.44s, 11 checks, zero failures.
Actual DEV Home Infra Stop: 5.458s. These are bounded observations, not a
guarantee for every machine or cold filesystem cache.

Publication requires green CI. OCTA Home Infra and Barcience require actual
Stop under eight seconds and no surviving owned process family before their
corrected hooks are enabled. Legacy automatic hooks remain held elsewhere
until separately qualified. Nonblocking follow-ups: improve GitObjects
EOF/BrokenPipe diagnostics and add invalid-UTF8 historical revision parity.
Native review materials remain private. Carlos authorized publication and
installation of the repair; photos, backups and the NAS remain excluded.

## 2026-11-22 - Validation lifecycle source review

Codex authored the change. Exact claude-opus-5-5/high, firstParty, reviewed
the staged source and operator view. R2 requested a constant-process startup
path for retained slots, the indexed task record and current handoff status.
R3 granted SOURCE_GO for tree 4c6f8dfb485bca4c69d0e46ccb4ae5391431dcd2,
with main conditional on the hosted suite. Caller-side native captures for
the advisor and both source rounds were verified. Adopter installation and
native cancellation remain open. Local documentary validation passed with
three advisories. The host suite recorded 95 passes and one initializer
fixture rejected by host admission. The portable fixture must execute in CI.

## 2026-11-20 - Disposable runtime lifecycle

Author: Codex. Exact claude-opus-5-5 at high effort, native session
8badef6e-caa4-40bb-8b45-f4e28b2646fa. R5: Home cleanup and DocKit SOURCE_GO;
ForgeOS REVISE. R6/R7: corrected producer and owner health SOURCE_GO for source
publication/selective policy installation only. Runtime qualification remains
open. Grok actual metadata grok-4.6-build, session
01a1f651-6fe5-7243-8fb9-26df3b20e6b8, R2 architecture agreement after corrections.
Native prompts/results/invocations and strict Claude captures remain in private
owner custody; no raw sessions or operational logs are published here.

## 2026-11-01 - Downstream feedback intake SOURCE_GO

Exact claude-opus-5-5/high read-only review, session
b4eeffe2-07a0-4911-bb3e-ad55e117e99f; firstParty canonicalModel verified.
SOURCE_GO covers documentation only. The reviewer read the candidate contents,
onboarding, cited source and fixture results; directory discovery was unavailable,
so the author separately confirmed the exact 14-path documentation/version-only
diff and unchanged scripts. Private native stream SHA256:
db9172a2ae59ca5fdbf5ac90a10c2448f5715650ed54631ee2e4af67541f58b7.
DF-064 remains unconfirmed by bounded current-source reproduction; DF-065 has a
synthetic failure-propagation reproduction. Neither is fixed or installed.

Canonical isolated bump/check passes all10 markers. Session validation passes
9 checked/4 explicit skips, retaining the advisory overlong-HANDOFF warning;
idea continuity passes against the explicit published baseline with its existing
cross-project reference resolved privately. Whitespace checks pass. The first
session run's stale intake date was corrected before review; all failed checks
and inconclusive full-sync attempts remain in private evidence, not public data.
The reviewer permits only mechanical validation/review/publication receipts
without another round. Any DF/idea/script/scope change requires renewed review.
No consumer, runtime or delivery acceptance is inferred. Dossier no_change is
accepted for technical intake without a new product milestone or priority.

## 2026-10-19 - Bounded template-import repair source approval

Exact claude-opus-5-5/high, firstParty canonicalModel verified in CLI metadata.
R07 requested changes; R09 resumed sessiond26da20d-8773-438b-ac36-da89e0a7309f
returned SOURCE_GO for the exact code hashes. Strict native capture manifest:
5ca1dbb5dc980b3a26a2e013ff9ab240719bb7f8df45a66aa62bd9eacd09d613.
C1: scripts/test-validator.sh was unchanged. The executor invoked
`sh scripts/test-validator.sh` with XDG_CONFIG_HOME pointing to an empty
TemporaryDirectory only in the isolated fixture subprocess; production hook
files/settings were never changed. Final96/96 pass. Migration22/22, init4/4,
existing ideas16/16 pass; explicit owner continuity with ForgeOS mapping PASS.
C2: a fresh synthetic child generated from the exact candidate passes all10
version markers and the complete session validator10/10 with3explicit skips.
All15 registered imported files match the pinned template blobs byte for byte.
Reviewer permits mechanical source/version/review and portable work receipts;
any code delta requires another review. No child/runtime/Dossier approval is
inferred; Carlos's existing task authority covers the separate scoped operation.
Private native transcripts and exact test invocations remain outside Git.

## 2026-10-14 - CI efficiency and recovery review

Exact claude-opus-5-5, high effort, native firstParty metadata verified; session
6c993d7f-38e5-4009-8c2f-99c9e14b6af9, round8. SOURCE_GO for all18workflow changes;
local-only curation and update-recovery receipt approved after mechanical wording
and source-label corrections. Strict capture v2 accepted, manifest SHA-256
58e6ef03fec921f54ad9a1e3918741708b59d3628428095cef8cf20fdb01d626.
The packet pins each candidate file. Required final local checks and unchanged
reviewed semantics precede publication. Native evidence remains private.
No hosted-green, product deployment, shared Dossier, shell-PR merge or Windows
operator acceptance follows from this review. Existing exact platform gates stay.


## 2026-10-01 - Shared operator clarity and roadmap continuity

- Advisor: exact `claude-opus-5-5`, high effort, session `aee91cc8-92ab-44df-9fff-649a6c56df80`; canonicalModel verified. Native capture SHA256 `442c06282448f710a81721e79cc44ae6a8865c698a66135f40bed4d5341b8cce`.
- Independent reviewer: exact `claude-opus-5-5`, high effort, session `151ff611-275b-4ad9-bf7e-68e03cca6e7a`; canonicalModel verified. Earlier rounds had partial onboarding and remain advisory; the final round received all 22 ordered onboarding files for DocKit, ForgeOS and Portal in full and rechecked current Plaud/Media2Text/Home Infra context loaded earlier. Native final capture SHA256 `5158d1be34f5520ba5b5f5875880d916630cc1c85b97da5176fb06ac9e0fdc80`.
- Verdict: SOURCE_GO and CURATION_GO after R1-R5 (template neutrality, logical folder names, honest blocker/installation step, history format, source/date markers), K1-K2 (heading integrity and final build) and V-09 (authorised visual deviation). The missing Home Infra validator subsequently passed. The reviewer explicitly authorised these bounded documentary conditions and delivery/version/source-pin receipts without another round.
- Validation: all six owner session/version/work checks pass; final Portal suite 195/195, typecheck and client/server build pass. Existing oversized-handoff warnings remain advisory. Tests/logs were executor evidence, not independently rerun by Opus.
- Boundary: source and curation approval; production/browser delivery requires its own receipt. No actual-device M0 acceptance, independent recovery, original-golden replacement or unrelated Portal integration closure is claimed. Captures and private inputs remain outside Git.
## 2026-09-30 - Full Spanish curation and live acceptance

Exact Opus 5.5 high (canonicalModel verified) reviewed every human field and
all 28 Plaud decision reasons. CURATION_GO followed four precise semantic
corrections. IDs, statuses, relations, original source pins and technical literal
multisets are exact. Actual API/browser, same-UUID capture/export and isolated
restore evidence is recorded in docs/archive/DOSSIER_LANGUAGE_2026-09-30.json.
This closes technical delivery, not independent physical recovery or new roadmap gates.

## 2026-09-30 - Spanish Dossier source correction

- Subject: separate English engineering sources from Spanish operator-facing prose; complete Dossier curation contract and Portal copy correction.
- Independent reviewer: exact `claude-opus-5-5`, high effort, canonicalModel verified; session `151ff611-275b-4ad9-bf7e-68e03cca6e7a`.
- Verdict: SOURCE_GO after fixing entry-point tooltip/accessibility copy, recording expected visual-copy differences, patch version impacts and retained ownership follow-ups. Final required whitespace/table fixes applied; no golden replacement or pixel-identity claim.
- Validation: all owner version/session/work-record checks passed; Portal typecheck, 193 tests and client/server build passed. Catalog audit passed with three pre-existing expiry warnings.
- Boundary: source review only. Translation has a separate independent review; new captures/publication and actual browser delivery receive separate receipts. Runtime producers and pinned Dossier engine unchanged.

# Reviews

## 2026-09-25 - DocKit Dossier self-adoption, 4.17.0

Pilot receipt: real L1 local:42ac9f94606e4c6a82bea3d7cb8fb2a39b3cf4694b6b14021c330606eaa22025; retry/no_change,
actual clone/worktree, private modes and exact export/Trace pass. See the owning
runbook for capture ID, source anchors, registry evidence and backup limits.
Committed source tree after approved review receipt: b5ba4d1fd3bad8a58a7c615d42a49fa7b6029496.
Delta from reviewed tree: docs/llm/HANDOFF.md, docs/llm/REVIEWS.md only.
Further finalization remains limited to the four approved receipt files. No
code/config or version marker changes followed the reviewed candidate.

Exact claude-opus-5-5 at high effort returned SOURCE/LOCAL-CAPTURE GO with no
blockers. Effective modelUsage verified; session 0c11263b-e1df-4acb-9892-dc8aa799d80c.
Read-only invocation used --restricted --permission-mode dontAsk,
--tools Read,Glob,Grep --allowedTools Read,Glob,Grep, strict empty MCP and
settings disableAllHooks=true. No independent shell/test/hash execution claimed.
Reviewed candidate tree: aa886dacec58b63558fd297200e0b42effdf6074 (tree object, not a commit).

Executor evidence: 96 validator tests, inert discovery, 15 shared-tool synthetic
checks, 10 version targets, 7 session checks and 4 explicit skips. Registered
llm-dockit identity matches the supplied Home Infra registry projection.
The source init must exclude the declaration/runbook; its regression passes.

Approval covers source and this project's manual offline capture only. Commit
before capture; pin all sources; retain private native history; record actual
retry/no_change/clone/worktree/export evidence. The reader remains unavailable.
Receipt-only finalization in HANDOFF/HISTORY/REVIEWS/DOSSIER is approved; code,
configuration and version changes reopen review. Final source tests and CI must
pass, with unchanged main base 4866b59 before publication. Minor non-blocking
notes: generated STRUCTURE remains a customizable template with source pointers;
discovery test uses explicit sh; final handoff adds the new decision references.

## 2026-09-23 - Selective fleet rollout and 4.16.3 source publication

Status: SOURCE GO and ROLLOUT GO after five same-session rounds; source publication only.
Exact model: claude-opus-5-5, requested effort high, CLI 2.1.280.
All five completed rounds returned modelUsage with that exact model. Auditor session:
e06df549-3d43-4283-90a3-4f1833f7af04. Read-only tools: Read, Glob, Grep;
restricted mode, dontAsk, strict empty MCP configuration. Invocation selected
`--model claude-opus-5-5 --effort high` explicitly; resumes use the same session.
The initial --bare launch did not use OAuth and returned not-logged-in before
any model request; the normal restricted invocation authenticated successfully.

Initial review closed seven blockers after preserving local controls, clarifying
fresh Riego candidate evidence, explicit global policy authority, and publication
boundaries. Second review accepted the 36 ordinary candidates conditionally,
held Vaultwarden for its two-line manifest grammar and requested moving the source
HISTORY entry outside the example fence. Those fixes are now applied. Final exact-model review cleared source tree
9c5ec8d1772279274c5b59f1d460ac4d572fedfe and corrected Vaultwarden.
The two local side branches were cleared conditional on deleting only the stray
unpublished 0.1.2 changelog blocks; that exact deletion was verified.
Metadata-only receipt finalization is explicitly accepted without another round.
MED D-045 is an inherited default superseded by the operator-wide instruction;
this interpretation was explicitly reconciled with the same auditor.

Reviewed source tree before the final docs delta: 5b7151add15fed065789ff8da427bf1c89bb8a67
(tree object, not a commit). Packet location: /tmp/dockit-fleet-20260923.
Source tests: 84 delivery, 96 validator PASS. Local Plaud extensions: 38 PASS;
PiHA component adapter: positive and two negative cases PASS. All 38 adopter
version/session checks pass; 35 applicable pre-commit scripts pass. Two projects
have no hook script; convergence integration is explicitly deferred.
Riego initial full suite: 473 PASS and three checkout-mode failures, then all 15
affected tests PASS after restoring tracked 0755 modes; build and hygiene PASS.
All command outputs are executor evidence, not independently reproduced by Opus.

Source CI runs 35928204596 and 35928579232 exposed opposite-day synthetic
PR merge timestamps (+0200 versus UTC). Changing the document date simply
inverted the mismatch. The bounded CI correction checks out the exact authored
pull-request head SHA, matching the independently reviewed candidate; its
ordinary authored UTC commit date agrees with the source receipts. Full Git
history and every validation/test step remain enabled. The current hook mechanically requires a version bump for this workflow path,
so the correction is versioned as 4.16.3 without bypassing the hook. Fourth bounded review returned GO for source tree
3ac1c7cdf40d519dee3e2ac5b106ad1080fb87a0 and Riego tree
a27e1b36c9124ed133bfc9b41bb51368de8a9d6d. Both clean-commit Riego
fixtures must pass before publication; source CI must pass and its base remain
unchanged before merge. Receipt-only relabelling to 4.16.3 is approved.
The real host's low-storage refusal remains valid; only synthetic fixture
storage is mocked. The underlying validator timezone issue is a follow-up.

Fifth bounded review covers the devenv 0.14.7 ShellCheck adaptation only;
its reviewed/final trees and receipt delta are in the durable fleet ledger.
Source PR #4 CI passed; its base remained unchanged and merged tree matched
the reviewed candidate plus approved receipts. Both Riego clean-commit fixtures
and all four hosted jobs passed. The final ledger records actual publication
and distinct project CI failures; no universal green-CI claim is made.

Publication remains source-only, fast-forward and scoped. Dirty primary worktrees
and the old convergence checkout are not modified; side refs/patches carry their
pending adoption. No operational, deployment or end-user acceptance is claimed.


## 2026-09-23 - Opus 5.5 default policy review

**Status:** final bounded delta GO, 2026-09-23, exact claude-opus-5-5.
Third round explicitly selected the exact model and high effort, using the same
read-only flags. Returned modelUsage confirms the model. N1 populated/local-date
release notes and N2 durable provenance passed; no scope blockers remain.
Final reviewed candidate trees (non-commit objects):
- LLM-DocKit-opus-default: 5d9c33b85316a0ce4ca3c78aa8064542f0d196cd
- forgeos-opus-default: 2c8f82d22a8877728920fafaa118cb9cff4fbc72
Final validation-packet SHA-256: 16787b121a398f4fe3e1ecab757192412c79580667eb863bc29f3bd88e75d1b7

- Model provenance: returned modelUsage claude-opus-5-5 in both rounds; effort
  explicitly requested as high. Reasoning-budget behavior is not inferred.
- CLI: 2.1.280 on dev-vm. Tools disabled, strict empty MCP configuration,
  hooks disabled for the bounded review, no session persistence.
- Round 1 invocation: `claude -p --effort high --output-format json` plus the
  read-only isolation flags. No --model flag: the saved user default was exercised.
- Round 2 invocation: same isolation, explicit `--model claude-opus-5-5 --effort high`.
- The first packet omitted some staged version files; the second supplied the
  complete diff and actual validator output. Actual version files were present.
- Round 1: NO-GO on scope wording, instruction/enforcement distinction and
  missing version evidence. Round 2 confirms those resolved, then requires
  populated/local-date changelogs and this durable review record.
- Executor verified both remaining fixes: dated nonempty release notes in each
  repo and model/effort/command/tree/validation evidence here. The final bounded
  delta review above closes those findings after the corrections were inspected.

Round 1 candidate trees (non-commit objects):
- LLM-DocKit-opus-default: 0a17f2455aad7a3026cb8126543e8c1ce2fe1e3a
- forgeos-opus-default: 69171e9c8aa97f79e4a34df5f4a70aed95266e34

Round 2 candidate trees (non-commit objects):
- LLM-DocKit-opus-default: cc69fb2d8d858921059c46f377b14b46a7f9c510
- forgeos-opus-default: 2321f1c34a16e6b702d289ed3cc2cd3410e681b0

Validation: DocKit 7 passed / 4 legitimate skips; ForgeOS 10 passed;
version sync 10/12 targets; diff whitespace checks. Dates use Europe/Paris
(operator date 2026-09-23 while the VM UTC date was still 2026-09-22).


Audit trail of substantive reviews, audits, and arbitrated decisions in this
repo. Each entry should capture the **causal reasoning** that produced a
decision or verdict, not the transcript of the deliberation.

LLM-DocKit provides this file as a durable registry artifact. It no longer owns
the consensus/runtime protocol that may produce entries here; ForgeOS owns the
live orchestration runtime and `llm-council` owns the curated deliberation
archive/corpus. Historical entries may still reference the archived
`docs/archive/CONSENSUS_PROTOCOL_PROPOSAL.md`, but that proposal is lineage, not
the active normative source for new work.

---

## 2026-09-21 - DF-058 complete source controls and local pilot

**Status: SOURCE GO and LOCAL-PILOT GO; incident acceptance remains open.**
The operator's implementation GO covers the corrected complete source scope.
Exact preferred `claude-fable-5-1` high returned quota exhaustion (HTTP 429, no
useful review) in session `1ba32246-c5b9-4b1d-97ce-648fdb3d2605`.
D-020 fallback used exact `claude-opus-5[1m]` high in the same session
`b0ae0593-d9c3-4f6c-a0eb-8cd4bda63baa` for one contract review and three
implementation/delta rounds. Model initialization telemetry confirms the request;
assistant message metadata reports the underlying `claude-opus-5`. No other
review model or subagent was used.

The auditor had only Read/Glob/Grep, no shell. It inspected actual source and
accepted the narrow DocKit/adopter/ForgeOS boundary. It did not run tests, compute
hashes or independently verify Git identity. Executor-supplied code tree
ac30257291d1526e56286911c0bfde5fcd8fc08f and local pilot snapshot
9b4a3209a8347bb921d764324e3ddf07072132f0 are evidence inputs, not independent
reproductions. Later documentation records this verdict without claiming otherwise.

All supported core findings are closed: causal-set retention, identity across
clones, under-lock binding/clock, receipt TTL/artifacts, interpreter, committed
prefix/cache, missing-checkpoint recovery, coverage/isolation and exact binding.
The final S1-S3 and P1-P3 closures are in
`docs/archive/DF058_OPUS_FINAL_REVIEW_2026-09-21.md`; C1's synthetic-test
rerunnability correction was applied by the executor according to the review.
No supported issue is waived because a budget expired. A padded-wc arithmetic
concern was withdrawn by the auditor after the executor's counterargument.

Executor gates: delivery 84/84; validator 96/96; source seven checked/passed plus
four explicit legitimate skips; version 10/10. Riego adverse tests drive its real
entrypoint under mocked Docker, keeping synthetic review records clearly marked.
The one actual local networkless packaging attempt passed and is recorded in
`docs/archive/DF058_IMPLEMENTATION_2026-09-21.md`. It cannot establish gardener,
physical or off-LAN use or close DF-058 / issue #1. The 38-adopter selective preview
is read-only and confers no integration/protection status.

Reproducible review invocation (each prompt retained in the local evidence directory):
`claude --model 'claude-opus-5[1m]' --effort high --restricted --permission-mode dontAsk --tools Read,Glob,Grep --allowedTools Read,Glob,Grep --strict-mcp-config --mcp-config '{"mcpServers":{}}' --output-format stream-json --verbose --resume b0ae0593-d9c3-4f6c-a0eb-8cd4bda63baa -p <bounded-prompt>`.
The initial Opus call used `--session-id`; read access was limited to both audited
worktrees and `/tmp/dockit-df058-implementation-20260921`. Prompts, JSONL, direct
quota evidence and test logs remain there; the archive preserves portable outcomes.

## 2026-09-19 - Replacement roadmap after operator scope correction

**Status: AGREED FOR PLANNING with conditions incorporated; no source GO.**
Carlos rejected the first roadmap because it left prerequisite/retry controls
for later. The executor accepted the scope error and replaced the roadmap;
the earlier agreement below remains historical evidence. The deliverable now
covers the complete causal loop through a real integrated adopter pilot.

The executor resumed exact `claude-opus-5[1m]`, high effort, in the same session
`775e8c6d-1595-4089-a750-0c1c3d0c0cf4` under the already-recorded D-020 Fable
quota evidence. The round-2 restricted read-only command was reused with the
replacement prompt on stdin. Opus needed no additional file reads, made no
writes and assessed the proposal against the existing source baseline and
prior discussion. This is a planning verdict, not an independent run of the
proposed mechanisms or an exact-tree review of these documentation edits.

Opus agreed that the prior scope was too small and that the replacement fits
D-009/D-011: DocKit supplies the contract, checker and record writer; the adopter
owns probes and invocation in its existing mutation command; ForgeOS retains
runtime authority. No future ForgeOS implementation is a prerequisite here.

Its conditional verdict was AGREED FOR PLANNING. The executor incorporated
all four required integrity corrections and both wording corrections:

1. Derive integrated/tested adoption from a rerunnable negative integration
   artifact and fresh, matching execution evidence; copied scripts or an
   operator/agent assertion cannot claim a protected mutation path.
2. Detect record deletion/truncation/rewriting against committed history and
   retained append checkpoints, not merely valid syntax. Preserve continuity
   of uncommitted events without a product release for every attempt; never
   claim tamper-proofing against control of all evidence.
3. Stable failing-dependency identity lives in the reviewed declaration;
   changing it triggers reassessment instead of resetting the budget.
4. Limit the initial new schema to stable identity and fields exercised by
   the two actual reproducers. Link existing review/authority/acceptance
   records rather than inventing generic speculative fields.
5. The current source candidate is reviewed under existing D-020. New limits
   start operating at the integrated pilot, not retroactively on their own
   unimplemented code.
6. Usability is a declared criterion followed by attributed real acceptance
   evidence; the generic checker does not independently certify real use.
   Failures gate only the opted-in project entrypoint, not chat or Stop/session
   authority. Recovery remains available after ordinary budgets expire.

The first accepted improvement must show failed-prerequisite refusal before
mutation, equivalent-retry refusal despite renaming, corrected-evidence
continuation, supported-security-finding blocking, recovery after budget
exhaustion, session continuity and actual user-path acceptance. Source
publication is not incident-remediation acceptance. Riego remains an optional
pilot rather than a dependency, and selective fleet delivery follows evidence.

Temporary evidence: `/tmp/dockit-df058-consensus-20260919/opus-round3.txt`,
`opus-round3.jsonl` and `opus-round3-result.md`. Durable outcome and reasoning
are recorded here; temporary transcripts are not an archival guarantee.

Replacement prompt SHA-256: a0143a0675304a9f0bf4bedcc8d1e4edbf7329f1a2f2621d1ce7bf1390f0ac0e.
Verdict text SHA-256: 192ed066c4f4201bf3a64aff4f5431494ef7c199d8238032d412a4c2f5f1dc61.

## 2026-09-19 - DF-058 planning consensus with exact Opus

**Status: superseded by the operator-corrected complete-delivery plan above.**
The two-round agreement below was real, but its scope was insufficient: it
improved documentation while deferring the controls needed to address the
incident. Preserve it as history, not an implementation instruction. The live
sequence is now in `docs/ROADMAP.md`. No source-release GO was ever issued.

- Source baseline: commit `811077abd80a68cdf7a26671fe450557e8c55f77`, version
  4.15.0, clean local main matching the local origin/main tracking ref.
  Source tree: b0f05917283183c99ef2d7b16e74e1d353848140.
- Preferred model: exact `claude-fable-5-1`, effort high, session
  `7dedee7b-1e11-429f-b4ba-503dc93d50ca`. One attempt returned HTTP 429 and
  "You've reached your Fable limit." It produced no review.
- Effective auditor: exact `claude-opus-5[1m]`, effort high, session
  `775e8c6d-1595-4089-a750-0c1c3d0c0cf4`, resumed for the second round.
  Result telemetry confirms that exact requested model, canonical
  `claude-opus-5`, and context window 1000000; no alternative reviewer or
  subagent was used.
- Command: `claude -p --model 'claude-opus-5[1m]' --effort high --restricted
  --permission-mode plan --tools Read,Glob,Grep --allowedTools Read,Glob,Grep
  --strict-mcp-config --mcp-config '{"mcpServers":{}}'
  --add-dir /tmp/dockit-df058-consensus-20260919 --output-format stream-json
  --verbose --session-id 775e8c6d-1595-4089-a750-0c1c3d0c0cf4` with the
  first prompt on stdin. Round 2 used `--resume` with that same ID and
  `--permission-mode dontAsk`; all other model/tool restrictions remained.
  Fable used the same restricted invocation with its exact model/session.
- Capability: primary-file Read/Grep inspection, no shell, external services,
  writes or independent test execution. The executor supplied Git identity and
  validation evidence. Plan-mode scaffolding prompted one unavailable Write
  call to an operator plan path; the tool rejected it and no file was created.
  Round 2 used read-only tools without plan mode. Do not describe supplied
  test results as independently executed by Opus.
- Baseline validation: existing validator returned ten PASS-shaped results,
  five explicitly skipped; version sync was 9/9. No smoke-suite rerun or live
  Riego/infra acceptance was claimed in this planning session.
- Local evidence: prompts, JSONL results and baseline packet under
  `/tmp/dockit-df058-consensus-20260919/`; these are temporary transcripts,
  not a durable archive guarantee. This registry preserves the causal record.
  Round-2 prompt SHA-256:
  c8a4d449481f62d20b5619df8b3cc6077713667bed0634a2386fe40394d3ca22.
  Final verdict text SHA-256:
  ba0fc60c677f9e4998967141e2e37bb0feb1f63be60874aa05d56eb069abe6ed.

### Round 1 - CHANGES REQUIRED

Opus corroborated the stale source snapshot and verified that exact duplicate
H2 matching misses the actual Do Not Touch aliases. It confirmed that adding
config cannot honestly exercise four of the five skipped checks; Trace needs
an anchor, an honest activation date and CI commit history. It accepted
additive skip metadata while preserving existing status and exit contracts.

Disagreements remained: Opus initially wanted handoff-shape entirely opt-in,
opposed an umbrella DF convention, and wanted fleet delivery removed from the
release scope. The executor accepted the factual corrections, distinguished
source publication from eventual rollout, and proposed default size-only WARN
with explicitly configured content checks. Existing DF-003/006/010 were mapped
before creating new backlog entries. No undocumented policy became active.

### Round 2 - CONSENSUS STATUS: AGREED

Opus explicitly accepted the executor's compromise and withdrew the claim that
delivering the advisory had no adopter value. Both parties agreed:

1. Honest reporting fixes misleading coverage, not the entire delivery failure.
   Keep status/exit compatibility; count skips explicitly, before quiet filtering.
2. Default size-only WARN at a provisional configurable 200 lines. Grammar-based
   content checks require configured scope, canonical title boundaries/aliases
   and explicit current-version fields. Strict opt-in can fail contracted
   deterministic violations; length remains advisory. Document new WARN/SKIP
   displays and distinguish unconfigured content checks from exercised ones.
3. Source enables both applicable Trace and handoff checks, with the real
   activation date, anchor/footer evidence and full CI Git history. Do not
   invent external dependencies or phase grammar to obtain an artificial 10/10.
4. Preserve HANDOFF history in a linked archive, then exclude source-only
   archives from fresh init targets. Never delete the source's historical
   evidence or an existing adopter's archives. Test config regeneration too.
5. No new umbrella DF convention. Preserve the original intake provenance;
   narrow/reorder DF-058 for skip reporting, reuse DF-003 and DF-006, and keep
   DF-010 distinct. New later contracts, not this bookkeeping exercise, may
   justify DF-059+. The overall incident stays open.
6. One source candidate, exact independent source review, one real clean
   adopter pilot, then separately scoped selective delivery. Routine sync also
   carries copy-strategy scripts; planned delivery includes scripts wherever
   still outdated plus guidance/config recipes. D-021 template-currency limits
   and protected worktrees remain binding. Riego is not a blocking dependency.
7. No profile/gate/budget/attempt schema in v4.16.0. Future prerequisite evidence
   and mechanical retry grouping need separate contracts. Project probes and
   ForgeOS authority stay outside the validator; budgets never auto-approve
   supported findings or prevent recovery.

The executor accepted the three final non-blocking amendments: title-boundary
matching, source-archive pruning only in generated init targets with regression
coverage, and no premature DF-059+ entries. No substantive disagreement remains
on this roadmap. The agreed discussion predates these documentation edits;
this is not an exact-tree audit of the resulting docs or future implementation.

## 2026-09-12 - Exact Opus audit of the fleet-rollout closeout

- **Preferred auditor evidence**: exact `claude-fable-5-1` at high effort was
  retried three times and returned HTTP 429 with `You've reached your Fable
  limit.`; Claude `/status` showed the Fable weekly pool at 100% with reset on
  2026-09-16 14:00 UTC.
- **Effective auditor**: exact `claude-opus-5[1m]`, high effort, session
  `1c419dfc-06bd-4445-9101-0c9a1646734b`. The command explicitly selected that
  model and effort, prohibited edits and subagents, and limited the review to
  read-only inspection.
- **Auditor capability boundary**: no Bash/Git command tool materialized in
  the audit session. Opus read repository files and Git reference files through
  its read/glob tools; candidate tree, binary-diff digest, branch containment,
  validation execution and fleet counts remained executor-supplied evidence.
  The auditor cross-checked the documented ledger and reported no commit-string
  typo, but did not independently execute those identity or validation claims.
- **Round 1 target**: base
  `1301ffc55b078693c790167e0ecae9f642dc67f1`, proposed version 4.14.2,
  16 staged paths, tree `84c69f2d772bb6a4b5d9b7fa622376ea5b91989a`, binary diff SHA-256
  `c68b3aa80116499dbb5e7c52a3681ab74cdc4e85be7707d9e247c112320d424a`.
- **Round 1 verdict**: `GO WITH REQUIRED CHANGES`; two HIGH, five MEDIUM,
  four LOW and two NOTE findings.

### Round 1 reconciliation

- **A1 HIGH - AGREED**: the new HISTORY entry omitted six staged paths. The
  v4.15.0 entry now enumerates every final candidate path.
- **A2 HIGH - AGREED**: the Travel Ledger timezone explanation was false, while
  LLM-DocKit had a separate real UTC conversion defect. Travel Ledger 0.9.14
  fixes its omitted HISTORY footer hash and passes DocKit 10/10. The central
  validator now uses `TZ=UTC` plus Git `format-local`, with an offset regression;
  DF-057 preserves both causes without conflation.
- **A3 MEDIUM - AGREED**: MED's active worktree has neither the selected policy
  section nor its marker pair. The ledger no longer calls it a partial policy
  copy; it distinguishes that protected checkout from the published clean-
  worktree commit.
- **A4 MEDIUM - AGREED**: PiHA-Deployer retained its evidenced 4.9.5 /
  `723afb4` state. Pre-registration sentinels apply only where the complete
  prior template is unprovable.
- **A5 MEDIUM - AGREED**: the protected primary `devenv`, `forgeos`, and
  `devenv-entry` worktrees contain additive uncommitted policy edits; MED was
  not locally edited with the policy. The receipt states both facts.
- **A6 MEDIUM - AGREED**: manual pre-registration state was not reproducible.
  `dockit-sync.sh --init-state --untracked-existing-adoption --project <path>`
  now creates the honest identity and complete baselines under constrained,
  tested option combinations.
- **A7 MEDIUM - AGREED**: this review is now recorded here with exact model,
  session, candidate and capability boundaries.
- **A8 LOW - AGREED**: the `forgeos-convergence` revision is explicitly limited
  to its unmerged feature branch.
- **A9 LOW - AGREED**: no-bump rationales now cite ForgeOS convergence's
  integration-line version assignment and House Thermal Monitor's explicit
  documentation-only rule.
- **A10 LOW - AGREED**: the receipt says selected-policy convergence and notes
  that Irrigation Portal's commit also carries its independently authorized
  0.9.0 feature release.
- **A11 LOW - AGREED**: HANDOFF now includes v4.14.0, v4.14.1 and the final
  `1301ffc` audit-record commit in its immediate release chain.
- **N1 NOTE - AGREED**: all claims the auditor could not reproduce are labelled
  executor evidence rather than independent execution.
- **N2 NOTE - AGREED**: `.dockit-enabled` is documented as a presence marker;
  empty and comment-only forms are both accepted instead of being represented
  as one canonical byte shape.

### Round 2 verification and findings

- **Target**: tree `59c65c6fdfe3e80ac33c26b3b4f40d7755db7b94`, binary
  diff SHA-256 `fd6fa0d7f5bbe4d2ed02f6877688a970ad0a9e51e4d82ec6de04d0a427e1c2e0`,
  21 staged paths.
- **Independent execution**: a Bash/Git surface was available in this round.
  Opus independently reproduced tree and diff identity, 9/9 version sync,
  10/10 DocKit, shell syntax, diff hygiene, all 35 remote-branch containment
  checks, exact 49/38/11 inventory arithmetic, exact registration set equality,
  37 current sections plus markerless MED, Home Infra ancestry, the unmerged
  ForgeOS convergence branch and both no-bump rationales. It did not run the
  nominal dry-run because that command acquires transient locks in adopter Git
  directories; its read-only section-hash comparison reproduced the substance.
- **Verdict**: `GO WITH REQUIRED CHANGES`; one HIGH, two MEDIUM, one LOW and
  one NOTE, with no disagreement.
- **B1 HIGH - AGREED**: two legacy smoke fixtures still built UTC-labelled
  expectations with Git `format:`. They passed 82/82 under UTC but only 75/82
  under Europe/Madrid. Both now use `TZ=UTC` plus `format-local`; both host
  timezones are required in the replacement gate.
- **B2 MEDIUM - AGREED**: DF-057 and ROADMAP now record the validator migration
  census, name `buzz-lab` and `infra-portal` as the currently detected false-UTC
  anchors, and require evidence repair rather than validator reversion.
- **B3 MEDIUM - AGREED WITH STRONGER REMEDIATION**: instead of warning while
  still overwriting, init-state now refuses to cross the pre-registration
  boundary unless explicit `--force` is supplied. The error names both identities; tests
  cover sentinel preservation, evidenced-provenance preservation, idempotence
  and the forced escape.
- **B4 LOW - AGREED**: this block records the changed tool capability,
  independently reproduced axes, findings and verdict.
- **N3 NOTE - AGREED**: manifest column alignment is corrected.

### Round 3 closure and publication

- **Target and publication**: base
  `1301ffc55b078693c790167e0ecae9f642dc67f1`, tree
  `dc6659ba04143e0cb39db109c5623570398f584c`, binary diff SHA-256
  `9faa58b4d3cc32d78577061b0d68835aea4d0916cc25358b39b839ec7327cb17`,
  21 paths. The exact tree is published on `origin/main` as
  `761a99de144f0d6ad51b9da77da57d295dd9680a`.
- **Independent execution**: Opus reproduced the complete identity, 9/9
  version sync, 10/10 DocKit, 85/85 smoke results under UTC, Europe/Madrid,
  Pacific/Kiritimati and Pacific/Midway, 35/35 remote containment, exact
  49/38/11 inventory, the DF-057 census and all seven identity-crossing cases.
- **Closure**: B1-B4 and N3 are closed. The narrower pre-registration guard is
  accurately documented and leaves ordinary evidenced-version re-baselining
  unchanged. Round-1 A1-A11 and N1-N2 remain closed, with no disagreement.
- **Verdict**: `GO` for commit and push of that source tree only.
- **Identity integrity**: the executor reports that a pre-commit comparison
  typo was confined to its local guard string. A narrow same-session check
  independently confirmed the prompt digest, recomputed the tree and digest,
  proved no candidate byte changed and returned `IDENTITY INTEGRITY: GO`.
- **C1 LOW - IMPLEMENTED IN THIS FOLLOW-UP**: 14 registered adopters currently
  carry pre-registration identity. CHANGELOG, HOW_TO_USE and D-022 state that a
  reviewed full apply is the normal graduation path, selective apply preserves
  the sentinel, and `--force` is not a shortcut to claimed currency.
- **N4 NOTE - IMPLEMENTED IN THIS FOLLOW-UP**: DF-057 distinguishes intentional
  local-calendar date-only lookups with no UTC label from the corrected
  UTC-labelled timestamp path.

The corrections add a sync capability and repair validator behavior, so the
candidate moved from documentation-only 4.14.2 to backward-compatible minor
4.15.0. The audited source tree is published; only this non-behavioral review
record and the two recommended clarifications remain in the follow-up commit.

## 2026-09-12 - Exact Opus audit of the v4.14.0 selective-sync candidate

- **Preferred auditor evidence**: three exact `claude-fable-5-1` high-effort
  attempts returned HTTP 429 with `You've reached your Fable limit.`; Claude
  `/status` showed Fable week 100%, reset 2026-09-16 14:00 UTC, while the
  all-model pool retained capacity.
- **Effective auditor**: exact `claude-opus-5[1m]`, high effort, 1M context.
  Command explicitly set `--model 'claude-opus-5[1m]' --effort high`, supplied
  no fallback model, used restricted/plan mode, allowed only file reads and
  read-only Git commands, and requested no subagents. CLI telemetry identified
  Opus as the canonical result model and `subagent_stats.spawned: 0`; a tiny
  Haiku internal-CLI usage entry was not an auditor substitution and produced
  no finding or verdict.
- **Round 1 target**: base `e51fc6f64465fd28716c0e1eae374c70be9e3247`,
  candidate tree `dfd3627a0c1cac53889e8e30db73242e26690ebe`, binary
  diff SHA-256 `6d1b3d1739175c521116af0c3fce217dcf9015768dc1883da55b690e99760750`.
- **Round 1 validation packet**: 4.14.0 markers 9/9, DocKit checks 10/10,
  validator smoke 62/62, `git diff --check` PASS.
- **Round 1 verdict**: `GO WITH REQUIRED CHANGES`.
- **Round 2 target**: candidate tree
  `4dfb5923628a58f5340d0610c892e78a3305a214`, binary diff SHA-256
  `74b69d3ee8d527e4847f4d55129f471fd2d46a822ed20730428d4399d827e529`.
- **Round 2 validation packet**: markers 9/9, DocKit 10/10, smoke 71/71,
  `git diff --check` PASS, and real fleet dry-run 21 eligible / 2 partial / 0
  errors with one parseable 23-project JSON array.
- **Round 2 verdict**: `GO WITH REQUIRED CHANGES`; A1 remained partial because
  whole-file creation lacked baselines, and the round-1 diff hash was
  mistranscribed. Opus also recommended closing live-lock report loss,
  malformed-state baseline loss, and ambiguous rollback JSON before release.
- **Round 3 target**: candidate tree
  `b6a3d02cb8899bba86d9e7b27a10ef8942ffbee5`, binary diff SHA-256
  `280fbd418bb54511089cade6b6bf10074dab096905d9efe62fa1c7c47b2a5824`.
- **Round 3 validation packet**: markers 9/9, DocKit 10/10, smoke 75/75,
  shell syntax and `git diff --check` PASS, and a freshly repeated fleet
  dry-run with 21 eligible / 2 partial / 0 errors.
- **Round 3 verdict**: `GO`; no BLOCKER, HIGH, or MEDIUM findings remained.
  Opus identified two optional LOW hardening cases and four NOTES. The executor
  closed both LOW items plus the stale-count and branch-test NOTES; the two
  remaining NOTES were accepted as explicit reporting/deployment boundaries.
- **Round 4 release target**: tree
  `34915aa08174e217cb58c504ef04c44c9216c990`, binary diff SHA-256
  `72bc3edf1619669e736a53819ece19372e7c5cb9711738601e8a5a3e5c0a1d4d`.
- **Round 4 validation packet**: markers 9/9, DocKit 10/10, smoke 78/78,
  shell syntax and `git diff --check` PASS, and real fleet dry-run 21 eligible /
  2 partial / 0 errors.
- **Round 4 verdict**: final `GO`; no BLOCKER, HIGH, MEDIUM, or LOW findings.
  The audited tree matched the staged Git tree exactly and was published as
  source commit `1d44785e3dbc60b71c475d125f436ba110959e5d`.
- **Round 5 documentation target**: tree
  `a0e2e230821f35e0139f8417dd01ca0a4804957c`, binary diff SHA-256
  `b9445e19b980e72977d037e94934b2c6caf161e04e9b7d04d8753a11aec9ee25`,
  limited to HANDOFF, HISTORY, and this review registry.
- **Round 5 validation packet**: markers 9/9, DocKit 10/10, and
  `git diff --check` PASS.
- **Round 5 verdict**: `GO`; it confirmed the release identities and authority
  boundary, then raised two NOTES that v4.14.1 closes before adopter rollout.
- **Round 6 patch target**: tree
  `80906357030fd225131cc7578c6941038cf823e6`, binary diff SHA-256
  `1f2b1111aa8537345aa49ab8d6ea4e5ed2ccbc95b88a7e979c20872bfaa0b48d`,
  VERSION 4.14.1 over published `1d44785`.
- **Round 6 validation packet**: markers 9/9, DocKit 10/10, smoke 78/78,
  `git diff --check` PASS, and fleet dry-run 21 eligible / 2 partial / 0 errors.
- **Round 6 verdict**: `GO`; E1/E2 were closed. Opus raised three wording NOTES
  distinguishing tree IDs from commits, extending the rule to HANDOFF Trace
  Anchors, and documenting why this registry can retain formatted tree hashes.
- **Round 7 release target**: tree
  `c8845704726f0572a67d5287102e0470814794b1`, binary diff SHA-256
  `204c7fc0813f30872fe95146ecf4dc9b2bcf12f7b37c2f44ed711c9c4f67bdbf`,
  VERSION 4.14.1 over published `1d44785`.
- **Round 7 validation packet**: markers 9/9, DocKit 10/10, smoke 78/78,
  `git diff --check` PASS, and fleet dry-run 21 eligible / 2 partial / 0 errors.
- **Round 7 verdict**: final `GO`; F1/F2/F3 were closed with no
  BLOCKER/HIGH/MEDIUM/LOW findings. The exact audited tree was committed and
  pushed as `3d380250bdd88851cf26a74c3091ccc483810a42`.

Tree and other non-commit candidate IDs may remain backtick-formatted in this
review registry because durable Trace does not scan it. HISTORY and HANDOFF
Trace Anchors follow D-020 instead; commit provenance follows D-019.

### Findings and executor reconciliation

- **A1 BLOCKER - AGREED**: selective apply preserved full template identity by
  skipping state writes entirely, which also discarded the delivered section's
  conflict baseline. The correction merges delivered section hashes while
  preserving prior `template_version`/`template_ref`; a regression proves a
  later local edit conflicts and survives rollback byte-for-byte.
- **A2 HIGH - AGREED**: partial and excluded adopters looked indistinguishable
  from current. Selected sections now report explicit current, partial,
  excluded, updated, conflict, and error outcomes in text and JSON.
- **A3 HIGH - AGREED**: 62/62 overstated new-feature coverage. The first
  correction reached 71/71; the final matrix reaches 78/78 and exercises state
  merge/conflict, whole-file and repeated selectors, partial/excluded/current,
  invalid combinations and selector forms, missing file, pre-existing
  validation failure, branch collision, lock failures, and attributable
  `--all --json` output.
- **A4-A12 - AGREED WITH MODIFICATION**: quota-exhaustion wording and evidence
  destination were tightened; fleet JSON, literal selector matching,
  prevalidation, whole-file unknown-section checks, selective branch naming,
  skip-path rejection, and change-only warnings were addressed. Pre-existing
  validation failure is classified without mutation rather than treated as a
  new sync failure.
- **A13-A14 - NOTE**: helper duplication and historical insertion-before-footer
  ordering do not affect correctness and are deferred.
- **A15 - DISPUTED AS A CHANGE, ACCEPTED AS A DOCUMENTED CHOICE**: the
  SessionStart payload already mandates reading `LLM_START_HERE.md`; duplicating
  exact model IDs in the bootstrap would create a second fleet value that can
  drift. D-020 records the single-source choice.
- **A16 - AGREED**: D-020 now disambiguates the older, qualified MED D-020.

### Round 2 findings and executor reconciliation

- **B1 HIGH - AGREED**: the section-hash code had landed in `sync_copy` rather
  than the `section-merge` file-creation branch. It now records every template
  section only on the correct path; regressions prove all baselines exist and a
  later local policy edit conflicts and survives rollback.
- **B2/B9 MEDIUM/NOTE - AGREED**: a live lock used `die`, aborted fleet JSON,
  and the EXIT trap could delete the other process's lock. Lock acquisition now
  returns a project error, preserves the holder's lock, and continues `--all`;
  a heterogeneous fleet regression verifies all three project entries remain.
- **B3 MEDIUM - AGREED**: the round-1 diff hash was copied incorrectly despite
  the correct tree. It is corrected above from the retained round-1 snapshot.
- **B4/B8 MEDIUM/LOW - AGREED**: selective state parsing now rejects malformed
  `section_hashes` with a precise reason and rolls back both state and files;
  it cannot silently discard untouched baselines.
- **B5 MEDIUM - AGREED**: each apply rollback now adds an attributable
  project-level error entry; prior `UPDATED` entries no longer stand alone.
- **B6/B7/B10/B11 - AGREED WITH MODIFICATION**: coverage is now heterogeneous
  and 78/78, branch collision retains `-selective`, the path/section no-space
  contract remains valid, and CHANGELOG names the expanded scope.
- **B12 - CLOSED FOR ROUND 3**: this registry records the round-3 candidate,
  validation packet, and `GO`. The executor voluntarily hardened the remaining
  LOW/NOTE cases, so that replacement tree receives one final same-session
  audit before release.

### Round 3 findings and executor reconciliation

- **C1 LOW - AGREED**: non-holder lock failures now carry explicit directory or
  file diagnostics, and the caller retains a non-empty fallback. A regression
  forces lock-directory failure and verifies the attributable message.
- **C2 LOW - AGREED**: selective state validation now accepts only a non-empty
  lowercase 64-character SHA-256 value, quoted or unquoted. An empty quoted
  baseline fails and preserves state byte-for-byte.
- **C3 NOTE - AGREED**: the A3 narrative now separates the historical 71/71
  round from the final 78/78 suite instead of leaving an apparently stale
  count.
- **C4/C6 NOTE - ACCEPTED AS BOUNDARIES**: conflict plus project rollback are
  intentionally two report entries for one event, and a real adopter apply is
  still a downstream gate rather than source-release evidence.
- **C5 NOTE - AGREED**: a real selective `--git-branch` collision regression
  now verifies that the timestamp fallback retains the `-selective` suffix.

### Round 4 findings and executor reconciliation

- **D1 NOTE - AGREED**: the round-3 summary now states two LOW findings and
  four NOTES, distinguishing the four closures from two accepted boundaries.
- **D2 NOTE - AGREED**: the round-4 release identity and final `GO` are recorded
  by the immediate post-release documentation vehicle rather than by trying to
  embed a self-referential tree hash in the audited tree.
- **D3 NOTE - ACCEPTED**: the branch-collision case is regression lock-in, not
  proof of a round-3-to-round-4 fix; the two other added cases discriminate.

### Round 5 findings and executor reconciliation

- **E1 NOTE - AGREED**: the missing round-4 reconciliation is now explicit
  above instead of recoverable only from the summary verdict.
- **E2 NOTE - AGREED**: D-020 and the managed policy now reserve backtick-quoted
  HISTORY and HANDOFF Trace Anchor hashes for commits under durable Trace.
  Candidate tree hashes go in this registry when it exists, otherwise remain
  plain text on those surfaces; D-019 commit classification remains intact.

### Round 6 findings and executor reconciliation

- **F1 NOTE - AGREED**: D-019 and D-020 now cross-reference the object-type
  boundary. Only non-commit IDs become plain text; commits remain backticked,
  and cross-repository commits use `external=repo@hash`.
- **F2 NOTE - AGREED**: the managed policy and D-020 apply the same rule to
  HISTORY and HANDOFF Trace Anchors, the two surfaces durable Trace validates.
- **F3 NOTE - AGREED**: this registry now states why candidate tree IDs can
  remain formatted here without colliding with durable Trace.

### Round 7 finding and executor reconciliation

- **G1 NOTE - ACCEPTED**: the fleet policy references D-019's Trace
  `external=repo@hash` field, while the separately excludable trace-protocol
  section documents its syntax. The clause applies only when durable Trace is
  enabled and is self-explanatory; no source change is required before the
  single-adopter pilot.

### Corrected-candidate fleet preview

The real read-only command `dockit-sync.sh --dry-run --all --json --only
LLM_START_HERE.md:independent-review-policy` produced one parseable 23-project
array: 21 full adopters would insert the section, while `med` and
`msgvault-lab` were explicitly reported as partial adopters without markers;
there were no errors. No downstream file or state was changed.

### Release boundary

The final 78-case implementation tree received exact same-session Opus `GO` and
was published as `1d44785`. The v4.14.1 evidence correction then received final
Opus `GO` on its exact tree and was published as `3d38025`. Neither release
authorizes downstream apply, commits in adopters, global configuration, runtime,
or infrastructure changes. One reviewed full-adopter selective apply remains
the next independent rollout gate.

## 2026-07-16 - Post-ship audit of the v4.13.0 session-aware Stop gate

- **Auditor**: Claude
- **Audit target**: `b718d23` (`feat(hooks): cut v4.13.0 session-aware Stop gate`)
- **Outcome**: blocked; one lifecycle regression reproduced
- **Recovered**: 2026-07-18 from the `dev_claude_LLM-DocKit` tmux pane before
  VM/NAS shutdown
- **Operator decision**: correction explicitly authorized in the pane; no code
  changes were made there

### Finding

Claude Code Stop runs after turns. The implementation treated successful Stop
as permanent session termination and called `cleanup_baseline` after both a
normal PASS and `stop_hook_active: true`. In an inherited-dirty read-only
fixture, turn one passed and deleted the baseline; turn two in the same session
then failed stale date checks because attribution state no longer existed.

This is blocking for home-infra, the adopter that originally demonstrated the
dirty-inherited case. The 56-case v4.13.0 matrix did not include two successful
Stop events under one `session_id`, so it could not expose the regression.

### Accepted correction

- Remove baseline cleanup from every Stop path.
- Keep seven-day pruning as eventual cleanup for abandoned sessions.
- Refresh the baseline slot mtime on Stop so long-lived active sessions are not
  pruned by another SessionStart.
- Add a multi-turn regression proving two successful inherited-dirty Stops and
  an active Stop all retain the same baseline.
- Cut the fix as v4.13.2 because v4.13.1 was subsequently assigned to the
  separate DF-053 Codex installer safety patch.

### Scope that remains valid

The audit accepted the rest of v4.13.0: per-`session_id` isolation, HEAD plus
tracked-diff fingerprinting, resume/compact no-overwrite, fail-closed state,
real validator reasons, limited date-check skip, untracked exclusion,
`stop_hook_active` one-block semantics, and the post-sync warning without
auto-commit. DF-054 isolates the baseline lifetime regression; it does not
reopen those accepted parts of DF-052 or D-017.

---

## 2026-05-03 — Consensus Protocol as a named primitive of LLM-DocKit

> Historical entry. D-011 supersedes the ownership claim: the full proposal now
> lives in `docs/archive/CONSENSUS_PROTOCOL_PROPOSAL.md`, and LLM-DocKit keeps
> only the registry/substrate role.

- **Decision**: Adopt the propose / critique / arbitrate pattern as a
  named primitive of LLM-DocKit, with explicit invocation thresholds, a
  structured REVIEWS recording format, defined failure modes, and an
  explicit relationship with the existing `DOWNSTREAM_FEEDBACK.md` + 
  `*_PROPOSAL.md` channels. Implementation is scoped to documentation —
  no code changes in this round. The full proposal lives at
  `docs/archive/CONSENSUS_PROTOCOL_PROPOSAL.md`; the original path is now a
  stub.
- **Proposer**: Claude Opus 4.7 (1M context)
- **Critic**: GPT-5
- **Arbiter**: Carlos
- **Rounds**: 5
- **Outcome**: closed-accepted
- **Triggered by**: an audit (Tomatic v0.1.5) surfaced DF-029 (this
  repo) and DF-003 (home-infra-protocol). The same audit revealed that
  the back-and-forth pattern between two LLMs and an arbiter had been
  producing visibly better decisions than any single LLM alone — and
  that the pattern was nameless. Carlos identified that ForgeOS will
  need a "consensus module" and that this pattern is the proof of
  concept.

### Decisions accepted

- **The pattern is consensus, not review**: the back-and-forth is a
  mechanism for *reaching* a decision, not for *gating* one already
  made. Therefore the artefact is named `CONSENSUS_PROTOCOL_PROPOSAL.md`,
  not `CROSS_LLM_REVIEW_PROPOSAL.md`.
  - **Proposed by**: Carlos.
  - **Objection considered**: an earlier Claude formulation framed it
    as "cross-LLM review", which made it sound like a quality gate;
    GPT-5 also accepted the rename without resistance.
  - **Why this resolution**: review is a single pass at the end;
    consensus is N rounds with explicit roles, iteration, arbitration,
    and closure. Calling the latter "review" empequeñece the
    primitive and would cause future sessions to under-invoke it.
  - **Risk accepted**: the word "consensus" is loaded (political
    overtones, conflict-resolution overtones); the proposal hedges
    by stating up-front that "consensus does not certify correctness;
    it certifies that the decision was deliberated".
  - **Implementing artefact**: `docs/archive/CONSENSUS_PROTOCOL_PROPOSAL.md`
    (archived by D-011; originally `docs/CONSENSUS_PROTOCOL_PROPOSAL.md`).

- **Densidad sobre brevedad**: REVIEWS entries preserve causal
  reasoning, not bullet summaries. A future reader six months out
  must be able to reconstruct why a decision was correct, not just
  what it was.
  - **Proposed by**: Carlos (correcting an earlier GPT suggestion to
    make REVIEWS compact).
  - **Objection considered**: GPT-5 had argued REVIEWS should be
    compact bullets ("aceptado X, rechazado Y") to avoid prose drift;
    Carlos pointed out that compacting to bullets loses the very
    signal that distinguishes "this system learns" from "this system
    keeps a changelog". GPT-5 then accepted the amended formulation
    ("rico en causalidad, no largo por defecto"), which is the
    resolution.
  - **Why this resolution**: an audit trail without causal reasoning
    is shallow; a future session reading "rejected: prometer no
    volverá a pasar" without knowing the rationale cannot extend the
    lesson to a new context. The now-archived Consensus Protocol
    Proposal codified the structured format that satisfied both objectives:
    causality-rich without verbatim transcript.
  - **Risk accepted**: REVIEWS entries grow longer than other LLM-DocKit
    artefacts; the trade is intentional.
  - **Implementing artefact**: proposal *Recording mechanism* and
    *What to include and what NOT to include* sections.

- **Three roles: proposer, critic, arbiter**: explicit role separation
  with the rule that the same human or model may not occupy two roles
  simultaneously within a single decision.
  - **Proposed by**: Claude (with the original formulation).
  - **Objection considered**: GPT-5 endorsed the structure; raised the
    risk of "critic capture" (the critic agrees with everything),
    which made it into the *Failure modes* section.
  - **Why this resolution**: role separation is what makes the protocol
    different from "ask another LLM to review"; without enforced
    separation the pattern collapses to informal cross-checking.
  - **Risk accepted**: when only one LLM is available, the protocol
    runs with reduced guarantees (same model alternating); the
    proposal documents this as an explicit weaker mode.
  - **Implementing artefact**: proposal *Roles* section.

- **Invocation thresholds as a list, not as discretion**: contract
  changes, multi-repo spans, security/persistence, multi-week
  reversibility, precedent-setting. Routine work explicitly excluded.
  - **Proposed by**: GPT-5.
  - **Objection considered**: Claude had originally suggested
    "important decisions" without enumeration; GPT-5 pointed out that
    without enumeration the protocol either gets invoked for
    everything (ceremony) or for nothing (ignored). Claude conceded.
  - **Why this resolution**: a vague threshold is worse than no
    threshold because it shifts the cost from "deciding to invoke"
    to "deciding what counts as important". An enumerated list
    removes that cost.
  - **Risk accepted**: the enumeration may miss a category that
    becomes important later; the proposal's *SHOULD/SHOULD NOT*
    framing leaves room for explicit operator override.
  - **Implementing artefact**: proposal *Invocation thresholds*
    sections (both directions).

- **Failure modes are part of the contract, not an afterthought**:
  non-convergence, arbiter unavailable, decision later overturned,
  critic capture — all named with mitigations.
  - **Proposed by**: GPT-5 (asking what happens when LLMs disagree
    across multiple rounds).
  - **Objection considered**: Claude initially had not addressed
    failure cases; GPT-5 pushed for explicit failure-mode handling,
    framing it as "the protocol must be honest about its own
    limits". Claude agreed and drafted the *Failure modes and
    recovery* section.
  - **Why this resolution**: a protocol that pretends not to fail is
    untrustworthy. Naming the failure modes lets future sessions
    recognise them and apply the documented mitigations rather than
    invent ad-hoc workarounds.
  - **Risk accepted**: the failure-mode list is non-exhaustive; new
    modes will surface in real use and be added.
  - **Implementing artefact**: proposal *Failure modes and recovery*.

- **Auto-validation: the protocol designed itself**: the proposal was
  produced by the very protocol it describes. This is recorded
  explicitly as evidence that the protocol is at least workable.
  - **Proposed by**: Claude.
  - **Objection considered**: GPT-5 raised the risk that
    self-validation is circular; Claude argued the alternative is
    worse (a protocol designed without using it has no real-world
    test). The agreed framing is "this does not prove the protocol is
    correct; it does suggest it is at least workable".
  - **Why this resolution**: the self-test is a property of the
    artefact, not a claim of correctness. Future sessions reading
    the proposal can verify the property by checking the REVIEWS
    entry against the proposal and confirming the deliberation
    followed the rules it was producing.
  - **Risk accepted**: future readers may misinterpret the self-test
    as a stronger claim than intended; the framing in the proposal
    explicitly defuses that.
  - **Implementing artefact**: proposal closing paragraph.

- **ForgeOS as precedent, not as requirement (mirror of the sibling
  proposal)**: ForgeOS is mentioned in one section as a future
  consumer; no field, role, or rule is motivated by ForgeOS
  speculation.
  - **Proposed by**: GPT-5.
  - **Objection considered**: Carlos affirmed that ForgeOS is part of
    the motivation; Claude argued that motivation has informational
    value even if it is not a constraint; GPT-5 agreed on condition
    that the proposal be useful for any LLM-DocKit project regardless
    of ForgeOS.
  - **Why this resolution**: a primitive that works for any
    DocKit-scaffolded project is a stronger primitive than one
    designed for a specific future product. ForgeOS, when it lands,
    can extend; it should not constrain.
  - **Risk accepted**: same as in the sibling proposal — ForgeOS may
    later need extensions; those go through their own consensus runs.
  - **Implementing artefact**: proposal *Future consumer / precedent*.

### Decisions rejected

- **Compact REVIEWS entries with bullet-list "aceptado/rechazado"**:
  rejected because the bullet form loses causal reasoning and turns
  the audit trail into a changelog. Replaced with the structured
  format above.

- **Renaming the artefact CROSS_LLM_REVIEW_PROPOSAL.md** (Claude's
  earlier name): rejected because "review" empequeñece the primitive.
  See accepted decision above.

- **Implementing the validator check `--check deployed-version` in
  this proposal**: rejected to keep the scope honest. The proposal
  documents the protocol; the check is a future patch, naturally
  triggered by an adopter project asking for it.

- **Forcing a specific number of LLMs**: rejected. Two LLMs + arbiter
  is canonical; one LLM alternating roles is acceptable with reduced
  guarantees and the proposal records this explicitly. Forcing two
  LLMs would block adoption when only one is available.

### Open follow-ups

- A future patch ships the template changes named in the *Acceptance
  criteria*: section in `docs/llm/README.md` template, structured
  example in `docs/llm/REVIEWS.md` template, paragraph in
  `LLM_START_HERE.md` template.
- `--check deployed-version` validator check remains an open follow-up
  (DF-029 stays `partially accepted` until it lands).
- The first project to adopt the protocol formally is Tomatic, which
  is already using it informally; once the template changes ship,
  Tomatic's `LLM_START_HERE.md` should be re-synced from the new
  template.
- ForgeOS, when it lands as a project, can read this proposal and the
  sibling Deployment Evidence Contract as inputs to its own consensus
  subsystem design.

---

## Format reference

Use the structured format above for decisions or audits whose reasoning needs
to remain recoverable. Informal review notes (one-off LLM critiques, operator
notes) may use the looser legacy format below when they do not correspond to a
closed arbitrated decision.

### Legacy informal format (kept for backward compatibility)

```
## YYYY-MM-DD - <Reviewer> - <Scope>

### What is good
- <Strength>

### What to improve
- <Issue / suggestion>

### Risks / open questions
- <Risk>

### Verdict
pass | pass-with-notes | needs-changes
```

## 2026-09-25 - Shared technical Dossier delivery

Exact claude-opus-5-5 high, session 573102d3-ccec-4d6c-8905-7e0de750879d.
Independent read-only source review found and closed policy-narrowing B1; source,
CI, packaging and private-placement deltas received GO. Returned model metadata
verified. Runtime evidence is executor-supplied, not an auditor-run experiment.
The approved receipt-only closure preserves independent physical backup and
D0/D2/full D4/human acceptance gates. See docs/operations/DOSSIER_SHARED_DELIVERY_2026-09-25.json.

## 2026-09-29 - Parent-owned DEV workspace source review

Role: independent read-only advisor/source reviewer. Model requested and returned:
`claude-opus-5-5`; command effort `high`, returned canonicalModel verified in
modelUsage. CLI used --safe-mode --permission-mode plan --tools ""
--no-session-persistence --print --output-format json --model claude-opus-5-5
--effort high. The reviewer received primary source, concrete test evidence and
prior findings; it did not execute tools or independently run the tests.

First review: two P1 and five P2 findings. The second confirmed P1 closure and
identified three remaining P2: diagnostic fallback, guarded test fixtures and
helper pin enforcement on export. Final core review: PASS, no unresolved
P0/P1/P2. Exact candidate input hashes are in the retained packet manifest.
Prompt SHA-256: 1884885b4df95ca454734fa3e12ed9144ec7de303a902f1550639f3db8464715.
Response SHA-256: 18f55866b0bf245859f8cc0d7054809a4e78a26a2cc8e8252a10a34b45dede74.

Executor validation: DEV admission 7, ForgeOS 9, portable record 3 and Git guard
1 tests pass with the guard first on PATH; ForgeOS 9 also pass on Windows with
bundled Git 2.53 (old system Git 2.35 lacks required porcelain -z support).
Session recovery 28, restore policy 71 and runtime integration 187 pass in
isolated HOME/tmux fixtures. DocKit validator 96, delivery 84, optional discovery,
ShellCheck, version synchronization and the live isolated systemd fixture pass.
The systemd fixture preserves the same tmux PIDs; actual operator sessions are
never used as test fixtures. All eight owner helpers match the canonical hash.

Raw bounded packets remain in private host rollout custody, outside project Git.
Final delivery/CLI supplemental review and observed runtime receipt are recorded
by Home Infra. Source review is not a claim of physical relocation or runtime
activation. No dirty/unpublished worktree is merged or deleted by adoption.

Accepted nonblocking followups: a record-only abandon/retire command, improved
diagnostic caching, and fuller guarded relocation tooling. Closed/clean/merged
does not authorize deletion. An ignored-but-pinned helper remains a generic
export edge case; this rollout's eight helpers are tracked and hash-verified.

## 2026-10-01 - Meaningful Dossier closeout and Plaud S7

- Reviewer: exact claude-opus-5-5, high effort; returned modelUsage verified.
- Mode: independent read-only source/curation audit, native session 151ff611-275b-4ad9-bf7e-68e03cca6e7a. Prior complete owner onboarding retained; current patches, primary files, all L7 fields, staged installed instructions, wrapper preimages and restore/read evidence inspected.
- Candidates: plaud base 28c4a72ffb1bd2d98b6c0ba6070e1026ff1f4394 patch SHA-256 dc4c0ab3937ecc56368d1df714a2eea8f1badb62aaafc08b0f4e1b611b1d709c; dockit base 311fd9314130fca2eb7c4c9f0e984b5a4317ab69 patch SHA-256 5f489f68722c67591a9fbe6d46a32c9cb8d31e0af3c9b329818e3f936be0d0ad; forge base 8738657808e268f5ac906e15ccbc1589bb4aa2c5 patch SHA-256 04d773fbd096572e33f7e3879b165c9ced6efc89e5b89600213a50a0d6006b3f; home base ddefb6fb6fe1401158c97684be8cde24e945e0d0 patch SHA-256 fd25b6d235806cac8e5c002b6f45b4d874a43137111c1eb00fdce6bb382fbaa6.
- Command: `/home/cdelalama/.local/bin/claude -p --resume 151ff611-275b-4ad9-bf7e-68e03cca6e7a --model claude-opus-5-5 --effort high --restricted --tools Read,Glob,Grep --allowedTools Read,Glob,Grep --permission-mode dontAsk --strict-mcp-config --mcp-config '{"mcpServers":{}}' --max-turns 16 --add-dir /home/cdelalama/src --add-dir /home/cdelalama/.local/state/plaud-mirror/dossier-m0-closeout-20261002 --output-format json`.
- Native caller-side capture SHA-256: 2886b800afa0bba2e95ea190db327c6dfd4819c65e0ecd787560cd23bf540599; byte equality checked against the native session before continuing. Private transcript remains outside Git/Dossier.
- Verdict: REQUEST_CHANGES -> conditional SOURCE_GO without another round after R1 newest-first HISTORY plus version impact, R2 UTC session-date consistency and passing owner checks, R3 generic DocKit owner wording. All three applied; optional marker/index/spelling fixes applied.
- Scope approved: source publication; only the two fixed Plaud wrappers at one CPU; ordinary read headroom then reviewed L7/S7, complete post-publication archive/isolated restore and real 390/1440px reader verification. Required logs/readback remain separate from this source verdict.
- No M1 processing, provider spend, source-policy expansion or independent disaster recovery is authorized or claimed. Receipt-only closure does not cause another capture.

### Actual reader and delivery review

- Exact claude-opus-5-5/high, same independent read-only session: DELIVERED_GO
  after inspecting the real 390/1440 px screenshots, M0/M1 dialogs, exact S7
  API/history, installed instruction/wrapper receipts and complete restore.
- Initial render round reached the caller's nine-tool-turn cap without a verdict;
  evidence was retained and the same session/model resumed. No model substitution.
- Final command: `/home/cdelalama/.local/bin/claude -p --resume 151ff611-275b-4ad9-bf7e-68e03cca6e7a --model claude-opus-5-5 --effort high --restricted --tools Read,Glob,Grep --allowedTools Read,Glob,Grep --permission-mode dontAsk --strict-mcp-config --mcp-config '{"mcpServers":{}}' --max-turns 6 --add-dir /home/cdelalama/src --add-dir /home/cdelalama/.local/state/plaud-mirror/dossier-m0-closeout-20261002 --output-format json`.
- Final native transcript SHA-256: 57c9e5a3148c7214eaaf1d2af8ebd0340d1f8b159296c6a87cc199acd06de378; native/archive bytes equal.
- Required closure: publish the already-prepared Home Infra receipt and bring
  its clean canonical checkout forward; the auditor had read the older primary
  instead of the managed delivery checkout. Home final session validator PASS.
- Receipt/Trace/work-record closure may finish without another capture or review
  round. Retain independent physical recovery and standard backup size limits.
- Nonblocking Portal follow-up: cumulative change-list heading and generic
  source labels. Priorities and historical revisions remain unchanged.

## Idea continuity - 2026-10-07

- Requested and actual model: claude-opus-5-5; high effort.
- Advisor session: 139ec679-ca1a-4e18-824a-a16dfcda41b1, rounds 1-2.
- Verdict: CONSENSUS_GO with explicit implementation conditions; advisory only.
- Evidence: caller-side prompt/argv/result/stderr/native SHA256 and immutable
  parent/round capture under private continuity implementation state.
- Reconciled conditions: native versus authoritative references; no index
  priority; explicit publication baseline; historical and newly closed task
  distinction; pinned helper; strict exact-session capture; scoped recovery.
- Independent source reviewer: 3677ad88-e970-484d-aafb-648aeca229e5,
  rounds 1-2, actual claude-opus-5-5 canonical metadata/high effort verified.
- Round1 withheld SOURCE_GO for malformed hook JSON, committed-index deletion
  with a dirty tree, historical-only authority references and final test evidence.
  All were corrected with regressions; nonblocking continuity/capture findings
  were also incorporated. Round2 returned SOURCE_GO.
- Prepublication conditions met: validation-02.json records zero-exit explicit
  original-baseline checks with the full project map for all eight adopters;
  final capture fixture archive dev-stage-t7ze66_6-1791384486936008847.tar.gz
  was read back on NAS and staging finalized. Exact helper SHA256 is pinned in
  each IDEA_INDEX; 16 idea, 14 capture and 96 existing validator tests pass.
- Native rounds and growing parent snapshots are immutably captured outside Git;
  legacy capture error history remains visible, not evidence of universal loss.
- Source acceptance does not constitute installed-host or Dossier delivery.
  Actual operator-view review and recovery receipts follow separately.


## 2026-10-07 - Idea continuity bounded delivery

Exact `claude-opus-5-5` with high effort, independent session
`3677ad88-e970-484d-aafb-648aeca229e5`, returned DELIVERY_GO on the actual
reader/recovery and closing receipt packet. Model metadata and native parent/round
artifacts are retained outside Git. The earlier advisor/consensus session was
`139ec679-ca1a-4e18-824a-a16dfcda41b1`. All four shared histories and local Forge L6
were restored and compared; fifty desktop/mobile section checks passed.
Remaining history, same-hardware recovery limits, source-only legacy integrations,
Portal dependency audit and ForgeOS transport/backup limits stay explicit.
Final receipts change no application code, priority, source allowlist or admission.

## 2026-10-13 — Installed intake and owner admission, round 7

Exact claude-opus-5-5 at high effort, native firstParty metadata verified,
session a1ccb565-36c3-4c72-8680-30a74394efe5: SOURCE_AND_ADOPTION_GO. Five-owner
onboarding remains complete. No P1/P2. Technical source is curated into Spanish
Dossier content; an authorized pilot retains D-014's pending-acceptance card.
Retrofit authorization is D-006 through the canonical imported birth-source ref.
The installed unrelated floating Claude alias is not evidence of an exact model;
all task reviews explicitly select and verify the exact model.

Approval covers installed readback, owner admission and its deterministically
resolved plan, then safe retrofit. It does not approve application delivery or
Dossier sharing. Strict CAP-001 v2 round7 accepted, manifest
22076ba2356a03220bd54e379fe8a016636e9390c0c2e6b47aea8d7b9b39ba5c.
An initial caller invocation omitted --strict and was rejected without capture;
its original evidence is preserved. Correct invocation accepted. Hook outcome
remains unknown with zero recorded errors, separate from explicit capture.

## 2026-10-13 - Scoped Dossier sharing and native capture R10

Exact claude-opus-5-5/high, firstParty/canonicalModel verified, returned
SOURCE_AND_SHARING_GO for the reviewed bytes. DocKit shared publication and
ForgeOS local-only capture are within existing scope. Strict CAP-001 v2 round10
accepted manifest 5670efa596438772696f70eea65bf894e2f590aa591dc3266580477711cc6911.
Native session a1ccb565-36c3-4c72-8680-30a74394efe5. Interrupted/failed earlier
rounds retained; hook outcome unknown with zero recorded errors. Actual reader
and coherent recovery receipts do not extend disclosure or runtime acceptance.

## 2026-10-13 - Actual readers and reconciled sharing R11

Exact claude-opus-5-5/high, firstParty/canonicalModel verified, returned
SOURCE_AND_SHARING_GO. Strict CAP-001 v2 round11 accepted manifest
8d5615dfdf397c2379f0a2f93a88e28fa32b458ae02e05cb2bda66125b6ff77e.
Actual DocKit shared S6 and PriceBuddy local L2 operator views and recovery were
reviewed. ForgeOS remains local L12. Home conditional R10 sharing is superseded
by the additive R11 candidate preserving the concurrent S35 peer and all its
blockers; Home publication/readback/recovery remains required before claiming
shared delivery. Source-only receipts may publish after documentation/explicit
idea checks and exact final CI; no recursive capture. Runtime acceptance remains
open. Native session a1ccb565-36c3-4c72-8680-30a74394efe5; hook outcome unknown.

## 2026-11-22 - Bounded Stop lifecycle and validation process count

Exact claude-opus-5-5/high returned SOURCE_GO. Effective canonical model
metadata and high-effort request verified in native session
d651d657-d715-46d8-84f9-92a49d643382. Command used safe-mode, plan permission,
empty tools, no Chrome, explicit model/effort, print and JSON output.
Reviewed the isolated 4.21.5 working-tree diff based on e55706e, including
supervisor, shell gate, one-pass history, shared Python selection and docs.
Reviewed patch SHA256
55c5243fbc5ffa8b8388934dc25cb5b34147b4e3e5e883494b65c53f60b91e09.
The reviewer required verification of existing Trace backtick extraction and
history-format normalization. Both conditions were verified in source.

Strict CAP-001 v2 accepted manifest
9cdcd799f6f59abba77f2a0459e03d3d71b36dc0bb151572b08e6adbecc1c942.
Earlier timed-out attempt is retained with its original packet. Review evidence
is private and retained separately from disposable test directories.

Linux and native Windows each passed four lifecycle cases. The actual Windows
Claude client dispatched the configured hook against a synthetic local API.
Its observation-only outer Job Object reported 47 total processes and zero
active after forced client exit. The final real-validator fixture completed
Stop in 1.23 seconds, with all three Python helpers executing successfully.
DEV smoke had 95 passes and one host-policy refusal for the residue-smoke
scaffold. Independent reproduction confirmed rejection before target creation.
The additional CI lifecycle step and these final execution receipts do not
change the reviewed supervisor behavior. Publication and installation remain
authorized by Carlos on 2026-11-22; installation requires host readback.

## 2026-11-26 - Orca/publication source R1 and retirement repair R1

Exact `claude-opus-5-5`, high effort, firstParty canonical model verified in
native sessions `03a1a734-ece6-43ce-9476-82f94a93463e` (DocKit) and
`2d0c5b63-0bea-43f2-a035-bbf08b464830` (bounded ForgeOS repair).
Both returned NO_GO with actionable findings; neither is publication approval.
DocKit required an accurate no-change backup fixture and removal of its owner
receipt from new scaffolds. ForgeOS required disabling automatic Git maintenance
before custody, independent obstruction fixtures and stronger dry-run/resume
checks. Corrections and exact final qualification remain required.

Strict installed CAP-001 v2 captures accepted: DocKit manifest
`26d17459490e73640c9624f88d42038d9a39e21aa98054d6d7cd48eb1db8a96a`;
ForgeOS manifest
`e04edba3ba1b7eb6507f9015de039b3fc5a1747078eb9b9c46b7540b5f01110a`.
Hook outcome unknown, zero recorded errors for these explicit rounds. Original
packets and native evidence remain in private owner custody; no raw transcript
is copied into the repository or Dossier. Final approval is recorded separately.
