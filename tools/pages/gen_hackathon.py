#!/usr/bin/env python3
"""Generate /hackathon/ and /en/hackathon/ (Build Season concept + pre-registration).
Run from repo root: python3 tools/pages/gen_hackathon.py .

Shared look (fonts, tokens, header, footer) is read from the live /akce/ page, so this page follows it.
Texts live in T below, one dict per language. Facts only from claude/00-START-HERE.md:
no dates beyond "March–April 2027, exact dates TBA" (Arti 14 and 16 Dec), no named hackerspaces, coworkings or residency hosts until they agree.

FORM_ENDPOINT: where the pre-registration form posts (JSON, CORS). While it is empty the page must NOT
be published: the form only shows a notice instead of sending anything."""
import sys, os, html, re, json

root = sys.argv[1] if len(sys.argv) > 1 else "."
LUMA_CAL = "https://luma.com/user/protorobot"
FORM_ENDPOINT = "https://script.google.com/macros/s/AKfycbwFy3PO_cQfhW1MYtOi1WIoxkcDV4cXZgOPuG9gF41PRlKwN-16hT5vGGTBKA70r4aR/exec"   # Google Apps Script web app, source in tools/forms/preregistration.gs
FORM_EXTRA = {}             # fixed fields the endpoint needs, e.g. {"access_key": "..."}

akce = open(os.path.join(root, "akce/index.html"), encoding="utf-8").read()
styles = re.findall(r"<style>.*?</style>", akce, re.S)
assert len(styles) == 2, "expected font block + page styles in /akce/"
icon = re.search(r'<link rel="icon"[^>]*>', akce).group(0)

