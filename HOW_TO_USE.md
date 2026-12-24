## Source maintainer context

LLM-DocKit is a reusable documentation and session-control scaffold, not a live
multi-agent orchestrator. Its components are initializer, selective synchronizer,
version management, session hooks, portable validators, durable project records
and Trace renderers. Scripts are native shell/Python; no application container is
required to inspect documents or emit a Trace. ForgeOS owns runtime orchestration,
account routing, capture and guarded workspace retirement. Adopting projects own
real runtime, integration and intended-user acceptance (D-009/D-011).

README.md, docs/PROJECT_CONTEXT.md and docs/ARCHITECTURE.md are intentionally
starter templates. This source-only guide and docs/llm/HANDOFF.md describe DocKit
itself. The initializer removes this guide and resets owner records, so source
owner state must not be copied into a new project's identity. Current source work
is in docs/operations/ORCA_PUBLICATION_CLOSEOUT_2026-11-26.md; historical statuses
are archived rather than presented as competing next steps.

# How to Use This Scaffold

This guide walks you through setting up a new project using LLM-DocKit.

## Quick Start (one command, recommended)

If you already have a local checkout of LLM-DocKit at `~/src/LLM-DocKit/`,
the easiest way to start a new project is:

```bash
cd ~/src
~/src/LLM-DocKit/scripts/dockit-init-project.sh my-new-project
```

This single command does the equivalent of every step in *Quick Start
(manual)* below: it copies the scaffold (tracked files only, via
`git archive`, so no untracked drafts leak), strips DocKit-internal
meta files (`HOW_TO_USE.md`, `DOWNSTREAM_FEEDBACK.md`,
`docs/EXTERNAL_CONTEXT_PLUGIN_PLAN.md`, `docs/ROADMAP.md`,
`dockit-sync-manifest.yml`,
`scripts/dockit-sync*.sh`, `scripts/dockit-init-project.sh`), resets
the live operational docs (CHANGELOG, HANDOFF, HISTORY, DECISIONS) to
fresh stubs for the new project, substitutes placeholders
(`<PROJECT_NAME>`, `<CONVERSATION_LANGUAGE>`, `<YYYY-MM-DD>`), runs
`scripts/bump-version.sh 0.1.0` to set VERSION and sync doc-version
markers, and creates the first git commit.

Useful flags:

```bash
dockit-init-project.sh my-new-project --target-dir ./my-new-project
dockit-init-project.sh my-new-project --language English
dockit-init-project.sh my-new-project --source ~/path/to/LLM-DocKit
LLM_DOCKIT_ROOT=~/src/LLM-DocKit dockit-init-project.sh my-new-project
```

The script does **not** create a GitHub remote, push, or apply any
ecosystem-specific profile. Those steps are deliberate operator choices
and live elsewhere (for example, `home-infra-protocol/integrations/dockit/`
ships a homelab profile applied with its own script after this one runs).

After the script finishes:

1. `cd my-new-project`
2. Edit `docs/PROJECT_CONTEXT.md` with vision, objectives, stakeholders.
3. Edit `docs/llm/HANDOFF.md` with the real session focus.
4. Run `scripts/dockit-validate-session.sh --human` to confirm the
   scaffold is in a clean state.

## Quick Start (manual)

The same flow without the helper script. Useful if you are on Windows or
working from a CI environment without `dockit-init-project.sh`.

### 1. Fork or Clone This Repository

**Linux/macOS/Git Bash:**
```bash
git clone https://github.com/<your-username>/LLM-DocKit.git my-new-project
cd my-new-project
rm -rf .git
git init
```

**Windows (PowerShell):**
```powershell
git clone https://github.com/<your-username>/LLM-DocKit.git my-new-project
cd my-new-project
Remove-Item -Recurse -Force .git
git init
```

### 2. Replace Project Name Placeholders

Search and replace the following placeholders throughout all files:

