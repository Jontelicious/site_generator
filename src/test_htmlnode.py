import unittest
from textnode import *
from htmlnode import HTMLNode, LeafNode, ParentNode, text_node_to_html_node


class TestHtmlNode(unittest.TestCase):

	def test_eq(self):
		node = HTMLNode(props={"href": "https://www.google.com", "target": "_blank"})
		self.assertEqual(node.props_to_html(), ' href="https://www.google.com" target="_blank"')

	def test_constructor_sets_attributes(self):
		node = HTMLNode("p", "hello", [], {"class": "greeting"})
		self.assertEqual(node.tag, "p")
		self.assertEqual(node.value, "hello")
		self.assertEqual(node.children, [])
		self.assertEqual(node.props["class"], "greeting")

	def test_props_to_html_empty(self):
		node = HTMLNode(props={})
		self.assertEqual(node.props_to_html(), "")

class TestLeafNode(unittest.TestCase):

	def test_leaf_to_html_p(self):
		node = LeafNode("p", "Hello, world!")
		self.assertEqual(node.to_html(), "<p>Hello, world!</p>")

	def test_to_html_with_tag_and_props(self):
		node = LeafNode("a", "Click me!", {"href": "https://www.google.com"})
		self.assertEqual(node.to_html(), '<a href="https://www.google.com">Click me!</a>')

	def test_leaf_to_html_h1(self):
		node = LeafNode("h1", "Header")
		self.assertEqual(node.to_html(), "<h1>Header</h1>")

class TestParentNode(unittest.TestCase):

	def test_to_html_with_children(self):
		child_node = LeafNode("span", "child")
		parent_node = ParentNode("div", [child_node])
		self.assertEqual(parent_node.to_html(), "<div><span>child</span></div>")

	def test_to_html_with_grandchildren(self):
		grandchild_node = LeafNode("b", "grandchild")
		child_node = ParentNode("span", [grandchild_node])
		parent_node = ParentNode("div", [child_node])
		self.assertEqual(
			parent_node.to_html(),
			"<div><span><b>grandchild</b></span></div>",
		)

	def test_value_error_no_tag(self):
		with self.assertRaises(ValueError):
			ParentNode(None, [LeafNode("b", "Bold text")]).to_html()

	def test_value_error_no_children(self):
		with self.assertRaises(ValueError):
			ParentNode("p", None).to_html()

class TestTextNodeToHTMLNode(unittest.TestCase):

	def test_text(self):
		node = TextNode("This is a text node", TextType.PLAIN)
		html_node = text_node_to_html_node(node)
		self.assertEqual(html_node.tag, None)
		self.assertEqual(html_node.value, "This is a text node")

	def test_bold(self):
		node = TextNode("This is a text node", TextType.BOLD)
		html_node = text_node_to_html_node(node)
		self.assertEqual(html_node.to_html(), "<strong>This is a text node</strong>")

	def test_italic(self):
		node = TextNode("This is a text node", TextType.ITALIC)
		html_node = text_node_to_html_node(node)
		self.assertEqual(html_node.to_html(), "<em>This is a text node</em>")

	def test_link(self):
		node = TextNode("Boot.dev", TextType.LINK, "https://boot.dev")
		html_node = text_node_to_html_node(node)
		self.assertEqual(html_node.tag, "a")
		self.assertEqual(html_node.value, "Boot.dev")
		self.assertEqual(html_node.props, {"href": "https://boot.dev"})

if __name__ == "__main__":
	unittest.main()
