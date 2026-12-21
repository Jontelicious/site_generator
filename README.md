# Static Site Generator

A Python implementation of the second guided project from [Boot.dev](https://www.boot.dev/).
It renders Markdown from `content/` with `template.html` and copies assets from
`static/` into `docs/`.

Run from the repository root with Python 3 and Bash:

```sh
bash main.sh   # Rebuild docs/ and preview at http://127.0.0.1:8888/
bash build.sh  # Rebuild docs/ with links rooted at /site_generator/
bash test.sh   # Run the unittest suite
```

The loopback-only preview writes root-based links into `docs/`. Run
`bash build.sh` after previewing and before staging or publishing `docs/` to
restore the `/site_generator/` deployment links.
