#!/usr/bin/env bash
# Scaffold a new paper project and make it the active one.
#
#   tools/new_project.sh <slug> [template=arxiv|cvpr2025|iclr2025|ieee-conf]
set -euo pipefail

root="$(cd "$(dirname "$0")/.." && pwd)"
slug=${1:?usage: new_project.sh <slug> [template]}
tpl=${2:-arxiv}
p="$root/projects/$slug"

[[ -d "$root/templates/$tpl" ]] || { echo "no such template: $tpl (have: $(ls "$root/templates"))"; exit 1; }
[[ -e "$p" ]] && { echo "project already exists: $p"; exit 1; }

mkdir -p "$p"/{results,lit/searches,paper/figures/src,reviews,versions}
cp -r "$root/templates/$tpl/." "$p/paper/"
mv "$p/paper/template.tex" "$p/paper/main.tex"
mv "$p/paper/guidelines.md" "$p/guidelines.md"
: > "$p/paper/references.bib"
echo '[]' > "$p/paper/figures/info.json"

cat > "$p/STATUS.md" <<EOF
# $slug

template: $tpl
created: $(date +%F)
research_cutoff: none        # YYYY-MM; set only if literature must predate a date

## Stages
- [ ] 0 topic        -> 00_topic.md
- [ ] 1 ideate       -> 01_ideas.md, idea.md
- [ ] 2 plan         -> experiment_plan.md
- [ ] 3 experiments  (user runs them; raw outputs in results/)
- [ ] 4 log          -> experimental_log.md
- [ ] 5 outline      -> outline.json
- [ ] 6 literature   -> lit/citation_map.json, paper/references.bib, Intro + Related Work
- [ ] 7 figures      -> paper/figures/*, paper/figures/info.json
- [ ] 8 write        -> paper/main.tex (all sections)
- [ ] 9 review       -> reviews/review_v*.json
- [ ] 10 refine      -> reviews/worklog.json, versions/
- [ ] 11 polish      -> final_paper.pdf

## Decisions
<!-- date — decision — why -->

## Open questions for the user
EOF

echo "$slug" > "$root/projects/.active"
echo "created $p (template: $tpl) and set it active"
