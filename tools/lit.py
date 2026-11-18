#!/usr/bin/env python3
"""Literature tooling that needs no LLM API and no API keys.

Sources: OpenAlex (primary, keyless), arXiv (keyless), Semantic Scholar
(optional; uses SEMANTIC_SCHOLAR_API_KEY if set, otherwise the throttled
public pool with backoff).

Subcommands
  search  --query Q [--limit N] [--cutoff YYYY-MM] [--since YYYY] [--source openalex|arxiv|s2|all] [--out F]
          Relevance search. Prints compact lines; --out writes full JSON records
          (with abstracts) that `build` can consume directly.
  lookup  --title T [--year Y] [--cutoff YYYY-MM] [--out F]
          Resolve one exact paper title (e.g. a citation hint) to real metadata.
          Fails loudly if nothing matches with similarity >= 0.88.
  build   --selected lit/selected.json --out-dir lit/ [--cutoff YYYY-MM] [--append]
          Turn a list of chosen papers into references.bib + citation_map.json.
          Entries that came from `search`/`lookup` (have "source") are trusted;
          entries with only a title/doi are resolved with `lookup` first.
          Anything that cannot be resolved goes to unresolved.json, never into the bib.
  show    --map lit/citation_map.json [--section S]
          Print key / year / title for the current citation library.

Only stdlib + requests.
"""
import argparse
import datetime as dt
import difflib
import json
import os
import re
import sys
import time
import unicodedata
import xml.etree.ElementTree as ET

import requests

UA = {"User-Agent": "claude-orchestra-lit/0.1"}
TIMEOUT = 20
MATCH_THRESHOLD = 0.88

STOP = set(
    "a an the of for and or in on to with via from by is are be as at its into "
    "towards toward using use based new learning".split()
)


# ----------------------------------------------------------------- helpers
def log(msg):
    print(msg, file=sys.stderr)


def norm_title(t):
    t = unicodedata.normalize("NFKD", t or "").encode("ascii", "ignore").decode()
    t = re.sub(r"[^a-z0-9 ]", " ", t.lower())
    return re.sub(r"\s+", " ", t).strip()


def similarity(a, b):
    return difflib.SequenceMatcher(None, norm_title(a), norm_title(b)).ratio()


def cutoff_date(cutoff):
    """'2024-11' -> date(2024,10,31): papers must be published strictly before the cutoff month."""
    if not cutoff:
        return None
    y, m = map(int, cutoff.split("-")[:2])
    return dt.date(y, m, 1) - dt.timedelta(days=1)


def before_cutoff(rec, cutoff):
    cd = cutoff_date(cutoff)
    if cd is None:
        return True
    d = rec.get("date")
    if d:
        try:
            return dt.date.fromisoformat(d[:10]) <= cd
        except ValueError:
            pass
    y = rec.get("year")
    return y is None or y <= cd.year


def get(url, params=None, headers=None, tries=4):
    h = dict(UA)
    if headers:
        h.update(headers)
    delay = 2.0
    for i in range(tries):
        try:
            r = requests.get(url, params=params, headers=h, timeout=TIMEOUT)
        except requests.RequestException as e:
            log(f"  ! network error {e}; retry {i + 1}/{tries}")
            time.sleep(delay)
            delay *= 2
            continue
        if r.status_code == 200:
            return r
        if r.status_code in (429, 500, 502, 503, 504):
            log(f"  ! HTTP {r.status_code} from {url.split('/')[2]}; retry in {delay:.0f}s")
            time.sleep(delay)
            delay *= 2
            continue
        log(f"  ! HTTP {r.status_code} from {url}")
        return None
    return None


def arxiv_from_doi(doi):
    m = re.search(r"10\.48550/arxiv\.(.+)$", doi or "", re.I)
    return m.group(1) if m else None


# ----------------------------------------------------------------- OpenAlex
OA_SELECT = (
    "id,doi,display_name,publication_year,publication_date,authorships,"
    "primary_location,cited_by_count,abstract_inverted_index,type,locations"
)


def oa_abstract(inv):
    if not inv:
        return ""
    pos = {}
    for word, idxs in inv.items():
        for i in idxs:
            pos[i] = word
    return " ".join(pos[i] for i in sorted(pos))


