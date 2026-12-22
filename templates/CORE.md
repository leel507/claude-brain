# CORE (always read first, max 80 lines)

## 1. Taboos
- (irreversible or dangerous things, one line each)

## 2. Keep reading small
- Read only the section you need: `grep -n "^## " file.md`, then `sed -n 'a,bp' file.md`.

## 3. Memory rule
- A decision about phase, location of a service or order of steps is written in the same session:
  update its row in the phase table in `CURRENT.md` and the topic file, commit, tell the user where it is written.
  A decision that exists only in a chat counts as not decided.
- Never store secrets. Never write down anything the user has not decided.
