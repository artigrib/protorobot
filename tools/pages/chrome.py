#!/usr/bin/env python3
"""One header and one footer for every page of the site.

Run from the repository root after any generator, or on its own:

    python3 tools/pages/chrome.py

It rewrites the header and the footer of every page listed in PAGES and makes sure the page
loads /site.css and /site.js. It is idempotent: a second run changes nothing. The footer's
last line (copyright, tagline) is kept from the page itself.
"""
import pathlib
import re

ROOT = pathlib.Path(__file__).resolve().parents[2]
LUMA = "https://luma.com/user/protorobot"
VERSION = "5"

T = {
    "cs": dict(
        home="/", menu="Menu", on_page="Na této stránce",
        nav=[("akce", "/akce/", "Akce"), ("hackathon", "/hackathon/", "Hackathon"), ("dilny", "/dilny/cesko/", "Kde stavět"), ("granty", "/granty/", "Granty"),
             ("about", "/#about", "O&nbsp;nás"), ("join", "/#join", "Pro partnery")],
        follow="Sledovat na Lumě", follow_s="Sledovat", partner="Chci být partnerem", partner_form="Formulář pro partnery",
        other_lang="en", other_label="EN", other_aria="English", other_name="English",
        line="Otevřené večery o&nbsp;robotice a&nbsp;physical AI pro ty, kdo roboty staví, nasazují nebo do nich investují.",
        cols=[("Akce", [("/akce/", "Co chystáme"), ("/hackathon/", "Hackathon"), ("/1/", "#1 Brno"), ("/0/", "#0 Praha")]),
              ("Pro stavitele", [("/dilny/cesko/", "Dílny v Česku"), ("/dilny/", "Kde stavět: Praha"), ("/dilny/brno/", "Kde stavět: Brno"), ("/granty/", "Granty")]),
              ("Komunita", [("/#about", "O&nbsp;nás"), ("/#join", "Pro partnery"), (LUMA, "Sledovat na Lumě"), ("/soukromi/", "Ochrana osobních údajů")])],
    ),
    "en": dict(
        home="/en/", menu="Menu", on_page="On this page",
        nav=[("akce", "/en/akce/", "Events"), ("hackathon", "/en/hackathon/", "Hackathon"), ("dilny", "/en/dilny/cesko/", "Where to build"), ("granty", "/en/granty/", "Grants"),
             ("about", "/en/#about", "About"), ("join", "/en/#join", "For partners")],
        follow="Follow on Luma", follow_s="Follow", partner="Become a partner", partner_form="Partner form",
        other_lang="cs", other_label="CZ", other_aria="Česky", other_name="Česky",
        line="Open evenings on robotics and physical AI for people who build robots, put them to work or invest in them.",
        cols=[("Events", [("/en/akce/", "What&rsquo;s next"), ("/en/hackathon/", "Hackathon"), ("/en/1/", "#1 Brno"), ("/en/0/", "#0 Prague")]),
              ("For builders", [("/en/dilny/cesko/", "Workshops in Czechia"), ("/en/dilny/", "Where to build: Prague"), ("/en/dilny/brno/", "Where to build: Brno"), ("/en/granty/", "Grants")]),
              ("Community", [("/en/#about", "About"), ("/en/#join", "For partners"), (LUMA, "Follow on Luma"), ("/en/privacy/", "Privacy policy")])],
    ),
}

SUB_0 = {"cs": [("#photos", "Fotky"), ("#recordings", "Záznamy")],
         "en": [("#photos", "Photos"), ("#recordings", "Recordings")]}
SUB_1 = {"cs": [("#photos", "Fotky"), ("#slides", "Prezentace"), ("#speakers", "Řečníci"), ("#programme", "Program"), ("#where", "Kde")],
         "en": [("#photos", "Photos"), ("#slides", "Slides"), ("#speakers", "Speakers"), ("#programme", "Programme"), ("#where", "Where")]}

