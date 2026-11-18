#!/usr/bin/env python3
"""Static integrity checks for a paper project (no LLM).

    python3 tools/check_tex.py projects/<slug> [--tex paper/main.tex] [--strict]

Checks
  1. every \\cite key exists in paper/references.bib AND in lit/citation_map.json
  2. every \\ref/\\cref target has a \\label
  3. every \\includegraphics file exists
  4. \\begin/\\end environments are balanced
  5. leftover template placeholders / TODOs
  6. floats (figure/table) placed after \\section{Conclusion} but before \\appendix
  7. NUMBERS: every decimal / percentage in the paper body must literally appear in
     experimental_log.md (or idea.md). Misses are listed for manual verification —
     this is the main guard against hallucinated results.
  8. typo guard: cleverref instead of cleveref

Exit 1 if any hard error (1-4, 8); with --strict also on 5-7.
"""
import argparse
import json
import os
import re
import sys


def strip_comments(s):
    return re.sub(r"(?<!\\)%.*", "", s)


def read(p):
    with open(p, encoding="utf-8") as f:
        return f.read()


def expand_inputs(tex, base):
    def rep(m):
        name = m.group(1)
        for cand in (name, name + ".tex"):
            p = os.path.join(base, cand)
            if os.path.exists(p):
                return strip_comments(read(p))
        return ""
    return re.sub(r"\\(?:input|include)\{([^}]+)\}", rep, tex)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("project")
    ap.add_argument("--tex", default="paper/main.tex")
    ap.add_argument("--strict", action="store_true")
    a = ap.parse_args()

    proj = a.project
    tex_path = os.path.join(proj, a.tex)
    paper_dir = os.path.dirname(tex_path)
    raw = strip_comments(read(tex_path))
    tex = expand_inputs(raw, paper_dir)
    body = tex.split(r"\begin{document}", 1)[-1]

    hard, soft = [], []

    # 1. citations
    cites = set()
    for m in re.finditer(r"\\[a-zA-Z]*cite[a-zA-Z]*\*?(?:\[[^\]]*\]){0,2}\{([^}]+)\}", body):
        cites |= {k.strip() for k in m.group(1).split(",") if k.strip()}
    bib_path = os.path.join(paper_dir, "references.bib")
    bib_keys = set(re.findall(r"@\w+\s*\{\s*([^,\s]+)\s*,", read(bib_path))) if os.path.exists(bib_path) else set()
    map_path = os.path.join(proj, "lit", "citation_map.json")
    map_keys = set(json.load(open(map_path))) if os.path.exists(map_path) else None
    for k in sorted(cites - bib_keys):
        hard.append(f"cite key not in references.bib: {k}")
    if map_keys is not None:
        for k in sorted(cites - map_keys):
            hard.append(f"cite key not in lit/citation_map.json (unverified source): {k}")
    unused = sorted((map_keys or bib_keys) - cites)
    if unused:
        soft.append(f"{len(unused)} verified papers never cited (fine if intentional): {', '.join(unused[:12])}{' ...' if len(unused) > 12 else ''}")

    # 2. refs / labels
    labels = set(re.findall(r"\\label\{([^}]+)\}", body))
    refs = set()
    for m in re.finditer(r"\\(?:ref|eqref|autoref|cref|Cref|pageref)\{([^}]+)\}", body):
        refs |= {k.strip() for k in m.group(1).split(",")}
    for k in sorted(refs - labels):
        hard.append(f"\\ref to undefined label: {k}")

    # 3. graphics
    for m in re.finditer(r"\\includegraphics(?:\[[^\]]*\])?\{([^}]+)\}", body):
        f = m.group(1)
        cands = [f] if os.path.splitext(f)[1] else [f + e for e in (".pdf", ".png", ".jpg", ".jpeg")]
        if not any(os.path.exists(os.path.join(paper_dir, c)) for c in cands):
            hard.append(f"missing figure file: {f}")

    # 4. environments
    stack = []
    for m in re.finditer(r"\\(begin|end)\{([^}]+)\}", body):
        kind, env = m.groups()
        if env == "document":
            continue
        line = body[: m.start()].count("\n") + 1
        if kind == "begin":
            stack.append((env, line))
        elif not stack or stack[-1][0] != env:
            hard.append(f"\\end{{{env}}} (body line ~{line}) does not match {('\\begin{' + stack[-1][0] + '}') if stack else 'nothing'}")
            if stack and env in [s[0] for s in stack]:
                while stack and stack[-1][0] != env:
                    stack.pop()
                stack.pop()
        else:
            stack.pop()
    for env, line in stack:
        if True:
            hard.append(f"\\begin{{{env}}} (body line ~{line}) never closed")

    # 5. placeholders
    for pat in [r"\b(Abstract|Introduction|Related work|Methodology|Conclusion) here\.", r"Experimental setup, results, and analysis here", r"\\TODO\{", r"\bTODO\b", r"\bXX+\b", r"\?\?\?", r"My Title"]:
        for m in re.finditer(pat, body):
            soft.append(f"placeholder/TODO left: '{m.group(0)}'")

    # 6. floats after conclusion
    cm = re.search(r"\\section\*?\{Conclusions?[^}]*\}", body)
    if cm:
        after = body[cm.end():]
        end = re.search(r"\\appendix|\\bibliography\{", after)
        seg = after[: end.start()] if end else after
        if re.search(r"\\begin\{(figure|table)\*?\}", seg):
            soft.append("figure/table placed after the Conclusion section")

    # 7. numbers vs experimental log
    truth = ""
    for f in ("experimental_log.md", "idea.md"):
        p = os.path.join(proj, f)
        if os.path.exists(p):
            truth += read(p)
    if truth:
        b = body.split(r"\bibliography", 1)[0]
        b = re.sub(r"\\(?:cite\w*|ref|cref|Cref|eqref|label|includegraphics|vspace|hspace|setlength|resizebox|scalebox|arraystretch|tabcolsep|columnwidth|linewidth|textwidth)\*?(\[[^\]]*\])?(\{[^}]*\})*", " ", b)
        b = re.sub(r"\[[^\]]*(width|height|scale|angle)[^\]]*\]", " ", b)
        b = re.sub(r"\\begin\{(tabular\w*|tabularx)\}\{[^}]*\}(\{[^}]*\})?", " ", b)
        nums = set(re.findall(r"(?<![\w.\\])(\d+\.\d+|\d+(?=\s*\\?%))", b))
        truth_norm = truth.replace(",", "")
        missing = []
        for n in sorted(nums, key=lambda x: float(x)):
            variants = {n, n.rstrip("0").rstrip(".") if "." in n else n}
            try:
                f = float(n)
                variants |= {f"{f:.1f}", f"{f:.2f}", f"{f:.3f}", f"{f / 100:.3f}", f"{f / 100:.2f}", f"{f * 100:.1f}"}
            except ValueError:
                pass
            if not any(re.search(rf"(?<![\d.]){re.escape(v)}(?![\d])", truth_norm) for v in variants):
                missing.append(n)
        if missing:
            soft.append(
                f"NUMBERS not found in experimental_log.md/idea.md ({len(missing)}): {', '.join(missing[:40])}"
                "\n     -> verify each one; derived values (deltas, averages) must be computable from the log"
            )

    # 8. typo guard
    if "cleverref" in tex:
        hard.append("'cleverref' typo (package is 'cleveref')")

    print(f"== check_tex: {tex_path}")
    print(f"   cites used: {len(cites)} | bib entries: {len(bib_keys)} | labels: {len(labels)}")
    for h in hard:
        print(f"!! {h}")
    for s in soft:
        print(f"-- {s}")
    if not hard and not soft:
        print("== OK")
    sys.exit(1 if hard or (a.strict and soft) else 0)


if __name__ == "__main__":
    main()
