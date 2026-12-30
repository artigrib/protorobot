# PROTO ROBOT #0 landing

Static site, no build step. Live at https://protorobot.cz (Czech) and https://protorobot.cz/en/ (English).

    index.html      Czech version (protorobot.cz/)
    en/index.html   English version (protorobot.cz/en/)
    img/            greyscale images (the orange duotone is CSS)
                    .webp files are what the pages load; the .jpg/.png next to them are the sources
                    og.jpg is the social preview: Reachy Mini (Pollen product photo) with the logo band (stays JPEG for crawlers)
    video/          H.264 clips (not used on the page since the program became a timetable)
    CNAME           custom domain for GitHub Pages (protorobot.cz)

The two pages are separate files with the same layout. Any change to content or styles has to be made in both.
Asset paths are absolute (/img/, /video/), so the site must live at the domain root, which it does with the custom domain.

## What is on the page

One system: the two posters (hero and the closing Register block) are centred, everything people read
sits on the left axis. The hero title is the page title (the intro h1 is visually hidden), every section heading
uses the same h2, and decoration without a job is left out.

Two shapes: a pill is something you press (orange pill = register), everything else is a rectangle
(photos, robot tiles, Live demo and step labels, the black hero badge). One lead size for the intro,
venue and registration text, at most ~60 characters a line. Nothing fades in on scroll.

1. Hero: carousel, PROTO ROBOT title centred and still; the black badge under it turns to the next fact with each photo (what / when / where)
2. Intro: who it is for, and one row: date and time → Program, place → Venue, orange Register on Luma.
   Details live once, in their own sections; the talk languages sit on the 19:00 line.
   Above the text, right under the hero, the line-up (.lineup, one row on phones from ~375px): "Partneři / Partners": EDIH CTU (logo they sent, recoloured black; they share the event
   on their LinkedIn), ČAUI (both --h 46px), then Maker Faire (40px); 85% of that on phones. Maker Faire's site SVG recoloured, ČAUI from the PDFs the association sent
   (partner-caai.svg Czech, partner-caai-en.svg English). Also FEL ČVUT (English logo only, ask Radovan Suk for the Czech one), REVEL Robotics (box with the name cut out,
   from brand/duotone) and Printed Robotics (wordmark SVG, links to printedrobotics.cz). Six logos: one row on wide screens,
   two rows of three below 1200px, in the banner order. Source files for all partners live in brand/. Pracovna has no logo on the page: its sign is in the first venue photo.
   The speakers' companies sit on the first screen instead: .hero__cos at the bottom of the hero, "Řečníci z / Speakers from"
   Hugging Face, Pollen Robotics, Integra Robotics (white; logo-integra-light.svg is the mark redrawn for dark backgrounds;
   add Robotservice the same way once Tomáš sends a logo).
   Only the speakers' companies and these three partners; no other organisations' logos (no investors, no registrants).
   Not "backed by": nobody here funds the event.
3. (The ticker was removed: its Register moved into the intro row.)
4. Speakers (a company logo sits right before its own name in the company line: an <img height="18" alt=""> inside
   that company's <span class="spk__co">, shown in greyscale to match the line-up; Fabien has Pollen + Hugging Face, Vítek has the
   Integra square mark (cut from the logo on integrarobotics.cz), Konečný gets his once he sends it; Bruna has none): four cards ordered by prominence, not by running order (Danieau, Vítek, Bruna, Konečný; the same goes for the line-up: Hugging Face first) (photo, LinkedIn, talk title, one-line note; optional "Live demo"
   and robot tile). On phones each card is photo left, text right
5. Program: three lines, 18:00 / 19:00 / 21:00
6. Venue: address, how to get in, map link, the way in as three photos (street, café, hall)
7. Register: centred closing block before the footer (one Luma button, follow on Luma). No separate
   calendar button: Luma offers it after registering, and a second button invites "added to calendar" instead of registering
(The separate Partners section at the bottom was folded into the line-up under the intro.)

Register appears three times: the header pill, the intro row and the closing block. The footer is plain text links.
The section menu is an icon-only round button (two bars, a cross while open; aria-label "Menu"). On phones it starts folded
so the hero stays clear; on desktop the section pills show at the top and fold into the button once the hero scrolls away.
The partners row under the hero is centred and always one row (on phones the logo heights follow the screen width).

Every Register link opens Luma's checkout window on the page (embed.lu.ma/checkout-button.js, data-luma-* attributes).
If the script fails, the link opens the Luma event page as before. Each link tags registrations with
data-luma-utm-source (web-header-cs, web-ticker-en, ...) and page views with the same utm_source in the URL,
so Luma → Insights / Guests shows which button converts (web-header, web-intro, web-final; web-ticker and web-footer are retired).

Event details for search engines (date, venue, speakers) live in the JSON-LD block in the head of each page.