| Placeholder | Replace With | Where |
|-------------|--------------|-------|
| `<PROJECT_NAME>` | Your actual project name | All documentation files |
| `<CONVERSATION_LANGUAGE>` | Language for LLM conversations (e.g., Spanish, English) | [LLM_START_HERE.md](LLM_START_HERE.md) |
| `<YYYY-MM-DD>` | Current date in ISO format | [docs/PROJECT_CONTEXT.md](docs/PROJECT_CONTEXT.md), [docs/llm/HANDOFF.md](docs/llm/HANDOFF.md) |

**Quick command (Linux with GNU sed)**:
```bash
# Replace all placeholders at once
find . -type f -name "*.md" -exec sed -i \
  -e 's/<PROJECT_NAME>/YourProjectName/g' \
  -e 's/<CONVERSATION_LANGUAGE>/Spanish/g' \
  -e "s/<YYYY-MM-DD>/$(date +%Y-%m-%d)/g" {} +
```

**macOS (BSD sed requires empty string after -i)**:
```bash
# Replace all placeholders at once
find . -type f -name "*.md" -exec sed -i '' \
  -e 's/<PROJECT_NAME>/YourProjectName/g' \
  -e 's/<CONVERSATION_LANGUAGE>/Spanish/g' \
  -e "s/<YYYY-MM-DD>/$(date +%Y-%m-%d)/g" {} +
```

**Windows (PowerShell)**:
```powershell
# Replace all placeholders at once
$projectName = "YourProjectName"
$language = "Spanish"
$today = Get-Date -Format "yyyy-MM-dd"

Get-ChildItem -Recurse -Filter *.md | ForEach-Object {
    (Get-Content $_.FullName -Encoding UTF8) `
        -replace '<PROJECT_NAME>', $projectName `
        -replace '<CONVERSATION_LANGUAGE>', $language `
        -replace '<YYYY-MM-DD>', $today |
    Set-Content $_.FullName -Encoding UTF8
}
```

### 3. Customize Core Documentation

Edit these files with your project details:

#### [docs/PROJECT_CONTEXT.md](docs/PROJECT_CONTEXT.md)
- **Vision**: What problem are you solving?
- **Objectives**: What are you building?
- **Stakeholders**: Who owns this?
- **Architecture**: High-level design

#### [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) (Optional)
- Capture architecture, contracts, and roadmap/phases (keeps PROJECT_CONTEXT shorter).

#### [docs/STRUCTURE.md](docs/STRUCTURE.md)
- Document your actual folder structure
- Explain naming conventions
- Add onboarding notes

#### [LLM_START_HERE.md](LLM_START_HERE.md)
- Review all rules and adapt to your workflow
- Update the "Current Focus" section
- Remove sections that don't apply

### Optional: Pin the Scaffold Version (If You Forked LLM-DocKit)
If you want reproducible scaffolds, keep the upstream version information:
- `VERSION` (human-readable SemVer)
- `CHANGELOG.md` (what changed)

If you do not want scaffold metadata in your new project, remove those files after forking.

#### LLM Working Memory (`docs/llm/`)
- Start with [docs/llm/README.md](docs/llm/README.md) (what goes where)
- Keep [docs/llm/HANDOFF.md](docs/llm/HANDOFF.md) short and actionable
- Put long rationale in [docs/llm/DECISIONS.md](docs/llm/DECISIONS.md)

### 4. Initialize Your Project Structure

Choose what you need:

**For a web application:**
```bash
# Keep: src/, tests/, .github/
# Remove project-specific scripts (keep dockit-validate-session.sh and dockit-session-gate.sh)
rm -f scripts/bump-version.sh scripts/check-version-sync.sh \
      scripts/dockit-sync.sh scripts/dockit-sync-check.sh \
      scripts/dockit-generate-external-context.sh scripts/pre-commit-hook.sh
```

**For infrastructure/DevOps:**
```bash
# Keep: scripts/, tests/
# Remove: src/ (or rename to infrastructure/)
rm -rf src/
```

**For a library/package:**
```bash
# Keep: src/, tests/, .github/
# Remove project-specific scripts (keep dockit-validate-session.sh and dockit-session-gate.sh)
rm -f scripts/bump-version.sh scripts/check-version-sync.sh \
      scripts/dockit-sync.sh scripts/dockit-sync-check.sh \
      scripts/dockit-generate-external-context.sh scripts/pre-commit-hook.sh
