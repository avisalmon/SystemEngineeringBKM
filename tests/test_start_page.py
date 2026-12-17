"""The start page is the link that goes to people: Hebrew, right to left, and it hands over to the AI."""

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
HTML = (ROOT / "index.html").read_text(encoding="utf-8")
VISIBLE = re.sub(r"<!--.*?-->", "", HTML, flags=re.S)  # a commented-out example is not a link to follow


def test_the_page_is_hebrew_right_to_left():
    assert '<html lang="he" dir="rtl">' in HTML


def test_the_page_hands_over_to_the_ai():
    for must in ("git clone https://github.com/avisalmon/SystemEngineeringBKM.git", "Git: Clone", "מה אני עושה פה?",
                 "code.visualstudio.com", "git-scm.com"):  # fmt: skip
        assert must in VISIBLE, must


def test_the_terminal_is_explained_before_it_is_used():
    """Most people have never seen a command line: clone with clicks first, and explain the terminal before any command."""
    assert HTML.index("מה זה טרמינל?") < HTML.index("git clone https://")
    assert "New Terminal" in HTML


def test_local_links_and_images_exist():
    """Pages has no folder views and shows Markdown raw: every local link must name a real page."""
    for target in re.findall(r'(?:href|src)="(?!https?:|mailto:|#|data:)([^"#?]+)', VISIBLE):
        assert (ROOT / target).is_file(), target


def test_storage_use_survives_blocked_storage():
    """Private windows and some school browsers throw on localStorage: any use must be guarded."""
    calls = re.findall(r"localStorage\.\w+", HTML)
    guarded = re.findall(r"try\s*\{[^}]*localStorage\.\w+", HTML)
    assert len(guarded) == len(calls)
