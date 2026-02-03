import unittest

from textnode import TextNode, TextType


class TestTextNode(unittest.TestCase):
	def test_eq(self):
		node = TextNode("This is a text node", TextType.BOLD, "www.bajsa.com")
		node2 = TextNode("This is a text node", TextType.BOLD, "www.bajsa.com")
		self.assertEqual(node, node2)

	def test_not_eq(self):
		node = TextNode("This is a text node", TextType.BOLD)
		node2 = TextNode("This is kind of a text node", TextType.ITALIC, "www.bajsa.com")
		self.assertNotEqual(node, node2)

	def test_not_eq2(self):
		node = TextNode("This is a text node", TextType.LINK)
		node2 = TextNode("This is kind of a text node", TextType.IMAGE, "www.bajsa.com")
		self.assertNotEqual(node, node2)

	def test_eq_with_url(self):
		node = TextNode("This is a link node", TextType.LINK, "www.bajsa.com")
		node2 = TextNode("This is a link node", TextType.LINK, "www.bajsa.com")
		self.assertEqual(node, node2)


if __name__ == "__main__":
	unittest.main()
