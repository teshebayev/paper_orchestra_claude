---
name: po-outline
description: Build outline.json (plotting plan, literature-search strategy for Intro/Related Work, section-by-section writing plan with citation hints) from idea.md, experimental_log.md and the venue template. Use for /po-outline, "сделай план статьи", once the experimental log exists.
argument-hint: "[slug]"
---

# /po-outline — stage 5 (PaperOrchestra OutlineAgent)

Inputs: `idea.md`, `experimental_log.md`, `paper/main.tex` (section skeleton), `guidelines.md`
(page limit → word budget), `experiment_plan.md` (planned figures). Output: `outline.json`, a single
valid JSON object with exactly three top-level keys. See `outline_example.json` next to this file for
the exact shape. Synthesise across all inputs for every directive; do not process them one at a time.

## Directive 1 — `plotting_plan` (array)
Pick the figures that most directly *prove* the hypothesis (the headline comparison, the key ablation,
a method overview diagram, qualitative examples if they exist).
- `figure_id`: semantic snake_case such as `fig_main_results_success_rate`, without the word "Figure".
- `plot_type`: exactly `"plot"` (from data) or `"diagram"` (conceptual).
- `data_source`: exactly `"idea.md"`, `"experimental_log.md"` or `"both"`.
- `objective`: for plots, name the chart type (grouped bar, line with ±std band, radar …) and the
  exact rows/columns of the log it uses.
- `aspect_ratio`: one of 1:1, 1:4, 2:3, 3:2, 3:4, 4:1, 4:3, 4:5, 5:4, 9:16, 16:9, 21:9.
- Add `"source": "user"` for figures the user already has (photos of the robot setup, rollouts).

## Directive 2 — `intro_related_work_plan`
Keep Introduction and Related Work at different tiers so their citations do not overlap.
- `introduction_strategy` (macro, 10–20 papers): `hook_hypothesis`, `problem_gap_hypothesis`
  (scoped strictly to the datasets/evaluations in the log; no over-generalisation), and
  `search_directions` with 3–5 queries: real-world impact of the gap, surveys, 3–5 foundational papers.
- `related_work_strategy` (micro, 30–50 papers): `overview` + 2–4 `subsections`, each with
  `subsection_title`, `methodology_cluster`, `sota_investigation_mission`, `limitation_hypothesis`,
  `limitation_search_queries` (narrow), `bridge_to_our_method`.
  Do not plan searches for "competitors to beat" that are not in the log. If `research_cutoff` is set
  in STATUS.md, no searches for papers after it.

## Directive 3 — `section_plan` (array)
Abstract, Method, Experiments, Conclusion (+ Appendix if needed). Intro/RW are covered by Directive 2.
- No orphan subsections: if X.1 exists, X.2 must exist.
- Bullets point at concrete sources: "Formalise the chunk-consistency loss (Eq. in idea.md §Method)",
  "Table: main results from log §Main results, rows A–D". Avoid vague bullets like "describe the model".
- `citation_hints`: **exhaustive**. Every dataset, benchmark, metric, baseline, optimiser, architecture,
  foundation model and framework mentioned in the idea/log gets a hint. Format: `"Author (Exact Title)"`
  only if you are certain; otherwise `"research paper or technical report introducing '<Name>'"`.
  Never guess authors.
- Maths only where `idea.md`/log support it; no decorative equations.
- Word budget: estimate words per section from the page limit (≈ 800–900 words/page two-column,
  ≈ 550/page single-column 11pt, minus figure/table space) and add `"target_words"` per section.

## After writing
- Validate: `python3 -c "import json;d=json.load(open('projects/<slug>/outline.json'));print(list(d))"`.
- Show the user a compact summary: figure list, RW clusters, section word budget. Ask if the
  storyline/contribution framing is right (this is the cheapest moment to change it).
- Update STATUS.md; next step `/po-lit`. `/po-figures` can run in parallel.
