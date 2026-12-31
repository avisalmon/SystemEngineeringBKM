"""The print edition of the course book: one PDF, black and white inside, a colour cover.

    python -m sebkm pdf course                  build course/book.pdf
    python -m sebkm pdf course --out some.pdf   build it somewhere else
    python -m sebkm pdf course --html-only      only write out/print/book.html and cover.html, for a browser
    python -m sebkm split course                cut course/book.pdf into the print shop's pair, the cover
                                                (out/print/book_cover.pdf) and the inside (book_inside.pdf)

How it is made. The sources and the renderer of the site (sebkm/book.py) produce one long HTML file: a
title page, a colophon, a table of contents, the front page of the book as a preface, every chapter and
every appendix, with the ids and the links of the pages rewritten so the whole book is one document.
Chromium (through Playwright) prints it with assets/print.css: A4, mirrored margins, the page number in
the footer. It prints the file more than once, because the table of contents needs the page numbers of
the previous pass, and because every part must start on an odd page: the browser does not do that for a
right-to-left book, so blank pages are added by hand where they are needed, until nothing moves.
PyMuPDF then turns the inside to grayscale, removes the page number from the pages a book leaves
unnumbered, adds the cover (printed separately, in colour, with the QR code of the site drawn by segno),
the bookmarks, the page labels and the metadata, and saves the file.

Playwright, PyMuPDF and segno are maintainer tools: they are not in requirements.txt, and the tests only
build the HTML.
"""

from __future__ import annotations

import datetime as dt
import posixpath
import re
from dataclasses import dataclass, field
from html import unescape
from pathlib import Path
from urllib.parse import unquote

from markdown_it.token import Token

from . import book as bk
from .book import Book, BookError, Doc, esc, plain, split_title

OUT_DIR = bk.ROOT / "out" / "print"
DEFAULT_PDF = "course/book.pdf"
COVER_PDF = "book_cover.pdf"  # the print shop's pair, written to OUT_DIR by split()
INSIDE_PDF = "book_inside.pdf"
PRINT_CSS = "assets/print.css"
STAMP = "SystemEngineeringBKM print edition"
EDITION = "חורף 2026-27"
LECTURER = 'ד"ר עמיהוד הרי'
EDITOR = "אבי סלמון"
SUBTITLE = f"הקורס של {LECTURER} בטכניון, כספר: פרק לכל מפגש, בקולו של המרצה"
ABOUT_BOOK = (f"{SUBTITLE}. הספר נכתב לאורך הקורס, ופרק חדש מתווסף אחרי כל מפגש. "
              "הגרסה המעודכנת, המצגות והתרשימים הצבעוניים באתר.")
# The lecturer, on the back cover. Every sentence has its sources in course/sources/README.md; a draft until
# the lecturer sends his own text (he said in December 2026 that it needs rewriting).
BIO = ('ד"ר עמיהוד הרי הוא בעל תואר ראשון בהנדסת תעשייה ותארים שני ושלישי בהבטחת איכות ואמינות, כולם מהטכניון. '
       "במשך שנים שימש מנחה, יועץ ומרצה לשיטות תכן הנדסי ואיכות: ניהל את תחום התכן ההנדסי ושיטות האיכות ברפאל, "
       "לימד תכן הנדסי בטכניון והיה פרופסור נלווה במרכז להנדסת מערכות והערכה (SEEC) של אוניברסיטת דרום אוסטרליה. "
       "יחד עם פרופ' ויס פיתח את שיטת ICDM, שיטה משולבת ומונחית לקוח לתכן הקונספט של מוצרים ומערכות חדשים, "
       "ועם פרופ' קאסר את תהליך QRD להגדרת דרישות איכות למערכות מורכבות. "
       "פרסם עשרות מאמרים על תכן הנדסי ושיטות איכות, בכנסים של INCOSE ושל ICED ובכתב העת Systems Engineering, "
       'ובהם השיטה "תכן קונספט לפי עלות". '
       'כיום הוא מלמד בטכניון את הקורס "תכן הנדסי מערכתי מתקדם 1", שממפגשיו נכתב הספר הזה.')
# The front cover is the morphological table of chapter 7, drawn for the running example of the book: the
# functions of the window-cleaning system, six alternatives each, and the path of one concept through them.
COVER_FUNCTIONS = ["להגיע אל החלון", "להיאחז בחזית", "להרטיב", "לקרצף", "לייבש בלי סימנים", "לנוע לחלון הבא",
                   "להתריע על תקלה"]  # fmt: skip
