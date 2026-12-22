# HanaTaka2137's Scoop Bucket

```powershell
scoop bucket add xiyang6666 https://github.com/XiYang6666/scoop-bucket
scoop install xiyang6666/b-launcher xiyang6666/b-music
```

| Package                                                 | Windows    | Source                                                                 |
| ------------------------------------------------------- | ---------- | ---------------------------------------------------------------------- |
| [b-launcher](https://github.com/bi-software/b-launcher) | x64, ARM64 | Latest stable GitHub release                                           |
| [b-music](https://github.com/bi-software/b-music)       | x64        | Successful master push build via [nightly.link](https://nightly.link/) |

Both apps have Start menu shortcuts and command shims. Close them before upgrading.

```powershell
scoop update
scoop update b-launcher b-music
```

B Music is a development build. Its version combines the UTC build date and GitHub artifact ID. GitHub expires artifacts, so older builds may become unavailable. The bucket does not redistribute executables. Scoop checks each download against the upstream SHA256.

## Maintenance

GitHub Actions checks every six hours. Run **Update Scoop manifests** manually or use `python scripts/update.py` with Python 3.10+. The workflow needs permission to push to the default branch. If the repository name changes, adjust the install command above.