```

**For CLI tools:**
```bash
# Keep: src/, scripts/, tests/
# Rename: src/ to cli/ or bin/
mv src/ cli/
```

**Important**:
- **Do NOT delete `scripts/dockit-validate-session.sh` or `scripts/dockit-session-gate.sh`** — both are required by the Claude Code hooks in `.claude/settings.json`. The gate records SessionStart baselines and delegates Stop validation to the validator.
- After removing unnecessary files, review and customize [.gitignore](.gitignore) for your tech stack. The default includes patterns for Node.js, Python, Ruby, Go, and Rust. Remove or add sections as needed, and uncomment lock file ignores if desired.

### 5. Start Your First LLM Session

1. Share [LLM_START_HERE.md](LLM_START_HERE.md) with your LLM
2. Ask it to read [docs/PROJECT_CONTEXT.md](docs/PROJECT_CONTEXT.md)
3. Start working on your first feature
4. **Important**: Ensure the LLM updates [docs/llm/HANDOFF.md](docs/llm/HANDOFF.md) and [docs/llm/HISTORY.md](docs/llm/HISTORY.md) after every change

## Keeping Downstream Projects in Sync (dockit-sync)

When LLM-DocKit improves (new scripts, updated rules, better checklist), your existing projects fall behind. The **dockit-sync** tool propagates template updates to all your projects without losing project-specific content.

### How It Works

Each file in the template has a **sync strategy** defined in `dockit-sync-manifest.yml`:

| Strategy | What it does | Example files |
|----------|-------------|---------------|
| `copy` | Overwrites downstream with template version | `scripts/bump-version.sh`, GitHub templates |
| `skip` | Never touches (100% project-specific) | `VERSION`, `CHANGELOG.md`, `docs/llm/HANDOFF.md` |
| `section-merge` | Replaces only marked sections, preserves everything else | `LLM_START_HERE.md` |
| `yaml-merge` | Merges by identity key, preserves local-only entries | `docs/version-sync-manifest.yml` |

### Section Markers in LLM_START_HERE.md

Template-managed sections are wrapped in markers:

```markdown
<!-- DOCKIT-TEMPLATE:START commit-policy -->
### Commit Message Policy
- Every response that includes code...
<!-- DOCKIT-TEMPLATE:END commit-policy -->
```

Content **between** markers gets updated by sync. Content **outside** markers (your project name, custom rules, Quick Navigation) is never touched.

### Opting In a Project

A fresh scaffold includes the entry instructions. It has no proof of
synchronization yet. For projects adopting the toolkit, finish the owner
profile first and review template conflicts, marker exclusions and local
files. Follow the steps below with the approved central checkout. A tool
update requires an operator decision unless already authorized.

1. Create `.dockit-enabled` in the project root. Empty and comment-only marker
   files are both accepted; the file's presence is the opt-in signal:
   ```sh
   touch .dockit-enabled
   ```

2. Add `DOCKIT-TEMPLATE:START/END` markers to your project's `LLM_START_HERE.md`, wrapping the sections that match the template. Leave your custom rules (Security, Architecture, etc.) **outside** the markers.

3. Establish the baseline (required before first sync):
   ```sh
   /path/to/LLM-DocKit/scripts/dockit-sync.sh --init-state --project /path/to/your-project
   ```

4. Preview what would change:
   ```sh
   /path/to/LLM-DocKit/scripts/dockit-sync.sh --dry-run --project /path/to/your-project
   ```

5. Apply when ready:
   ```sh
   /path/to/LLM-DocKit/scripts/dockit-sync.sh --apply --project /path/to/your-project
   ```

6. Check `python3 /path/to/LLM-DocKit/scripts/dockit-adoption.py --project /path/to/your-project`.
   Publish the verified `.dockit-version.json` with the marker, project
   controls and managed files. Recheck the published branch. Follow
   [the recovery guide](docs/RESUMING_WORK.md) on entry and resume even
   on a client without hooks. Never infer client activation from the record.

#### Registering an established adoption

Do not infer registration from a directory name or from stale files under
`.git/.dockit/`. Central `--all` discovery intentionally requires both an
explicit `.dockit-enabled` marker and a real `.git/` directory in the primary
project root. A linked worktree has a `.git` file and is not a second adopter.

When an existing project already has the canonical DocKit entry documents but
lacks the marker, inspect its Git status and instructions before registering
it. Add the marker, preserve project-local rules, and establish a truthful
baseline before selective sync. If the project cannot prove which complete
template it previously received, use the dedicated initialization mode:

```sh
/path/to/LLM-DocKit/scripts/dockit-sync.sh --init-state \
  --untracked-existing-adoption --project /path/to/your-project
