"""
{{ post.body|article }} — simple, safe formatting for blog posts.

    ## Heading          -> <h2 id="heading">
    ### Smaller heading -> <h3 id="smaller-heading">
    - item              -> bullet list
    **bold**            -> <strong>
    (empty line)        -> new paragraph

{{ post.body|article_toc }} lists the headings for a table of contents.

Everything is HTML-escaped first, so a post can never inject HTML or scripts.
Posts written as plain paragraphs look exactly as before.
"""

import re

from django import template
from django.utils.html import escape
from django.utils.safestring import mark_safe
from django.utils.text import slugify

register = template.Library()

BOLD = re.compile(r"\*\*(.+?)\*\*")


def _inline(text):
    return BOLD.sub(r"<strong>\1</strong>", escape(text))


def _lines(body):
    return str(body or "").replace("\r\n", "\n").split("\n")


def _headings(body):
    """[(level, text, id)] for every ## / ### line, with unique ids."""
    seen = {}
    found = []
    for raw in _lines(body):
        line = raw.strip()
        level = 3 if line.startswith("### ") else 2 if line.startswith("## ") else 0
        if not level:
            continue
        text = line[level + 1:].strip()
        base = slugify(BOLD.sub(r"\1", text))[:60] or "section"
        seen[base] = seen.get(base, 0) + 1
        found.append((level, text, base if seen[base] == 1 else f"{base}-{seen[base]}"))
    return found


@register.filter
def article_toc(body):
    """Table of contents for a post: [{"level", "text", "id"}]."""
    return [{"level": lvl, "text": BOLD.sub(r"\1", text), "id": hid} for lvl, text, hid in _headings(body)]


@register.filter
def article(body):
    ids = iter([hid for _, _, hid in _headings(body)])
    html = []
    paragraph = []
    items = []

    def flush_paragraph():
        if paragraph:
            html.append("<p>" + "<br>".join(_inline(line) for line in paragraph) + "</p>")
            paragraph.clear()

    def flush_list():
        if items:
            html.append("<ul>" + "".join(f"<li>{_inline(i)}</li>" for i in items) + "</ul>")
            items.clear()

    for raw in _lines(body):
        line = raw.strip()
        if not line:
            flush_paragraph()
            flush_list()
        elif line.startswith("### "):
            flush_paragraph()
            flush_list()
            html.append(f'<h3 id="{next(ids)}">{_inline(line[4:])}</h3>')
        elif line.startswith("## "):
            flush_paragraph()
            flush_list()
            html.append(f'<h2 id="{next(ids)}">{_inline(line[3:])}</h2>')
        elif line.startswith(("- ", "• ")):
            flush_paragraph()
            items.append(line[2:])
        else:
            flush_list()
            paragraph.append(line)

    flush_paragraph()
    flush_list()
    return mark_safe("\n".join(html))
