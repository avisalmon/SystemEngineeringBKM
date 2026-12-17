"""BKM rules 3 and 4 (from the bkm-bkm skill): users never contribute, and maintainer mode stays private.

Users pull updates; nothing they read asks them to fork, push or open a pull request. The maintainer's publishing
rules live in a git-ignored CLAUDE.local.md, and the public CLAUDE.md only points at it with a neutral line."""

import re
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MARKER = "# BKM maintainer mode"
# Skills that publish the user's work to the user's OWN repository (blueprint BKMs) may talk about pull requests.
OWN_REPO_SKILLS = {"publish-to-github"}
INVITATION = re.compile(
    r"\b(open|send|submit|create|make|raise|file)\s+(a\s+|an\s+|your\s+)?(pull\s+request|PR)s?\b"
    r"|\bgh\s+pr\s+(create|merge)\b"
    r"|\bfork(ing)?\s+(this|the)\s+(repo|repository|guide|blueprint|BKM)\b"
    r"|\b(PRs|pull\s+requests)\s+(are\s+)?welcome\b",
    re.IGNORECASE,
)


def public_files():
    """Everything a user who clones the repo reads, and so does their AI."""
    files = [ROOT / name for name in ("README.md", "CLAUDE.md", "AGENTS.md", "index.html",
                                      ".github/copilot-instructions.md")]
    files += ROOT.glob("docs/**/*.md")
    skills = ROOT / ".claude" / "skills"
    files += (p for p in skills.glob("**/*.md") if p.relative_to(skills).parts[0] not in OWN_REPO_SKILLS)
    return [path for path in files if path.is_file()]


def test_the_maintainer_file_is_ignored_and_never_tracked():
    ignore = (ROOT / ".gitignore").read_text(encoding="utf-8").splitlines()
    assert "CLAUDE.local.md" in ignore, "add CLAUDE.local.md to .gitignore"
    done = subprocess.run(["git", "ls-files", "--", "CLAUDE.local.md"], cwd=ROOT, capture_output=True, text=True)
    assert not done.stdout.strip(), "CLAUDE.local.md is tracked: git rm --cached CLAUDE.local.md"


def test_claude_md_and_its_generated_copies_point_at_maintainer_mode():
    """Claude Code loads CLAUDE.local.md by itself; Copilot and Cursor read it only because this line tells them to."""
    for name in ("CLAUDE.md", "AGENTS.md", ".github/copilot-instructions.md"):
        path = ROOT / name
        if name == "CLAUDE.md" or path.exists():
            text = path.read_text(encoding="utf-8")
            assert "CLAUDE.local.md" in text and MARKER in text, f"{name}: add the maintainer-mode pointer line"


def test_nothing_a_user_reads_asks_them_to_contribute():
    found = []
    for path in public_files():
        text = path.read_text(encoding="utf-8", errors="ignore")
        for match in INVITATION.finditer(text):
            line = text.count("\n", 0, match.start()) + 1
            found.append(f"{path.relative_to(ROOT).as_posix()}:{line}: {match.group(0)!r}")
    for folder in ("", ".github/", "docs/"):
        if (ROOT / f"{folder}CONTRIBUTING.md").exists():
            found.append(f"{folder}CONTRIBUTING.md exists")
    assert not found, "users pull updates and never contribute; publishing steps go in CLAUDE.local.md:\n" + "\n".join(found)
