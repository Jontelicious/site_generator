import unittest

from textnode import TextNode, TextType
from inline_markdown import extract_markdown_images, extract_markdown_links, markdown_to_html_node, split_nodes_image, \
	split_nodes_link, markdown_to_blocks, block_to_block_type


class TestInlineMarkdown(unittest.TestCase):

	def test_extract_markdown_images(self):
		text = "This is text with an ![image](https://i.imgur.com/zjjcJKZ.png)"
		matches = extract_markdown_images(text)
		self.assertListEqual(
			[("image", "https://i.imgur.com/zjjcJKZ.png")],
			matches,
		)

	def test_extract_markdown_images_multiple(self):
		text = (
			"This is text with a ![first](https://example.com/one.png) "
			"and ![second](https://example.com/two.jpg)"
		)
		matches = extract_markdown_images(text)
		self.assertListEqual(
			[
				("first", "https://example.com/one.png"),
				("second", "https://example.com/two.jpg"),
			],
			matches,
		)

	def test_extract_images_and_links_together(self):
		text = "A [link](https://a.com) and ![pic](https://b.com/img.png)"
		img_matches = extract_markdown_images(text)
		link_matches = extract_markdown_links(text)

		self.assertListEqual(
			[("pic", "https://b.com/img.png")],
			img_matches,
		)
		self.assertListEqual(
			[("link", "https://a.com")],
			link_matches,
		)

	def test_split_images(self):
		node = TextNode(
			"This is text with an ![image](https://i.imgur.com/zjjcJKZ.png) and another ![second image](https://i.imgur.com/3elNhQu.png)",
			TextType.PLAIN,
		)
		new_nodes = split_nodes_image([node])
		self.assertListEqual(
			[
				TextNode("This is text with an ", TextType.PLAIN),
				TextNode("image", TextType.IMAGE, "https://i.imgur.com/zjjcJKZ.png"),
				TextNode(" and another ", TextType.PLAIN),
				TextNode(
					"second image", TextType.IMAGE, "https://i.imgur.com/3elNhQu.png"
				),
			],
			new_nodes,
		)

	def test_no_images(self):
		node = TextNode("This is text with no images.", TextType.PLAIN)
		new_nodes = split_nodes_image([node])
		self.assertEqual(new_nodes, [node])

	def test_split_image(self):
		node = TextNode("This is text with an image ![alt text](https://example.com/image.png)", TextType.PLAIN)
		new_nodes = split_nodes_image([node])
		self.assertEqual(new_nodes, [
			TextNode("This is text with an image ", TextType.PLAIN),
			TextNode("alt text", TextType.IMAGE, "https://example.com/image.png")
		])

	def test_split_link(self):
		node = TextNode("This is text with a link [to boot dev](https://www.boot.dev)", TextType.PLAIN)
		new_nodes = split_nodes_link([node])
		self.assertEqual(new_nodes, [
			TextNode("This is text with a link ", TextType.PLAIN),
			TextNode("to boot dev", TextType.LINK, "https://www.boot.dev")
		])

	def test_split_multiple_links(self):
		node = TextNode("Link one [one](https://example.com/one) and link two [two](https://example.com/two)",
						TextType.PLAIN)
		new_nodes = split_nodes_link([node])
		self.assertEqual(new_nodes, [
			TextNode("Link one ", TextType.PLAIN),
			TextNode("one", TextType.LINK, "https://example.com/one"),
			TextNode(" and link two ", TextType.PLAIN),
			TextNode("two", TextType.LINK, "https://example.com/two")
		])

	def test_no_links(self):
		node = TextNode("This is text with no links.", TextType.PLAIN)
		new_nodes = split_nodes_link([node])
		self.assertEqual(new_nodes, [node])

	def test_markdown_to_blocks(self):
		markdown = """# This is a heading

This is a paragraph of text. It has some **bold** and *italic* words inside of it.

* This is the first list item in a list block
* This is a list item
* This is another list item"""
		result = markdown_to_blocks(markdown)
		self.assertEqual(result, [
			"# This is a heading",
			"This is a paragraph of text. It has some **bold** and *italic* words inside of it.",
			"* This is the first list item in a list block\n* This is a list item\n* This is another list item",
		])

	def test_markdown_to_blocks_with_empty_lines(self):
		markdown = """# Heading


This is a paragraph.


* List item 1
* List item 2"""
		result = markdown_to_blocks(markdown)
		self.assertEqual(result, [
			"# Heading",
			"This is a paragraph.",
			"* List item 1\n* List item 2"
		])

	def test_markdown_to_blocks_no_blocks(self):
		markdown = ""
		result = markdown_to_blocks(markdown)
		self.assertEqual(result, [])

class TestBlockToBlockType(unittest.TestCase):
	def test_block_to_block_type(self):
		self.assertEqual(block_to_block_type("# Heading 1"), "heading1")
		self.assertEqual(block_to_block_type("## Heading 2"), "heading2")
		self.assertEqual(block_to_block_type("### Heading 3"), "heading3")
		self.assertEqual(block_to_block_type("#### Heading 4"), "heading4")
		self.assertEqual(block_to_block_type("##### Heading 5"), "heading5")
		self.assertEqual(block_to_block_type("###### Heading 6"), "heading6")
		self.assertEqual(block_to_block_type("```\ncode block\n```"), "code")
		self.assertEqual(block_to_block_type("> quote line 1\n> quote line 2"), "quote")
		self.assertEqual(block_to_block_type("* item 1\n* item 2"), "unordered_list")
		self.assertEqual(block_to_block_type("- item 1\n- item 2"), "unordered_list")
		self.assertEqual(block_to_block_type("1. item 1\n2. item 2"), "ordered_list")
		self.assertEqual(block_to_block_type("This is a normal paragraph."), "paragraph")

if __name__ == "__main__":
	unittest.main()

class TestMarkdownToHTMLNode(unittest.TestCase):
	def setUp(self):
		self.maxDiff = None

	def test_markdown_to_html_node(self):
		markdown = """# Heading 1

This is a paragraph with **bold** and *italic* text.

* List item 1
* List item 2

> This is a quote

```
code block
```"""
		result = markdown_to_html_node(markdown)

		def leaf(tag, value):
			return {"tag": tag, "value": value, "children": [], "props": None}

		def parent(tag, children):
			return {"tag": tag, "value": None, "children": children, "props": None}

		expected = parent("div", [
			parent("h1", [leaf(None, "Heading 1")]),
			parent("p", [
				leaf(None, "This is a paragraph with "),
				leaf("strong", "bold"),
				leaf(None, " and "),
				leaf("em", "italic"),
				leaf(None, " text.")
			]),
			parent("ul", [
				parent("li", [leaf(None, "List item 1")]),
				parent("li", [leaf(None, "List item 2")])
			]),
			parent("blockquote", [leaf(None, "This is a quote")]),
			parent("pre", [leaf("code", "code block")])
		])
		self.assertEqual(result.to_dict(), expected)
		self.assertEqual(
			result.to_html(),
			"<div><h1>Heading 1</h1>"
			"<p>This is a paragraph with <strong>bold</strong> and <em>italic</em> text.</p>"
			"<ul><li>List item 1</li><li>List item 2</li></ul>"
			"<blockquote>This is a quote</blockquote><pre><code>code block</code></pre></div>"
		)

if __name__ == "__main__":
	unittest.main()
