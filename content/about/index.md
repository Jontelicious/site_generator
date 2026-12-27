# About Bastion Technical Journal

This original demonstration is built with a Python static site generator that began as a [Boot.dev](https://www.boot.dev/) guided project. It shows what the generator can publish through a small, linked technical journal.

## How the generator works

1. Read Markdown files from `content/` and use each page's first level-one heading as its title.
2. Parse Markdown into HTML nodes and serialize them into the shared HTML template.
3. Rewrite root-relative links and asset paths for the selected base path and copy the stylesheet and images from `static/`.

The journal uses headings, paragraphs, bold and italic text, inline code, fenced code blocks, ordered and unordered lists, blockquotes, links, and images with alternative text.

## Current limits

The parser is educational and does not implement full CommonMark. It does not build tables or heading anchors, and it treats a language tag on a code fence as code text. Keep blank lines between blocks and out of fenced examples. Raw HTML in Markdown renders as text.

The generator escapes Markdown-derived HTML text and attributes and applies a URL policy. That is not comprehensive HTML sanitization or a guarantee for arbitrary untrusted input. Template markup and its URLs are trusted.

## Provenance

The articles and diagrams use original synthetic examples rather than actual security assessment findings. They do not document real infrastructure.

Browse the [generator source on GitHub](https://github.com/Jontelicious/site_generator) or return to the [journal home](/).
