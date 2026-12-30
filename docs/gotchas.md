# Gotchas: traps we actually hit, numbered

Skills and the lessons log point at these numbers: add new ones at the end, never renumber. Only traps that really
happened go here. This file is in English, for the people and the AI who build the guide; the chat explains any of it
in Hebrew.

1. **Hebrew prints as `?` or as gibberish in the Windows PowerShell console.** The console's code page is not UTF-8,
   so Python's output, and PowerShell reading a file without a byte order mark, garble Hebrew while the files
   themselves are fine. Start the shell with
   `$OutputEncoding=[Console]::OutputEncoding=[Text.Encoding]::UTF8; $env:PYTHONIOENCODING='utf-8'`, read files with
   `Get-Content -Encoding UTF8` (Windows PowerShell 5.1 reads BOM-less files as ANSI), and always pass
   `encoding="utf-8"` in Python.
2. **Text pulled out of a Hebrew PDF comes out reversed or jumbled.** The slides' PDF text layer stores Hebrew in
   visual order, so extracted lines read backwards and lines that mix Hebrew and English scramble. Read the slides as
   rendered page images, and the lecturer's own words from the recording, never from the text layer.
3. **Readers took links into the GitHub tree for broken pages.** A start page link to `.../tree/main/course/01_intro`
   showed a 404 while the repo was private and, once it was public, GitHub's file browser instead of a page to read;
   GitHub Pages has no folder views either. Everything meant to be read is rendered to static HTML next to its
   Markdown (`python -m sebkm render course`), links end in `index.html`, and `--check` fails when a page is stale.
4. **A Hebrew paragraph that starts with an English word flips to left to right.** The reader's screen takes the
   direction of a block from its first strong letter, so "SRR היא סקירה" renders left to right and its punctuation
   jumps. Start every paragraph, list item and table cell in Hebrew ("סקירת SRR היא"); `tests/test_course.py`
   checks every Hebrew document.
5. **A line of text directly above `---` became a heading.** In Markdown a paragraph followed by `---` is a setext
   heading, not a paragraph and a rule. Leave a blank line before every `---`; the deck format and the house style
   test require it.
6. **A recording shared as a private Google Drive link cannot be downloaded.** The link opens a sign-in page, not
   the file. Ask for the file to be shared as "Anyone with the link", or sent as a mail attachment.
7. **Automatic captions turned an author's name into a random word, and the chapter cited the wrong book.** The
   Panopto captions of meeting 8 rendered "הספר המפורסם של פיו" (Pugh) as "טיול", and chapter 8 attributed the
   car-horn page to Pahl and Beitz as an editor's guess. A second transcript (local Whisper) had the name right.
   Captions are fine for what was said and when; for who said it, which book and which company, confirm the name in
   a second transcript or on the slides, and when it cannot be confirmed keep the lecturer's own words instead of
   guessing. The `course-book` skill says so under house style.
