# Repository Guidelines

## Project Structure

This Scoop bucket hosts manifests. Executables stay upstream. No build is required.

- `bucket/` holds one JSON manifest per app. B Launcher tracks stable x64 and ARM64 releases. B Music tracks x64 artifacts from successful pushes to `master`.
- `scripts/update.py` reads GitHub metadata and updates versions, download URLs, and SHA256 hashes.
- `.github/workflows/update.yml` runs the updater every six hours or on manual dispatch. It explicitly lists the manifests to stage.

When adding a package, document it in `README.md` using the `xiyang6666` bucket alias. For automatic updates, register the package in `scripts/update.py` and add its path to the workflow’s `git add` command.

## Local Development

Run commands from the repository root. The updater uses Python 3.10+ and the standard library.

- `python scripts/update.py` queries GitHub and writes available updates in place. Set `GH_TOKEN` in the environment if authentication is needed. Never commit tokens.
- `git diff -- bucket/` shows generated changes. Check each architecture’s URL and hash against the upstream release or artifact.
- `git diff --check` checks unstaged changes for whitespace errors.

## Style and Naming

Use LF line endings, four spaces for Python and JSON, and two spaces for YAML. Use `snake_case` for Python functions and lowercase, hyphenated manifest names such as `b-launcher.json`. Preserve the updater’s JSON formatting and final newline.

## Validation

There is no dedicated test suite or coverage threshold. Validate every manifest in PowerShell 7 using the local Scoop schema. Adjust the path for custom installations.

```powershell
$schema = "$HOME/scoop/apps/scoop/current/schema.json"
Get-ChildItem ./bucket/*.json | ForEach-Object {
    if (-not (Test-Json -LiteralPath $_.FullName -SchemaFile $schema)) {
        throw "Invalid manifest: $($_.Name)"
    }
}
```

For updater changes, rerun the script with unchanged upstream metadata and verify that the second run produces no additional changes. Preserve checks against downgrades, missing hashes, and changed assets at the same version.

## Git Commits and Pull Requests

Use `type(scope): summary` with a lowercase type and scope and a short imperative summary, e.g. `chore(bucket): update Scoop manifests` or `fix(updater): skip expired artifacts`.

When a user explicitly asks an agent to commit, amend, or squash changes, add the agent’s `Co-authored-by` trailer to every resulting commit. Preserve existing co-authors without duplicates. Leave a blank line before the trailers. For Codex, use `Co-authored-by: Codex <noreply@openai.com>`.

In pull requests, list affected packages and architectures, link relevant releases or issues, and report the checks you ran.