PAGE_CSS = """
/* page: hackathon (Build Season) */
.hero .acts{display:flex;gap:8px;flex-wrap:wrap;margin-top:var(--s2)}
.note{margin-top:var(--s1);font-size:15px;color:var(--grey-text)}
.sec{margin-top:var(--s4)}
.sec__h{font-weight:300;font-size:clamp(34px,4.6vw,68px);line-height:.95;letter-spacing:-.045em;text-wrap:balance}
.sec__p{font-size:clamp(18px,1.6vw,22px);line-height:1.4;max-width:36em;margin-top:var(--s1);text-wrap:pretty}
.why{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:10px;margin-top:var(--s2)}
.why>div{background:var(--white);border-radius:24px;padding:var(--s2) var(--s3)}
.why>div+div{background:var(--black);color:var(--white)}
.why b{display:block;font-weight:700;font-size:clamp(34px,4vw,56px);letter-spacing:-.04em;line-height:1}
.why>div+div b{color:var(--orange)}
.why span{display:block;margin-top:10px;font-size:18px;line-height:1.35;max-width:22em}
.steps{list-style:none;margin-top:var(--s2);display:grid;gap:10px}
.step{display:grid;grid-template-columns:minmax(64px,120px) minmax(0,1fr) auto;gap:var(--s1) var(--s3);align-items:start;background:var(--white);border-radius:24px;padding:var(--s2) var(--s3)}
.step--key{background:var(--black);color:var(--white)}
.step__n{font-weight:700;font-size:clamp(28px,3vw,44px);letter-spacing:-.04em;line-height:.95;color:var(--orange);font-variant-numeric:tabular-nums}
.step h3{font-weight:600;font-size:clamp(22px,2.2vw,32px);line-height:1.05;letter-spacing:-.03em}
.step p{margin-top:8px;font-size:18px;line-height:1.4;max-width:38em;text-wrap:pretty}
.step .tag{align-self:start}
.step--key .tag{border-color:var(--orange);color:var(--orange)}
.who{list-style:none;margin-top:var(--s2);display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:var(--s2) var(--s3)}
.who li{border-top:2px solid var(--black);padding-top:var(--s1);font-size:18px;line-height:1.4}
.who b{display:block;font-weight:600;font-size:22px;letter-spacing:-.02em;margin-bottom:6px}
.trust{color:var(--grey-text)}
.trust a{color:var(--black);text-decoration:underline;text-decoration-color:var(--orange);text-decoration-thickness:2px;text-underline-offset:.2em;white-space:nowrap}
.faq{margin-top:var(--s2);display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:var(--s2) var(--s3)}
.faq div{border-top:2px solid var(--black);padding-top:var(--s1)}
.faq dt{font-weight:600;font-size:22px;letter-spacing:-.02em;line-height:1.15}
.faq dd{margin:6px 0 0;font-size:18px;line-height:1.4;max-width:30em}
.step p a{text-decoration:underline;text-decoration-color:var(--orange);text-decoration-thickness:2px;text-underline-offset:.2em;white-space:nowrap}
.kicker{font-size:16px;font-weight:500;flex-wrap:wrap;row-gap:5px}
.kicker svg{flex:none}
@media (max-width:560px){.kicker{font-size:14px}.kicker span{width:100%;padding-left:66px}}
.pf__h{scroll-margin-top:94px;margin-top:var(--s3);font-weight:600;font-size:clamp(22px,2.2vw,32px);letter-spacing:-.03em}
.partners .f--light label,.partners .f--light legend{color:var(--black)}
.partners .f--light input[type=text],.partners .f--light input[type=email]{background:var(--white);color:var(--black);border-color:var(--black)}
.partners .f--light .opt span{border-color:var(--black)}
.partners .f--light .opt input:checked+span{background:var(--black);border-color:var(--black);color:var(--white)}
.partners .f--light .opt input:focus-visible+span,.partners .f--light input:focus-visible{outline-color:var(--black)}
.partners .f--light button{background:var(--black);color:var(--white)}
.partners .f--light .f__small{color:var(--black)}
.partners .f--light .f__msg[data-kind=err],.partners .f__error{color:var(--black);font-weight:600}
.partners .done{color:var(--black)}
.sticky,.sticky[hidden],.f[hidden],.f [hidden],.sh--open ~ .sticky{display:none}
.fallback{margin-top:var(--s2);font-size:17px}
.fallback a,.f__small a{text-decoration:underline;text-underline-offset:.2em}
.fallback a:focus-visible,.f__small a:focus-visible{outline:2px solid currentColor;outline-offset:3px}
.f :is(input,summary,select,button){scroll-margin-block:96px 24px}
@media (max-width:820px){.sticky{display:inline-flex;position:fixed;z-index:40;left:var(--g);right:var(--g);bottom:calc(var(--g) + env(safe-area-inset-bottom));height:56px;font-size:17px;box-shadow:0 6px 24px rgba(0,0,0,.28);}.faq{grid-template-columns:minmax(0,1fr)}}
@media (prefers-reduced-motion:reduce){html{scroll-behavior:auto}}
.partners{margin-top:var(--s4);background:var(--orange);color:var(--black);border-radius:24px;padding:var(--s3);scroll-margin-top:110px}
.partners .who li{border-color:var(--black)}
.form{margin-top:var(--s4);background:var(--black);color:var(--white);border-radius:24px;padding:var(--s3);scroll-margin-top:110px}
.form .sec__p{color:rgba(255,255,255,.8)}
.f{margin-top:var(--s2);display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:18px var(--s2);max-width:980px}
.f__row{min-width:0;display:flex;flex-direction:column;gap:8px}
.f__row--wide{grid-column:1/-1}
.f label,.f legend{font-size:14px;text-transform:uppercase;letter-spacing:.04em;color:rgba(255,255,255,.8)}
.f input[type=text],.f input[type=email],.f input[type=url],.f select,.f textarea{width:100%;min-height:52px;padding:12px 16px;border-radius:14px;border:2px solid rgba(255,255,255,.45);background:#161616;color:var(--white);font:inherit;font-size:18px}
.f textarea{min-height:110px;resize:vertical}
.f input:focus-visible,.f select:focus-visible,.f textarea:focus-visible{outline:3px solid var(--orange);outline-offset:2px;border-color:var(--white)}
.f fieldset{border:0;padding:0;margin:0;display:flex;flex-direction:column;gap:8px}
.opts{display:flex;flex-wrap:wrap;gap:8px}
.f .opt{position:relative;max-width:100%;text-transform:none;letter-spacing:0}
.opt input{position:absolute;opacity:0;inset:0;width:100%;height:100%;margin:0;cursor:pointer}
.opt span{display:inline-flex;align-items:center;min-height:44px;gap:9px;padding:8px 14px;border-radius:999px;border:2px solid rgba(255,255,255,.5);font-size:16px;line-height:1.2}
.opt span::before{content:"";flex:none;width:15px;height:15px;border:1.5px solid currentColor;border-radius:50%}
.opt input:checked+span{background:var(--white);border-color:var(--white);color:var(--black)}
.opt input:checked+span::before{border-width:5px}
.opt input[type=checkbox]+span::before{border-radius:3px}
.opt input[type=checkbox]:checked+span::before{border-width:0 2px 2px 0;border-radius:0;width:8px;height:14px;margin:0 4px 3px 3px;transform:rotate(45deg)}
.opt input:focus-visible+span{outline:3px solid var(--white);outline-offset:2px}
.f .check{display:grid;grid-template-columns:28px minmax(0,1fr);gap:12px;align-items:start;font-size:16px;line-height:1.4;text-transform:none;letter-spacing:0;color:var(--white);min-height:44px}
.check input{width:24px;height:24px;margin:2px 0 0;accent-color:var(--orange)}
.f__send{display:flex;flex-wrap:wrap;align-items:center}
.f button{min-height:56px;padding:10px 24px;border-radius:999px;border:0;background:var(--orange);color:var(--black);font:inherit;font-weight:600;cursor:pointer}
.f button:disabled{opacity:.6;cursor:default}
.f :focus-visible{outline-color:var(--white)}
.f__msg{flex-basis:100%;font-size:17px;line-height:1.4}
.f__error{font-size:16px;line-height:1.35}
.f__msg[data-kind=err],.f__error{color:#ffb199}
.f__grp{min-width:0;border-block:1px solid #777}
.f__grp summary{display:flex;align-items:center;justify-content:space-between;gap:12px;padding:16px 0;cursor:pointer;list-style:none;font-size:18px;font-weight:600}
.f__grp summary::-webkit-details-marker{display:none}
.f__grp summary::after{content:"+";font-size:26px;color:var(--orange)}
.f__grp[open] summary::after{content:"−"}
.f__grp small{display:block;color:#bbb;font-weight:400;margin-top:3px}
.f__profile,.f__hardware{display:grid;grid-template-columns:minmax(0,1fr);gap:22px}
.f__profile{padding:0 0 18px}
.f__small{font-size:16px;line-height:1.4;color:#ddd;max-width:44em}
.f__msg:not(:empty){margin-top:12px}
.hp{position:absolute;left:-9999px;width:1px;height:1px;overflow:hidden}
.done{margin-top:var(--s2);font-size:clamp(22px,2.4vw,32px);line-height:1.2;letter-spacing:-.02em;max-width:26em}
@media (hover:hover){.f button:hover:not(:disabled){background:var(--white);color:var(--black)}}
@media (max-width:820px){.who{grid-template-columns:minmax(0,1fr)}.why{grid-template-columns:minmax(0,1fr)}.step{grid-template-columns:minmax(0,1fr) auto;padding:var(--s2)}.step__n{grid-column:1}.step .tag{grid-column:2;grid-row:1;justify-self:end}.step>div:nth-child(2){grid-column:1/-1}.partners,.form{padding:var(--s2)}.why>div{padding:var(--s2)}}
@media (max-width:640px){.f{grid-template-columns:minmax(0,1fr)}.f button{width:100%}#prereg>.f__row .opts{display:grid;grid-template-columns:minmax(0,1fr)}#prereg>.f__row .opt span{display:flex}}
@media (max-width:480px){.step .tag{white-space:normal;height:auto;min-height:30px;padding:4px 12px;text-align:right}}
"""