def oa_record(w):
    doi = (w.get("doi") or "").replace("https://doi.org/", "") or None
    venue = None
    loc = w.get("primary_location") or {}
    src = loc.get("source") or {}
    venue = src.get("display_name")
    arx = arxiv_from_doi(doi)
    if not arx:
        for l in w.get("locations") or []:
            u = (l.get("landing_page_url") or "") + " " + (l.get("pdf_url") or "")
            m = re.search(r"arxiv\.org/(?:abs|pdf)/([0-9]{4}\.[0-9]{4,5})", u)
            if m:
                arx = m.group(1)
                break
    return {
        "title": w.get("display_name") or "",
        "authors": [
            (a.get("author") or {}).get("display_name", "")
            for a in (w.get("authorships") or [])
        ],
        "year": w.get("publication_year"),
        "date": w.get("publication_date"),
        "venue": venue,
        "doi": doi,
        "arxiv_id": arx,
        "url": (f"https://doi.org/{doi}" if doi else w.get("id")),
        "citations": w.get("cited_by_count", 0),
        "abstract": oa_abstract(w.get("abstract_inverted_index")),
        "type": w.get("type"),
        "source": "openalex",
        "source_id": w.get("id"),
    }


def oa_search(query, limit=15, cutoff=None, since=None, title_only=False):
    filters = []
    cd = cutoff_date(cutoff)
    if cd:
        filters.append(f"to_publication_date:{cd.isoformat()}")
    if since:
        filters.append(f"from_publication_date:{since}-01-01")
    params = {"per-page": min(limit, 50), "select": OA_SELECT}
    if title_only:
        filters.append(f"title.search:{query.replace(',', ' ')}")
    else:
        params["search"] = query
    if filters:
        params["filter"] = ",".join(filters)
    r = get("https://api.openalex.org/works", params=params)
    if r is None:
        return []
    return [oa_record(w) for w in r.json().get("results", [])]


# ----------------------------------------------------------------- arXiv
ATOM = {"a": "http://www.w3.org/2005/Atom", "arxiv": "http://arxiv.org/schemas/atom"}


def arxiv_search(query, limit=15, cutoff=None, since=None, title_only=False):
    words = [w for w in re.findall(r"[A-Za-z0-9\-]+", query) if w.lower() not in STOP]
    if not words:
        return []
    field = "ti" if title_only else "all"
    q = " AND ".join(f"{field}:{w}" for w in words[:8])
    r = get(
        "https://export.arxiv.org/api/query",
        params={"search_query": q, "max_results": limit, "sortBy": "relevance"},
    )
    if r is None:
        return []
    out = []
    root = ET.fromstring(r.text)
    for e in root.findall("a:entry", ATOM):
        aid = (e.findtext("a:id", "", ATOM) or "").rsplit("/abs/", 1)[-1]
        aid = re.sub(r"v\d+$", "", aid)
        date = (e.findtext("a:published", "", ATOM) or "")[:10]
        doi = e.findtext("arxiv:doi", None, ATOM)
        jref = e.findtext("arxiv:journal_ref", None, ATOM)
        rec = {
            "title": re.sub(r"\s+", " ", e.findtext("a:title", "", ATOM)).strip(),
            "authors": [a.findtext("a:name", "", ATOM) for a in e.findall("a:author", ATOM)],
            "year": int(date[:4]) if date else None,
            "date": date or None,
            "venue": jref or "arXiv",
            "doi": doi,
            "arxiv_id": aid,
            "url": f"https://arxiv.org/abs/{aid}",
            "citations": None,
            "abstract": re.sub(r"\s+", " ", e.findtext("a:summary", "", ATOM)).strip(),
            "type": "preprint",
            "source": "arxiv",
            "source_id": aid,
        }
        if since and rec["year"] and rec["year"] < int(since):
            continue
        if before_cutoff(rec, cutoff):
            out.append(rec)
    time.sleep(3)  # arXiv asks for >= 3 s between calls
    return out


