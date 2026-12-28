#!/usr/bin/env python3
"""Write ../VADA_REFERENCE_VERIFICATION.md: one row per reference, from references.bib and the compiled bibliography."""
import csv, os, re
A = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
cited = re.findall(r"\\bibitem\{(.*?)\}", open(os.path.join(A, "VADA_FLAGSHIP_PREPRINT_V1_FINAL.bbl")).read())
bib = open(os.path.join(A, "references.bib")).read()
CHECK = {r["key"]: r for r in csv.DictReader(open(os.path.join(A, "evidence", "reference_checks.csv")))}
KIND = {"nygard2011": "practitioner blog post", "github2026protected": "vendor documentation", "dente2026": "accepted at a conference (COLM); arXiv text used", "yu2026habituation": "accepted at a workshop (KDD 2026); arXiv text used", "zhang2026effect": "workshop paper (ICML 2026)"}
rows = []
for m in re.finditer(r"((?:%[^\n]*\n)*)@(\w+)\{(\w+),(.*?)(?=\n\s*(?:%|@)|\Z)", bib, re.S):
    note, typ, key, body = m[1], m[2], m[3], re.sub(r"\s+", " ", m[4])
    title = re.search(r"title\s*=\s*\{(.*?)\}\s*,\s*(?:booktitle|journal|year|publisher|howpublished|note)", body)
    title = re.sub(r"[{}\\]", "", title[1] if title else body[:80])
    kind = KIND.get(key) or ("book" if typ == "book" else "peer reviewed" if typ in ("article", "inproceedings") else "preprint")
    how = re.sub(r"^.*?verified:\s*", "", note.strip().replace("\n", " ").replace("%", "")) or "arXiv abstract page (26 or 27 December 2026)"
    how = how.replace("V-web", "web")
    rows.append((key, title, kind, how, key in cited))
assert set(cited) <= {r[0] for r in rows}, set(cited) - {r[0] for r in rows}
used = [r for r in rows if r[4]]
from collections import Counter
count = Counter(r[2].split(" (")[0] for r in used)
head = open(os.path.join(A, "scripts", "literature_head.md")).read().replace("@N@", str(len(used))).replace("@COUNT@", "; ".join(f"{v} {k}" for k, v in count.most_common()))
def line(r):
    c = CHECK[r[0]]
    check = "record opened" + (f" ({c['version']})" if c["version"] else "") if c["check"] == "opened" else "record listed under this title"
    return f"| {cited.index(r[0]) + 1} | `{r[0]}` | {r[1]} | {r[2]} | <{c['url']}> | {check} | {c['date']} | {r[3].replace('|', '/')} |"
assert set(CHECK) == set(cited), set(CHECK) ^ set(cited)
head = head.replace("@OPENED@", str(sum(c["check"] == "opened" for c in CHECK.values()))).replace("@LISTED@", str(sum(c["check"] == "listed" for c in CHECK.values())))
table = ("| No. | Key | Title | Type | Source URL | Check on this date | Date | First check |\n|---:|---|---|---|---|---|---|---|\n"
         + "\n".join(line(r) for r in sorted(used, key=lambda r: cited.index(r[0]))))
rest = "\n\n## Entries in references.bib that this version does not cite\n\n" + ", ".join(f"`{r[0]}`" for r in rows if not r[4]) + ". They stay in the file because the 26 December version cited or listed them. They do not appear in the paper.\n"
open(os.path.join(A, "VADA_REFERENCE_VERIFICATION.md"), "w").write(head + table + rest)
print(len(used), count)
