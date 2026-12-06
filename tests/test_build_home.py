"""Checks for the globe front door (build_home.py). Run: python -m unittest tests.test_build_home"""
import re
import unittest

import build_home as bh


class FrontDoorTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.page = bh.build("", "conflict.html")
        cls.mapped, cls.unmapped = bh.read_events(bh.MAP_PAGE)

    def test_every_placeholder_is_filled(self):
        self.assertEqual(re.findall(r"__[A-Z_]+__", self.page), [])

    def test_credits_ucdp_versions_and_labels_preliminary_data(self):
        stats = bh.summarise(self.mapped, self.unmapped)
        self.assertIn("Uppsala Conflict Data Program", self.page)
        self.assertIn("version " + stats["stable"], self.page)
        for version in stats["candidates"].split(", "):
            self.assertIn(version, self.page)
        self.assertIn("preliminary", self.page.lower())
        self.assertIn("not a live feed", self.page)

    def test_figures_match_the_published_conflict_map(self):
        stats = bh.summarise(self.mapped, self.unmapped)
        self.assertEqual(stats["events"], len(self.mapped) + len(self.unmapped))
        self.assertIn(f'{stats["events"]:,}', self.page)
        self.assertIn(f'{stats["nigeriaDeaths"]:,}', self.page)

    def test_unpublished_history_map_is_not_linked(self):
        self.assertIn('<body data-history="draft"', self.page)
        self.assertNotIn("history.html", self.page)
        ready = bh.build("history.html", "conflict.html")
        self.assertIn('<body data-history="ready"', ready)
        self.assertIn('href="history.html"', ready)
        self.assertIn("Unreviewed draft", ready)          # published, but never passed off as reviewed

    def test_old_shared_conflict_map_links_still_open_the_map(self):
        # The conflict map used to be the home address; #country=...&year=... links must still work.
        self.assertIn('location.replace("conflict.html" + location.hash)', self.page)
        self.assertIn("country|group|year|month|layer|zones", self.page)

    def test_every_page_template_takes_the_shared_header(self):
        # One header (site/header.html, put in by site_header.py) on every page: each template marks its place.
        for path in ("home_template.html", "map_template.html", "history/template.html",
                     "borders/template.html", "elections/template.html"):
            with open(bh.os.path.join(bh.HERE, path), encoding="utf-8") as f:
                template = f.read()
            for marker in ("<!--site-header-css-->", "<!--site-header-->"):
                self.assertEqual(template.count(marker), 1, f"{path} must hold {marker} once")
        self.assertIn('class="site-head"', self.page)
        self.assertIn('class="sh-brand" href="./" aria-current="page">Taswira</a>', self.page)
        self.assertIn('href="#history">History</a>', self.page)        # history not live: the scroll's scene
        self.assertIn('href="conflict.html"><b>Conflict</b>', self.page)
        self.assertNotIn("<b>Borders</b>", self.page)                    # built with no borders page

    def test_home_cards_fit_a_phone(self):
        # .cards.three used to beat the phone rule, making the home page 507px wide at 390px.
        with open(bh.TEMPLATE_PATH, encoding="utf-8") as f:
            template = f.read()
        phone = template[template.index("@media (max-width: 720px)"):]
        self.assertIn(".cards, .cards.three { grid-template-columns: 1fr; }", phone)

    def test_borders_door_shows_only_when_the_borders_page_exists(self):
        ready = bh.build("history.html", "conflict.html", borders_url="borders.html")
        self.assertIn('data-borders="ready"', ready)
        self.assertIn('<a class="go" href="borders.html">See the borders</a>', ready)
        self.assertIn("CShapes 2.0", ready)
        self.assertIn('data-borders="draft"', self.page)   # built with no borders page

    def test_problems_are_reported(self):
        self.assertEqual(bh.problems_with(self.page), [])
        self.assertTrue(bh.problems_with("__GEO_JSON__ Uppsala Conflict Data Program preliminary"))
        self.assertTrue(bh.problems_with("no credit here"))

    def test_nigeria_dots_fall_inside_nigeria(self):
        land, lakes, _ = bh.load_background()
        dots = bh.dot_layer(bh.NIGERIA_SPACING, bh.NIGERIA_BOX, bh.load_nigeria(), lakes)
        self.assertGreater(len(dots), 1000)
        lats, lons = dots[0::2], dots[1::2]
        self.assertTrue(400 <= min(lats) and max(lats) <= 1400)    # about 4.3 to 13.9 N
        self.assertTrue(260 <= min(lons) and max(lons) <= 1470)    # about 2.7 to 14.7 E
        self.assertFalse(bh.is_africa(45.0, 24.0))                   # Riyadh, Arabia
        self.assertTrue(bh.is_africa(8.5, 12.0))                     # Kano

    def test_no_token_or_env_values_in_page(self):
        self.assertNotIn("x-ucdp-access-token", self.page)
        self.assertNotIn("UCDP_TOKEN", self.page)


if __name__ == "__main__":
    unittest.main()
