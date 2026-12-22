"""Refresh manifests using only upstream metadata. Run with Python 3.10+."""
import json
import os
import re
from pathlib import Path
from urllib.request import Request, urlopen

BUCKET = Path(__file__).resolve().parents[1] / "bucket"


def api(path):
    headers = {"Accept": "application/vnd.github+json"}
    if token := os.getenv("GH_TOKEN"):
        headers["Authorization"] = f"Bearer {token}"
    req = Request("https://api.github.com/repos/bi-software/" + path, headers=headers)
    with urlopen(req, timeout=30) as response:
        return json.load(response)


def package(url, asset):
    digest = asset.get("digest") or ""
    if not re.fullmatch(r"sha256:[0-9a-f]{64}", digest):
        raise ValueError("Missing SHA256 for " + asset["name"])
    return {"url": url, "hash": digest[7:]}


def launcher():
    release = api("b-launcher/releases/latest")
    tag = release["tag_name"]
    if not re.fullmatch(r"v?\d+(?:\.\d+)+", tag) or release["prerelease"] or release["draft"]:
        raise ValueError("Expected a stable launcher release")
    builds = {}
    for arch, cpu in [("64bit", "x64"), ("arm64", "arm64")]:
        name = f"b-launcher-windows-{cpu}.exe"
        asset, = [a for a in release["assets"] if a["name"] == name]
        url = f"https://github.com/bi-software/b-launcher/releases/download/{tag}/{name}"
        if asset["browser_download_url"] != url:
            raise ValueError("Unexpected asset URL")
        builds[arch] = package(url + "#/b-launcher.exe", asset)
    return tag.removeprefix("v"), builds


def music():
    path = "b-music/actions/"
    runs = api(path + "workflows/build.yml/runs?branch=master&event=push&status=success&per_page=10")
    for run in runs["workflow_runs"]:
        if (run["event"], run["head_branch"], run["conclusion"]) != ("push", "master", "success"):
            continue
        data = api(path + f"runs/{int(run['id'])}/artifacts")
        for asset in data["artifacts"]:
            if asset["name"] != "b-music-windows-x86_64" or asset["expired"]:
                continue
            aid = int(asset["id"])
            url = f"https://nightly.link/bi-software/b-music/actions/artifacts/{aid}.zip"
            return f"{run['created_at'][:10].replace('-', '.')}.{aid}", {"64bit": package(url, asset)}
    raise ValueError("No valid B Music build found")


def update(name, source):
    path = BUCKET / (name + ".json")
    manifest = json.loads(path.read_text(encoding="utf-8"))
    version, builds = source()
    if manifest["version"] == version:
        if manifest["architecture"] != builds:
            raise ValueError(f"{name} changed without a version bump")
        return
    if tuple(map(int, version.split("."))) < tuple(map(int, manifest["version"].split("."))):
        raise ValueError(f"Refusing downgrade of {name}")
    manifest.update(version=version, architecture=builds)
    path.write_text(json.dumps(manifest, indent=4) + "\n", encoding="utf-8", newline="\n")
    print(name, version)


if __name__ == "__main__":
    update("b-launcher", launcher)
    update("b-music", music)
