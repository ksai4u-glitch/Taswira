"""
One header for every Taswira page.

site/header.html holds the markup and CSS; each page template marks where they go with
<!--site-header-css--> (in <head>) and <!--site-header--> (in <body>). The build scripts call
apply() so every page gets the same header, with the current page marked aria-current="page".

Adding a map later means adding one line to MAPS below: every page's Maps menu picks it up
the next time it is built. Uses only the Python standard library.
"""

import base64
import html
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
PARTIAL = os.path.join(HERE, "site", "header.html")
GUIDE_PARTIAL = os.path.join(HERE, "site", "guide.html")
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


# Zomo, the hare guide, on every page but the history map (which has its own Zomo).
# pose: site/zomo-<pose>.webp. place: CSS custom properties for where Zomo stands on this page.
# bob: a gentle idle bounce; never on the conflict map, which is about people killed.
# away: Zomo leaves when the reader scrolls past the first screen (the home page's story).
GUIDES = {
    "home": {
        "pose": "present-left", "bob": True, "delay": 2600, "away": True,
        "hello": "Sannu! I’m Zomo.",
        "tip": "The globe is replaying every month of the conflict record since 2020. "
               "Scroll down and I’ll take you from space to Nigeria.",
        "place": "--zg-right:28px;--zg-bottom:250px;--zg-bottom-phone:12px",
    },
    "conflict": {
        "pose": "solemn", "bob": False, "delay": 1800,
        "hello": "This map is about loss.",
        "tip": "Each glow is a place where people were killed in organised violence. "
               "Watch the months play, or pick a country and a year in the panel.",
        "place": "--zg-right:18px;--zg-bottom:34px;--zg-bottom-phone:272px",
    },
    "borders": {
        "pose": "present-left", "bob": True, "delay": 1800,
        "hello": "Sannu! I’m Zomo.",
        "tip": "Watch Europe’s claims spread across Africa, then fall away. "
               "Tap a dot on the timeline to jump to that moment.",
        "place": "--zg-right:26px;--zg-bottom:104px;--zg-bottom-phone:330px",
    },
    "elections": {
        "pose": "reading", "bob": True, "delay": 1800,
        "hello": "Who won where?",
        "tip": "Pick a year, then tap a state to see its votes. "
               "Colour by party to see where each one was strong.",
        "place": "--zg-right:26px;--zg-bottom:104px;--zg-bottom-phone:150px",
    },
}


def _part(text, name, path=PARTIAL):
    match = re.search(rf"<!--part:{name}-->\n(.*?)<!--/part:{name}-->", text, flags=re.S)
    if not match:
        raise SystemExit(f"{path} has no {name} part")
    return match.group(1)


def guide(current):
    """Zomo's CSS and HTML for one page, or ("", "") for a page without the shared guide."""
    if current not in GUIDES:
        return "", ""
    g = GUIDES[current]
    with open(GUIDE_PARTIAL, encoding="utf-8") as f:
        text = f.read()
    with open(os.path.join(HERE, "site", f"zomo-{g['pose']}.webp"), "rb") as f:
        image = "data:image/webp;base64," + base64.b64encode(f.read()).decode("ascii")
    slots = {
        "{{IMG}}": image, "{{PLACE}}": g["place"],
        "{{HELLO}}": html.escape(g["hello"]), "{{TIP}}": html.escape(g["tip"]),
        "{{BOB}}": "true" if g["bob"] else "false",
        "{{AWAY}}": "true" if g.get("away") else "false",
        "{{DELAY_MS}}": str(g["delay"]), "{{SHOW_MS}}": "9000",
    }
    markup = _part(text, "html", GUIDE_PARTIAL)
    for slot, value in slots.items():
        markup = markup.replace(slot, value)
    return _part(text, "css", GUIDE_PARTIAL), markup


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


def apply(page, current, zomo=True, **options):
    """Put the shared header (and Zomo, unless zomo=False) into a page that holds both markers exactly once."""
    css, markup = render(current, **options)
    if zomo:
        guide_css, guide_markup = guide(current)
        css, markup = css + guide_css, markup + guide_markup
    for marker in ("<!--site-header-css-->", "<!--site-header-->"):
        if page.count(marker) != 1:
            raise SystemExit(f"the {current} page template must hold {marker} exactly once, "
                             f"not {page.count(marker)} times")
    return page.replace("<!--site-header-css-->", css.rstrip("\n")).replace("<!--site-header-->", markup.rstrip("\n"))
