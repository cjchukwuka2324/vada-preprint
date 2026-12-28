#!/usr/bin/env python3
"""Write ../references.bib from the 26 December bibliography, with the corrections in VADA_REFERENCE_VERIFICATION.md.

Kept as a script so that every change to a reference can be read and rerun. The historical file is never changed.
"""
import os, re
HERE = os.path.dirname(os.path.abspath(__file__))
src = open(os.path.join(HERE, "..", "historical", "2026-12-26", "references.bib")).read()


def entry(key):
    m = re.search(r"@\w+\{" + key + r",", src)
    i, depth = m.start(), 0
    for j in range(i, len(src)):
        depth += {"{": 1, "}": -1}.get(src[j], 0)
        if depth == 0 and src[j] == "}":
            return src[i:j + 1]


def sub(key, old, new):
    global src
    e = entry(key)
    assert e.count(old) == 1, (key, old)
    src = src.replace(e, e.replace(old, new))


def add(key, fields):
    """Add fields before the closing brace of an entry."""
    global src
    e = entry(key)
    src = src.replace(e, e[:-1].rstrip().rstrip(",") + ",\n  " + fields + "}")


sub("wang2026consensus", "{Position: Scaling", "{Scaling")
sub("sharma2026", "{{ContextCov}: Bridging the Gap Between Developer Intent and Autonomous Agent Execution}", "{{ContextCov}: Deriving and Enforcing Executable Constraints from Agent Instruction Files}")
sub("dente2026", "howpublished = {arXiv:2605.06445}", "howpublished = {Conference on Language Modeling (COLM); arXiv:2605.06445}")
sub("yu2026habituation", "howpublished = {arXiv:2606.22721}", "howpublished = {Accepted at the KDD 2026 Workshop on Agentic Software Engineering; arXiv:2606.22721}")
sub("islam2025", "Uddin, Md Sharif and Aowal, Ashik", "Aowal, Ashik and Uddin, Md Sharif")
sub("bashi2026", "{Bashi, Adam Manji}", "{Manji, Adam}")
add("bishop1996", "pages={131--152}")
add("gotel1994", "pages = {94--101}, doi = {10.1109/ICRE.1994.292398}")
add("buchgeher2023", "volume = {11}, pages = {63725--63740}")
add("wen2019", "pages = {53--64}, doi = {10.1109/ICPC.2019.00019}")
add("servant2017", "pages = {746--757}, doi = {10.1109/ICSE.2017.74}")
add("jodavi2022", "pages = {183--195}, doi = {10.1145/3540250.3549079}")
add("cutler2024", "pages = {670--697}")
add("chow1970", "doi = {10.1109/TIT.1970.1054406}")

src += """
% ---- Added 2026-12-27 (nearby work found while verifying the references) ----
% verified: V-web (paper text)
@misc{sheikh2026,
  author = {Sheikh, Rayaan},
  title = {Same Stale Fact, Different Carrier: Where Outdated Repository Context Misleads Coding Agents},
  year = {2026}, howpublished = {arXiv:2612.33355}}

% verified: V-web (arXiv abstract page)
@misc{mehtiyev2026,
  author = {Mehtiyev, Tural and Tadesse, Biruk and Arkoh, Lawrence and Assun{\\c c}{\\~a}o, Wesley},
  title = {When Instruction Files Go Stale: Documentation Debt and Hidden Cost in Coding Agents}, year = {2026}, howpublished = {arXiv:2611.09802}}

% verified: V-web (arXiv abstract page)
@misc{sghaier2026,
  author = {Ben Sghaier, Oussama and Delcourt, Kebin and Sahraoui, Houari},
  title = {Do {LLMs} and Coding Agents Know What to Ignore? An Empirical Study of Restricted and Outdated Information}, year = {2026}, howpublished = {arXiv:2612.34047}}

% verified: V-web (arXiv abstract page)
@misc{gloaguen2026,
  author = {Gloaguen, Thibaud and M{\\"u}ndler, Niels and M{\\"u}ller, Mark and Raychev, Veselin and Vechev, Martin},
  title = {Coding Agents Don't Know When to Act}, year = {2026}, howpublished = {arXiv:2605.07769}}

% verified: V-web (arXiv abstract page)
@misc{kodathala2026,
  author = {Kodathala, Sai Varun and Pollishetty, Prashanth and Cargill, Jaylen},
  title = {Approve What, Exactly? Effect Binding and Trusted Rendering for Agent Step-Up Authorization}, year = {2026}, howpublished = {arXiv:2610.21063}}

% verified: V-web (arXiv abstract page)
@misc{zhang2026outcomes,
  author = {Zhang, Haoran and Zhang, Hengtong and Liang, Zhiyu and Yan, Yu and Zuo, Decheng and Wang, Hongzhi},
  title = {Beyond Approved Actions: Runtime Validation of Persistent Outcomes in Agent Workflows}, year = {2026}, howpublished = {arXiv:2609.31301}}
"""
# plain.bst lowercases the word after a question mark, so protect it.
src = re.sub(r"(title\s*=\s*\{.*?\?(?:'')? )([A-Z])", r"\1{\2}", src)
open(os.path.join(HERE, "..", "references.bib"), "w").write(src)
print(src.count("\n@"), "entries")
