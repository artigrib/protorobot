"""Run with python tools/pages/test_build_season.py from the repository root."""

import unittest
from html.parser import HTMLParser
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
REQUIRED = {
    "participant": {"name", "email", "role", "city", "track", "project"},
    "partner": {"name", "email", "organisation", "interest"},
}
CONSENTS = {"consent_hiring", "consent_partners"}


class Page(HTMLParser):
    def __init__(self, prefix):
        super().__init__()
        self.ids, self.links, self.main_links = [], set(), set()
        self.forms, self.controls, self.fallbacks = {}, [], set()
        self.details, self.sections = [], []
        self.intro = []
        self.in_intro = False
        self.image_preloads = []
        self.partner_choices = []
        self.kind = self.fallback = None
        self.main = False
        self.feed((ROOT / prefix.lstrip("/") / "hackathon/index.html").read_text(encoding="utf-8"))
        self.close()

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if "id" in a:
            self.ids.append(a["id"])
        if tag == "link" and a.get("rel") == "preload" and a.get("as") == "image":
            self.image_preloads.append(a)
        if tag == "main":
            self.main = True
            self.in_intro = True
        if tag == "section":
            self.in_intro = False
            self.sections.append(a.get("id"))
        if self.in_intro:
            self.intro.append((tag, a))
        if tag == "details":
            self.details.append(a.get("id"))
        if tag == "form":
            self.kind = a["data-kind"]
            self.forms[self.kind] = a
        if self.kind and tag in ("input", "select", "textarea"):
            self.controls.append((self.kind, a, tuple(self.details)))
        if "fallback" in a.get("class", "").split() and "hidden" not in a:
            self.fallback = tag
        if tag == "a" and "href" in a:
            if "data-interest" in a:
                self.partner_choices.append(a)
            self.links.add(a["href"])
            if self.main:
                self.main_links.add(a["href"])
            if self.fallback and not self.kind and a["href"].startswith(("https://", "mailto:")):
                self.fallbacks.update(self.sections)

    def handle_endtag(self, tag):
        if tag == "main":
            self.main = False
        if tag == "section":
            self.sections.pop()
        if tag == "details":
            self.details.pop()
        if tag == "form":
            self.kind = None
        if tag == self.fallback:
            self.fallback = None


class BuildSeasonTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.pages = {prefix: Page(prefix) for prefix in ("/", "/en/")}

    def test_intro_actions_and_archive(self):
        for prefix, page in self.pages.items():
            with self.subTest(prefix=prefix):
                links = [a["href"] for tag, a in page.intro if tag == "a"]
                self.assertEqual(links, ["#prereg-sec", "#partners"])
                self.assertIn("figcaption", [tag for tag, _ in page.intro])
                self.assertIn(prefix + "1/", page.main_links)

    def test_mobile_skips_archive_photo(self):
        for prefix, page in self.pages.items():
            with self.subTest(prefix=prefix):
                mobile = "(max-width:820px)"
                sources = [a for tag, a in page.intro if tag == "source" and a.get("media") == mobile]
                self.assertTrue(any(a["srcset"].startswith("data:image/") for a in sources))
                photos = {a["src"] for tag, a in page.intro if tag == "img"}
                self.assertIn("/img/1/gal/l-8996.webp", photos)
                for preload in page.image_preloads:
                    if preload.get("href") in photos:
                        self.assertEqual(preload.get("media"), "not all and " + mobile)

    def test_form_contract_and_fallbacks(self):
        for prefix, page in self.pages.items():
            with self.subTest(prefix=prefix):
                self.assertEqual(set(page.forms), set(REQUIRED))
                self.assertTrue({"prereg-sec", "partners"} <= page.fallbacks)
                for kind, form in page.forms.items():
                    self.assertIn("hidden", form)
                    self.assertEqual(form["method"].lower(), "post")
                    self.assertIn(form["aria-labelledby"], page.ids)
                    names = {a["name"] for k, a, _ in page.controls if k == kind and "required" in a}
                    self.assertEqual(names, REQUIRED[kind])

    def test_independent_optional_contact_sharing(self):
        for prefix, page in self.pages.items():
            with self.subTest(prefix=prefix):
                sharing = [(k, a, d) for k, a, d in page.controls if d == ("sharing",)]
                self.assertCountEqual([a["name"] for _, a, _ in sharing], CONSENTS)
                for kind, a, details in page.controls:
                    if a.get("name") in CONSENTS:
                        self.assertEqual((kind, a["type"], details), ("participant", "checkbox", ("sharing",)))
                        self.assertFalse({"required", "checked", "disabled"} & a.keys())

    def test_optional_project_equipment(self):
        for prefix, page in self.pages.items():
            with self.subTest(prefix=prefix):
                groups = {}
                for kind, a, details in page.controls:
                    if details != ("equipment",):
                        continue
                    self.assertEqual(kind, "participant")
                    self.assertFalse({"required", "checked"} & a.keys())
                    groups.setdefault(a["name"], []).append(a.get("value"))
                self.assertTrue({"3dprinter", "cnc", "motors", "sensors"} <= set(groups["hw_access"]))
                self.assertEqual(groups["hw_access"], groups["bring_hw_what"])
                self.assertCountEqual(groups["bring_hw"], ["yes", "maybe", "no", ""])
                self.assertIn("hw_access_other", groups)
                self.assertIn("bring_hw_other", groups)

    def test_structure_and_fragments(self):
        for prefix, page in self.pages.items():
            with self.subTest(prefix=prefix):
                self.assertCountEqual(page.ids, set(page.ids))
                self.assertLess(page.ids.index("prereg-sec"), page.ids.index("partners"))
                for href in page.links:
                    if href.startswith("#"):
                        self.assertIn(href[1:], page.ids)

    def test_partner_entry_choices(self):
        for prefix, page in self.pages.items():
            with self.subTest(prefix=prefix):
                self.assertEqual([a["data-interest"] for a in page.partner_choices],
                                 ["challenge", "technology", "residency"])
                for a in page.partner_choices:
                    self.assertEqual(a["href"], "#partner-contact")
                    self.assertIn("hidden", a)
                interests = [a for k, a, _ in page.controls
                             if k == "partner" and a.get("name") == "interest"]
                self.assertEqual([a["value"] for a in interests],
                                 ["challenge", "technology", "residency", "unsure"])
                self.assertTrue(all(a["type"] == "radio" and "required" in a
                                    and "checked" not in a for a in interests))
                first = next(a for k, a, _ in page.controls if k == "partner")
                self.assertEqual(first["name"], "interest")

    def test_localised_resources(self):
        for prefix, page in self.pages.items():
            with self.subTest(prefix=prefix):
                for path in ("akce/#venture-workshop", "dilny/cesko/", "dilny/", "dilny/brno/"):
                    self.assertIn(prefix + path, page.main_links)


if __name__ == "__main__":
    unittest.main()