# ----------------------------------------------------------------- Semantic Scholar
# Endpoints used: /paper/search (relevance), /paper/search/match (title -> best paper),
# /paper/batch (metadata for up to 500 ids in one POST). Requests are throttled to
# <= 1 req/s (the introductory key limit) and retried with exponential backoff on 429/5xx.
S2_BASE = "https://api.semanticscholar.org/graph/v1"
S2_FIELDS = "title,authors,venue,year,abstract,citationCount,externalIds,publicationDate"
S2_MIN_INTERVAL = 1.05
_s2_last = [0.0]


def _s2_headers():
    key = os.environ.get("SEMANTIC_SCHOLAR_API_KEY")
    return {"x-api-key": key} if key else {}


def _s2_throttle():
    wait = _s2_last[0] + S2_MIN_INTERVAL - time.time()
    if wait > 0:
        time.sleep(wait)
    _s2_last[0] = time.time()


def _s2_get(path, params, tries=4):
    _s2_throttle()
    return get(S2_BASE + path, params, _s2_headers(), tries=tries)


def s2_record(p):
    ext = p.get("externalIds") or {}
    return {
        "title": p.get("title") or "",
        "authors": [a.get("name", "") for a in p.get("authors") or []],
        "year": p.get("year"),
        "date": p.get("publicationDate"),
        "venue": p.get("venue") or None,
        "doi": ext.get("DOI"),
        "arxiv_id": ext.get("ArXiv"),
        "url": f"https://www.semanticscholar.org/paper/{p.get('paperId')}",
        "citations": p.get("citationCount"),
        "abstract": p.get("abstract") or "",
        "type": None,
        "source": "s2",
        "source_id": p.get("paperId"),
    }


def s2_search(query, limit=15, cutoff=None, since=None, title_only=False):
    if title_only:
        return s2_match(query, cutoff)
    params = {"query": query, "limit": min(limit, 100), "fields": S2_FIELDS}
    if since:
        params["year"] = f"{since}-"
    r = _s2_get("/paper/search", params, tries=3)
    if r is None:
        return []
    recs = [s2_record(p) for p in r.json().get("data", []) or []]
    return [x for x in recs if before_cutoff(x, cutoff)]


def s2_match(title, cutoff=None):
    """/paper/search/match: one best title match (404 when nothing matches)."""
    r = _s2_get("/paper/search/match", {"query": title, "fields": S2_FIELDS}, tries=3)
    if r is None:
        return []
    recs = [s2_record(p) for p in r.json().get("data", []) or []]
    return [x for x in recs if before_cutoff(x, cutoff)]


def s2_batch(ids):
    """POST /paper/batch for up to 500 ids (S2 ids, 'DOI:..', 'ARXIV:..'). Returns records (None for misses)."""
    out = []
    for i in range(0, len(ids), 500):
        chunk = ids[i:i + 500]
        delay = 2.0
        for _ in range(4):
            _s2_throttle()
            try:
                r = requests.post(f"{S2_BASE}/paper/batch", params={"fields": S2_FIELDS},
                                  json={"ids": chunk}, headers={**UA, **_s2_headers()}, timeout=60)
            except requests.RequestException as e:
                log(f"  ! network error {e}")
                time.sleep(delay); delay *= 2
                continue
            if r.status_code == 200:
                out += [s2_record(p) if p else None for p in r.json()]
                break
            log(f"  ! HTTP {r.status_code} from S2 batch; retry in {delay:.0f}s")
            time.sleep(delay); delay *= 2
        else:
            out += [None] * len(chunk)
    return out


SOURCES = {"openalex": oa_search, "arxiv": arxiv_search, "s2": s2_search}


JUNK_TYPES = {"book-chapter", "paratext", "erratum", "editorial", "letter", "peer-review", "other", "book"}


def is_preprint(r):
    v = (r.get("venue") or "").lower()
    return (not v) or v.startswith("arxiv") or "rxiv" in v or r.get("type") == "preprint"


