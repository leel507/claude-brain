---
name: shared-memory
description: Set up and maintain a small shared memory ("brain") that several Claude Code sessions or machines read and write, so every session knows the current phase of every project. Use when sessions contradict each other, a decision made in one chat is unknown in another, or the user says "sessions don't share state", "set up a project memory", "phase table" or "session start hook".
---

# Shared memory for multiple Claude Code sessions

Markdown files in one git repo. A small start, details on demand. Needs Python 3 and git only.

## Layout
- `CORE.md`: rules that always apply (max 80 lines)
- `INDEX.md`: table "question → file"
- `CURRENT.md`: **phase table on top** (one row per project: phase, date, file), then open items
- topic folders with one file per subject, each starting with a header `summary:` and `updated:` (YYYY-MM-DD)
- `history/` for finished decisions, `_tools/` for the two scripts

## Setup (ask the user before every write outside the memory folder)
1. Copy `templates/` to a new folder, copy `scripts/` to `<folder>/_tools/`, run `git init` and make a first commit.
2. Fill the phase table with the user's real projects. Never invent phases or dates.
3. Add a SessionStart hook to the user's `settings.json`. Back the file up first and keep existing hooks:
   `python3 <folder>/_tools/session_start.py`. It prints the phase table and recent commits and never blocks a session.
4. In each project's `CLAUDE.md`, say where the memory lives: "read CORE.md and your project's row in CURRENT.md, then the topic file".
5. Run `python3 <folder>/_tools/memory.py lint`. Zero errors required.

## The rule that makes it work
A decision about phase, location of a service or order of steps is written **in the same session**: its table row and its topic file, commit, and tell the user "it is written in <file>". A decision that exists only in a chat counts as not decided.

## Maintenance
- Lint checks: header present, valid dates, links resolve, phase rows not older than 30 days, topic file not newer than its row, start files under a character limit (characters, not lines, so long lines cannot hide size).
- Move finished things to `history/`. Never duplicate a fact; link to it.
- Never store secrets. Never write down what the user has not decided.

## Honest limits
Sessions that are already running do not see a new hook until restart. Nothing forces a session to write to the memory; the rule and the lint warnings only make forgetting visible.
