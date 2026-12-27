import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from html.parser import HTMLParser
from pathlib import Path

from htmlnode import LeafNode, ParentNode, is_safe_url, text_node_to_html_node
from inline_markdown import markdown_to_html_node
from main import generate_page, validate_basepath
from textnode import TextNode, TextType

REPO_ROOT = Path(__file__).resolve().parent.parent


class TestUrlPolicy(unittest.TestCase):

	def test_safe_destinations_allowed(self):
		for url in [
			"https://www.boot.dev",
			"http://example.com/path?x=1&y=2",
			"mailto:author@example.com",
			"/blog/firewall-verification/",
			"blog/firewall-verification/",
			"./relative/page.html",
			"#section",
			"//example.com/page",
			"/images/verification-workflow.svg",
		]:
			self.assertTrue(is_safe_url(url), url)
		# Relative and root-relative destinations are also valid image sources
		self.assertTrue(is_safe_url("/images/verification-workflow.svg", "src"))
		self.assertTrue(is_safe_url("images/verification-workflow.svg", "src"))

	def test_mailto_allowed_for_links_rejected_for_images(self):
		self.assertTrue(is_safe_url("mailto:author@example.com", "href"))
		self.assertFalse(is_safe_url("mailto:author@example.com", "src"))
		link = text_node_to_html_node(TextNode("mail me", TextType.LINK, "mailto:author@example.com"))
		self.assertEqual(link.to_html(), '<a href="mailto:author@example.com">mail me</a>')
		result = markdown_to_html_node("![contact code](mailto:author@example.com)")
		self.assertEqual(result.to_html(), "<div><p>contact code</p></div>")

	def test_unsafe_destinations_rejected(self):
		for url in [
			"javascript:alert(1)",
			"JAVASCRIPT:alert(1)",
			"JaVaScRiPt:alert(1)",
			"vbscript:msgbox(1)",
			"data:text/html;base64,PHNjcmlwdD4=",
			" javascript:alert(1)",
			"java\tscript:alert(1)",
			"java\nscript:alert(1)",
			"java\\script:alert(1)",
			"file:///etc/passwd",
			"ftp://example.com/file",
			"unknown-scheme:payload",
		]:
			self.assertFalse(is_safe_url(url), url)

	def test_entity_encoded_scheme_is_rendered_harmless(self):
		# "&" is escaped to "&amp;" in attributes, so the browser decodes this
		# to a literal relative URL, never to a javascript: scheme.
		url = "&#106;avascript:alert(1)"
		self.assertTrue(is_safe_url(url))
		node = text_node_to_html_node(TextNode("click", TextType.LINK, url))
		self.assertEqual(
			node.to_html(),
			'<a href="&amp;#106;avascript:alert(1)">click</a>',
		)

	def test_unsafe_link_falls_back_to_text(self):
		node = text_node_to_html_node(TextNode("click me", TextType.LINK, "javascript:alert(1)"))
		self.assertEqual(node.to_html(), "click me")

	def test_unsafe_image_falls_back_to_alt_text(self):
		node = text_node_to_html_node(TextNode("evil pic", TextType.IMAGE, "vbscript:msgbox(1)"))
		self.assertEqual(node.to_html(), "evil pic")

	def test_markdown_unsafe_link_not_clickable(self):
		result = markdown_to_html_node("[click](javascript:x)")
		self.assertEqual(result.to_html(), "<div><p>click</p></div>")

	def test_markdown_unsafe_image_falls_back_to_alt_text(self):
		result = markdown_to_html_node("![evil pic](javascript:x)")
		self.assertEqual(result.to_html(), "<div><p>evil pic</p></div>")

	def test_markdown_mailto_image_rejected(self):
		result = markdown_to_html_node("![logo](mailto:logo@example.com)")
		self.assertEqual(result.to_html(), "<div><p>logo</p></div>")

	def test_serialization_rejects_unsafe_href_and_src(self):
		with self.assertRaises(ValueError):
			LeafNode("a", "text", {"href": "javascript:alert(1)"}).to_html()
		with self.assertRaises(ValueError):
			LeafNode("img", "", {"src": "vbscript:msgbox(1)"}).to_html()
		with self.assertRaises(ValueError):
			LeafNode("img", "", {"src": "mailto:logo@example.com"}).to_html()

	def test_markdown_link_with_parens_stays_escaped_text(self):
		# URLs containing parentheses never parse as markdown links, so the
		# raw text renders escaped and inert.
		result = markdown_to_html_node("[click](javascript:alert(1))")
		self.assertEqual(
			result.to_html(),
			"<div><p>[click](javascript:alert(1))</p></div>",
		)

	def test_markdown_query_string_ampersand_escaped_in_href(self):
		result = markdown_to_html_node("[search](https://example.com/search?q=a&b=1)")
		self.assertEqual(
			result.to_html(),
			'<div><p><a href="https://example.com/search?q=a&amp;b=1">search</a></p></div>',
		)

	def test_link_text_and_image_alt_text_escaped(self):
		result = markdown_to_html_node(
			'[<b> & "link"](https://example.com) and ![<img> & "alt"](https://example.com/i.png)'
		)
		html = result.to_html()
		self.assertIn('<a href="https://example.com">&lt;b&gt; &amp; &quot;link&quot;</a>', html)
		self.assertIn('<img src="https://example.com/i.png" alt="&lt;img&gt; &amp; &quot;alt&quot;" />', html)


