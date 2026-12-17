---
name: setup-my-computer
description: >
  Get the user's computer ready for this BKM: Python 3.12, the `env` virtualenv, the packages in requirements.txt,
  git and a real clone, proven by the health check scripts/doctor.py. Fixes "command not found", PATH and pip
  trouble. Windows first; macOS and Linux adapted (say when a step is untested).
  TRIGGER: "set up my computer", "install", "is my computer ready", "python not found", "command not found",
  "pip error", "התקנה", "תתקין", "המחשב מוכן?", "לא מוצא את פייתון", or phase 1 of the guide.
---

# Set up my computer

Goal: `.\env\Scripts\python.exe scripts\doctor.py` prints no FAIL. Do every step yourself; the user only approves
installers (Windows asks "Do you want to allow this app to make changes to your device?": they click **Yes**). One
sentence per step on why.

## 1. Python 3.12

* Check: `py -3.12 --version`, then `python --version`. **Beware** a `python` that opens the Microsoft Store or
  prints nothing: that is Windows' "App execution alias", not Python.
* Why 3.12: the guide is tested on it, and the tools to come (local transcription) use packages that reach a new
  Python late. A newer Python already installed stays; 3.12 installs next to it, and `py -3.12` picks it.
* Install if missing, then **open a new terminal** (PATH changes only reach new ones) or call it by its full path
  (`$env:LOCALAPPDATA\Programs\Python\Python312\python.exe`):
  ```powershell
  winget install --id Python.Python.3.12 -e --source winget --accept-package-agreements --accept-source-agreements
  ```
* No winget? The user installs Python 3.12 from https://www.python.org/downloads/windows/ and ticks **"Add
  python.exe to PATH"** on the first screen.

## 2. The env and the packages

```powershell
py -3.12 -m venv env
.\env\Scripts\python.exe -m pip install --upgrade pip
.\env\Scripts\python.exe -m pip install -r requirements.txt
```

No `py` launcher? Use the Python 3.12 that answered in step 1 (`python -m venv env`). Always `env`, never `.venv` or
`venv` (CLAUDE.md rule 2). The maintainer, who runs `pytest`, installs `requirements-dev.txt` instead; CI uses it
too. On a company network pip may time out: ask the user for the proxy address and add
`--proxy http://<host>:<port>`.

## 3. Git, and a real clone

`doctor.py` checks that git runs and that this folder is a clone: a folder downloaded as a ZIP cannot pull updates.
No git: the user installs it from https://git-scm.com/downloads with the default options; then a new terminal. A
ZIP: clone again as in [docs/get_started.md](../../../docs/get_started.md), and move `my_projects/` across.

## 4. Word and Edge (warnings only, for now)

Word will open the documents the guide makes; Edge will draw diagrams and print PDF. Both are only WARN today,
because the tools that use them are still being built. Don't install them for the user; say what they will be for.

## 5. Later: local transcription

Interviews will be transcribed on the computer, so recordings never leave it. The model and its setup come with the
interview tools. Until then, say so if asked.

## Check

`.\env\Scripts\python.exe scripts\doctor.py` shows no FAIL. Record "המחשב מוכן" and the date in
`my_projects/PROGRESS.md`.

## macOS and Linux

Same steps with `python3.12 -m venv env` and `env/bin/python`. The maintainer has not tested them: say so, and record
what you had to change with `improve-this-guide`.
