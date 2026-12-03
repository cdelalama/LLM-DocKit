# Repository Structure Guide

Document the repository structure here. Replace this paragraph and the example tree below with the project-specific layout once the tree stabilizes.

## Top-Level Layout
```
<PROJECT_ROOT>/
+- README.md                    (project introduction and quick start)
+- LLM_START_HERE.md             (mandatory reading for LLM contributors)
+- VERSION                       (project version, source of truth)
+- CHANGELOG.md                  (user-visible change log)
+- HOW_TO_USE.md                 (scaffold setup guide for humans)
+- dockit-sync-manifest.yml      (sync strategies per file -- template only)
+- .dockit-enabled               (opt-in marker for sync -- downstream only)
+- .dockit-config.yml            (sync + trace config -- downstream/scaffold)
+- docs/
|  +- PROJECT_CONTEXT.md
|  +- ARCHITECTURE.md            (optional live architecture)
|  +- ARCHITECTURE.md.example    (optional starter template; copied to ARCHITECTURE.md when real)
|  +- STRUCTURE.md                (this file)
|  +- VERSIONING_RULES.md
|  +- version-sync-manifest.yml  (lists files tracked for version sync)
|  +- DELIVERY_CONTRACT.md      (opt-in delivery evidence and recovery contract)
|  +- FAILURE_LEARNING.md        (operator-correction procedure)
|  +- archive/                   (source-only preserved handoff history)
|  +- ROADMAP.md                  (LLM-DocKit source roadmap; not synced downstream)
|  +- FLEET_ROLLOUT_2026-09-12.md (verified policy rollout ledger; source only)
|  +- integrations/               (LLM tool integration notes)
|  +- llm/                       (LLM working memory)
|  +- operations/                 (runbooks)
+- scripts/
|  +- bump-version.sh            (updates version markers in all tracked files)
|  +- check-version-sync.sh      (validates version markers match VERSION)
|  +- pre-commit-hook.sh         (git pre-commit hook template)
|  +- pre-push-hook.sh           (portable project publication hook)
|  +- dockit-install-pre-push-hook.sh (installs/verifies pre-push hook)
|  +- dockit-sync.sh             (sync template to downstream -- template only)
|  +- dockit-sync-check.sh       (check downstream sync status -- template only)
|  +- dockit-update-notice.py    (central per-prompt update notice hook -- template only)
|  +- dockit-validate-session.sh (validates LLM documentation state)
|  +- dockit-learning.py         (checks adopted correction cases)
|  +- test-learning.py           (source regression fixtures)
|  +- dockit-delivery-check.sh  (read-only delivery evidence check)
|  +- dockit-delivery-record.sh (serialized attempt/review/evidence writer)
|  +- dockit-delivery-lib.sh    (shared declaration and continuity checks)
|  +- dockit-delivery-state.awk (fixed-width journal replay)
|  +- test-delivery.sh          (mutation, retry, continuity and recovery tests)
|  +- dockit-session-gate.sh    (session-aware Claude Code Stop gate)
|  +- test-validator.sh          (smoke-tests validator edge cases)
|  +- dockit-generate-external-context.sh (generates External Context section)
|  +- dockit-install-codex-hook.sh (installs Codex CLI SessionStart onboarding hook)
+- .claude/
|  +- settings.json              (Claude Code hook configuration)
|  +- rules/
|  |  +- require-docs-on-code-change.md (path-triggered doc reminder)
|  +- skills/
|     +- update-docs/
|     |  +- SKILL.md              (/update-docs convenience command)
|     +- adopt-dockit/
|        +- SKILL.md              (/adopt-dockit: add scaffold to existing repo)
+- .github/
|  +- workflows/
|     +- doc-validation.yml      (CI documentation validation)
+- src/ (optional)
+- tests/ (optional)
```

