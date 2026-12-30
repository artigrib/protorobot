#!/usr/bin/env python3
"""Generate /akce/ and /en/akce/ (upcoming events). Run from repo root: python3 tools/pages/gen_akce.py ."""
import sys, os, html, re

root = sys.argv[1] if len(sys.argv) > 1 else "."
LUMA_EVT = "https://luma.com/sxk08o64"
LUMA_CAL = "https://luma.com/user/protorobot"

granty = open(os.path.join(root, "granty/index.html"), encoding="utf-8").read()
dilny = open(os.path.join(root, "dilny/index.html"), encoding="utf-8").read()
# shared tokens, reset, pills and header from the grants page
base_css = granty.split("/* page: grants list */", 1)[0].rsplit("<style>", 1)[1]
foot_css = "\n".join(l for l in dilny.splitlines() if l.startswith(".foot"))
icon = re.search(r'<link rel="icon"[^>]*>', granty).group(0)

PAGE_CSS = """
/* page: upcoming events */
main{padding:var(--s3) var(--gt) var(--s5)}
.hero{padding-bottom:var(--s2);border-bottom:2px solid var(--black)}
.kicker{font-size:14px;text-transform:uppercase;letter-spacing:.04em;display:flex;align-items:center;gap:10px}
.kicker svg{width:56px;height:14px}
h1{font-weight:300;font-size:clamp(48px,9vw,140px);line-height:.88;letter-spacing:-.05em;margin-top:var(--s2);text-wrap:balance}
h1 b{font-weight:700}
.lede{font-size:clamp(20px,2vw,28px);line-height:1.25;letter-spacing:-.015em;max-width:34em;margin-top:var(--s2);text-wrap:pretty}
.ev{list-style:none;margin-top:var(--s3);display:grid;gap:10px}
.e{display:grid;grid-template-columns:minmax(150px,240px) minmax(0,1fr) auto;gap:var(--s1) var(--s3);align-items:start;background:var(--white);border-radius:24px;padding:var(--s3)}
.e--now{background:var(--black);color:var(--white)}
.e[id],.pasth[id]{scroll-margin-top:calc(88px + env(safe-area-inset-top))}
.e .acts .pill{white-space:normal;height:auto;min-height:var(--pill-h);max-width:100%;padding-block:10px;text-align:center;line-height:1.2}
.e .status{font-size:16px}
.e--now .status{color:#ddd}
.e--now :focus-visible{outline-color:var(--white)}
.pasth{margin:var(--s4) 0 var(--s2);font-weight:400}
.e--past{background:transparent;border:2px solid var(--grey-line,#d0d0d0)}.e--past .tag{color:var(--grey-text)}
.when{font-size:clamp(28px,3vw,44px);font-weight:700;letter-spacing:-.04em;line-height:.95}
.e--now .when{color:var(--orange)}
.city{display:block;margin-top:8px;font-size:14px;font-weight:400;letter-spacing:.02em;text-transform:uppercase;color:var(--grey-text)}
.e--now .city{color:rgba(255,255,255,.7)}
.e h2,.e h3{font-weight:600;font-size:clamp(24px,2.4vw,34px);line-height:1.05;letter-spacing:-.03em;text-wrap:balance}
.e p{margin-top:10px;font-size:18px;line-height:1.4;max-width:40em;text-wrap:pretty}
.tag{display:inline-flex;align-items:center;height:32px;padding:0 14px;border-radius:999px;border:2px solid currentColor;font-size:13px;text-transform:uppercase;letter-spacing:.02em;white-space:nowrap}
.e--now .tag{border-color:var(--orange);background:var(--orange);color:var(--black)}
.acts{display:flex;gap:8px;flex-wrap:wrap;margin-top:var(--s2)}
@media (max-width:480px){.acts .pill{white-space:normal;height:auto;min-height:var(--pill-h);padding-top:8px;padding-bottom:8px;text-align:center;line-height:1.15}}
.e--now .pill{background:var(--white);color:var(--black)} .e--now .pill:hover{background:var(--grey-pill)}
.e--now .pill--orange{background:var(--orange)} .e--now .pill--orange:hover{background:var(--white)}
@media (max-width:1024px){.e{grid-template-columns:minmax(0,1fr) auto;padding:var(--s2)}.e>div:nth-child(2){grid-column:1/-1;grid-row:2}.tag{grid-column:2;grid-row:1;justify-self:end}}
@media (max-width:480px){.e{grid-template-columns:minmax(0,1fr)}.e>div:nth-child(2){grid-column:1;grid-row:auto}.tag{grid-column:1;grid-row:auto;order:-1;justify-self:start;white-space:normal;height:auto;min-height:30px;padding:4px 12px}}
.join{margin-top:var(--s4);display:grid;grid-template-columns:minmax(0,1fr) auto;gap:var(--s2);align-items:end;border-top:2px solid var(--black);padding-top:var(--s2)}
.join p{font-size:clamp(20px,2vw,28px);line-height:1.25;letter-spacing:-.015em;max-width:30em}
.join p a{text-decoration:underline;text-decoration-color:var(--orange);text-decoration-thickness:2px;text-underline-offset:.2em}
@media (max-width:700px){.join{grid-template-columns:1fr}}
@media (pointer:coarse){.quote__link,.links a,.src a,.foot a,.row h3 a,.chapters a{display:inline-flex;align-items:center;min-height:44px}}
@media (max-width:640px){.top{flex-wrap:nowrap}.top nav{flex-wrap:nowrap;overflow-x:auto;min-width:0;scrollbar-width:none;padding-right:24px}.top nav::-webkit-scrollbar{display:none}.top .pill{height:44px;flex:none}}
"""

