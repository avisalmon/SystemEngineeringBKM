# Backlog

What is not built yet, and what is built but not proven yet. The mentor never pretends any of it works: until a tool
lands, the chat says so and works with what exists. Where everything stands today, on one page: the
[compass](compass.md).

## The mentor, slice by slice

The order agreed on 16 November 2026. Thin slices, each usable when it lands.

- [x] Slice 1, the scaffold: the five skills in Claude Code and GitHub Copilot, the journey, phases 0 and 1, phases
      2 and 3 in conversation, the update check, the health check, the tests and CI.
- [ ] Slice 2, the schemas for phases 2 and 3: the common fields, project, MEM, CAND, STK, INT, SRC, ASM, SCN, NEED,
      NGT, RR, REF, a minimal CHR, CHK, DEC, AIL.
- [ ] Slice 3, the engine (`python -m sebkm`): `new`, `add`, `check`, `lint`, `status`, `render`, and `forms` and
      `import` for the NGT voting forms.
- [ ] Slice 4, the skills: `se-needs` first, then `se-project`, `se-research`, and `se-interview` with a pasted or
      imported transcript.
- [ ] Slice 5, the example project `examples/window_cleaning/`, seeded from chapters 1 and 2, with CI running its
      check and render.
- [ ] Slice 6, a dry run from a fresh clone, in Claude Code and in GitHub Copilot, with Avi as the customer.
- [ ] Then lesson by lesson: phases 4 to 8 and their tools, after the meetings that teach them. Lesson 3 completes
      CHR and starts phase 4.
- [ ] Local Hebrew transcription, in the first slice after these six. Until then the user pastes a transcript.
- [ ] Word and Excel files, after the HTML views. The NGT forms are the exception: they come in slice 3, because
      team members outside the chat need them to vote.

## The course book

- [ ] Chapter 2, the second part of meeting 2: NGT and the market comparison, rewritten in the lecturer's voice
      when the recording arrives. It is a private Google Drive file (gotcha 6).
- [ ] Chapters 5 to 13 and their decks, one after each meeting. The [compass](compass.md) shows where each stands.
- [ ] The decks as PowerPoint files too, not only HTML.
- [ ] A pass over chapters 3 to 8 against the course guides, tool by tool: benchmark, PBS, CSR and DQM, abstraction
      and functional analysis, solution principles, merge cards, evaluation criteria, Pugh. The lecturer said on
      2026-12-30 that the guides are the most up-to-date description of each tool and speak to the team doing the
      exercise; the chapter follows the guide for procedure, formats and deliverables, and the recording adds the
      reasoning. The rule is in the `course-book` skill and in the book's preface; the audit is not done.
- [x] The cover of the print edition. Of ten candidate designs (December 2026) the lecturer prefers the one built
      on the morphological table; ported as it is into `sebkm/printing.py` and `assets/print.css` on 2026-12-31
      (fonts vendored in `assets/vendor/fonts/`, the QR code of the site by segno), and `course/book.pdf` rebuilt.
      Still open, in the questions below: the improvements he wants, and his own back-cover text; the biography
      on the back is a draft from his papers, each sentence sourced in `course/sources/README.md`.
- [ ] The lecturer's edit of the whole book at the end of the course, the decks first (he says they need a lot of
      editing). For that: an editable Word copy of the book built from the same Markdown, and a walkthrough. Until
      then his corrections, emphases and sources arrive by mail and go into the chapters with their source named.

## The exercise review

What the lecturer's written feedback on exercise 2 (December 2026) taught about reviewing a team's work; the
lessons themselves are in chapters 2 to 5 and in spec section 6. Until `se-review` lands, the chat follows them by
hand.

- [ ] Read every file the team handed in: the Word report as well as the workbook. The report held the scenarios and
      the house; a review of the workbook alone missed both.
- [ ] Locate every finding: page or sheet, section, item number. A finding the team cannot find is not a finding.
- [ ] Write like the lecturer: one or two sentences per finding, the fix in a line, the praise once in a closing
      paragraph, not a paragraph of praise per section.
