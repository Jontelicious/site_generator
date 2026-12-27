import re
from htmlnode import ParentNode, LeafNode, text_node_to_html_node, is_safe_url
from textnode import TextNode, TextType

def split_nodes_delimiter(old_nodes, delimiter, text_type):
	new_nodes = []
	for node in old_nodes:
		if node.text_type != TextType.PLAIN:
			new_nodes.append(node)
		else:
			parts = node.text.split(delimiter)
			if len(parts) % 2 == 0:
				raise Exception("Invalid markdown, unmatched delimiter")
			for i, part in enumerate(parts):
				if i % 2 == 0:
					if part:
						new_nodes.append(TextNode(part, TextType.PLAIN))
				else:
					new_nodes.append(TextNode(part, text_type))
	return new_nodes

def extract_markdown_images(text):
	pattern = r"!\[([^\[\]]*)\]\(([^\(\)]*)\)"
	return re.findall(pattern, text)

def extract_markdown_links(text):
	pattern = r"(?<!!)\[([^\[\]]*)\]\(([^\(\)]*)\)"
	return re.findall(pattern, text)

def split_nodes_image(old_nodes):
	new_nodes = []
	for old_node in old_nodes:
		if old_node.text_type != TextType.PLAIN:
			new_nodes.append(old_node)
			continue
		original_text = old_node.text
		images = extract_markdown_images(original_text)
		if len(images) == 0:
			new_nodes.append(old_node)
			continue
		for image in images:
			sections = original_text.split(f"![{image[0]}]({image[1]})", 1)
			if len(sections) != 2:
				raise ValueError("Invalid markdown, unmatched image")
			if sections[0] != "":
				new_nodes.append(TextNode(sections[0], TextType.PLAIN))
			new_nodes.append(TextNode(image[0],
							 TextType.IMAGE,
							 image[1]))
			original_text = sections[1]
		if original_text != "":
			new_nodes.append(TextNode(original_text, TextType.PLAIN))
	return new_nodes


def split_nodes_link(old_nodes):
	new_nodes = []
	for old_node in old_nodes:
		if old_node.text_type != TextType.PLAIN:
			new_nodes.append(old_node)
			continue
		original_text = old_node.text
		links = extract_markdown_links(original_text)
		if len(links) == 0:
			new_nodes.append(old_node)
			continue
		for link in links:
			sections = original_text.split(f"[{link[0]}]({link[1]})", 1)
			if len(sections) != 2:
				raise ValueError("Invalid markdown, unmatched link")
			if sections[0] != "":
				new_nodes.append(TextNode(sections[0], TextType.PLAIN))
			new_nodes.append(TextNode(link[0],
							 TextType.LINK,
							 link[1]))
			original_text = sections[1]
		if original_text != "":
			new_nodes.append(TextNode(original_text, TextType.PLAIN))
	return new_nodes

def markdown_to_blocks(markdown):
	blocks = markdown.split('\n\n')
	blocks = [block.strip() for block in blocks if block.strip()]
	return blocks

def block_to_block_type(block):
	if block.startswith("#"):
		if block.startswith("# "):
			return "heading1"
		elif block.startswith("## "):
			return "heading2"
		elif block.startswith("### "):
			return "heading3"
		elif block.startswith("#### "):
			return "heading4"
		elif block.startswith("##### "):
			return "heading5"
		elif block.startswith("###### "):
			return "heading6"
	elif block.startswith("```") and block.endswith("```"):
		return "code"
	elif all(line.startswith(">") for line in block.split("\n")):
		return "quote"
	elif all(line.startswith(("* ", "- ")) for line in block.split("\n")):
		return "unordered_list"
	elif all(line.split(". ")[0].isdigit() and int(line.split(". ")[0]) == idx + 1 for idx, line in
			 enumerate(block.split("\n"))):
		return "ordered_list"
	else:
		return "paragraph"


def text_to_children(text):
	nodes = []
	while text:
		# Check for images ![alt](url)
		img_match = re.match(r'!\[([^\[\]]*)\]\(([^\(\)]*)\)', text)
		if img_match:
			if is_safe_url(img_match.group(2), "src"):
				nodes.append(LeafNode("img", "", {"src": img_match.group(2), "alt": img_match.group(1)}))
			else:
				# Rejected destination: image falls back to its alt text
				nodes.append(LeafNode(None, img_match.group(1)))
			text = text[img_match.end():]
		# Check for links [text](url) - but not images
		elif text.startswith("[") and not text.startswith("!["):
			link_match = re.match(r'\[([^\[\]]*)\]\(([^\(\)]*)\)', text)
			if link_match:
				if is_safe_url(link_match.group(2), "href"):
					nodes.append(LeafNode("a", link_match.group(1), {"href": link_match.group(2)}))
				else:
					# Rejected destination: link falls back to its text
					nodes.append(LeafNode(None, link_match.group(1)))
				text = text[link_match.end():]
			else:
				# No valid link, treat as plain text
				nodes.append(LeafNode(None, text[0]))
				text = text[1:]
		# Check for bold with ** or __
		elif text.startswith("**") or text.startswith("__"):
			delimiter = "**" if text.startswith("**") else "__"
			end = text.find(delimiter, 2)
			if end == -1:
				nodes.append(LeafNode(None, text))
				break
			nodes.append(text_node_to_html_node(TextNode(text[2:end], TextType.BOLD)))
			text = text[end + 2:]
		# Check for italic with * or _ (but not ** or __)
		elif (text.startswith("*") and not text.startswith("**")) or (text.startswith("_") and not text.startswith("__")):
			delimiter = "*" if text.startswith("*") else "_"
			end = text.find(delimiter, 1)
			if end == -1:
				nodes.append(LeafNode(None, text))
				break
			nodes.append(text_node_to_html_node(TextNode(text[1:end], TextType.ITALIC)))
			text = text[end + 1:]
		# Check for inline code `code`
		elif text.startswith("`"):
			end = text.find("`", 1)
			if end == -1:
				nodes.append(LeafNode(None, text))
				break
			nodes.append(LeafNode("code", text[1:end]))
			text = text[end + 1:]
		else:
			# Find the next delimiter
			delimiters = ["![", "[", "**", "__", "*", "_", "`"]
			positions = [text.find(d) for d in delimiters]
			valid_positions = [p for p in positions if p != -1]
			end = min(valid_positions) if valid_positions else len(text)
			if end > 0:
				nodes.append(LeafNode(None, text[:end]))
			text = text[end:]
	return nodes

def markdown_to_html_node(markdown):
	blocks = markdown_to_blocks(markdown)
	parent_node = ParentNode("div", children=[])

	for block in blocks:
		block_type = block_to_block_type(block)
		if block_type.startswith("heading"):
			level = int(block_type[-1])
			node = ParentNode(f"h{level}", text_to_children(block[level + 1:].strip()))
		elif block_type == "code":
			node = ParentNode("pre", [LeafNode("code", block[3:-3].strip())])
		elif block_type == "quote":
			quote_text = "\n".join(line[2:] if line.startswith("> ") else line[1:] for line in block.split("\n"))
			node = ParentNode("blockquote", text_to_children(quote_text))
		elif block_type == "unordered_list":
			node = ParentNode("ul", [ParentNode("li", text_to_children(item[2:].strip())) for item in block.split("\n")])
		elif block_type == "ordered_list":
			node = ParentNode("ol", [ParentNode("li", text_to_children(item.split(". ", 1)[1].strip())) for item in block.split("\n")])
		else:
			node = ParentNode("p", text_to_children(block.strip()))

		parent_node.children.append(node)

	return parent_node
