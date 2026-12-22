# shared-memory

A Claude Code skill that gives several sessions, projects and machines **one current state**.

The problem: you decide something in one chat ("the image jobs move to a server in January"), and the next session knows nothing about it. This skill sets up a small git repo of markdown files that every session reads at start:

- a **phase table**: one row per project, with its phase, date and the file with the details
- a **SessionStart hook** that injects that table (about 800 tokens) into every new session
- a **lint** that flags dead links, stale rows and oversized files
- **one rule**: a decision is written into the memory in the same session, or it does not count

![How it works](docs/how-it-works.svg)

## Install
1. Copy `templates/` to a folder of your choice (for example `~/memory`), copy `scripts/` into `~/memory/_tools/`, then `git init` and commit.
2. Fill in your projects in the phase table of `CURRENT.md`.
3. Add the hook to `~/.claude/settings.json` (back the file up first):
   ```json
   {"hooks": {"SessionStart": [{"hooks": [{"type": "command", "command": "python3 ~/memory/_tools/session_start.py", "timeout": 8}]}]}}
   ```
4. Tell your projects' `CLAUDE.md` files where the memory lives.
5. `python3 ~/memory/_tools/memory.py lint` should report 0 errors.

Or just ask Claude Code: "use the shared-memory skill to set this up". See `SKILL.md`.

A complete fictional memory is in `examples/memory/` (copy it to a new folder and run `git init` before you try the lint or the hook there, they read git history).

## Benchmark: how much does a session have to read?
Measured on the author's own memory: 60 markdown files, about 95k tokens, 16 real questions.

![Read cost](benchmark/results/read-cost.svg)
![Session start](benchmark/results/session-start.svg)

| Strategy | Tokens read (sum of 16 questions) |
|---|---|
| Read everything | 95k |
| Search only, open every hit | 45k |
| Search only, open the best hit | 24k |
| Structure (start files + one section), conservative | 13k |
| Structure, optimistic | 7.7k |

Start files cost 6.6k tokens. The hook output costs 0.8k tokens and answered 3 of the 16 questions on its own.

### What this does and does not show
- It counts **characters read** (tokens ≈ characters ÷ 4). **No model was run and answer quality was not measured.**
- "Search only" stands for a vault without index or phase table. **It is not a test of Obsidian or any other tool.** This repo is plain markdown, so you can open it as an Obsidian vault.
- Navigation is assumed ideal. Real agents read more, with every strategy.
- One memory, one author, questions chosen by the author. In 4 of the 16 questions the keyword appears in the index but the answer is deeper; the conservative number accounts for that, the optimistic one does not.
- Structure only pays off once a memory has grown. On the 7-file example in `examples/` it is **not** cheaper: everything is 1.0k tokens, the best search hit 0.5k, structure 0.6k to 0.75k (`benchmark/results/example-memory.json`).
- The main benefit of the hook is **freshness** (every session sees the latest decisions). This benchmark does not measure that.

Run it on your own memory: `python3 benchmark/bench.py <memory> questions.json > results.json`, then `python3 benchmark/charts.py results.json <output-folder>`.

## Files
| Path | What |
|---|---|
| `SKILL.md` | the skill |
| `scripts/memory.py` | lint |
| `scripts/session_start.py` | SessionStart hook |
| `templates/` | empty `CORE.md`, `INDEX.md`, `CURRENT.md` |
| `examples/` | fictional memory and questions |
| `benchmark/` | read-cost benchmark, results, chart script |

## License
MIT, see `LICENSE`.