## After #0 (since 26 Oct 2026)

    index.html, en/index.html   series page between meetups: "#1 coming soon", follow on Luma, 6 photos from #0, link to /0/
    0/index.html, en/0/index.html   permanent archive of #0: program as it ran, speakers (stage photos), all 27 photos, partners
    img/0/      web copies of the #0 photos (h- landscape hero; v-N- portrait hero: hand-composed 2:3 frames pinned to the top
                of the phone hero (78% high), cropped so faces and robot heads sit above the centred title; sp- speakers; g- gallery 900x600),
                brightened before the orange duotone because the room was dark
    brand/photos/0/   the 27 JPEGs (2400px) from the RAW files; gallery tiles link to them
    img/0/l-*.webp    1800px copies for the photo viewer (dialog#lb): arrows, swipe, Esc, phone Back closes it;
                      without JS the tiles still open the original JPEG
    .nums           #0 in numbers under the partner row on /0/ only (home has one short line above its photos): 143 registered, ~100 in the room, 4 talks,
                    3 live demos (AgiBot X2 Ultra, Reachy Mini, Krabičák); one line on who registered (73 engineers/researchers, 37 students, 31 founders).
                    Investors named only generically; KORD speaker without the former employer.
    img/og-series-cs.jpg / -en.jpg   social preview of the homepage ("#1 coming soon"); /0/ keeps og.jpg

The event registration (Luma checkout, evt-5Jn9XJ4x8XfOmyL) is gone from all pages; every orange button now follows
the series on Luma. When #1 has a date, rebuild the homepage as its landing page (the #0 page is the template),
and add /1/ after it happens. Talk recordings go into the program list on /0/ (placeholder line there).
Old hero photos from other events (img/card-*, h-*, v-*) are no longer used.

## Prague recording links

The Czech and English /0/ pages share `0/recordings.js`. Keep the recording IDs
and chapter start times in both PR_LECTURES lists aligned. The original
`#02-vitek-humanoids` opens the talk at the start. A chapter link such as
`#02-vitek-humanoids-t99` opens at 1:39 without autoplay. Switching languages
returns to the selected chapter. Ordinary playback leaves the shared URL unchanged.
Run `node --test tools/pages/recordings.test.js` for offline navigation tests.

## Workshop finder

Run `python3 tools/pages/gen.py .` to rebuild the Czechia, Prague and Brno directories in Czech and English.
The generator writes workshop cards into HTML so visitors can read them without JavaScript.
Search uses names, areas, workshop types, equipment and access category labels in both languages. Keep equipment labels explicit.
Historical notes and access descriptions can mention tools a workshop does not have.

The national map at `/dilny/cesko/` counts matching places per region. Selecting a region filters the list.
It reuses the Prague and Brno records from `gen.py` and adds `tools/pages/regions/places.json`.
When adding a place, include its region code, address, website, access rules and equipment in both languages.
The `extra` list accepts URLs or objects with `url`, `cs` and `en` fields for named links, such as fees or booking.
Use `workshop` for hands-on access, `course` for organised classes and `service` for staff-operated equipment.
Assign each record a permanent positive integer `uid` above the highest existing one. Never recycle an ID.
The national directory uses this number for its card and shared selections. For a new Prague or Brno location include a `pin` object
with its city-specific `n`, latitude `lat` and longitude `lon`. Brno reserves number 5 for the relocation notice.
The SVG boundaries in `regions/paths.json` are adapted from Jindra Lacko's regional map (see `regions/LICENSE.txt`).

Cards with pins offer a Show on map button when JavaScript is available, returning keyboard focus to the corresponding pin.
Published contact e-mail addresses are native links and remain readable without JavaScript.

City maps use approximate positions. A workshop without a published address stays in the list without a pin.
Selecting several access categories shows their union. Clearing them includes all categories.
Equipment checkboxes require all selected machines. They use equipment tags, independent of the text search.
Share the filtered view by copying the URL, e.g. `/dilny/cesko/#find?access=public&tool=print&tool=solder&hands=1`.
The area switch carries search, access and equipment filters. The language switch also keeps the region and hands-on selection.

The comparison controls in `dilny/compare.js` and `dilny/compare.css` enhance the generated cards.
Each `pick` parameter in the URL fragment is a national ID, even on city pages. Selection order determines column order.
The selection survives filter changes and travels with area and language links. It is not stored on a server.
Copy link opens the national comparison without any of the sender's search filters.
For example, `/dilny/cesko/#find?pick=3&pick=10&pick=24&compare=1` compares HW Lab Praha, FabLab Brno and SIT Port.
Check that changing language keeps the comparison open, removing one place updates the link and closing it retains the selection.

Check both languages after editing the data. A public laser search in Prague should find NTK, HW Lab and PONK.
Public 3D printing in Brno should find both KJM branches. Check that clearing filters restores the full list and that
the Brno relocation notice at `#m5` remains separate from the results.
Run `node --test tools/pages/workshop_navigation.test.js` for the map/list navigation regression tests (DOM substitutes; not a browser layout test).

## Editing tips

- Speaker photos: square, greyscale, cropped so the head fills about the same share of the frame on every card.
- New images: add the source to img/, convert to .webp (quality ~78) and reference the .webp.
- After changing og.jpg, bump the `?v=` number in the og:image meta tags so Telegram and LinkedIn fetch the new one.
- Hero slides after the first load one beat ahead. video/ is no longer used on the page.

## Deploy

GitHub Pages serves the main branch from the repository root. Pushing to main publishes within a minute or two.
DNS: `protorobot.cz` A records → 185.199.108.153, 185.199.109.153, 185.199.110.153, 185.199.111.153; `www` CNAME → `<github-user>.github.io`.

## Grants catalogue

Run `python3 tools/pages/gen_granty.py .` to build both languages, then
`node --test tools/pages/grant_search.test.js` to check the filters and calendar.
Search matches the name, category, amount and description in either language without accents.
Search, type and availability apply to the list and the next 90 days together.
The catalogue preserves all three filters in a `#find?` fragment on reload and when switching languages. Ordinary section links remain valid; clearing filters removes the filter fragment. Run `node --test tools/pages/grant_navigation.test.js` for offline navigation regression tests.

The default excludes closed programmes. A listing is not proof that applications are open.
Use ROLLING for ongoing programmes without dates. For rolling applications with scheduled
review rounds, keep status="rolling" and use batch dates. Mark pauses and closures explicitly
if dates alone cannot describe them. Timed cut-offs use Brussels time.

## Page generators

    tools/pages/gen.py, country.py, tpl.html   build dilny/ and en/dilny/ (see Workshop finder above)
    tools/pages/gen_granty.py, tpl_granty.html   build granty/ and en/granty/ (programmes are in gen_granty.py)
    Run from the repo root: python3 tools/pages/gen.py . && python3 tools/pages/gen_granty.py .
    Edit the data or templates there, never the generated index.html files by hand.

## Generated pages

Some pages are written by scripts in tools/pages. Edit the script or template, then run it from the repo root:

    python3 tools/pages/gen.py .          /dilny/, /dilny/brno/, /dilny/cesko/ and their /en/ versions (template tpl.html)
    python3 tools/pages/gen_granty.py .   /granty/ and /en/granty/ (template tpl_granty.html, base CSS from tpl.html)
    python3 tools/pages/gen_akce.py .     /akce/ and /en/akce/ (reads CSS from the generated granty and dilny pages, so run it last)
    python3 tools/pages/gen_hackathon.py .   /hackathon/ and /en/hackathon/ (Build Season concept, partner form, pre-registration; reads CSS from /akce/, so run it after gen_akce.py)
                                          FORM_ENDPOINT at the top must be set before publishing: without it only the contact fallback is shown

Header and footer are shared by every page. Their markup lives in tools/pages/chrome.py, their styles in /site.css and their
behaviour in /site.js. The three generators call chrome.py themselves; after editing a hand-made page's header or footer, or the
menu itself, run it on its own (it rewrites all pages listed in its PAGES table and is safe to run twice):

    python3 tools/pages/chrome.py

A new page gets the shared header by adding it to PAGES with an old-style `<header class="top">…</header>` and
`<footer class="foot">…<div class="foot__meta">…</div></footer>` placeholder in its HTML.

As of 9 Dec 2026 these three reproduce the published pages exactly. The home page, /0/, /1/ and /vyzkum/ are edited by hand:
gen_1.py and redesign_0.py are old one-off scripts and would overwrite the current pages.

## Build Season forms

The two forms on /hackathon/ are hidden until their submit handlers are ready. If JavaScript
is unavailable, visitors can contact PROTO ROBOT via LinkedIn. The signup covers Build Season
dates and its preparation workshops. It does not collect a general newsletter opt-in.

When deploying changes to tools/forms/preregistration.gs, update the existing Google Apps
Script web app to a new version while keeping its /exec URL. Publishing GitHub Pages alone
does not update the handler. Old clients can still submit without a request_id. With the new
handler, supported browsers retry unchanged answers in the same form with the same request_id,
so a lost response does not trigger a second row or notification. Reloading starts a new form.

Deploy the handler before publishing the project equipment questions. Older deployments
ignore `hw_access` (available equipment) and `hw_access_other` (additional equipment).
The existing `bring_hw` field now records willingness to use equipment on the project,
including on-site workshop use. Earlier responses referred to bringing hardware to the event.
Only yes or maybe includes project items (`bring_hw_what`) and notes (`bring_hw_other`).
The sheet adds missing headers automatically. No equipment answer is required.

Run the offline handler tests from the project root with `node --test tools/forms/preregistration.test.js`.
They use in-memory sheet and email substitutes.
