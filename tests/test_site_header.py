"""Checks for the shared site header (site_header.py). Run: python -m unittest tests.test_site_header"""
import unittest

import site_header as sh


class SiteHeaderTests(unittest.TestCase):
    def test_current_page_is_marked(self):
        for page in sh.PAGES:
            css, markup = sh.render(page, maps=sh.MAP_KEYS)
            self.assertEqual(markup.count('aria-current="page"'), 1, page)
            self.assertIn("--site-head", css)
        _, conflict = sh.render("conflict", maps=sh.MAP_KEYS)
        self.assertIn('href="conflict.html" aria-current="page"><b>Conflict</b>', conflict)
        self.assertIn('<summary class="sh-on">Maps</summary>', conflict)
        _, history = sh.render("history", maps=sh.MAP_KEYS)
        self.assertIn('href="history.html" aria-current="page">History</a>', history)
        self.assertIn("<summary>Maps</summary>", history)

    def test_maps_menu_lists_only_the_maps_asked_for_plus_the_current_one(self):
        _, markup = sh.render("home", maps=["conflict"])
        self.assertIn("<b>Conflict</b>", markup)
        self.assertNotIn("<b>Borders</b>", markup)
        _, draft = sh.render("elections", maps=["conflict", "borders"])
        self.assertIn("<b>Elections</b>", draft)         # a draft preview still links to itself

    def test_base_and_inflow(self):
        _, markup = sh.render("home", base="https://example.org/T/", maps=["borders"])
        self.assertIn('href="https://example.org/T/"', markup)
        self.assertIn('href="https://example.org/T/borders.html"', markup)
        self.assertTrue(markup.startswith("<header "))
        _, inflow = sh.render("history", inflow=True)
        self.assertTrue(inflow.startswith('<div class="site-head inflow"'))   # inside the history page's own <header>

    def test_apply_needs_both_markers_once(self):
        page = sh.apply("<head><!--site-header-css--></head><body><!--site-header--></body>", "borders")
        self.assertNotIn("<!--site-header", page)
        self.assertIn('<style id="site-head-css">', page)
        with self.assertRaises(SystemExit):
            sh.apply("<body><!--site-header--></body>", "borders")
        with self.assertRaises(ValueError):
            sh.render("nowhere")

    def test_zomo_greets_every_page_but_the_history_map(self):
        page = "<head><!--site-header-css--></head><body><!--site-header--></body>"
        for current in ("home", "conflict", "borders", "elections"):
            built = sh.apply(page, current, maps=sh.MAP_KEYS)
            self.assertEqual(built.count('id="zomo-guide"'), 1, current)
            self.assertIn("data:image/webp;base64,", built)
            self.assertIn("Hide Zomo", built)
            self.assertNotIn("{{", built)
        # The history map has its own Zomo, so the shared one stays away.
        self.assertNotIn("zomo-guide", sh.apply(page, "history", maps=sh.MAP_KEYS))
        self.assertNotIn("zomo-guide", sh.apply(page, "home", zomo=False, maps=sh.MAP_KEYS))

    def test_zomo_is_solemn_and_still_on_the_conflict_map(self):
        conflict = sh.GUIDES["conflict"]
        self.assertEqual(conflict["pose"], "solemn")
        self.assertFalse(conflict["bob"])
        for g in sh.GUIDES.values():
            self.assertTrue(sh.os.path.exists(sh.os.path.join(sh.HERE, "site", f"zomo-{g['pose']}.webp")))


if __name__ == "__main__":
    unittest.main()
