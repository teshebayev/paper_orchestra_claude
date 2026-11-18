---
name: po-figures
description: Generate the paper's figures from outline.json's plotting_plan — data plots as reproducible matplotlib scripts with a visual self-critique loop, conceptual diagrams as TikZ or user-provided — and write paper/figures/info.json. Use for /po-figures, "сделай графики", "нарисуй фигуры".
argument-hint: "[slug] [figure_id ...]"
---

# /po-figures — stage 7 (PaperOrchestra PlottingAgent, without an image API)

Inputs: `outline.json → plotting_plan`, `experimental_log.md`, `results/`, `idea.md`.
Outputs: `paper/figures/<figure_id>.pdf` (+ `.png` preview), `paper/figures/src/<figure_id>.py|.tex`,
and `paper/figures/info.json`.

## Plots (`plot_type: "plot"`)
1. Write `paper/figures/src/<figure_id>.py`:
   - read numbers from `results/` raw files (preferred) or from the aggregate script output, so the
     figure can be regenerated. Hard-code values only if they are copied from `experimental_log.md`,
     and then add a comment with the log section;
   - `from plot_style import setup, PALETTE, save` (see the header of `tools/plot_style.py` for the
     `sys.path` line); `setup(columns=1|2, aspect=h/w from aspect_ratio)`; "ours" = `PALETTE[0]`;
   - error bars/bands whenever the log has std; label axes with units; no title inside the figure
     (the caption does that); a legend that does not cover data.
2. Run `tools/py paper/figures/src/<figure_id>.py` (from the project dir).
3. **Critique loop (≤ 3 rounds).** Read the PNG and check:
   faithfulness (every bar/point equals the log; no invented series), readability at column width
   (fonts ≥ 7pt, no overlapping labels/ticks, legend placement), honesty (axis starts, no cherry-picked
   range), aesthetics (consistent colours across figures, minimal ink). Fix and re-run until it passes.

## Diagrams (`plot_type: "diagram"`)
There is no image-generation model here. Choose:
- **TikZ** (default for method overviews and pipelines): write `paper/figures/src/<figure_id>.tex` as a
  standalone (`\documentclass[tikz,border=2pt]{standalone}`), compile it with
  `pdflatex -interaction=nonstopmode -output-directory paper/figures paper/figures/src/<figure_id>.tex`,
  render a PNG with `pdftoppm -r 150 -png -singlefile paper/figures/<figure_id>.pdf paper/figures/<figure_id>`,
  Read it and critique (box alignment, arrow crossings, text overflow, the same terms as in Method).
- **User-made**: if the figure needs real photos or a polished illustration, write a precise brief
  (layout, components, labels, colour coding) to `paper/figures/src/<figure_id>_brief.md` and ask the user
  to provide `paper/figures/<figure_id>.pdf|png`. Until then the paper uses a `\fbox` placeholder with `\TODO`.

## `info.json`
List of `{ "figure_id", "file": "figures/<id>.pdf", "caption", "width": "column|full", "described_content" }`.
- `caption`: plain text, no "Figure N:" prefix and no Markdown. It says what is shown and the takeaway, and
  only claims what the image shows.
- `described_content`: 2–4 sentences on what is actually visible (exact trends and values). The writing
  stage uses it so the text describes the real figure.

Update STATUS.md. Next `/po-write` (or back to `/po-lit` if it has not run yet).
