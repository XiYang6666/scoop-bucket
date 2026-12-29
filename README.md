# HanaTaka2137's Scoop Bucket

Add the bucket once, then install the packages you want.

```powershell
scoop bucket add xiyang6666 https://github.com/XiYang6666/scoop-bucket
scoop install xiyang6666/<package name>
```

| Package | Windows | Source |
| --- | --- | --- |
| [b-launcher](https://github.com/bi-software/b-launcher) | x64, ARM64 | Stable GitHub release |
| [b-music](https://github.com/bi-software/b-music) | x64 | Successful push to `master` via [nightly.link](https://nightly.link/) |
| [disc-image-studio](https://github.com/JiaFeiMiao-K-Cat/DiscImageStudio) | x64, ARM64 | Stable GitHub release |
| [ebook-meta-editor](https://github.com/o0Zz/EBookMetaEditor) | AnyCPU (.NET Framework 4.8) | Stable GitHub release |
| [esp-idf](https://github.com/espressif/esp-idf) | x64 | Stable SDK archive with submodules and Espressif build tools |
| [pexiov-flutter](https://github.com/paditianxiu/pexiov_flutter) | x64 | A third-party Pixiv client built with Flutter that supports direct connections (no proxy required) and viewing animated images (GIFs) |
| [pixez](https://github.com/Notsfsssf/pixez-flutter) | x64 | A third-party Pixiv client built with Flutter that supports direct connections (no proxy required) and viewing animated images (GIFs) |

Each package provides a command matching its name. The desktop apps also have Start menu shortcuts. Close the apps and any active ESP-IDF shells before upgrading. Include only installed packages in the second command.

```powershell
scoop update
scoop update b-launcher b-music disc-image-studio ebook-meta-editor esp-idf
```

B Music is a development build. Its version combines the UTC build date and GitHub artifact ID. GitHub expires artifacts, so older builds may become unavailable. The bucket does not redistribute executables. Scoop checks each download against the upstream SHA256.

## ESP-IDF

Keep spaces out of both the Scoop and project paths. Make sure Git or MinGit is on `PATH`. The first install needs several gigabytes for the SDK, compilers for all supported targets, and Python dependencies. Scoop verifies the SDK archive. The installer uses `main/uv` for a private Python 3.13 and runs Espressif's `idf_tools.py` to install the toolchains and core Python packages.

The installer defaults to PyPI for Python packages. To select a mirror, set `PIP_INDEX_URL` in the shell before installation. Your pip configuration is left unchanged.

Open PowerShell in an ESP-IDF project directory. The first command activates the SDK for the current session.

```powershell
esp-idf
idf.py --version
idf.py build
```

You can also activate the SDK and run a command in one step with `esp-idf build`. To find the SDK root for an IDE, run `Join-Path (scoop prefix esp-idf) sdk`.

Each SDK version has its own virtual environment. Scoop keeps the managed Python, toolchains, and download cache under `persist\esp-idf`, separate from `~\.espressif`. Use `scoop uninstall -p esp-idf` to remove that data as well.

In CLion, set the toolchain **Environment file** to `shims\esp-idf.ps1` in your Scoop directory.

## Maintenance

GitHub Actions checks every six hours. Run **Update Scoop manifests** manually or use `python scripts/update.py` with Python 3.10+. The workflow needs permission to push to the default branch. For local API rate limits, set `GH_TOKEN` in the environment.

To add a package, create `bucket/<name>.json` and document its install command above. For automatic updates, add an entry named `<name>` to [scripts/sources.json](scripts/sources.json). The workflow picks up changes to tracked manifests automatically.

- Set `repo` to the upstream GitHub `owner/repository`.
- Use one `assets` string for a shared download or map each Scoop architecture to its own asset name.
- For stable releases, use the exact filename. It may contain `{tag}` or `{version}` (without the leading `v`) and a Scoop rename suffix such as `#/app.exe`.
- For Actions builds, set `workflow` and `branch` and use artifact names without the added `.zip` extension. The updater selects a successful push with all required artifacts still available.
