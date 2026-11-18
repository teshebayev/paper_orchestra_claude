---
name: po-status
description: Show where the active Claude Orchestra paper project is — stage checklist, open questions, next step. Use for /po-status, "где мы", "что дальше", or when resuming work on a paper.
argument-hint: "[slug]"
---

# /po-status

1. Slug = argument or `cat projects/.active`. List the others with `ls projects/`.
2. Read `projects/<slug>/STATUS.md`. Check which artifacts actually exist (ls) and flag mismatches
   with the checklist.
3. If `paper/main.pdf` exists: report the page count from `bash tools/compile.sh … | tail -3`, the
   latest `reviews/review_v*.json` Overall score, and the count of open items in `reviews/todo_experiments.md`.
4. Reply in Russian, ≤ 10 lines: current stage, what is blocking, open questions for the user, and the
   recommended next command.
