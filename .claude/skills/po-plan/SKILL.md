---
name: po-plan
description: Turn the chosen idea.md into a concrete experiment plan (claims → experiments, baselines, datasets, metrics, ablations, seeds, compute budget, kill criteria) plus an experimental_log.md skeleton. Use for /po-plan, "спланируй эксперименты", after an idea is chosen.
argument-hint: "[slug]"
---

# /po-plan — stage 2: idea.md → experiment_plan.md

If the `research-writing-workflow` skill is available, follow its claims→evidence discipline here.

## Write `experiment_plan.md`
1. **Claims table.** Each intended contribution becomes a claim, and each claim gets the experiment(s) that
   would support it and the result that would *refute* it.
   | # | claim (as it would appear in the abstract) | experiment | support if … | refute if … |
2. **Setup.** Datasets/benchmarks/tasks (with the canonical citation to find later), train/eval splits,
   metrics (with exact definitions), number of seeds (≥ 3 where noise matters; report mean ± std),
   evaluation protocol (episodes per eval, checkpoint selection rule, decided *before* seeing results).
3. **Baselines.** Each with a reason (strongest fair comparison, ablated variant, simple heuristic) and
   where its code/numbers come from. Do not re-tune ours more than baselines.
4. **Ablations.** One per design choice in `idea.md`.
5. **Compute budget.** Runs × GPU-hours on the user's hardware. Order the work so that the
   minimal experiment that can kill the idea runs **first** (go/no-go checkpoint).
6. **Figures planned.** What each figure/table will show (this feeds `outline.json` later).
7. **Risks & fallbacks.** If the main claim fails, what smaller paper still exists (analysis /
   negative result / benchmark).

## Write `experimental_log.md` skeleton
Tables with the exact rows/columns the plan needs and empty cells (`—`), plus a header:
```
# Experimental Log (ground truth)
Every number below must carry its source: `results/<file>` (+ column / step).
## Setup (hardware, software versions, hyper-parameters)
## Main results
## Ablations
## Efficiency (params, latency, GPU-hours)
## Qualitative observations
```

## Then
- Ask the user to confirm or edit the plan (AskUserQuestion only if there is a real fork, e.g.
  benchmark A vs B). Log decisions in STATUS.md.
- Offer to help implement the experiments in the user's code repo (outside this folder). Tell them
  to drop raw outputs into `projects/<slug>/results/` (csv/json/tensorboard exports/eval logs) and
  then run `/po-log`.
