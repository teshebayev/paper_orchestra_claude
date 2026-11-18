---
name: po-polish
description: Final pass — enforce the venue page limit, inspect every rendered page for layout defects, fix tables/figures/typos, run a prose de-slop pass, re-verify numbers and citations, and produce final_paper.pdf. Use for /po-polish, "финальная вычитка", "подготовь к сабмиту".
argument-hint: "[slug]"
---

# /po-polish — stage 11 (PaperOrchestra format agent + prose pass)

1. `bash tools/compile.sh projects/<slug>/paper --pages`. Read **every** page PNG (60 dpi is enough
   for layout). For each figure and table, record OK or an issue+fix; then other issues by page.
2. **Layout fixes**
   - floats near or before their first reference, none after the Conclusion (except Appendix), and no
     pages that contain only a float in the middle of the paper;
   - figures `width=\linewidth`, never both width and height fixed; prefer single column;
   - overflowing tables: `\small`/`\footnotesize`, shorter headers, `tabularx`, `\resizebox`;
   - overfull hboxes > 5pt from the compile report; section headers stranded at the bottom of a column.
3. **Page limit** (`guidelines.md`: pages before the References heading). If over, condense in this order:
   filler adjectives → merge short paragraphs → move secondary material to the Appendix → tighten
   float spacing (carefully). Never cut core contributions, main results, Abstract or Conclusion.
4. **Prose pass**: if the `no-ai-slop` skill is available, apply it to Abstract, Introduction and
   Conclusion (and to any section that reads as generic). Keep technical content, numbers and citations
   unchanged.
5. **Consistency**: same term for the same concept everywhere; notation is consistent; the abstract's
   numbers equal the tables; the contribution list matches what Experiments shows; typos fixed;
   `cleveref` (not cleverref).
6. **Final gates (all must pass)**:
   - `compile.sh` with no errors and no undefined citations/references;
   - `python3 tools/check_tex.py projects/<slug> --strict`: no TODOs or placeholders, and every
     flagged number was hand-verified against the log (list them in the report);
   - anonymity: no names, affiliations, identifying URLs or acknowledgements (for double-blind venues).
7. `cp paper/main.pdf final_paper.pdf`. Report: page count vs limit, what was changed, remaining risks.
   Remind the user to add real authors for camera-ready/arXiv and to check the venue's current
   instructions (page limits change yearly).
