#!/usr/bin/env python3
"""Check the compiled paper as a document: references, labels, numbering, fonts, links, metadata. Needs the .log of build.sh and poppler."""
import os, re, subprocess, sys

A = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."); N = os.path.join(A, "VADA_FLAGSHIP_PREPRINT_V1_FINAL")
read = lambda e: open(N + e, errors="replace").read(); tool = lambda *c: subprocess.run(c, capture_output=True, text=True, check=True).stdout
tex, log, bbl = re.sub(r"(?<!\\)%.*", "", read(".tex")), read(".log"), read(".bbl"); results = []
def check(what, ok, detail=""): results.append(bool(ok)); print(f"{'ok  ' if ok else 'FAIL'}  {what}" + (f": {detail}" if detail != "" else ""))

words = tool("pdftotext", "-layout", N + ".pdf", "-"); pages = int(re.search(r"Pages:\s+(\d+)", tool("pdfinfo", N + ".pdf"))[1])
check("the last compilation succeeded", "Output written on" in log and "Fatal error" not in log); check("no undefined or repeated reference, citation or label", not re.search(r"undefined|multiply", log)); check("no question mark in place of a number", "??" not in words)
cites = {k.strip() for m in re.findall(r"\\cite\w*(?:\[[^]]*\])?\{([^}]*)\}", tex) for k in m.split(",")}; items = re.findall(r"\\bibitem\{(.*?)\}", bbl)
check("every citation is in the bibliography, and the reverse", cites == set(items) and len(items) == len(set(items)), len(items))
labels = re.findall(r"\\label\{(.*?)\}", tex); refs = {k.strip() for m in re.findall(r"\\(?:eq|page|auto|c|C)?ref\{([^}]*)\}", tex) for k in m.split(",")}
check("labels are unique and every reference has one", len(labels) == len(set(labels)) and refs <= set(labels))
floats = [l for l in labels if l.startswith(("fig:", "tab:"))]; check("every figure and table is mentioned in the text", not set(floats) - refs, ", ".join(sorted(set(floats) - refs)) or len(floats))
n = lambda kind: len(re.findall(r"\\begin\{%s\}" % kind, tex)); caps = lambda k: sorted({int(x) for x in re.findall(rf"^\s*{k} (\d+):", words, re.M)})
for kind, name in (("figure", "Figure"), ("table", "Table")): check(f"{name} captions are numbered without a gap", caps(name) == list(range(1, n(kind) + 1)), n(kind))
fonts = [l.split() for l in tool("pdffonts", N + ".pdf").splitlines()[2:]]; check("all fonts are embedded, none is a bitmap", all(f[-5] == "yes" for f in fonts) and not any("Type 3" in " ".join(f) for f in fonts), len(fonts))
over = [float(x) for x in re.findall(r"Overfull \\hbox \(([\d.]+)pt", log)]; check("no line runs over by more than 5 points", all(x <= 5 for x in over), over)
urls = sorted({m.replace("\\_", "_") for m in re.findall(r"\\url\{([^}]*)\}", tex + bbl)}); check("links are https", all(u.startswith("https://") for u in urls), len(urls))
own = re.findall(r"github\.com/(?!en/)[\w./-]+|zenodo|osf\.io", tex); check("the paper names one address for its artifacts", own == ["github.com/cjchukwuka2324/vada-preprint"], own)
abstract = " ".join(open(os.path.join(A, "release", "abstract.txt")).read().split()); flat = lambda s: re.sub(r"[^a-z0-9]", "", s.replace("ﬁ", "fi").replace("ﬂ", "fl").replace("ﬀ", "ff").replace("ﬃ", "ffi").lower())
check("the plain abstract is the abstract in the PDF", flat(abstract) in flat(words) and len(abstract) <= 1920, f"{len(abstract)} characters")
meta = open(os.path.join(A, "VADA_ARXIV_METADATA.md")).read(); check("page, figure and table counts in the arXiv details are right", f"{pages} pages, {n('figure')} figures, {n('table')} tables" in meta, pages)
print(f"{sum(results)} of {len(results)} checks pass"); print("Links to open by hand:", *urls); sys.exit(not all(results))
