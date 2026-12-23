"""Check the rendered Pages artifact. Run after website/build.py."""
from html.parser import HTMLParser
from pathlib import Path
import unittest
from urllib.parse import urlsplit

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
                        "cost.svg sunlight.svg bandwidth.svg hardware.svg style.css").split())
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
                               ("workloads", "bandwidth"), ("space-hardware", "hardware")):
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
