# IEEE Robotics Conference Guidelines (ICRA / IROS style)

> VERIFY against the current call for papers before submission: limits and review mode change every year.

## Language
English.

## Length
- ICRA/IROS: typically **6 pages** in this format for the initial submission, with up to 2 extra pages at the final stage (check the CFP; recent ICRA editions count references inside the limit, others do not).
- Workshop papers: usually **4 pages + references** (venue-specific; may use the CoRL/RSS style instead).
- RA-L: 6 pages + 2 extra pages at a charge, journal option of IEEEtran.

## Review mode
ICRA/IROS are traditionally **single-blind**: author names are allowed. Keep "Anonymous Authors" until the user sets the target venue in STATUS.md; workshops vary.

## Format
- Two columns, 10pt, `IEEEtran` conference class, US letter.
- Citations are numeric `\cite{}` (IEEEtran.bst, `cite` package compresses ranges).
- Tables use `booktabs`; captions go above tables and below figures (IEEE convention).
- Figures: `\includegraphics[width=\linewidth]{figures/<file>}`; `figure*` with `\textwidth` only for full-width.
- Number all displayed equations; refer with `\cref{}`.
- A video attachment is common in robotics and is referenced as supplementary material.