```

That command computes the complete conflict-detection baseline from the
adopter's current files while recording `template_version: "pre-registration"`
and `template_ref: "untracked-existing-adoption"`. It does not claim the
current full template. The option is accepted only with `--init-state` for one
explicit `--project`; it cannot be combined with `--all`. A later selective
policy apply may baseline only the delivered section while preserving this
honest identity.

Initialization is idempotent when the recorded and requested identities match.
`--init-state` refuses to cross between a pre-registration sentinel and an
evidenced template identity. Inspect the provenance before using `--force`; a
forced replacement emits both the old and new identities. This protects both
an honest pre-registration sentinel from a later plain initialization and an
evidenced template revision from accidental sentinel replacement, without
changing normal re-baselining between evidenced template revisions.

A reviewed full `--apply` is the normal way to graduate a pre-registration
adopter to the current complete template identity. A selective apply preserves
the sentinel by design. Do not use `--force` merely to make an adopter look
current; reserve it for an intentional provenance replacement.

Registration means "include this primary repository in fleet discovery." It
does not mean the repository is current with every DocKit file, validated for
deployment, or authorized for runtime changes. Preserve dirty worktrees; use a
clean dedicated worktree for an authorized publication when necessary, and do
not reset or stash unrelated work.

### Returning to work or upgrading

Use [Resuming work](docs/RESUMING_WORK.md) for the session-entry decision,
examples and recovery checks. A question about a verified newer release is
a choice for this project. A standing approval or a recorded deferral already
answers it. Never ask the operator to recover an earlier conversation.

The optional trusted POSIX entry hook checks the published revision on
startup and resume within the client's five seconds. If it cannot verify
the source, follow its longer `check-sources --project PATH` instruction.
Run that command in the trusted central toolkit. Client installation and
trust are per host. A source receipt alone cannot guarantee a client notice.

On DEV with the verified Git launcher, the installed system GitHub CLI
can read both published commit IDs in one fixed GraphQL query. The query
names only LLM-DocKit and ForgeOS on GitHub. It sends no project name,
local content or paths. It requires both approved origins and checks
repository identities, main refs and commit IDs. Other hosts and the
manual check use Git. A failed read leaves the affected source unknown.

A successful full sync records its scope in `.dockit-version.json`. Commit this
file with the project. Verify it from the trusted toolkit with
`python3 scripts/dockit-adoption.py --project PATH`. The record identifies the
source commit used to sync and the version. The check compares the actual
managed content with the local toolkit. Separately verify the published
toolkit and the project's approved revision. The record is neither a signature
nor permission to replace local work. New or selective installations without
a full receipt require inspection.

Keep reviewed project-specific copies by listing exact paths in
`.dockit-preserve`, one per line. Only `copy` or `yaml-merge` targets are valid.
For example, retain `scripts/pre-commit-hook.sh` for an owner-specific gate.
Section ownership still uses `exclude_sections` with unquoted file keys
and indented block lists. Check the exclusions,
unmarked sections in partial projects, installed hooks and project controls
before accepting an update. Each belongs to the project. Revisit exceptions
when an operation needs the corresponding upstream change.

### Checking All Projects at Once

```sh
scripts/dockit-sync-check.sh
```

Output:
```
  PROJECT                        STATUS       DETAILS
  -------                        ------       -------
  example-one                    CURRENT      v4.34.0 (managed files verified)
  example-two                    RECORDED     v4.34.0 (local state only)
  example-three                  NO_STATE     run --init-state
