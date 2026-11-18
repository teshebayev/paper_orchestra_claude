---
name: po-log
description: Ingest raw experiment outputs (csv/json/logs/eval dirs) into a curated experimental_log.md that becomes the single source of truth for every number in the paper. Use for /po-log, "вот результаты", "добавь результаты", when the user points to result files or folders.
argument-hint: "[slug] [paths to result files/dirs]"
---

# /po-log — stage 4: results/ → experimental_log.md

`experimental_log.md` is the **ground truth** for the whole paper (hard rule 1 in CLAUDE.md).

1. **Collect.** The user's files are either in `projects/<slug>/results/` or at paths they give (e.g.
   a repo's `results_offline/seeds/`). Do not modify their originals. If the files sit outside the
   project, record the absolute path; copy only small files (< 5 MB) into `results/`.
2. **Inspect** the structure first (ls, head, a few json keys). Ask if a metric name or run naming
   is ambiguous. Never guess which run is "ours".
3. **Aggregate with a script, not by eye.** Write `results/aggregate.py` (stdlib or `tools/py` for
   pandas/numpy). It reads the raw files and prints the tables in Markdown (mean ± std over seeds,
   n seeds, best-checkpoint rule from `experiment_plan.md`). Run it, then paste its output. Keep the
   script so the numbers are reproducible.
4. **Write `experimental_log.md`** following the skeleton from `/po-plan`:
   - every table cell is a number taken from the script output, with a `source:` line per table
     (script + input files);
   - keep the precision you will report in the paper (usually 1 decimal for %, 2–3 for losses);
   - write down failures and negative results too. They are needed for honest ablations and limitations;
   - add **qualitative observations** from the user (what they saw in rollouts/videos) as quotes,
     marked as the user's observations.
5. **Sanity checks.** Compare against the plan's support/refute criteria and tell the user plainly
   which claims are supported, which are not, and which lack data. If the main claim is not supported,
   stop and discuss (the fallback paper from the plan, or more experiments) before writing.
6. Update STATUS.md; next step `/po-outline`.

Re-running `/po-log` after new experiments is normal. Append new sections, never silently overwrite
old numbers (mark superseded ones).