T = {
 "cs": dict(
  path="akce/", other="/en/akce/", other_lang="en", other_label="EN", other_aria="English",
  title="Co chystáme | PROTO ROBOT",
  past_h="Co už proběhlo", archive_link="Záznamy, prezentace a fotky",
  desc="Další setkání PROTO ROBOT: 12. ledna 2027 venture workshop pro zakladatele, v březnu a dubnu 2027 robotický hackathon Build Season.",
  skip="Přeskočit na obsah", kicker="Komunita PROTO ROBOT",
  h1="<b>Co</b> chystáme",
  lede="Otevřená setkání lidí z&nbsp;robotiky v&nbsp;Praze a&nbsp;Brně. Vstup je zdarma. U každé akce najdete informace o&nbsp;registraci.",
  nav=[("/#about", "O&nbsp;nás"), ("/dilny/", "Kde stavět"), ("/granty/", "Granty"), ("/#join", "Pro partnery")], here="Akce", follow="Sledovat",
  events=[
   dict(past=True, date="2026-10-23", when="23.&nbsp;10. 2026", city="Praha · Pracovna", tag="Proběhlo",
        name="#0 Physical AI, humanoidi a&nbsp;koboti",
        text="143 registrací, kolem 100 lidí v&nbsp;sále, 4&nbsp;přednášky a&nbsp;3&nbsp;živá dema.",
        acts=[("/0/#recordings", "Záznamy", False, False),
              ("/0/#photos", "Fotky z Prahy", False, False),
              ("/0/", "Přehled #0", False, False)]),
   dict(past=True, date="2026-11-26", when="26.&nbsp;11. 2026", city="Brno · FF MU, aula C33", tag="Proběhlo",
        name="#1 Roboti v&nbsp;laboratořích a&nbsp;nemocnicích",
        text="Robotická chirurgie z&nbsp;praxe, laboratorní robot openTube2, panel o&nbsp;robotech v&nbsp;péči a&nbsp;demo stoly. Kolem 100 lidí v&nbsp;sále.",
        acts=[("/1/#slides", "Prezentace", False, False),
              ("/1/#photos", "Fotky z Brna", False, False),
              ("/1/", "Přehled #1", False, False)]),
   # December open-source stack workshop: taken off on 9 Dec until a venue is confirmed (Arti)
   dict(anchor="venture-workshop", now=True, when="12.&nbsp;1. 2027", city="Praha · 17:00–20:00", tag="Termín potvrzen",
        name="Venture workshop pro robotické zakladatele",
        text="Jak získat první peníze na hardware a&nbsp;robotiku? Panel pro všechny o&nbsp;tom, co investory zajímá, jak projekt představit a&nbsp;kde hledat podporu. Poté workshop u&nbsp;stolů.",
        status="Místo a&nbsp;registraci zveřejníme na Lumě. Sledováním profilu si místo nerezervujete.",
        acts=[(LUMA_CAL, "Sledovat na Lumě", True, True)]),
   dict(anchor="build-season", when="Březen–duben 2027", city="Přesné termíny upřesníme", tag="Předregistrace otevřena",
        name="Build Season: robotický hackathon",
        text="Hardwarový víkend, několik týdnů stavění a&nbsp;demo den před partnery a&nbsp;investory.",
        acts=[("/hackathon/#prereg-sec", "Předregistrovat se", True, False),
              ("/hackathon/", "Jak to proběhne", False, False)]),
  ],
  join=f'Chcete nabídnout výzvu nebo vybavení pro Build Season? Vyplňte krátký formulář. Pokud chcete vystoupit nebo mentorovat, <a href="{LUMA_CAL}">napište nám na Lumě</a>.',
  join_btn="Formulář pro partnery", join_href="/hackathon/#partner-contact",
  foot=[("/", "Domů"), ("/1/", "#1"), ("/0/", "#0"), ("/dilny/", "Kde stavět"), ("/granty/", "Granty")],
  foot_other="English", meta="© 2026 PROTO ROBOT. Máme toho hodně. A&nbsp;proto robot.",
 ),
 "en": dict(
  path="en/akce/", other="/akce/", other_lang="cs", other_label="CZ", other_aria="Česky",
  title="Upcoming events | PROTO ROBOT",
  past_h="Past events", archive_link="Recordings, slides and photos",
  desc="Next PROTO ROBOT events: a venture workshop for founders on 12 January 2027 and the Build Season robotics hackathon in March and April 2027.",
  skip="Skip to content", kicker="PROTO ROBOT community",
  h1="<b>What's</b> next",
  lede="Open meetups for people in robotics in Prague and Brno. Entry is free. See each event for registration details.",
  nav=[("/en/#about", "About"), ("/en/dilny/", "Where to build"), ("/en/granty/", "Grants"), ("/en/#join", "For partners")], here="Events", follow="Follow",
  events=[
   dict(past=True, date="2026-10-23", when="23&nbsp;Oct 2026", city="Prague · Pracovna", tag="Took place",
        name="#0 Physical AI, humanoids and cobots",
        text="143 registered, about 100 people in the room, 4&nbsp;talks and 3&nbsp;live demos.",
        acts=[("/en/0/#recordings", "Recordings", False, False),
              ("/en/0/#photos", "Prague photos", False, False),
              ("/en/0/", "Event #0 overview", False, False)]),
   dict(past=True, date="2026-11-26", when="26&nbsp;Nov 2026", city="Brno · Faculty of Arts MU, C33", tag="Took place",
        name="#1 Robots in labs and hospitals",
        text="Robotic surgery in practice, the openTube2 lab robot, a panel on robots in care and demo tables. About 100 people in the room.",
        acts=[("/en/1/#slides", "Slides", False, False),
              ("/en/1/#photos", "Brno photos", False, False),
              ("/en/1/", "Event #1 overview", False, False)]),
   dict(anchor="venture-workshop", now=True, when="12&nbsp;Jan 2027", city="Prague · 17:00–20:00", tag="Date confirmed",
        name="Venture workshop for robotics founders",
        text="Learn how to fund a first hardware project, pitch it to investors and find support. An open panel is followed by a hands-on workshop.",
        status="Venue and registration will be announced on Luma. Following the profile does not reserve a place.",
        acts=[(LUMA_CAL, "Follow on Luma", True, True)]),
   dict(anchor="build-season", when="March–April 2027", city="Exact dates to be announced", tag="Pre-registration open",
        name="Build Season: robotics hackathon",
        text="A hardware weekend, several weeks of building and a demo day in front of partners and investors.",
        acts=[("/en/hackathon/#prereg-sec", "Pre-register", True, False),
              ("/en/hackathon/", "How it works", False, False)]),
  ],
  join=f'Have a challenge or equipment for Build Season? Use the partner form. To speak or mentor, <a href="{LUMA_CAL}">message us on Luma</a>.',
  join_btn="Partner form", join_href="/en/hackathon/#partner-contact",
  foot=[("/en/", "Home"), ("/en/1/", "#1"), ("/en/0/", "#0"), ("/en/dilny/", "Where to build"), ("/en/granty/", "Grants")],
  foot_other="Česky", meta='© 2026 PROTO ROBOT. <span lang="cs">Máme toho hodně. A&nbsp;proto robot.</span>',
 ),
}

