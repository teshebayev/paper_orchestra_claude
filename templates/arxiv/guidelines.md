# Generic Preprint Guidelines (arXiv / workshop / journal draft)

## Language
English.

## Length
No hard limit. Target 8-10 pages of main text (excluding references and appendix) unless the user specifies a venue limit in STATUS.md.

## Anonymity
Anonymous by default ("Anonymous Authors"). The user fills in real authors only for the camera-ready / arXiv version.

## Format
- Single column, 11pt, 1in margins.
- Number all sections and displayed equations (`equation` environment with `\label`).
- Tables use `booktabs` (`\toprule`, `\midrule`, `\bottomrule`); no vertical rules.
- Figures: `\includegraphics[width=\linewidth]{figures/<file>}`; vector PDF preferred for plots.
- Refer with `\cref{}` (cleveref is loaded with `capitalize`).
- Citations: `\citet{}` for textual, `\citep{}` for parenthetical (natbib).
- Appendix goes after the references, on a new page (`\clearpage\appendix`).
