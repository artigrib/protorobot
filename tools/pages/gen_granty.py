import json, sys, os
from html import escape
ROOT = sys.argv[1]
HERE = os.path.dirname(os.path.abspath(__file__))

T = {
 "cs": dict(
  title="Granty a programy pro robotické startupy | PROTO ROBOT",
  desc="Dotace, granty, akcelerátory, kredity a hardwarové programy pro robotické startupy z Prahy a Česka. Částky, uzávěrky a odkazy, ověřeno 30. 10. 2026.",
  canon="https://protorobot.cz/granty/", alt="/en/granty/", altlang="en", altlabel="EN", altname="English",
  skip="Přeskočit na obsah", follow="Sledovat", hgrant="Granty", hakce="Akce", habout="O&nbsp;nás", hbuild="Kde stavět", hpartner="Pro partnery",
  kicker="Komunita PROTO ROBOT", h1a="Peníze", h1b="na roboty",
  lede="Dotace, granty, akcelerátory, kredity a hardware pro robotické startupy z Prahy a Česka. Na jednom místě, s částkami a uzávěrkami.",
  programmes="programů", checked="ověřeno 30. 10. 2026",
  praguelabel="Pozor, Praha",
  prague="Výzvy OP TAK pro malé a střední podniky (vouchery, Aplikace, úvěry Expanze) vyžadují, aby se projekt realizoval mimo Prahu. Rozhoduje místo realizace, ne sídlo firmy. Pro projekty v Praze zůstávají hlavně TA ČR, CzechInvest, programy EU, akcelerátory a kredity.",
  disclaimer="Podmínky a termíny se mění. Před podáním vždy ověřte na webu programu. Nejde o právní ani finanční poradenství.",
  hsoon="Nejbližší termíny", soonnote="příštích 90 dní", filterlabel="Filtr podle typu",
  search="Hledat program", example="Např. hardware, GPU, EIC", availability="Dostupnost", reset="Zrušit filtry",
  found="Nalezeno", noresults="Žádný program neodpovídá výběru. Zkuste jiný dotaz nebo zrušte filtry.",
  states=[("listed","Bez uzavřených"), ("dated","S termínem uzávěrky či konce"), ("rolling","Průběžně"),
          ("upcoming","Otevřou se později"), ("watch","Bez pevného termínu"), ("paused","Pozastavené"),
          ("closed","Uzavřené"), ("all","Včetně uzavřených")],
  missing="Chybí tu program, nebo něco nesedí? Napište nám přes Lumu nebo LinkedIn.",
  foot="© 2026 PROTO ROBOT. Máme toho hodně. A&nbsp;proto robot.",
  footlinks=[("/","Domů"),("/1/","#1"),("/0/","#0"),("/dilny/","Kde stavět"),("/akce/","Co chystáme")],
  t=dict(close="uzávěrka", open="otevírá se", end="konec programu", past="uplynulo", when="termín", today="dnes", all="Vše",
         batch="plné žádosti", brussels="Brusel", checked="Ověřeno", status="Stav", opened="otevřeno od",
         none="V příštích 90 dnech nejsou známé žádné termíny."),
  cats=[("cz","České dotace a granty"),("support","Podpora a služby"),("eu","Evropská unie"),("cascade","Kaskádové výzvy EU"),
        ("accel","Akcelerátory a soutěže"),("compute","Výpočetní kapacita a kredity"),("hw","Hardware a výroba"),("school","Školy a neziskovky")],
 ),
 "en": dict(
  title="Grants and programmes for robotics startups | PROTO ROBOT",
  desc="Grants, accelerators, credits and hardware programmes for robotics startups from Prague and Czechia. Amounts, deadlines and links, checked 30 Oct 2026.",
  canon="https://protorobot.cz/en/granty/", alt="/granty/", altlang="cs", altlabel="CZ", altname="Česky",
  skip="Skip to content", follow="Follow", hgrant="Grants", hakce="Events", habout="About", hbuild="Where to build", hpartner="For partners",
  kicker="PROTO ROBOT community", h1a="Money", h1b="for robots",
  lede="Grants, accelerators, credits and hardware for robotics startups from Prague and Czechia. In one place, with amounts and deadlines.",
  programmes="programmes", checked="checked 30 Oct 2026",
  praguelabel="Note for Prague",
  prague="OP TAK calls for SMEs (vouchers, Aplikace, Expanze loans) require the project to be carried out outside Prague. What counts is where the project happens, not where the company is registered. For projects in Prague the main options are TA ČR, CzechInvest, EU programmes, accelerators and credits.",
  disclaimer="Terms and dates change. Always check the programme's website before applying. This is not legal or financial advice.",
  hsoon="Upcoming dates", soonnote="next 90 days", filterlabel="Filter by type",
  search="Search programmes", example="Try hardware, GPU, EIC", availability="Availability", reset="Clear filters",
  found="Showing", noresults="No programmes match. Try a different search or clear the filters.",
  states=[("listed","Exclude closed"), ("dated","With a deadline or end date"), ("rolling","Rolling"),
          ("upcoming","Opening later"), ("watch","No confirmed date"), ("paused","Paused"),
          ("closed","Closed"), ("all","Include closed")],
  missing="Missing a programme, or something is off? Message us on Luma or LinkedIn.",
  foot='© 2026 PROTO ROBOT. <span lang="cs">Máme toho hodně. A&nbsp;proto robot.</span>',
  footlinks=[("/en/","Home"),("/en/1/","#1"),("/en/0/","#0"),("/en/dilny/","Where to build"),("/en/akce/","What's next")],
  t=dict(close="closes", open="opens", end="programme ends", past="passed", when="timing", today="today", all="All",
         batch="full proposals", brussels="Brussels", checked="Checked", status="Status", opened="open since",
         none="No known dates in the next 90 days."),
  cats=[("cz","Czech grants"),("support","Support and services"),("eu","European Union"),("cascade","EU cascade calls"),
        ("accel","Accelerators and competitions"),("compute","Compute and credits"),("hw","Hardware and manufacturing"),("school","Schools and non-profits")],
 ),
}

