---
name: improve-this-guide
description: >
  Turn what went wrong (or a better way found) into a lasting improvement of this BKM: a short post-mortem, a new or
  updated gotcha, skill, check or chapter fix, and a line in the lessons log. For users it records a suggestion; in
  maintainer mode it edits the guide, syncs the Copilot copies and runs the tests.
  TRIGGER: "that was wrong", "remember this", "add this to the guide", "this should be a lesson", "post-mortem",
  "update the skill", "תוסיף למדריך", "תזכור את זה", "זה צריך להיות לקח", "יש טעות בפרק", or after you solved a
  new problem.
---

# Improve this guide

Every user who hits a problem should be the last one to hit it.

## When you are helping a user (most sessions)

Do **not** edit the guide's files in their clone: the next update would clash with it (CLAUDE.md rule 4). Instead:
1. Write it in three lines, in Hebrew, in `my_projects/SUGGESTIONS.md`: what happened, why, what fixed it.
2. Tell the user the maintainer would love it as an issue at https://github.com/avisalmon/SystemEngineeringBKM/issues
   (ask before opening it for them; an issue is public, so no project details in it).

## In maintainer mode (CLAUDE.local.md exists and starts with its marker line)

1. **Post-mortem** in four lines: what happened; why the way we work let it happen; the rule or fix that prevents it;
   where it lives.
2. Land it where the next AI will read it at the right moment:
   * a trap: a numbered entry in [docs/gotchas.md](../../../docs/gotchas.md) (never renumber: skills point at
     numbers);
   * a behaviour: the skill that covers it, or `CLAUDE.md`;
   * a tool gap: `scripts/doctor.py` should detect anything diagnosed by hand, with a test;
   * a mistake in the book: fix the chapter's `README.md` or `slides.md` and render again (`course-book`).
3. Add a dated line to [docs/lessons_log.md](../../../docs/lessons_log.md): newest first, the heading `## YYYY-MM-DD`
   alone on its line, then `- **הלקח בקצרה.** מה קרה, ואיפה הוא נמצא עכשיו.` It is a Hebrew document: every line
   starts with a Hebrew word.
4. `.\env\Scripts\python.exe scripts\sync_skills.py` (mirrors the skills, regenerates `AGENTS.md` and
   `.github/copilot-instructions.md`, stamps "עודכן לאחרונה" on README.md and index.html from the newest log date).
5. `.\env\Scripts\python.exe -m pytest -q` passes; when behaviour changed, check it on the real thing too.
6. Publish it the way `CLAUDE.local.md` says. Users receive it at their next session through `check_updates.py`.
