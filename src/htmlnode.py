import re
from html import escape
from textnode import TextType

# URL policy for markdown link/image destinations: http(s), mailto (links
# only), relative, root-relative, protocol-relative and fragment destinations
# are allowed; everything else (javascript:, vbscript:, data:, unknown
# schemes) is rejected.
_SAFE_URL_SCHEMES = {"http", "https", "mailto"}
_SRC_SAFE_URL_SCHEMES = {"http", "https"}


def is_safe_url(url, attribute="href"):
	if not isinstance(url, str) or "\\" in url:
		return False
	# Browsers ignore ASCII control characters and spaces when parsing the scheme
	candidate = re.sub(r"[\x00-\x20\x7f]+", "", url)
	scheme = re.match(r"([a-zA-Z][a-zA-Z0-9+.-]*):", candidate)
	if scheme:
		allowed = _SRC_SAFE_URL_SCHEMES if attribute == "src" else _SAFE_URL_SCHEMES
		return scheme.group(1).lower() in allowed
	return True

class HTMLNode():
	def __init__(self, tag=None, value=None, children=None, props=None):
		self.tag = tag
		self.value = value
		self.children = children
		self.props = props

	def to_dict(self):
		return {
			"tag": self.tag,
			"value": self.value,
			"children": [child.to_dict() if isinstance(child, HTMLNode) else child for child in (self.children or [])],
			"props": self.props
		}

	def to_html(self):
		raise NotImplementedError()

	def props_to_html(self):

		props_string = ""

		if self.props == None or self.props == {}:
			return ""

		else:
			for prop in self.props:
				value = str(self.props[prop])
				if prop in ("href", "src") and not is_safe_url(value, prop):
					raise ValueError(f"Unsafe URL destination rejected: {value}")
				props_string += f' {prop}="{escape(value, quote=True)}"'
			return props_string

	def __repr__(self):
		return f"HTMLNode({self.tag}, {self.value}, children: {self.children}, props: {self.props})"

class LeafNode(HTMLNode):
	def __init__(self, tag, value, props=None):
		if value is None:
			raise ValueError("LeafNode value cannot be None")
		super().__init__(tag=tag, value=value, children=None, props=props)

	def to_html(self):
		if self.value is None:
			raise ValueError("LeafNode value cannot be None")

		if self.tag is None or self.tag == "":
			return escape(self.value)

		else:
			props_str = self.props_to_html()
			value = escape(self.value)
			if self.tag == "img":
				return f"<{self.tag}{props_str} />"
			return f"<{self.tag}{props_str}>{value}</{self.tag}>"

	def __repr__(self):
		return f"HTMLNode({self.tag}, {self.value}, props: {self.props})"

class ParentNode(HTMLNode):
	def __init__(self, tag, children, props=None):
		super().__init__(tag=tag, value=None, children=children, props=props)

	def to_html(self):

		if self.tag is None:
			raise ValueError("ParentNode must have a tag")

		if self.children is None:
			raise ValueError("ParentNode must have children")

		children_html = ''.join(child.to_html() for child in self.children)
		props_str = self.props_to_html()

		return f"<{self.tag}{props_str}>{children_html}</{self.tag}>"

def text_node_to_html_node(text_node):
	if text_node.text_type == TextType.PLAIN:
		return LeafNode(None, text_node.text)
	elif text_node.text_type == TextType.BOLD:
		return LeafNode("strong", text_node.text)
	elif text_node.text_type == TextType.ITALIC:
		return LeafNode("em", text_node.text)
	elif text_node.text_type == TextType.CODE:
		return LeafNode("code", text_node.text)
	elif text_node.text_type == TextType.LINK:
		if not is_safe_url(text_node.url, "href"):
			return LeafNode(None, text_node.text)
		return LeafNode("a", text_node.text, {"href": text_node.url})
	elif text_node.text_type == TextType.IMAGE:
		if not is_safe_url(text_node.url, "src"):
			return LeafNode(None, text_node.text)
		return LeafNode("img", "", {"src": text_node.url, "alt": text_node.text})

	else:
		raise ValueError("Unsupported TextType")
