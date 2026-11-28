"""Format generated HTML without changing its elements or visible wording."""
from dataclasses import dataclass, field
from html.parser import HTMLParser
import re
import textwrap

VOID = set('area base br col embed hr img input link meta param source track wbr'.split())
CONTAINERS = set('html head body header nav main footer section article div figure ul ol table thead tbody tr'.split())
BLOCK = set('html head body header nav main footer section article div figure figcaption p h1 h2 h3 h4 h5 h6 ul ol li blockquote table thead tbody tr td th iframe'.split())

@dataclass
class Element:
    tag: str
    opening: str
    children: list = field(default_factory=list)

class Document(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=False)
        self.root = Element('', '')
        self.stack = [self.root]

    def handle_starttag(self, tag, attrs):
        element = Element(tag, self.get_starttag_text())
        self.stack[-1].children.append(element)
        if tag not in VOID:
            self.stack.append(element)

    def handle_startendtag(self, tag, attrs):
        self.stack[-1].children.append(Element(tag, self.get_starttag_text()))

    def handle_endtag(self, tag):
        for index in range(len(self.stack) - 1, 0, -1):
            if self.stack[index].tag == tag:
                del self.stack[index:]
                return

    def handle_data(self, value):
        self.stack[-1].children.append(value)

    def handle_entityref(self, name):
        self.handle_data('&' + name + ';')

    def handle_charref(self, name):
        self.handle_data('&#' + name + ';')

    def handle_decl(self, declaration):
        self.stack[-1].children.append('<!' + declaration + '>')

    def handle_comment(self, value):
        self.stack[-1].children.append('<!--' + value + '-->')

def inline(node):
    if isinstance(node, str):
        return node
    if node.tag in VOID:
        return node.opening
    return node.opening + ''.join(inline(child) for child in node.children) + '</' + node.tag + '>'

def lines(node, depth=0):
    indentation = '  ' * depth
    if isinstance(node, str):
        value = re.sub(r'\s+', ' ', node).strip()
        return [indentation + value] if value else []
    if node.tag in VOID:
        return [indentation + node.opening]
    has_blocks = node.tag in CONTAINERS or any(
        isinstance(child, Element) and (child.tag in BLOCK or child.tag == 'img')
        for child in node.children
    )
    if not has_blocks:
        body = re.sub(r'\s+', ' ', ''.join(inline(child) for child in node.children)).strip()
        if not body:
            return [indentation + node.opening + '</' + node.tag + '>']
        compact = indentation + node.opening + body + '</' + node.tag + '>'
        if len(compact) <= 88:
            return [compact]
        body_lines = textwrap.wrap(body, width=max(30, 88 - 2 * (depth + 1)), break_long_words=False, break_on_hyphens=False)
        return [indentation + node.opening] + ['  ' * (depth + 1) + value for value in body_lines] + [indentation + '</' + node.tag + '>']
    result = [indentation + node.opening] if node.tag else []
    child_depth = depth + 1 if node.tag else depth
    for child in node.children:
        result.extend(lines(child, child_depth))
    if node.tag:
        result.append(indentation + '</' + node.tag + '>')
    return result

def format_html(source):
    document = Document()
    document.feed(source)
    return '\n'.join(lines(document.root)) + '\n'
