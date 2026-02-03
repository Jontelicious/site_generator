import unittest
from textnode import TextNode, TextType
from inline_markdown import split_nodes_delimiter

class TestSplitNodes(unittest.TestCase):

	def test_split_bold_simple(self):
		node = TextNode("this is **bold** text", TextType.PLAIN)

		new_nodes = split_nodes_delimiter([node], "**", TextType.BOLD)

		self.assertEqual(len(new_nodes), 3)

		self.assertEqual(new_nodes[0].text, "this is ")
		self.assertEqual(new_nodes[0].text_type, TextType.PLAIN)

		self.assertEqual(new_nodes[1].text, "bold")
		self.assertEqual(new_nodes[1].text_type, TextType.BOLD)

		self.assertEqual(new_nodes[2].text, " text")
		self.assertEqual(new_nodes[2].text_type, TextType.PLAIN)

	def test_split_no_delimiters(self):
		node = TextNode("no special here", TextType.PLAIN)

		new_nodes = split_nodes_delimiter([node], "**", TextType.BOLD)

		self.assertEqual(len(new_nodes), 1)
		self.assertEqual(new_nodes[0].text, "no special here")
		self.assertEqual(new_nodes[0].text_type, TextType.PLAIN)

	def test_split_unmatched_delimiter_raises(self):
		node = TextNode("this is **broken", TextType.PLAIN)

		with self.assertRaises(Exception):
			split_nodes_delimiter([node], "**", TextType.BOLD)