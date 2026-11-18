---
name: po-write
description: Write the remaining sections of the paper (title, abstract, method, experiments with tables, conclusion, optional appendix) into paper/main.tex from outline.json, idea.md, experimental_log.md, citation_map and figures. Use for /po-write, "напиши статью", "допиши разделы", after /po-lit.
argument-hint: "[slug] [section names to (re)write]"
---

# /po-write — stage 8 (PaperOrchestra SectionWritingAgent)

Inputs: `outline.json` (master plan incl. `citation_candidates`, `target_words`), `idea.md`,
`experimental_log.md`, `lit/citation_map.json`, `paper/figures/info.json` + the figure PNGs (Read them),
`guidelines.md`, current `paper/main.tex` (Intro + RW already written).

## Rules
1. **Preserve** the preamble and the already-written sections. Fill only the empty/placeholder sections
   (or the ones the user named). Write a specific, informative title. Authors stay "Anonymous Authors"
   for double-blind venues.
2. **Tables** use `booktabs`, with numbers copied **exactly** from `experimental_log.md` (same precision,
   mean ± std where the log has it). Bold the best result per column only if the difference is not within
   noise. Otherwise say so. Use `\small`/`\resizebox{\linewidth}{!}{…}` to fit. Tables go before the
   Conclusion unless they belong in the Appendix.
3. **Figures**: use **all** entries in `info.json`, one float per figure (never merged), placed near the
   first reference, `\includegraphics[width=\linewidth]{figures/<file>}` (`figure*` + `\textwidth` only for
   `width: full` in two-column templates). Describe only what `described_content` and the PNG show.
   Captions have no "Figure N" prefix. Every figure/table gets a `\label` and a `\cref` in the text.
4. **Citations**: keys from `citation_candidates` / `citation_map.json` only. Describe cited works using
   their abstracts.
5. **Method**: notation is defined before use and consistent across sections. Write equations
   (`equation` + `\label`) only where `idea.md` supports them. Justify each design choice
   (ablation pointer).
6. **Experiments**: setup (datasets, metrics, baselines, implementation details incl. hardware and
   training cost from the log), main results, ablations ("what works, what doesn't, and why"), qualitative
   analysis, and **Limitations** (honest, specific, taken from the log's failures). Every claim points
   to a table/figure.
7. **Abstract**: problem → gap → method → key quantitative result (from the log) → implication.
   One paragraph.
8. **Style**: dense, objective, technical. Hit `target_words` ±15%. No filler adjectives ("novel",
   "meticulously", "comprehensive", "groundbreaking"). Match the template's indentation style.
9. Missing data → `\TODO{what is missing}`, and add it to STATUS.md open questions. Never fill it in.
10. Appendix (if any) after the bibliography: `\clearpage\appendix`.

## Verify (mandatory)
```
bash tools/compile.sh projects/<slug>/paper --pages
python3 tools/check_tex.py projects/<slug>
```
Fix every LaTeX error and `!!`. For every number flagged by check_tex, confirm it is in the log or is
a correct derivation (e.g. "+4.2 pts" = 87.3 − 83.1), and fix it otherwise. Glance at 2–3 page PNGs for
obvious layout breakage. Report page count vs limit. Update STATUS.md; next `/po-review`.
