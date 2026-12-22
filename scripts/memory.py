#!/usr/bin/env python3
"""Lint for the shared memory. Standard library only, read-only. Exit 1 on errors.
Usage: python3 memory.py [lint] [memory-folder]   (default folder: parent of this script's folder)"""
import re, subprocess, sys
from datetime import date, datetime
from pathlib import Path

args = [a for a in sys.argv[1:] if a != "lint"]
W = Path(args[0]).expanduser().resolve() if args else Path(__file__).resolve().parent.parent
PHASE_MAX_DAYS, FILE_MAX_DAYS, START_MAX_CHARS, FILE_MAX_CHARS = 30, 90, 28000, 30000
START = ("CORE.md", "INDEX.md", "CURRENT.md")
SKIP = ("history", "archive")
LINK = re.compile(r"`([\w./-]+/[\w./-]+\.md)`")
OPEN, CLOSE = "<!-- PHASES:START -->", "<!-- PHASES:END -->"


def header(text):
    if not text.startswith("---\n"):
        return {}, text
    end = text.find("\n---\n", 4)
    if end < 0:
        return {}, text
    kv = {}
    for line in text[4:end].splitlines():
        if ":" in line:
            k, v = line.split(":", 1)
            kv[k.strip()] = v.strip()
    return kv, text[end + 5:]


def age(s):
    return (date.today() - datetime.strptime(s, "%Y-%m-%d").date()).days


def last_commit(rel):
    r = subprocess.run(["git", "-C", str(W), "log", "-1", "--format=%cs", "--", rel], capture_output=True, text=True)
    return r.stdout.strip()


def lint():
    errors, warnings = [], []
    for p in sorted(W.rglob("*.md")):
        rel = p.relative_to(W)
        if rel.parts[0].startswith((".", "_")) or rel.parts[0] in SKIP:
            continue
        kv, body = header(p.read_text(encoding="utf-8"))
        if rel.name not in ("CORE.md", "INDEX.md"):
            if not kv.get("summary") or not kv.get("updated"):
                warnings.append(f"{rel}: header summary/updated missing")
            else:
                try:
                    if age(kv["updated"]) > FILE_MAX_DAYS:
                        warnings.append(f"{rel}: updated {kv['updated']} is older than {FILE_MAX_DAYS} days")
                except ValueError:
                    errors.append(f"{rel}: updated is not a date (YYYY-MM-DD)")
        if len(body) > FILE_MAX_CHARS:
            warnings.append(f"{rel}: {len(body)} characters, condense or split")
        for m in LINK.finditer(body):
            if not (W / m.group(1)).exists():
                errors.append(f"{rel}: dead link {m.group(1)}")
    cur = W / "CURRENT.md"
    text = cur.read_text(encoding="utf-8") if cur.exists() else ""
    if OPEN not in text or CLOSE not in text:
        errors.append("CURRENT.md: phase table markers missing")
    else:
        block = text.split(OPEN, 1)[1].split(CLOSE, 1)[0]
        rows = [l for l in block.splitlines() if l.startswith("|")][2:]
        if not rows:
            errors.append("CURRENT.md: phase table is empty")
        for row in rows:
            c = [x.strip() for x in row.strip().strip("|").split("|")]
            if len(c) != 4:
                errors.append(f"phase row needs 4 columns: {row[:40]}")
                continue
            name, _phase, upd, file = c
            try:
                if age(upd) > PHASE_MAX_DAYS:
                    warnings.append(f"phase {name}: updated {upd} is older than {PHASE_MAX_DAYS} days")
            except ValueError:
                errors.append(f"phase {name}: '{upd}' is not a date")
                continue
            f = file.strip("`")
            if not (W / f).exists():
                errors.append(f"phase {name}: file missing {f}")
            else:
                g = last_commit(f)
                if g and g > upd:
                    warnings.append(f"phase {name}: {f} changed {g}, row says {upd}")
    n = sum(len((W / s).read_text(encoding="utf-8")) for s in START if (W / s).exists())
    if n > START_MAX_CHARS:
        errors.append(f"start files are {n} characters (limit {START_MAX_CHARS}), condense")
    return errors, warnings


if __name__ == "__main__":
    e, w = lint()
    for x in e:
        print("Error  ", x)
    for x in w:
        print("Warning", x)
    print(f"{len(e)} errors, {len(w)} warnings")
    sys.exit(1 if e else 0)