```

A `CHECK` row needs review of its release or managed content. The scan covers
only the local marked checkouts beneath the chosen root. Verify each published
default branch separately. A remote checkout and a local checkout can differ.

### Adoption Modes

Create `.dockit-config.yml` in your project root:

```yaml
# full: all template sections must have markers (missing = ERROR)
# partial: only marked sections are synced (missing = WARN, skip)
adoption_mode: full

# Sections to exclude from sync (optional)
exclude_sections:
  LLM_START_HERE.md:
    - llm-communication    # project has a completely rewritten version
```

### Safety Features

- **Dry-run by default**: `--apply` is required to make changes
- **Automatic backup**: every apply creates a backup in `.git/.dockit/backups/`
- **Conflict detection**: if you edited a section locally AND the template changed, the tool reports CONFLICT and rolls back
- **Auto-rollback**: if post-sync validation fails, all changes are reverted
- **Lock file**: prevents concurrent syncs on the same project

### Syncing All Projects

```sh
# Preview changes across all .dockit-enabled projects
scripts/dockit-sync.sh --dry-run --all

# Apply to all
scripts/dockit-sync.sh --apply --all
```

### Claude Model Default

The managed `independent-review-policy` block of `LLM_START_HERE.md` implements
D-042. For a Claude advisor or independent reviewer use
`--model claude-opus-5-6 --effort high` and check returned metadata, including
the actual model in assistant messages and usage. Reject a silent substitution.
If the requested role is unavailable, record the gap and leave its required
gate open. Respect explicit operator overrides and cross-family requirements.
Distribute just this section using the selective commands below. Do not replace
whole settings/hook files for a model-policy update or rewrite historical reviews.

D-024 still sets the general Claude Code runtime default for other work in user `settings.json`.

```json
{"model": "claude-opus-5-5", "effortLevel": "high"}
```

Merge these fields into the existing file, preserving every unrelated key. CLI
flags, environment overrides and project/local/managed settings may supersede it;
inspect the actual returned model. Existing sessions may retain their selection.
An explicit fresh-session default check and an audit invocation check are separate
evidence. Model aliases that move to future versions are not an audit pin.

Official reference: https://code.claude.com/docs/en/model-config

### Selective Fleet Updates

Use repeatable `--only` selectors when one policy or file must reach the fleet
without applying every unrelated change from the current template:

```sh
# Preview only the independent-review policy in every registered project
scripts/dockit-sync.sh --dry-run --all \
  --only LLM_START_HERE.md:independent-review-policy

# Apply only that policy after reviewing the fleet report
scripts/dockit-sync.sh --apply --all \
  --only LLM_START_HERE.md:independent-review-policy
```

A selector is either a manifest path (the complete file) or
`path:section-id` for one `section-merge` block. Selectors are validated before
any project is touched and may be repeated. A section-only selector cannot
create a missing downstream file; select the whole path for that case.

Selective apply preserves backups, conflict detection, rollback, project
validation, and local exclusions. It merges baseline hashes only for selected
sections whose content now equals the template, while preserving the prior
`.git/.dockit/state.yml` `template_version` and `template_ref`: receiving one
policy is not evidence that the adopter is current with the complete template.
Run a normal full sync later to advance that version and reference.

Selective preflight also runs the adopter's available version-sync validation
before mutation. An already-failing adopter is reported as
`SKIPPED / pre-existing validation failure` and remains unchanged, so the
policy rollout is not blamed for older drift. Text and `--json` reports
distinguish current, partial, excluded, preflight-failed, updated, and error
outcomes; JSON emits one fleet array with a `project` on every entry.
An active project lock becomes an attributable error while the remaining
projects continue; the live holder's lock is preserved. If an apply is rolled
back, the report includes a project-level rollback error instead of leaving
`UPDATED` entries unqualified.

For `adoption_mode: full`, a new selected section is inserted automatically.
For `partial`, missing markers remain a warning and the section is skipped;
add the markers intentionally or keep the local exception. A stricter local
policy always wins over the fleet default and should be made explicit through
`exclude_sections` plus local rationale rather than overwritten with
`--force`.

### Restoring from Backup

```sh
# List available backups
ls /path/to/project/.git/.dockit/backups/