## Directory Descriptions
| Path | Purpose | Notes |
|------|---------|-------|
| docs/ | Central documentation, policies, and runbooks | Required |
| docs/llm/ | Handoff and history for LLM contributors | Required |
| docs/operations/ | Runbooks and operational procedures | Recommended |
| docs/integrations/ | Operator/tool integration notes, such as Codex CLI setup | Template + downstream |
| docs/ROADMAP.md | LLM-DocKit source roadmap | Source only; not synced downstream |
| docs/FLEET_ROLLOUT_2026-09-12.md | Exact adopter registration, publication, and exception evidence for the 2026-09-12 policy rollout | Source only; not synced downstream |
| docs/RIEGO_DELIVERY_POSTMORTEM_2026-09-19.md | Delivery postmortem and separate-session implementation brief (DF-058, issue #1) | Source only; proposed controls |
| docs/version-sync-manifest.yml | Lists files requiring version markers | Required |
| docs/FAILURE_LEARNING.md | Current-source, client-capability and case-closure procedure | Copied to adopters |
| docs/llm/FAILURE_LEARNING.json | Optional project-owned correction case register | Never overwritten by sync |
| dockit-sync-manifest.yml | Sync strategy per file (copy/skip/section-merge/yaml-merge) | Template only |
| scripts/bump-version.sh | Updates version markers in all tracked files | Required for version bumps |
| scripts/check-version-sync.sh | Validates version sync across tracked files | Required |
| scripts/pre-commit-hook.sh | Git pre-commit hook template | Recommended |
| scripts/pre-push-hook.sh | Dispatches main/master publication to a committed project gate | Opt-in |
| scripts/dockit-install-pre-push-hook.sh | Installs/checks the local Git pre-push hook without overwriting unmanaged hooks | Opt-in |
| docs/PRE_PUSH_GATES.md | Project gate contract and local enforcement limits | Copied to adopters |
| scripts/dockit-validate-session.sh | Validates HANDOFF/HISTORY/DECISIONS/version-sync state | Required for enforcement |
| scripts/dockit-learning.py | Checks declared failure-learning cases and adoption evidence | Copied to adopters |
| scripts/test-learning.py | Exercises supported and refused case closures in isolated repos | Source regression test |
| scripts/dockit-session-gate.sh | Records session baselines and drives Claude Code Stop validation | Required for Claude Code enforcement |
| scripts/test-validator.sh | Smoke-tests validator edge cases in throwaway repos | Recommended before validator changes |
| scripts/dockit-sync.sh | Propagates full or `--only` scoped template updates to downstream projects | Template only |
| scripts/dockit-sync-check.sh | Reports sync status of all downstream projects | Template only |
| scripts/dockit-update-notice.py | Global Claude/Codex hook: one notice per session when central DocKit VERSION changes; installs/uninstalls itself | Template only |
| scripts/dockit-generate-external-context.sh | Generates External Context section in LLM_START_HERE.md from .dockit-config.yml | Downstream + template |
| scripts/dockit-install-codex-hook.sh | Installs the Codex CLI SessionStart onboarding hook | Downstream + template |
| .dockit-enabled | Empty marker file opting a project into sync | Downstream only |
| .dockit-config.yml | Human-managed sync/config file (adoption_mode, exclude_sections, external_context, trace_protocol, residue_allow) | Downstream + new scaffolds |
| .git/.dockit/ | Auto-generated sync/hook runtime (state, lock, backups, session baselines) | Downstream only, inside .git/ |
| src/ | Application or library source code | Optional |
| tests/ | Automated tests | Optional |
| .claude/settings.json | Claude Code hook configuration (SessionStart, Stop, PreCompact) | Claude Code only |
| .claude/rules/ | Path-triggered rules for Claude Code | Claude Code only |
| .claude/skills/ | Custom slash commands for Claude Code | Claude Code only |
| .github/workflows/doc-validation.yml | CI validation for PRs | Recommended |
| .github/ | Issue/PR templates and workflows | Optional |

## Generated / Runtime Directories (Optional)
Document directories that are produced at runtime/build time and should not be committed.

Examples:
- `output/` - generated artifacts
- `audio/` - downloaded or derived media
- `dist/` - build outputs
- `node_modules/` - dependencies (Node.js)
- `.venv/` - virtual environment (Python)

## Custom Modules or Packages
Document any additional folders specific to your project. Explain how they relate to the architecture in docs/PROJECT_CONTEXT.md.

## Naming Conventions
Outline conventions for file names, branches, environment variables, or other project-wide patterns.

## Onboarding Notes
Provide tips for new contributors (human or LLM) on where to start, which directories to explore first, and any caveats about legacy code or experimental features.

Fleet rollout evidence: `docs/FLEET_ROLLOUT_2026-09-23.md` records selective
adoption, per-project publication and preserved integration boundaries.

Exact publication/review/CI ledger: `docs/archive/FLEET_ROLLOUT_2026-09-23.json`.

Source Dossier declaration: `.forgeos/dossier.json`; usage and local adoption
receipt: `docs/operations/DOSSIER.md`. Both are source-owned, never a downstream identity.

## Workspace ownership additions

- `docs/WORKSPACE_OWNERSHIP.md`: ownership contract, operations and validation.
- `docs/llm/WORK_INDEX.md` and `docs/llm/work/*.json`: portable parent task index and records, when adopted.

- `scripts/dockit-workspace.py`: canonical DocKit portable work-record validation.
- `scripts/test-work-records.py`: portable record and linked-checkout regression.

## Leave no residue - 2026-11-26

- `docs/LEAVE_NO_RESIDUE.md`: general clean-up rule (D-034), synced downstream.
- `scripts/dockit-leftovers.py`: `workspace-leftovers` check, including residue file names.

## Operator clarity - 2026-10-01

`docs/OPERATOR_CLARITY.md` owns operator wording and roadmap continuity.

## Idea continuity

- `docs/IDEA_CONTINUITY.md`: shared capture, recall and closeout rules.
- `docs/llm/IDEA_INDEX.json`: project-owned references, untracked ideas and bounded coverage batches.
- `scripts/dockit-ideas.py`: pinned structural and baseline validation.

- `README.md`: current project-intake correction and owner-specific evidence boundary.

CI maintenance: `docs/CI_EFFICIENCY.md` records scheduling, verification and cost boundaries.

## Publication and client presentation

- `docs/PUBLICATION_CLOSEOUT.md` / `scripts/dockit-publication.py`: offline
  advisory and explicit live post-push verification; no automatic publisher.
- `docs/AGENT_ROLES.md`: model-independent role/provenance ownership.
- `docs/integrations/ORCA.md` / `scripts/dockit-trace-render.py`: static HTML
  capability adapter with compatible text fallback.
- `docs/operations/ORCA_PUBLICATION_CLOSEOUT_2026-11-26.md`: source-only
  execution/retirement receipt; previous owner state retained under `docs/archive`.
- `docs/operations/TRACE_HTML_DOWNSTREAM_BARCIENCE_2026-11-16.md` and
  `docs/operations/trace-html-barcience-2026-11-16/`: downstream HTML Trace
  prototypes and the OCTA time-zone defect report, input for comparison only.

- `docs/operations/TRACE_HTML_NEON_REVIEW_2026-11-27.md`: source-only integration
  assessment, design provenance, clock correction and acceptance limits.
- `docs/operations/trace-html-neon-2026-11-27/`: source-only Neon-authored
  static layout examples: the retained first round and three second-round
  alternatives. Each round uses its own fixed historical snapshot.

- `scripts/dockit-trace-cobalt.html`: managed self-contained Cobalto template
  shipped beside the Trace renderer, including fonts and their OFL notices.