# file -> lang, current menu item, the same page in the other language, over a hero, home page, in-page links
# a seventh value, where present, is the page's own target for the partner links (the hackathon page has its own partner form)
PAGES = {
    "index.html":               ("cs", None, "/en/", True, True, None),
    "en/index.html":            ("en", None, "/", True, True, None),
    "akce/index.html":          ("cs", "akce", "/en/akce/", False, False, None),
    "en/akce/index.html":       ("en", "akce", "/akce/", False, False, None),
    "dilny/cesko/index.html":    ("cs", "dilny", "/en/dilny/cesko/", False, False, None),
    "en/dilny/cesko/index.html": ("en", "dilny", "/dilny/cesko/", False, False, None),
    "dilny/index.html":         ("cs", "dilny", "/en/dilny/", False, False, None),
    "en/dilny/index.html":      ("en", "dilny", "/dilny/", False, False, None),
    "dilny/brno/index.html":    ("cs", "dilny", "/en/dilny/brno/", False, False, None),
    "en/dilny/brno/index.html": ("en", "dilny", "/dilny/brno/", False, False, None),
    "hackathon/index.html":     ("cs", "hackathon", "/en/hackathon/", False, False, None, "#partners"),
    "en/hackathon/index.html":  ("en", "hackathon", "/hackathon/", False, False, None, "#partners"),
    "granty/index.html":        ("cs", "granty", "/en/granty/", False, False, None),
    "en/granty/index.html":     ("en", "granty", "/granty/", False, False, None),
    "0/index.html":             ("cs", None, "/en/0/", True, False, SUB_0),
    "en/0/index.html":          ("en", None, "/0/", True, False, SUB_0),
    "1/index.html":             ("cs", None, "/en/1/", True, False, SUB_1),
    "en/1/index.html":          ("en", None, "/1/", True, False, SUB_1),
    "vyzkum/index.html":        ("cs", None, None, False, False, None),
}


def ext(href):
    return ' target="_blank" rel="noopener"' if href.startswith("http") else ""


def header(lang, current, twin, over, home, sub, join=None):
    t = T[lang]

    def href(h):
        if join and h.endswith("#join"):
            return join
        # on the home page the two section links stay on the page
        return h[len(t["home"]):] if home and h.startswith(t["home"] + "#") else h

    def cur(key):
        return ' aria-current="page"' if key == current else ""

    cls = "sh" + (" sh--over" if over else " sh--solid") + (" sh--home sh--overhero" if home else "")
    # On the homepage the navigation already links to the partnership overview.
    contact = t["home"] + "hackathon/#partner-contact" if home else href(t["home"] + "#join")
    bar = "".join(f'\n      <a class="sh__p" href="{href(h)}"{cur(k)}>{l}</a>' for k, h, l in t["nav"])
    big = "".join(f'\n      <a href="{href(h)}"{cur(k)}>{l}</a>' for k, h, l in t["nav"])
    lang_pill = (f'\n      <a class="sh__p sh__lang" href="{twin}" hreflang="{t["other_lang"]}" lang="{t["other_lang"]}" '
                 f'aria-label="{t["other_aria"]}">{t["other_label"]}</a>') if twin else ""
    sub_row = sub_menu = ""
    if sub:
        links = "".join(f'<a href="{h}">{l}</a>' for h, l in sub[lang])
        sub_row = f'\n  <nav class="sh__sub" aria-label="{t["on_page"]}">{links}</nav>'
        sub_menu = f'\n    <nav class="sh__menu-sub" aria-label="{t["on_page"]}">{links}</nav>'
    return f'''<!--chrome:header-->
<header class="{cls}" id="sh">
  <div class="sh__bar">
    <a class="sh__brand" href="{t["home"]}">PROTO ROBOT</a>
    <nav class="sh__nav" aria-label="{t["menu"]}">{bar}
    </nav>
    <div class="sh__right">{lang_pill}
      <a class="sh__p sh__cta" href="{LUMA}" aria-label="{t["follow"]}" target="_blank" rel="noopener"><span class="sh__cta-l">{t["follow"]}</span><span class="sh__cta-s" aria-hidden="true">{t["follow_s"]}</span></a>
      <button class="sh__burger" type="button" aria-controls="shMenu" aria-expanded="false" aria-label="{t["menu"]}"><span aria-hidden="true"></span></button>
    </div>
  </div>{sub_row}
  <div class="sh__menu" id="shMenu" hidden>
    <nav class="sh__menu-main" aria-label="{t["menu"]}">{big}
    </nav>{sub_menu}
    <div class="sh__menu-cta">
      <a href="{LUMA}" target="_blank" rel="noopener">{t["follow"]}</a>
      <a href="{contact}">{t["partner_form"] if home else t["partner"]}</a>
    </div>
  </div>
</header>
<!--/chrome:header-->'''