- [ ] A scenario-set checklist in the review: routine, extreme synthetic nominal with the environmental extremes
      inside it, maintenance or failure with its full anatomy, accident, vandalism or misuse, training, upgrade; and
      the scenario rules: an adversary only initiates disruption, sensing, decision and actuation are separate
      states, an exception path stays inside its scenario, binding assumptions are written.
- [ ] A house check that runs by itself: the empty row, the empty column, the row that correlates with everything
      (the Pareto rule, about a quarter of each symbol), and the weights coloured by Pareto.
- [ ] Characteristic checks: a knowledge gap carries its Bonen level (1 adaptation and producibility, 2
      engineering, 3 existence proof only, 4 research) per subsystem, the system gap is the maximum component gap
      or one level above it, and the maximum allowed gap is written as a requirement at the system level and at the
      subsystem level with named exceptions; a detection probability comes with a false-alarm rate, a list metric
      carries its list and gets a step curve, at least six reference products.
- [ ] Specification checks: a table, one requirement per line, a rationale of scenario and need, trade-offs only for
      the important characteristics, the "other" characteristics with their value, a verification method next to
      every scenario-success requirement.
- [ ] Do not build "AI aids" that are only templates. The lecturer's aids described the format of a scenario and a
      house, and checked form; every substantive finding came from his own reading. The critic checks substance.

## Questions for Dr. Amihud Hari

- [x] The Bonen scale for the knowledge gap. Answered in writing on 2026-12-29, with Bonen's 1969 report and the
      RTA paper attached: four levels, adaptation (plus producibility in ICDM), engineering, existence proof only,
      research; the system gap is the maximum component gap or one level above it; the maximum allowed gap is a
      mandatory characteristic written as a requirement. Now in chapter 3, "פער הידע", with the sources.
- [ ] His file of scenario formats, which his feedback on exercise 2 says the AI needs before it can analyse
      scenarios.
- [ ] Which of exercise 2 items 8 to 13 belong to part 2ב and which to 2ג (2א is items 1 to 7).
- [ ] The NGT standard deviation: his slides show the population value, the course workbooks compute the sample
      one. The guide uses the population value; the ranks do not change.
- [ ] The card checklist (slide 12) that exercise 3 items 7 and 10 refer to.
- [x] Where the lesson recordings will come from. Answered by practice: every meeting is recorded in Zoom and
      published the next day on the course Moodle (Panopto), with the lecturer's notice to the class; the Panopto
      captions give a timed transcript. Meeting 5 (1.12.2026) was a frontal workshop with no recording.
- [x] Whether he wants to review each chapter and deck before it is published. Answered in practice on 2026-12-30,
      when he read the book for the first time: the text keeps changing after every meeting, and he said that what
      he says in class needs heavy editing and that the decks need a lot of it. Avi proposed that his full edit
      wait for the end of the course, on an editable copy, with corrections, emphases and sources by mail until
      then; the book's preface ("איך הספר נכתב") now says so, and every unedited chapter is a draft.
- [ ] Which improvements he wants on the cover built on the morphological table, the one he prefers.
- [ ] His own text for the back cover: the course in a paragraph, and his biography in his words. He said on
      2026-12-30 that the draft needs more than a little improvement.

## Proving it on real computers

- [ ] Walk the newcomer's road end to end on a clean Windows computer (no Python, no Git): record every snag.
- [ ] Test the GitHub Copilot path (Agent mode) end to end, not only Claude Code.
- [ ] Cursor: phases 0 and 1 once.
- [ ] macOS and Linux: someone runs phases 0 and 1 and reports.

## Later (spec section 20)

- [ ] Parametric CAD (for example CadQuery) generated from the 3D briefs.
- [ ] SysML v2 textual export; ReqIF export for DOORS.
- [ ] ICDM stage 10, project kick-off: SEMP, WBS, schedule.
- [ ] A live demo of the example's dashboard on the start page.
- [ ] Documents in English on request.
