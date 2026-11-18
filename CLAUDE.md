# Claude Orchestra — research-paper pipeline run by Claude Code

A Claude Code adaptation of [PaperOrchestra](../paper-orchestra) (Google, arXiv 2604.05018).
There, Python called Gemini/OpenAI for each agent. Here, **Claude Code itself is every agent**:
each stage is a skill in `.claude/skills/`, and two stages use subagents in `.claude/agents/`
(an independent reviewer and a literature scout). No LLM APIs and no API keys are used.
Literature comes from keyless OpenAlex/arXiv (plus Semantic Scholar if a key is set) and from WebSearch.

The original pipeline started from finished experiments. This one starts earlier: from a
**topic**. Claude proposes ideas, the user picks one, and together they plan experiments.
The user runs the experiments, and then Claude writes the paper.

## Talking to the user
- Talk to the user in Russian. Write paper text in English unless STATUS.md says otherwise.
- The user is the PI: Claude proposes, the user decides. At every decision point (which idea,
  which venue, whether to accept a refinement, whether a reviewer's request for a new experiment
  is worth running), give a recommendation and ask. Never decide silently.
- After every stage, update `STATUS.md` (tick the stage, log decisions) and say in 2–4 lines
  what was done and what comes next (`/po-<next>`).

## Stages (skills)
| # | skill | input → output |
|---|---|---|
| 0 | `/po-new <topic>` | topic → `projects/<slug>/`, `00_topic.md` |
| 1 | `/po-ideate` | topic + literature scan → `01_ideas.md` (3–5 ideas with novelty evidence) → the chosen one → `idea.md` |
| 2 | `/po-plan` | `idea.md` → `experiment_plan.md` (claims → experiments, baselines, metrics, compute) |
| 3 | — | the user runs experiments; raw outputs go to `results/` (Claude can help write the code in the user's repo) |
| 4 | `/po-log` | `results/` → `experimental_log.md` (**ground truth** for every number) |
| 5 | `/po-outline` | idea + log + template → `outline.json` |
| 6 | `/po-lit` | outline → verified `lit/citation_map.json`, `paper/references.bib`, Introduction + Related Work |
| 7 | `/po-figures` | outline plotting plan → `paper/figures/*.pdf` + `info.json` |
| 8 | `/po-write` | everything → remaining sections of `paper/main.tex` |
| 9 | `/po-review` | compiled PDF → independent `paper-reviewer` subagent → `reviews/review_vN.json` |
| 10 | `/po-refine` | review-driven revision loop with accept/revert → `reviews/worklog.json` |
| 11 | `/po-polish` | page limit, visual layout, prose pass → `final_paper.pdf` |

`/po-status` shows where the active project is. Stages may be re-run, and a user who already has
results can enter at stage 4 (then `/po-new` with an existing idea + logs).

## Project layout (`projects/<slug>/`)
```
STATUS.md              stage checklist, decisions, open questions   ← read this first
00_topic.md            the user's topic + constraints (compute, deadline, venue, existing code)
01_ideas.md            candidate ideas, closest prior work, scores
idea.md                chosen idea, dense (problem, hypothesis, method, contributions)
experiment_plan.md     claims ↔ experiments, baselines, metrics, ablations, budget
results/               raw experiment outputs from the user (csv/json/logs) — never edit
experimental_log.md    curated results; every number has a source path in results/
outline.json           PaperOrchestra outline schema (plotting_plan, intro_related_work_plan, section_plan)
guidelines.md          venue rules (page limit etc.), copied from the template
lit/searches/*.json    raw search dumps;  lit/selected.json  chosen papers
lit/citation_map.json  verified citation library (key → title, authors, year, venue, abstract)
paper/                 LaTeX: main.tex, references.bib, figures/ (+ figures/src/*.py, info.json)
reviews/               review_vN.json, worklog.json, todo_experiments.md
versions/              snapshots main_vN.tex before each refinement round
final_paper.pdf
```
The active project's slug is in `projects/.active`. Skills use it when no slug is given.

## Hard rules (these override anything else)
1. **Numbers.** Every number in the paper (metrics, deltas, params, GPU-hours, dataset sizes)
   must come from `experimental_log.md` or be directly computable from it. Never invent,
   round optimistically, or "fill in" a missing result. If a number is missing, write
   `\TODO{...}` and add it to STATUS.md's open questions.
2. **Citations.** Cite only keys present in `lit/citation_map.json`. A paper enters that file only
   through `tools/lit.py build`, which resolves it against a real index. Never type BibTeX by hand
   from memory. If a paper you know cannot be resolved, it goes to `unresolved.json` and gets
   reported to the user.
3. **Claims.** Do not claim to beat or reach SOTA over a cited work unless the log contains that
   comparison. Treat other recent works as concurrent or orthogonal. Scope claims to the datasets
   and settings that were actually evaluated.
4. **Reviewer requests for new experiments** are never "answered" in text. They go to
   `reviews/todo_experiments.md` for the user to decide on (unlike the original, we *can* run more
   experiments, so they are not silently dropped).
5. **Limitations** are stated honestly (the original prompt said "never state a limitation";
   we drop that).
6. **Anonymity** for double-blind venues: "Anonymous Authors", no identifying links or
   acknowledgements, third person for own prior work.
7. **Compile after every edit** to `main.tex`: `bash tools/compile.sh projects/<slug>/paper`,
   then `python3 tools/check_tex.py projects/<slug>`. Do not move on with LaTeX errors or
   `!!` findings. Every flagged NUMBER must be checked against the log.
8. **Novelty is a hypothesis.** The literature scan in `/po-ideate` is not exhaustive. Say so, and
   show the closest prior work you found rather than asserting "novel".

## Tools (`tools/`, no LLM inside)
- `python3 tools/lit.py search --query "..." [--since 2022] [--cutoff YYYY-MM] [--source openalex|arxiv|s2|all] --out lit/searches/<name>.json`
- `python3 tools/lit.py lookup --title "Exact Title" [--year Y]`: resolve one paper (exit 2 if not found)
- `python3 tools/lit.py build --selected lit/selected.json --out-dir lit [--append] [--cutoff YYYY-MM]`
  → `citation_map.json`, `references.bib`, `unresolved.json`; then copy `references.bib` into `paper/`.
  `selected.json` items are either records from `search` (trusted as-is, with an added `"sections"`
  list) or `{"title": ..., "sections": [...], "venue_override": "..."}` (resolved by lookup).
- `python3 tools/lit.py show --map lit/citation_map.json [--section related_work]`
- `bash tools/compile.sh <paper_dir> [--pages]`: pdflatex+bibtex, error/overfull/undefined summary,
  page count before References; `--pages` renders `build/pages/page-N.png` for visual inspection (Read them).
- `python3 tools/check_tex.py projects/<slug>`: cite/ref/figure/env checks + numbers-vs-log check.
- `tools/py <script.py>`: Python with matplotlib (falls back to the `lerobot` conda env).
- `tools/plot_style.py`: shared figure style (`setup`, `PALETTE`, `save`).
- `bash tools/new_project.sh <slug> [arxiv|cvpr2025|iclr2025|ieee-conf]`

Semantic Scholar without a key returns 429 often. OpenAlex is the primary source. For very fresh
work (last ~3 months), also use WebSearch and then `lit.py lookup` on the titles found.

## Templates
`templates/arxiv` (default, single column), `templates/cvpr2025`, `templates/iclr2025`, `templates/ieee-conf` (ICRA/IROS/RA-L). To add a
venue, create a folder with `template.tex` (keep the `%%%%%%%%% SECTION %%%%%%%%%` markers),
style files and a `guidelines.md` with the page limit.

## Related user skills
- `research-writing-workflow`: claims ↔ evidence mapping; use it in `/po-plan` and for coherence checks.
- `no-ai-slop`: prose pass in `/po-polish` (keeps the technical content and removes filler).
- `research-paper-writing`: section-level writing advice.
- `mdpi-revision`: when the target is an MDPI journal or a real referee report arrives.
