"""The course book (course/) and the Hebrew documents: house style, slide decks, dates and the rendered pages.

The writing rules are in the course-book skill. Private terms (company names, names heard in the recordings) are
never committed: the maintainer keeps them in course_raw/private_terms.json, which git ignores, and the test that
uses them is skipped where that file is missing (a user's clone, CI)."""

import json
import re
import subprocess
import unicodedata
from datetime import date
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
PRIVATE_TERMS = ROOT / "course_raw" / "private_terms.json"
HEB = "\u0590-\u05FF"

# Dashes other than the hyphen, the minus sign and arrows: the house style writes words instead
BANNED_CHARS = {chr(c) for c in range(0x2010, 0x2016)} | set("\u2212\u2192\u2190\u21d2\u21d0\u2194\u27f6\u27f5")
BANNED_TEXT = ["@@NEXT@@", "<div dir"]  # a build marker left behind; raw bidi markup instead of Hebrew-first text
MERMAID_SKIP = ("flowchart", "graph", "style", "classDef", "class ", "linkStyle", "end", "%%")
LABEL_RES = [re.compile(r"\[([^\[\]]*)\]"), re.compile(r"\(([^()]*)\)"), re.compile(r"\{([^{}]*)\}"),
             re.compile(r"\|([^|]*)\|"), re.compile(r"--\s*\"([^\"]*)\"\s*-->")]  # fmt: skip

MONTHS = ["ינואר", "פברואר", "מרץ", "אפריל", "מאי", "יוני", "יולי", "אוגוסט", "ספטמבר", "אוקטובר", "נובמבר", "דצמבר"]
MONTH = "|".join(MONTHS)
WEEKDAY_LETTERS = {"א": 6, "ב": 0, "ג": 1, "ד": 2, "ה": 3, "ו": 4, "ש": 5}  # Python: Monday is 0
WEEKDAY_NAMES = {"ראשון": 6, "שני": 0, "שלישי": 1, "רביעי": 2, "חמישי": 3, "שישי": 4, "שבת": 5}
DAY_FIRST = re.compile(rf"יום ([אבגדהוש])['׳],? (\d{{1,2}}) ב({MONTH}) (\d{{4}})")
DATE_FIRST = re.compile(rf"(\d{{1,2}}) ב({MONTH}) (\d{{4}}), שהוא יום ({'|'.join(WEEKDAY_NAMES)})")


def files():
    """Tracked files and new ones git does not ignore, as paths relative to the root."""
    done = subprocess.run(["git", "ls-files", "-co", "--exclude-standard"], cwd=ROOT, capture_output=True, text=True)
    return sorted({line for line in done.stdout.splitlines() if line and (ROOT / line).is_file()})


def markdown_files():
    return [name for name in files() if name.endswith(".md")]


def text_files():
    return [name for name in files() if name.endswith((".md", ".html", ".py", ".css", ".js", ".json", ".txt", ".yml"))
            and not name.startswith("assets/vendor/")]  # fmt: skip


def hebrew_documents():
    """Documents written in Hebrew, for a reader: the course book and the user's documents."""
    names = set(markdown_files())
    wanted = {"README.md", "docs/README.md", "docs/get_started.md", "docs/journey.md", "docs/lessons_log.md",
              "my_projects/README.md", "course/README.md"}  # fmt: skip
    book = {n for n in names if re.fullmatch(r"course/(\d\d_[^/]+/(README|slides)|[^/]+)\.md", n)}
    return sorted((wanted & names) | book)


def appendices():
    return [n for n in markdown_files() if re.fullmatch(r"course/[^/]+\.md", n) and n != "course/README.md"]


def decks():
    return [n for n in markdown_files() if re.fullmatch(r"course/\d\d_[^/]+/slides\.md", n)]


def chapters():
    return [n for n in markdown_files() if re.fullmatch(r"course/\d\d_[^/]+/README\.md", n)]


def read(name):
    return (ROOT / name).read_text(encoding="utf-8")


def first_strong(text):
    """'R' when the first letter that sets the direction is right-to-left, 'L' when left-to-right, else None."""
    text = re.sub(r"<!--.*?-->", "", text)
    text = re.sub(r"\]\([^)]*\)", "]", text)
    text = re.sub(r"`[^`]*`", "", text)
    text = re.sub(r"<[^>]+>", "", text)
    for ch in text:
        bidi = unicodedata.bidirectional(ch)
        if bidi in ("R", "AL"):
            return "R"
        if bidi == "L":
            return "L"
    return None


