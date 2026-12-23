# Publishing Orbital inference

The [site](https://rharriszzz.github.io/orbital-inference/) is built from the
five articles, the observation note, methods, reading guide and open questions.
Edit the Markdown in the repository root.
Keep the title and repository navigation as the first two blocks. The
builder replaces that navigation with website links and generates the
contents list from second-level headings. The short landing-page
introductions live in `website/build.py`.

The live hardware calculator uses the same script and controls as `hardware.html`.
The build adds site navigation to the live page and provides an independent
copy of the original HTML for offline use. The satellite drawing is an
original schematic illustration. It does not depict a particular vehicle
or specify dimensions.

## Citations and embedded calculators

Keep `references.bib` in the order of the numbered notes in `REFERENCES.md`.
Separate entries with one blank line. Update the topic links in
`website/citations.py` when adding entries. The build parses BibTeX, creates
the linked bibliography, exports `references.ris` and generates `articles.bib`
from page titles and URLs. `CITATION.cff` describes the software.
`reading-guide.pdf` is a dated, seven-page snapshot of the literature review.
Check publication dates and citation metadata when revising an article.

The `<!-- interactive -->` marker in the manufacturing and mission notes
places the calculator on each page. `website/experiments.py` supplies model
output at build time. The two HTML fragments in this folder use the data
locally in the browser. All article text and tables remain available with
scripting disabled.

## Preview

From the repository root with Python 3.14, run the following commands.

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r website/requirements.txt
.venv/bin/python -m unittest -v
.venv/bin/python website/build.py
.venv/bin/python -m unittest discover -s website -v
.venv/bin/python -m http.server 8000 --bind 127.0.0.1 --directory dist
```

Open [the local preview](http://127.0.0.1:8000/) and check all five
chapters, figure links, tables, citation downloads and calculator presets.
The website renderer uses the pinned packages listed in requirements.txt.
The numerical calculators still use only the Python standard library.

Pushes to main run the tests and publish only the selected files in
`dist/` through GitHub Actions. Pull requests run the checks without
deploying. The Pages source in repository settings is GitHub Actions.
