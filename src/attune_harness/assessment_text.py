"""Literal text for assessment evidence and status exports."""

import html
import re
import unicodedata


def display_text(value):
    """Show control codes visibly, preserving the saved text and intended layout."""
    text = str(value).replace("\r\n", "\n").replace("\r", "\n")
    return "".join("\\u%04x" % ord(c) if unicodedata.category(c) == "Cc" and c not in "\n\t"
                   else c for c in text)


def markdown_text(value, technical):
    text = display_text(value)
    if technical:
        width = max((len(v) for v in re.findall(r"`+", text)), default=0) + 1
        if "\n" not in text and text.strip():
            marker = "`" * width
            return marker + " " + text + " " + marker
        fence = "`" * max(3, width)
        return fence + "\n" + text + "\n" + fence
    # Escape each line as literal prose, including leading indentation that could
    # otherwise turn an answer into a code block. Preserve meaningful line breaks.
    lines = []
    for line in text.split("\n"):
        escaped = html.escape(line, quote=False)
        escaped = re.sub(r"([\\`*_{}\[\]()#+.!|~=$-])", r"\\\1", escaped)
        prefix = re.match(r"[ \t]*", escaped).group()
        escaped = "".join("&#32;" if c == " " else "&#9;" for c in prefix) + escaped[len(prefix):]
        lines.append(escaped)
    # Inline breaks keep leading, repeated and trailing blank lines visible;
    # Markdown paragraph separators would collapse consecutive empty lines.
    return "<br>".join(lines)
