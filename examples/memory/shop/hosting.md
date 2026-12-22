---
summary: Where the shop and its image jobs run, and the planned move of the image jobs.
updated: 2026-12-22
---
# Hosting and image jobs (fictional example)

## Today
- The shop runs on a small rented server. Product photos are resized and watermarked by a worker on the owner's laptop.

## Decision (owner, 2026-12-22)
- Image jobs move from the laptop to a small cloud server, in January. Until then the laptop keeps doing them.
- Not decided: provider (shortlist: two European hosts), what happens to the laptop worker afterwards, backup of finished images.
- Whoever changes anything here updates the row "Bakery shop: image jobs" in `CURRENT.md` in the same session.

## Details
- Worker polls the shop for jobs every 5 seconds and uploads results. It needs about 2 GB of RAM while resizing.
