<!-- doc-version: 4.30.0 -->
# Versioning Rules

## Version Format
Use Semantic Versioning (SemVer): MAJOR.MINOR.PATCH.

## Version Location
Document where version identifiers live in your project (e.g., VERSION="x.y.z" at the top of scripts, package.json, or pyproject.toml).

Current version sources:
- `VERSION`: primary source of truth for project version
- `docs/version-sync-manifest.yml`: lists all files tracked for version sync

## Scaffold Versioning (LLM-DocKit Itself)
If you are using LLM-DocKit as a scaffold/template repository, version the scaffold so downstream forks can pin a known structure.

Recommended sources of truth:
- Git tags / GitHub releases (e.g., `v2.0.0`)
- A `VERSION` file at repo root (e.g., `2.0.0`)
- `CHANGELOG.md` describing user-visible changes

## Version Bump Guidelines

### Patch (x.y.Z)
- Bug fixes or documentation updates
- Non-breaking maintenance tasks
- Logging improvements or refactoring without behaviour changes

### Minor (x.Y.z)
- Backward-compatible features
- Optional configuration additions
- New capabilities that do not break existing workflows

### Major (X.y.z)
- Breaking changes or required configuration updates
- Removals or incompatible behaviour changes
- Large architectural shifts that require operator action

## Synchronization Rules

All files requiring version markers are listed in `docs/version-sync-manifest.yml`.
This manifest is the single source of truth for version sync.

### Automated Version Bump
Run the bump script to update all tracked files atomically:
```
scripts/bump-version.sh <new_version>
```
The script reads the manifest and updates:
- `VERSION` file (plain version string)
- `<!-- doc-version: X.Y.Z -->` HTML comment markers in documentation files
- `CHANGELOG.md` section header (adds `## [X.Y.Z]` placeholder)
- JSON top-level `version` fields (`json-version`)
- OpenAPI-style YAML `info.version` fields (`yaml-info-version`)
- `package-lock.json` top-level `version` and `packages[""].version` fields (`package-lock-version`)

For a project with `docs/llm/PROJECT_PRE_PUSH_GATE_REQUIRED`, the bump adds
the new version marker at the beginning of `docs/llm/HANDOFF.md`. The previous
HANDOFF is kept byte for byte after that prefix, including older markers and
its original line endings. This allows a reviewed historical block to remain
exact while `check-version-sync.sh` reads the first marker. The bump is
idempotent for the same version (even if a manifest entry is repeated),
preserves the file mode, and refuses a gated
HANDOFF without any valid version marker before changing a version target.
The same preflight applies to CRLF manifests and a missing HANDOFF. A prior
marker for the requested version below the first line stays in the byte-exact
history; a second invocation does not add another current marker. Temporary
output is removed if the update fails, and read-only modes are restored.
If neither GNU nor BSD/macOS `stat` can report the mode, the gated bump
refuses the change before writing any version target.
An existing status block may precede its old marker; after the bump, place
the new current status block below the new first-line marker.
When a project uses strict `handoff-shape` or Trace checks, declare
`handoff_history_boundary: "<!-- DOCKIT-STATE:HISTORY -->"` in its local
`.dockit-config.yml`, put one closed current `DOCKIT-STATE:START/END` block
before that boundary, and put the unchanged old HANDOFF after it. The
`handoff-shape` and `trace-protocol` then require the exact declared boundary
and inspect only the active block or Trace Anchor. Other DocKit checks retain
their normal first-match behavior, so the new current status must precede the
history. Historical blocks after the boundary remain readable evidence.
Without that declaration, duplicate active blocks still fail as before.
Projects without that opt-in keep the existing replacement behavior. An agent
must still write the new current status block. If a candidate bump is
abandoned, restore its new prefix from version control before the next bump;
earlier markers are historical and are not rewritten.

### Validation
Run the check script to detect version drift:
```
scripts/check-version-sync.sh
```
This exits 0 if all files match VERSION, or exits 1 with details on which files are out of sync.

### Pre-Commit Hook
Install the pre-commit hook to catch drift before it is committed:
```
cp scripts/pre-commit-hook.sh .git/hooks/pre-commit
chmod +x .git/hooks/pre-commit
```
The hook:
1. Blocks commits where VERSION is staged but manifest targets are not.
2. Warns when code/config files change without a HISTORY.md update.
3. Runs check-version-sync.sh.

### Adding New Files to Version Tracking
To track a new file:
1. Add an entry to `docs/version-sync-manifest.yml`.
2. Choose the marker type that matches the file:
   - `version-file`: plain `X.Y.Z` on the first line.
   - `changelog`: `## [X.Y.Z]` section header.
   - `html-comment`: `<!-- doc-version: X.Y.Z -->`.
   - `json-version`: JSON top-level `"version": "X.Y.Z"`.
   - `yaml-info-version`: YAML `info.version`.
   - `package-lock-version`: both package-lock top-level `version` and `packages[""].version`.
3. Insert the marker/value matching current `VERSION`.
4. Run `scripts/check-version-sync.sh` to verify.

Unknown marker types are errors. If a project needs a new marker shape, add
matching support to both `scripts/check-version-sync.sh` and
`scripts/bump-version.sh` before using it in the manifest.

## Update Process
1. Determine the impact level (patch, minor, major).
2. Run `scripts/bump-version.sh <new_version>` to update all tracked files.
3. Fill in the CHANGELOG.md section created by the bump script.
4. Update docs/llm/HANDOFF.md with the new version context (prose, not just marker).
5. Append a HISTORY.md entry documenting the version change rationale.
6. Run `scripts/check-version-sync.sh` to confirm everything is in sync.

## Environment Variables (If Applicable)
- Avoid editing generated .env.example files directly; update the source .env or secrets management system and regenerate the template.
- Never commit real credentials.
- When adding new variables, document them and communicate the change in docs/llm/HISTORY.md and the relevant README.

## Tips
- When in doubt, choose the higher-impact version bump to avoid underreporting changes.
- Keep versioning consistent between code, documentation, and distribution artifacts.
- Record every version change in the history log with reasoning.