COVER_PATH = [2, 1, 3, 5, 0, 0, 4]  # the alternative the path takes for each function; alternative 0 is on the right
MONTHS = ["ינואר", "פברואר", "מרץ", "אפריל", "מאי", "יוני", "יולי", "אוגוסט", "ספטמבר", "אוקטובר", "נובמבר", "דצמבר"]
MARGINS = {"top": "18mm", "bottom": "22mm", "left": "16mm", "right": "16mm"}
FOOTER = (
    '<div style="width:100%;margin:0;text-align:center;font-family:\'Segoe UI\',Arial,sans-serif;'
    'font-size:9.5pt;color:#222"><span class="pageNumber"></span></div>'
)
INSTALL_HINT = (
    "the print edition needs Playwright, PyMuPDF and segno, which are maintainer tools (not in requirements.txt):\n"
    "    python -m pip install playwright pymupdf segno\n"
    "    python -m playwright install chromium"
)
MAX_PASSES = 5
FRONT_TOC = "תוכן העניינים"  # the section of the preface that lists the meetings, with links to the pages
FRONT_PLAN = "תוכנית המפגשים"  # its title in print, where the table of contents of the book comes first
PLAN_LINKS_COLUMN = 4  # the column of that table with the links, which paper has no use for
PAGE_REF = re.compile(r'<span class="pg" data-dest="([^"]*)"></span>')  # the marker page_ref() leaves after a link

# Mermaid in grayscale. The same settings as assets/book.js otherwise, so the diagrams keep their shape;
# then the flowcharts whose text would print too small are drawn again, tighter, and a long row of boxes
# that is still too small is drawn as a column: the page is narrow, which the screen never is.
DIAGRAM_SCRIPT = """
(function () {
  var root = document.documentElement;
  var nodes = Array.prototype.slice.call(document.querySelectorAll('pre.mermaid'));
  // The room a diagram has on the page, in CSS pixels: the text column less the frame of .diagram, and the
  // height .diagram svg may take. A wider or taller drawing is scaled down by the browser, text and all.
  var ROOM_W = 618, ROOM_H = 907;
  var FONT_PX = 16;     // the labels are drawn at 12pt...
  var LEGIBLE_PX = 12;  // ...and should not print below 9pt
  var SHAPE = { htmlLabels: true, useMaxWidth: true };
  var WIDE = { htmlLabels: true, useMaxWidth: true, wrappingWidth: 110, nodeSpacing: 22, rankSpacing: 28, padding: 6 };
  var TALL = { htmlLabels: true, useMaxWidth: true, wrappingWidth: 320, nodeSpacing: 26, rankSpacing: 22, padding: 6 };
  var ROW = /^(\\s*)(flowchart|graph)\\s+(LR|RL)\\b/m;
  var INNER_ROW = /^(\\s*)direction\\s+(LR|RL)\\b/mg;
  function settings(flowchart) {
    return {
      startOnLoad: false,
      securityLevel: 'strict',
      theme: 'base',
      suppressErrorRendering: true,
      fontFamily: getComputedStyle(document.body).fontFamily,
      themeVariables: {
        primaryColor: '#e6e6e6', primaryBorderColor: '#333333', primaryTextColor: '#111111',
        secondaryColor: '#d6d6d6', secondaryBorderColor: '#555555', tertiaryColor: '#f3f3f3',
        textColor: '#111111', lineColor: '#444444', clusterBkg: '#f4f4f4', clusterBorder: '#999999',
        edgeLabelBackground: '#ffffff', noteBkgColor: '#f4f4f4', noteBorderColor: '#666666',
        fontSize: FONT_PX + 'px',
        xyChart: { plotColorPalette: '#111111,#8a8a8a,#c4c4c4,#4d4d4d', backgroundColor: '#ffffff' },
        quadrant1Fill: '#f7f7f7', quadrant2Fill: '#e9e9e9', quadrant3Fill: '#f7f7f7', quadrant4Fill: '#e9e9e9',
        quadrantPointFill: '#222222', quadrantPointTextFill: '#111111', quadrantTitleFill: '#111111',
        quadrantXAxisTextFill: '#111111', quadrantYAxisTextFill: '#111111',
        quadrantInternalBorderStrokeFill: '#555555', quadrantExternalBorderStrokeFill: '#333333'
      },
      flowchart: flowchart,
      xyChart: { width: 700, height: 400, useMaxWidth: true, titleFontSize: 18,
        xAxis: { labelFontSize: 14, titleFontSize: 16 }, yAxis: { labelFontSize: 14, titleFontSize: 16 } },
      quadrantChart: { chartWidth: 620, chartHeight: 480, useMaxWidth: true, pointLabelFontSize: 14,
        pointRadius: 6, quadrantLabelFontSize: 16, xAxisLabelFontSize: 15, yAxisLabelFontSize: 15,
        titleFontSize: 20 }
    };
  }
  function box(pre) {
    var svg = pre.querySelector('svg');
    return svg && svg.viewBox && svg.viewBox.baseVal.width ? svg.viewBox.baseVal : null;
  }
  // How much of the drawing's size survives on paper: 1 when it fits, less when the browser shrinks it.
  function fit(pre) {
    var b = box(pre);
    return b ? Math.min(1, ROOM_W / b.width, ROOM_H / b.height) : 1;
  }
  function isFlowchart(pre) {
    var svg = pre.querySelector('svg');
    return !!svg && (svg.getAttribute('aria-roledescription') || '').indexOf('flowchart') === 0;
  }
  function draw(pres, flowchart) {
    window.mermaid.initialize(settings(flowchart));
    return window.mermaid.run({ nodes: pres, suppressErrors: true });
  }
  // Mermaid replaced the source with the drawing: put the source back, draw again with other settings, and
  // keep the drawing that fits the page better.
  function redraw(pre, flowchart, source) {
    var before = { html: pre.innerHTML, fit: fit(pre) };
    pre.textContent = source || pre.getAttribute('data-source');
    pre.removeAttribute('data-processed');
    return draw([pre], flowchart).then(function () {
      if (!box(pre) || fit(pre) <= before.fit) { pre.innerHTML = before.html; }
    });
  }
  function small(pre) { return isFlowchart(pre) && FONT_PX * fit(pre) < LEGIBLE_PX; }
  // What to try, in order, for a drawing whose text would print too small: tighter spacing, then the
  // rows of boxes turned into columns, the outer one first, then the ones inside subgraphs too.
  function attempts(pre) {
    var source = pre.getAttribute('data-source');
    var b = box(pre);
    var list = [[b.width > b.height ? WIDE : TALL, null]];
    if (source.search(ROW) >= 0) { list.push([TALL, source.replace(ROW, '$1$2 TB')]); }
    if (source.search(INNER_ROW) >= 0) {
      list.push([TALL, source.replace(ROW, '$1$2 TB').replace(INNER_ROW, '$1direction TB')]);
    }
    return list;
  }
  function tighten() {
    return nodes.filter(small).reduce(function (chain, pre) {
      return attempts(pre).reduce(function (step, attempt) {
        return step.then(function () { if (small(pre)) { return redraw(pre, attempt[0], attempt[1]); } });
      }, chain);
    }, Promise.resolve());
  }
  function finish() {
    var failed = 0;
    nodes.forEach(function (pre) {
      if (!pre.querySelector('svg')) { pre.classList.add('failed'); failed += 1; }
    });
    root.setAttribute('data-diagrams-failed', String(failed));
    root.setAttribute('data-diagrams', 'done');
  }
  if (!nodes.length || !window.mermaid) { finish(); return; }
  nodes.forEach(function (pre) { pre.setAttribute('data-source', pre.textContent); });
  var fonts = document.fonts && document.fonts.ready ? document.fonts.ready : Promise.resolve();
  fonts.then(function () {
    return draw(nodes, SHAPE);
  }).then(tighten).catch(function (error) {
    console.warn('SystemEngineeringBKM: a diagram could not be drawn.', error);
  }).then(finish, finish);
})();
"""


