"""Refresh manifests using only upstream metadata. Run with Python 3.10+."""
import json
import os
import re
from pathlib import Path
from urllib.parse import quote, urlencode
from urllib.request import Request, urlopen

BUCKET = Path(__file__).resolve().parents[1] / "bucket"
SOURCES = Path(__file__).with_name("sources.json")


def api(repo, path):
    headers = {"Accept": "application/vnd.github+json"}
    if token := os.getenv("GH_TOKEN"):
        headers["Authorization"] = f"Bearer {token}"
    req = Request(f"https://api.github.com/repos/{repo}/{path}", headers=headers)
    with urlopen(req, timeout=30) as response:
        return json.load(response)


def package(url, asset):
    digest = asset.get("digest") or ""
    if not re.fullmatch(r"sha256:[0-9a-f]{64}", digest):
        raise ValueError("Missing SHA256 for " + asset["name"])
    return {"url": url, "hash": digest[7:]}


def release_builds(repo, assets):
    release = api(repo, "releases/latest")
    tag = release["tag_name"]
    if release["prerelease"] or release["draft"] or not re.fullmatch(r"v?\d+(?:\.\d+)+", tag):
        raise ValueError(f"{repo}: expected a stable release, got {tag}")
    version = tag.removeprefix("v")
    builds = {}
    for arch, template in assets.items():
        name, separator, rename = template.format(version=version, tag=tag).partition("#/")
        matches = [a for a in release["assets"] if a["name"] == name]
        if len(matches) != 1:
            raise ValueError(f"{repo} {tag}: expected one asset named {name}")
        asset = matches[0]
        url = f"https://github.com/{repo}/releases/download/{tag}/{quote(name, safe='')}"
        if asset["browser_download_url"] != url:
            raise ValueError(f"{repo}: unexpected download URL for {name}")
        builds[arch] = package(url + separator + rename, asset)
    return version, builds


def workflow_builds(repo, assets, workflow, branch):
    query = urlencode({"branch": branch, "event": "push", "status": "success", "per_page": 10})
    runs = api(repo, f"actions/workflows/{quote(workflow, safe='')}/runs?{query}")
    for run in runs["workflow_runs"]:
        if (run["event"], run["head_branch"], run["conclusion"]) != ("push", branch, "success"):
            continue
        data = api(repo, f"actions/runs/{int(run['id'])}/artifacts?per_page=100")
        available = {a["name"]: a for a in data["artifacts"] if not a["expired"]}
        if not all(name in available for name in assets.values()):
            continue
        builds = {}
        for arch, name in assets.items():
            asset = available[name]
            aid = int(asset["id"])
            url = f"https://nightly.link/{repo}/actions/artifacts/{aid}.zip"
            builds[arch] = package(url, asset)
        latest_id = max(int(available[name]["id"]) for name in assets.values())
        return f"{run['created_at'][:10].replace('-', '.')}.{latest_id}", builds
    raise ValueError(f"{repo}: no complete, unexpired build on {branch}")


def update(name, source):
    path = BUCKET / (name + ".json")
    manifest = json.loads(path.read_text(encoding="utf-8"))
    # A single asset updates the top-level URL and hash on all architectures.
    targets = manifest.get("architecture", {None: manifest})
    assets = source["assets"]
    if isinstance(assets, str):
        assets = {None: assets}
    if not assets or assets.keys() != targets.keys():
        raise ValueError(f"{name}: source architectures do not match the manifest")

    if "workflow" in source:
        version, builds = workflow_builds(source["repo"], assets, source["workflow"], source["branch"])
    else:
        version, builds = release_builds(source["repo"], assets)

    current = tuple(map(int, manifest["version"].split(".")))
    incoming = tuple(map(int, version.split(".")))
    if incoming < current:
        raise ValueError(f"Refusing downgrade of {name}")
    if incoming == current:
        for arch, build in builds.items():
            if any(targets[arch].get(key) != value for key, value in build.items()):
                raise ValueError(f"{name} changed without a version bump")
        return

    manifest["version"] = version
    for arch, build in builds.items():
        targets[arch].update(build)
    path.write_text(json.dumps(manifest, indent=4) + "\n", encoding="utf-8", newline="\n")
    print(name, version)


if __name__ == "__main__":
    for name, source in json.loads(SOURCES.read_text(encoding="utf-8")).items():
        update(name, source)