T = {
 "cs": dict(
  path="hackathon/", other="/en/hackathon/", other_lang="en", other_label="EN", other_aria="English",
  title="Build Season: robotický hackathon, březen–duben 2027 | PROTO ROBOT",
  desc="Robotický hackathon, který neskončí v neděli večer: hardwarový víkend, několik týdnů stavění a demo den. Březen–duben 2027. Předregistrace je otevřená.",
  skip="Přeskočit na obsah", kicker="Hackathon PROTO ROBOT <span style=\"white-space:nowrap\">březen–duben 2027</span>",
  h1="<b>Build</b> Season",
  lede="Robotický hackathon, který neskončí v&nbsp;neděli večer. Hardwarový víkend, několik týdnů stavění, demo den před partnery a&nbsp;investory a&nbsp;pro nejlepší týmy rezidence u&nbsp;partnerů.",
  trust="Pořádá komunita PROTO ROBOT: 2&nbsp;večery v&nbsp;Praze a&nbsp;Brně, ~200&nbsp;lidí v&nbsp;sálech, 22&nbsp;partnerů.", trust_a="Jak vypadal poslední večer", trust_href="/1/",
  cta="Předregistrovat se", cta2="Jsem firma",
  note="Předregistrace je nezávazná. Přihlásit se můžete i&nbsp;bez týmu. Přesné termíny upřesníme.",
  firm="Firmy: zadejte týmům problém ze svého provozu.",
  note2="Ceny a hardware oznámíme spolu s termíny.",
  nav=[("/akce/", "Akce"), ("/dilny/", "Kde stavět"), ("/granty/", "Granty"), ("#partners", "Pro partnery")], here="Hackathon", follow="Sledovat",
  why_h="Proč ne jen víkend",
  why=[("48 hodin", "stačí na demo na stole. V&nbsp;pondělí většina projektů končí."),
       ("Několik týdnů", "stačí na prototyp, který ukážete zákazníkovi nebo investorovi.")],
  steps_h="Jak to proběhne",
  steps=[
   ("01", "Přípravné workshopy", "Workshopy v&nbsp;lednu a&nbsp;únoru. První je venture workshop pro zakladatele 12.&nbsp;ledna v&nbsp;Praze, další přidáme. Poznáte lidi do týmu a&nbsp;vyzkoušíte si nástroje. Tým mít nemusíte, vznikne na workshopech nebo na úvodním víkendu. <a href=\"/akce/#venture-workshop\">Více o&nbsp;workshopu</a>", "Před startem", False),
   ("02", "Hardwarový víkend", "Firmy představí výzvy z&nbsp;praxe, vzniknou týmy a&nbsp;začne se stavět.", "Start", True),
   ("03", "Několik týdnů stavění", "Týmy pokračují vlastním tempem. Domlouváme pro ně přístup do <a href=\"/dilny/\">hackerspaců a&nbsp;fablabů</a> a&nbsp;partnerských coworkingů, k&nbsp;tomu mentory a&nbsp;workshopy partnerů.", "Několik týdnů", False),
   ("04", "Demo den", "Živá dema před partnery a&nbsp;investory.", "Finále", True),
   ("05", "Rezidence", "Pro nejlepší týmy připravujeme krátké rezidence u&nbsp;partnerů, kde si řešení vyzkouší v&nbsp;reálném prostředí.", "Po finále", False),
  ],
  who_h="Pro koho to je",
  who=[("Studenti a&nbsp;výzkumníci", "Postavte něco, co funguje i&nbsp;mimo laboratoř."),
       ("Inženýři a&nbsp;vývojáři", "Pár hodin týdně pro vlastního robota."),
       ("Zakladatelé", "Tým, zpětná vazba a&nbsp;první kontakty na zákazníky.")],
  who_p="Přijďte s&nbsp;týmem i&nbsp;sami. Přineste vlastní projekt, nebo si vyberte výzvu partnera. Stavět můžete fyzického robota, nebo robota v&nbsp;simulaci na dálku.",
  faq_h="Krátce",
  faq=[("Musím mít tým?", "Ne. Týmy vzniknou na přípravných workshopech a&nbsp;na úvodním víkendu."),
       ("Musím být celou dobu na místě?", "Ne. Jsou dva treky: hardware a&nbsp;simulace. V&nbsp;simulačním treku pracujete na dálku a&nbsp;osobně přijedete jen na finále, pokud do něj postoupíte."),
       ("Můžu přijít s&nbsp;vlastním projektem?", "Ano. Vyberete si mezi vlastním projektem a&nbsp;výzvou partnera."),
       ("Kdy to bude?", "V&nbsp;březnu a&nbsp;dubnu 2027. Přesné termíny upřesníme a&nbsp;předregistrovaným je pošleme e-mailem."),
       ("K&nbsp;čemu se předregistrací zavazuji?", "K&nbsp;ničemu. Dáte nám vědět, že máte zájem, a&nbsp;my vás pozveme na workshopy a&nbsp;včas pošleme termíny.")],
  sticky="Předregistrovat se",
  privacy='<a href="/soukromi/" target="_blank" rel="noopener">Ochrana osobních údajů</a>',
  fallback='Formulář není dostupný. <a href="https://www.linkedin.com/company/protorobot/">Napište nám na LinkedInu</a>.',
  par_h="Pro průmyslové partnery",
  par_p="Hledáme firmy, které dají týmům reálný problém a&nbsp;umožní jim vyzkoušet řešení na svých technologiích, ty nejlepší i&nbsp;přímo v&nbsp;provozu.",
  par_proof="V&nbsp;anketě před večerem v&nbsp;Brně chtěla zhruba čtvrtina registrovaných kontakt na pilotní projekt.",
  par=[("Zadejte výzvu", "Problém z&nbsp;vašeho provozu, na kterém týmy pracují několik týdnů, ne 48 hodin."),
       ("Dejte týmům technologii", "Hardware, software nebo data. Týmy s&nbsp;vaší technologií pracují několik týdnů a&nbsp;vy dostanete zpětnou vazbu."),
       ("Pozvěte tým k&nbsp;sobě", "Krátká rezidence po demo dni: řešení si vyzkoušíte ve svém prostředí.")],
  par_btn="Ozvat se jako partner",
  pf=dict(h="Partnerství Build Season", name="Jméno a příjmení", email="Pracovní e-mail", org="Firma", what="Co vás zajímá",
          what_o=[("challenge", "Výzva"), ("technology", "Technologie"), ("residency", "Rezidence"), ("unsure", "Zatím nevím")],
          send="Odeslat", small="Ozveme se vám a&nbsp;domluvíme krátký hovor.",
          ok="Děkujeme. Ozveme se vám a&nbsp;domluvíme krátký hovor."),
  form_h="Předregistrace",
  form_p="Nezávazně. Pomůže nám nastavit kapacitu, města a&nbsp;výzvy. Ozveme se, jakmile budeme znát termíny.",
  f=dict(name="Jméno a příjmení", email="E-mail", role="Kdo jste", city="Město", school="Vysoká škola a fakulta (nepovinné)", hours="Kolik hodin týdně byste tomu mohli věnovat? (odhad, nepovinné)",
         what="S čím přijdete",
         track="Kategorie", track_o=[("hardware", "Hardware: fyzický robot"), ("sim", "Simulace: na dálku"), ("unsure", "Ještě nevím")],
         par_block="Profil a sdílení kontaktu", optional="Nepovinné · lze přeskočit",
         par_block_p="Vaše odpovědi nám pomohou připravit vybavení a&nbsp;workshopy. Sami rozhodnete, s&nbsp;kým můžeme sdílet váš kontakt.",
         stack="Software a simulace, se kterými máte zkušenost", stack_o=[("ros2", "ROS 2"), ("isaac-sim", "NVIDIA Isaac Sim"), ("isaac-lab", "NVIDIA Isaac Lab"), ("omniverse", "NVIDIA Omniverse"), ("jetson", "NVIDIA Jetson"), ("gazebo-mujoco", "Gazebo, MuJoCo, Webots"), ("lerobot", "LeRobot"), ("ml", "Python a ML")],
         sim="Zkušenost se simulací", sim_o=[("none", "Žádná"), ("basic", "Základy"), ("advanced", "Pokročilá")],
         hw="Zkušenost s hardwarem", hw_o=[("electronics", "Elektronika a pájení"), ("motors", "Motory a pohony"), ("sensors", "Senzory a kamery"), ("embedded", "Embedded a firmware"), ("cad", "Mechanika a CAD"), ("3dprint", "3D tisk"), ("arms", "Robotické ruce"), ("mobile", "Mobilní roboti"), ("drones", "Drony")],
         bring="Přinesete vlastní hardware?", bring_o=[("yes", "Ano"), ("maybe", "Možná"), ("no", "Ne")], bring_what="Pokud ano nebo možná, jaký", bring_what_o=[("3dprinter", "3D tiskárna"), ("arm", "Robotická ruka"), ("mobile", "Mobilní robot nebo podvozek"), ("motors", "Motory a serva"), ("sensors", "Senzory a kamery"), ("boards", "Desky: Arduino, ESP32, Raspberry Pi, Jetson"), ("tools", "Nářadí na elektroniku")], bring_other="Jiný hardware",
         look="Co hledáte", look_o=[("job", "Práci"), ("internship", "Stáž"), ("cofounder", "Spoluzakladatele"), ("investment", "Investici"), ("build", "Jen si chci postavit robota")], profile="Odkaz na LinkedIn nebo GitHub",
         pick="Vyberte",
         roles=[("student", "Student"), ("engineer", "Inženýr nebo vývojář"), ("researcher", "Výzkumník"), ("founder", "Zakladatel"), ("other", "Jiné")],
         hours_o=[("<5", "Do 5"), ("5-10", "5 až 10"), ("10-20", "10 až 20"), ("20+", "Více než 20")],
         what_o=[("own", "Vlastní projekt"), ("challenge", "Výzva partnera"), ("unsure", "Ještě nevím")],
         captain="Chci být kapitánem týmu: dám dohromady lidi a&nbsp;povedu tým. Nepovinné.",
         consent="Souhlasím, aby PROTO ROBOT předal můj kontakt partnerům výzev a&nbsp;hardwaru. Nepovinné.", consent_hiring="Souhlasím, aby PROTO ROBOT předal můj kontakt firmám, které hledají lidi (práce, stáže). Nepovinné.",
         send="Odeslat předregistraci", sending="Odesílám…",
         small="Pošleme vám termíny a&nbsp;pozvánky na workshopy Build Season. Kontakt sdílíme jen s&nbsp;vaším souhlasem.",
         ok="Děkujeme, máme vás v&nbsp;seznamu. Pozveme vás na přípravné workshopy a&nbsp;ozveme se, jakmile budeme znát termíny.",
         err="Odeslání se nepodařilo potvrdit. Vaše odpovědi zůstaly ve formuláři. Zkuste to znovu.",
         fields="Zkontrolujte prosím vyplněné údaje a zkuste to znovu.",
         validation=dict(name="Vyplňte jméno a příjmení.", email="Zadejte e-mail ve tvaru jmeno@example.cz.",
                         city="Vyplňte město.", organisation="Vyplňte název firmy."),
         closed="Předregistraci právě připravujeme. Zkuste to prosím za pár dní."),
  foot=[("/", "Domů"), ("/1/", "#1"), ("/0/", "#0"), ("/akce/", "Co chystáme"), ("/dilny/", "Kde stavět"), ("/granty/", "Granty")],
  foot_other="English", meta="© 2026 PROTO ROBOT. Máme toho hodně. A&nbsp;proto robot.",
 ),
 "en": dict(
  path="en/hackathon/", other="/hackathon/", other_lang="cs", other_label="CZ", other_aria="Česky",
  title="Build Season: robotics hackathon, March–April 2027 | PROTO ROBOT",
  desc="A robotics hackathon that does not end on Sunday night: a hardware weekend, several weeks of building and a demo day. March–April 2027. Pre-registration is open.",
  skip="Skip to content", kicker="PROTO ROBOT hackathon <span style=\"white-space:nowrap\">March–April 2027</span>",
  h1="<b>Build</b> Season",
  lede="A robotics hackathon that does not end on Sunday night. A hardware weekend, several weeks of building, a demo day in front of partners and investors, and residencies with partners for the best teams.",
  trust="Run by the PROTO ROBOT community: 2&nbsp;evenings in Prague and Brno, ~200&nbsp;people in the room, 22&nbsp;partners.", trust_a="See the last evening", trust_href="/en/1/",
  cta="Pre-register", cta2="I'm a company",
  note="No commitment. You can join without a team. Exact dates to be announced.",
  firm="Companies: give teams a problem from your operations.",
  note2="Prizes and hardware will be announced with the dates.",
  nav=[("/en/akce/", "Events"), ("/en/dilny/", "Where to build"), ("/en/granty/", "Grants"), ("#partners", "For partners")], here="Hackathon", follow="Follow",
  why_h="Why not just a weekend",
  why=[("48 hours", "gets you a tabletop demo. By Monday most projects are dead."),
       ("Several weeks", "gets you a prototype you can show to a customer or an investor.")],
  steps_h="How it works",
  steps=[
   ("01", "Warm-up workshops", "Workshops in January and February. The first is a venture workshop for founders on 12&nbsp;January in Prague, more to come. Meet future teammates and try the tools. No team needed: teams form at the workshops or at the opening weekend. <a href=\"/en/akce/#venture-workshop\">Workshop details</a>", "Before the start", False),
   ("02", "Hardware weekend", "Companies present real challenges, teams form and building starts.", "Start", True),
   ("03", "Several weeks of building", "Teams keep going at their own pace. We are arranging access to <a href=\"/en/dilny/\">hackerspaces and fablabs</a> and partner coworking spaces, plus mentors and partner workshops.", "Several weeks", False),
   ("04", "Demo day", "Live demos in front of partners and investors.", "Finale", True),
   ("05", "Residencies", "For the best teams we are preparing short residencies with partners, to try the solution in a real environment.", "After the finale", False),
  ],
  who_h="Who it is for",
  who=[("Students and researchers", "Build something that works outside the lab."),
       ("Engineers and developers", "A few hours a week for a robot of your own."),
       ("Founders", "A team, feedback and first customer contacts.")],
  who_p="Come with a team or solo. Bring your own project or pick a partner challenge. Build a physical robot, or a robot in simulation from anywhere.",
  faq_h="In short",
  faq=[("Do I need a team?", "No. Teams form at the warm-up workshops and at the opening weekend."),
       ("Do I have to be there in person?", "No. There are two tracks: hardware and simulation. In the simulation track you work remotely and come in person only for the final, if you make it."),
       ("Can I bring my own project?", "Yes. You choose between your own project and a partner challenge."),
       ("When is it?", "March and April 2027. Exact dates are to be announced; everyone pre-registered gets them by e-mail."),
       ("What do I commit to by pre-registering?", "Nothing. You tell us you are interested; we invite you to the workshops and send the dates in time.")],
  sticky="Pre-register",
  privacy='<a href="/en/privacy/" target="_blank" rel="noopener">Privacy policy</a>',
  fallback='The form is unavailable. <a href="https://www.linkedin.com/company/protorobot/">Message us on LinkedIn</a>.',
  par_h="For industry partners",
  par_p="We are looking for companies that give teams a real problem and let them test their solutions on your technology, the best ones at your site.",
  par_proof="In the survey before the Brno evening, about a quarter of those registered wanted a contact for a pilot project.",
  par=[("Set a challenge", "A problem from your operations that teams work on for several weeks, not 48 hours."),
       ("Give teams your technology", "Hardware, software or data. Teams work with your technology for several weeks and you get their feedback."),
       ("Host a team", "A short residency after demo day: try the solution in your own environment.")],
  par_btn="Get in touch as a partner",
  pf=dict(h="Partner with Build Season", name="Full name", email="Work e-mail", org="Company", what="What interests you",
          what_o=[("challenge", "Challenge"), ("technology", "Technology"), ("residency", "Residency"), ("unsure", "Not sure yet")],
          send="Send", small="We will get back to you and set up a short call.",
          ok="Thank you. We will get back to you and set up a short call."),
  form_h="Pre-registration",
  form_p="No commitment. It helps us set capacity, cities and challenges. We will write as soon as we know the dates.",
  f=dict(name="Full name", email="E-mail", role="I am a…", city="City", school="University and faculty (optional)", hours="Hours per week you could spare (rough guess, optional)",
         what="What will you work on?",
         track="Track", track_o=[("hardware", "Hardware: a physical robot"), ("sim", "Simulation: remote"), ("unsure", "Not sure yet")],
         par_block="Profile and contact sharing", optional="Optional · skip if you like",
         par_block_p="Your answers help us plan equipment and workshops. You choose who can receive your contact details.",
         stack="Software and simulation you have used", stack_o=[("ros2", "ROS 2"), ("isaac-sim", "NVIDIA Isaac Sim"), ("isaac-lab", "NVIDIA Isaac Lab"), ("omniverse", "NVIDIA Omniverse"), ("jetson", "NVIDIA Jetson"), ("gazebo-mujoco", "Gazebo, MuJoCo, Webots"), ("lerobot", "LeRobot"), ("ml", "Python and ML")],
         sim="Simulation experience", sim_o=[("none", "None"), ("basic", "Basics"), ("advanced", "Advanced")],
         hw="Hardware experience", hw_o=[("electronics", "Electronics and soldering"), ("motors", "Motors and drives"), ("sensors", "Sensors and cameras"), ("embedded", "Embedded and firmware"), ("cad", "Mechanics and CAD"), ("3dprint", "3D printing"), ("arms", "Robot arms"), ("mobile", "Mobile robots"), ("drones", "Drones")],
         bring="Will you bring your own hardware?", bring_o=[("yes", "Yes"), ("maybe", "Maybe"), ("no", "No")], bring_what="If yes or maybe, what", bring_what_o=[("3dprinter", "3D printer"), ("arm", "Robot arm"), ("mobile", "Mobile robot or base"), ("motors", "Motors and servos"), ("sensors", "Sensors and cameras"), ("boards", "Boards: Arduino, ESP32, Raspberry Pi, Jetson"), ("tools", "Electronics tools")], bring_other="Other hardware",
         look="What are you looking for", look_o=[("job", "A job"), ("internship", "An internship"), ("cofounder", "A co-founder"), ("investment", "Investment"), ("build", "Just want to build a robot")], profile="LinkedIn or GitHub link",
         pick="Choose",
         roles=[("student", "Student"), ("engineer", "Engineer or developer"), ("researcher", "Researcher"), ("founder", "Founder"), ("other", "Other")],
         hours_o=[("<5", "Up to 5"), ("5-10", "5 to 10"), ("10-20", "10 to 20"), ("20+", "More than 20")],
         what_o=[("own", "My own project"), ("challenge", "A partner challenge"), ("unsure", "Not sure yet")],
         captain="I want to captain a team: I will bring people together and lead it. Optional.",
         consent="I agree that PROTO ROBOT may pass my contact to challenge and hardware partners. Optional.", consent_hiring="I agree that PROTO ROBOT may pass my contact to companies that are hiring (jobs, internships). Optional.",
         send="Send pre-registration", sending="Sending…",
         small="We’ll email you Build Season dates and workshop invites. We share your contact only with your consent.",
         ok="Thank you, you are on the list. We will invite you to the warm-up workshops and write as soon as we know the dates.",
         err="We couldn’t confirm your submission. Your answers are still here. Please try again.",
         fields="Check your details and try again.",
         validation=dict(name="Enter your full name.", email="Enter an email address like name@example.com.",
                         city="Enter your city.", organisation="Enter your company name."),
         closed="Pre-registration is being prepared. Please try again in a few days."),
  foot=[("/en/", "Home"), ("/en/1/", "#1"), ("/en/0/", "#0"), ("/en/akce/", "What's next"), ("/en/dilny/", "Where to build"), ("/en/granty/", "Grants")],
  foot_other="Česky", meta='© 2026 PROTO ROBOT. <span lang="cs">Máme toho hodně. A&nbsp;proto robot.</span>',
 ),
}