def strip_block_prefix(line):
    s = line.strip()
    while s.startswith(">"):
        s = s[1:].lstrip()
    s = re.sub(r"^#{1,6}\s+", "", s)
    return re.sub(r"^([-*+]|\d+[.)])\s+", "", s)


def style_problems(name, text=None):
    """Every block and table cell starts with a Hebrew letter (or the reader's screen flips it to left-to-right),
    Mermaid labels are Hebrew only, and no build markers or raw bidi markup are left."""
    problems = []

    def add(number, message, text):
        problems.append(f"{name}:{number}: {message}: {text.strip()[:90]}")

    lines = (read(name) if text is None else text).splitlines()
    in_comment = in_code = False
    code_lang = ""
    for number, line in enumerate(lines, 1):
        for text in BANNED_TEXT:
            if text in line:
                add(number, f"banned text {text!r}", line)
        s = line.strip()
        if in_comment:
            in_comment = "-->" not in s
            continue
        if s.startswith("<!--"):
            in_comment = "-->" not in s
            continue
        if s.startswith("```"):
            in_code, code_lang = (False, "") if in_code else (True, s[3:].strip().lower())
            continue
        if in_code:
            if code_lang == "mermaid" and s and not s.startswith(MERMAID_SKIP):
                for rx in LABEL_RES:
                    for label in rx.findall(s):
                        label = label.strip()
                        if len(label) >= 2 and label[0] == label[-1] == '"':
                            label = label[1:-1]
                        label = re.sub(r"<br\s*/?>", " ", label)
                        if re.search(r"[A-Za-z]", label) or any(q in label for q in "\"'\u05f3\u05f4"):
                            add(number, "a Mermaid label that is not Hebrew only", label)
            continue
        if s == "---":
            if number > 1 and lines[number - 2].strip():
                add(number, "no blank line before ---, so the line above becomes a heading", lines[number - 2])
            continue
        if not s:
            continue
        if s.startswith("|"):
            cells = [c.strip() for c in s.strip("|").split("|")]
            if all(re.fullmatch(r":?-{3,}:?", c) for c in cells):
                continue
            for cell in cells:
                if not cell:
                    add(number, "an empty table cell", s)
                elif first_strong(cell) == "L":
                    add(number, "a table cell that does not start in Hebrew", cell)
            continue
        body = strip_block_prefix(s)
        if body and first_strong(body) == "L":
            add(number, "a block that does not start in Hebrew", s)
    return problems


def deck_problems(name):
    """The deck format (the comment at the top of every slides.md): a header, numbered slides, a footer."""
    lines = read(name).splitlines()
    problems = []
    seps = [i for i, line in enumerate(lines) if line.strip() == "---"]
    if len(seps) < 2:
        return [f"{name}: fewer than two --- separators"]
    header = lines[: seps[0]]
    if not any(line.startswith("# ") for line in header) or not any(line.startswith(">") for line in header):
        problems.append(f"{name}: the header needs an H1 title and a blockquote")
    if not any(line.strip() for line in lines[seps[-1] + 1 :]):
        problems.append(f"{name}: the footer is empty")
    chunks = [(seps[k] + 1, lines[seps[k] + 1 : seps[k + 1]]) for k in range(len(seps) - 1)]
    for k, (start, chunk) in enumerate(chunks, 1):
        body = [line for line in chunk if line.strip()]
        where = f"{name}: slide {k} (line {start + 1})"
        if not body:
            problems.append(f"{where}: empty")
            continue
        heading = re.match(r"^## שקף (\d+): \S", body[0])
        if not heading:
            problems.append(f"{where}: does not start with '## שקף N: <title>'")
        elif int(heading.group(1)) != k:
            problems.append(f"{where}: numbered {heading.group(1)}, so the slides are not numbered 1 to {len(chunks)}")
        if len(body) < 2 or not body[1].startswith("**המסר:**"):
            problems.append(f"{where}: the line after the heading is not '**המסר:**'")
        notes = [line for line in body if line.startswith("> **הערת דובר:**")]
        if len(notes) != 1:
            problems.append(f"{where}: {len(notes)} speaker-note lines instead of one")
        if not re.match(r"^<!-- מקור: .+ -->$", body[-1].strip()):
            problems.append(f"{where}: the last line is not '<!-- מקור: ... -->'")
    return problems