class TestEscaping(unittest.TestCase):

	def test_plain_text_escapes_angle_brackets_ampersand_quotes(self):
		node = LeafNode(None, '1 < 2 & "3 > 2"')
		self.assertEqual(node.to_html(), "1 &lt; 2 &amp; &quot;3 &gt; 2&quot;")

	def test_tagged_leaf_text_escapes(self):
		node = LeafNode("p", "<script>alert(1)</script>")
		self.assertEqual(node.to_html(), "<p>&lt;script&gt;alert(1)&lt;/script&gt;</p>")

	def test_props_escape_quotes_at_attribute_boundaries(self):
		node = LeafNode("a", "text", {"href": '/x"onmouseover="alert(1)'})
		self.assertEqual(
			node.to_html(),
			'<a href="/x&quot;onmouseover=&quot;alert(1)">text</a>',
		)

	def test_raw_html_in_markdown_treated_as_text(self):
		result = markdown_to_html_node("Hello <script>alert(1)</script> world")
		html = result.to_html()
		self.assertNotIn("<script>", html)
		self.assertIn("&lt;script&gt;alert(1)&lt;/script&gt;", html)

	def test_inline_code_rendered_literal(self):
		result = markdown_to_html_node("Use `a <b> & \"c\"` here")
		self.assertEqual(
			result.to_html(),
			'<div><p>Use <code>a &lt;b&gt; &amp; &quot;c&quot;</code> here</p></div>',
		)

	def test_fenced_code_rendered_literal(self):
		markdown = '```\n<a href="/x">link</a> & <script>\n```'
		result = markdown_to_html_node(markdown)
		self.assertEqual(
			result.to_html(),
			'<div><pre><code>&lt;a href=&quot;/x&quot;&gt;link&lt;/a&gt; &amp; &lt;script&gt;</code></pre></div>',
		)

	def test_formatted_markdown_without_double_escaping(self):
		result = markdown_to_html_node("Plain <text>, **bold & <loud>**, *italic*")
		html = result.to_html()
		self.assertIn("<strong>bold &amp; &lt;loud&gt;</strong>", html)
		self.assertIn("<em>italic</em>", html)
		self.assertNotIn("&amp;lt;", html)
		self.assertNotIn("&amp;amp;", html)

	def test_nested_structure_without_double_escaping(self):
		markdown = "> Quote with **bold & <loud>** text"
		result = markdown_to_html_node(markdown)
		self.assertEqual(
			result.to_html(),
			"<div><blockquote>Quote with <strong>bold &amp; &lt;loud&gt;</strong> text</blockquote></div>",
		)


class TestPageTitleAndTemplate(unittest.TestCase):

	def test_title_escaped_and_placeholders_not_recursive(self):
		with tempfile.TemporaryDirectory() as directory:
			root = Path(directory)
			(root / "in.md").write_text(
				'# Bad <title> & "{{ Content }}" placeholder\n\nBody text.\n',
				encoding="utf-8",
			)
			(root / "template.html").write_text(
				"<title>{{ Title }}</title><body>{{ Content }}</body>",
				encoding="utf-8",
			)
			dest = root / "out" / "page.html"
			generate_page(str(root / "in.md"), str(root / "template.html"), str(dest), "/")
			html = dest.read_text(encoding="utf-8")
			self.assertIn("<title>Bad &lt;title&gt; &amp; &quot;{{ Content }}&quot; placeholder</title>", html)
			# Title appears escaped in <title> and in the rendered <h1>; no recursion
			self.assertEqual(html.count("Bad &lt;title&gt;"), 2)
			self.assertIn(
				"<body><div><h1>Bad &lt;title&gt; &amp; &quot;{{ Content }}&quot; placeholder</h1><p>Body text.</p></div></body>",
				html,
			)


