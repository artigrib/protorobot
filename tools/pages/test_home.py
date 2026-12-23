"""Run with python tools/pages/test_home.py from the repository root."""

import unittest
from functools import lru_cache
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urljoin, urlsplit


ROOT = Path(__file__).resolve().parents[2]
HOMES = ("/", "/en/")
JOURNEYS = {
    "top": ("hackathon/#prereg-sec", "hackathon/", "akce/#venture-workshop",
            "#makerspaces", "granty/", "#join"),
    "about": ("dilny/cesko/", "dilny/", "dilny/brno/", "granty/", "hackathon/#partner-contact"),
}


class Page(HTMLParser):
    def __init__(self):
        super().__init__()
        self.ids, self.sections, self.stack = [], {}, []
        self.links, self.preloads, self.hero_images = set(), [], []
        self.headings = 0

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if "id" in a:
            self.ids.append(a["id"])
        if tag == "section":
            self.stack.append(a.get("id"))
            if "id" in a:
                self.sections[a["id"]] = set()
        if tag == "h1":
            self.headings += 1
        if tag == "a" and "href" in a:
            self.links.add(a["href"])
            for section in self.stack:
                if section is not None:
                    self.sections[section].add(a["href"])
        if tag == "link" and a.get("rel") == "preload" and a.get("as") == "image":
            self.preloads.append((a.get("href"), a.get("imagesrcset"), a.get("imagesizes")))
        if tag == "img" and "top" in self.stack:
            self.hero_images.append((a.get("src"), a.get("srcset"), a.get("sizes")))

    def handle_endtag(self, tag):
        if tag == "section":
            self.stack.pop()


@lru_cache(maxsize=None)
def page(path):
    doc = Page()
    doc.feed((ROOT / path.lstrip("/") / "index.html").read_text(encoding="utf-8"))
    doc.close()
    return doc


class HomeTests(unittest.TestCase):
    def test_structure(self):
        self.assertEqual(list(page("/").sections), list(page("/en/").sections))
        for home in HOMES:
            with self.subTest(home=home):
                doc = page(home)
                self.assertEqual(doc.headings, 1)
                self.assertCountEqual(doc.ids, set(doc.ids))
                sections = list(doc.sections)
                self.assertLess(sections.index("about"), sections.index("partners"))

    def test_journeys(self):
        for home in HOMES:
            for section, destinations in JOURNEYS.items():
                with self.subTest(home=home, section=section):
                    expected = {p if p.startswith("#") else home + p for p in destinations}
                    self.assertFalse(expected - page(home).sections[section])

    def test_local_links(self):
        for home in HOMES:
            for href in sorted(page(home).links):
                url = urlsplit(urljoin(home, href))
                if url.scheme or url.netloc or not url.path.endswith("/"):
                    continue
                with self.subTest(home=home, href=href):
                    target = page(url.path)
                    if url.fragment:
                        self.assertIn(url.fragment, target.ids)

    def test_hero_preload(self):
        for home in HOMES:
            with self.subTest(home=home):
                doc = page(home)
                self.assertEqual(len(doc.preloads), 1)
                self.assertTrue(all(doc.preloads[0]))
                self.assertIn(doc.preloads[0], doc.hero_images)


if __name__ == "__main__":
    unittest.main()
