---
name: po-ideate
description: Turn a research topic into 3–5 concrete, novelty-checked, feasible paper ideas, let the user pick one, and write idea.md. Use for /po-ideate, "предложи идеи", "что можно сделать по теме", or after /po-new.
argument-hint: "[slug] [extra steer, e.g. 'only offline RL']"
---

# /po-ideate — stage 1: topic → ideas → idea.md

Input: `00_topic.md` (and anything the user added). Output: `01_ideas.md`, then `idea.md`.
New compared to PaperOrchestra, which assumed the idea already existed.

## 1. Landscape scan (≈ 20–40 min of tool calls, keep it focused)
- Write 6–10 queries that cover: the core problem, the 2–3 dominant method families, recent
  benchmarks, and "limitation/failure" phrasing (e.g. "action chunking compounding error",
  "diffusion policy inference latency").
- Run each: `python3 tools/lit.py search --query "..." --since <now-3y> --limit 15 --out lit/searches/scan_<n>.json`.
  Add `--source arxiv` for the 2–3 freshest directions, plus 1–3 WebSearch calls for things from the
  last few months (then `lit.py lookup` the titles you want to keep).
- Read abstracts (from the JSON, not from memory). Build a short map in your head: clusters, what
  is solved, what people complain about, which benchmarks are standard, what is cheap to evaluate.

## 2. Generate, then prune
- Brainstorm 8–12 raw ideas. Good sources: a documented limitation × a technique from a neighbouring
  cluster; a missing ablation everyone assumes; a cheap evaluation nobody ran; transferring a trick to
  the user's existing assets (see `00_topic.md`).
- Kill ideas that are infeasible under the stated compute/time, or that need assets the user lacks.
- For each survivor (keep 3–5), run a **targeted novelty check**: 2–3 narrow queries for the exact
  combination, plus `lookup` of anything suspiciously close. Record the closest 1–3 papers.

## 3. Write `01_ideas.md`
Per idea:
```
## Idea K — <working title>
**One-liner:** …
**Problem / gap:** … (cite evidence: [title, year] from the scan)
**Hypothesis:** a falsifiable statement
**Method sketch:** 3–6 bullets, concrete enough to implement
**Minimal experiment:** dataset/benchmark, baselines, metric, what result would support or kill it
**Headline figure/table:** what the paper's key evidence would look like
**Closest prior work:** [title, year, venue] — how this differs (be honest about overlap)
**Feasibility:** compute (GPU-hours on 1×4090), data, engineering effort (S/M/L), weeks
**Risks:** top 2 ways it fails
**Scores (1–5):** novelty · feasibility · expected signal · paper-ability
```
End with a ranked recommendation (why #1). State that the novelty check covers indexed literature
only (OpenAlex/arXiv/WebSearch) and may miss very recent or non-indexed work.

## 4. Let the user choose
Use AskUserQuestion: the ideas as options (recommended first), with the one-liner + main risk as
description. The user may merge or modify ideas. Iterate if needed.

## 5. Write `idea.md` (dense format, like PaperOrchestra's `idea_dense.md`)
```
## Problem Statement
## Core Hypothesis
## Proposed Method
  (components, equations where already clear, design choices + why)
## Expected Contributions
  (3 bullets, each tied to a planned experiment)
## Key Related Work and Differences
## Scope and Non-goals
```
Use only what was agreed. Mark open design choices as `OPEN:`. Update STATUS.md (decision + why),
then suggest `/po-plan`.
