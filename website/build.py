"""Build the GitHub Pages site from the public articles and selected assets."""
from html import escape
from pathlib import Path
import re
import shutil

from markdown_it import MarkdownIt

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
SITE = "https://rharriszzz.github.io/orbital-inference/"
REPO = "https://github.com/rharriszzz/orbital-inference"
CHAPTERS = [
    ("README.md", "cost.html", "Cost per useful hour",
     "Halving the launch price saves about 5% of the total cost. How long do the computers have to last?"),
    ("POWER.md", "power.html", "Power and cooling",
     "Size a radiator for 175 kW of computing, then see what happens when the satellite flies into shadow."),
    ("WORKLOADS.md", "workloads.html", "Training or inference?",
     "A text request takes a few kilobytes. A training update can take hundreds of gigabytes. Which jobs work best in orbit?"),
    ("HARDWARE.md", "space-hardware.html", "Space hardware",
     "A custom chip runs hotter and lasts longer. How much speed can it give up before a standard computer wins?"),
]
METHODS = ("METHODS.md", "methods.html", "Methods and sources",
           "Trace the hardware assumptions, power prices and equations behind the cost comparison.")
PAGES = CHAPTERS + [METHODS]
DEST = {source: page for source, page, *_ in PAGES}
CHARTS = ("cost.svg", "sunlight.svg", "bandwidth.svg", "hardware.svg")
ASSETS = ("style.css", "orbit.svg", "mark.svg")
MARKDOWN = MarkdownIt("commonmark", {"html": True}).enable("table")


def header():
    return f"""<a class="skip" href="#main">Skip to content</a>
<header class="mast"><div class="wrap">
<a class="brand" href="./"><img src="mark.svg" width="36" height="36" alt="">Orbital inference</a>
<nav aria-label="Site"><a href="./#series">Articles</a><a href="methods.html">Methods</a>
<a href="hardware.html">Calculator</a><a href="{REPO}">GitHub ↗</a></nav>
</div></header>"""


def footer():
    return f"""<footer class="end"><div class="wrap">
<a href="https://rharriszzz.github.io/">Richard Harris · All projects ↗</a>
<a href="cost.html#three-videos">Video guide</a>
<a href="methods.html">Assumptions and sources</a><a href="{REPO}">Source code ↗</a>
</div></footer>"""


def document(page, title, description, content):
    url = SITE + (page if page != "index.html" else "")
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{escape(title)} · Orbital inference</title>
<meta name="description" content="{escape(description)}">
<meta name="theme-color" content="#091b2e">
<link rel="canonical" href="{url}">
<meta property="og:title" content="{escape(title)}">
<meta property="og:description" content="{escape(description)}">
<meta property="og:url" content="{url}">
<link rel="icon" href="mark.svg" type="image/svg+xml">
<link rel="stylesheet" href="style.css">
</head>
<body>
{header()}
<main id="main">{content}</main>
{footer()}
</body>
</html>
"""


def home():
    cards = []
    for number, (_, url, label, summary) in enumerate(CHAPTERS, 1):
        cards.append(f"""<a class="chapter" href="{url}">
<span class="eyebrow">Part 0{number}</span><h3>{label} <span aria-hidden="true">↗</span></h3>
<p>{escape(summary)}</p></a>""")
    content = f"""
