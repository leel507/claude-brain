# CORE (always read first)

## 1. Taboos
- Never touch the production database `orders.db` by hand. Use the migration script.
- Never print or commit anything from `.env` files.
- Nothing goes live without the owner's explicit yes (prices, public pages, emails to customers).

## 2. Keep reading small
- Read only the section you need: `grep -n "^## " file.md`, then `sed -n 'a,bp' file.md`.

## 3. Memory rule
- A decision about phase, location of a service or order of steps is written in the same session:
  its row in the phase table in `CURRENT.md` and the topic file, commit, tell the owner where it is written.
- A decision that exists only in a chat counts as not decided.
- Never store secrets.