class TestBasepath(unittest.TestCase):

	def test_valid_basepaths_accepted(self):
		for basepath in ["/", "/site_generator/", "/a/b/c/"]:
			self.assertEqual(validate_basepath(basepath), basepath)

	def test_invalid_basepaths_rejected(self):
		for basepath in [
			"",
			"site_generator",
			"/site_generator",
			"site_generator/",
			"//double//slash/",
			"/../etc/",
			"/a/../b/",
			'/wi"th"quote/',
			"/wi th space/",
			"/back\\slash/",
			"/angle<bracket/",
		]:
			with self.assertRaises(ValueError, msg=basepath):
				validate_basepath(basepath)

	def test_empty_basepath_rejected(self):
		with self.assertRaises(ValueError):
			validate_basepath("")

	def test_basepath_rewrite_scoped_to_root_relative_attributes(self):
		with tempfile.TemporaryDirectory() as directory:
			root = Path(directory)
			(root / "in.md").write_text(
				'# Demo\n\n# Home\n\n[Home](/contact)\n\nExample `href="/not/rewritten"` stays literal:\n\n```\n<a href="/code/untouched" src="/also/untouched">\n```\n\n[external](https://example.com/path) [fragment](#anchor) [plain](relative/page)\n',
				encoding="utf-8",
			)
			(root / "template.html").write_text(
				'<link href="/index.css"><title>{{ Title }}</title>{{ Content }}<img src="/images/logo.png">',
				encoding="utf-8",
			)
			dest = root / "out" / "page.html"
			generate_page(str(root / "in.md"), str(root / "template.html"), str(dest), "/site_generator/")
			html = dest.read_text(encoding="utf-8")
			self.assertIn('<link href="/site_generator/index.css">', html)
			self.assertIn('<img src="/site_generator/images/logo.png">', html)
			self.assertIn('<a href="/site_generator/contact">', html)
			self.assertIn('href=&quot;/not/rewritten&quot;', html)
			self.assertIn('&lt;a href=&quot;/code/untouched&quot; src=&quot;/also/untouched&quot;&gt;', html)
			self.assertIn('<a href="https://example.com/path">external</a>', html)
			self.assertIn('<a href="#anchor">fragment</a>', html)
			self.assertIn('<a href="relative/page">plain</a>', html)

	def test_basepath_slash_is_identity(self):
		with tempfile.TemporaryDirectory() as directory:
			root = Path(directory)
			(root / "in.md").write_text("# Home\n\n[Home](/contact)\n", encoding="utf-8")
			(root / "template.html").write_text('<link href="/index.css">{{ Content }}', encoding="utf-8")
			dest = root / "out" / "page.html"
			generate_page(str(root / "in.md"), str(root / "template.html"), str(dest), "/")
			html = dest.read_text(encoding="utf-8")
			self.assertIn('<link href="/index.css">', html)
			self.assertIn('<a href="/contact">', html)

	def test_basepath_rewrite_template_boundaries(self):
		with tempfile.TemporaryDirectory() as directory:
			root = Path(directory)
			(root / "in.md").write_text(
				'# Home\n\n[link](/page)\n\nCode: `src="/inline/code"` and text href="/in/text":\n\n```\n<a href="/code/ex">\n```\n',
				encoding="utf-8",
			)
			(root / "template.html").write_text(
				'<link href="/index.css">'
				'<!-- <a href="/in/comment"> -->'
				"<div title='quoted href=\"/in/attr\" text'>"
				'<span data-href="/data">x</span>'
				'<a href="//proto.rel">proto</a>'
				'<a href="https://ext.com/x">ext</a>'
				"{{ Content }}",
				encoding="utf-8",
			)
			dest = root / "out" / "page.html"
			generate_page(str(root / "in.md"), str(root / "template.html"), str(dest), "/site_generator/")
			html = dest.read_text(encoding="utf-8")
			# Genuine root-relative attributes are rewritten
			self.assertIn('<link href="/site_generator/index.css">', html)
			self.assertIn('<a href="/site_generator/page">link</a>', html)
			# HTML comments are exempt from rewriting
			self.assertIn('<!-- <a href="/in/comment"> -->', html)
			# Attribute-like text inside another attribute's value IS rewritten:
			# rewriting is pattern-scoped, not structurally HTML-aware, so the
			# trusted template must not rely on such text staying untouched.
			self.assertIn("quoted href=\"/site_generator/in/attr\" text", html)
			# Similarly named attributes are not rewritten
			self.assertIn('<span data-href="/data">x</span>', html)
			# Escaped markdown text, inline and fenced code are not rewritten
			self.assertIn('href=&quot;/in/text&quot;', html)
			self.assertIn('src=&quot;/inline/code&quot;', html)
			self.assertIn('&lt;a href=&quot;/code/ex&quot;&gt;', html)
			# Protocol-relative and external URLs are not rewritten
			self.assertIn('<a href="//proto.rel">proto</a>', html)
			self.assertIn('<a href="https://ext.com/x">ext</a>', html)


