import argparse
import os
import re
import shutil
from html import escape
from inline_markdown import markdown_to_html_node
from textnode import TextNode, TextType


def copy_directory(src, dst):
	if os.path.exists(dst):
		shutil.rmtree(dst)
	shutil.copytree(src, dst)


def extract_title(markdown):
	for line in markdown.split('\n'):
		if line.startswith('# '):
			return line[2:].strip()
	raise Exception("No H1 title found in markdown")


def validate_basepath(basepath):
	if not re.fullmatch(r"(/[^/]+)*/", basepath):
		raise ValueError("Basepath must start and end with '/' (e.g. '/' or '/site_generator/')")
	if any(segment == ".." for segment in basepath.split("/")):
		raise ValueError("Basepath must not contain '..' segments")
	if re.search(r"""[\s"'<>\\]""", basepath) or any(ord(char) < 32 or ord(char) == 127 for char in basepath):
		raise ValueError("Basepath must not contain whitespace, quotes, '<', '>' or control characters")
	return basepath


def generate_page(from_path, template_path, dest_path, basepath):
	print(f"Generating page from {from_path} to {dest_path} using {template_path}")
	validate_basepath(basepath)

	with open(from_path, 'r') as f:
		markdown_content = f.read()

	with open(template_path, 'r') as f:
		template_content = f.read()

	html_content = markdown_to_html_node(markdown_content).to_html()
	title = extract_title(markdown_content)

	# Single pass: neither placeholder's replacement is re-substituted
	full_html = re.sub(
		r"\{\{ Title \}\}|\{\{ Content \}\}",
		lambda match: escape(title) if match.group(0) == "{{ Title }}" else html_content,
		template_content,
	)
	# Rewrite only genuine root-relative href/src attributes; rendered markdown
	# text is escaped, so literal examples like href="/x" in content never match.
	# Rewriting is pattern-scoped, not structurally HTML-aware: HTML comments
	# are exempt, but attribute-like text inside another template attribute's
	# value may still be rewritten (template.html stays trusted input).
	parts = re.split(r"(<!--.*?-->)", full_html, flags=re.DOTALL)
	full_html = "".join(
		part if part.startswith("<!--") else re.sub(
			r"""(?<![\w-])((?:href|src)=")/(?!/)""",
			lambda match: match.group(1) + basepath,
			part,
		)
		for part in parts
	)

	os.makedirs(os.path.dirname(dest_path), exist_ok=True)
	with open(dest_path, 'w') as f:
		f.write(full_html)


def generate_pages_recursive(dir_path_content, template_path, dest_dir_path, basepath):
	for root, _, files in os.walk(dir_path_content):
		for file in files:
			if file.endswith('.md'):
				from_path = os.path.join(root, file)
				relative_path = os.path.relpath(from_path, dir_path_content)
				dest_path = os.path.join(dest_dir_path, os.path.splitext(relative_path)[0] + '.html')
				generate_page(from_path, template_path, dest_path, basepath)

def main():
	parser = argparse.ArgumentParser(description="Build the static site")
	parser.add_argument("basepath", nargs="?", default="/")
	parser.add_argument("--preview", action="store_true", help="write to .preview-site")
	args = parser.parse_args()
	output = ".preview-site" if args.preview else "docs"

	copy_directory("static", output)
	generate_pages_recursive("content", "template.html", output, args.basepath)

	node = TextNode("This is a text node", TextType.BOLD, "https://www.boot.dev")
	print(node)


if __name__ == "__main__":
	main()