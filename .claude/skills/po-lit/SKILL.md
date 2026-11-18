---
name: po-lit
description: Literature review stage — search and verify real papers for every outline cluster and citation hint, build lit/citation_map.json + references.bib, and write the Introduction and Related Work sections. Use for /po-lit, "собери литературу", "напиши related work", after outline.json exists.
argument-hint: "[slug]"
---

# /po-lit — stage 6 (PaperOrchestra HybridLiteratureAgent)

## A. Collect search tasks from `outline.json`
- 1 task: `intro_related_work_plan.introduction_strategy` → tag `intro`
- 1 task per `related_work_strategy.subsections[i]` → tag `related_work:<subsection_title>`
- 1–3 tasks: all `section_plan[*].subsections[*].citation_hints`, grouped by section → tags `method`,
  `experiments`, …
- `cutoff` = `research_cutoff` from STATUS.md (or none)

## B. Run scouts
For ≥ 3 tasks, launch one `lit-scout` subagent per task **in a single message** so they run in parallel.
Give each the project path, mission JSON, section_tag, cutoff and target (intro 10–20, each RW cluster
10–15, hints = one paper each). For tiny projects, run `tools/lit.py` inline instead.

When they return, read the `lit/scout_*.json` files. Report the `not_found` items and the
`limitation_evidence` notes to the user. If a limitation hypothesis was **not** supported, the
Intro/RW framing must change; say so.

## C. Select and build
1. Merge all records into `lit/selected.json` (drop the trailing summary objects). Remove off-topic ones.
   Keep the union of `sections` for duplicates. Aim for 30–60 total for a conference paper.
2. If a known canonical venue is missing (e.g. arXiv record for a NeurIPS paper), add
   `"venue_override": "Advances in Neural Information Processing Systems (NeurIPS)"`, but only when you
   are sure.
3. `python3 tools/lit.py build --selected projects/<slug>/lit/selected.json --out-dir projects/<slug>/lit [--cutoff C]`
4. `cp projects/<slug>/lit/references.bib projects/<slug>/paper/references.bib`
5. Check `lit/unresolved.json`: retry with corrected titles via `lookup`. Anything still unresolved is
   reported to the user and **not cited**.
6. Add a `"citation_candidates": [keys]` list to each `section_plan` subsection in `outline.json`
   (match hints/sections → keys). Section writing uses it.

## D. Write Introduction + Related Work in `paper/main.tex`
Edit only the text between the `%%%%%%%%% INTRODUCTION %%%%%%%%%` and `%%%%%%%%% RELATED WORK %%%%%%%%%`
markers. Everything else stays as is.
- Primary guide: `intro_related_work_plan`. Frame the contribution with `idea.md` and the actual
  results in `experimental_log.md`.
- Cite only keys in `lit/citation_map.json` (`python3 tools/lit.py show --map … --section intro`).
  Use each paper's **abstract from citation_map** for what you say about it, not memory.
- Cite a substantial share of the collected papers (≥ 60%) across the two sections.
  Intro: context, foundational works, problem statistics. RW: grouped comparisons
  ("Several methods \cite{A,B,C} …"), each paragraph ending with how our approach differs (the bridge).
- Timeline: papers after the cutoff are concurrent work, never baselines.
- No SOTA claims over a cited paper unless the log evaluates against it.
- Introduction ends with a contributions list that matches the claims in `experiment_plan.md` and
  is supported by the log. Hedge anything partially supported.
- Citation command style follows the template (`\cite` for CVPR; `\citet`/`\citep` for ICLR/arxiv natbib).

## E. Verify
`bash tools/compile.sh projects/<slug>/paper && python3 tools/check_tex.py projects/<slug>`, then fix
all `!!`. Update STATUS.md; next `/po-figures` (if not done) or `/po-write`.