# name, cat, url, dates[(iso, kind[, Brussels time])], amount(cs,en), text(cs,en),
# timing when there's no upcoming date (cs,en), optional status and date checked
ROLLING = ("průběžně", "rolling")
I = [
 ("CzechInvest: Technologická inkubace","cz","https://czechinvest.gov.cz/cz/Homepage/Novinky/Listopad-cs/Dalsich-100-milionu-pro-inovace-Technologicka-inkubace-rozsiruje-podporu-ceskym-startupum",[],
  ("až 5 mil. Kč","up to CZK 5M"),
  ("Inkubace PLUS na 18 nebo 24 měsíců. Poslední výzva běžela do 14. 1. 2026, projekt byl prodloužen a inkubace může běžet až do roku 2028.",
   "Incubation PLUS for 18 or 24 months. The last call closed on 14 Jan 2026; the project was extended and incubation can run until 2028."),
  ("další výzva nevyhlášena","next call not announced")),
 ("TA ČR: SIGMA","cz","https://tacr.gov.cz/en/sigma-programme/",[("2026-10-27","close")],
  ("až 730 tis. Kč, 70 %","up to CZK 730k, 70%"),
  ("Dílčí cíl 1 podporuje komercializaci deep-tech řešení malých podniků, které míří k EIC Accelerator. TA ČR podporuje i projekty s pečetí EIC Seal of Excellence.",
   "Sub-objective 1 funds commercialisation of deep tech by small firms heading for the EIC Accelerator. TA ČR also funds projects with an EIC Seal of Excellence."),None),
 ("ESA BIC Czech Republic","cz","https://esa-bic.cz/",[],
  ("až 180 000 € bez podílu","up to €180k, no equity"),
  ("Pro české firmy, které využívají vesmírné technologie mimo vesmírný sektor, nebo naopak.","For Czech companies using space technology outside the space sector, or the reverse."),
  ("další uzávěrka kolem přelomu roku","next deadline around the turn of the year")),
 ("OP TAK: Inovační vouchery","cz","https://apiagentura.gov.cz/podporovane-aktivity-optak/inovacni-vouchery-optak/inovacni-vouchery-vyzva-iv/",[("2027-04-30","close")],
  ("75 %, výdaje 100 tis. až 2 mil. Kč","75%, costs CZK 100k to 2M"),
  ("Služby výzkumných organizací pro malé a střední podniky s alespoň 2 uzavřenými zdaňovacími obdobími. Projekt mimo Prahu.",
   "Services from research organisations for SMEs with at least 2 closed tax periods. Project outside Prague."),None),
 ("OP TAK: Ochrana průmyslového vlastnictví","cz","https://apiagentura.gov.cz/podporovane-aktivity-optak/inovacni-vouchery-optak/inovacni-vouchery-ochrana-prav-prumysloveho-vlastnictvi-vyzva-iii/",[("2027-12-31","close")],
  ("75 %, 50 až 500 tis. Kč","75%, CZK 50k to 500k"),
  ("Přihlášky vynálezů, užitné a průmyslové vzory a ochranné známky pro malé a střední podniky. Projekt mimo Prahu.",
   "Patent applications, utility models, designs and trademarks for SMEs. Project outside Prague."),None),
 ("OP TAK: Aplikace, mezinárodní spolupráce","cz","https://apiagentura.gov.cz/podporovane-aktivity-optak/aplikace-optak/aplikace-mezinarodni-spoluprace/",[("2026-11-30","close")],
  ("3 až 50 mil. Kč, 25 až 80 %","CZK 3M to 50M, 25% to 80%"),
  ("Průmyslový výzkum a vývoj v mezinárodní spolupráci, podíl dotace podle velikosti firmy. Projekt mimo Prahu, příjem do 16:00.",
   "Industrial R&D in international cooperation, grant rate by company size. Project outside Prague, applications until 16:00."),None),
 ("NRB: Expanze úvěry","cz","https://www.nrb.cz/produkt/bezurocny-uver-expanze/",[],
  ("bezúročný úvěr 1 až 100 mil. Kč","interest-free loan CZK 1M to 100M"),
  ("NRB od 10. 8. 2026 nepřijímá nové žádosti. Celá částka je rezervovaná pro již podané žádosti. Změny oznámí NRB na stránce programu.",
   "NRB paused new applications on 10 Aug 2026. Existing applications account for the full budget. Check the programme page for updates."),
  ("Příjem pozastaven","Applications paused"), dict(status="paused",checked="2026-12-20")),

 ("EDIH CTU (CIIRC ČVUT)","support","https://www.edihctu.eu/realizace-sluzeb/",[],
  ("služby se slevou","discounted services"),
  ("Test before Invest, testbed RICAIP v CIIRC, robotické laboratoře ČVUT a AI helpdesk pro malé a střední podniky.",
   "Test before Invest, the RICAIP testbed at CIIRC, CTU robotics labs and an AI helpdesk for SMEs."), ROLLING),
 ("ČVUT InQbay","support","https://www.inqbay.cvut.cz/",[],None,
  ("Inkubátor ČVUT pro studenty, výzkumníky a začínající firmy.","The CTU incubator for students, researchers and early-stage companies."), ROLLING),
 ("Pražský inovační institut","support","https://www.prazskyinovacniinstitut.cz/",[],None,
  ("Ústav hl. m. Prahy: startupové konzultace, startup studio, vzdělávání a Prague Smart Accelerator.",
   "Run by the City of Prague: startup consultations, a startup studio, training and the Prague Smart Accelerator."), ROLLING),
 ("JIC Brno: JICbooster","support","https://www.jic.cz/early-stage-startups",[],None,
  ("Inkubátor ve dvou fázích: validace (2 až 6 měsíců) a vstup na trh (1 až 2 roky). Vstup po prezentaci projektu.",
   "Incubator in two phases: validation (2 to 6 months) and go-to-market (1 to 2 years). Entry by pitching the project."), ROLLING),

 ("EIC Accelerator","eu","https://eic.ec.europa.eu/eic-funding-opportunities/eic-accelerator_en",
  [(date,"batch","17:00") for date in ("2027-01-20","2027-03-17","2027-09-01","2027-11-04")],
  ("grant až 2,5 mil. € · investice 1 až 10 mil. €","grant up to €2.5M · investment €1M to €10M"),
  ("Krátkou žádost můžete podat kdykoli. Po jejím schválení můžete podat plnou žádost. Uvedené termíny určují, kdy EIC zařadí plné žádosti do hodnocení.",
   "Submit a short proposal at any time. Once approved, you can submit a full proposal. The dates show when EIC groups full proposals for evaluation."),
  ("Krátké žádosti kdykoli","Short proposals any time"), dict(status="rolling",checked="2026-12-20")),
 ("Horizon Europe: AI-Driven Robotics for Industry","eu","https://ec.europa.eu/info/funding-tenders/opportunities/portal/screen/opportunities/topic-details/horizon-cl4-2027-04-digital-emerging-05",[("2026-11-17","open"),("2027-03-18","close")],
  ("rozpočet tématu 18 mil. €","topic budget €18M"),
  ("Inovační akce partnerství AI, Data and Robotics (HORIZON-CL4-2027-04-DIGITAL-EMERGING-05) pro konsorcia: integrace a nasazení AI robotiky v průmyslu.",
   "Innovation Action of the AI, Data and Robotics partnership (HORIZON-CL4-2027-04-DIGITAL-EMERGING-05) for consortia: integrating and deploying AI robotics in industry."),None),
 ("EIT AI Entrepreneurs Lab","eu","https://www.eit.europa.eu/our-activities/opportunities/ai-entrepreneurs-lab",[],
  ("až 5 cen po 10 000 €","up to five €10k prizes"),
  ("Pětidenní bootcamp pro studenty a absolventy magisterského a doktorského studia s nápadem v AI nebo robotice, jednotlivci nebo dvojice.",
   "A five-day bootcamp for Master's and PhD students and graduates with an AI or robotics idea, solo or in pairs."),("kolo 2026 uzavřeno, sledujte další","2026 round closed, watch for the next"), dict(status="closed")),
 ("EIT Manufacturing","eu","https://www.eitmanufacturing.eu/",[],None,
  ("Komunita EIT pro výrobu, mezi prioritami průmyslová AI a robotika. Aktuálně bez otevřené výzvy pro startupy.",
   "The EIT community for manufacturing, with industrial AI and robotics among its priorities. No open startup call right now."),("sledujte výzvy","watch for calls")),
 ("Erasmus pro mladé podnikatele","eu","https://www.erasmus-entrepreneurs.eu/",[],
  ("příspěvek na cestu a pobyt","travel and living allowance"),
  ("Až 6 měsíců u zkušeného podnikatele v jiné zemi. Pro ty, kdo podnikat plánují nebo podnikají nejvýše 3 roky.",
   "Up to 6 months with an experienced entrepreneur in another country. For people planning a business or running one for up to 3 years."), ROLLING),
 ("Erasmus+ KA210: malá partnerství","eu","https://erasmus-plus.ec.europa.eu/programme-guide/part-b/key-action-2/small-scale-partnerships",[],
  ("30 000 nebo 60 000 €","€30k or €60k"),
  ("Paušální grant pro partnerství nejméně dvou organizací ze dvou zemí, žádat může veřejná i soukromá organizace.",
   "Lump sum for a partnership of at least two organisations from two countries; public or private organisations can apply."),("uzávěrka obvykle začátkem března","deadline usually early March")),

 ("ROB4GREEN","cascade","https://rob4green-project.eu/open-calls/",[],
  ("až 200 000 € (2. kolo)","up to €200k (round 2)"),
  ("Piloty AI robotiky pro zelenější výrobu, až 3 partneři na projekt.","AI robotics pilots for greener manufacturing, up to 3 partners per project."),
  ("2. kolo plánováno na 2. čtvrtletí 2027","round 2 planned for Q2 2027")),
 ("Cascade Funding Hub","cascade","https://cascadefunding.eu/",[],None,
  ("Soukromý přehled kaskádových výzev (FSTP) z projektů EU, hodí se ke sledování robotických open calls.",
   "A private aggregator of EU cascade (FSTP) calls, useful for tracking robotics open calls."), ROLLING),

 ("Y Combinator","accel","https://www.ycombinator.com/apply",[("2026-11-02","close")],
  ("500 000 $","$500k"),
  ("125 000 $ za 7 % a 375 000 $ na SAFE. Přijímá i jednotlivé zakladatele. Uzávěrka platí pro běh Winter 2027.",
   "$125k for 7% plus $375k on a SAFE. Accepts solo founders. The deadline is for the Winter 2027 batch."),None),
 ("a16z speedrun","accel","https://speedrun.a16z.com/",[("2026-11-01","close")],
  ("až 1 mil. $","up to $1M"),
  ("500 000 $ za 10 % a až 500 000 $ v dalším kole. Uzávěrka platí pro SR008 (únor 2027), SR009 startuje koncem července 2027.",
   "$500k for 10% and up to $500k in the next round. The deadline is for SR008 (Feb 2027); SR009 starts in late July 2027."),None),
 ("Techstars London","accel","https://www.techstars.com/accelerators/london",[("2026-11-18","close")],
  ("220 000 $","$220k"),
  ("Program začíná 8. 3. 2027, Demo Day 3. 6. 2027. Částka je standardní nabídka Techstars.",
   "Programme starts 8 Mar 2027, Demo Day 3 Jun 2027. The amount is Techstars' standard deal."),None),
 ("Hello Tomorrow Global Challenge","accel","https://hello-tomorrow.org/global-challenge/",[("2026-11-30","close")],None,
  ("Deep-tech soutěž s kategorií Industrial AI & Novel Robotics. Tým alespoň 2 lidí, firmy do série B, finále v červnu 2027 v Amsterdamu.",
   "Deep-tech competition with an Industrial AI & Novel Robotics track. Teams of at least 2, startups up to Series B, finals in June 2027 in Amsterdam."),None),
 ("StartupYard","accel","https://startupyard.com/",[],
  ("až 70 000 €","up to €70k"),
  ("Tříměsíční program z Prahy, dnes plně vzdáleně. 25 000 € v hotovosti a 45 000 € ve službách, obvykle za zhruba 5 %.",
   "Three-month programme from Prague, now fully remote. €25k cash and €45k in services, typically for about 5%."),("termín dalšího běhu neznámý","next cohort date unknown")),
 ("HAX (SOSV)","accel","https://hax.co/",[],
  ("až 550 000 $","up to $550k"),
  ("Pre-seed investice jen do hardwarových firem. První investice podle FAQ 250 000 $.",
   "Pre-seed investment in hardware companies only. First cheque per the FAQ is $250k."), ROLLING),
 ("Antler","accel","https://www.antler.co/",[],
  ("až 500 000 € v Evropě","up to €500k in Europe"),
  ("Rezidence, kde si najdete spoluzakladatele. Běhy od března a září, nejbližší pobočky mimo Česko.",
   "A residency where you find a co-founder. Cohorts start in March and September; the nearest locations are outside Czechia."), ROLLING),
 ("Entrepreneur First","accel","https://www.joinef.com/",[],
  ("až 250 000 $","up to $250k"),
  ("Program pro jednotlivce s hledáním spoluzakladatele, v Londýně, Bangalore a San Francisku.",
   "Programme for individuals with co-founder matching, in London, Bangalore and San Francisco."), ROLLING),

 ("EuroHPC AI Factories","compute","https://eurohpc-ju.europa.eu/ai-factories/ai-factories-access-calls_en",[],
  ("Fast Lane až 50 000 GPU hodin","Fast Lane up to 50,000 GPU hours"),
  ("Přístup pro startupy a malé a střední podniky: Playground pro začátek a Fast Lane na 1 až 3 měsíce se schválením do 4 pracovních dnů.",
   "Access for startups and SMEs: Playground to start and Fast Lane for 1 to 3 months with approval within 4 working days."), ROLLING),
 ("Czech AI Factory","compute","https://www.ciirc.cvut.cz/en/czech-ai-factory-launches-czech-republic-offers-its-own-ai-services-and-supercomputing-capacity/",[],None,
  ("Konsorcium IT4Innovations a CIIRC ČVUT: výpočetní kapacita, data, odborná podpora a testování AI pro firmy a startupy.",
   "IT4Innovations and CIIRC CTU consortium: compute, data, expert support and AI testing for companies and startups."), ROLLING),
 ("NVIDIA Inception","compute","https://www.nvidia.com/en-us/startups/",[],
  ("zdarma, bez podílu","free, no equity"),
  ("Kurzy DLI, zvýhodněné ceny vybraného hardwaru a cloudové kredity od NVIDIA a partnerů.",
   "DLI courses, preferred pricing on selected hardware and cloud credits from NVIDIA and partners."), ROLLING),
 ("AWS Activate","compute","https://aws.amazon.com/startups/credits",[],
  ("až 5 000 $, s investorem až 200 000 $","up to $5k, up to $200k via an investor"),
  ("Kredity AWS pro firmy před sérií B založené za posledních 10 let.","AWS credits for pre-Series B companies founded in the last 10 years."), ROLLING),
 ("Google for Startups Cloud","compute","https://cloud.google.com/startup",[],
  ("2 000 $, AI startupy až 350 000 $","$2k, AI startups up to $350k"),
  ("Úroveň Start pro všechny, vyšší kredity pro startupy s financováním od pre-seed do série A.","Start tier for everyone, larger credits for startups funded from pre-seed to Series A."), ROLLING),
 ("OVHcloud Startup Program","compute","https://startup.ovhcloud.com/en/",[],
  ("10 000 € kreditů","€10k in credits"),
  ("Kredity na 12 měsíců, scaleupy až 100 000 €.","Credits for 12 months; scaleups up to €100k."), ROLLING),
 ("Scaleway Startup Program","compute","https://www.scaleway.com/en/startup-program/",[],
  ("1 000 až 36 000 € kreditů","€1k to €36k in credits"),
  ("Úrovně Founders, Early Stage a Growth, žádosti se posuzují měsíčně.","Founders, Early Stage and Growth tiers; applications reviewed monthly."), ROLLING),

 ("JLC Hardware Accelerator","hw","https://jlc3dp.com/hardware-accelerator",[("2026-12-31","end")],
  ("kupóny až 1 600 $","coupons up to $1,600"),
  ("DPS, osazení, 3D tisk a CNC ve dvou fázích. Pro týmy do 5 lidí s funkčním prototypem, které chystají kampaň na Kickstarteru nebo Indiegogu.",
   "PCB, assembly, 3D printing and CNC in two stages. For teams of up to 5 with a working prototype preparing a Kickstarter or Indiegogo campaign."),None),
 ("Bambu Lab Let's Make It Fund","hw","https://blog.bambulab.com/lets-make-it-fund-program-for-makers-who-want-to-achieve-the-impossible",[],
  ("až 300 000 $ na projekt","up to $300k per project"),
  ("Granty na odvážné maker projekty, každé čtvrtletí vyberou 2 až 5. Tiskárna Bambu Lab není podmínkou.",
   "Grants for ambitious maker projects, 2 to 5 picked each quarter. A Bambu Lab printer is not required."), ROLLING),
 ("PCBWay Sponsorship","hw","https://www.pcbway.com/project/sponsor/learnsponsor.aspx",[],
  ("kupóny na DPS","PCB coupons"),
  ("Sponzorovaná výroba DPS po schválení projektu, pro studenty, učitele i další autory projektů. Poštovné se platí.",
   "Sponsored PCB fabrication after project approval, for students, teachers and other makers. You pay shipping."), ROLLING),
 ("Autodesk Fusion for Startups","hw","https://www.autodesk.com/products/fusion-360/startups",[],
  ("zvýhodněně na 3 roky","discounted for 3 years"),
  ("Až 10 uživatelů pro registrované firmy, které navrhují fyzické produkty.","Up to 10 users for registered companies designing physical products."), ROLLING),
 ("Onshape for Startups","hw","https://onshape.com/en/startups/faq",[],
  ("1 rok zdarma","1 year free"),
  ("5 licencí Professional pro nové zákazníky, lze žádat znovu.","5 Professional seats for new customers; you can reapply."), ROLLING),

 ("Nadace ČEZ: Podpora regionů","school","https://www.nadacecez.cz/cs/vyhlasovana-grantova-rizeni/podpora-regionu-110046",[("2026-11-12","close"),("2027-01-04","open")],None,
  ("Pro právnické osoby se sídlem v ČR na veřejně prospěšné projekty, včetně vzdělávání a vědy. Maximální částka není stanovena.",
   "For legal entities based in Czechia, for public-benefit projects including education and science. No set maximum."),None),
]

