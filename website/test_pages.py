"""Check the rendered Pages artifact. Run after website/build.py."""
from html.parser import HTMLParser
from pathlib import Path
import unittest
from urllib.parse import urlsplit

import bibtexparser
import rispy

ROOT = Path(__file__).resolve().parents[1]
DIST = ROOT / "dist"


class Document(HTMLParser):
    def __init__(self, name):
        super().__init__()
        self.ids = []
        self.links = []
        self.pictures = []
        self.headings = 0
        self.feed((DIST / name).read_text(encoding="utf-8"))

    def handle_starttag(self, tag, attrs):
        values = dict(attrs)
        if "id" in values:
            self.ids.append(values["id"])
        if tag == "h1":
            self.headings += 1
        if tag == "img":
            self.pictures.append(values)
        for key in ["href", "src"]:
            if key in values:
                self.links.append(values[key])


class SiteTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.pages = {p.name: Document(p.name) for p in DIST.glob("*.html")}

    def test_public_files(self):
        expected = set(("index.html cost.html power.html workloads.html space-hardware.html "
                        "hardware.html methods.html calculator-offline.html mark.svg orbit.svg "
                        "cost.svg sunlight.svg bandwidth.svg hardware.svg style.css scale.svg "
                        "scale.html missions.html plans.html references.html reading-guide.pdf "
                        "articles.bib references.bib references.ris").split())
        self.assertEqual({p.name for p in DIST.iterdir()}, expected)
        for path in DIST.iterdir():
            self.assertTrue(path.is_file() and not path.is_symlink())

    def test_internal_links_and_sections(self):
        for name, doc in self.pages.items():
            with self.subTest(name=name):
                self.assertEqual(doc.headings, 1)
                self.assertEqual(len(doc.ids), len(set(doc.ids)))
                for image in doc.pictures:
                    self.assertIn("alt", image)
                for link in doc.links:
                    url = urlsplit(link)
                    if url.scheme:
                        self.assertEqual(url.scheme, "https")
                        continue
                    self.assertFalse(url.netloc)
                    target = url.path or name
                    if target == "./":
                        target = "index.html"
                    self.assertTrue((DIST / target).is_file(), (name, link))
                    if url.fragment:
                        self.assertIn(url.fragment, self.pages[target].ids)

    def test_all_chapters_feature_their_charts(self):
        for chapter, chart in (("cost", "cost"), ("power", "sunlight"),
                               ("workloads", "bandwidth"), ("space-hardware", "hardware"),
                               ("scale", "scale")):
            page = chapter + ".html"
            self.assertIn(page, self.pages["index.html"].links)
            self.assertIn(chart + ".svg", [im["src"] for im in self.pages[page].pictures])
            self.assertIn("hardware.html", self.pages[page].links)
            self.assertIn("methods.html", self.pages[page].links)

    def test_live_and_downloadable_calculator(self):
        offline = (ROOT / "hardware.html").read_text(encoding="utf-8")
        live = (DIST / "hardware.html").read_text(encoding="utf-8")
        self.assertEqual(offline, (DIST / "calculator-offline.html").read_text(encoding="utf-8"))
        self.assertEqual(offline.split("<script>")[1].split("</script>")[0],
                         live.split("<script>")[1].split("</script>")[0])
        self.assertIn("calculator-offline.html", self.pages["hardware.html"].links)
        self.assertIn("space-hardware.html", self.pages["hardware.html"].links)
        self.assertFalse(self.pages["calculator-offline.html"].links)

    def test_citation_downloads(self):
        for asset in ("reading-guide.pdf", "references.bib"):
            self.assertEqual((ROOT / asset).read_bytes(), (DIST / asset).read_bytes())
        bib = bibtexparser.loads((DIST / "references.bib").read_text(encoding="utf-8")).entries
        ris = rispy.loads((DIST / "references.ris").read_text(encoding="utf-8"))
        self.assertEqual(len(bib), 26)
        self.assertEqual(len(bib), len(ris))
        for i, (a, b) in enumerate(zip(bib, ris), 1):
            self.assertIn(f"ref-{i}", self.pages["references.html"].ids)
            self.assertEqual(a["ID"], b["id"])
            self.assertEqual(a["title"].strip("{}"), b["title"])
            self.assertEqual(a.get("doi"), b.get("doi"))
            self.assertEqual([a["url"]], b["urls"])
            self.assertEqual(len(a["author"].split(" and ")), len(b["authors"]))
        self.assertEqual(ris[0]["authors"][0], "Agüera y Arcas, Blaise")
        self.assertEqual(ris[4]["id"], "Lyu2026Orbital")
        self.assertEqual(ris[22]["doi"], "10.5281/zenodo.22698121")
        for file in ("references.ris", "references.bib", "articles.bib", "reading-guide.pdf"):
            self.assertIn(file, self.pages["references.html"].links)

    def test_each_article_has_its_own_citation(self):
        articles = bibtexparser.loads((DIST / "articles.bib").read_text(encoding="utf-8")).entries
        self.assertEqual(len({a["ID"] for a in articles}), 9)
        for entry in articles:
            page = urlsplit(entry["url"]).path.split("/")[-1]
            doc = self.pages[page]
            self.assertIn("cite", doc.ids)
            self.assertIn("articles.bib", doc.links)
            self.assertIn("references.html", doc.links)
            self.assertIn(entry["url"], doc.links)
            self.assertIn('name="citation_title"', (DIST / page).read_text(encoding="utf-8"))

    def test_embedded_calculators_and_source_files(self):
        for name, ident in (("scale.html", "production"), ("missions.html", "mission")):
            self.assertIn(ident, self.pages[name].ids)
            self.assertIn("#" + ident, self.pages[name].links)
            self.assertNotIn("/* MODEL */", (DIST / name).read_text(encoding="utf-8"))
        prefix = "https://github.com/rharriszzz/orbital-inference/blob/main/"
        for page in self.pages.values():
            for link in page.links:
                if link.startswith(prefix):
                    self.assertTrue((ROOT / link[len(prefix):]).is_file(), link)