def _heading_close(self, tokens, idx, options, env):
    """A heading without the "#" anchor the site adds."""
    return self.renderToken(tokens, idx, options, env)


def hebrew_date(day: dt.date) -> str:
    return f"{day.day} ב{MONTHS[day.month - 1]} {day.year}"


def page_ref(dest: str) -> Token:
    """A marker after a link into the book; html() turns it into the page of the link's target, so a
    reader of the paper book can follow the reference too."""
    return Token("html_inline", "", 0, content=f'<span class="pg" data-dest="{esc(dest)}"></span>')


def morph_grid() -> tuple[str, str]:
    """The drawing of the front cover: a morphological table, with one path through it, in page millimetres.
    Returns the SVG that covers the page and the labels laid over it as HTML, the functions on the right of
    the table and the alternatives above it, since text is sharper in HTML than in an SVG."""
    x0, y0, cw, ch = 14, 122, 24.5, 17.5  # the top left corner of the table and the size of a cell, in mm
    cols, rows = 6, len(COVER_FUNCTIONS)
    svg = ['<svg class="bg" viewBox="0 0 210 297" xmlns="http://www.w3.org/2000/svg" aria-hidden="true">',
           '<g fill="none" stroke="#d8d2c6" stroke-width=".3">']
    for c in range(cols + 1):
        svg.append(f'<path d="M{x0 + c * cw} {y0} V{y0 + rows * ch}"/>')
    for r in range(rows + 1):
        svg.append(f'<path d="M{x0} {y0 + r * ch} H{x0 + cols * cw}"/>')
    svg.append("</g>")
    centers = []
    for r, c in enumerate(COVER_PATH):
        cx, cy = x0 + (cols - 1 - c) * cw + cw / 2, y0 + r * ch + ch / 2  # alternative 0 is on the right
        centers.append((cx, cy))
        svg.append(f'<rect x="{cx - cw / 2 + 1.4}" y="{cy - ch / 2 + 1.4}" width="{cw - 2.8}" height="{ch - 2.8}" '
                   'rx=".8" fill="#f26b21"/>')
    points = " ".join(f"{x},{y}" for x, y in centers)
    for stroke, width in (("#fff", 2.6), ("#1f1b16", 1)):  # the path, with a white edge where it crosses a cell
        svg.append(f'<polyline points="{points}" fill="none" stroke="{stroke}" stroke-width="{width}" '
                   'stroke-linejoin="round" stroke-linecap="round"/>')
    svg += [f'<circle cx="{x}" cy="{y}" r="1.7" fill="#1f1b16"/>' for x, y in centers]
    svg.append("</svg>")
    labels = [f'<div class="abs rowlab" style="right:12mm;top:{y0 + r * ch + ch / 2 - 3}mm">{esc(text)}</div>'
              for r, text in enumerate(COVER_FUNCTIONS)]
    labels += [f'<div class="abs collab" style="left:{x0 + (cols - 1 - c) * cw + cw / 2 - 10}mm;top:{y0 - 6.5}mm;'
               f'width:20mm">חלופה {c + 1}</div>' for c in range(cols)]
    return "".join(svg), "".join(labels)