def page(lang):
    t = T[lang]
    url = "https://protorobot.cz/" + t["path"]
    nav = f'    <a class="pill" href="/{t["path"]}" aria-current="page">{t["here"]}</a>\n'
    nav += "\n".join(f'    <a class="pill{" pill--home" if "#" in h else ""}" href="{h}">{l}</a>' for h, l in t["nav"])
    # upcoming first (in date order), past below (newest first): a visitor comes for what is next
    evs, past = [], []
    for e in t["events"]:
        anchor = f' id="{e["anchor"]}" tabindex="-1"' if e.get("anchor") else ""
        status = f'<p class="status">{e["status"]}</p>' if e.get("status") else ""
        acts = ""
        if e.get("acts"):
            acts = '<div class="acts">' + "".join(
                f'<a class="pill{" pill--orange" if o else ""}" href="{h}"{" target=\"_blank\" rel=\"noopener\"" if ext else ""}>{l}</a>'
                for h, l, o, ext in e["acts"]) + "</div>"
        heading = "h3" if e.get("past") else "h2"
        when = f'<time datetime="{e["date"]}">{e["when"]}</time>' if e.get("date") else e["when"]
        (past if e.get("past") else evs).append(f'''  <li{anchor} class="e{" e--now" if e.get("now") else ""}{" e--past" if e.get("past") else ""}">
    <div><div class="when">{when}</div><span class="city">{e["city"]}</span></div>
    <div><{heading}>{e["name"]}</{heading}><p>{e["text"]}</p>{status}{acts}</div>
    <span class="tag">{e["tag"]}</span>
  </li>''')
    foot = "".join(f'<a href="{h}">{l}</a>' for h, l in t["foot"])
    return f'''<!DOCTYPE html>
<html lang="{lang}">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{t["title"]}</title>
<meta name="description" content="{html.escape(t["desc"])}">
<link rel="canonical" href="{url}">
<link rel="alternate" hreflang="cs" href="https://protorobot.cz/akce/">
<link rel="alternate" hreflang="en" href="https://protorobot.cz/en/akce/">
<link rel="alternate" hreflang="x-default" href="https://protorobot.cz/akce/">
<meta name="theme-color" content="#FF5A00">
<meta name="color-scheme" content="light">
<meta property="og:type" content="website">
<meta property="og:url" content="{url}">
<meta property="og:title" content="{t["title"]}">
<meta property="og:description" content="{html.escape(t["desc"])}">
<meta property="og:image" content="https://protorobot.cz/img/og.jpg?v=4">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">
{icon}
<style>
@font-face{{font-family:"Archivo";font-style:normal;font-display:swap;font-weight:100 900;font-stretch:62% 125%;src:url(/fonts/archivo-latin-ext-wdth-normal.woff2) format("woff2");unicode-range:U+0100-02BA,U+02BD-02C5,U+02C7-02CC,U+02CE-02D7,U+02DD-02FF,U+0304,U+0308,U+0329,U+1D00-1DBF,U+1E00-1E9F,U+1EF2-1EFF,U+2020,U+20A0-20AB,U+20AD-20C0,U+2113,U+2C60-2C7F,U+A720-A7FF}}
@font-face{{font-family:"Archivo";font-style:normal;font-display:swap;font-weight:100 900;font-stretch:62% 125%;src:url(/fonts/archivo-latin-wdth-normal.woff2) format("woff2");unicode-range:U+0000-00FF,U+0131,U+0152-0153,U+02BB-02BC,U+02C6,U+02DA,U+02DC,U+0304,U+0308,U+0329,U+2000-206F,U+20AC,U+2122,U+2191,U+2193,U+2212,U+2215,U+FEFF,U+FFFD}}
@font-face{{font-family:"Archivo";font-style:italic;font-display:swap;font-weight:100 900;font-stretch:62% 125%;src:url(/fonts/archivo-latin-ext-wdth-italic.woff2) format("woff2");unicode-range:U+0100-02BA,U+02BD-02C5,U+02C7-02CC,U+02CE-02D7,U+02DD-02FF,U+0304,U+0308,U+0329,U+1D00-1DBF,U+1E00-1E9F,U+1EF2-1EFF,U+2020,U+20A0-20AB,U+20AD-20C0,U+2113,U+2C60-2C7F,U+A720-A7FF}}
@font-face{{font-family:"Archivo";font-style:italic;font-display:swap;font-weight:100 900;font-stretch:62% 125%;src:url(/fonts/archivo-latin-wdth-italic.woff2) format("woff2");unicode-range:U+0000-00FF,U+0131,U+0152-0153,U+02BB-02BC,U+02C6,U+02DA,U+02DC,U+0304,U+0308,U+0329,U+2000-206F,U+20AC,U+2122,U+2191,U+2193,U+2212,U+2215,U+FEFF,U+FFFD}}
@font-face{{font-family:"Archivo Fallback";src:local("Arial");size-adjust:101%;ascent-override:88%;descent-override:22%;line-gap-override:0%}}
</style>
<style>{base_css}{foot_css}
{PAGE_CSS}</style>
</head>
<body>
<a class="skip" href="#main">{t["skip"]}</a>
<header class="top">
  <nav aria-label="Menu">
{nav}
  </nav>
  <div class="top__right">
    <a class="pill top__lang" href="{t["other"]}" hreflang="{t["other_lang"]}" lang="{t["other_lang"]}" aria-label="{t["other_aria"]}">{t["other_label"]}</a>
    <a class="pill pill--orange" href="{LUMA_CAL}" target="_blank" rel="noopener">{t["follow"]}</a>
  </div>
</header>

<main id="main">
<div class="hero">
  <div class="kicker"><svg viewBox="0 0 560 140" aria-hidden="true"><rect x="0" y="58" width="372" height="24" fill="#FF5A00"/><circle cx="442" cy="70" r="70" fill="#FF5A00"/></svg>{t["kicker"]}</div>
  <h1>{t["h1"]}</h1>
  <p class="lede">{t["lede"]}</p>
  <div class="acts"><a class="pill" href="#past-events">{t["archive_link"]}</a></div>
</div>

<ol class="ev">
{chr(10).join(evs)}
</ol>

<h2 class="kicker pasth" id="past-events" tabindex="-1">{t["past_h"]}</h2>
<ol class="ev" reversed>
{chr(10).join(reversed(past))}
</ol>

<div class="join"><p>{t["join"]}</p><a class="pill pill--orange" href="{t["join_href"]}">{t["join_btn"]}</a></div>
</main>

<footer class="foot">
  {foot}
  <a href="{LUMA_CAL}" target="_blank" rel="noopener">Luma</a>
  <a href="{t["other"]}" hreflang="{t["other_lang"]}" lang="{t["other_lang"]}">{t["foot_other"]}</a>
  <div class="foot__meta">{t["meta"]}</div>
</footer>
</body>
</html>
'''

for lang in ("cs", "en"):
    out = os.path.join(root, T[lang]["path"], "index.html")
    os.makedirs(os.path.dirname(out), exist_ok=True)
    open(out, "w", encoding="utf-8").write(page(lang))
    print("wrote", out)

# the header and the footer are the same on every page: tools/pages/chrome.py puts them in
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import chrome
chrome.apply_all()