def footer(lang, twin, home, meta, join=None):
    t = T[lang]

    def href(h):
        if join and h.endswith("#join"):
            return join
        return h[len(t["home"]):] if home and h.startswith(t["home"] + "#") else h

    cols = ""
    for i, (title, links) in enumerate(t["cols"]):
        items = "".join(f'<li><a href="{href(h)}"{ext(h)}>{l}</a></li>' for h, l in links)
        if i == len(t["cols"]) - 1 and twin:
            items += f'<li><a href="{twin}" hreflang="{t["other_lang"]}" lang="{t["other_lang"]}">{t["other_name"]}</a></li>'
        cols += f'\n    <div class="sf__col"><h2 class="sf__h">{title}</h2><ul>{items}</ul></div>'
    return f'''<!--chrome:footer-->
<footer class="sf">
  <div class="sf__in">
    <div class="sf__about"><a class="sf__brand" href="{t["home"]}">PROTO ROBOT</a><p class="sf__line">{t["line"]}</p></div>{cols}
  </div>
  <div class="sf__meta">{meta}</div>
</footer>
<!--/chrome:footer-->'''


HEADER_RE = re.compile(r'<!--chrome:header-->.*?<!--/chrome:header-->|<header class="top">.*?</header>', re.S)
FOOTER_RE = re.compile(r'<!--chrome:footer-->.*?<!--/chrome:footer-->|<footer class="foot">.*?</footer>', re.S)
META_RE = re.compile(r'<div class="(?:foot__meta|sf__meta)">(.*?)</div>', re.S)
ASSETS = (f'<link rel="stylesheet" href="/site.css?v={VERSION}">\n'
          f'<script src="/site.js?v={VERSION}" defer></script>\n')
ASSETS_RE = re.compile(r'<link rel="stylesheet" href="/site\.css[^>]*>\n<script src="/site\.js[^>]*></script>\n')


def apply(rel):
    lang, current, twin, over, home, sub, *rest = PAGES[rel]
    join = rest[0] if rest else None
    path = ROOT / rel
    s = path.read_text(encoding="utf-8")
    old_footer = FOOTER_RE.search(s)
    assert HEADER_RE.search(s) and old_footer, f"{rel}: header or footer not found"
    meta = META_RE.search(old_footer.group(0)).group(1)
    s = HEADER_RE.sub(lambda m: header(lang, current, twin, over, home, sub, join), s, count=1)
    s = FOOTER_RE.sub(lambda m: footer(lang, twin, home, meta, join), s, count=1)
    s = ASSETS_RE.sub("", s)
    assert "</head>" in s, rel
    s = s.replace("</head>", ASSETS + "</head>", 1)
    if s != path.read_text(encoding="utf-8"):
        path.write_text(s, encoding="utf-8")
        return True
    return False


def apply_all():
    return [rel for rel in PAGES if apply(rel)]


if __name__ == "__main__":
    changed = apply_all()
    print("chrome: updated", len(changed), "of", len(PAGES), "pages")
    for rel in changed:
        print("  ", rel)