def qr_code() -> str:
    """The address of the site as a QR code on the back cover, an SVG in a data URI drawn by segno. Without
    segno the cover is still assembled, for the tests and for a look in a browser, and says what is missing."""
    try:
        import segno
    except ImportError:
        return "<!-- the QR code of the site is missing: segno is not installed -->"
    uri = segno.make(bk.PAGES_URL, error="m").svg_data_uri(dark="#1f1b16", light=None, border=0)
    return f'<img class="qr" src="{esc(uri)}" alt="QR">'


@dataclass
class Part:
    """One part of the printed book: the preface, a chapter or an appendix."""

    pid: str  # the id of the part in the HTML; the ids of its headings are prefixed with it
    doc: Doc
    kicker: str  # "פרק 7", "מילון", or "" for the preface
    title: str
    label: str  # the line of the table of contents
    paras: list[Token]  # the paragraphs of the header blockquote
    body: list[Token]
    sections: list[tuple[str, str]] = field(default_factory=list)  # (id, title) of every level-2 heading


class PrintBook:
    """The book as one document, built from the same sources as the site."""

    def __init__(self, today: dt.date | None = None) -> None:
        self.book = Book()
        self.book.md.add_render_rule("heading_close", _heading_close)
        self.today = today or dt.date.today()
        self.parts = self.collect()
        self.by_out = {part.doc.out: part for part in self.parts}
        for part in self.parts:
            self.namespace(part)
        self.last_chapter = max(self.book.chapters) if self.book.chapters else 0

    def collect(self) -> list[Part]:
        book = self.book
        docs = [book.front, *(book.chapters[n] for n in sorted(book.chapters)), *book.appendices]
        parts = []
        for doc in docs:
            _, paras, start = book.split_head(doc)
            end, _ = book.split_footer(doc.tokens, start)  # the rights of every chapter: once, on the colophon
            kicker, title = split_title(doc.h1)
            if doc.kind == "front":
                pid, kicker, title = "front", "", "פתח דבר"
            elif doc.kind == "chapter":
                pid = f"c{doc.number:02d}"
            else:
                pid, kicker = Path(doc.src).stem, kicker or "נספח"
            label = f"{kicker}: {title}" if kicker else title
            body = doc.tokens[start:end]
            if doc.kind == "front":
                self.plan_section(body)
            parts.append(Part(pid, doc, kicker, title, label, paras, body))
        return parts

    @staticmethod
    def plan_section(body: list[Token]) -> None:
        """The preface's own table of contents, in print. The book's comes first, with page numbers, so the
        section stays as the plan of the meetings, without its column of links to the pages of the site."""
        for i, token in enumerate(body):
            if token.type == "heading_open" and token.tag == "h2" and plain(body[i + 1]).strip() == FRONT_TOC:
                break
        else:
            return
        body[i + 1].children = [Token("text", "", 0, content=FRONT_PLAN)]
        body[i + 1].content = FRONT_PLAN
        drop: list[int] = []
        column = 0
        for j in range(i + 2, len(body)):
            token = body[j]
            if token.type == "heading_open" and token.tag == "h2":
                break
            if token.type == "tr_open":
                column = 0
            elif token.type == "table_open":
                token.attrSet("class", "plan")
            elif token.type in ("th_open", "td_open"):
                column += 1
                if column == PLAN_LINKS_COLUMN:
                    close = token.type.replace("open", "close")
                    k = j
                    while body[k].type != close:
                        k += 1
                    drop.extend(range(j, k + 1))
        for j in reversed(drop):
            del body[j]

    def namespace(self, part: Part) -> None:
        """Prefix the heading ids with the part's id, and point every link at the right place in the book."""
        for i, token in enumerate(part.body):
            if token.type == "heading_open":
                hid = f"{part.pid}-{token.attrGet('id')}"
                token.attrSet("id", hid)
                if token.tag == "h2" and token.level == 0:
                    part.sections.append((hid, plain(part.body[i + 1]).strip()))
        for token in [*part.paras, *part.body]:
            children = token.children or []
            refs: list[tuple[int, str]] = []
            for j, child in enumerate(children):
                if child.type == "link_open":
                    self.relink(part, child)
                    href = str(child.attrGet("href") or "")
                    if href.startswith("#"):
                        close = next(k for k in range(j + 1, len(children)) if children[k].type == "link_close")
                        refs.append((close, href[1:]))
                elif child.type == "image":
                    child.attrSet("loading", "eager")
            for close, dest in reversed(refs):
                children.insert(close + 1, page_ref(dest))

    def relink(self, part: Part, link: Token) -> None:
        href = str(link.attrGet("href") or "")
        if re.match(r"(https?:|mailto:)", href):
            return
        path, _, frag = href.partition("#")
        if not path:
            link.attrSet("href", f"#{part.pid}-{frag}")
            return
        target = posixpath.normpath(posixpath.join(posixpath.dirname(part.doc.out), path))
        other = self.by_out.get(target)
        if other is not None:
            link.attrSet("href", f"#{other.pid}-{frag}" if frag else f"#{other.pid}")
            return
        # A page that is not in the printed book (a slide deck, the start page of the guide): on the site
        url = bk.PAGES_URL if target == "index.html" else bk.PAGES_URL + target
        link.attrSet("href", url + (f"#{frag}" if frag else ""))

    # The HTML of the body.

    def html(self, numbers: dict[str, int] | None = None, blanks: set[str] | frozenset[str] = frozenset()) -> str:
        """The body of the book. With no numbers (a preview) the cross references show no page; with the
        numbers of a pass they show the page of their target, or 000 before the first pass has given one."""
        here = "out/print/book.html"
        body = [self.title_page(), self.colophon(), self.toc(numbers or {})]
        for part in self.parts:
            if part.pid in blanks:
                body.append('<div class="blank"></div>')
            body.append(self.part_html(part))
        text = "\n".join([
            "<!DOCTYPE html>",
            f"<!-- {STAMP}, generated by python -m sebkm pdf course. Do not edit: edit the sources and build again. -->",
            '<html lang="he" dir="rtl">',
            "<head>",
            '<meta charset="utf-8">',
            f"<title>{esc(bk.COURSE)} · {esc(bk.BOOK)}</title>",
            f'<link rel="stylesheet" href="{esc(bk.rel_url(here, PRINT_CSS))}">',
            f'<script src="{esc(bk.rel_url(here, bk.MERMAID_JS))}"></script>',
            "</head>",
            "<body>",
            *body,
            f"<script>{DIAGRAM_SCRIPT}</script>",
            "</body>",
            "</html>",
            "",
        ])
        missing: set[str] = set()

        def page_of(match: re.Match) -> str:
            if numbers is None:
                return ""
            dest = unescape(match.group(1))
            if dest not in numbers:
                missing.add(dest)
            return f'<span class="pg"> (עמ\' {numbers.get(dest) or "000"})</span>'

        text = PAGE_REF.sub(page_of, text)
        if numbers and missing:
            raise BookError(f"the PDF has no page for the links to: {', '.join(sorted(missing)[:5])}")
        return text

    def title_page(self) -> str:
        return "\n".join([
            '<section class="title-page">',
            f'<p class="eyebrow">{esc(bk.BOOK)}</p>',
            f"<h1>{esc(bk.COURSE)}</h1>",
            f'<p class="sub">{esc(SUBTITLE)}</p>',
            f'<p class="lecturer">{esc(LECTURER)}</p>',
            f'<p class="edition">{esc(EDITION)} · פרקים 1 עד {self.last_chapter}</p>',
            f'<p class="editor">נערך על ידי {esc(EDITOR)}</p>',
            f'<p class="foot">מהדורת הדפסה, {esc(MONTHS[self.today.month - 1])} {self.today.year}'
            f'<br><span dir="ltr">{esc(bk.PAGES_URL)}</span></p>',
            "</section>",
        ])

    def colophon(self) -> str:
        rights = [self.book.inline(p) for p in self.parts[0].paras if plain(p).strip().startswith("כל הזכויות")]
        return "\n".join([
            '<section class="colophon">',
            f"<p><strong>{esc(bk.COURSE)}</strong> · {esc(bk.BOOK)}, {esc(EDITION)}.</p>",
            f"<p>מהדורת הדפסה שנבנתה ב-{esc(hebrew_date(self.today))} מפרקים 1 עד {self.last_chapter}. "
            "הספר נכתב לאורך הקורס, ופרק חדש מתווסף אחרי כל מפגש; הגרסה המעודכנת, המצגות והתרשימים הצבעוניים באתר.</p>",
            *(f"<p>{text}</p>" for text in rights),
            f"<p>{esc(bk.AUTHOR_LINE)}.</p>",
            "<p>המהדורה המודפסת היא בשחור-לבן. במקום שבו הטקסט מזכיר צבע בתרשים, הכוונה לתרשים הצבעוני שבאתר.</p>",
            f'<p>האתר: <span dir="ltr">{esc(bk.PAGES_URL)}</span><br>המקור: <span dir="ltr">{esc(bk.REPO_URL)}</span></p>',
            "</section>",
        ])

    def toc(self, numbers: dict[str, int]) -> str:
        def entry(cls: str, dest: str, text: str) -> str:
            return (
                f'<li class="{cls}"><a href="#{esc(dest)}"><span class="t">{esc(text)}</span>'
                f'<span class="dots"></span><span class="n">{numbers.get(dest, 0)}</span></a>'
            )

        out = ['<nav class="toc" id="toc">', "<h1>תוכן העניינים</h1>", "<ol>"]
        for part in self.parts:
            out.append(entry("h1", part.pid, part.label))
            if part.sections:
                out.append("<ol>")
                out += [entry("h2", hid, text) + "</li>" for hid, text in part.sections]
                out.append("</ol>")
            out.append("</li>")
        out += ["</ol>", "</nav>"]
        return "\n".join(out)

    def part_html(self, part: Part) -> str:
        head = self.book.head_parts(part.paras)
        eyebrow = ([esc(part.kicker)] if part.kicker else []) + head["meta"]
        out = [f'<section class="part part-{part.doc.kind}" id="{part.pid}">', '<header class="opener">']
        if part.doc.kind == "chapter":
            out.append(f'<p class="num" aria-hidden="true">{part.doc.number}</p>')
        if eyebrow:
            out.append(f'<p class="eyebrow">{" · ".join(eyebrow)}</p>')
        out.append(f"<h1>{esc(part.title)}</h1>")
        if head["lead"]:
            out.append(f'<p class="lead">{head["lead"]}</p>')
        out += ["</header>", f'<article class="prose">\n{self.book.blocks(part.body)}</article>', "</section>"]
        return "\n".join(out)

    # The cover: three pages, the front, the blank inside of the front, and the back. The design, the
    # morphological table of chapter 7, is the one the lecturer chose of ten candidates; print.css draws it.

    def blurb(self) -> str:
        """The first paragraph of the preface, for the back cover."""
        body = self.parts[0].body
        for i, token in enumerate(body):
            if token.type == "heading_open" and token.tag == "h2":
                return next((plain(t).strip() for t in body[i + 3:] if t.type == "inline"), "")
        return ""

    def cover_html(self) -> str:
        here = "out/print/cover.html"
        site = bk.PAGES_URL.replace("https://", "").rstrip("/")
        grid, labels = morph_grid()
        return "\n".join([
            "<!DOCTYPE html>",
            f"<!-- {STAMP}, the cover, generated by python -m sebkm pdf course. -->",
            '<html lang="he" dir="rtl">',
            "<head>",
            '<meta charset="utf-8">',
            f"<title>{esc(bk.COURSE)} · כריכה</title>",
            f'<link rel="stylesheet" href="{esc(bk.rel_url(here, PRINT_CSS))}">',
            "<style>@page { size: A4; margin: 0; }</style>",
            "</head>",
            "<body>",
            '<section class="cover front">',
            grid,
            labels,
            f'<p class="eyebrow">{esc(bk.BOOK)}</p>',
            f"<h1>{esc(bk.COURSE)}</h1>",
            f'<p class="sub">{esc(SUBTITLE)}</p>',
            f'<p class="lecturer">{esc(LECTURER)}</p>',
            f'<p class="editor">נערך על ידי {esc(EDITOR)}</p>',
            f'<div class="foot"><span>הטכניון · {esc(EDITION)} · פרקים 1 עד {self.last_chapter}</span>'
            f'<span dir="ltr">{esc(site)}</span></div>',
            "</section>",
            '<section class="cover inside"></section>',
            '<section class="cover back">',
            f'<p class="eyebrow">{esc(bk.COURSE)}</p>',
            f'<p class="blurb">{esc(self.blurb())}</p>',
            '<h3 class="h">על המרצה</h3>',
            f'<p class="bio">{esc(BIO)}</p>',
            '<h3 class="h low">על הספר</h3>',
            f'<p class="small">{esc(ABOUT_BOOK)}</p>',
            f'<p class="small">{esc(bk.AUTHOR_LINE)}.</p>',
            f'<div class="foot"><div class="site"><span>{esc(bk.GUIDE)}</span><span dir="ltr">{esc(site)}</span></div>'
            f"{qr_code()}</div>",
            "</section>",
            f"<script>{DIAGRAM_SCRIPT}</script>",
            "</body>",
            "</html>",
            "",
        ])

    # Pagination.

    def paginate(self, starts: dict[str, int], blanks: set[str]) -> tuple[set[str], dict[str, int]]:
        """From the pages of one pass: which parts need a blank page before them to start on an odd page,
        and the page of every destination (the table of contents, the cross references) once those blanks
        are in place."""
        new_blanks, shifts, shift = set(blanks), {}, 0
        for part in self.parts:
            if part.pid not in starts:
                raise BookError(f"the PDF has no destination for {part.pid}")
            page = starts[part.pid] + shift
            if page % 2 == 0:
                if part.pid in new_blanks:
                    new_blanks.discard(part.pid)
                    shift -= 1
                else:
                    new_blanks.add(part.pid)
                    shift += 1
            shifts[part.pid] = shift
        numbers = {}
        for name, page in starts.items():
            pid = max((p for p in shifts if name == p or name.startswith(p + "-")), key=len, default=None)
            numbers[name] = page + (shifts[pid] if pid else 0)
        for part in self.parts:
            for hid, _ in part.sections:
                numbers.setdefault(hid, numbers[part.pid])
        return new_blanks, numbers

    def outline(self, numbers: dict[str, int], offset: int) -> list[list]:
        toc: list[list] = [[1, "תוכן העניינים", 3 + offset]]
        for part in self.parts:
            toc.append([1, part.label, numbers[part.pid] + offset])
            toc += [[2, text, numbers[hid] + offset] for hid, text in part.sections]
        return toc

    def stamp(self) -> str:
        """ASCII only, so it is readable in the raw bytes of the PDF (the tests check it is current)."""
        return f"{STAMP}; chapters 1-{self.last_chapter}; built {self.today.isoformat()}"