# Restore a specific backup
scripts/dockit-sync.sh --restore 20260222_163000.XXXXXX --project /path/to/project
```

### Full CLI Reference

```
scripts/dockit-sync.sh [options]

  --dry-run          Show changes without applying (DEFAULT)
  --apply            Apply changes
  --init-state       Bootstrap: adopt current state as baseline
  --untracked-existing-adoption
                     With --init-state, record unknown legacy template identity
  --project PATH     Sync a single project
  --all              Sync all .dockit-enabled projects
  --src-root PATH    Root directory for projects (default: ~/src)
  --only SELECTOR    Sync only a manifest path or path:section (repeatable)
  --force            Overwrite even with conflicts
  --git-branch       Create git branch before applying
  --json             Report in JSON format
  --restore TS       Restore backup by timestamp
```

## Detailed Customization

### Update README.md
Replace the generic content in [README.md](README.md) with:
- Project description
- Installation instructions
- Usage examples
- Contribution guidelines

### Configure Versioning
Edit [docs/VERSIONING_RULES.md](docs/VERSIONING_RULES.md):
- Define where versions live in your project (e.g., `package.json`, `pyproject.toml`, script headers)
- Adapt the version bump rules to your workflow
- Add examples specific to your tech stack

### Set Up GitHub Templates (Optional)
If using GitHub, customize:
- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)
- [.github/ISSUE_TEMPLATE/bug_report.md](.github/ISSUE_TEMPLATE/bug_report.md)
- Add more issue templates as needed (feature requests, documentation, etc.)

### Create Your First Runbook
Add operational procedures to [docs/operations/](docs/operations/):
- Deployment steps
- Rollback procedures
- Incident response
- Backup/restore processes

## Workflow Integration

### Working with LLMs

**Before each session:**
1. LLM reads [LLM_START_HERE.md](LLM_START_HERE.md)
2. LLM checks [docs/llm/HANDOFF.md](docs/llm/HANDOFF.md) for current state
3. LLM reviews [docs/VERSIONING_RULES.md](docs/VERSIONING_RULES.md) if touching versioned files

**After each session:**
1. LLM updates [docs/llm/HANDOFF.md](docs/llm/HANDOFF.md) with new status
2. LLM appends to [docs/llm/HISTORY.md](docs/llm/HISTORY.md) with format:
   ```
   YYYY-MM-DD - <LLM_NAME> - <Summary> - Files: [list] - Version impact: <yes/no>
   ```
3. LLM provides commit info in response

### Version Management

When bumping versions:
1. Consult [docs/VERSIONING_RULES.md](docs/VERSIONING_RULES.md) for impact level
2. Run `scripts/bump-version.sh <new_version>` to update all tracked files
3. Fill in the CHANGELOG.md section created by the bump script
4. Document in [docs/llm/HISTORY.md](docs/llm/HISTORY.md)
5. Update [docs/llm/HANDOFF.md](docs/llm/HANDOFF.md) "Current Versions" section (prose, not just marker)
6. Run `scripts/check-version-sync.sh` to validate

### Documentation Maintenance

Keep these files synchronized:
- [LLM_START_HERE.md](LLM_START_HERE.md) "Current Focus" <-> [docs/llm/HANDOFF.md](docs/llm/HANDOFF.md) "Current Status"
- [docs/STRUCTURE.md](docs/STRUCTURE.md) <-> actual folder structure
- [docs/PROJECT_CONTEXT.md](docs/PROJECT_CONTEXT.md) <-> architecture reality
- Version markers in documentation files: managed by `scripts/bump-version.sh`, tracked in [docs/version-sync-manifest.yml](docs/version-sync-manifest.yml)

## Common Scenarios

### Scenario 1: Pure Web App (React + Node.js)
```bash
# Structure
src/
  frontend/  # React components
  backend/   # Node.js API
tests/
  unit/
  integration/
docs/

