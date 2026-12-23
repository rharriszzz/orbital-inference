# Publishing Orbital inference

The [site](https://rharriszzz.github.io/orbital-inference/) is built from the
four articles and METHODS.md. Edit the Markdown in the repository root.
Keep the title and repository navigation as the first two blocks. The
builder replaces that navigation with website links and generates the
contents list from second-level headings. The short landing-page
introductions live in `website/build.py`.

The live calculator uses the same script and controls as `hardware.html`.
The build adds site navigation to the live page and provides an independent
copy of the original HTML for offline use. The satellite drawing is an
original schematic illustration. It does not depict a particular vehicle
or specify dimensions.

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

Open [the local preview](http://127.0.0.1:8000/) and check all four
chapters, figure links, tables, the calculator presets and the download.
The website renderer uses the pinned packages listed in requirements.txt.
The numerical calculators still use only the Python standard library.

Pushes to main run the tests and publish only the selected files in
`dist/` through GitHub Actions. Pull requests run the checks without
deploying. The Pages source in repository settings is GitHub Actions.
