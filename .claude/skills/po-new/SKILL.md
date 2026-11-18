---
name: po-new
description: Start a new research-paper project in Claude Orchestra from a topic (or from an existing idea/results). Use when the user gives a new research topic, says "новая тема", "начнём статью", or /po-new.
argument-hint: "<topic in free form> [template: arxiv|cvpr2025|iclr2025|ieee-conf]"
---

# /po-new — stage 0: topic → project

1. Choose a short kebab-case `slug` from the topic (≤ 4 words, English).
2. Template: use the one the user named. Otherwise `arxiv`, `cvpr2025`/`iclr2025` for CVPR/ICLR,
   `ieee-conf` for ICRA/IROS/RA-L (others → arxiv; add a template later).
3. Run `bash tools/new_project.sh <slug> <template>`.
4. Write `projects/<slug>/00_topic.md`:
   ```
   # Topic
   <user's words, verbatim>
   ## Constraints
   - compute:        (default assumption: 1× RTX 4090 24 GB; confirm)
   - time budget:    (weeks until deadline / desired submission)
   - target venue:   (and page limit)
   - existing assets: code repos, datasets, robots, prior results (paths)
   - must / must-not: anything the user insists on or wants to avoid
   ## Starting point
   - [ ] only a topic      - [ ] an idea already      - [ ] results already
   ```
   Fill in what the user said. For each unknown, ask **one** compact batch of questions (AskUserQuestion,
   ≤ 4 questions, recommended option first). Do not interrogate. Defaults are fine.
5. If the user already has an idea or results, copy/point to them (`idea.md`, `results/`), tick the
   matching stages in STATUS.md, and tell them which stage to jump to.
6. Report: project path, template, and next step (`/po-ideate`, or `/po-log` if results exist).
