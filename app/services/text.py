"""Plain-text helpers for recipe steps and notes."""
import re
from html.parser import HTMLParser

# Tags that start a new line when HTML is turned into plain text
LINE_TAGS = {'p', 'br', 'li', 'ol', 'ul', 'div', 'blockquote', 'h1', 'h2', 'h3', 'h4', 'h5', 'h6'}
# Tags whose content is never shown to a reader
HIDDEN_TAGS = {'script', 'style'}


def split_steps(instructions):
    """Split instructions into steps, one per line, without blank lines."""
    return [step.strip() for step in (instructions or '').split('\n') if step.strip()]


class _TextExtractor(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.parts = []
        self.hidden_depth = 0

    def handle_starttag(self, tag, attrs):
        if tag in HIDDEN_TAGS:
            self.hidden_depth += 1
        elif tag in LINE_TAGS:
            self.parts.append('\n')

    def handle_endtag(self, tag):
        if tag in HIDDEN_TAGS:
            self.hidden_depth = max(0, self.hidden_depth - 1)
        elif tag in LINE_TAGS:
            self.parts.append('\n')

    def handle_data(self, data):
        if not self.hidden_depth:
            # As in a browser, line breaks in the source are only spaces
            self.parts.append(re.sub(r'\s+', ' ', data))


def html_to_text(html):
    """Convert HTML to plain text, one line per paragraph or list item.

    Returns None when there is no text.
    """
    if not html:
        return None
    parser = _TextExtractor()
    parser.feed(html)
    parser.close()
    return '\n'.join(split_steps(''.join(parser.parts))) or None
