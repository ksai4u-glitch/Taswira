"""
One header for every Taswira page.

site/header.html holds the markup and CSS; each page template marks where they go with
<!--site-header-css--> (in <head>) and <!--site-header--> (in <body>). The build scripts call
apply() so every page gets the same header, with the current page marked aria-current="page".

Adding a map later means adding one line to MAPS below: every page's Maps menu picks it up
the next time it is built. Uses only the Python standard library.
"""

import html
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
PARTIAL = os.path.join(HERE, "site", "header.html")
DOCS = os.path.join(HERE, "docs")

# (key, file, title, one line). A map shows in the menu once its page is live in docs/,
# or on its own page (so a draft preview links to itself).
MAPS = [
    ("conflict", "conflict.html", "Conflict", "Organised violence across Africa, from UCDP data"),
    ("borders", "borders.html", "Borders", "Who drew Africa's borders, 1886 to 1960"),
    ("elections", "elections.html", "Elections", "How Nigeria voted, state by state"),
]
MAP_KEYS = tuple(key for key, *_ in MAPS)
PAGES = ("home", "history") + MAP_KEYS


def _part(text, name):
    match = re.search(rf"<!--part:{name}-->\n(.*?)<!--/part:{name}-->", text, flags=re.S)
    if not match:
        raise SystemExit(f"{PARTIAL} has no {name} part")
    return match.group(1)


def live_maps():
    """The maps whose pages are in docs/ (the live site)."""
    return {key for key, file, *_ in MAPS if os.path.exists(os.path.join(DOCS, file))}


def render(current, base="", maps=None, extra="", inflow=False, history_href=None):
    """The header's CSS and HTML for one page.

    current: which page this is (one of PAGES).
    base: put in front of every link, e.g. the site's address for a preview opened elsewhere.
    maps: keys of the maps to list (default: the live ones, plus the current page if it is a map).
    extra: HTML put just after the brand, e.g. a Draft badge.
    inflow: the header takes its place in the page instead of staying fixed at the top.
    history_href: where History points, if not history.html.
    """
    if current not in PAGES:
        raise ValueError(f"unknown page {current!r}; expected one of {', '.join(PAGES)}")
    with open(PARTIAL, encoding="utf-8") as f:
        text = f.read()
    shown = set(live_maps() if maps is None else maps)
    on_map = current in MAP_KEYS
    if on_map:
        shown.add(current)
    here = ' aria-current="page"'
    items = []
    for key, file, title, line in MAPS:
        if key in shown:
            items.append(f'        <li><a href="{html.escape(base + file)}"{here if key == current else ""}>'
                         f"<b>{html.escape(title)}</b><small>{html.escape(line)}</small></a></li>")
    slots = {
        "{{TAG}}": "div" if inflow else "header",
        "{{CLASS}}": " inflow" if inflow else "",
        "{{HOME}}": html.escape(base or "./"),
        "{{HOME_CURRENT}}": here if current == "home" else "",
        "{{HISTORY}}": html.escape(history_href if history_href is not None else base + "history.html"),
        "{{HISTORY_CURRENT}}": here if current == "history" else "",
        "{{MAPS_ON}}": ' class="sh-on"' if on_map else "",
        "{{MAPS}}": "\n".join(items),
        "{{EXTRA}}": extra,
    }
    markup = _part(text, "html")
    for slot, value in slots.items():
        markup = markup.replace(slot, value)
    return _part(text, "css"), markup


def apply(page, current, **options):
    """Put the shared header into a page that holds both markers exactly once."""
    css, markup = render(current, **options)
    for marker in ("<!--site-header-css-->", "<!--site-header-->"):
        if page.count(marker) != 1:
            raise SystemExit(f"the {current} page template must hold {marker} exactly once, "
                             f"not {page.count(marker)} times")
    return page.replace("<!--site-header-css-->", css.rstrip("\n")).replace("<!--site-header-->", markup.rstrip("\n"))