JS = r"""
(function(){
  const C=__CFG__, sticky=document.getElementById('sticky');
  const prereg=document.getElementById('prereg');
  const hardware=prereg.querySelector('.f__hardware');
  function syncHardware(){
    if(prereg.hasAttribute('aria-busy'))return;
    const show=['yes','maybe'].includes(prereg.elements.bring_hw.value);
    hardware.hidden=!show;
    hardware.querySelectorAll('input').forEach(input=>{input.disabled=!show});
  }
  prereg.addEventListener('change',e=>{if(e.target.name==='bring_hw')syncHardware()});
  syncHardware();
  window.addEventListener('pageshow',syncHardware);

  document.querySelectorAll('form.f').forEach(f=>{
    const msg=f.querySelector('.f__msg'),btn=f.querySelector('button'),kind=f.dataset.kind;
    const say=(t,k)=>{msg.textContent=t;msg.dataset.kind=k||''};
    const canReturnFocus=()=>document.activeElement===document.body||f.contains(document.activeElement);
    msg.id=f.id+'-status';
    btn.setAttribute('aria-describedby',msg.id);
    f.addEventListener('input',()=>{if(msg.textContent)say('')});
    for(const input of f.querySelectorAll('input[type=text][required],input[type=email][required]')){
      input.pattern=input.type==='email'?'.+@.+\\..+':'.*\\S.*';
      const hint=document.createElement('span');
      hint.id=input.id+'-error';
      hint.className='f__error';
      hint.textContent=C.validation[input.name];
      hint.hidden=true;
      input.after(hint);
      input.addEventListener('invalid',()=>{
        hint.hidden=false;
        input.setAttribute('aria-invalid','true');
        input.setAttribute('aria-describedby',hint.id);
        input.setCustomValidity(hint.textContent);
      });
      input.addEventListener('input',()=>{
        hint.hidden=true;
        input.removeAttribute('aria-invalid');
        input.removeAttribute('aria-describedby');
        input.setCustomValidity('');
      });
    }
    // Keep retries of the same answers together, only for this form and page load.
    let previous,requestId;
    f.addEventListener('submit',async e=>{
      e.preventDefault();
      if(btn.disabled||f.elements.website.value)return;
      if(!C.endpoint){say(C.closed,'err');return}
      if(f===prereg)syncHardware();
      const fd=new FormData(f);
      const d=Object.assign({},C.extra,Object.fromEntries(fd));
      delete d.website; d.form=kind; d.lang=document.documentElement.lang;
      for(const field of ['stack','hw_experience','bring_hw_what','looking_for']){
        if(fd.has(field))d[field]=fd.getAll(field).join(', ');
      }
      for(const field of ['captain','consent_partners','consent_hiring']){
        if(f.elements[field])d[field]=f.elements[field].checked?'yes':'no';
      }
      const payload=JSON.stringify(d);
      if(previous!==payload){
        previous=payload;
        requestId=window.crypto?.randomUUID?.();
      }
      if(requestId)d.request_id=requestId;
      // Only lock fields included in this attempt. Hidden equipment stays disabled on retry.
      const controls=f.querySelectorAll('input:enabled,select:enabled,textarea:enabled');
      f.setAttribute('aria-busy','true');
      controls.forEach(el=>{el.disabled=true});
      btn.disabled=true;
      const label=btn.textContent;
      btn.textContent=C.sending;say('');
      const controller=new AbortController();
      const timer=setTimeout(()=>controller.abort(),30000);
      try{
        const r=await fetch(C.endpoint,{method:'POST',headers:{'Content-Type':'text/plain;charset=utf-8'},body:JSON.stringify(d),signal:controller.signal});
        if(!r.ok)throw new Error(r.status);
        const j=await r.json();
        if(j?.error==='fields'){say(C.fields,'err');return}
        if(j?.ok!==true)throw new Error('rejected');
        const p=document.createElement('p');
        p.className='done';p.setAttribute('role','status');p.tabIndex=-1;p.textContent=C.ok[kind];
        if(f===prereg)sticky.remove();
        const focusConfirmation=canReturnFocus();
        f.replaceWith(p);
        if(focusConfirmation)p.focus();
      }catch(_){
        say(C.err,'err');
      }finally{
        clearTimeout(timer);
        controls.forEach(el=>{el.disabled=false});
        btn.disabled=false;btn.textContent=label;
        f.removeAttribute('aria-busy');
        if(f.isConnected&&msg.dataset.kind==='err'&&canReturnFocus()){
          btn.focus({preventScroll:true});
          btn.parentElement.scrollIntoView({block:'center',behavior:'instant'});
        }
      }
    });
    // Until the handler is attached only the contact fallback is available.
    if(C.endpoint){
      f.previousElementSibling.hidden=true;
      f.hidden=false;
    }
  });
  if(C.endpoint&&'IntersectionObserver' in window){
    const seen=new Set();
    const io=new IntersectionObserver(entries=>{
      if(!sticky.isConnected){io.disconnect();return}
      for(const x of entries)x.isIntersecting?seen.add(x.target):seen.delete(x.target);
      sticky.hidden=seen.size>0;
    });
    document.querySelectorAll('#prereg-sec,#partners,.hero .acts,.sf').forEach(el=>io.observe(el));
  }
})();
"""