# Update STRUCTURE.md with this layout
# Add package.json version tracking to VERSIONING_RULES.md
```

### Scenario 2: Python Data Science Project
```bash
# Structure
src/
  data/          # Data processing
  models/        # ML models
  notebooks/     # Jupyter notebooks
tests/
scripts/         # Training/evaluation scripts
docs/

# Update VERSIONING_RULES.md to track versions in __init__.py or pyproject.toml
```

### Scenario 3: Infrastructure as Code
```bash
# Structure
infrastructure/
  terraform/
  ansible/
  kubernetes/
scripts/         # Deployment scripts
docs/
  operations/    # Runbooks (critical for ops)

# Remove src/ and tests/ if not needed
# Focus on runbooks in docs/operations/
```

### Scenario 4: CLI Tool
```bash
# Structure
cli/             # Renamed from src/
  commands/
  utils/
tests/
scripts/         # Build/release scripts
docs/

# Add installation instructions to README.md
```

## Maintenance Tips

### Regular Updates
- Review [docs/llm/HANDOFF.md](docs/llm/HANDOFF.md) at the start of each day/session
- Archive old [docs/llm/HISTORY.md](docs/llm/HISTORY.md) entries yearly (keep last 12 months visible)
- Update [docs/PROJECT_CONTEXT.md](docs/PROJECT_CONTEXT.md) when architecture changes

### Multi-LLM Collaboration
- Different LLMs can work on the same project by following the handoff protocol
- [docs/llm/HANDOFF.md](docs/llm/HANDOFF.md) is the single source of truth for current state
- "Do Not Touch" section prevents conflicts

### Human + LLM Collaboration
- Humans should also update [docs/llm/HANDOFF.md](docs/llm/HANDOFF.md) and [docs/llm/HISTORY.md](docs/llm/HISTORY.md)
- Use the same commit message format for consistency
- Review LLM changes before committing

## Troubleshooting

**Q: LLM doesn't follow the rules**
- Ensure [LLM_START_HERE.md](LLM_START_HERE.md) is shared at the beginning of every session
- Explicitly remind the LLM to update HANDOFF and HISTORY
- Check if rules are marked as "non-negotiable"

**Q: Documentation gets out of sync**
- Run `scripts/check-version-sync.sh` to detect version drift
- Run `scripts/dockit-sync-check.sh` to see which projects need updating
- Install the pre-commit hook: `cp scripts/pre-commit-hook.sh .git/hooks/pre-commit && chmod +x .git/hooks/pre-commit`
- Make documentation updates part of your definition of "done"

**Q: dockit-sync says "missing markers for section"**
- Your project's `LLM_START_HERE.md` needs `<!-- DOCKIT-TEMPLATE:START/END -->` markers around the template sections
- If you only want to sync some sections, set `adoption_mode: partial` in `.dockit-config.yml`

**Q: dockit-sync shows CONFLICT**
- Review both versions of a changed section or an unrecognized local copy.
  State initialization does not confer ownership. A fresh registration can
  discover conflicts in already marked sections.
- Preserve owner material explicitly. Unknown copies stop before writes,
  including when a section override was requested. Shallow source history
  may require the full approved central checkout to recognize an old file.
- Reconcile local changes and preview the result before applying. Repair
  ambiguous or nested markers before any selective sync. A private baseline
  can lag a verified pull from another clone. Compare the published record,
  actual sections and excluded paths first. Only after matching the
  template at the recorded release, reinitialize that checkout with
  `--init-state` and the correct registration identity. Replacing a
  `pre-registration` identity with an evidenced release during initialization
  requires `--force` and an explicit provenance decision. Prefer a reviewed
  full sync to advance the release. Repeat the dry run. Never rebaseline
  around an unresolved local edit.

**Q: "No sync state found" error**
- Run `--init-state` first: `scripts/dockit-sync.sh --init-state --project /path`
- This is required once per project to establish the baseline (it does not modify any files)

**Q: Too much history in HISTORY.md**
- Archive entries older than 12 months to `docs/llm/HISTORY_ARCHIVE_<YEAR>.md`
- Keep recent history visible for context

**Q: Multiple people/LLMs editing at once**
- Use Git branches for parallel work
- Merge HANDOFF.md carefully, keeping the most recent "Current Status"
- Append all HISTORY.md entries chronologically

## Next Steps

1. [ ] Complete the Quick Start steps above
2. [ ] Customize [docs/PROJECT_CONTEXT.md](docs/PROJECT_CONTEXT.md)
3. [ ] Update [docs/STRUCTURE.md](docs/STRUCTURE.md) with your layout
4. [ ] Have your first LLM session
5. [ ] Commit everything and push to your repository

## Getting Help

- Review the [PiHA-Deployer example](https://github.com/cdchushig/PiHA-Deployer) that inspired this scaffold
- Open an issue in the [LLM-DocKit repository](https://github.com/cdchushig/LLM-DocKit/issues)
- Adapt this scaffold to your needs - it's meant to be flexible!

---

**Remember**: This scaffold is a starting point. Adapt it to your workflow, remove what you don't need, and add what makes sense for your project. The core value is the LLM handoff protocol and documentation discipline.

## Optional delivery controls and honest validation

See `docs/DELIVERY_CONTRACT.md` for project integration. Synchronizing the four
`dockit-delivery-*` helpers and guidance installs capabilities only. Protection
requires a reviewed project probe, an actual guarded mutation entrypoint and a
rerunnable negative test with current recorded evidence. No existing adopter
command is changed automatically. Use selective `--only` sync and retain each
project's existing authority/recovery boundary.

The validator keeps legacy PASS/exit semantics for skipped checks and adds
`skipped` per result plus `checked`, `skipped`, `passed`, `failed` totals to JSON.
Quiet output suppresses PASS rows but keeps totals. Human output shows `[SKIP]`.

`handoff-shape` advises at more than 200 lines by default; set top-level
`handoff_max_lines: 0` to disable size advice. Content checks require explicit
scope and field declarations, for example:

```yaml
handoff_active_start: "<!-- DOCKIT-STATE:START -->"
handoff_active_end: "<!-- DOCKIT-STATE:END -->"
handoff_singleton_sections: "Current Status,Open work,Do Not Touch"
handoff_version_label: "- Current source version:"
handoff_shape_strict: true
```

Within those exact marker lines, the configured `##` title prefixes must each
appear once (word boundary required), and the explicit version must equal VERSION.
Fenced code, quotes and text outside the scope are excluded. Content findings
warn unless strict mode is explicitly enabled; size remains advisory even then.
This checks the declared structure, not arbitrary prose semantics. DocKit itself
activates these checks and Trace from 2026-09-21. Init generates downstream config
and omits source archives; sync preserves project HANDOFF/config ownership.