@pytest.mark.parametrize("name", hebrew_documents())
def test_hebrew_documents_keep_the_house_style(name):
    assert not style_problems(name), "\n".join(style_problems(name))


def test_the_house_style_check_catches_text_that_starts_in_english():
    """A guard that cannot be tripped is worthless."""
    found = style_problems("page.md", "# כותרת\n\nSRR היא סקירה.\n\n| שלב | PBS |\n|---|---|\n")
    assert any("block that does not start in Hebrew" in p for p in found)
    assert any("table cell" in p and "PBS" in p for p in found)


@pytest.mark.parametrize("name", decks())
def test_slide_decks_keep_their_format(name):
    assert not deck_problems(name), "\n".join(deck_problems(name))


@pytest.mark.parametrize("chapter", chapters())
def test_every_chapter_is_listed_everywhere(chapter):
    """A published chapter is in the book's contents, a ready meeting on the start page, a line in the lessons log
    and a row in the compass. Chapter 4 once stayed "soon" on the start page after it was published."""
    folder = chapter.split("/")[1]
    places = {
        "course/README.md": f"]({folder}/README.md)",
        "index.html": f'class="meeting ready" href="course/{folder}/index.html"',
        "docs/lessons_log.md": f"](../course/{folder}/README.md)",
        "docs/compass.md": f"](../course/{folder}/README.md)",
    }
    places.update({name: f"]({folder}/README.md" for name in appendices()})
    missing = [f"{name} (expected {text!r})" for name, text in places.items() if text not in read(name)]
    assert not missing, f"{chapter} is missing from:\n" + "\n".join(missing)


@pytest.mark.parametrize("name", appendices())
def test_every_appendix_is_linked_from_the_front_page(name):
    """An appendix (the glossary) that no page links to is invisible; the front page is the place for it."""
    assert f"]({name.split('/')[1]})" in read("course/README.md"), f"course/README.md does not link {name}"


def test_markdown_has_no_long_dashes_or_arrows():
    found = []
    for name in markdown_files():
        for number, line in enumerate(read(name).splitlines(), 1):
            for ch in sorted(set(line) & BANNED_CHARS):
                found.append(f"{name}:{number}: U+{ord(ch):04X} in: {line.strip()[:80]}")
    assert not found, "write a comma, a colon or words instead:\n" + "\n".join(found)


def test_every_weekday_matches_its_date():
    checked, wrong = 0, []
    for name in markdown_files():
        text = read(name)
        for m in DAY_FIRST.finditer(text):
            day = date(int(m[4]), MONTHS.index(m[3]) + 1, int(m[2]))
            checked += 1
            if day.weekday() != WEEKDAY_LETTERS[m[1]]:
                wrong.append(f"{name}: {m[0]}")
        for m in DATE_FIRST.finditer(text):
            day = date(int(m[3]), MONTHS.index(m[2]) + 1, int(m[1]))
            checked += 1
            if day.weekday() != WEEKDAY_NAMES[m[4]]:
                wrong.append(f"{name}: {m[0]}")
    assert checked, "no dates found: the patterns no longer match how the book writes dates"
    assert not wrong, "the weekday does not match the date:\n" + "\n".join(wrong)


def test_no_private_terms_anywhere():
    """Company names and the names heard in the recordings never reach a public file."""
    if not PRIVATE_TERMS.is_file():
        pytest.skip("course_raw/private_terms.json is only on the maintainer's computer")
    terms = json.loads(PRIVATE_TERMS.read_text(encoding="utf-8"))
    patterns = [re.compile(rf"\b{re.escape(t)}\b" if t.isascii() else re.escape(t)) for t in terms["text"]]
    patterns += [re.compile(rf"(?<![{HEB}])[והלבמשכ]?{re.escape(w)}(?![{HEB}])") for w in terms["words_with_prefix"]]
    patterns += [re.compile(rf"(?<![{HEB}]){re.escape(w)}(?![{HEB}])") for w in terms["words"]]
    found = []
    for name in text_files():
        for number, line in enumerate(read(name).splitlines(), 1):
            found += [f"{name}:{number}: {m.group(0)!r}" for rx in patterns for m in rx.finditer(line)]
    assert not found, "private terms in public files:\n" + "\n".join(found)


def test_the_rendered_pages_are_up_to_date():
    from sebkm import book

    assert book.check() == [], "run: python -m sebkm render course"
