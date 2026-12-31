---
name: course-book
description: >
  (Maintainer) Write the next chapter of the course book and its slide deck from a meeting of Dr. Amihud Hari's
  course: the theory in the lecturer's voice, in Hebrew, with tables and Mermaid diagrams, a full worked example and
  "בפרויקט שלך"; then render the HTML pages, check the house style and update the table of contents and the start
  page. Needs the raw material, which exists only on the maintainer's computer.
  TRIGGER: "write the next chapter", "new chapter", "chapter from the recording", "deck for meeting 3",
  "פרק חדש", "תכתוב את הפרק", "מצגת למפגש", "סיכום המפגש".
---

# Course book: the next chapter

## Only in maintainer mode

The raw material (recordings, transcripts, the lecturer's slides, the exercise files) lives in the git-ignored
`course_raw/`, and the private steps (collecting it, transcribing it) are in `CLAUDE.local.md`. Without that file,
say in one line that the maintainer writes the book after each meeting, give the user the chapters that exist
([course/README.md](../../../course/README.md)), and offer `mentor` to learn from them.

## The chapter: `course/NN_<slug>/README.md`

Copy the skeleton of the latest chapter ([chapter 2](../../../course/02_needs/README.md)):
1. `# פרק N: <the meeting's subject>`, then the header blockquote: the meeting line
   (`> מפגש N, יום ג', D בחודש YYYY`), the rights line, the link to the book's page, "בפרק הזה: ..." in one
   sentence, and the link to the deck.
2. `## על מה דיברנו`: where the course stands, and what this meeting adds.
3. The theory, one `##` section per topic, **in the lecturer's voice** (first person, his examples, his stories),
   written as a book chapter, not a transcript: his tables become Markdown tables, his drawings become Mermaid.
4. `## טעויות נפוצות`: one bold lead per mistake, then why.
5. `## דוגמה מלאה: ניקוי חלונות בבניין רב-קומות`: the guide's running example carried one step further (an
   editor's addition, so say so).
6. `## בפרויקט שלך`: the phase of [docs/journey.md](../../../docs/journey.md) this meeting serves; a table of
   task, skill, and what to ask in the chat; `### תרגיל N` in short, with its dates.
7. `## לקריאה נוספת` (the sources on the slides, plus checked additions marked "תוספת עורך") and `## המצגת`.
8. A blank line, `---`, and the rights footer.

## The deck: `course/NN_<slug>/slides.md`

The format is the comment at the top of [course/01_intro/slides.md](../../../course/01_intro/slides.md): one `##`
heading per slide, "**המסר:**" first, short content, the speaker notes, and the source comment. New wording and
layout; never copy a slide image.

## House style (the tests enforce most of it)

* Hebrew first: every line, list item and table cell starts with a Hebrew word ("ב-VS Code", not "VS Code ב...").
  Write each paragraph on one line.
* No en or em dashes, no minus sign, no arrows: a comma, a colon or words instead. Mermaid labels in Hebrew only.
* A blank line before every `---`; no empty table cells; every weekday matches its date.
* Additions that are not the lecturer's are marked `> **הערת עורך:**`.
* No student names ("מישהו בכיתה שאל"), no company names; new names heard in the recording go to
  `course_raw/private_terms.json` first, so the test catches them.
* Check what the recording says against the slides; a word the transcript got wrong is fixed silently, a fact the
  lecturer got wrong gets an editor's note.
* A tool or a stage that has a course guide (the lecturer's `*_guide.pdf` on Moodle, archived in
  `course_raw/moodle/`: benchmark, PBS, CSR and DQM, abstraction and functional analysis, solution principles, merge
  cards, evaluation criteria, Pugh) follows the guide for the procedure, the formats, the checklists and the
  deliverables: the lecturer says the guides are the most up-to-date description and speak to the team doing the
  exercise. The recording adds the reasoning, the examples and the stories. Where they differ the guide wins,
  unless the lecturer said in class that something changed; then an editor's note says so. Name the guide in the
  chapter's header note and in "לקריאה נוספת".
* Names are where transcripts fail: automatic captions turn an author or a book title into a random word. Before
  the chapter attributes a source, a quote or a story to someone, confirm the name in a second transcript or on the
  slides; when it cannot be confirmed, say what the lecturer said ("הספר המפורסם") rather than guess
  ([gotcha 7](../../../docs/gotchas.md)).

## Render, check, link

1. `.\env\Scripts\python.exe -m sebkm render course`, then the same with `--check`. The HTML is committed next to
   its Markdown; never edit it by hand.
2. `.\env\Scripts\python.exe -m pytest -q tests\test_course.py`.
3. Update the table of contents in [course/README.md](../../../course/README.md) (the "לקריאה" column links the
   chapter and the deck), the meetings list and the latest-deck button in `index.html`, the meeting's row in
   [docs/compass.md](../../../docs/compass.md), and add a line to [docs/lessons_log.md](../../../docs/lessons_log.md).
   `test_every_chapter_is_listed_everywhere` fails when the chapter is missing from one of them.
4. Rebuild the print edition, `.\env\Scripts\python.exe -m sebkm pdf course`: one PDF, `course/book.pdf`, with a
   colour cover and a black-and-white body, committed next to the chapters. It needs Playwright with Chromium
   and PyMuPDF on this computer (`pip install playwright pymupdf`, then `playwright install chromium`); a test
   fails when the committed PDF was built from fewer chapters than the book has. Leaf through the new chapter's
   pages: a diagram that came out too small is redrawn tighter by the build, and one that is still unreadable
   needs a shorter layout in the Markdown. When the book goes to a print shop, `.\env\Scripts\python.exe -m sebkm
   split course` cuts that PDF into the pair they ask for, the cover alone (colour) and the inside alone
   (grayscale, an even number of pages), in `out/print/`, which git ignores: the published book stays one file.
5. Run the whole suite and publish the way `CLAUDE.local.md` says.
