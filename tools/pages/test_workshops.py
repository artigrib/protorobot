"""Run with python tools/pages/test_workshops.py from the repository root."""

import json
import re
import unittest
from html.parser import HTMLParser
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
ACCESS = {"public", "members", "students"}


class Directory(HTMLParser):
    def __init__(self, path):
        super().__init__()
        self.ids, self.elements, self.links = [], {}, set()
        self.labels, self.controls, self.cards = set(), [], {}
        self.finder = self.label = self.heading = False
        self.card = None
        html = (ROOT / path / "index.html").read_text(encoding="utf-8")
        self.feed(html)
        self.close()
        start = re.search(r"\bconst\s+D\s*=\s*", html).end()
        self.places = json.JSONDecoder().raw_decode(html, start)[0]["places"]

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        key = a.get("id")
        if key:
            self.ids.append(key)
            self.elements[key] = (tag, a)
        if tag == "form":
            self.finder = key == "finder"
        if tag == "label":
            self.label = True
            self.labels.add(a.get("for"))
        if tag == "input" and self.finder:
            self.controls.append(a)
            if self.label:
                self.labels.add(key)
        if tag == "a" and a.get("href"):
            self.links.add(a["href"])
            if self.card is not None:
                self.card["links"].add(a["href"])
        if tag == "article" and "card" in a.get("class", "").split():
            self.card = self.cards[key] = dict(attrs=a, name="", links=set(), tags=0)
        if self.card is not None and "tag" in a.get("class", "").split():
            self.card["tags"] += 1
        if tag == "h3" and self.card is not None:
            self.heading = True

    def handle_data(self, data):
        if self.heading:
            self.card["name"] += data

    def handle_endtag(self, tag):
        if tag == "form":
            self.finder = False
        elif tag == "label":
            self.label = False
        elif tag == "h3":
            self.heading = False
        elif tag == "article":
            self.card = None


class WorkshopTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.pages = {prefix + city: Directory(prefix + city)
                     for prefix in ("", "en/") for city in ("dilny", "dilny/brno")}

    def test_finder_precedes_map(self):
        for path, page in self.pages.items():
            with self.subTest(path=path):
                self.assertCountEqual(page.ids, set(page.ids))
                self.assertEqual(page.elements["map"][0], "svg")
                for key in ("finder", "workshop-search", "shown"):
                    self.assertLess(page.ids.index(key), page.ids.index("map"))
                self.assertIn("workshop-search", page.labels)
                searches = [a.get("id") for a in page.controls if a.get("type") == "search"]
                access = [a["value"] for a in page.controls
                          if a.get("name") == "access" and a.get("type") == "checkbox"]
                self.assertIn("workshop-search", searches)
                self.assertCountEqual(access, ACCESS)
                self.assertEqual(page.elements["shown"][1]["role"], "status")
                self.assertIn("#h-list", page.links)
                self.assertLess(page.ids.index("h-list"), page.ids.index("cards"))

    def test_cards_available_without_javascript(self):
        for path, page in self.pages.items():
            with self.subTest(path=path):
                self.assertEqual(len(page.places), 4 if path.endswith("brno") else 9)
                self.assertCountEqual(page.cards.keys(), [f'm{p["n"]}' for p in page.places])
                for place in page.places:
                    card = page.cards[f'm{place["n"]}']
                    self.assertNotIn("hidden", card["attrs"])
                    self.assertEqual(card["attrs"]["data-access"], place["acc"])
                    self.assertIn(place["acc"], ACCESS)
                    self.assertEqual(card["name"].strip(), place["name"])
                    self.assertTrue(card["links"])
                    self.assertGreater(card["tags"], 0)
                if path.endswith("brno"):
                    self.assertEqual(page.elements["m5"][0], "aside")
                    self.assertNotIn("m5", page.cards)
                else:
                    self.assertEqual(page.cards["m9"]["name"].strip(), "Maker Institute")

    def test_equipment_search_in_both_languages(self):
        for path, page in self.pages.items():
            with self.subTest(path=path):
                keywords = {p["n"]: p["search"].casefold() for p in page.places}
                if path.endswith("brno"):
                    # The library's printers should be discoverable by task in either language.
                    for term in ("3d", "print", "tisk"):
                        self.assertIn(term, keywords[3])
                else:
                    # HYB4's description explicitly rules out both tools.
                    self.assertEqual({n for n, s in keywords.items() if "laser" in s}, {2, 3, 5})
                    self.assertNotIn("3d", keywords[4])
                    self.assertIn("maker institute", keywords[9])


if __name__ == "__main__":
    unittest.main()
