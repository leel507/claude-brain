#!/usr/bin/env python3
"""Draws two SVG bar charts from a results json. Usage: python3 charts.py <results.json> <output-folder>"""
import json, sys
from pathlib import Path

r = json.load(open(sys.argv[1])); O = Path(sys.argv[2]); O.mkdir(parents=True, exist_ok=True); g = r["totals"]
INK, SUB, GRID, SURF, BLUE, GRAY = "#191919", "#666666", "#e3e3e3", "#ffffff", "#257de0", "#9a9a9a"
FONT = 'font-family="-apple-system,Segoe UI,Helvetica,Arial,sans-serif"'


def tok(z):
    return z / 4000


def fmt(k):
    if k >= 10: return f"{k:.0f}k"
    if k >= 1: return f"{k:.1f}k"
    return f"{k * 1000:.0f}"


def bars(name, title, sub, rows, note):
    W, L, R, top, h, gap = 900, 270, 150, 96, 26, 22
    H = top + len(rows) * (h + gap) + 62; mx = max(z for _, z, _ in rows); pw = W - L - R
    desc = "; ".join(f"{a}: {fmt(tok(b))} tokens" for a, b, c in rows)
    s = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-label="{title}. {desc}">',
         f'<rect width="{W}" height="{H}" fill="{SURF}"/>',
         f'<text x="24" y="40" {FONT} font-size="20" font-weight="600" fill="{INK}">{title}</text>',
         f'<text x="24" y="64" {FONT} font-size="13" fill="{SUB}">{sub}</text>',
         f'<line x1="{L}" y1="{top - 12}" x2="{L}" y2="{H - 52}" stroke="{GRID}"/>']
    for i, (label, z, color) in enumerate(rows):
        y = top + i * (h + gap); w = max(3, pw * z / mx)
        s.append(f'<text x="{L - 12}" y="{y + h / 2 + 5}" text-anchor="end" {FONT} font-size="14" fill="{INK}">{label}</text>')
        s.append(f'<rect x="{L}" y="{y}" width="{w:.1f}" height="{h}" rx="4" fill="{color}"/>')
        s.append(f'<text x="{L + w + 10:.1f}" y="{y + h / 2 + 5}" {FONT} font-size="14" font-weight="600" fill="{INK}">{fmt(tok(z))} tokens</text>')
    s.append(f'<text x="24" y="{H - 24}" {FONT} font-size="12" fill="{SUB}">{note}</text></svg>')
    (O / name).write_text("\n".join(s), encoding="utf-8")


bars("read-cost.svg", "How much text must a fresh session read?",
     f"Total for {g['questions']} questions against a memory of {r['files']} files (lower is better)",
     [("Read everything", g["all"], GRAY), ("Search only, open all hits", g["search_all"], GRAY),
      ("Search only, open best hit", g["search_best"], GRAY), ("Structure, conservative", g["structure_conservative"], BLUE),
      ("Structure, optimistic", g["structure"], BLUE)],
     "Tokens ≈ characters ÷ 4. Counts text read, not answer quality. Ideal navigation assumed.")
bars("session-start.svg", "What a session receives at start", "Compared with the whole memory",
     [("Whole memory", r["chars_all"], GRAY), ("Start files (core, index, current)", r["chars_start"], BLUE),
      ("Session start hook (phase table)", r["chars_hook"], BLUE)],
     "Tokens ≈ characters ÷ 4. The hook delivers the state of every project in about 800 tokens.")
print("ok")