def localise(k, name, cat, url, dates, amount, text, when, details=None):
    details = dict(details or {})
    if when == ROLLING:
        details.setdefault("status", "rolling")
    other = 1 - k
    terms = [dict(T["en" if k == 0 else "cs"]["cats"])[cat], text[other], amount[other] if amount else ""]
    return dict(name=name, cat=cat, url=url, dates=dates, amount=amount[k] if amount else "",
                alternate=" ".join(terms).strip(),
                text=text[k], when=when[k] if when else "", **details)

def options(pairs):
    return "".join(f'<option value="{escape(key)}">{escape(label)}</option>' for key, label in pairs)


TPL = open(os.path.join(HERE, "tpl_granty.html"), encoding="utf-8").read()
base = open(os.path.join(HERE, "tpl.html"), encoding="utf-8").read()
base = base[base.rindex("<style>", 0, base.index("/* page */"))+7:base.index("/* page */")]
for lang, t in T.items():
    k = 0 if lang == "cs" else 1
    items = [localise(k, *item) for item in I]
    rep = {kk: v for kk, v in t.items() if isinstance(v, str)}
    rep.update(categories=options([("all", t["t"]["all"]), *t["cats"]]), states=options(t["states"]),
               lang=lang, basecss=base, homehref=("/" if lang=="cs" else "/en/"), selfhref=("/granty/" if lang=="cs" else "/en/granty/"),
               footlinks="".join(f'<a href="{h}">{l}</a>' for h,l in t["footlinks"]),
               datajson=json.dumps(dict(lang=lang, t=t["t"], cats=t["cats"], items=items), ensure_ascii=False).replace("<", r"\u003c"))
    html = TPL
    for kk, v in rep.items():
        html = html.replace("{{"+kk+"}}", v)
    assert "{{" not in html, html[html.index("{{"):html.index("{{")+40]
    out = os.path.join(ROOT, "granty" if lang=="cs" else "en/granty", "index.html")
    os.makedirs(os.path.dirname(out), exist_ok=True)
    open(out, "w", encoding="utf-8").write(html)
    print("wrote", out, len(items))

# the header and the footer are the same on every page: tools/pages/chrome.py puts them in
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import chrome
chrome.apply_all()
