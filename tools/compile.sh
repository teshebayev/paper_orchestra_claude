#!/usr/bin/env bash
# Compile a paper directory and print a short, actionable report.
#
#   tools/compile.sh <paper_dir> [texname=main] [--pages]
#
#   --pages   also render every page to <paper_dir>/build/pages/page-N.png
#             (low-res, for visual layout inspection with the Read tool)
#
# Exit code: 0 = PDF produced without LaTeX errors, 1 = errors (PDF may still exist).
set -uo pipefail

dir=${1:?usage: compile.sh <paper_dir> [texname] [--pages]}
name=main
pages=0
for a in "${@:2}"; do
  case "$a" in
    --pages) pages=1 ;;
    *) name="$a" ;;
  esac
done

cd "$dir" || exit 1
mkdir -p build
: > build/compile.log

run() { timeout 180 "$@" >> build/compile.log 2>&1; }

run pdflatex -interaction=nonstopmode -file-line-error "$name.tex"
if grep -q '\\citation' "$name.aux" 2>/dev/null; then run bibtex "$name"; fi
run pdflatex -interaction=nonstopmode -file-line-error "$name.tex"
run pdflatex -interaction=nonstopmode -file-line-error "$name.tex"

status=0
echo "== compile report: $dir/$name.tex"
if [[ ! -f "$name.pdf" ]]; then
  echo "!! NO PDF PRODUCED"; status=1
fi

errs=$(grep -E '^(\./)?[^ ]+\.tex:[0-9]+:|^! ' "$name.log" 2>/dev/null | sort -u | head -20)
if [[ -n "$errs" ]]; then
  echo "-- LaTeX errors:"; echo "$errs"; status=1
fi

bibw=$(grep -E '^(Warning|I couldn|I found no|Repeated entry)' "$name.blg" 2>/dev/null | head -10)
[[ -n "$bibw" ]] && { echo "-- BibTeX:"; echo "$bibw"; }

undef_c=$(grep -oE "Citation \`[^']+' (on page [0-9]+ )?undefined" "$name.log" 2>/dev/null | sort -u | head -20)
[[ -n "$undef_c" ]] && { echo "-- undefined citations:"; echo "$undef_c"; }
undef_r=$(grep -oE "Reference \`[^']+' on page [0-9]+ undefined" "$name.log" 2>/dev/null | sort -u | head -20)
[[ -n "$undef_r" ]] && { echo "-- undefined references:"; echo "$undef_r"; }

# Overfull boxes larger than 5pt are visible in print
overfull=$(grep -E '^Overfull \\hbox \(([5-9]|[1-9][0-9]+)\.' "$name.log" 2>/dev/null)
if [[ -n "$overfull" ]]; then
  echo "-- overfull hbox > 5pt: $(echo "$overfull" | wc -l)"
  echo "$overfull" | head -8
fi

if [[ -f "$name.pdf" ]]; then
  total=$(pdfinfo "$name.pdf" 2>/dev/null | awk '/^Pages:/{print $2}')
  refpage=""
  for ((p=1; p<=total; p++)); do
    if pdftotext -f $p -l $p "$name.pdf" - 2>/dev/null | grep -qiE '^\s*([0-9.]+\s*)?(R ?EFERENCES|B ?IBLIOGRAPHY)\s*$'; then
      refpage=$p; break
    fi
  done
  echo "-- pages: total=$total, references start on page ${refpage:-?}"
  echo "   (main-text length = pages before the References heading; compare with guidelines.md)"
  if (( pages )); then
    rm -rf build/pages && mkdir -p build/pages
    pdftoppm -r 60 -png "$name.pdf" build/pages/page
    echo "-- page images: $dir/build/pages/ ($(ls build/pages | wc -l) png)"
  fi
fi

[[ $status -eq 0 ]] && echo "== OK" || echo "== FAILED (full log: $dir/build/compile.log, $dir/$name.log)"
exit $status
