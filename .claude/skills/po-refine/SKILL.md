---
name: po-refine
description: Review-driven revision loop — revise paper/main.tex to address the latest review, recompile, re-review with a fresh reviewer, and accept or revert by PaperOrchestra's score rule, logging everything in reviews/worklog.json. Use for /po-refine, "улучши по ревью", "доработай статью".
argument-hint: "[slug] [max_rounds=3]"
---

# /po-refine — stage 10 (PaperOrchestra ContentRefinementAgent)

Precondition: the latest `reviews/review_vN.json` exists (otherwise run `/po-review` first).
`max_rounds` defaults to 3.

## Each round k = N+1 …
1. **Snapshot**: `cp paper/main.tex versions/main_v{N}.tex` (the version the review judged).
2. **Plan** from the review. Turn each Weakness and Question into an edit task:
   - unclear method → restructure that subsection; incremental novelty → sharpen the contrast in
     Intro/RW against the closest cited work; missing detail that *exists in the log* (training cost,
     latency, hyper-parameters) → insert it where a reader looks for it;
   - anything that needs **new experiments or data not in the log** → do not write around it; append it
     to `reviews/todo_experiments.md`;
   - keep the Strengths intact.
3. **Revise** `paper/main.tex` with targeted Edits. Do not regenerate the whole file. Every number
   must come from the log, and citations only from citation_map. Do not add defensive language or
   promises ("we will add"). Fix what the paper says, not the reviewer's mood.
4. **Compile + check**: `bash tools/compile.sh projects/<slug>/paper --pages && python3 tools/check_tex.py projects/<slug>`.
   Fix errors before reviewing.
5. **Fresh review** with a *new* `paper-reviewer` subagent (same isolation rules as `/po-review`),
   output to `reviews/review_v{k}.json`.
6. **Accept / revert**. Compare v{k} with the accepted version on the sub-axes (Originality, Quality,
   Clarity, Significance, Soundness, Presentation, Contribution):
   - Overall ↑ → **ACCEPT**, continue;
   - Overall ↓ → **REVERT** (`cp versions/main_v{N}.tex paper/main.tex`), stop;
   - Overall = and sum of drops > sum of gains → **REVERT**, stop;
   - Overall = and gains ≥ drops → **ACCEPT (neutral)**, continue.
7. **Log** in `reviews/worklog.json` → `"v{k}": {addressed_weaknesses, integrated_answers, actions_taken,
   deferred_to_user, scores_before, scores_after, deltas, outcome}`.

## After the loop
- Recompile the final accepted version.
- Report to the user: score trajectory, what changed, what was reverted, and the open
  `todo_experiments.md` items. A single reviewer is noisy, so a ±1 change in Overall is weak evidence. If the
  user is unsure, suggest `/po-review` with 3 reviewers on the final version.
- Update STATUS.md; next `/po-polish`.