def pick_canonical(group):
    """Among records with the same title pick the canonical one.

    Highest citation count wins (OpenAlex has re-prints such as book chapters with
    the same title but few citations); a published version beats a preprint if it
    has at least 10% of the top citation count. Missing fields are filled from
    the other copies.
    """
    group = sorted(group, key=lambda r: -(r.get("citations") or 0))
    pool = [r for r in group if r.get("type") not in JUNK_TYPES] or group
    top = pool[0]
    topc = top.get("citations") or 0
    if is_preprint(top):
        for r in pool[1:]:
            if not is_preprint(r) and (r.get("citations") or 0) >= 0.1 * topc and (r.get("year") or 0) >= (top.get("year") or 0):
                top = r
                break
    keep = dict(top)
    for o in group:
        for f in ("abstract", "doi", "arxiv_id", "date"):
            if not keep.get(f) and o.get(f):
                keep[f] = o[f]
    keep["citations"] = max((r.get("citations") or 0) for r in group)
    return keep


def merge_dedupe(recs):
    """Collapse duplicates (preprint/published/re-prints) by normalised title."""
    groups = {}
    for r in recs:
        k = norm_title(r["title"])
        if k:
            groups.setdefault(k, []).append(r)
    return [pick_canonical(g) for g in groups.values()]


# ----------------------------------------------------------------- commands
def do_search(a):
    srcs = list(SOURCES) if a.source == "all" else [a.source]
    recs = []
    for s in srcs:
        got = SOURCES[s](a.query, a.limit, a.cutoff, a.since)
        log(f"[{s}] {len(got)} results")
        recs += got
    recs = merge_dedupe(recs)
    recs.sort(key=lambda r: -(r.get("citations") or 0))
    for i, r in enumerate(recs):
        au = (r["authors"][0].split()[-1] + " et al.") if r["authors"] else "?"
        print(
            f"[{i:02d}] {r.get('year')} | {r.get('citations') or 0:>6} cit | {au:<18} | "
            f"{r['title'][:110]} | {(r.get('venue') or '')[:40]}"
        )
    if a.out:
        os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
        for r in recs:
            r["query"] = a.query
        with open(a.out, "w") as f:
            json.dump(recs, f, indent=2, ensure_ascii=False)
        log(f"saved {len(recs)} records -> {a.out}")


def lookup(title, year=None, cutoff=None):
    """Return (record, similarity) for the best-matching real paper, or (None, best_sim)."""
    cands = []
    cands += oa_search(title, 8, cutoff, title_only=True)
    if not cands or max(similarity(title, c["title"]) for c in cands) < MATCH_THRESHOLD:
        cands += oa_search(title, 8, cutoff)
    if not cands or max(similarity(title, c["title"]) for c in cands) < MATCH_THRESHOLD:
        cands += arxiv_search(title, 5, cutoff, title_only=True)
    if not cands or max(similarity(title, c["title"]) for c in cands) < MATCH_THRESHOLD:
        cands += s2_match(title, cutoff)
    best, best_s = None, 0.0
    for c in cands:
        s = similarity(title, c["title"])
        if year and c.get("year") and abs(int(c["year"]) - int(year)) <= 1:
            s += 0.03
        if s > best_s:
            best, best_s = c, s
    if best is None or best_s < MATCH_THRESHOLD:
        return None, best_s
    # pick the canonical copy among records with the same title
    same = [c for c in cands if similarity(c["title"], best["title"]) >= 0.97]
    return pick_canonical(same), best_s


def do_lookup(a):
    rec, s = lookup(a.title, a.year, a.cutoff)
    if rec is None:
        print(f"NOT FOUND (best similarity {s:.2f}): {a.title}")
        sys.exit(2)
    print(f"FOUND sim={s:.2f} | {rec.get('year')} | {rec['title']} | {rec.get('venue')} | doi={rec.get('doi')} arxiv={rec.get('arxiv_id')}")
    if a.out:
        with open(a.out, "w") as f:
            json.dump(rec, f, indent=2, ensure_ascii=False)


# ---- BibTeX generation
CONF_PAT = re.compile(
    r"conference|proceedings|symposium|workshop|cvpr|iccv|eccv|neurips|neural information|"
    r"icml|iclr|aaai|ijcai|corl|robot learning|icra|iros|rss|robotics: science|acl|emnlp|naacl|wacv|bmvc|siggraph",
    re.I,
)
LATEX_ESC = {"&": r"\&", "%": r"\%", "$": r"\$", "#": r"\#", "_": r"\_"}


