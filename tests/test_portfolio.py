"""Static portfolio contract tests; no private or remote data is fetched."""
import json
from html.parser import HTMLParser
from pathlib import Path
import re
import unittest
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
SITE = "https://goodbyte-studio.github.io/goodbyte-studio-site/"
PUBLIC = {
    "novelforge": "NovelForge",
    "magic-apply": "Magic-Apply-Jobs",
    "manim-studio": "manim",
    "open-browser": "Open-Browser",
    "gswitch": "Gswitch",
    "local-video-studio": "local-video-studio",
    "little-video-studio": "local-video-studio-kids",
    "brief-to-page": "brief-to-page-app",
}
LAB = { "remotion-video-studio", "talefm", "adtivio", "ctv-payables", "tracker-list"}
CONCEPT_SITES = {"talefm": "https://goodbyte-studio.github.io/talefm-site/", "adtivio": "https://goodbyte-studio.github.io/adtivio-site/"}


class PortfolioParser(HTMLParser):
    def __init__(self, text):
        super().__init__()
        self.ids = []
        self.links = []
        self.images = []
        self.meta = {}
        self.canonical = None
        self.cards = {}
        self.card = None
        self.h1 = 0
        self.feed(text)

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if "id" in a:
            self.ids.append(a["id"])
        if tag == "h1":
            self.h1 += 1
        if tag == "article":
            self.card = a["id"]
            self.cards[self.card] = {"category": a["data-category"], "status": a["data-status"], "links": []}
        if tag == "a":
            self.links.append(a.get("href"))
            if self.card:
                self.cards[self.card]["links"].append(a.get("href"))
        if tag == "img":
            self.images.append(a)
        if tag == "meta":
            key = a.get("name", a.get("property"))
            if key:
                self.meta[key] = a.get("content")
        if tag == "link" and a.get("rel") == "canonical":
            self.canonical = a["href"]

    def handle_endtag(self, tag):
        if tag == "article":
            self.card = None


class SiteTests(unittest.TestCase):
    def setUp(self):
        self.text = (ROOT / "index.html").read_text(encoding="utf-8")
        self.page = PortfolioParser(self.text)

    def test_canonical_and_social_match_existing_public_site(self):
        self.assertEqual(self.page.canonical, SITE)
        self.assertEqual(self.page.meta["og:url"], SITE)
        self.assertEqual(self.page.meta["og:site_name"], "Goodbyte Studios")
        self.assertEqual(self.page.meta["twitter:card"], "summary_large_image")
        self.assertTrue(70 <= len(self.page.meta["description"]) <= 180)
        self.assertEqual(self.page.h1, 1)
        self.assertIn("Sitemap: " + SITE + "sitemap.xml", (ROOT / "robots.txt").read_text())
        urls = [e.text for e in ET.parse(ROOT / "sitemap.xml").iter()
                if e.tag.endswith("}loc")]
        self.assertEqual(urls, [SITE])

    def test_public_projects_and_existing_lab_anchors(self):
        self.assertEqual(set(self.page.cards), set(PUBLIC) | LAB | {"paperfill"})
        for card, repo in PUBLIC.items():
            self.assertIn("https://github.com/goodbyte-studio/" + repo, self.page.cards[card]["links"])
        self.assertEqual(self.page.cards["paperfill"]["links"], ["#paperfill", "https://goodbyte-studio.github.io/paper-fill-site/"])
        self.assertEqual(self.page.cards["paperfill"]["status"], "development")
        for card in LAB:
            self.assertEqual(self.page.cards[card]["links"], ["#" + card] + ([CONCEPT_SITES[card]] if card in CONCEPT_SITES else []))
            self.assertEqual(self.page.cards[card]["status"], "coming-soon")
        self.assertEqual([card for card, p in self.page.cards.items() if p["status"] == "released"], ["novelforge"])
        self.assertNotIn("https://github.com/goodbyte-studio/paper-fill", self.text)

    def test_all_links_and_anchors_are_safe_and_stable(self):
        self.assertEqual(len(self.page.ids), len(set(self.page.ids)))
        for href in self.page.links:
            self.assertIsNotNone(href)
            if href.startswith("#"):
                if href != "#":
                    self.assertIn(href[1:], self.page.ids)
            else:
                self.assertRegex(href, r"^https://(?:github\.com/goodbyte-studio(?:/|$)|goodbyte-studio\.github\.io/)")
        self.assertNotIn("fetch(", self.text)
        self.assertNotIn("donationUrl", self.text)

    def test_current_workflows_and_screenshot_are_explicit(self):
        self.assertIn("One local application for Normal and Kids", self.text)
        self.assertIn("The original Kids storyboard edition is preserved", self.text)
        self.assertIn("https://goodbyte-studio.github.io/local-video-studio/#general",
                      self.page.cards["local-video-studio"]["links"])
        self.assertIn("https://goodbyte-studio.github.io/local-video-studio/#kids",
                      self.page.cards["little-video-studio"]["links"])
        self.assertIn("default publishing flow needs no AI gateway", self.text)
        image = next(i for i in self.page.images if i["src"] == "assets/novelforge-editor.png")
        self.assertIn("NovelForge 2.5.0", image["alt"])
        self.assertEqual((image["width"], image["height"]), ("992", "665"))

    def test_structured_data_matches_the_public_cards(self):
        raw = re.search(r'<script type="application/ld\+json">(.*?)</script>', self.text, re.S)
        data = json.loads(raw.group(1))
        items = next(n for n in data["@graph"] if n["@type"] == "ItemList")
        self.assertEqual({item["item"]["url"].split("#")[-1]: item["item"]["sameAs"]
                          for item in items["itemListElement"]}, {**{key: "https://github.com/goodbyte-studio/" + value for key, value in PUBLIC.items()}, "paperfill": "https://goodbyte-studio.github.io/paper-fill-site/", **CONCEPT_SITES})

    def test_real_images_and_accessibility_contract(self):
        for image in self.page.images:
            path = ROOT / image["src"]
            self.assertTrue(path.is_file())
            self.assertTrue("alt" in image)
            self.assertGreater(int(image["width"]), 0)
            self.assertGreater(int(image["height"]), 0)
        self.assertIn("assets/novelforge-editor.png", self.text)
        self.assertIn('aria-live="polite"', self.text)
        self.assertIn('Skip to main content', self.text)
        self.assertIn('prefers-reduced-motion', self.text)
        self.assertIn('max-width:640px', self.text)
        self.assertIn('data-filter="released"', self.text)


if __name__ == "__main__":
    unittest.main()
