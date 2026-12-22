#!/usr/bin/env python3
"""SessionStart hook for Claude Code: prints the phase table and recent memory commits as context.
Read-only, standard library only, never blocks a session (silent on any error).
Usage: python3 session_start.py [memory-folder]   (default: parent of this script's folder)"""
import json, subprocess, sys
from pathlib import Path

W = Path(sys.argv[1]).expanduser().resolve() if len(sys.argv) > 1 else Path(__file__).resolve().parent.parent
try:
    text = (W / "CURRENT.md").read_text(encoding="utf-8")
    table = text.split("<!-- PHASES:START -->", 1)[1].split("<!-- PHASES:END -->", 1)[0].strip()
    log = subprocess.run(["git", "-C", str(W), "log", "-8", "--format=%cs %s"], capture_output=True, text=True, timeout=10).stdout.strip()
    ctx = ("SHARED MEMORY, phase table:\n" + table + "\n\nRecent memory changes:\n" + log +
           "\n\nRule: a decision about phase, location of a service or order of steps goes into its table row and its topic file "
           "in this session, then commit and tell the user where it is written. Read the topic file of your project before working on it.")
    print(json.dumps({"hookSpecificOutput": {"hookEventName": "SessionStart", "additionalContext": ctx}}))
except Exception:
    pass