def tex_escape(s):
    return "".join(LATEX_ESC.get(ch, ch) for ch in s or "")


def protect_caps(title):
    # keep acronyms / CamelCase capitalised under any bibliography style
    return re.sub(r"\b(\w*[A-Z]\w*[A-Z0-9]\w*|[A-Z]\d+\w*)\b", r"{\1}", tex_escape(title))


def bib_author(name):
    parts = name.replace(",", " ").split()
    if len(parts) <= 1:
        return name
    return f"{parts[-1]}, {' '.join(parts[:-1])}"


def make_key(rec, used):
    first = rec["authors"][0] if rec.get("authors") else "Anon"
    last = unicodedata.normalize("NFKD", first.split()[-1]).encode("ascii", "ignore").decode()
    last = re.sub(r"[^A-Za-z]", "", last) or "Anon"
    words = [w for w in re.findall(r"[A-Za-z0-9]+", norm_title(rec["title"])) if w not in STOP]
    tail = "".join(w.capitalize() for w in words[:2]) or "Paper"
    base = f"{last.capitalize()}{rec.get('year') or ''}{tail}"
    key, i = base, 0
    while key in used:
        i += 1
        key = base + "abcdefghijklmnopqrstuvwxyz"[i - 1]
    used.add(key)
    return key


VENUE_CANON = [
    (r"computer vision and pattern recognition|\bcvpr\b", "IEEE/CVF Conference on Computer Vision and Pattern Recognition (CVPR)"),
    (r"international conference on computer vision|\biccv\b", "IEEE/CVF International Conference on Computer Vision (ICCV)"),
    (r"european conference on computer vision|\beccv\b", "European Conference on Computer Vision (ECCV)"),
    (r"neural information processing systems|neurips|\bnips\b", "Advances in Neural Information Processing Systems (NeurIPS)"),
    (r"international conference on machine learning|\bicml\b", "International Conference on Machine Learning (ICML)"),
    (r"learning representations|\biclr\b", "International Conference on Learning Representations (ICLR)"),
    (r"conference on robot learning|\bcorl\b", "Conference on Robot Learning (CoRL)"),
    (r"robotics: science and systems|\brss\b", "Robotics: Science and Systems (RSS)"),
    (r"international conference on robotics and automation|\bicra\b", "IEEE International Conference on Robotics and Automation (ICRA)"),
    (r"intelligent robots and systems|\biros\b", "IEEE/RSJ International Conference on Intelligent Robots and Systems (IROS)"),
    (r"robotics and automation letters", "IEEE Robotics and Automation Letters"),
]


def canon_venue(v):
    if not v or v.lower().startswith("arxiv"):
        return v
    for pat, name in VENUE_CANON:
        if re.search(pat, v, re.I):
            return name
    return v


def to_bibtex(key, r):
    venue = canon_venue(r.get("venue_override") or r.get("venue") or "")
    is_arxiv = (not venue) or venue.lower().startswith("arxiv")
    fields = {
        "title": "{" + protect_caps(r["title"]) + "}",
        "author": " and ".join(bib_author(a) for a in r.get("authors", [])[:25])
        + (" and others" if len(r.get("authors", [])) > 25 else ""),
        "year": str(r.get("year") or ""),
    }
    if is_arxiv and r.get("arxiv_id"):
        etype = "article"
        fields["journal"] = f"arXiv preprint arXiv:{r['arxiv_id']}"
    elif CONF_PAT.search(venue):
        etype = "inproceedings"
        fields["booktitle"] = tex_escape(venue)
    elif venue:
        etype = "article"
        fields["journal"] = tex_escape(venue)
    else:
        etype = "misc"
        fields["howpublished"] = r"\url{" + (r.get("url") or "") + "}"
    if r.get("doi") and not arxiv_from_doi(r["doi"]):
        fields["doi"] = r["doi"]
    body = ",\n".join(f"  {k} = {{{v}}}" if not v.startswith("{") else f"  {k} = {v}" for k, v in fields.items() if v)
    return f"@{etype}{{{key},\n{body}\n}}\n"


