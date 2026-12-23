"""Convert the public BibTeX bibliography into website citations and RIS."""
from html import escape
from pathlib import Path

import bibtexparser
from bibtexparser.customization import getnames
import rispy


# The numbers are shared with the printed reading guide.
TOPICS = {
    "radiation-and-memory": (1, 2, 3, 4),
    "power-and-cooling-costs": (5, 6, 7),
    "hotter-computers": (8, 9, 22),
    "workloads-in-orbit": (10, 11, 12, 13),
    "serving-conversations": (14, 15, 16, 17),
    "public-claims-and-emissions": (18, 19, 20, 21),
    "manufacturing-sources": (23, 24, 25, 26),
}


def connect_topics(prose):
    for anchor, numbers in TOPICS.items():
        links = " · ".join(f'<a href="#ref-{n}">{n}</a>' for n in numbers)
        heading = f'<h2 id="{anchor}">'
        start = prose.index(heading)
        end = prose.index("</h2>", start) + len("</h2>")
        prose = prose[:end] + f'<p class="records">Citation records &nbsp; {links}</p>' + prose[end:]
    return prose


class PlainRIS(rispy.RisWriter):
    def set_header(self, count):
        return ""  # Start each record with TY, without a sequence number.


def sources(path: Path):
    raw = path.read_text(encoding="utf-8")
    records = bibtexparser.loads(raw).entries
    blocks = raw.strip().split("\n\n")
    if len(records) != len(blocks) or len(set(r["ID"] for r in records)) != len(records):
        raise ValueError("Use one unique reference per block, separated by a blank line")
    rows, items = [], []
    topic = {n: slug for slug, numbers in TOPICS.items() for n in numbers}
    for i, (r, bib) in enumerate(zip(records, blocks), 1):
        if not bib.startswith(f'@{r["ENTRYTYPE"]}{{{r["ID"]},'):
            raise ValueError(f"Check BibTeX record {i}")
        rows.append(ris_entry(r))
        title = escape(r["title"].strip("{}"))
        link = f'<a href="{escape(r["url"])}">Open source ↗</a>'
        if "doi" in r:
            doi = escape(r["doi"])
            link += f' · <a href="https://doi.org/{doi}">DOI {doi}</a>'
        venue = rows[-1].get("journal_name") or rows[-1].get("secondary_title") or r.get("institution")
        items.append(f"""<details id="ref-{i}"><summary>{i} · {title}</summary>
<p>{escape(r['author'].strip('{}'))} ({r['year']}). {escape(venue)}.</p>
<p>{link} · <a href="#{topic[i]}">Back to the analysis ↑</a></p><pre><code>{escape(bib)}</code></pre></details>""")
    index = '<h2 id="bibliography">Bibliography</h2><p>Expand a title for its authors, source and BibTeX record.</p>'
    return index + "".join(items), rispy.dumps(rows, implementation=PlainRIS)


def ris_entry(r):
    kind = {"article": "JOUR", "techreport": "RPRT", "inproceedings": "CPAPER",
            "misc": "GEN"}[r["ENTRYTYPE"]]
    author = r["author"]
    names = ([author.strip("{}")] if author.startswith("{")
             else getnames(author.split(" and ")))
    row = {"type_of_reference": kind, "id": r["ID"], "authors": names,
           "title": r["title"].strip("{}"), "year": r["year"], "urls": [r["url"]]}
    for key in ("doi", "volume", "number"):
        if key in r:
            row[key] = r[key]
    if "pages" in r:
        row["start_page"], _, end = r["pages"].partition("--")
        if end:
            row["end_page"] = end
    if "journal" in r:
        row["journal_name"] = r["journal"].replace(r"\&", "&")
    if "institution" in r:
        row["publisher"] = r["institution"]
    if "booktitle" in r or "howpublished" in r:
        row["secondary_title"] = r.get("booktitle") or r["howpublished"]
    notes = [r[k] for k in ("note", "type") if k in r]
    if "eprint" in r:
        notes.append("arXiv:" + r["eprint"])
    if notes:
        row["notes"] = notes
    return row


def article_bib(page, title, site):
    key = page.removesuffix(".html").title().replace("-", "")
    return f"""@misc{{Harris2026{key},
  author = {{Harris, Richard}},
  title = {{{{{title}}}}},
  year = {{2026}},
  month = dec,
  howpublished = {{Orbital Inference}},
  url = {{{site}{page}}}
}}"""
