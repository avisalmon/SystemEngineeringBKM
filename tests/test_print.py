"""The print edition (course/book.pdf): the one document the printer gets, built from the same sources as the site.

The browser that prints it (Playwright's Chromium) is not installed in CI, so these tests check the HTML the
pipeline assembles and the committed PDF, never a fresh print."""

import re
from pathlib import Path

import pytest

from sebkm import printing
from sebkm.book import Book

ROOT = Path(__file__).resolve().parent.parent


@pytest.fixture(scope="module")
def pb():
    return printing.PrintBook()


@pytest.fixture(scope="module")
def html(pb):
    """The body as the second pass prints it: every page number known (here: invented) and no gaps."""
    pages = {dest: n for n, dest in enumerate(re.findall(r'id="([^"]+)"', pb.html()), 1)}
    return pb.html(pages)


def test_every_chapter_and_appendix_is_a_part_in_order(pb):
    book = Book()
    assert [p.pid for p in pb.parts][: 1 + len(book.chapters)] == ["front", *(f"c{n:02d}" for n in sorted(book.chapters))]
    assert len(pb.parts) == 1 + len(book.chapters) + len(book.appendices)
    assert all(part.sections for part in pb.parts), "a part without level-2 headings has no lines in the contents"


def test_ids_are_unique_and_every_internal_link_has_a_target(html):
    ids = re.findall(r'id="([^"]+)"', html)
    assert len(ids) == len(set(ids)), [i for i in ids if ids.count(i) > 1][:5]
    targets = set(re.findall(r'href="#([^"]+)"', html))
    assert targets <= set(ids), sorted(targets - set(ids))[:10]


def test_links_between_pages_became_links_inside_the_book(html):
    """A link to another chapter's file must point into the book; a page the book has no copy of (a slide deck,
    the start page) must point at the site, never at a file next to the PDF."""
    relative = [h for h in re.findall(r'href="([^"]+)"', html) if not h.startswith(("#", "https://", "http://", "mailto:"))]
    assert relative == [h for h in relative if h.endswith(".css") or h.endswith(".js")], relative[:10]
    assert "slides.html" not in "".join(h for h in relative)
    assert re.search(r'href="https://avisalmon\.github\.io/SystemEngineeringBKM/course/[^"]*slides\.html"', html)


def test_the_contents_list_every_part_and_section(pb, html):
    toc = html.split('<nav class="toc"')[1].split("</nav>")[0]
    for part in pb.parts:
        assert f'href="#{part.pid}"' in toc, part.pid
        for hid, _ in part.sections:
            assert f'href="#{hid}"' in toc, hid


def test_cross_references_carry_the_page_of_their_target(pb):
    """The paper reader cannot click: every link into the book gets the page of its target after it, and the
    first pass, which knows no pages yet, reserves the room with three digits."""
    preview, first = pb.html(), pb.html({})
    assert 'class="pg"' not in preview
    assert first.count("(עמ' 000)") > 50
    pages = {dest: 100 + n for n, dest in enumerate(re.findall(r'id="([^"]+)"', preview))}
    second = pb.html(pages)
    assert f"(עמ' {pages['glossary']})" in second
    assert printing.PAGE_REF.search(second) is None, "a marker was left unfilled"
    with pytest.raises(printing.BookError, match="no page for the links"):
        pb.html({"glossary": 195})  # a pass that lost a destination: a broken link, never a silent 000


def test_the_preface_keeps_the_plan_of_the_meetings_without_the_links_column(html):
    front = html.split('id="front"')[1].split('<section class="part')[0]
    assert printing.FRONT_PLAN in front
    assert f">{printing.FRONT_TOC}<" not in front, "the book's own table of contents comes first; the preface keeps the plan"
    assert "המצגת</a>" not in front, "the links column is for the site"


def test_diagrams_are_drawn_from_their_source_and_can_be_redrawn(html):
    """Mermaid draws in the browser before printing; a diagram the page cannot read stays a readable code block."""
    assert html.count('class="mermaid"') >= 30
    assert "data-diagrams" in html and "mermaid.min.js" in html


def test_the_cover_names_the_course_the_lecturer_and_the_edition(pb):
    cover = pb.cover_html()
    for must in ("עמיהוד הרי", printing.EDITOR, printing.EDITION, "avisalmon.github.io/SystemEngineeringBKM"):
        assert must in cover, must
    assert cover.count('class="cover ') == 3, "the front, the inside of the front, and the back"


def test_the_cover_draws_the_morphological_table_and_the_back_tells_about_the_lecturer(pb):
    """The front: the table of the running example with one path through it, the labels laid over the drawing.
    The back: the lecturer's biography, whose sources are in course/sources/README.md."""
    cover = pb.cover_html()
    front, back = cover.split('class="cover inside"')
    assert front.count("<rect ") == len(printing.COVER_FUNCTIONS) == front.count('class="abs rowlab"')
    assert front.count('class="abs collab"') == 6 and "חלופה 6" in front
    for function in printing.COVER_FUNCTIONS:
        assert function in front
    assert "על המרצה" in back and printing.esc(printing.BIO) in back and "על הספר" in back
    sources = (ROOT / "course" / "sources" / "README.md").read_text(encoding="utf-8")
    assert "על המרצה" in sources and "https://doi.org/10.1002/sys.20065" in sources, "the sources of the biography"


def test_the_back_cover_carries_the_qr_code_of_the_site(pb):
    pytest.importorskip("segno")
    back = pb.cover_html().split('class="cover back"')[1]
    assert back.count('<img class="qr" src="data:image/svg+xml') == 1


def test_the_committed_pdf_is_current():
    assert printing.check() == [], "run: python -m sebkm pdf course"
    pdf = (ROOT / printing.DEFAULT_PDF).read_bytes()
    assert pdf.startswith(b"%PDF-")
    assert len(pdf) < 6_000_000, "the print edition grew: a transform in print.css, or an image that is not downscaled"


def test_the_print_shop_gets_the_cover_and_the_inside_apart(tmp_path):
    """split() cuts the committed PDF into the cover alone and the inside alone: the inside keeps the links, the
    bookmarks and the page numbers of the book, and ends on a whole sheet."""
    pymupdf = pytest.importorskip("pymupdf")
    assert len(printing.split(out_dir=tmp_path)) == 2
    with pymupdf.open(ROOT / printing.DEFAULT_PDF) as whole, pymupdf.open(tmp_path / printing.COVER_PDF) as cover, \
            pymupdf.open(tmp_path / printing.INSIDE_PDF) as inside:
        assert [cover[i].get_label() for i in range(cover.page_count)] == ["Front", "Back"]
        assert inside.page_count % 2 == 0, "the last sheet must be whole"
        assert whole.page_count - cover.page_count - inside.page_count in (0, 2), "only blank pages may go"
        assert inside[0].get_label() == "1" and inside[-1].get_label() == str(inside.page_count)
        toc = inside.get_toc()
        assert toc[0][2] == 3, "the table of contents is the third page of the inside"
        assert all(page % 2 == 1 for level, _, page in toc if level == 1), "every part starts on an odd page"
        assert len(inside[2].get_links()) == len(whole[4].get_links()) > 0, "the links of the contents survived the cut"
        assert inside.metadata["keywords"] == whole.metadata["keywords"]
