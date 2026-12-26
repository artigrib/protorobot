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

    def test_archive_fragment_targets_focus_without_script(self):
        for prefix in ("", "en/"):
            for number, fragments in (
                (0, ("main", "photos", "recordings")),
                (1, ("main", "photos", "slides", "speakers", "programme", "where", "jobs")),
            ):
                with self.subTest(prefix=prefix, number=number):
                    page = read(f"{prefix}{number}/index.html")
                    for fragment in fragments:
                        self.assertIn(f'href="#{fragment}"', page)
                        targets = re.findall(
                            rf'<(?:main|section)\b[^>]*\bid="{fragment}"[^>]*>', page)
                        self.assertEqual(len(targets), 1, fragment)
                        self.assertIn('tabindex="-1"', targets[0], fragment)

    def test_brno_report_has_past_event_context(self):
        for prefix, status, heading, schedule_note in (
            ("", "Proběhlo · 26. 11. 2026", "Původní program",
             "Časy níže vycházejí z původního harmonogramu večera."),
            ("en/", "Past event · 26 Nov 2026", "Original programme",
             "The times below are from the original schedule for the evening."),
        ):
            with self.subTest(prefix=prefix):
                page = read(prefix + "1/index.html")
                hero = page.split('<section class="hero" id="top"', 1)[1].split("</section>", 1)[0]
                self.assertIn(f'<p class="archive-status">{status}</p>', hero)
                self.assertIn("""data-faces='[["PROTO","ROBOT"],["#1","BRNO"]]'""", hero)
                self.assertIn(f"<h2>{heading}</h2>", page)
                self.assertIn(schedule_note, page)
                self.assertNotRegex(page, r"přihlášky v&nbsp;registraci|sign up at registration")
                self.assertNotRegex(page, r"Robotickou ruku uvidíte|The robot hand is on the demo table")
                self.assertNotRegex(page, r"Program běží|The programme runs")
                self.assertNotRegex(page, r'<a\b[^>]*href="[^"]*luma\.com/sxk08o64')
                # Keep the original schedule and photo chronology distinct.
                self.assertIn('20:25+01:00', page)
                self.assertIn('<time>20:30</time>', page)

    def test_brno_speaker_details_fit_five_row_grid(self):
        for prefix in ("", "en/"):
            with self.subTest(prefix=prefix):
                page = read(prefix + "1/index.html")
                speakers = re.search(r'<section\b[^>]*\bid="speakers"[^>]*>(.*?)</section>', page, re.S)[1]
                cards = re.findall(r'<article class="spk">.*?</article>', speakers, re.S)
                self.assertEqual(len(cards), 8)
                for card in cards:
                    self.assertEqual(card.count('class="spk__note"'), 1)
                    if 'class="deck-link"' in card:
                        # Keep link and biography in one grid item, not two
                        # competing for the last row of the five-row subgrid.
                        self.assertRegex(card, r'<div class="spk__details">\s*<a class="deck-link"[^>]+>[^<]+</a>\s*<p class="spk__note">[^<]+</p>\s*</div>')
                    else:
                        self.assertNotIn('class="spk__details"', card)
                self.assertEqual(speakers.count('class="deck-link"'), 4)
                self.assertEqual(speakers.count('class="spk__details"'), 4)

    def test_brno_partner_row_fits_the_hero(self):
        for prefix in ("", "en/"):
            with self.subTest(prefix=prefix):
                page = read(prefix + "1/index.html")
                scales = dict(re.findall(r"\.co--([\w-]+)\{--k:([\d.]+)\}", page))
                logos = re.findall(r'class="co co--([\w-]+)"[^>]*><img width="(\d+)" height="(\d+)"', page)
                self.assertEqual(len(logos), 15)
                # The desktop strip uses one gap before the logos, then double gaps.
                widths = sum(float(scales[name]) * int(w) / int(h) for name, w, h in logos)
                gap = float(re.search(r"--u:calc\(var\(--lu\) \* ([\d.]+)\)", page)[1])
                reserved, divisor = re.search(r"--lu:min\(48px,5\.4vh,\(100vw - (\d+)px\) / ([\d.]+)\)", page).groups()
                for viewport in (1100, 1363, 1440, 1920, 2560):
                    unit = min(48, (viewport - int(reserved)) / float(divisor))
                    row = (widths + (2 * len(logos) - 1) * gap) * unit
                    # Label, side gutters and a non-overlay scrollbar.
                    self.assertLessEqual(row + 72 + 20 + 15, viewport)

    def test_brno_jobs_use_sponsor_job_board(self):
        board = "https://jobs.ashbyhq.com/revelrobotics"
        careers = "https://revelrobotics.com/careers-culture"
        for prefix in ("", "en/"):
            with self.subTest(prefix=prefix):
                page = read(prefix + "1/index.html")
                jobs = re.search(r'<section class="mod jobs" id="jobs"[^>]*>.*?</section>', page, re.S).group()
                toast = re.search(r'<aside class="sponsor-toast".*?</aside>', page, re.S).group()
                self.assertEqual(re.findall(r'href="([^"]+)"', jobs), [board, careers])
                self.assertEqual(jobs.count('target="_blank" rel="noopener"'), 2)
                self.assertNotIn(board + "/", page)
                self.assertNotIn("data-lines=", toast)
                self.assertNotIn("data-cycle-seconds=", toast)
                self.assertNotIn("sponsor-toast__live", toast)
                self.assertNotRegex(jobs + toast, r"Biosignal ML Scientist|Data Collection (?:Operations Lead|Engineer)")
                self.assertEqual(page.count('id="jobs"'), 1)
                self.assertIn('href="#jobs"', toast)
                self.assertIn('data-snooze-days="7"', toast)
                self.assertIn('class="sponsor-toast__x"', toast)

    def test_build_season_inherits_current_events_styles(self):
        for prefix in ("", "en/"):
            with self.subTest(prefix=prefix):
                events = re.findall(r"<style>.*?</style>", read("akce/index.html"), re.S)
                build = re.findall(r"<style>.*?</style>", read(prefix + "hackathon/index.html"), re.S)
                self.assertEqual(len(events), 2)
                self.assertEqual(build[:2], events)


if __name__ == "__main__":
    unittest.main()