def do_build(a):
    with open(a.selected) as f:
        selected = json.load(f)
    os.makedirs(a.out_dir, exist_ok=True)
    map_path = os.path.join(a.out_dir, "citation_map.json")
    cmap = {}
    if a.append and os.path.exists(map_path):
        with open(map_path) as f:
            cmap = json.load(f)
    used = set(cmap)
    seen = {norm_title(v["title"]): k for k, v in cmap.items()}
    unresolved, dropped_cutoff = [], []

    for item in selected:
        if isinstance(item, str):
            item = {"title": item}
        rec = dict(item) if item.get("source") in SOURCES else None
        if rec is None:
            rec, s = lookup(item.get("title", ""), item.get("year"), a.cutoff)
            if rec is None:
                unresolved.append({**item, "best_similarity": round(s, 2)})
                log(f"  ✗ unresolved: {item.get('title')}")
                continue
            for k in ("sections", "note", "role", "venue_override"):
                if k in item:
                    rec[k] = item[k]
        if not before_cutoff(rec, a.cutoff):
            dropped_cutoff.append(rec["title"])
            continue
        nt = norm_title(rec["title"])
        if nt in seen:  # merge section tags into the existing entry
            ex = cmap[seen[nt]]
            ex["sections"] = sorted(set(ex.get("sections", [])) | set(rec.get("sections", [])))
            continue
        key = make_key(rec, used)
        seen[nt] = key
        cmap[key] = {
            "title": rec["title"],
            "authors": rec.get("authors", []),
            "year": rec.get("year"),
            "venue": rec.get("venue"),
            "doi": rec.get("doi"),
            "arxiv_id": rec.get("arxiv_id"),
            "url": rec.get("url"),
            "citations": rec.get("citations"),
            "abstract": rec.get("abstract", ""),
            "sections": rec.get("sections", []),
            "note": rec.get("note", ""),
            "verified_via": rec.get("source"),
            **({"venue_override": rec["venue_override"]} if rec.get("venue_override") else {}),
        }
        log(f"  ✓ {key}")

    with open(map_path, "w") as f:
        json.dump(cmap, f, indent=2, ensure_ascii=False)
    with open(os.path.join(a.out_dir, "references.bib"), "w") as f:
        for k, r in cmap.items():
            f.write(to_bibtex(k, r) + "\n")
    with open(os.path.join(a.out_dir, "unresolved.json"), "w") as f:
        json.dump(unresolved, f, indent=2, ensure_ascii=False)
    print(f"citation_map: {len(cmap)} papers | unresolved: {len(unresolved)} | after cutoff (dropped): {len(dropped_cutoff)}")
    for t in dropped_cutoff:
        print(f"  dropped (after cutoff): {t}")


def do_show(a):
    with open(a.map) as f:
        cmap = json.load(f)
    for k, v in cmap.items():
        if a.section and a.section not in v.get("sections", []):
            continue
        print(f"{k:<34} {v.get('year')} | {v['title'][:100]} | {','.join(v.get('sections', []))}")
    print(f"total: {len(cmap)}")


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sp = p.add_subparsers(dest="cmd", required=True)
    s = sp.add_parser("search")
    s.add_argument("--query", required=True)
    s.add_argument("--limit", type=int, default=15)
    s.add_argument("--cutoff")
    s.add_argument("--since", help="earliest publication year")
    s.add_argument("--source", default="openalex", choices=["openalex", "arxiv", "s2", "all"])
    s.add_argument("--out")
    s.set_defaults(fn=do_search)
    l = sp.add_parser("lookup")
    l.add_argument("--title", required=True)
    l.add_argument("--year", type=int)
    l.add_argument("--cutoff")
    l.add_argument("--out")
    l.set_defaults(fn=do_lookup)
    b = sp.add_parser("build")
    b.add_argument("--selected", required=True)
    b.add_argument("--out-dir", required=True)
    b.add_argument("--cutoff")
    b.add_argument("--append", action="store_true")
    b.set_defaults(fn=do_build)
    sh = sp.add_parser("show")
    sh.add_argument("--map", required=True)
    sh.add_argument("--section")
    sh.set_defaults(fn=do_show)
    a = p.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
