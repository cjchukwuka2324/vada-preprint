"""Read VADA_FLAGSHIP_PREPRINT_V1_FINAL.tex as plain sentences with their section, for the claim ledger and its audit."""
import os, re

TEX = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "VADA_FLAGSHIP_PREPRINT_V1_FINAL.tex")
STOP = re.compile(r"(?<=[.?!])\s+(?=[A-Z(`])")


def plain(s):
    """Text as a reader sees it, near enough: no markup, one space between words."""
    for a, b in (("\\NStudies{}", "eight"), ("\\NStudies", "eight"), ("\\NSessions{}", "7,008"), ("\\NSessions", "7,008"), ("\\pp\\ ", " pp "), ("\\pp", " pp"), ("\\,", ""), ("\\%", "%"), ("\\ ", " "), ("~", " "),
                 ("\\times", "x"), ("\\le", "<="), ("\\#", "#"), ("\\_", "_"), ("{,}", ","), ("``", '"'), ("''", '"'), ("--", "-"), ("\\dagger", "")):
        s = s.replace(a, b)
    s = re.sub(r"\\(?:cite|label)\{[^}]*\}", "", s)
    s = re.sub(r"\\ref\{([^}]*)\}", r"[\1]", s)
    s = re.sub(r"\\textsc\{([^}]*)\}", lambda m: m[1].upper(), s)
    s = re.sub(r"\\(?:footnotesize|small|centering|quad|bigskip|medskip|par)\b", "", s).replace("[\\ldots]", "[...]").replace("\\ldots", "...")
    s = re.sub(r"\\(?:textbf|emph|textit|texttt|textsuperscript|paragraph|mathrm|text)\b", "", s)
    s = re.sub(r"\$([^$]*)\$", r"\1", s).replace("{", "").replace("}", "")
    return re.sub(r"\s+([.,;:])", r"\1", re.sub(r"\s+", " ", s)).strip()


def sections():
    """[(location, plain text)] for the prose; tables, figures and display math are listed apart."""
    body = "\n".join(l for l in open(TEX) if not l.lstrip().startswith("%")).split("\\begin{document}")[1].split("\\bibliographystyle")[0:]
    body = "\n".join(body)
    body = body.replace("\\begin{abstract}", "\\section*{Abstract}").replace("\\end{abstract}", "\\section*{Keywords}").replace("\\appendix", "\\APPENDIX")
    out, floats, n, app = [], [], [0, 0], False
    where = "Front matter"
    for part in re.split(r"(?=\\(?:sub)?section\*?\{|\\APPENDIX)", body):
        m = re.match(r"\\(sub)?section(\*?)\{([^}]*(?:\{[^}]*\}[^}]*)*)\}", part)
        if part.startswith("\\APPENDIX"):
            app, n = True, [0, 0]
        if m:
            if m[2]:
                where = plain(m[3])
            else:
                n = [n[0], n[1] + 1] if m[1] else [n[0] + 1, 0]
                top = chr(64 + n[0]) if app else str(n[0])
                where = f"Section {top}{'.' + str(n[1]) if m[1] else ''}, {plain(m[3])}"
            part = part[m.end():]
        for f in re.findall(r"\\begin\{(?:table|figure)\}.*?\\end\{(?:table|figure)\}", part, re.S):
            floats.append((where, plain(re.search(r"\\caption\{(.*)\}\\label", f, re.S)[1]), plain(f)))
        part = re.sub(r"\\begin\{(?:table|figure)\}.*?\\end\{(?:table|figure)\}", " ", part, flags=re.S)
        part = re.sub(r"\\(?:begin|end)\{[^}]*\}(?:\[[^\]]*\])?|\\item(?:\[[^\]]*\])?|\\itemsep\w*|\\noindent", " ", part)
        out.append((where, plain(part)))
    return out, floats


def sentences(text):
    return [s for s in STOP.split(text) if s]
