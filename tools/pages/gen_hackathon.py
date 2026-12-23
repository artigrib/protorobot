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
main{--gt:clamp(16px,4vw,82px);max-width:1800px;margin:auto;padding-top:clamp(20px,3vw,54px);overflow-wrap:anywhere}
main [id],main a{scroll-margin-block:calc(86px + env(safe-area-inset-top)) 84px}
main [tabindex="-1"]:focus{outline:none}
main [hidden]{display:none}
.sr{position:absolute;width:1px;height:1px;overflow:hidden;clip-path:inset(50%);white-space:nowrap}
.hero{display:grid;grid-template-columns:minmax(0,1.18fr) minmax(0,1fr);align-items:stretch;gap:clamp(24px,4vw,64px);border:0;padding:0}
.hero__copy{align-self:center;padding-block:var(--s2)}
.kicker{font-size:clamp(14px,1.15vw,18px);font-weight:550;flex-wrap:wrap;row-gap:5px}
.kicker span{color:#555;letter-spacing:.02em}
.kicker svg{flex:none}
.hero h1{font-size:clamp(52px,7.3vw,134px);letter-spacing:-.06em;line-height:.98;margin:clamp(20px,2.1vw,36px) 0}
.hero h1 b{font-weight:800}
.hero .lede{max-width:27em;margin:0;font-size:clamp(20px,1.85vw,32px);line-height:1.26;letter-spacing:-.022em}
.hero .acts{display:flex;gap:10px;flex-wrap:wrap;margin-top:clamp(20px,2vw,34px)}
.hero .acts .pill,.sticky.pill{min-height:54px;height:auto;padding:12px clamp(18px,2vw,32px);white-space:normal;text-align:center;text-transform:none;font-weight:600;letter-spacing:0;font-size:clamp(17px,1.35vw,22px)}
.hero .secondary{box-shadow:inset 0 0 0 1.5px #111;color:#111;background:transparent}
.hero .secondary:hover{color:#fff;background:#111}
.note{margin-top:14px;font-size:16px;line-height:1.4;color:#505050;max-width:38em}
.hero .note{max-width:33em}
.meetups{align-self:center;min-width:0}
.meetups figcaption{margin-top:8px;font-size:clamp(14px,1.1vw,16px);color:#505050}
.meetups__grid{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:clamp(8px,1vw,14px)}
.meetups__grid a{position:relative;width:100%;aspect-ratio:4/3;overflow:hidden;border-radius:clamp(12px,1.4vw,22px);background:var(--grey-line);cursor:zoom-in}
.meetups__grid img{position:absolute;inset:0;width:100%;height:100%;object-fit:cover;filter:grayscale(1) contrast(1.05)}
@media (hover:hover){.meetups__grid a:hover img{filter:grayscale(1) contrast(1.05) brightness(1.16)}}
html.viewer-open{overflow:hidden}
.viewer{position:fixed;inset:0;width:100%;height:100%;max-width:none;max-height:none;border:0;background:transparent;color:white;padding:env(safe-area-inset-top) max(10px,env(safe-area-inset-right)) env(safe-area-inset-bottom) max(10px,env(safe-area-inset-left))}
.viewer::backdrop{background:rgba(0,0,0,.95)}
.viewer:not([open]){display:none}
.viewer[open]{display:grid;grid-template-columns:minmax(0,1fr);grid-template-rows:auto minmax(0,1fr);padding-bottom:calc(10px + env(safe-area-inset-bottom))}
.viewer__bar{display:flex;align-items:center;gap:12px;padding-block:10px;font-size:16px;font-variant-numeric:tabular-nums}
.viewer button{width:48px;height:48px;border-radius:50%;border:0;background:#333;color:white;cursor:pointer;font:inherit;font-size:26px;line-height:1}
.viewer button:is(:hover,:focus-visible){background:var(--orange);color:black;outline-color:white}
.viewer__close{margin-left:auto}
.viewer__stage{display:flex;align-items:center;justify-content:center;min-height:0;touch-action:pan-y pinch-zoom}
.viewer img{max-width:100%;max-height:100%;object-fit:contain;user-select:none;-webkit-user-drag:none}
.sec{margin-top:var(--s4)}
.sec__h{font-weight:300;font-size:clamp(34px,4.6vw,68px);line-height:1;letter-spacing:-.045em;text-wrap:balance}
.sec__p{font-size:clamp(18px,1.6vw,22px);line-height:1.4;max-width:36em;margin-top:var(--s1);text-wrap:pretty}
.tracks{list-style:none;display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:12px;margin-top:var(--s2)}
.tracks li{display:flex;flex-direction:column;align-items:start;gap:12px;background:white;border-radius:22px;padding:clamp(20px,2.2vw,38px)}
.tracks h3{font-size:clamp(28px,2.7vw,46px);letter-spacing:-.04em;font-weight:650;line-height:1.08}
.tracks p{font-size:clamp(17px,1.4vw,22px);max-width:34em;line-height:1.4;text-wrap:pretty}
.choose{display:inline-flex;align-items:center;gap:.55em;min-height:44px;font-weight:550;text-decoration:underline;text-underline-offset:.25em;text-decoration-color:var(--orange);text-decoration-thickness:2px}
.choose:hover{text-decoration-color:currentColor}
.tracks .choose{margin-top:auto}
.tracks+.choose{margin-top:6px;color:#444;font-weight:400;text-decoration-color:currentColor}
@media (max-width:980px){
  .hero .acts .pill{min-height:48px;font-size:16px;padding:10px 18px}
  .hero h1{font-size:7vw}
}
@media (max-width:820px){
  .hero{grid-template-columns:minmax(0,1fr);gap:20px}
  .hero__copy{padding:0}
  .hero h1{font-size:clamp(46px,14vw,90px);margin:14px 0}
  .hero .lede,.hero .note{max-width:34em}
  .meetups__grid{grid-template-columns:repeat(3,minmax(0,1fr));gap:clamp(6px,1.8vw,10px)}
  .meetups__grid a{aspect-ratio:5/4}
  .meetups__grid a:nth-child(n+4){display:none}
  .hero .acts{margin-top:18px}
  .hero .note{margin-top:12px}
}
@media (max-width:640px){
  .kicker{gap:4px 8px;letter-spacing:.015em;font-size:13px}
  .kicker svg{width:38px}
  .hero .acts{gap:8px}
  .hero .acts .pill{padding-inline:14px}
  .tracks{grid-template-columns:minmax(0,1fr)}
}
@media (max-width:410px){
  .kicker span{width:100%;padding-left:46px}
  .hero .lede{font-size:18px}
  .hero .acts .pill{padding-inline:12px}
}
.steps{list-style:none;margin-top:var(--s2);display:grid;gap:10px}
.step{display:grid;grid-template-columns:minmax(64px,120px) minmax(0,1fr) auto;gap:var(--s1) var(--s3);align-items:start;background:var(--white);border-radius:24px;padding:var(--s2) var(--s3)}
.step--key{background:var(--black);color:var(--white)}
.step__n{font-weight:700;font-size:clamp(28px,3vw,44px);letter-spacing:-.04em;line-height:.95;color:var(--black);font-variant-numeric:tabular-nums}
.step--key .step__n{color:var(--orange)}
.step h3{font-weight:600;font-size:clamp(22px,2.2vw,32px);line-height:1.05;letter-spacing:-.03em}
.step p{margin-top:8px;font-size:18px;line-height:1.4;max-width:38em;text-wrap:pretty}
.step .tag{align-self:start;max-width:100%;white-space:normal;height:auto;min-height:32px;padding-block:4px}
@media (min-width:821px) and (max-width:1024px){
  .step{grid-template-columns:auto minmax(0,1fr);padding:var(--s2);column-gap:var(--s2)}
  .step .tag{grid-column:2;grid-row:1;justify-self:end}
  .step>div{grid-column:1/-1}
}
.step--key .tag{border-color:var(--orange);color:var(--orange)}
.who{list-style:none;margin-top:var(--s2);display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:var(--s2) var(--s3)}
.who li{border-top:2px solid var(--black);padding-top:var(--s1);font-size:18px;line-height:1.4}
.who b{display:block;font-weight:600;font-size:22px;letter-spacing:-.02em;margin-bottom:6px}
.trust{color:var(--grey-text)}
.trust a{color:var(--black);text-decoration:underline;text-decoration-color:var(--orange);text-decoration-thickness:2px;text-underline-offset:.2em}
.faq{margin-top:var(--s2);display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:var(--s2) var(--s3)}
.faq div{border-top:2px solid var(--black);padding-top:var(--s1)}
.faq dt{font-weight:600;font-size:22px;letter-spacing:-.02em;line-height:1.15}
.faq dd{margin:6px 0 0;font-size:18px;line-height:1.4;max-width:30em}
.step p a{text-decoration:underline;text-decoration-color:var(--orange);text-decoration-thickness:2px;text-underline-offset:.2em}
/* Form context stays visible on direct links. */
.form__when{color:#ff9158;font-weight:600;font-size:15px;text-transform:uppercase;letter-spacing:.035em;margin-bottom:10px}
.form__when span{display:inline-block}
.form__intro .sec__h{font-size:clamp(31px,3.8vw,60px)}
.form__intro .sec__p{font-size:clamp(17px,1.5vw,22px);max-width:32em}
.form__intro .choose{margin-top:4px;font-size:17px}
.form__intro .choose:focus-visible{outline-color:white}
.form__choice{font-weight:600;color:#ff9158;font-size:17px}
#prereg>.f__row>.opts{display:grid;grid-template-columns:minmax(0,1fr)}
#prereg>.f__row .opt span{display:flex}
#track-note{font-size:15px}
.f__grp+.f__grp{margin-top:-18px;border-top:0}
.f__grp .shared{color:#ff9158;font-weight:600}
.partners .choose{margin-top:6px;text-decoration-color:black}
@media(min-width:1100px){
  .form{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1.65fr);align-items:start;gap:var(--s3)}
  #prereg,.form .done,.form .fallback{margin-top:0}
  .form__when span{display:inline-block}
.form__intro .sec__h{font-size:clamp(38px,3.35vw,54px)}
}
.pf__h{scroll-margin-top:94px;margin-top:var(--s3);font-weight:600;font-size:clamp(22px,2.2vw,32px);letter-spacing:-.03em}
.partners .f--light label,.partners .f--light legend{color:var(--black)}
.partners .f--light input[type=text],.partners .f--light input[type=email]{background:var(--white);color:var(--black);border-color:var(--black)}
.partners .f--light .opt span{border-color:var(--black)}
.partners .f--light .opt input:checked+span{background:var(--black);border-color:var(--black);color:var(--white)}
.partners .f--light .opt input:focus-visible+span,.partners .f--light input:focus-visible{outline-color:var(--black)}
.partners .f--light button{background:var(--black);color:var(--white)}
.partners .f--light .f__small{color:var(--black)}
.partners .f--light button:focus-visible{outline:3px solid black;outline-offset:3px}
.form button:focus-visible,.form .done:focus-visible{outline:3px solid white;outline-offset:3px}
.partners .f--light .f__msg[data-kind=err],.partners .f__error{color:var(--black);font-weight:600}
.partners .done{color:var(--black)}
.sticky,.sticky[hidden],.f[hidden],.f [hidden],.sh--open ~ .sticky,.sticky[hidden].pill{display:none}
.fallback{margin-top:var(--s2);font-size:17px}
.fallback a,.f__small a{text-decoration:underline;text-underline-offset:.2em}
.fallback a:focus-visible,.f__small a:focus-visible{outline:2px solid currentColor;outline-offset:3px}
.f :is(input,summary,select,button){scroll-margin-block:96px 24px}
@media (max-width:820px){.sticky{display:inline-flex;position:fixed;z-index:40;left:var(--g);right:var(--g);bottom:calc(var(--g) + env(safe-area-inset-bottom));min-height:54px;font-size:17px;box-shadow:0 6px 24px rgba(0,0,0,.28);}.faq{grid-template-columns:minmax(0,1fr)}}
@media (prefers-reduced-motion:reduce){html{scroll-behavior:auto}}
.partners{margin-top:var(--s4);background:var(--orange);color:var(--black);border-radius:24px;padding:var(--s3);scroll-margin-top:calc(84px + env(safe-area-inset-top))}
.partners .who li{border-color:var(--black)}
.form{margin-top:var(--s4);background:var(--black);color:var(--white);border-radius:24px;padding:var(--s3);scroll-margin-top:calc(84px + env(safe-area-inset-top))}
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
.f__send{display:flex;flex-wrap:wrap;align-items:center;gap:0 20px}
.f__send .f__small a{display:inline-flex;align-items:center;min-height:44px}
.f button{min-height:56px;padding:10px 16px;border-radius:999px;border:0;background:var(--orange);color:var(--black);font:inherit;font-weight:600;cursor:pointer}
.f button:disabled{opacity:.6;cursor:default}
.f :focus-visible{outline-color:var(--white)}
.f__msg{flex-basis:100%;font-size:17px;line-height:1.4}
.f__error{font-size:16px;line-height:1.35}
.f__msg[data-kind=err],.f__error{color:#ffb199}
.f__grp{min-width:0;border-block:1px solid #777}
.f__grp summary{display:flex;line-height:1.2;align-items:center;justify-content:space-between;gap:12px;padding:13px 0;cursor:pointer;list-style:none;font-size:17px;font-weight:600}
.f__grp summary::-webkit-details-marker{display:none}
.f__grp summary::after{content:"+";font-size:26px;color:var(--orange)}
.f__grp[open] summary::after{content:"−"}
.f__grp small{display:block;line-height:1.32;font-size:15px;color:#ddd;font-weight:400;margin-top:3px}
.f__profile,.f__hardware{display:grid;grid-template-columns:minmax(0,1fr);gap:22px}
.f__profile{padding:0 0 18px}
.f__small{font-size:16px;line-height:1.4;color:#ddd;max-width:44em}
.f__msg:not(:empty){margin-top:12px}
.hp{position:absolute;left:-9999px;width:1px;height:1px;overflow:hidden}
.done{margin-top:var(--s2);font-size:clamp(22px,2.4vw,32px);line-height:1.2;letter-spacing:-.02em;max-width:26em}
@media (hover:hover){.f button:hover:not(:disabled){background:var(--white);color:var(--black)}}
@media (max-width:820px){.who{grid-template-columns:minmax(0,1fr)}.step{grid-template-columns:auto minmax(0,1fr);padding:var(--s2)}.step__n{grid-column:1}.step .tag{grid-column:2;grid-row:1;justify-self:end}.step>div:nth-child(2){grid-column:1/-1}.partners,.form{padding:var(--s2)}}
@media (max-width:640px){
  .f{grid-template-columns:minmax(0,1fr);row-gap:14px}
  .f__grp+.f__grp{margin-top:-14px}
  .f button{width:100%}
  .f__send{justify-content:center}
  .form__intro .sec__p{font-size:16px}
  .form__intro .choose{margin-top:0}
  .form__when{font-size:14px;text-transform:none;letter-spacing:.01em}
  #prereg{margin-top:10px}
  #prereg>.f__row{gap:6px}
  #prereg>.f__row .opts{gap:6px}
}
@media (orientation:landscape) and (max-height:480px){
  main{padding-top:12px}
  .hero__copy{padding:0}
  .hero h1{font-size:48px;margin:10px 0}
  .hero .lede{font-size:17px;line-height:1.2}
  .hero .acts{margin-top:12px}
  .hero .acts .pill{min-height:44px}
  .sticky.pill{display:none}
}
@media (max-width:480px){.step .tag{white-space:normal;height:auto;min-height:30px;padding:4px 12px;text-align:right}}
"""

T = {
 "cs": dict(
  path="hackathon/", other="/en/hackathon/", other_lang="en", other_label="EN", other_aria="English",
  title="Build Season: robotický hackathon, březen–duben 2027 | PROTO ROBOT",
  desc='Postavte vlastní prototyp nebo řešte výzvu partnera. Robotický hackathon Build Season proběhne v březnu a dubnu 2027. Přihlásit se můžete i bez týmu.',
  skip='Přeskočit na obsah', kicker='Robotický hackathon', season='Březen–duben 2027',
  h1="<b>Build</b> Season",
  lede='Za několik týdnů postavte prototyp a&nbsp;ukažte ho partnerům a&nbsp;investorům. Přijďte s&nbsp;vlastním nápadem nebo si vyberte výzvu od firmy.',
  trust='Na dvou večerech PROTO ROBOT v&nbsp;Praze a&nbsp;Brně jsme zaznamenali celkem zhruba 200 návštěv.', trust_a='Večer v Brně', trust_href='/1/',
  cta='Předregistrovat se', cta2='Pro firmy',
  note='Nezávazně i&nbsp;bez týmu. Přesné termíny oznámíme později.',
  photos='Z našich setkání v Praze a Brně', previous='Předchozí fotka', next_photo='Další fotka', close='Zavřít', of='z',
  note2="Ceny a hardware oznámíme spolu s termíny.",
  nav=[("/akce/", "Akce"), ("/dilny/", "Kde stavět"), ("/granty/", "Granty"), ("#partners", "Pro partnery")], here="Hackathon", follow="Sledovat",
  tracks_h='Co chcete stavět?',
  tracks=[
   ('hardware', 'Fyzický robot', 'Na úvodním víkendu začnete s&nbsp;hardwarem. V&nbsp;dalších týdnech budete prototyp stavět a&nbsp;testovat vlastním tempem.', 'Zvolit hardware'),
   ('sim', 'Simulace na dálku', 'Robota vyvíjíte a&nbsp;testujete v&nbsp;simulaci odkudkoli. Pokud postoupíte do finále, přijedete na něj osobně.', 'Zvolit simulaci'),
  ],
  undecided="Kategorii vyberu později",
  steps_h="Jak to proběhne",
  steps=[
   ("01", "Přípravné workshopy", 'V&nbsp;lednu a&nbsp;únoru poznáte další účastníky a&nbsp;vyzkoušíte si nástroje. První workshop je pro zakladatele a&nbsp;proběhne 12.&nbsp;ledna v&nbsp;Praze. <a href="/akce/#venture-workshop">Více o&nbsp;workshopu</a>', "Před startem", False),
   ("02", "Hardwarový víkend", "Firmy představí výzvy z&nbsp;praxe, vzniknou týmy a&nbsp;začne se stavět.", "Start", True),
   ("03", "Několik týdnů stavění", 'Přístup do dílen a&nbsp;coworkingů, mentory a&nbsp;workshopy s&nbsp;partnery zatím domlouváme. Prohlédněte si mapy dílen <a href="/dilny/">v&nbsp;Praze</a> a <a href="/dilny/brno/">v&nbsp;Brně</a>.', "Několik týdnů", False),
   ("04", "Demo den", "Živá dema před partnery a&nbsp;investory.", "Finále", True),
   ("05", "Rezidence", "Pro nejlepší týmy připravujeme krátké rezidence u&nbsp;partnerů, kde si řešení vyzkouší v&nbsp;reálném prostředí.", "Po finále", False),
  ],
  who_h="Pro koho to je",
  who=[("Studenti a&nbsp;výzkumníci", "Postavte něco, co funguje i&nbsp;mimo laboratoř."),
       ("Inženýři a&nbsp;vývojáři", "Pár hodin týdně pro vlastního robota."),
       ("Zakladatelé", "Tým, zpětná vazba a&nbsp;první kontakty na zákazníky.")],
  who_p='Když si zatím nejste jistí projektem nebo kategorií, obojí můžete nechat otevřené.',
  faq_h='Časté otázky',
  faq=[("Musím mít tým?", "Ne. Týmy vzniknou na přípravných workshopech a&nbsp;na úvodním víkendu."),
       ("Musím být celou dobu na místě?", "Ne. Jsou dva treky: hardware a&nbsp;simulace. V&nbsp;simulačním treku pracujete na dálku a&nbsp;osobně přijedete jen na finále, pokud do něj postoupíte."),
       ("Můžu přijít s&nbsp;vlastním projektem?", "Ano. Vyberete si mezi vlastním projektem a&nbsp;výzvou partnera."),
       ("Kdy to bude?", "V&nbsp;březnu a&nbsp;dubnu 2027. Přesné termíny upřesníme a&nbsp;předregistrovaným je pošleme e-mailem."),
       ("K&nbsp;čemu se předregistrací zavazuji?", "K&nbsp;ničemu. Dáte nám vědět, že máte zájem, a&nbsp;my vás pozveme na workshopy a&nbsp;včas pošleme termíny.")],
  sticky="Předregistrovat se", confirmed="Zobrazit potvrzení",
  privacy='<a href="/soukromi/" target="_blank" rel="noopener">Ochrana osobních údajů</a>',
  fallback='Formulář není dostupný. <a href="https://www.linkedin.com/company/protorobot/">Napište nám na LinkedInu</a>.',
  par_h='Nabídněte týmu spolupráci',
  par_p='Nabídněte týmům problém z&nbsp;praxe, vybavení nebo místo, kde si mohou prototyp vyzkoušet.',
  par_proof="V&nbsp;anketě před večerem v&nbsp;Brně chtěla zhruba čtvrtina registrovaných kontakt na pilotní projekt.",
  par=[("challenge", "Zadejte výzvu", "Popište problém z&nbsp;provozu, kterému se tým může několik týdnů věnovat.", "Nabídnout výzvu"),
       ("technology", "Dejte týmům technologii", "Hardware, software nebo data. Týmy s&nbsp;vaší technologií pracují několik týdnů a&nbsp;vy dostanete zpětnou vazbu.", "Nabídnout technologii"),
       ("residency", "Pozvěte tým k&nbsp;sobě", "Krátká rezidence po demo dni: řešení si vyzkoušíte ve svém prostředí.", "Nabídnout rezidenci")],
  par_btn="Formulář pro partnery",
  pf=dict(h="Partnerství Build Season", name="Jméno a příjmení", email="Pracovní e-mail", org="Firma", what="Co chcete probrat jako první?",
          what_o=[("challenge", "Výzva"), ("technology", "Technologie"), ("residency", "Rezidence"), ("unsure", "Zatím nevím")],
          send="Mám zájem o spolupráci", small="Nezávazně. Ozveme se vám a&nbsp;domluvíme krátký hovor, kde můžeme probrat i&nbsp;další možnosti.",
          ok="Děkujeme. Ozveme se vám a&nbsp;domluvíme krátký hovor."),
  form_h='Předregistrace',
  form_p='Nezávazně i&nbsp;bez týmu. Termíny a&nbsp;pozvánky na workshopy pošleme e-mailem.',
  f=dict(name="Jméno a příjmení", email="E-mail", role="Kdo jste", city="Město", school="Vysoká škola a fakulta (nepovinné)", hours="Kolik hodin týdně byste tomu mohli věnovat? (odhad, nepovinné)",
         what="S čím přijdete",
         track="Kategorie", track_o=[("hardware", "Hardware: fyzický robot"), ("sim", "Simulace: na dálku"), ("unsure", "Ještě nevím")],
         par_block='Profil a vybavení', optional='Nepovinné',
         par_block_p='Podle odpovědí připravíme vybavení a&nbsp;workshopy.',
         sharing='Sdílení kontaktu',
         recipients=dict(
             none='Kontakt nikomu nepředáme.',
             hiring='Pouze firmy, které nabírají lidi.',
             partners='Pouze partneři výzev a hardwaru.',
             both='Firmy, které nabírají lidi, i partneři výzev a hardwaru.'),
         skip_answer='Bez odpovědi',
         sim_note='Při simulaci přijedete osobně jen na finále, pokud postoupíte.',
         chosen=dict(hardware='Vybrali jste hardware.', sim='Vybrali jste simulaci.', unsure='Kategorii vyberete později.'),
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
         ok='Děkujeme za předregistraci. Termíny a pozvánky na přípravné workshopy Build Season vám pošleme e-mailem.',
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
  desc='Build your own prototype or tackle a partner challenge. Join the Build Season robotics hackathon in March and April 2027, solo or with a team.',
  skip='Skip to content', kicker='Robotics hackathon', season='March–April 2027',
  h1="<b>Build</b> Season",
  lede='Build a prototype over several weeks and demo it to partners and investors. Bring your own idea or tackle a company challenge.',
  trust='Our two PROTO ROBOT meetups in Prague and Brno drew about 200 attendees in total.', trust_a='Brno meetup', trust_href='/en/1/',
  cta='Pre-register', cta2='For companies',
  note='Join solo or with a team. No commitment. Exact dates to come.',
  photos='From our meetups in Prague and Brno', previous='Previous photo', next_photo='Next photo', close='Close', of='of',
  note2="Prizes and hardware will be announced with the dates.",
  nav=[("/en/akce/", "Events"), ("/en/dilny/", "Where to build"), ("/en/granty/", "Grants"), ("#partners", "For partners")], here="Hackathon", follow="Follow",
  tracks_h='What will you build?',
  tracks=[
   ('hardware', 'Hardware', 'Start with hardware at the opening weekend. Spend the following weeks building and testing a physical robot at your own pace.', 'Choose hardware'),
   ('sim', 'Remote simulation', 'Develop and test a simulated robot from anywhere. If you reach the final, you’ll attend it in person.', 'Choose simulation'),
  ],
  undecided="Choose a track later",
  steps_h="How it works",
  steps=[
   ("01", "Warm-up workshops", 'Meet potential teammates and try the tools in January and February. The first workshop is for founders on 12&nbsp;January in Prague. <a href="/en/akce/#venture-workshop">Workshop details</a>', "Before the start", False),
   ("02", "Hardware weekend", "Companies present real challenges, teams form and building starts.", "Start", True),
   ("03", "Several weeks of building", 'We’re arranging access to workshops and coworking spaces, along with mentoring and partner sessions. Explore the makerspace maps <a href="/en/dilny/">in Prague</a> and <a href="/en/dilny/brno/">in Brno</a>.', "Several weeks", False),
   ("04", "Demo day", "Live demos in front of partners and investors.", "Finale", True),
   ("05", "Residencies", "For the best teams we are preparing short residencies with partners, to try the solution in a real environment.", "After the finale", False),
  ],
  who_h="Who it is for",
  who=[("Students and researchers", "Build something that works outside the lab."),
       ("Engineers and developers", "A few hours a week for a robot of your own."),
       ("Founders", "A team, feedback and first customer contacts.")],
  who_p='Still deciding on a project or a track? You can leave both choices open when you pre-register.',
  faq_h='Common questions',
  faq=[("Do I need a team?", "No. Teams form at the warm-up workshops and at the opening weekend."),
       ("Do I have to be there in person?", "No. There are two tracks: hardware and simulation. In the simulation track you work remotely and come in person only for the final, if you make it."),
       ("Can I bring my own project?", "Yes. You choose between your own project and a partner challenge."),
       ("When is it?", "March and April 2027. Exact dates are to be announced; everyone pre-registered gets them by e-mail."),
       ("What do I commit to by pre-registering?", "Nothing. You tell us you are interested; we invite you to the workshops and send the dates in time.")],
  sticky="Pre-register", confirmed="View confirmation",
  privacy='<a href="/en/privacy/" target="_blank" rel="noopener">Privacy policy</a>',
  fallback='The form is unavailable. <a href="https://www.linkedin.com/company/protorobot/">Message us on LinkedIn</a>.',
  par_h='Partner with a team',
  par_p='Help a team test a prototype against a real problem at your company.',
  par_proof="In the survey before the Brno evening, about a quarter of those registered wanted a contact for a pilot project.",
  par=[("challenge", "Set a challenge", "Describe a problem from your operations that a team could work on for several weeks.", "Offer a challenge"),
       ("technology", "Give teams your technology", "Hardware, software or data. Teams work with your technology for several weeks and you get their feedback.", "Offer technology"),
       ("residency", "Host a team", "A short residency after demo day: try the solution in your own environment.", "Offer a residency")],
  par_btn="Partner form",
  pf=dict(h="Partner with Build Season", name="Full name", email="Work e-mail", org="Company", what="What would you like to discuss first?",
          what_o=[("challenge", "Challenge"), ("technology", "Technology"), ("residency", "Residency"), ("unsure", "Not sure yet")],
          send="Request a call", small="No commitment. We will get back to you and set up a short call to discuss this and other options.",
          ok="Thank you. We will get back to you and set up a short call."),
  form_h='Pre-registration',
  form_p='No team or commitment needed. We’ll email you dates and workshop invitations.',
  f=dict(name="Full name", email="E-mail", role="I am a…", city="City", school="University and faculty (optional)", hours="Hours per week you could spare (rough guess, optional)",
         what="What will you work on?",
         track="Track", track_o=[("hardware", "Hardware: a physical robot"), ("sim", "Simulation: remote"), ("unsure", "Not sure yet")],
         par_block='Profile and equipment', optional='Optional',
         par_block_p='Your answers help us plan equipment and workshops.',
         sharing='Contact sharing',
         recipients=dict(
             none='Your contact won’t be shared.',
             hiring='Hiring companies only.',
             partners='Challenge and hardware partners only.',
             both='Hiring companies and challenge and hardware partners.'),
         skip_answer='Skip this question',
         sim_note='Simulation is remote. Finalists attend the final in person.',
         chosen=dict(hardware='You chose hardware.', sim='You chose simulation.', unsure='You can choose a track later.'),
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
         ok='Thanks for pre-registering. We’ll email you Build Season dates and invitations to the warm-up workshops.',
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
  const recipients=document.getElementById('recipients');
  const chosen=document.getElementById('chosen');
  const choices=document.querySelectorAll('[data-track]');
  function syncAnswers(){
    if(!prereg.isConnected)return;
    syncHardware();
    const {consent_hiring,consent_partners,track}=prereg.elements;
    const group=consent_hiring.checked
      ? (consent_partners.checked?'both':'hiring')
      : (consent_partners.checked?'partners':'none');
    if(recipients.textContent!==C.recipients[group])recipients.textContent=C.recipients[group];
    recipients.classList.toggle('shared',group!=='none');
    const text=C.chosen[track.value]||'';
    if(chosen.textContent!==text)chosen.textContent=text;
    chosen.hidden=!text;
  }
  prereg.addEventListener('change',syncAnswers);
  window.addEventListener('pageshow',syncAnswers);
  syncAnswers();
  // Only an explicit track choice fills an answer. Ordinary links preserve any previous selection.
  if(C.endpoint){
    choices.forEach(link=>{
      link.hidden=false;
      link.addEventListener('click',e=>{
        if(e.ctrlKey||e.metaKey||e.altKey||e.shiftKey)return;
        if(prereg.hasAttribute('aria-busy')||!prereg.isConnected)return;
        const option=prereg.querySelector('input[name=track][value="'+link.dataset.track+'"]');
        if(!option.checked){
          option.checked=true;
          option.dispatchEvent(new Event('input',{bubbles:true}));
          option.dispatchEvent(new Event('change',{bubbles:true}));
        }
      });
    });
  }

  // Explicit partner choices fill only the existing single-interest field.
  // Keep the native jump link and let visitors change their answer in the form.
  const partnerChoices=document.querySelectorAll('[data-interest]');
  function wirePartnerChoices(form,links){
    links.forEach(link=>{
      link.addEventListener('click',e=>{
        if(e.ctrlKey||e.metaKey||e.altKey||e.shiftKey)return;
        if(!form.isConnected||form.hidden||form.hasAttribute('aria-busy'))return;
        const option=form.querySelector('input[name=interest][value="'+link.dataset.interest+'"]');
        if(!option||option.disabled||option.checked)return;
        option.checked=true;
        option.dispatchEvent(new Event('input',{bubbles:true}));
        option.dispatchEvent(new Event('change',{bubbles:true}));
      });
      link.hidden=false;
    });
  }

  document.querySelectorAll('form.f').forEach(f=>{
    const msg=f.querySelector('.f__msg'),btn=f.querySelector('button[type=submit]'),kind=f.dataset.kind;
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
        if(f===prereg){
          sticky.remove();
          choices.forEach(link=>{link.hidden=true});
          chosen.hidden=true;
          document.getElementById('register').textContent=C.confirmed;
          document.querySelector('.form__intro .sec__p').hidden=true;
        }
        const focusConfirmation=canReturnFocus()||(kind==='partner'&&Array.from(partnerChoices).includes(document.activeElement));
        if(kind==='partner')partnerChoices.forEach(link=>{link.hidden=true});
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
      if(kind==='partner')wirePartnerChoices(f,partnerChoices);
    }
  });
  if(C.endpoint&&'IntersectionObserver' in window){
    const seen=new Set();
    const io=new IntersectionObserver(entries=>{
      if(!sticky.isConnected){io.disconnect();return}
      for(const x of entries)x.isIntersecting?seen.add(x.target):seen.delete(x.target);
      sticky.hidden=seen.size>0;
    });
    document.querySelectorAll('#prereg-sec,#partners,.hero,.sf').forEach(el=>io.observe(el));
  }
})();
"""

# The first three thumbnails form the mobile strip. The viewer always has all four.
MEETUP_PHOTOS = (
    ("0", "8035", dict(cs="Návštěvník si v Praze prohlíží robota Reachy Mini",
                      en="A visitor looks at Reachy Mini in Prague")),
    ("1/gal", "9544", dict(cs="Návštěvník v Brně zkouší VR simulátor chirurgického robota Versius",
                          en="A visitor tries the Versius surgical robot VR simulator in Brno")),
    ("0", "8230", dict(cs="Humanoidní robot mezi návštěvníky v Praze",
                      en="A humanoid robot among the crowd in Prague")),
    ("1/gal", "9162", dict(cs="Publikum v Brně tleská", en="The audience applauds in Brno")),
)

GALLERY_JS = r"""
(() => {
  const links = [...document.querySelectorAll('.meetups__grid a')];
  const viewer = document.querySelector('.viewer');
  if (!links.length || !viewer || typeof viewer.showModal !== 'function') return;
  const stage = viewer.querySelector('.viewer__stage');
  const image = viewer.querySelector('img');
  const count = viewer.querySelector('.viewer__count');
  let index, opener, pushed = false, start = null;
  function show(n) {
    index = (n + links.length) % links.length;
    image.alt = links[index].querySelector('img').alt;
    image.src = links[index].href;
    count.textContent = (index + 1) + ' ' + viewer.dataset.of + ' ' + links.length;
  }
  const modified = e => e.defaultPrevented || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey;
  links.forEach((link, i) => link.addEventListener('click', e => {
    if (modified(e) || e.button !== 0) return;
    e.preventDefault();
    opener = link;
    show(i);
    viewer.showModal();
    document.documentElement.classList.add('viewer-open');
    // Keep the current form fragment and let Back dismiss the photo.
    try { history.pushState({ meetups: true }, ''); pushed = true; } catch { pushed = false; }
  }));
  function close() {
    if (!viewer.open) return;
    viewer.close();
    document.documentElement.classList.remove('viewer-open');
    start = null;
    if (pushed) { pushed = false; history.back(); }
    // A turn to portrait can hide the fourth thumbnail.
    (opener.getClientRects().length ? opener : links[0]).focus({ preventScroll: true });
  }
  window.addEventListener('popstate', () => { pushed = false; close(); });
  viewer.addEventListener('cancel', e => { e.preventDefault(); close(); });
  viewer.addEventListener('click', e => { if (e.target === viewer || e.target === stage) close(); });
  viewer.querySelector('.viewer__close').addEventListener('click', close);
  viewer.querySelector('.viewer__prev').addEventListener('click', () => show(index - 1));
  viewer.querySelector('.viewer__next').addEventListener('click', () => show(index + 1));
  viewer.addEventListener('keydown', e => {
    if (modified(e) || !['ArrowLeft', 'ArrowRight'].includes(e.key)) return;
    e.preventDefault();
    show(index + (e.key === 'ArrowRight' ? 1 : -1));
  });
  stage.addEventListener('touchstart', e => {
    start = e.touches.length === 1 ? e.touches[0] : null;
  }, { passive: true });
  stage.addEventListener('touchcancel', () => { start = null; }, { passive: true });
  stage.addEventListener('touchend', e => {
    const from = start, to = e.changedTouches[0];
    start = null;
    if (!from || e.touches.length || e.changedTouches.length !== 1 || from.identifier !== to.identifier) return;
    const dx = to.clientX - from.clientX, dy = to.clientY - from.clientY;
    if (Math.abs(dx) > 40 && Math.abs(dx) > Math.abs(dy)) show(index + (dx < 0 ? 1 : -1));
  }, { passive: true });
})();
"""

def opts(name, items, required=True, kind="radio"):
    return '<div class="opts">' + "".join(
        f'<label class="opt"><input type="{kind}" name="{name}" value="{v}"{" required" if required else ""}><span>{l}</span></label>'
        for v, l in items) + "</div>"

def page(lang):
    t = T[lang]; f = t["f"]; pf = t["pf"]
    thumbnails = "\n".join(
        f'      <a href="/img/{folder}/l-{photo}.webp" target="_blank" rel="noopener" aria-haspopup="dialog">'
        f'<img src="/img/{folder}/g-{photo}.webp" width="900" height="600" alt="{html.escape(alt[lang])}"'
        f' decoding="async" loading="{"lazy" if i >= 3 else "eager"}"></a>'
        for i, (folder, photo, alt) in enumerate(MEETUP_PHOTOS))
    faq = "".join(f"<div><dt>{q}</dt><dd>{a}</dd></div>" for q, a in t["faq"])
    url = "https://protorobot.cz/" + t["path"]
    # current page first, so it is visible in the scrolling menu on phones
    nav = f'    <a class="pill" href="{url}" aria-current="page">{t["here"]}</a>\n'
    nav += "\n".join(f'    <a class="pill" href="{h}">{l}</a>' for h, l in t["nav"])
    tracks = "\n".join(f'''    <li>
      <h3>{heading}</h3>
      <p>{description}</p>
      <a class="choose" href="#prereg-sec" data-track="{value}" hidden>{action} <span aria-hidden="true">→</span></a>
    </li>''' for value, heading, description, action in t["tracks"])
    steps = "\n".join(f'''  <li class="step{" step--key" if key else ""}">
    <span class="step__n" aria-hidden="true">{n}</span>
    <div><h3>{h}</h3><p>{p}</p></div>
    <span class="tag">{tag}</span>
  </li>''' for n, h, p, tag, key in t["steps"])
    who = "".join(f"<li><b>{a}</b>{b}</li>" for a, b in t["who"])
    par = "".join(f'<li><b>{a}</b>{b}<br><a class="choose" href="#partner-contact" data-interest="{value}" hidden>{action} <span aria-hidden="true">↓</span></a></li>' for value, a, b, action in t["par"])
    roles = "".join(f'<option value="{v}">{l}</option>' for v, l in f["roles"])
    hours = "".join(f'<option value="{v}">{l}</option>' for v, l in f["hours_o"])
    foot = "".join(f'<a href="{h}">{l}</a>' for h, l in t["foot"])
    unent = lambda s: html.unescape(s)
    cfg = json.dumps(dict(endpoint=FORM_ENDPOINT, extra=FORM_EXTRA, sending=f["sending"],
                          recipients=f["recipients"], chosen=f["chosen"], confirmed=t["confirmed"],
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

<main id="main" tabindex="-1">
<div class="hero">
  <div class="hero__copy">
    <div class="kicker"><svg viewBox="0 0 560 140" aria-hidden="true"><rect x="0" y="58" width="372" height="24" fill="#FF5A00"/><circle cx="442" cy="70" r="70" fill="#FF5A00"/></svg>{t["kicker"]} <span>{t["season"]}</span></div>
    <h1>{t["h1"]}</h1>
    <p class="lede">{t["lede"]}</p>
    <div class="acts">
      <a class="pill pill--orange" href="#prereg-sec" id="register">{t["cta"]}</a>
      <a class="pill secondary" href="#partners">{t["cta2"]}</a>
    </div>
    <p class="note">{t["note"]}</p>
  </div>
  <figure class="meetups">
    <div class="meetups__grid">
{thumbnails}
    </div>
    <figcaption id="meetups-caption">{t["photos"]}</figcaption>
  </figure>
</div>

<section class="sec" aria-labelledby="why-h">
  <h2 class="sec__h" id="why-h">{t["tracks_h"]}</h2>
  <ul class="tracks" role="list">
{tracks}
  </ul>
  <a class="choose" href="#prereg-sec" data-track="unsure" hidden>{t["undecided"]} <span aria-hidden="true">→</span></a>
</section>

<section class="sec" aria-labelledby="steps-h">
  <h2 class="sec__h" id="steps-h" tabindex="-1">{t["steps_h"]}</h2>
  <ol class="steps">
{steps}
  </ol>
  <p class="note">{t["note2"]}</p>
</section>

<section class="sec" aria-labelledby="who-h">
  <h2 class="sec__h" id="who-h">{t["who_h"]}</h2>
  <ul class="who">{who}</ul>
  <p class="sec__p">{t["who_p"]}</p>
  <p class="note trust">{t["trust"]} <a href="{t["trust_href"]}">{t["trust_a"]}</a></p>
</section>

<section class="sec" aria-labelledby="faq-h">
  <h2 class="sec__h" id="faq-h">{t["faq_h"]}</h2>
  <dl class="faq">{faq}</dl>
</section>

<section class="form" id="prereg-sec" tabindex="-1" aria-labelledby="form-h">
  <div class="form__intro">
    <p class="form__when">Build Season <span>· {t["season"]}</span></p>
    <h2 class="sec__h" id="form-h">{t["form_h"]}<span class="sr"> Build Season</span></h2>
    <p class="sec__p">{t["form_p"]}</p>
    <a class="choose" href="#steps-h">{t["steps_h"]} <span aria-hidden="true">↑</span></a>
    <p class="form__choice" id="chosen" hidden></p>
  </div>
  <p class="fallback">{t["fallback"]}</p>
  <form class="f" id="prereg" aria-labelledby="form-h" method="post" data-kind="participant" hidden>
    <div class="f__row"><label for="f-name">{f["name"]}</label><input id="f-name" name="name" type="text" autocomplete="name" required></div>
    <div class="f__row"><label for="f-email">{f["email"]}</label><input id="f-email" name="email" type="email" autocomplete="email" inputmode="email" required></div>
    <div class="f__row"><label for="f-role">{f["role"]}</label><select id="f-role" name="role" required><option value="">{f["pick"]}</option>{roles}</select></div>
    <div class="f__row"><label for="f-city">{f["city"]}</label><input id="f-city" name="city" type="text" autocomplete="address-level2" required></div>
    <fieldset class="f__row"><legend>{f["what"]}</legend>{opts("project", f["what_o"])}</fieldset>
    <fieldset class="f__row" aria-describedby="track-note"><legend>{f["track"]}</legend>{opts("track", f["track_o"])}<p class="f__small" id="track-note">{f["sim_note"]}</p></fieldset>
    <details class="f__grp f__row--wide" id="profile">
      <summary><span>{f["par_block"]} · {f["optional"]}</span></summary>
      <div class="f__profile">
        <p class="f__small">{f["par_block_p"]}</p>
        <div class="f__row"><label for="f-school">{f["school"]}</label><input id="f-school" name="school" type="text" autocomplete="organization"></div>
        <fieldset class="f__row"><legend>{f["stack"]}</legend>{opts("stack", f["stack_o"], required=False, kind="checkbox")}</fieldset>
        <fieldset class="f__row"><legend>{f["sim"]}</legend>{opts("sim_level", f["sim_o"] + [("", f["skip_answer"])], required=False)}</fieldset>
        <fieldset class="f__row"><legend>{f["hw"]}</legend>{opts("hw_experience", f["hw_o"], required=False, kind="checkbox")}</fieldset>
        <fieldset class="f__row"><legend>{f["bring"]}</legend>{opts("bring_hw", f["bring_o"] + [("", f["skip_answer"])], required=False)}</fieldset>
        <div class="f__hardware" hidden>
          <fieldset class="f__row"><legend>{f["bring_what"]}</legend>{opts("bring_hw_what", f["bring_what_o"], required=False, kind="checkbox")}</fieldset>
          <div class="f__row"><label for="f-bring-other">{f["bring_other"]}</label><input id="f-bring-other" name="bring_hw_other" type="text" autocomplete="off"></div>
        </div>
        <fieldset class="f__row"><legend>{f["look"]}</legend>{opts("looking_for", f["look_o"], required=False, kind="checkbox")}</fieldset>
        <div class="f__row"><label for="f-profile">{f["profile"]}</label><input id="f-profile" name="profile_url" type="text" inputmode="url" autocomplete="url"></div>
        <label class="check"><input type="checkbox" name="captain" value="yes"><span>{f["captain"]}</span></label>
      </div>
    </details>
    <details class="f__grp f__row--wide" id="sharing">
      <summary><span>{f["sharing"]} · {f["optional"]}<small id="recipients" aria-live="polite">{f["recipients"]["none"]}</small></span></summary>
      <div class="f__profile">
        <label class="check"><input type="checkbox" name="consent_hiring" value="yes"><span>{f["consent_hiring"]}</span></label>
        <label class="check"><input type="checkbox" name="consent_partners" value="yes"><span>{f["consent"]}</span></label>
      </div>
    </details>
    <div class="hp" aria-hidden="true"><label>Website<input type="text" name="website" tabindex="-1" autocomplete="off"></label></div>
    <div class="f__send f__row--wide"><button type="submit">{f["send"]}</button><span class="f__small">{t["privacy"]}</span><p class="f__msg" role="status" aria-live="polite"></p></div>
  </form>
</section>

<section class="partners" id="partners" tabindex="-1" aria-labelledby="par-h">
  <h2 class="sec__h" id="par-h">{t["par_h"]}</h2>
  <p class="sec__p">{t["par_p"]}</p>
  <a class="choose" href="#partner-contact">{t["par_btn"]} <span aria-hidden="true">↓</span></a>
  <ul class="who">{par}</ul>
  <p class="sec__p">{t["par_proof"]}</p>
  <h3 class="pf__h" id="partner-contact" tabindex="-1">{pf["h"]}</h3>
  <p class="fallback">{t["fallback"]}</p>
  <form class="f f--light" id="partner" aria-labelledby="partner-contact" method="post" data-kind="partner" hidden>
    <fieldset class="f__row"><legend>{pf["what"]}</legend>{opts("interest", pf["what_o"])}</fieldset>
    <div class="f__row"><label for="p-name">{pf["name"]}</label><input id="p-name" name="name" type="text" autocomplete="name" required></div>
    <div class="f__row"><label for="p-email">{pf["email"]}</label><input id="p-email" name="email" type="email" autocomplete="email" inputmode="email" required></div>
    <div class="f__row"><label for="p-org">{pf["org"]}</label><input id="p-org" name="organisation" type="text" autocomplete="organization" required></div>
    <div class="hp" aria-hidden="true"><label>Website<input type="text" name="website" tabindex="-1" autocomplete="off"></label></div>
    <p class="f__small f__row--wide">{pf["small"]} {t["privacy"]}</p>
    <div class="f__send f__row--wide"><button type="submit">{pf["send"]}</button><p class="f__msg" role="status" aria-live="polite"></p></div>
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
<dialog class="viewer" aria-labelledby="meetups-caption" data-of="{t["of"]}">
  <div class="viewer__bar">
    <button class="viewer__prev" type="button" aria-label="{t["previous"]}">←</button>
    <span class="viewer__count" aria-live="polite" aria-atomic="true"></span>
    <button class="viewer__next" type="button" aria-label="{t["next_photo"]}">→</button>
    <button class="viewer__close" type="button" aria-label="{t["close"]}" autofocus>×</button>
  </div>
  <div class="viewer__stage"><img alt=""></div>
</dialog>
<script>{JS.replace("__CFG__", cfg)}</script>
<script>{GALLERY_JS}</script>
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