class ArticleLinks(HTMLParser):

	def __init__(self):
		super().__init__()
		self.article_depth = 0
		self.hrefs = set()

	def handle_starttag(self, tag, attrs):
		if tag == "article":
			self.article_depth += 1
		elif self.article_depth and tag == "a":
			self.hrefs.update(value for name, value in attrs if name == "href")

	def handle_endtag(self, tag):
		if tag == "article":
			self.article_depth -= 1


class TestDemonstrationBuild(unittest.TestCase):

	url_attributes = re.compile(r'\b(href|src)="([^"]*)"')

	def test_all_demo_pages_generate_and_link_in_both_modes(self):
		expected = {
			"index.html": {"images/verification-workflow.svg"},
			"blog/firewall-verification/index.html": set(),
			"blog/network-segmentation/index.html": {"images/quill-lab-zones.svg"},
			"blog/defensive-python/index.html": set(),
			"about/index.html": set(),
		}
		with tempfile.TemporaryDirectory() as directory:
			root = Path(directory)
			for item in ["src", "content", "static", "template.html"]:
				source = REPO_ROOT / item
				target = root / item
				if source.is_dir():
					shutil.copytree(source, target)
				else:
					shutil.copy(source, target)
			for basepath, output_name, flags in [
				("/", ".preview-site", ["--preview"]),
				("/site_generator/", "docs", []),
			]:
				subprocess.run(
					[sys.executable, str(root / "src" / "main.py"), basepath, *flags],
					cwd=root,
					check=True,
					capture_output=True,
				)
				output = root / output_name
				navigation = {basepath + page.rsplit("index.html", 1)[0] for page in expected}
				for page, images in expected.items():
					with self.subTest(basepath=basepath, page=page):
						html = (output / page).read_text(encoding="utf-8")
						self.assertIn("</html>", html)
						self.assert_page_urls_safe(page, html)
						self.assertIn(f'href="{basepath}index.css" rel="stylesheet"', html)
						urls = self.url_attributes.findall(html)
						self.assertLessEqual(navigation, {url for attr, url in urls if attr == "href"})
						if page == "index.html":
							article = ArticleLinks()
							article.feed(html)
							missing = navigation - {basepath} - article.hrefs
							self.assertFalse(missing, f"Missing homepage article links: {sorted(missing)}")
						self.assertEqual(
							{url for attr, url in urls if attr == "src"},
							{basepath + image for image in images},
						)
						for _, url in urls:
							if url.startswith(("https://", "http://", "mailto:")):
								continue
							if url.startswith("#"):
								self.assertIn(f'id="{url[1:]}"', html)
								continue
							self.assertTrue(url.startswith(basepath), url)
							target = output / url[len(basepath):]
							if url.endswith("/"):
								target /= "index.html"
							self.assertTrue(target.is_file(), url)

	def assert_page_urls_safe(self, page, html):
		# Structured check: only href/src attribute values carry destinations,
		# so escaped text discussing URL schemes never fails this assertion.
		for attribute, value in self.url_attributes.findall(html):
			scheme = re.match(r"([a-zA-Z][a-zA-Z0-9+.-]*):", value)
			if scheme:
				allowed = ("http", "https", "mailto") if attribute == "href" else ("http", "https")
				self.assertIn(
					scheme.group(1).lower(),
					allowed,
					msg=f"{page}: unsafe {attribute} destination {value!r}",
				)

	def test_escaped_scheme_text_does_not_trip_url_check(self):
		with tempfile.TemporaryDirectory() as directory:
			root = Path(directory)
			(root / "in.md").write_text(
				'# Demo\n\nThis text mentions `javascript:alert(1)` and `href="/fake"` as literal code.\n',
				encoding="utf-8",
			)
			(root / "template.html").write_text("<title>{{ Title }}</title>{{ Content }}", encoding="utf-8")
			dest = root / "out" / "page.html"
			generate_page(str(root / "in.md"), str(root / "template.html"), str(dest), "/")
			html = dest.read_text(encoding="utf-8")
			self.assert_page_urls_safe("page.html", html)
			self.assertIn("<code>javascript:alert(1)</code>", html)
			self.assertIn('href=&quot;/fake&quot;', html)
if __name__ == "__main__":
	unittest.main()
