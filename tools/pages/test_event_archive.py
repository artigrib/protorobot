"""Static event archive link and inherited stylesheet contracts."""

import re
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]


def read(path):
    return (ROOT / path).read_text(encoding="utf-8")


class EventArchiveTests(unittest.TestCase):
    def test_archive_jump_and_direct_resources(self):
        for prefix in ("", "en/"):
            with self.subTest(prefix=prefix):
                page = read(prefix + "akce/index.html")
                main = re.search(r'<main id="main">.*?</main>', page, re.S).group()
                self.assertEqual(main.count('id="past-events"'), 1)
                self.assertIn('href="#past-events"', main.split('<ol class="ev">', 1)[0])
                heading, archive = main.split('id="past-events" tabindex="-1"', 1)
                archive = archive.split("</ol>", 1)[0]
                self.assertEqual(re.findall(r'<time datetime="([^"]+)">[^<]*2026</time>', archive),
                                 ["2026-11-26", "2026-10-23"])
                self.assertEqual(re.findall(r"<h3>#(\d+)", archive), ["1", "0"])
                self.assertNotIn("<h2>#", archive)
                cards = re.findall(r'<li class="e e--past">.*?</li>', archive, re.S)
                self.assertEqual(len(cards), 2)
                for card, number, media in zip(cards, (1, 0), ("slides", "recordings")):
                    route = f"/{prefix}{number}/"
                    links = re.findall(r'href="([^"]+)"', card)
                    self.assertEqual(links, [route + "#" + media, route + "#photos", route])
                    destination = read(f"{prefix}{number}/index.html")
                    for fragment in (media, "photos"):
                        self.assertEqual(destination.count(f'id="{fragment}"'), 1)
                self.assertIn('id="venture-workshop"', heading)
                self.assertIn('id="build-season"', heading)

    def test_build_season_inherits_current_events_styles(self):
        for prefix in ("", "en/"):
            with self.subTest(prefix=prefix):
                events = re.findall(r"<style>.*?</style>", read("akce/index.html"), re.S)
                build = re.findall(r"<style>.*?</style>", read(prefix + "hackathon/index.html"), re.S)
                self.assertEqual(len(events), 2)
                self.assertEqual(build[:2], events)


if __name__ == "__main__":
    unittest.main()
