# HanaTaka2137's Scoop Bucket

Add the bucket once, then install the packages you want.

```powershell
scoop bucket add xiyang6666 https://github.com/XiYang6666/scoop-bucket
scoop install xiyang6666/b-launcher
scoop install xiyang6666/b-music
scoop install xiyang6666/ebook-meta-editor
```

| Package | Windows | Source |
| --- | --- | --- |
| [b-launcher](https://github.com/bi-software/b-launcher) | x64, ARM64 | Stable GitHub release |
| [b-music](https://github.com/bi-software/b-music) | x64 | Successful push to `master` via [nightly.link](https://nightly.link/) |
| [ebook-meta-editor](https://github.com/o0Zz/EBookMetaEditor) | AnyCPU (.NET Framework 4.8) | Stable GitHub release |

Each app has a Start menu shortcut and a command matching its package name. Close the apps before upgrading. Include only installed packages in the second command.

```powershell
scoop update
scoop update b-launcher b-music ebook-meta-editor
```

B Music is a development build. Its version combines the UTC build date and GitHub artifact ID. GitHub expires artifacts, so older builds may become unavailable. The bucket does not redistribute executables. Scoop checks each download against the upstream SHA256.

## Maintenance

GitHub Actions checks every six hours. Run **Update Scoop manifests** manually or use `python scripts/update.py` with Python 3.10+. The workflow needs permission to push to the default branch. For local API rate limits, set `GH_TOKEN` in the environment.

To add a package, create `bucket/<name>.json` and document its install command above. For automatic updates, add an entry named `<name>` to [scripts/sources.json](scripts/sources.json). The workflow picks up changes to tracked manifests automatically.

- Set `repo` to the upstream GitHub `owner/repository`.
- Use one `assets` string for a shared download or map each Scoop architecture to its own asset name.
- For stable releases, use the exact filename. It may contain `{tag}` or `{version}` (without the leading `v`) and a Scoop rename suffix such as `#/app.exe`.
- For Actions builds, set `workflow` and `branch` and use artifact names without the added `.zip` extension. The updater selects a successful push with all required artifacts still available.
