"""Exercise the production diary logic with Swift Foundation, without building the app.

Usage: python Tests/run_model_tests.py
       python Tests/run_model_tests.py --wsl Ubuntu

The temporary test source loads the Models and Stores files, omitting only
Combine imports and observation annotations. All model methods run directly
from production.
"""

import argparse
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile


def kxbuild_header_args(swift, temporary):
    """KXBuild's Swift toolchain renames Linux C module folders such as os and
    dispatch to os_org and dispatch_org, so iOS builds use the Apple SDK headers.
    Foundation on Linux still needs them: link them back in a temporary folder."""
    if not sys.platform.startswith("linux"):
        return []
    try:
        info = json.loads(subprocess.check_output([swift, "-print-target-info"], text=True))
        resources = Path(info["paths"]["runtimeResourcePath"])
    except (OSError, subprocess.CalledProcessError, KeyError, ValueError):
        return []
    renamed = [p for p in resources.glob("*_org") if p.is_dir() and not (resources / p.name[:-4]).exists()]
    if not renamed:
        return []
    headers = Path(temporary) / "headers"
    headers.mkdir()
    for folder in renamed:
        (headers / folder.name[:-4]).symlink_to(folder, target_is_directory=True)
    return ["-Xcc", f"-I{headers}"]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--wsl", metavar="DISTRO")
    parser.add_argument("--swift-arg", action="append", default=[], help="Extra Swift interpreter argument")
    args = parser.parse_args()
    root = Path(__file__).resolve().parents[1]
    if args.wsl:
        # Run this same script inside the distro, so its Swift toolchain is handled the same way.
        mapped = subprocess.check_output(
            ["wsl", "-d", args.wsl, "--exec", "wslpath", "-a", root.as_posix()], text=True
        ).strip()
        swift_args = [f"--swift-arg={value}" for value in args.swift_arg]
        script = 'cd "$1" && shift && python3 Tests/run_model_tests.py "$@"'
        raise SystemExit(subprocess.call(["wsl", "-d", args.wsl, "--exec", "bash", "-lc", script, "--", mapped, *swift_args]))
    model_files = [root / "WaterDiary/Models/WaterModels.swift", root / "WaterDiary/Stores/WaterStore.swift"]
    model = "\n".join(path.read_text(encoding="utf-8") for path in model_files)
    model = model.replace("import Combine\n", "").replace(": ObservableObject", "").replace("@Published ", "")
    tests = (root / "Tests/WaterStoreTests.swift").read_text(encoding="utf-8")

    with tempfile.TemporaryDirectory(prefix="waterdiary-tests-") as temporary:
        path = Path(temporary) / "main.swift"
        path.write_text("import Foundation\n" + model + "\n" + tests, encoding="utf-8")
        swift = shutil.which("swift")
        if not swift:
            parser.error("Swift is unavailable; install Swift or select an existing WSL distro with --wsl.")
        command = [swift, *kxbuild_header_args(swift, temporary), *args.swift_arg, str(path)]
        raise SystemExit(subprocess.call(command))


if __name__ == "__main__":
    main()
