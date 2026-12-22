#!/usr/bin/env python3
"""Read-cost benchmark: how much text must a fresh session read to answer N questions?
No model is run and no answer quality is measured; only characters are counted (tokens ~ characters / 4).

Usage: python3 bench.py <memory-folder> <questions.json> [--start CORE.md,INDEX.md,CURRENT.md]
questions.json: [{"question": "...", "kw": ["keyword", ...]}, ...]   (all keywords must appear in the text)

Strategies:
  all                    read every file
  search_all             vault without structure: open every file that matches
  search_best            vault without structure: open only the smallest matching file (optimistic)
  structure              start files once + only the section that holds the answer (ideal navigation, optimistic)
  structure_conservative start files once + the matching section for every question, even if the keywords are already in the start files
The session start hook does not reduce reading; 'in_hook' counts questions its output answers on its own."""
import json, re, subprocess, sys
from pathlib import Path

W = Path(sys.argv[1]).expanduser().resolve()
Q = json.load(open(sys.argv[2]))
START = ["CORE.md", "INDEX.md", "CURRENT.md"]
if "--start" in sys.argv:
    START = sys.argv[sys.argv.index("--start") + 1].split(",")
SKIP = ("archive", "history", ".git", "_tools")
HOOK = Path(__file__).resolve().parent.parent / "scripts" / "session_start.py"
data = {p.relative_to(W).as_posix(): p.read_text(encoding="utf-8") for p in sorted(W.rglob("*.md"))
        if not any(s in p.relative_to(W).parts for s in SKIP)}
start_txt = "".join(data[s] for s in START if s in data)
hook = subprocess.run([sys.executable, str(HOOK), str(W)], capture_output=True, text=True).stdout


def has(t, kw):
    return all(k.lower() in t.lower() for k in kw)


def section(t, kw):
    parts = [s for s in re.split(r"(?m)^(?=## )", t) if has(s, kw)]
    return min(parts, key=len) if parts else ""


res = {"chars_all": sum(map(len, data.values())), "chars_start": len(start_txt), "chars_hook": len(hook), "files": len(data)}
opened_all, opened_best, extra, extra_always = set(), set(), 0, 0
n = ans = in_start = in_hook = 0
for q in Q:
    hits = {f: t for f, t in data.items() if has(t, q["kw"])}
    best = min(hits, key=lambda f: len(hits[f])) if hits else None
    n += 1; ans += bool(hits); in_start += has(start_txt, q["kw"]); in_hook += has(hook, q["kw"])
    opened_all |= set(hits); opened_best |= ({best} if best else set())
    sec = section(data[best], q["kw"]) if best else ""
    extra_always += len(sec)
    extra += 0 if has(start_txt, q["kw"]) else len(sec)
res["totals"] = {"all": res["chars_all"], "search_all": sum(len(data[f]) for f in opened_all),
                 "search_best": sum(len(data[f]) for f in opened_best), "structure": res["chars_start"] + extra,
                 "structure_conservative": res["chars_start"] + extra_always,
                 "questions": n, "answerable": ans, "keywords_in_start": in_start, "answered_by_hook": in_hook}
print(json.dumps(res, ensure_ascii=False, indent=1))