def stamp_prefix(last_chapter: int) -> str:
    return f"{STAMP}; chapters 1-{last_chapter};"


# Printing.

def _write(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8", newline="\n")


def _print(page, html_path: Path, pdf_path: Path, footer: bool) -> Path:
    page.goto(html_path.resolve().as_uri(), wait_until="load")
    page.wait_for_function("document.documentElement.getAttribute('data-diagrams') === 'done'", timeout=240_000)
    failed = page.evaluate("Number(document.documentElement.getAttribute('data-diagrams-failed') || 0)")
    if failed:
        raise BookError(f"{failed} diagram(s) could not be drawn; open {html_path} in a browser to see which")
    options = dict(path=str(pdf_path), prefer_css_page_size=True, print_background=True, outline=False,
                   tagged=False, margin=MARGINS)
    if footer:
        options.update(display_header_footer=True, header_template="<span></span>", footer_template=FOOTER)
    page.pdf(**options)
    return pdf_path


def _starts(pymupdf, pdf_path: Path) -> dict[str, int]:
    """Every named destination of the PDF and its page, counted from 1 (Chromium percent-encodes the names)."""
    with pymupdf.open(pdf_path) as doc:
        names = {unquote(name): info["page"] + 1 for name, info in doc.resolve_names().items()
                 if info.get("page", -1) >= 0}
        if not names:
            for page in doc:
                for link in page.get_links():
                    if link.get("kind") == pymupdf.LINK_NAMED and link.get("nameddest") and link.get("page", -1) >= 0:
                        names.setdefault(unquote(link["nameddest"]), link["page"] + 1)
        return names


def _assemble(pymupdf, pb: PrintBook, body_pdf: Path, cover_pdf: Path, blanks: set[str],
              numbers: dict[str, int], target: Path) -> tuple[int, int]:
    """The final file: the cover, the grayscale body, the bookmarks, the labels and the metadata.

    The body is changed in place rather than copied into a new document: copying would lose the named
    destinations, and with them the links of the table of contents."""
    final = pymupdf.open(body_pdf)
    cover = pymupdf.open(cover_pdf)
    if cover.page_count != 3:
        raise BookError(f"the cover should be 3 pages, not {cover.page_count}: the cover overflows")
    unnumbered = {0, 1} | {numbers[pid] - 2 for pid in blanks}  # the title page, the colophon, the blanks
    for index in sorted(unnumbered):
        page = final[index]
        strip = pymupdf.Rect(0, page.rect.height - 60, page.rect.width, page.rect.height)
        page.add_redact_annot(strip)
        page.apply_redactions(images=0, graphics=0)
    for page in final:
        page.recolor(components=1)
    body_pages = final.page_count
    width, height = final[0].rect.width, final[0].rect.height
    final.insert_pdf(cover, from_page=0, to_page=1, start_at=0)
    if body_pages % 2 == 0:  # so the back cover is the back of a sheet
        final.new_page(-1, width=width, height=height)
    final.insert_pdf(cover, from_page=2, to_page=2)
    final.set_toc(pb.outline(numbers, offset=2))
    final.set_page_labels([
        {"startpage": 0, "prefix": "Cover", "style": ""},
        {"startpage": 2, "style": "D", "firstpagenum": 1},
        {"startpage": 2 + body_pages, "prefix": "Back", "style": ""},
    ])
    when = "D:" + pb.today.strftime("%Y%m%d") + "120000"
    final.set_metadata({
        "title": f"{bk.COURSE}: {bk.BOOK}",
        "author": f"{LECTURER}; {EDITOR} (עורך)",
        "subject": SUBTITLE,
        "keywords": pb.stamp(),
        "creator": "SystemEngineeringBKM, python -m sebkm pdf course",
        "producer": "Chromium (Playwright) and PyMuPDF",
        "creationDate": when,
        "modDate": when,
    })
    target.parent.mkdir(parents=True, exist_ok=True)
    final.save(target, garbage=4, deflate=True)
    pages = final.page_count
    for doc in (final, cover):
        doc.close()
    return pages, target.stat().st_size


def build(out: str | None = None, html_only: bool = False) -> list[str]:
    """Build the print edition and report what was done, one line per step."""
    pb = PrintBook()
    html_path, cover_path = OUT_DIR / "book.html", OUT_DIR / "cover.html"
    if html_only:
        _write(cover_path, pb.cover_html())
        _write(html_path, pb.html())
        return [f"wrote {cover_path.relative_to(bk.ROOT).as_posix()}",
                f"wrote {html_path.relative_to(bk.ROOT).as_posix()} (no page numbers: open it in a browser)"]
    try:
        import pymupdf
        import segno  # noqa: F401  the QR code on the back cover; without it the cover would print without one
        from playwright.sync_api import Error as PlaywrightError
        from playwright.sync_api import sync_playwright
    except ImportError as err:
        raise BookError(f"{INSTALL_HINT}\n    ({err})") from err
    _write(cover_path, pb.cover_html())
    report = [f"wrote {cover_path.relative_to(bk.ROOT).as_posix()}"]
    target = (bk.ROOT / (out or DEFAULT_PDF)).resolve()
    numbers: dict[str, int] = {}
    blanks: set[str] = set()
    with sync_playwright() as playwright:
        try:
            browser = playwright.chromium.launch()
        except PlaywrightError as err:
            raise BookError(f"Chromium did not start: {err}\n{INSTALL_HINT}") from err
        try:
            page = browser.new_page()
            cover_pdf = _print(page, cover_path, OUT_DIR / "cover.pdf", footer=False)
            for attempt in range(1, MAX_PASSES + 1):
                _write(html_path, pb.html(numbers, blanks))
                body_pdf = _print(page, html_path, OUT_DIR / "body.pdf", footer=True)
                starts = _starts(pymupdf, body_pdf)
                new_blanks, new_numbers = pb.paginate(starts, blanks)
                report.append(f"pass {attempt}: {len(blanks)} blank pages, {len(starts)} destinations")
                if new_blanks == blanks and new_numbers == numbers:
                    break
                blanks, numbers = new_blanks, new_numbers
            else:
                raise BookError(f"the page numbers did not settle in {MAX_PASSES} passes")
        finally:
            browser.close()
    pages, size = _assemble(pymupdf, pb, body_pdf, cover_pdf, blanks, numbers, target)
    report.append(f"wrote {target.relative_to(bk.ROOT).as_posix() if target.is_relative_to(bk.ROOT) else target}: "
                  f"{pages} pages, {size / 1_000_000:.1f} MB")
    return report


def check(pdf: str = DEFAULT_PDF) -> list[str]:
    """Why the committed PDF is not current: missing, or built from fewer chapters than the book has."""
    path = bk.ROOT / pdf
    if not path.is_file():
        return [f"{pdf} is missing"]
    expected = stamp_prefix(max(Book().chapters))
    with path.open("rb") as handle:
        if expected.encode() not in handle.read():
            return [f"{pdf} was built from fewer chapters than the book has (expected {expected!r} in its metadata)"]
    return []


# The print shop's pair.

METADATA_KEYS = ("title", "author", "subject", "keywords", "creator", "producer", "creationDate", "modDate")


def split(pdf: str = DEFAULT_PDF, out_dir: str | Path | None = None) -> list[str]:
    """Cut the print edition into the two files a print shop asks for: the cover alone (the front and the back,
    in colour) and the inside alone (every numbered page, grayscale, with the links, the bookmarks and the page
    labels of the book, and a blank page at the end when the count is odd, so the last sheet is whole).

    The pages are told apart by their labels, which _assemble() set: "Cover" before the numbered pages,
    "Back" after them. The print edition itself is not changed, and the pair goes to out/print/, which git
    ignores: the book is published as one file, the pair is made when it goes to print."""
    try:
        import pymupdf
    except ImportError as err:
        raise BookError(f"{INSTALL_HINT}\n    ({err})") from err
    source = bk.ROOT / pdf
    if not source.is_file():
        raise BookError(f"{pdf} is missing; run: python -m sebkm pdf course")
    target_dir = Path(out_dir) if out_dir else OUT_DIR
    target_dir.mkdir(parents=True, exist_ok=True)
    report = []
    with pymupdf.open(source) as whole:
        inside = [i for i in range(whole.page_count) if whole[i].get_label().isdigit()]
        if not inside or inside[0] == 0 or inside[-1] == whole.page_count - 1:
            raise BookError(f"{pdf} has no cover around its numbered pages: was it built by python -m sebkm pdf course?")
        metadata = {key: whole.metadata.get(key, "") for key in METADATA_KEYS}
        toc, first, last = whole.get_toc(), inside[0], whole.page_count - 1
        width, height = whole[first].rect.width, whole[first].rect.height

        cover = pymupdf.open()
        cover.insert_pdf(whole, from_page=0, to_page=0)
        cover.insert_pdf(whole, from_page=last, to_page=last)
        cover.set_page_labels([{"startpage": 0, "prefix": "Front", "style": ""},
                               {"startpage": 1, "prefix": "Back", "style": ""}])
        cover.set_metadata({**metadata, "title": f"{metadata['title']}: הכריכה"})
        cover_path = target_dir / COVER_PDF
        cover.save(cover_path, garbage=4, deflate=True)
        report.append(f"wrote {_show(cover_path)}: {cover.page_count} pages, {cover_path.stat().st_size / 1_000_000:.1f} MB")
        cover.close()

        # The inside is cut from the whole in place, not copied into a new document: copying would lose the
        # named destinations, and with them every link of the table of contents and the cross references.
        whole.delete_pages([i for i in range(whole.page_count) if i not in inside])
        whole.set_toc([[level, title, page - first] for level, title, page in toc if page - first >= 1])
        if whole.page_count % 2:
            whole.new_page(-1, width=width, height=height)
        whole.set_page_labels([{"startpage": 0, "style": "D", "firstpagenum": 1}])
        whole.set_metadata({**metadata, "title": f"{metadata['title']}: הפנים"})
        inside_path = target_dir / INSIDE_PDF
        whole.save(inside_path, garbage=4, deflate=True)
        report.append(f"wrote {_show(inside_path)}: {whole.page_count} pages, "
                      f"{inside_path.stat().st_size / 1_000_000:.1f} MB")
    return report


def _show(path: Path) -> str:
    path = path.resolve()
    return path.relative_to(bk.ROOT).as_posix() if path.is_relative_to(bk.ROOT) else str(path)