## Documentation language versus product language

Keep engineering sources in English while rendering operator-facing prose in
the user's selected language. In Carlos's workspace the product language is
Spanish. This applies to Dossier fields and exported JSON prose as well as
buttons, accessibility labels, dashboards and readable reports. Translating
navigation alone is insufficient. Preserve exact technical identifiers,
commands, source bytes, hashes and immutable historical revisions.

Adapt the Language Policy in LLM_START_HERE.md when initializing a project.
That project-local section is outside managed section sync; review and update
existing adopters explicitly. A source-template update is not a fleet rollout.
Dossier curation/publication follows ForgeOS's OFFLINE_CONTRACT.md and
ADOPTION_PACKET.md. Review all visible fields and the real reader before
publication; structural validation cannot certify translation quality.

## Optional Dossier local preparation

A project can opt in with the versioned `.forgeos/dossier.json` contract owned
by ForgeOS. Bootstrap only notices its presence, including invalid declarations.
Read ForgeOS docs/modules/dossier/OFFLINE_CONTRACT.md from a trusted checkout,
validate the pinned shared tool, and capture curated changes outside Git.
Include the latest checked local revision/link in Trace; no new capture is
required when content has not changed. Server publication remains unavailable
until D1. This source candidate installs no hooks and migrates no existing outbox.

Use the full backup directory basename reported by sync (including its unique suffix) with --restore; do not truncate it to the timestamp. The managed commit-policy example above is historical: current closeout follows docs/PUBLICATION_CLOSEOUT.md and requires actual authorized publication.
