"""Builds the skins. Needs Python 3.10+ and nothing else.

    python scripts/build.py                      every skin from the working copy into dist/
    python scripts/build.py --serve              the same, then http://localhost:8123 rebuilt when a file changes
    python scripts/build.py --site               the published site from the release tags into dist/
    python scripts/build.py --check-release keycap 1.0.0    prints the release notes, fails if it cannot be released
"""
import argparse
import functools
import html
import io
import json
import re
import shutil
import subprocess
import sys
import tarfile
import tempfile
import threading
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import quote

ROOT = Path(__file__).resolve().parent.parent
REPO = "https://github.com/nistei/jellyfin-skins"
SITE = "https://nistei.github.io/jellyfin-skins"
VERSION = re.compile(r"\d+\.\d+\.\d+")


def fail(message):
    sys.exit(f"error: {message}")


def git(*args):
    return subprocess.run(["git", "-C", str(ROOT), *args], check=True, capture_output=True).stdout


def build_skin(source, target, version):
    """source: a skins/<id> folder. Writes <id>.css and one file per colour scheme into target."""
    skin = json.loads((source / "skin.json").read_text("utf8"))
    ident = source.name
    banner = f"/*! {skin['name']} {version} | MIT | {REPO} */\n"

    def asset(match):
        svg = (source / "assets" / match[1]).read_text("utf8").strip()
        return f'url("data:image/svg+xml,{quote(svg, safe="=/: ")}")'.replace("%27", "'")

    files = {f"{ident}.css": "".join(p.read_text("utf8") for p in sorted((source / "src").glob("*.css")))}
    for scheme in skin["schemes"]:
        files[f"{scheme.lower()}.css"] = (source / "schemes" / f"{scheme.lower()}.css").read_text("utf8")
    target.mkdir(parents=True, exist_ok=True)
    for name, css in files.items():
        css = re.sub(r'asset\("([\w.-]+)"\)', asset, css)
        if css.count("{") != css.count("}"):
            fail(f"{ident}/{name}: {css.count('{')} opening and {css.count('}')} closing braces")
        if "localhost" in css:
            fail(f"{ident}/{name} points at localhost")
        (target / name).write_text(banner + css, "utf8", newline="\n")
    return skin


def kefintweaks_entry(ident, skin, base):
    """The skin the way KefinTweaks lists it, in scripts/skinConfig.js and in its Skins JSON setting."""
    return {
        "name": skin["name"],
        "author": skin["author"],
        "url": [{"majorServerVersions": skin["jellyfin"], "urls": [f"{base}/{ident}/{ident}.css"]}],
        "colorSchemes": [{"name": s, "url": f"{base}/{ident}/{s.lower()}.css"} for s in skin["schemes"]],
    }


def write_index(out, skins, base):
    entries = [kefintweaks_entry(i, s, base) for i, (s, _) in skins.items()]
    (out / "kefintweaks.json").write_text(json.dumps(entries, indent=2) + "\n", "utf8", newline="\n")
    rows = "".join(
        f"<h2>{html.escape(s['name'])} {v}</h2><p>{html.escape(s['description'])}</p>"
        f"<pre>@import url(\"{base}/{i}/{i}.css\");</pre>"
        for i, (s, v) in skins.items()
    )
    (out / "index.html").write_text(
        '<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width">'
        "<title>Jellyfin skins</title><style>body{font:17px/1.5 system-ui;max-width:44rem;margin:3rem auto;"
        "padding:0 1rem;color:#27303b;background:#e6eaee}pre{padding:.8rem;overflow:auto;background:#fbfcfc;"
        "border:2px solid #8b98a6;border-radius:10px}a{color:#3535e6}</style><h1>Jellyfin skins</h1>"
        f'<p>Screenshots and installation: <a href="{REPO}">{REPO.removeprefix("https://")}</a></p>{rows}</html>\n',
        "utf8",
        newline="\n",
    )


def build_working_copy(out, base):
    skins = {}
    for source in sorted(p.parent for p in (ROOT / "skins").glob("*/skin.json")):
        skins[source.name] = (build_skin(source, out / source.name, "dev"), "dev")
    write_index(out, skins, base)
    return skins


def build_site(out):
    """Every release stays at /<skin>/<version>/, the newest one is also at /<skin>/."""
    releases = {}
    for tag in git("tag", "--list", "*-v*").decode().split():
        ident, _, version = tag.rpartition("-v")
        if VERSION.fullmatch(version):
            releases.setdefault(ident, []).append(tuple(map(int, version.split("."))))
    if not releases:
        fail("no release tags like keycap-v1.0.0")
    skins = {}
    for ident, versions in sorted(releases.items()):
        for number in sorted(versions):
            version = ".".join(map(str, number))
            with tempfile.TemporaryDirectory() as tmp:
                archive = git("archive", f"{ident}-v{version}", f"skins/{ident}")
                tarfile.open(fileobj=io.BytesIO(archive)).extractall(tmp, filter="data")
                source = Path(tmp) / "skins" / ident
                skin = build_skin(source, out / ident / version, version)
                shutil.copytree(out / ident / version, out / ident, dirs_exist_ok=True)
                skins[ident] = (skin, version)
    write_index(out, skins, SITE)
    return skins


def check_release(ident, version):
    source = ROOT / "skins" / ident
    if not (source / "skin.json").is_file():
        fail(f"there is no skin {ident}")
    if not VERSION.fullmatch(version):
        fail(f"{version} is not a version like 1.2.3")
    if git("tag", "--list", f"{ident}-v{version}").strip():
        fail(f"{ident} {version} is already released")
    log = (source / "CHANGELOG.md").read_text("utf8")
    notes = re.search(rf"^## {re.escape(version)}\s*$(.*?)(?=^## |\Z)", log, re.M | re.S)
    if not notes or not notes[1].strip():
        fail(f"skins/{ident}/CHANGELOG.md has no section '## {version}'")
    print(notes[1].strip())


def serve(out, base):
    lock = threading.Lock()
    built = {}

    class Handler(SimpleHTTPRequestHandler):
        def do_GET(self):
            # browsers ask for several files at once: rebuild once per change, never under another request
            with lock:
                state = {p: p.stat().st_mtime_ns for p in (ROOT / "skins").rglob("*") if p.is_file()}
                if state != built:
                    build_working_copy(out, base)
                    built.clear()
                    built.update(state)
                super().do_GET()

        def end_headers(self):
            self.send_header("Access-Control-Allow-Origin", "*")
            self.send_header("Access-Control-Allow-Private-Network", "true")
            self.send_header("Cache-Control", "no-store")
            super().end_headers()

    print(f"{base} (Ctrl+C stops it)")
    port = int(base.rpartition(":")[2])
    ThreadingHTTPServer(("127.0.0.1", port), functools.partial(Handler, directory=out)).serve_forever()


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--out", type=Path, default=ROOT / "dist")
    parser.add_argument("--serve", action="store_true")
    parser.add_argument("--port", type=int, default=8123)
    parser.add_argument("--site", action="store_true")
    parser.add_argument("--check-release", nargs=2, metavar=("SKIN", "VERSION"))
    args = parser.parse_args()
    if args.check_release:
        return check_release(*args.check_release)
    shutil.rmtree(args.out, ignore_errors=True)
    args.out.mkdir(parents=True)
    local = f"http://localhost:{args.port}"
    skins = build_site(args.out) if args.site else build_working_copy(args.out, local if args.serve else SITE)
    for ident, (_, version) in skins.items():
        print(f"built {ident} {version}")
    if args.serve:
        serve(args.out, local)


if __name__ == "__main__":
    main()
