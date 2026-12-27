# Static Site Generator

![Illustrated vintage workstation showing Markdown transforming into HTML](assets/social-preview.jpg)

**Write. Transform. Publish.**

A Python implementation of the second guided project from [Boot.dev](https://www.boot.dev/). It converts Markdown documents into HTML using a custom parser and reusable page template, copies static assets, and builds a website for local preview or GitHub Pages.

**[Live website on GitHub Pages](https://jontelicious.github.io/site_generator/)** · [Quick start](#quick-start) · [How it works](#how-it-works) · [Tests](#tests)

**Bastion Technical Journal** is the original demonstration in this source tree. It showcases the generator with defensive engineering articles and synthetic lab examples. Use the local preview below to see the current source; the live website serves the last published build.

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

## Rendering security

The renderer escapes all Markdown-derived text when it is serialized to HTML, using Python's standard-library `html` module:

- Plain text and formatted text (bold, italic, inline code, headings, lists, quotes, code blocks) escape `<`, `>`, `&`, `"` and `'`, so raw HTML in Markdown and code examples render as literal text instead of executable markup.
- Attribute values (`href`, `src`, `alt`) are escaped, including quotation marks, so a value cannot break out of its attribute.
- The page title is escaped before it is inserted into the template. Template placeholders are substituted in a single pass, so a title or document containing literal `{{ Title }}` or `{{ Content }}` text cannot trigger recursive substitution.
- Raw node values (for example via `to_dict()`) remain unescaped; escaping happens only at HTML serialization time.
- Markdown link and image destinations are checked against an explicit URL policy (below); rejected destinations are rendered as inert plain text — a rejected link becomes its link text and a rejected image becomes its alternative text. `mailto:` is accepted for links but rejected for image sources.

### URL policy

| Destination | Handling |
| --- | --- |
| `http://` and `https://` | Allowed for links and images |
| `mailto:` | Allowed for links (`href`); rejected for image sources (`src`) |
| Relative paths, root-relative paths (`/...`), protocol-relative (`//...`) and fragments (`#...`) | Allowed |
| Any other scheme, including `javascript:`, `vbscript:`, `data:` and `file:` | Rejected: rendered as plain text |

The scheme check ignores ASCII control characters and spaces (defeating ` java\tscript:` tricks), is case-insensitive, and rejects destinations containing backslashes. Entity-encoded schemes such as `&#106;avascript:` are neutralized because `&` is escaped to `&amp;` in the attribute, so the browser decodes them to a harmless relative URL.

### Base paths

Base paths are validated before rendering: they must start and end with `/` (for example `/` or `/site_generator/`) and must not contain whitespace, quotes, angle brackets, backslashes, control characters or `..` segments. An empty base path is rejected. `/` is the supported root-based build mode and is used by the local preview; `/site_generator/` is the deployment mode. Both modes behave as before.

Rewriting is scoped to genuine root-relative `href` and `src` attribute values: external URLs, fragments, relative paths, ordinary text and Markdown code examples are never rewritten. Protocol-relative (`//host/...`) destinations count as external and are not prefixed with the base path. Rewriting is pattern-scoped, not structurally HTML-aware: HTML comments are exempt from rewriting, but attribute-like root-relative text inside another template attribute's value may still be rewritten. `template.html` must remain trusted input; its markup and URLs written directly into it are not re-sanitized.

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

The [build-output regression test](src/test_build_output.py) verifies that a local preview leaves the deployed HTML unchanged and uses a different link base path. The [rendering-security regression tests](src/test_rendering_security.py) cover text and attribute escaping, safe and rejected URL destinations, title and placeholder handling, base-path validation and rewriting, and successful generation of every demonstration page.

## Scope and limitations

This is a guided learning project, not a production-ready publishing framework. The escaping and URL policy above harden rendering of Markdown-derived text, but they are not comprehensive HTML sanitization, not a guarantee of arbitrary untrusted-input safety and not complete XSS prevention. Keep `template.html` under trusted control: its markup and any URLs written directly into it are trusted and are not re-sanitized. Protocol-relative (`//host`) destinations are allowed and remain under the policy's scheme rules; review content before publishing untrusted material. Review generated pages before publishing.

## Attribution and licensing

This project originated as a guided learning project from [Boot.dev](https://www.boot.dev/). I wrote most of the implementation while following the course. The repository may also contain course-provided code snippets, tests and supporting functions.

Subsequent development has focused on HTML escaping, URL validation, base-path handling, separation of local preview and deployment output, and expanded rendering-security regression coverage.

The Bastion Technical Journal articles and self-contained SVG diagrams were created for this demonstration. They describe fictional infrastructure and synthetic observations rather than real security assessment findings.

No repository-wide open-source license is granted. Third-party and course-provided material remains subject to its respective rights and terms.

Part of my [GitHub project collection](https://github.com/Jontelicious).