<section class="cover"><div class="wrap">
<div class="intro"><p class="eyebrow">A study by Richard Harris</p>
<h1>Could AI cost <em>less in orbit?</em></h1>
<p>Take one computer, give it five years in space and count the answers it can sell.
What would it take to beat a data center on Earth?</p>
<div class="actions"><a class="button" href="cost.html">Read part one <span aria-hidden="true">→</span></a>
<a class="text" href="hardware.html">Try the calculator</a></div></div>
<img class="spacecraft" src="orbit.svg" width="960" height="600" alt="Concept illustration of a satellite with solar arrays and radiators crossing Earth's curved horizon.">
</div></section>
<section class="wrap series" id="series" aria-labelledby="contents">
<div class="section-title"><h2 id="contents">The four articles</h2>
<a href="cost.html#three-videos">Three videos to watch →</a></div>
<div class="chapters">{''.join(cards)}</div>
</section>
<section class="wrap experiment"><div><p class="eyebrow">Try the comparison</p>
<h2>Which computer would you fly?</h2>
<p>A custom machine can shrink its radiator, but it may answer fewer questions per second.
Change the inputs to see where the cheaper option changes.</p>
<a class="button" href="hardware.html">Open calculator →</a>
</div><a class="preview" href="hardware.svg"><img src="hardware.svg" alt="Break-even premiums for two radiator temperatures. Open full-size chart." width="1000" height="520"></a></section>
<div class="wrap note">These scenarios use hypothetical prices and failure rates. The
<a href="methods.html">methods</a> distinguish design specifications from modeling assumptions.
This independent analysis and its code were developed with AI assistance.</div>
"""
    return document("index.html", "Could AI cost less in orbit?",
                    "Four articles and a calculator comparing the cost of running AI in orbit and on Earth.", content)


def local_url(url):
    if url.startswith(SITE):
        return url[len(SITE):] or "./"
    if url in DEST:
        return DEST[url]
    if url.endswith(".py"):
        return f"{REPO}/blob/main/{url}"
    return url


def article(entry):
    source, page, label, description = entry
    text = (ROOT / source).read_text(encoding="utf-8")
    title, navigation, body = text.split("\n\n", 2)
    if not title.startswith("# ") or "](" not in navigation:
        raise ValueError(f"Review the article heading and navigation in {source}")
    title = title[2:]
    body = body.split("\n**Next** ·")[0]
    body = re.sub(r"^\[Read the series online\].*\n", "", body)
    tokens = MARKDOWN.parse(body)
    sections = []
    for i, token in enumerate(tokens):
        if token.type == "heading_open" and token.tag == "h2":
            name = tokens[i + 1].content
            anchor = re.sub("[^a-z0-9]+", "-", name.lower()).strip("-")
            token.attrSet("id", anchor)
            sections.append(f'<a href="#{anchor}">{escape(name)}</a>')
        for child in token.children or []:
            if child.type == "link_open":
                child.attrSet("href", local_url(child.attrGet("href")))
    prose = MARKDOWN.renderer.render(tokens, MARKDOWN.options, {})
    prose = prose.replace("<table>", '<div class="scroll" tabindex="0" role="region" aria-label="Data table"><table>')
    prose = prose.replace("</table>", "</table></div>")
    prose = re.sub(r'<p>(<img src="([^"]+\.svg)"[^>]+>)</p>',
                   r'<figure><a href="\2">\1</a><figcaption>Open chart at full size ↗</figcaption></figure>', prose)
    if entry == METHODS:
        kicker = "Methods and sources"
        next_page = CHAPTERS[0]
        previous = CHAPTERS[-1]
    else:
        index = CHAPTERS.index(entry)
        kicker = f"Part 0{index + 1} / {label}"
        previous = CHAPTERS[index - 1] if index else None
        next_page = PAGES[index + 1]
    before = (f'<a href="{previous[1]}">← {previous[2]}</a>' if previous else
              '<a href="./#series">← All articles</a>')
    cta = '<a class="button" href="hardware.html">Try the calculator →</a>' if source == "HARDWARE.md" else ""
    content = f"""
<div class="reading wrap">
<aside><nav aria-label="On this page"><div class="eyebrow">On this page</div>
{''.join(sections)}
<a class="source" href="{REPO}/blob/main/{source}">View on GitHub ↗</a></nav></aside>
<article><div class="eyebrow">{kicker}</div>
<h1>{escape(title)}</h1>
{cta}
<div class="prose">{prose}</div>
<nav class="next" aria-label="Continue reading">{before}<a href="{next_page[1]}">{next_page[2]} →</a></nav>
</article></div>"""
    return document(page, title, description, content)


def calculator():
    # Keep the standalone download self-contained. Add site navigation only in dist.
    html = (ROOT / "hardware.html").read_text(encoding="utf-8")
    prefix = f"""<link rel="canonical" href="{SITE}hardware.html">
<link rel="icon" href="mark.svg" type="image/svg+xml">
<link rel="stylesheet" href="style.css">
<body class="calculator">
{header()}
<main id="main">"""
    return html.replace("<main>", prefix, 1).replace("</main>", """<p class="return">
<a href="space-hardware.html">← Read the hardware article</a> ·
<a href="calculator-offline.html" download>Save the calculator for offline use</a></p></main>""", 1).replace(
        "</html>", footer() + "\n</body>\n</html>")


def build(output):
    pages = {"index.html": home(), "hardware.html": calculator(),
             "calculator-offline.html": (ROOT / "hardware.html").read_text(encoding="utf-8")}
    pages.update({entry[1]: article(entry) for entry in PAGES})
    output.mkdir(exist_ok=True)
    allowed = set(pages) | set(CHARTS) | set(ASSETS)
    if output.is_symlink() or any(p.is_symlink() or p.name not in allowed for p in output.iterdir()):
        raise ValueError("Build into an empty folder or an existing Pages build")
    for name, html in pages.items():
        (output / name).write_text(html, encoding="utf-8")
    for folder, names in ((ROOT, CHARTS), (HERE, ASSETS)):
        for name in names:
            if (folder / name).is_symlink():
                raise ValueError(f"Unexpected symlink for {name}")
            shutil.copyfile(folder / name, output / name)
    print(f"Built {len(pages)} pages and {len(allowed)-len(pages)} assets.")


if __name__ == "__main__":
    build(ROOT / "dist")
