# Static Site Generator

![Illustrated vintage workstation showing Markdown transforming into HTML](assets/social-preview.jpg)

**Write. Transform. Publish.**

A Python implementation of the second guided project from [Boot.dev](https://www.boot.dev/). It converts Markdown documents into HTML using a custom parser and reusable page template, copies static assets, and builds a website for local preview or GitHub Pages.

**[View the live Tolkien Fan Club demonstration](https://jontelicious.github.io/site_generator/)** · [Quick start](#quick-start) · [How it works](#how-it-works) · [Tests](#tests)

The cover is illustrative artwork, not a screenshot of the running generator or live website.

## Quick start

Requires Git, Python 3 and Bash. From a terminal:

```sh
git clone https://github.com/Jontelicious/site_generator.git
cd site_generator
bash main.sh
```

Open <http://127.0.0.1:8888/> to view the generated website. Stop the local server with Ctrl+C. The preview listens only on loopback and writes to the ignored `.preview-site/` directory, leaving the deployable `docs/` output intact.

## How it works

```text
content/ (Markdown) ──> parser ──> HTML nodes ──> template.html ──> generated pages
static/ (CSS, images) ──────────────────────────────────────────> copied assets
```

1. Write Markdown pages in `content/`. Each page needs a level-one heading (`# Title`) for its HTML title.
2. The generator recursively converts `.md` files into HTML, preserving their relative directory structure.
3. The generator inserts page titles and rendered content into `template.html` and rewrites root-relative `href` and `src` references for the chosen base path.
4. Static assets are copied from `static/` into the output directory.

The custom parser supports common Markdown elements, including headings, paragraphs, lists, quotations, fenced code blocks, links and images. It is an educational implementation rather than a full CommonMark-compatible parser.

## Build and preview

| Command | Output | Purpose |
| --- | --- | --- |
| `bash main.sh` | `.preview-site/` | Build and serve a local preview using root-based links |
| `bash build.sh` | `docs/` | Build the deployable site using `/site_generator/` links |
| `bash test.sh` | Terminal output | Run the unittest suite |

Both build modes replace their respective output directory. Keep source content and assets in `content/` and `static/`, not in the generated directories. Building `docs/` does not itself publish changes to GitHub.

## Implementation

| File or directory | Responsibility |
| --- | --- |
| [`src/main.py`](src/main.py) | Recursive generation, templating, asset copying and base paths |
| [`src/inline_markdown.py`](src/inline_markdown.py) | Markdown parsing and conversion |
| [`src/htmlnode.py`](src/htmlnode.py) | HTML node rendering |
| [`src/textnode.py`](src/textnode.py) | Text node representation |
| [`template.html`](template.html) | Reusable HTML page template |
| [`content/`](content/) | Markdown source documents |
| [`static/`](static/) | Static source assets |
| [`docs/`](docs/) | Generated deployment output |

## Tests

Run from the repository root:

```sh
bash test.sh
```

The existing [build-output regression test](src/test_build_output.py) verifies that a local preview leaves the deployed HTML unchanged and uses a different link base path.

## Scope and limitations

This is a guided learning project, not a production-ready publishing framework. Use trusted Markdown, templates and assets: the renderer does not provide comprehensive HTML escaping or sanitization for untrusted input. Review generated pages before publishing. The Tolkien Fan Club site is retained as a demonstration of the generator's output.

Part of my [GitHub project collection](https://github.com/Jontelicious).
