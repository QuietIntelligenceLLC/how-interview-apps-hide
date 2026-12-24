"""How does a Mac app keep its window out of a screen share? Read it from the app's public file, without starting it.

    python read_apps.py apps.json result.json            # every app of the list
    python read_apps.py apps.json result.json "Cluely"   # one app of the list

apps.json is {"<name>": "<public download link of its .dmg or .zip>"}. The script downloads one file at a time into a temporary folder,
mounts it read-only (or unpacks it), looks for the names in SETTING in every file of the app, and writes what it found. It never starts the
app and never signs in anywhere. macOS only.

A name in a file shows what an app can use. It is no proof of what the app does in each case, and this script
looks only for the setting.
"""
import json
import os
import pathlib
import plistlib
import re
import subprocess
import sys
import tempfile
import time

# The setting: Electron, Tauri and macOS call it by different names, and all of them end in NSWindow.sharingType = none.
SETTING = ["setContentProtection", "contentProtected", "set_content_protected", "setContentProtected", "setSharingType", "sharingType", "NSWindowSharingNone"]
SKIP = (".png", ".icns", ".jpg", ".svg", ".ttf", ".woff2", ".mp3", ".wav", ".onnx", ".bin", ".pak", ".css", ".strings", ".car", ".nib")
ENGINES = ("Electron Framework.framework", "Chromium Embedded Framework.framework")
AGENT = "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/158.0.0.0 Safari/537.36"


def run(*args, **more):
    return subprocess.run(args, capture_output=True, text=True, timeout=600, **more)


def bundles(root: pathlib.Path):
    for folder, dirs, _ in os.walk(root):
        for d in list(dirs):
            if d.endswith(".app"):
                dirs.remove(d)
                yield pathlib.Path(folder) / d


def files(app: pathlib.Path):
    for folder, dirs, names in os.walk(app):
        dirs[:] = [d for d in dirs if d not in ENGINES and d != "_CodeSignature" and not d.endswith(".lproj")]
        for n in names:
            p = pathlib.Path(folder) / n
            if p.is_file() and not p.is_symlink() and p.stat().st_size > 400 and p.suffix.lower() not in SKIP:
                yield p


def built_with(app: pathlib.Path) -> str:
    electron = app / "Contents/Frameworks/Electron Framework.framework/Versions/A/Resources/Info.plist"
    if electron.exists():
        return "Electron " + str(plistlib.loads(electron.read_bytes()).get("CFBundleVersion"))
    if (app / "Contents/Frameworks/FlutterMacOS.framework").exists():
        return "Flutter"
    program = b"".join(p.read_bytes() for p in (app / "Contents/MacOS").glob("*") if p.is_file())
    return "Tauri" if program.count(b"tauri") > 20 else "native"


def look(app: pathlib.Path, work: pathlib.Path) -> list[dict]:
    info = plistlib.loads((app / "Contents/Info.plist").read_bytes())
    found = {}
    inside = []
    for p in files(app):
        if p.suffix == ".zip" and p.stat().st_size > 5_000_000:
            target = pathlib.Path(tempfile.mkdtemp(dir=work))
            run("ditto", "-x", "-k", str(p), str(target))
            for nested in bundles(target):
                inside += look(nested, work)
            continue
        data = p.read_bytes()
        for name in SETTING:
            n = data.count(name.encode())
            if n:
                found.setdefault(name, {})[str(p.relative_to(app))] = n
    gate = run("spctl", "-a", "-vv", str(app)).stderr
    return [{
        "program": app.stem,
        "version": info.get("CFBundleShortVersionString"),
        "built_with": built_with(app),
        "notarized_by_apple": "Notarized Developer ID" in gate,
        "setting": found,
    }] + inside


def read(name: str, url: str) -> dict:
    with tempfile.TemporaryDirectory() as tmp:
        work = pathlib.Path(tmp)
        file, mount = work / "download", work / "mount"
        mount.mkdir()
        run("curl", "-sSL", "-A", AGENT, "-m", "580", "-o", str(file), url)
        mounted = False
        if file.read_bytes()[:2] == b"PK":
            run("ditto", "-x", "-k", str(file), str(mount))
        else:
            mounted = run("hdiutil", "attach", "-nobrowse", "-readonly", "-noautoopen", "-mountpoint", str(mount), str(file), input="Y\n").returncode == 0
        try:
            apps = [row for app in bundles(mount) for row in look(app, work)]
        finally:
            if mounted:
                run("hdiutil", "detach", str(mount), "-force")
    return {"link": re.sub(r"\?.*", "", url), "read": time.strftime("%Y-%m-%d", time.gmtime()), "apps": apps}


def main() -> int:
    if len(sys.argv) < 3:
        sys.exit(__doc__)
    wanted = json.loads(pathlib.Path(sys.argv[1]).read_text())
    out = pathlib.Path(sys.argv[2])
    result = json.loads(out.read_text()) if out.exists() else {}
    for name, url in wanted.items():
        if len(sys.argv) > 3 and name not in sys.argv[3:]:
            continue
        result[name] = read(name, url)
        out.write_text(json.dumps(result, indent=1) + "\n")
        for a in result[name]["apps"]:
            print(f"{name}: {a['program']} {a['version']}, {a['built_with']}, the setting: {', '.join(a['setting']) or 'not found'}")
        if not result[name]["apps"]:
            print(f"{name}: NO APP in the file")
    return 0


if __name__ == "__main__":
    sys.exit(main())
