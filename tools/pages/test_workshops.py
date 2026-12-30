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
        self.regions, self.options = [], []
        self.canonical = None
        self.labels, self.controls, self.cards = set(), [], {}
        self.finder = self.label = self.heading = False
        self.card = self.mail_link = None
        html = (ROOT / path / "index.html").read_text(encoding="utf-8")
        self.feed(html)
        self.close()
        start = re.search(r"\bconst\s+D\s*=\s*", html).end()
        self.data = json.JSONDecoder().raw_decode(html, start)[0]
        self.places = self.data["places"]

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        key = a.get("id")
        if tag == "link" and a.get("rel") == "canonical":
            self.canonical = a["href"]
        if tag == "g" and "data-region" in a:
            self.regions.append(a)
        if tag == "option" and a.get("value"):
            self.options.append(a["value"])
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
                if a["href"].startswith("mailto:"):
                    self.mail_link = dict(href=a["href"], text="", target=a.get("target"))
                    self.card["mail"].append(self.mail_link)
        if tag == "article" and "card" in a.get("class", "").split():
            self.card = self.cards[key] = dict(attrs=a, name="", links=set(), tags=0, mail=[])
        if self.card is not None and "tag" in a.get("class", "").split():
            self.card["tags"] += 1
        if tag == "h3" and self.card is not None:
            self.heading = True

    def handle_data(self, data):
        if self.heading:
            self.card["name"] += data
        if self.mail_link is not None:
            self.mail_link["text"] += data

    def handle_endtag(self, tag):
        if tag == "form":
            self.finder = False
        elif tag == "label":
            self.label = False
        elif tag == "a":
            self.mail_link = None
        elif tag == "h3":
            self.heading = False
        elif tag == "article":
            self.card = None


class WorkshopTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.pages = {prefix + city: Directory(prefix + city)
                     for prefix in ("", "en/") for city in ("dilny", "dilny/brno", "dilny/cesko")}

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
                if not path.endswith("cesko"):
                    self.assertEqual(len(page.places), 5 if path.endswith("brno") else 10)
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
                elif not path.endswith("cesko"):
                    self.assertEqual(page.cards["m9"]["name"].strip(), "Maker Institute")

    def test_national_map_and_region_filter(self):
        sitemap = (ROOT / 'sitemap.xml').read_text(encoding="utf-8")
        for prefix in ("", "en/"):
            path = prefix + "dilny/cesko"
            page = self.pages[path]
            with self.subTest(path=path):
                self.assertEqual(page.canonical, f"https://protorobot.cz/{path}/")
                self.assertIn(f"<loc>{page.canonical}</loc>", sitemap)
                self.assertTrue(page.data["national"])
                self.assertFalse(page.data["districts"])
                self.assertIn("region", page.labels)
                self.assertIn("hands-on", page.labels)
                codes = {p["region"] for p in page.places}
                self.assertEqual(len(codes), 14)
                self.assertCountEqual(page.options, codes)
                self.assertCountEqual([g["data-region"] for g in page.regions], codes)
                for g in page.regions:
                    self.assertEqual(g["role"], "button")
                    self.assertTrue(g["aria-label"])
                    self.assertEqual(g["aria-controls"], "cards")
                self.assertEqual({p["mode"] for p in page.places}, {"workshop", "course", "service"})
                names = {p["name"] for p in page.places}
                self.assertEqual(len(names), len(page.places))
                for city in ("dilny", "dilny/brno"):
                    local = self.pages[prefix + city]
                    self.assertIn(f"/{path}/", local.links)
                    self.assertIn(f"/{prefix}{city}/", page.links)
                    self.assertTrue({p["name"] for p in local.places} <= names)
                self.assertNotIn("Hobbylab", names)
        self.assertEqual(self.pages["dilny/cesko"].places, self.pages["en/dilny/cesko"].places)

    def test_regional_sources_and_equipment(self):
        rows = json.loads((ROOT / "tools/pages/regions/places.json").read_text(encoding="utf-8"))
        page = self.pages["dilny/cesko"]
        listing = {p["name"]: p for p in page.places}
        self.assertEqual(len(listing), 13 + len(rows))
        for row in rows:
            with self.subTest(place=row["name"]):
                item = listing[row["name"]]
                self.assertIn(row["city"], item["search"])
                self.assertEqual(item["region"], row["region"])
                self.assertEqual(item["mode"], row["type"])
                self.assertTrue(row["street"])
                self.assertRegex(row["web"], r"^https?://")
                for lang, path in (("cs", "dilny/cesko"), ("en", "en/dilny/cesko")):
                    self.assertTrue(row[lang]["who"])
                    self.assertTrue(row[lang]["gear"])
                    card = self.pages[path].cards[f'm{item["n"]}']
                    self.assertIn(row["web"], card["links"])
                    self.assertTrue(any("google.com/maps/" in url for url in card["links"]))
                    for link in row["extra"]:
                        if isinstance(link, dict):
                            self.assertTrue(link[lang])
                            link = link["url"]
                        self.assertRegex(link, r"^https?://")
                        self.assertIn(link, card["links"])

    def test_city_pins_and_existing_deep_links(self):
        country = self.pages["dilny/cesko"]
        self.assertIn("FabLab Brno", country.cards["m10"]["name"])
        self.assertIn("Knihovna Třinec", country.cards["m50"]["name"])
        for path, number, name in (("dilny", 10, "Sdílená dílna PONK"),
                                   ("dilny/brno", 6, "Kreatárium · KJM Líšeň")):
            for prefix in ("", "en/"):
                page = self.pages[prefix + path]
                local = next(p for p in page.places if p["n"] == number)
                self.assertEqual(local["name"], name)
                national = next(p for p in country.places if p["name"] == name)
                self.assertEqual(national["tools"], local["tools"])
                self.assertEqual(national["acc"], local["acc"])
                box = page.data["box"]
                for axis in ("lat", "lon"):
                    self.assertLess(box[axis + "0"], local[axis])
                    self.assertLess(local[axis], box[axis + "1"])
                self.assertEqual(len(page.data["dpos"]), len(page.data["districts"]))

    def test_selection_ids_across_maps_and_languages(self):
        country = self.pages["dilny/cesko"].places
        by_name = {p["name"]: p["uid"] for p in country}
        self.assertEqual(len(by_name), len(country))
        for path, page in self.pages.items():
            with self.subTest(path=path):
                uids = [p["uid"] for p in page.places]
                self.assertEqual(len(uids), len(set(uids)))
                self.assertCountEqual(page.data["ids"], by_name.values())
                for uid in page.data["ids"]:
                    self.assertIs(type(uid), int)
                for place in page.places:
                    self.assertIs(type(place["uid"]), int)
                    self.assertEqual(place["uid"], by_name[place["name"]])
                if path.endswith("cesko"):
                    self.assertTrue(all(p["n"] == p["uid"] for p in page.places))
                else:
                    self.assertTrue(any(p["n"] != p["uid"] for p in page.places))
                if path.endswith("brno"):
                    local_ids = {p["n"]: p["uid"] for p in page.places}
                    self.assertEqual(local_ids[1], 10)
                    self.assertNotIn(5, local_ids)  # m5 is the relocation notice.

    def test_comparison_controls(self):
        for path, page in self.pages.items():
            with self.subTest(path=path):
                self.assertIn("hidden", page.elements["selection-bar"][1])
                tag, attrs = page.elements["comparison"]
                self.assertEqual(tag, "dialog")
                self.assertEqual(attrs["aria-labelledby"], "comparison-title")
                self.assertRegex(page.elements["comparison-title"][0], r"^h[1-6]$")
                self.assertEqual(page.elements["compare-open"][0], "a")
                for key in ("compare-clear", "compare-copy"):
                    tag, attrs = page.elements[key]
                    self.assertEqual(tag, "button")
                    self.assertEqual(attrs["type"], "button")

    def test_equipment_facets(self):
        for path, page in self.pages.items():
            with self.subTest(path=path):
                tools = [a["value"] for a in page.controls
                         if a.get("name") == "tool" and a.get("type") == "checkbox"]
                self.assertCountEqual(tools, {t for place in page.places for t in place["tools"]})
                self.assertEqual(set(tools), {"print", "laser", "cnc", "solder", "weld"})
        places = {p["name"]: set(p["tools"]) for p in self.pages["dilny/cesko"].places}
        self.assertNotIn("cnc", places["HW Lab Praha"])  # CNC embroidery only
        self.assertNotIn("laser", places["HYB4 Cirkulární dílna"])
        self.assertIn("cnc", places["Sdílená dílna PONK"])
        self.assertTrue({"print", "laser", "solder"} <= places["Otevřená dílna · SVČ Rosice"])
        self.assertTrue({"print", "laser", "cnc", "solder"} <= places["SIT Port Dílna"])
        self.assertTrue({"cnc", "laser", "weld"} <= places["Fajna Dilna"])

    def test_public_contact_links(self):
        prague = {1: "brmlab@brmlab.cz", 2: "dilna@techlib.cz",
                  3: "hwlab@hwlabpraha.cz", 4: "dilna@kampushybernska.cz",
                  5: "info@prusalab.cz", 6: "info@taktpraha.cz",
                  9: "info@makerinstitute.cz"}
        brno = {3: "incentrum@kjm.cz", 4: "david.skaroupka@vut.cz"}
        for path, page in self.pages.items():
            with self.subTest(path=path):
                expected = brno if path.endswith("brno") else prague
                if path.endswith("cesko"):  # Same records, keyed by national ID.
                    expected = {p["uid"]: book[p["n"]]
                                for city, book in (("dilny", prague), ("dilny/brno", brno))
                                for p in self.pages[city].places if p["n"] in book}
                for key, card in page.cards.items():
                    address = expected.get(int(key[1:]))
                    links = [dict(href="mailto:" + address, text=address, target=None)] if address else []
                    self.assertEqual(card["mail"], links)

    def test_equipment_search_in_both_languages(self):
        for path, page in self.pages.items():
            with self.subTest(path=path):
                keywords = {p["n"]: p["search"].casefold() for p in page.places}
                if path.endswith("cesko"):
                    for term in ("plzeň", "ostrava", "cnc", "pájení", "soldering"):
                        self.assertTrue(any(term in text for text in keywords.values()))
                elif path.endswith("brno"):
                    # The library's printers should be discoverable by task in either language.
                    for term in ("3d", "print", "tisk"):
                        self.assertIn(term, keywords[3])
                else:
                    # HYB4's description explicitly rules out both tools.
                    self.assertEqual({n for n, s in keywords.items() if "laser" in s}, {2, 3, 5, 10})
                    self.assertNotIn("3d", keywords[4])
                    self.assertIn("maker institute", keywords[9])


if __name__ == "__main__":
    unittest.main()
