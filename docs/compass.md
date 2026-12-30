# Compass

Where the course, the book and the mentor stand, and what comes next, on one page. It changes with the work: the
change that publishes a chapter, lands a slice or moves a date updates this page too, and a test fails when a
published chapter is missing from it. The details are in the [backlog](backlog.md) and the [spec](spec.md).

**Last checked:** 30 December 2026.

## At a glance

- **The course:** 8 of 13 meetings held. Next: meeting 9 on 5 January 2027, where the teams present their
  concepts. Exercise 2 was handed in at meeting 7; all teams were asked to send their list of basic problems for
  feedback before going on. The lecturer's written feedback on exercise 2 is now part of chapters 2 to 5.
- **The book:** chapters 1 to 8 are published, each with its deck, a one-page summary at the end of every chapter,
  and a glossary of the book's terms. Chapter 5, the workshop, is written as a facilitator's guide, since the
  workshop itself was not recorded. Chapter 8 was written from the lecturer's merge-and-selection deck and the
  merge-card, Pugh and GMA guides before the recording of meeting 8 was published; it says so in an editor's note
  and will be checked against the recording. A print edition, [one PDF](../course/book.pdf) with a colour cover, a
  black-and-white body, page numbers in the contents and after every cross reference, is rebuilt after each
  chapter; `python -m sebkm split course` cuts it into the cover and the inside for a print shop. Chapter 9
  follows meeting 9.
- **The mentor:** slice 1 of 6, the scaffold, is done. Phases 0 and 1 work, phases 2 and 3 run in conversation, and
  phases 4 to 8 are being built. Next: slice 2, the schemas.

## The course and the book

Dates and topics come from the [course book](../course/README.md); the topics after meeting 6 may still change. The
phase is the step of the [journey](journey.md) that the meeting teaches.

| Meeting | Date | Topic | Phase | Book |
|---|---|---|---|---|
| 1 | 3.11.2026 | Introduction, the ICDM method, customer needs (part A) | 2 | [Chapter 1](../course/01_intro/README.md) and its deck: published |
| 2 | 10.11.2026 | Collecting and analysing customer needs (part B) | 3 | [Chapter 2](../course/02_needs/README.md) and its deck: published. The NGT and market comparison sections were rewritten in the lecturer's voice from the Zoom captions of the meeting's second half |
| 3 | 17.11.2026 | External constraints and the characteristics | 3, 4 | [Chapter 3](../course/03_characteristics/README.md) and its deck: published |
| 4 | 24.11.2026 | House of quality, decision table, performance spec | 4 | [Chapter 4](../course/04_house_and_spec/README.md) and its deck: published |
| 5 | 1.12.2026 | QFD workshop, SRR, customer satisfaction functions | 4 | [Chapter 5](../course/05_qfd_workshop/README.md) and its deck: published. The workshop was held without cameras, so the chapter is a guide to running it, reconstructed from the lecturer's briefing in meeting 4, his requirements deck, the QRD formats workbook, the 2007 paper and the teams' reports in meeting 6 |
| Break | 8.12.2026 | Hanukkah: no meeting | None | None |
| 6 | 15.12.2026 | Abstraction and functional analysis | 5 | [Chapter 6](../course/06_abstraction/README.md) and its deck: published. Written from the recordings of meetings 6 and 7, the lecturer's deck and the functional analysis guide |
| 7 | 22.12.2026 | Creativity and solution principles | 5 | [Chapter 7](../course/07_solution_principles/README.md) and its deck: published. Written from the recording of meeting 7, the lecturer's creativity and criteria deck, and the solution-principles and criteria guides; stage 5 (the criteria) is covered briefly, since the lecturer deferred it to meeting 8 |
| 8 | 29.12.2026 | Merging ideas into concepts, evaluating and selecting the main concepts (stages 6 and 7) | 6 | [Chapter 8](../course/08_concepts_and_selection/README.md) and its deck: published and revised against the recording of meeting 8 (what was said in class on stage 5, the three merge waves and corner 5,1, the card as the lecturer taught it, and the lessons from the first team's presentation). The Pugh method was deferred by the lecturer to meeting 9, so the Pugh sections still rest on the guide and will be completed from that recording |
| 9 | 5.1.2027 | Stages 6 and 7 continued: the teams present their concepts and evaluations (topic per the course plan, may change) | 6 | After the meeting |
| 10 | 12.1.2027 | Preliminary design and architecture of the main concepts (stage 8; topic per the course plan, may change) | 6 | After the meeting |
| 11 | 19.1.2027 | Preliminary design principles, final presentation guidelines | 7 | After the meeting |
| 12 | 26.1.2027 | Preliminary design: sizing, operations, production and support | 7 | After the meeting |
| 13 | 3.2.2027, planned | Wrap-up and the teams' final presentations | 8 | After the meeting |

The syllabus puts meeting 13 on 3.2.2027, a Wednesday, while the other meetings are on Tuesdays; the date will be
confirmed.

**Exercises.** Exercise 1, forming the teams and defining the needs, was set in meeting 1 and handed in at meeting 2.
Exercise 2, translating the customer needs into a performance spec, has three parts presented in meetings 3, 4 and 6,
and is handed in at meeting 7. Exercise 3, conceptual design and choosing and presenting the main concepts, has five
parts presented in meetings 7 to 11, a final presentation in meeting 13, and a final report due 17.2.2027.

## The mentor

Thin slices in the order of [spec section 22](spec.md#22-build-order), each usable when it lands.

| Slice | What it adds | State |
|---|---|---|
| 1 | The scaffold: five skills in Claude Code and GitHub Copilot, the journey, the update and health checks, the tests and CI | Done, 17.12.2026 |
| 2 | The JSON schemas for phases 2 and 3: the project, stakeholders, interviews, scenarios, needs, NGT votes, decisions and the AI log | Next |
| 3 | The engine, `python -m sebkm`: new, add, check, lint, status, render, and the NGT voting forms | Not started |
| 4 | The skills `se-needs`, `se-project`, `se-research` and `se-interview` | Not started |
| 5 | The worked example as a real project in `examples/window_cleaning/`, checked by CI | Not started. For now the folder is a map to the example at the end of chapters 1 to 4 and 6 to 8 |
| 6 | A dry run from a fresh clone, in both tools | Not started |
| Then | Phases 4 to 8, each after the meetings that teach it | Not started |

## Next

- **The book:** check chapter 8 against the recording of meeting 8 once it is published (the teams' presentations,
  the discussion of stage 5, anything the lecturer added beyond his deck); then chapter 9, after meeting 9 on
  5 January 2027, and the print edition rebuilt with it.
- **The mentor:** slice 2, the schemas.

## Waiting on

- **Dr. Amihud Hari's answers** to the [open questions](backlog.md#questions-for-dr-amihud-hari).

## Open decisions

- **Phase 4 in conversation, now?** Exercise 2, handed in at meeting 7, ends with phase 4 work: the characteristics,
  the house of quality and the spec. Chapters 3 and 4 now teach it, so the mentor could run phase 4 in conversation,
  the way it runs phases 2 and 3, before its tools exist. Today the [journey](journey.md) lists phase 4 as being
  built, so the mentor only explains it.
