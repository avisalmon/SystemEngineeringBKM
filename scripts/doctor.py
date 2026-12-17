#!/usr/bin/env python
"""Check that this computer is ready for the guide, and say exactly what to fix. Read-only: changes nothing.

    python scripts/doctor.py

Each line is OK, WARN or FAIL, and every FAIL says what to do. Exit code 0 = no FAIL.
The chat runs this after setup and whenever something does not work. Anything diagnosed by hand
more than once belongs in here (improve-this-guide skill).
"""

import argparse
import importlib.metadata
import os
import platform
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
GUIDE_URL = "https://github.com/avisalmon/SystemEngineeringBKM"
# Every package the guide needs, by its pip name. Keep in step with requirements.txt.
PACKAGES = ["markdown-it-py", "linkify-it-py", "mdurl"]
EDGE = [
    Path(os.environ.get(name, default)) / "Microsoft" / "Edge" / "Application" / "msedge.exe"
    for name, default in (("ProgramFiles(x86)", r"C:\Program Files (x86)"), ("ProgramFiles", r"C:\Program Files"))
]

results = []


def report(level, what, fix=""):
    results.append(level)
    line = f"{level:4}  {what}"
    if fix:
        line += f"\n      -> {fix}"
    print(line, flush=True)


def word_installed():
    """Word registers itself for automation; the documents tools will drive it that way."""
    try:
        import winreg
    except ImportError:  # not Windows
        return False
    try:
        winreg.CloseKey(winreg.OpenKey(winreg.HKEY_CLASSES_ROOT, "Word.Application"))
        return True
    except OSError:
        return False


def check_computer():
    system = platform.system()
    if system == "Windows":
        report("OK", f"Windows {platform.release()} ({platform.machine()})")
    else:
        report("WARN", f"{system}: this guide is tested on Windows; the chat will adapt the steps")

    version = platform.python_version()
    if sys.version_info[:2] == (3, 12):
        report("OK", f"Python {version}")
    elif sys.version_info >= (3, 13):
        report("WARN", f"Python {version}: newer than 3.12, the version the guide is tested on",
               "build env with Python 3.12 (setup-my-computer)")
    elif sys.version_info >= (3, 10):
        report("WARN", f"Python {version}: the guide is tested on 3.12", "install Python 3.12 (setup-my-computer)")
    else:
        report("FAIL", f"Python {version} is too old", "install Python 3.12 (setup-my-computer)")

    env = ROOT / "env"
    if Path(sys.prefix).resolve() == env.resolve():
        report("OK", "running inside the guide's env")
    elif env.exists():
        report("WARN", "env exists but this run is outside it", r"run with .\env\Scripts\python.exe scripts\doctor.py")
    else:
        report("FAIL", "no env folder yet",
               r"py -3.12 -m venv env, then .\env\Scripts\python.exe -m pip install -r requirements.txt")

    for package in PACKAGES:
        try:
            report("OK", f"{package} {importlib.metadata.version(package)}")
        except importlib.metadata.PackageNotFoundError:
            report("FAIL", f"{package} is not installed in this Python",
                   r".\env\Scripts\python.exe -m pip install -r requirements.txt")

    git = shutil.which("git")
    if not git:
        report("FAIL", "git is not installed", "install it from https://git-scm.com/downloads with the default options")
    else:
        done = subprocess.run([git, "--version"], capture_output=True, text=True, errors="replace")
        report("OK", done.stdout.strip() or "git")
        inside = subprocess.run([git, "rev-parse", "--is-inside-work-tree"], cwd=ROOT, capture_output=True, text=True)
        if inside.returncode == 0:
            report("OK", "this folder is a clone, so it can pull updates")
        else:
            report("FAIL", "this folder was downloaded, not cloned, so it cannot pull updates",
                   f"clone it instead: git clone {GUIDE_URL}.git")

    if system == "Windows":
        if word_installed():
            report("OK", "Microsoft Word (for the Word files, in a later update)")
        else:
            report("WARN", "Microsoft Word not found: needed later, to open the Word files the guide makes",
                   "nothing to do now; without Word the PDF files will come from Edge")
        if any(path.exists() for path in EDGE):
            report("OK", "Microsoft Edge (for diagrams and PDF, in a later update)")
        else:
            report("WARN", "Microsoft Edge not found: needed later, for diagrams and PDF",
                   "install it from https://www.microsoft.com/edge")


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.parse_args(argv)
    print("Doctor\n------")
    check_computer()
    failed = results.count("FAIL")
    print(f"\n{failed} FAIL, {results.count('WARN')} WARN" if failed else "\nAll good.")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
