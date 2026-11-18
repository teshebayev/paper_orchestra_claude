---
name: po-review
description: Get an independent peer review of the current compiled paper from a fresh paper-reviewer subagent and save it as reviews/review_vN.json. Use for /po-review, "отрецензируй", "оцени статью", before /po-refine or before submission.
argument-hint: "[slug] [n_reviewers=1]"
---

# /po-review — stage 9 (AgentReview, as used by PaperOrchestra)

1. Compile with page images: `bash tools/compile.sh projects/<slug>/paper --pages`. Do not review a
   paper that fails to compile.
2. N = next free index in `reviews/review_v*.json` (start at 0).
3. Launch the `paper-reviewer` subagent. Its prompt contains only: the PDF path
   (`projects/<slug>/paper/main.pdf`), the page-image dir (`projects/<slug>/paper/build/pages`), the
   venue name from STATUS.md/guidelines.md, and the output path `projects/<slug>/reviews/review_vN.json`.
   **Never** pass it the idea, log, outline or your own opinion of the paper.
   With `n_reviewers > 1`: launch them in one message in parallel, save as `review_vN_r1.json`, …, and
   write a meta-review `review_vN.json` (mean of numeric scores, union of weaknesses de-duplicated, and
   `Decision` by majority).
4. Summarise for the user in Russian: scores table (Overall, Soundness, Presentation, Contribution,
   Clarity), the top weaknesses, and the `Requests_new_experiments`.
5. Append the new-experiment requests to `reviews/todo_experiments.md` (de-duplicated, with the review
   version). Tell the user these need *their* decision: run them (→ `/po-log` → re-write) or argue scope.
6. Update STATUS.md; next `/po-refine`.

Remember: the reviewer is the same model family as the writer. Treat its score as a noisy signal, not
ground truth. Its concrete, located weaknesses are worth more than the number.