def opts(name, items, required=True, kind="radio"):
    return '<div class="opts">' + "".join(
        f'<label class="opt"><input type="{kind}" name="{name}" value="{v}"{" required" if required else ""}><span>{l}</span></label>'
        for v, l in items) + "</div>"

def page(lang):
    t = T[lang]; f = t["f"]; pf = t["pf"]
    faq = "".join(f"<div><dt>{q}</dt><dd>{a}</dd></div>" for q, a in t["faq"])
    url = "https://protorobot.cz/" + t["path"]
    # current page first, so it is visible in the scrolling menu on phones
    nav = f'    <a class="pill" href="{url}" aria-current="page">{t["here"]}</a>\n'
    nav += "\n".join(f'    <a class="pill" href="{h}">{l}</a>' for h, l in t["nav"])
    why = "".join(f"<div><b>{a}</b><span>{b}</span></div>" for a, b in t["why"])
    steps = "\n".join(f'''  <li class="step{" step--key" if key else ""}">
    <span class="step__n" aria-hidden="true">{n}</span>
    <div><h3>{h}</h3><p>{p}</p></div>
    <span class="tag">{tag}</span>
  </li>''' for n, h, p, tag, key in t["steps"])
    who = "".join(f"<li><b>{a}</b>{b}</li>" for a, b in t["who"])
    par = "".join(f"<li><b>{a}</b>{b}</li>" for a, b in t["par"])
    roles = "".join(f'<option value="{v}">{l}</option>' for v, l in f["roles"])
    hours = "".join(f'<option value="{v}">{l}</option>' for v, l in f["hours_o"])
    foot = "".join(f'<a href="{h}">{l}</a>' for h, l in t["foot"])
    unent = lambda s: html.unescape(s)
    cfg = json.dumps(dict(endpoint=FORM_ENDPOINT, extra=FORM_EXTRA, sending=f["sending"],
                          ok=dict(participant=unent(f["ok"]), partner=unent(pf["ok"])),
                          err=unent(f["err"]), fields=f["fields"], validation=f["validation"],
                          closed=unent(f["closed"])), ensure_ascii=False)
    return f'''<!DOCTYPE html>
<html lang="{lang}">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{t["title"]}</title>
<meta name="description" content="{html.escape(t["desc"])}">
<link rel="canonical" href="{url}">
<link rel="alternate" hreflang="cs" href="https://protorobot.cz/hackathon/">
<link rel="alternate" hreflang="en" href="https://protorobot.cz/en/hackathon/">
<link rel="alternate" hreflang="x-default" href="https://protorobot.cz/hackathon/">
<meta name="theme-color" content="#FF5A00">
<meta name="color-scheme" content="light">
<meta property="og:type" content="website">
<meta property="og:url" content="{url}">
<meta property="og:title" content="{html.escape(t["title"])}">
<meta property="og:description" content="{html.escape(t["desc"])}">
<meta property="og:image" content="https://protorobot.cz/img/og.jpg?v=4">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">
{icon}
{styles[0]}
{styles[1]}
<style>{PAGE_CSS}</style>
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
  <div class="acts"><a class="pill pill--orange" href="#prereg-sec">{t["cta"]}</a><a class="pill" href="#partners">{t["cta2"]}</a></div>
  <p class="note">{t["note"]}</p>
  <p class="note">{t["firm"]}</p>
  <p class="note trust">{t["trust"]} <a href="{t["trust_href"]}">{t["trust_a"]}</a></p>
</div>

<section class="sec" aria-labelledby="why-h">
  <h2 class="sec__h" id="why-h">{t["why_h"]}</h2>
  <div class="why">{why}</div>
</section>

<section class="sec" aria-labelledby="steps-h">
  <h2 class="sec__h" id="steps-h">{t["steps_h"]}</h2>
  <ol class="steps">
{steps}
  </ol>
  <p class="note">{t["note2"]}</p>
</section>

<section class="sec" aria-labelledby="who-h">
  <h2 class="sec__h" id="who-h">{t["who_h"]}</h2>
  <ul class="who">{who}</ul>
  <p class="sec__p">{t["who_p"]}</p>
</section>

<section class="sec" aria-labelledby="faq-h">
  <h2 class="sec__h" id="faq-h">{t["faq_h"]}</h2>
  <dl class="faq">{faq}</dl>
</section>

<section class="partners" id="partners" aria-labelledby="par-h">
  <h2 class="sec__h" id="par-h">{t["par_h"]}</h2>
  <p class="sec__p">{t["par_p"]}</p>
  <ul class="who">{par}</ul>
  <p class="sec__p">{t["par_proof"]}</p>
  <h3 class="pf__h" id="partner-contact" tabindex="-1">{pf["h"]}</h3>
  <p class="fallback">{t["fallback"]}</p>
  <form class="f f--light" id="partner" aria-labelledby="partner-contact" method="post" data-kind="partner" hidden>
    <div class="f__row"><label for="p-name">{pf["name"]}</label><input id="p-name" name="name" type="text" autocomplete="name" required></div>
    <div class="f__row"><label for="p-email">{pf["email"]}</label><input id="p-email" name="email" type="email" autocomplete="email" inputmode="email" required></div>
    <div class="f__row"><label for="p-org">{pf["org"]}</label><input id="p-org" name="organisation" type="text" autocomplete="organization" required></div>
    <fieldset class="f__row"><legend>{pf["what"]}</legend>{opts("interest", pf["what_o"])}</fieldset>
    <div class="hp" aria-hidden="true"><label>Website<input type="text" name="website" tabindex="-1" autocomplete="off"></label></div>
    <p class="f__small f__row--wide">{pf["small"]} {t["privacy"]}</p>
    <div class="f__send f__row--wide"><button type="submit">{pf["send"]}</button><p class="f__msg" role="status" aria-live="polite"></p></div>
  </form>
</section>

<section class="form" id="prereg-sec" tabindex="-1" aria-labelledby="form-h">
  <h2 class="sec__h" id="form-h">{t["form_h"]}</h2>
  <p class="sec__p">{t["form_p"]}</p>
  <p class="fallback">{t["fallback"]}</p>
  <form class="f" id="prereg" aria-labelledby="form-h" method="post" data-kind="participant" hidden>
    <div class="f__row"><label for="f-name">{f["name"]}</label><input id="f-name" name="name" type="text" autocomplete="name" required></div>
    <div class="f__row"><label for="f-email">{f["email"]}</label><input id="f-email" name="email" type="email" autocomplete="email" inputmode="email" required></div>
    <div class="f__row"><label for="f-role">{f["role"]}</label><select id="f-role" name="role" required><option value="">{f["pick"]}</option>{roles}</select></div>
    <div class="f__row"><label for="f-city">{f["city"]}</label><input id="f-city" name="city" type="text" autocomplete="address-level2" required></div>
    <fieldset class="f__row"><legend>{f["what"]}</legend>{opts("project", f["what_o"])}</fieldset>
    <fieldset class="f__row"><legend>{f["track"]}</legend>{opts("track", f["track_o"])}</fieldset>
    <details class="f__grp f__row--wide">
      <summary><span>{f["par_block"]}<small>{f["optional"]}</small></span></summary>
      <div class="f__profile">
        <p class="f__small">{f["par_block_p"]}</p>
        <div class="f__row"><label for="f-school">{f["school"]}</label><input id="f-school" name="school" type="text" autocomplete="organization"></div>
        <fieldset class="f__row"><legend>{f["stack"]}</legend>{opts("stack", f["stack_o"], required=False, kind="checkbox")}</fieldset>
        <fieldset class="f__row"><legend>{f["sim"]}</legend>{opts("sim_level", f["sim_o"], required=False)}</fieldset>
        <fieldset class="f__row"><legend>{f["hw"]}</legend>{opts("hw_experience", f["hw_o"], required=False, kind="checkbox")}</fieldset>
        <fieldset class="f__row"><legend>{f["bring"]}</legend>{opts("bring_hw", f["bring_o"], required=False)}</fieldset>
        <div class="f__hardware" hidden>
          <fieldset class="f__row"><legend>{f["bring_what"]}</legend>{opts("bring_hw_what", f["bring_what_o"], required=False, kind="checkbox")}</fieldset>
          <div class="f__row"><label for="f-bring-other">{f["bring_other"]}</label><input id="f-bring-other" name="bring_hw_other" type="text" autocomplete="off"></div>
        </div>
        <fieldset class="f__row"><legend>{f["look"]}</legend>{opts("looking_for", f["look_o"], required=False, kind="checkbox")}</fieldset>
        <div class="f__row"><label for="f-profile">{f["profile"]}</label><input id="f-profile" name="profile_url" type="text" inputmode="url" autocomplete="url"></div>
        <label class="check"><input type="checkbox" name="captain" value="yes"><span>{f["captain"]}</span></label>
        <label class="check"><input type="checkbox" name="consent_hiring" value="yes"><span>{f["consent_hiring"]}</span></label>
        <label class="check"><input type="checkbox" name="consent_partners" value="yes"><span>{f["consent"]}</span></label>
      </div>
    </details>
    <div class="hp" aria-hidden="true"><label>Website<input type="text" name="website" tabindex="-1" autocomplete="off"></label></div>
    <p class="f__small f__row--wide">{f["small"]} {t["privacy"]}</p>
    <div class="f__send f__row--wide"><button type="submit">{f["send"]}</button><p class="f__msg" role="status" aria-live="polite"></p></div>
  </form>
</section>
</main>
<a class="sticky pill pill--orange" id="sticky" hidden href="#prereg-sec">{t["sticky"]}</a>

<footer class="foot">
  {foot}
  <a href="{LUMA_CAL}" target="_blank" rel="noopener">Luma</a>
  <a href="{t["other"]}" hreflang="{t["other_lang"]}" lang="{t["other_lang"]}">{t["foot_other"]}</a>
  <div class="foot__meta">{t["meta"]}</div>
</footer>
<script>{JS.replace("__CFG__", cfg)}</script>
</body>
</html>
'''.replace(" novalidate-off", "")

for lang in ("cs", "en"):
    out = os.path.join(root, T[lang]["path"], "index.html")
    os.makedirs(os.path.dirname(out), exist_ok=True)
    open(out, "w", encoding="utf-8").write(page(lang))
    print("wrote", out)
if not FORM_ENDPOINT:
    print("WARNING: FORM_ENDPOINT is empty, the form does not send anything. Do not publish.")

# the header and the footer are the same on every page: tools/pages/chrome.py puts them in
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import chrome
chrome.apply_all()
