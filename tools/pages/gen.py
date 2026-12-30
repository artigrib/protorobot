import json, sys, os
import country
from html import escape
from urllib.parse import quote

ROOT = sys.argv[1]

T = {
 "cs": dict(
  title="Kde stavět v Praze: hackerspacy a dílny | PROTO ROBOT",
  desc="Mapa pražských hackerspaců, makerspaců a otevřených dílen, kde se dá pájet, tisknout a stavět roboty. Kdo tam smí, co tam je a trocha historie.",
  canon="https://protorobot.cz/dilny/", alt="/en/dilny/", altlang="en", altlabel="EN", altname="English",
  skip="Přeskočit na obsah", follow="Sledovat", home="Domů",
  h1a="Kde stavět", h1b="v Praze", cities="Město", prague="Praha",
  find="Najít dílnu", search_label="Vybavení, dílna nebo čtvrť", example="Např. laser, 3D tisk, pájení",
  access_label="Přístup", public_label="Veřejnost", members_label="Členství nebo přihláška", students_label="Studenti",
  show_list="Seznam", reset="Zrušit filtry", clear_access="Zrušit jen filtr přístupu", edit="Upravit filtry", results="Nalezeno",
  empty="Žádná dílna neodpovídá výběru. Zkuste jiné vybavení nebo změňte přístup.",
  unmapped="V seznamu je i dílna bez zveřejněné adresy.",
  show_map="Ukázat na mapě",
  checked="doplněno 24. 12. 2026", active="aktivních míst",
  equipment_label="Vybavení", equipment_note="vše vybrané",
  pick="Porovnat", picked="Vybráno", compare="Porovnání míst", unpick="Odebrat", clear_picks="Zrušit výběr",
  copy_link="Kopírovat odkaz", copied="Odkaz zkopírován", copy_manual="Zkopírujte označený odkaz.",
  close="Zavřít", location="Kde", conditions="Podmínky", links="Odkazy", yes="Ano",
  unknown="Neuvedeno", compare_note="Pomlčka znamená, že místo vybavení neuvádí.",
  compare_more="Další místo přidáte tlačítkem Porovnat na jeho kartě.",
  hmap="Mapa", mapnote="Schéma není v měřítku. Výběrem čísla přejdete na detail dílny. Odkaz Mapy ukáže cestu, pokud známe adresu.",
  hlist="Místa", of="z", hlore="Pražská maker scéna v čase",
  web="web", maps="Mapy", src="zdroje",
  acc={"public":"Pro veřejnost","members":"Členové a na přihlášku","students":"Studenti"},
  missing="Chybí tu dílna, nebo něco nesedí? Napište nám přes Lumu nebo LinkedIn.",
  foot="© 2026 PROTO ROBOT. Máme toho hodně. A&nbsp;proto robot.",
  footlinks=[("/","Domů"),("/1/","#1"),("/0/","#0"),("/granty/","Granty"),("/akce/","Co chystáme")], hgrant="Granty", hakce="Akce", habout="O&nbsp;nás", hbuild="Kde stavět", hpartner="Pro partnery",
  districts=["Holešovice","Dejvice","Strahov","Staré Město","Žižkov","Vinohrady","Smíchov","Nusle","Karlín"],
  timeline=[("2010","Vzniká brmlab, první český hackerspace. Začíná v Bubenské 1 v Holešovicích.",""),
   ("2014","Skupina Ztohoven otevírá Paralelní Polis: hackerspace, kavárna jen na bitcoin a Hackers Congress.",""),
   ("2018","Josef Průša otevírá PrusaLab, 350 m² pro veřejnost. Vzniká FutLab a brmlab se stěhuje k němu na chodbu.",""),
   ("2020","Covid zavírá dílny. PrusaLab se mění v prototypové centrum a akcelerátor.","end"),
   ("2021","Z FutLabu se stává umělecká slévárna bronzu.","end"),
   ("2024","Magistrát otevírá HW Lab Praha. NTK přidává svařování s FS ČVUT. Paralelní Polis končí.",""),
   ("2026","brmlab oslavil 16. narozeniny. Veřejné dílny fungují v NTK, HW Labu i na Hybernské.","now")]
 ),
 "en": dict(
  title="Where to build in Prague: hackerspaces and workshops | PROTO ROBOT",
  desc="A map of Prague hackerspaces, makerspaces and open workshops where you can solder, 3D print and build robots. Who can use them, what they have, and a bit of history.",
  canon="https://protorobot.cz/en/dilny/", alt="/dilny/", altlang="cs", altlabel="CZ", altname="Česky",
  skip="Skip to content", follow="Follow", home="Home",
  h1a="Where to build", h1b="in Prague", cities="City", prague="Prague",
  find="Find a workshop", search_label="Equipment, workshop or area", example="Try laser, 3D printing or CNC",
  access_label="Access", public_label="Public", members_label="Membership or application", students_label="Students",
  show_list="View list", reset="Clear filters", clear_access="Clear access filter only", edit="Edit filters", results="Showing",
  empty="No matching workshops. Try different equipment or change the access filter.",
  unmapped="The list includes a workshop with no published address.",
  show_map="Show on map",
  checked="updated 24 Dec 2026", active="active places",
  equipment_label="Equipment", equipment_note="match all",
  pick="Compare", picked="Selected", compare="Compare places", unpick="Remove", clear_picks="Clear selection",
  copy_link="Copy link", copied="Link copied", copy_manual="Copy the selected link.",
  close="Close", location="Location", conditions="Conditions", links="Links", yes="Yes",
  unknown="Not listed", compare_note="A dash means the venue does not list that equipment.",
  compare_more="To add another place, choose Compare on its card.",
  hmap="Map", mapnote="Select a number to see workshop details. The map is schematic. Use the Maps link for directions where an address is available.",
  hlist="Places", of="of", hlore="Prague's maker scene over time",
  web="website", maps="Maps", src="sources",
  acc={"public":"Open to the public","members":"Members or by application","students":"Students"},
  missing="Missing a workshop, or something is off? Message us on Luma or LinkedIn.",
  foot="© 2026 PROTO ROBOT. Máme toho hodně. A&nbsp;proto robot.",
  footlinks=[("/en/","Home"),("/en/1/","#1"),("/en/0/","#0"),("/en/granty/","Grants"),("/en/akce/","What's next")], hgrant="Grants", hakce="Events", habout="About", hbuild="Where to build", hpartner="For partners",
  districts=["Holešovice","Dejvice","Strahov","Old Town","Žižkov","Vinohrady","Smíchov","Nusle","Karlín"],
  timeline=[("2010","brmlab opens, the first Czech hackerspace, at Bubenská 1 in Holešovice.",""),
   ("2014","The art group Ztohoven opens Paralelní Polis: a hackerspace, a bitcoin-only café and the Hackers Congress.",""),
   ("2018","Josef Průša opens PrusaLab, 350 m² for the public. FutLab opens and brmlab moves in across its corridor.",""),
   ("2020","Covid closes the workshops. PrusaLab becomes a prototyping centre and accelerator.","end"),
   ("2021","FutLab turns into an art bronze foundry.","end"),
   ("2024","The city opens HW Lab Praha. NTK adds welding with ČVUT. Paralelní Polis closes.",""),
   ("2026","brmlab turned 16. Public workshops run at NTK, HW Lab and Hybernská.","now")]
 )
}

P_PRAHA = [
 dict(n=1,uid=1,name="brmlab",lat=50.0835,lon=14.4803,acc="members",q="Pod Kapličkou 3155/20, Praha",web="https://brmlab.cz",mail="brmlab@brmlab.cz",
  src=[("mailing list 2026","https://brmlab.cz/mailman3/hyperkitty/list/brmlab@brmlab.cz/latest?count=100"),("Lupa 2018","https://www.lupa.cz/clanky/jako-cukrarna-pro-geeky-a-kutily-v-praze-otevira-komunitni-dilna-futlab/")],
  cs=dict(kind="hackerspace",area="Praha 3, Pod Kapličkou 3155/20",who="Členství 1 000 Kč měsíčně, studenti 250 Kč. Hosté jsou vítáni na přednáškách a akcích.",gear=["3D tisk","výroba DPS","elektronika","biolab"],lore="První český hackerspace, otevřený v říjnu 2010 v Bubenské 1. Odtud robot BRMBOT pro soutěž RoboTour, větev RepRapu, kterou komunita přijala jako doporučenou, a dílna s Mitchem Altmanem. V roce 2018 se přestěhoval na Žižkov, v říjnu 2026 oslavil 16. narozeniny."),
  en=dict(kind="hackerspace",area="Praha 3, Pod Kapličkou 3155/20",who="Membership CZK 1,000 a month, students CZK 250. Guests are welcome at talks and events.",gear=["3D printing","PCB making","electronics","biolab"],lore="The first Czech hackerspace, opened in October 2010 at Bubenská 1. Home of BRMBOT, built for the RoboTour contest, a RepRap branch the community adopted as recommended, and a workshop with Mitch Altman. Moved to Žižkov in 2018 and turned 16 in October 2026.")),
 dict(n=2,uid=2,name="Polytechnická dílna NTK",lat=50.1039,lon=14.3905,acc="public",q="Národní technická knihovna, Technická 6, Praha",web="https://www.techlib.cz/cs/84997-polytechnicka-dilna",mail="dilna@techlib.cz",
  aliases=["Národní technická knihovna", "Czech National Library of Technology", "Polytechnic Workshop"],
  src=[("techlib.cz","https://www.techlib.cz/cs/84997-polytechnicka-dilna"),("fablabs.io","https://fablabs.io/labs/ntk3dworkshop")],
  cs=dict(kind="veřejná dílna v knihovně",area="Praha 6, Technická 6, přízemí NTK",who="Registrace v NTK a česká adresa, od 18 let. Online školení a certifikát pro každý stroj, rezervace předem. Zdarma, platí se materiál (svařovna má vlastní ceník).",gear=["3D tisk Prusa XL, MK4","laser Epilog","elektronika","dílna dřevo a kov","3D sken","svařování MIG/MAG, TIG, mikroTIG, MMA, svorníkové (na vyžádání)"],lore="Svařovna v halách FS ČVUT je na vyžádání; nutná rezervace předem, platí ceník FS ČVUT. Pořádá i opravárenské dny otevřené všem."),
  en=dict(kind="public library workshop",area="Praha 6, Technická 6, NTK ground floor",who="NTK registration and a Czech address, 18+. Online safety course and a certificate per machine, book ahead. Free, you pay for materials (separate fees apply to welding).",gear=["3D printing (Prusa XL, MK4)","Epilog laser","electronics","wood and metal shop","3D scanner","MIG/MAG, TIG, MicroTIG, MMA, stud welding (on request)"],lore="The welding facility in the CTU mechanical engineering halls is available on request; advance booking and the faculty’s price list apply. The workshop also runs repair days open to anyone.")),
 dict(n=3,uid=3,name="HW Lab Praha",lat=50.0629,lon=14.4285,acc="public",q="Kongresové centrum Praha, 5. května 65",web="https://hwlab.praha.eu",mail="hwlab@hwlabpraha.cz",
  src=[("hwlab.praha.eu","https://hwlab.praha.eu/otevrena-dilna")],
  cs=dict(kind="městský makerspace",area="Praha 4, Kongresové centrum, vchod 11",who="Zdarma v otevírací době, platí se materiál. Předem online registrace a QR kód. Do 18 let s podpisem rodiče.",gear=["3D tisk Prusa, Formlabs, Bambu","laser xTool 55 W","pájení a horký vzduch","osciloskop","nářadí","CNC výšivka"],lore="Otevřen v červnu 2024 z iniciativy Magistrátu a místní tech komunity, provozuje DDM Praha 6. Otevřená dílna út až čt 16:30–20:00, ve čtvrtek opravy elektroniky."),
  en=dict(kind="city makerspace",area="Praha 4, Prague Congress Centre, entrance 11",who="Free during opening hours, you pay for materials. Register online first and get a QR code. Under 18 with a parent's signature.",gear=["3D printing (Prusa, Formlabs, Bambu)","xTool 55 W laser","soldering and hot air","oscilloscope","power tools","CNC embroidery"],lore="Opened in June 2024 by Prague City Hall with the local tech community, run by DDM Praha 6. Open workshop Tue to Thu 16:30–20:00, electronics repair on Thursdays.")),
 dict(n=4,uid=4,name="HYB4 Cirkulární dílna",lat=50.0874,lon=14.4317,acc="public",q="Kampus Hybernská, Hybernská 4, Praha",web="https://kampushybernska.cz/en/cirkularita/cirkularni-dilna-hyb4",mail="dilna@kampushybernska.cz",
  src=[("kampushybernska.cz","https://kampushybernska.cz/en/cirkularita/cirkularni-dilna-hyb4")],
  cs=dict(kind="komunitní dílna",area="Praha 1, Kampus Hybernská",who="Rezervace po hodinách, 150 Kč za osobu a hodinu, po zaškolení. Placené workshopy 650 až 1 800 Kč.",gear=["pájení","vrtačky","pily","frézka","bruska","kompresor"],lore="Dílna cirkulárního programu Univerzity Karlovy v Kampusu Hybernská. Na kovové a dřevěné díly; 3D tisk ani laser tu nejsou."),
  en=dict(kind="community workshop",area="Praha 1, Kampus Hybernská",who="Book by the hour, CZK 150 per person per hour, after training. Paid workshops CZK 650 to 1,800.",gear=["soldering","drills","saws","milling machine","grinder","compressor"],lore="The workshop of Charles University's circularity programme at Kampus Hybernská. Good for metal and wood parts; no 3D printer or laser.")),
 dict(n=5,uid=5,name="PrusaLab",lat=50.1063,lon=14.4405,acc="members",q="PrusaLab, Partyzánská 188/7a, Praha",web="https://prusalab.cz",mail="info@prusalab.cz",
  src=[("prusalab.cz","https://prusalab.cz/"),("Prusa blog 2022","https://blog.prusa3d.com/redefining-prusalab-from-makerspace-to-a-hi-tech-prototyping-center_67340")],
  cs=dict(kind="prototypové centrum",area="Praha 7, Partyzánská 188/7a",who="Není to veřejná dílna. Kontaktujte lab s projektem; přijetí podle kapacity, funguje spíš jako akcelerátor. Nabízí i 3D tisk na zakázku.",gear=["3D tisk","CNC frézování","laser","výroba DPS","vakuové lití"],lore="Josef Průša ho otevřel 6. 6. 2018 jako 350 m² komunitní dílnu, za dva roky měla kolem sta stálých členů. Za covidu se zavřela veřejnosti a v roce 2020 spustila akcelerátor pro hardwarové startupy. Pořádá Prague Hardware Meetup."),
  en=dict(kind="prototyping centre",area="Praha 7, Partyzánská 188/7a",who="Not a public workshop. Contact the lab with a project; acceptance depends on capacity and works more like an accelerator. Also offers 3D printing on demand.",gear=["3D printing","CNC milling","laser","PCB making","vacuum casting"],lore="Josef Průša opened it on 6 June 2018 as a 350 m² community workshop with about a hundred regular members in two years. It closed to the public during Covid and launched a hardware startup accelerator in 2020. Hosts the Prague Hardware Meetup.")),
 dict(n=6,uid=6,name="TAKT Praha",lat=50.0868,lon=14.4635,acc="members",q="Jeseniova 212, Praha",web="https://wiki.taktpraha.cz",mail="info@taktpraha.cz",
  src=[("wiki.taktpraha.cz","https://wiki.taktpraha.cz/")],
  cs=dict(kind="hackerspace",area="Žižkov, Jeseniova 212",who="Členové s přístupem 24/7. Poslední doložená akce je z března 2024, aktivitu před návštěvou ověřte.",gear=["3D tisk","elektronika"],lore="Spolek Takt z.s., kolem roku 2020 popisovaný jako nový hackerspace. Na wiki uvádí čtvrteční lekce elektroniky."),
  en=dict(kind="hackerspace",area="Žižkov, Jeseniova 212",who="Members with 24/7 access. The last documented event is from March 2024; check it is active before you go.",gear=["3D printing","electronics"],lore="Run by Takt z.s., described around 2020 as a new hackerspace. Its wiki lists Thursday electronics lessons.")),
 dict(n=7,uid=7,name="MacGyver, bastlíři Silicon Hill",lat=50.0810,lon=14.3920,acc="students",q="Koleje Strahov blok 9, Praha",web="https://www.siliconhill.cz",mail="",
  src=[("Silicon Hill 2024","https://zapisy.sh.cvut.cz/prilohy/20250227-Vyrocni-zprava-SH-2024.pdf")],
  cs=dict(kind="studentský klub ČVUT",area="Praha 6, koleje Strahov, blok 9",who="Jen členové klubu Silicon Hill, tedy hlavně studenti ČVUT na Strahově. V semestru 4 večery v týdnu bez rezervace.",gear=["pájecí stanice","ultrazvuková čistička","pila na DPS","ruční nářadí"],lore="Elektronická místnost má přezdívku Mučírna, mechanická Mechadílna. Klub vede výroční zprávy už od roku 2009."),
  en=dict(kind="ČVUT student club",area="Praha 6, Strahov dorms, block 9",who="Silicon Hill club members only, mostly ČVUT students living at Strahov. Four evenings a week in term, no booking.",gear=["soldering stations","ultrasonic cleaner","PCB saw","hand tools"],lore="The electronics room is nicknamed Mučírna (torture room), the mechanical one Mechadílna. The club has kept annual reports since 2009.")),
 dict(n=8,uid=8,name="HWLab FIT ČVUT",lat=50.1052,lon=14.3935,acc="students",q="Thákurova 7, Praha",web="https://fit.cvut.cz/en/science-and-research/facilities/laboratories/12218-hardware-workshop-and-laboratory-hwlab",mail="",
  src=[("fit.cvut.cz","https://fit.cvut.cz/en/science-and-research/facilities/laboratories/12218-hardware-workshop-and-laboratory-hwlab")],
  cs=dict(kind="univerzitní laboratoř",area="Praha 6, Thákurova 7, budova A, 10. patro",who="Zaměstnanci a studenti FIT a výzkumné laby. Veřejnosti nepřístupná.",gear=["osciloskopy","logické analyzátory","FPGA","mikropájení","leptání DPS"],lore="Hardwarová dílna Fakulty informačních technologií pro studentské projekty a výzkum."),
  en=dict(kind="university lab",area="Praha 6, Thákurova 7, building A, 10th floor",who="FIT staff and students and research labs. Not open to the public.",gear=["oscilloscopes","logic analysers","FPGA","micro soldering","PCB etching"],lore="The hardware workshop of the Faculty of Information Technology, for student projects and research.")),
 dict(n=9,uid=9,name="Maker Institute",lat=None,lon=None,acc="public",q="",web="https://makerinstitute.cz",mail="info@makerinstitute.cz",
  src=[("makerinstitute.cz","https://makerinstitute.cz/")],
  cs=dict(kind="vzdělávací makerspace",area="Dejvice, adresa labu neuvedena",who="Placené workshopy, např. 500 až 700 Kč za 2 hodiny. Semestrální inkubátor Make-iton pro studenty.",gear=["workshopy"],lore="Dřív provozoval fablaby na dejvickém kampusu. S FEL ČVUT vede od roku 2023 předmět Jak vyrobit (téměř) cokoli."),
  en=dict(kind="education makerspace",area="Dejvice, lab address not published",who="Paid workshops, e.g. CZK 500 to 700 for 2 hours. Make-iton, a one-semester incubator for students.",gear=["workshops"],lore="Used to run fablabs on the Dejvice campus. Since 2023 it co-teaches the FEL ČVUT course How to Make (Almost) Anything.")),
]

P_BRNO = [
 dict(n=1,uid=10,name="FabLab Brno",lat=49.2298,lon=16.5718,acc="members",q="Purkyňova 649/127, Brno",web="https://www.fablabbrno.cz",mail="",
  src=[("FabLab Brno","https://www.fablabbrno.cz/clenstvi/"),("fablabs.io","https://fablabs.io/labs/fablabbrno"),("Lupa 2017","https://www.lupa.cz/clanky/3d-tiskarny-i-laserova-rezacka-v-brne-otevrela-komunitni-digitalni-dilna-fablab/"),("Objev Brno 4/2026","https://www.objevbrno.cz/cs/article/kutilem-v-brne-objevte-mista-kde-vam-pujci-3-d-tiskarnu-truhlarske-stroje-i-sitotisk")],
  cs=dict(kind="otevřená digitální dílna (JIC)",area="Královo Pole, Technologický park, Purkyňova 649/127",who="Členství v dílně JIC od 199 Kč měsíčně. Pro vstup je potřeba účet ve FabShopu, členství a přístupová karta; pro práci se stroji úvodní a příslušné školení. Materiál se platí zvlášť.",gear=["3D tisk","laser","CNC frézka","řezací plotr","elektronika a IoT","mechanická dílna"],lore="Otevřel v dubnu 2017 v Jihomoravském inovačním centru, 182 m², stroje za 3 mil. Kč z kraje a od Honeywellu. První a největší veřejný FabLab na Moravě; z něj vyjela i pojízdná dílna FabLab Experience."),
  en=dict(kind="open digital workshop (JIC)",area="Královo Pole, Technology Park, Purkyňova 649/127",who="JIC workshop membership from CZK 199 per month. Access requires a FabShop account, membership and an access card; using machines requires introductory and machine-specific training. Materials paid separately.",gear=["3D printing","laser","CNC mill","vinyl cutter","electronics and IoT","mechanical workshop"],lore="Opened in April 2017 at the South Moravian Innovation Centre, 182 m², CZK 3M of machines funded by the region and Honeywell. The first and largest public FabLab in Moravia; the FabLab Experience mobile lab grew out of it.")),
 dict(n=2,uid=11,name="base48",lat=49.2227,lon=16.5938,acc="members",q="Palackého třída 742/82, Brno",web="https://base48.cz",mail="",
  src=[("base48.cz","https://base48.cz/index_eng.html")],
  cs=dict(kind="hackerspace",area="Královo Pole, dvůr Palackého třída 742/82, vchod i z Mojmírova nám. 17",who="Členství 1 000 Kč měsíčně, studenti 600 Kč. Veřejnost může přijít prakticky bez omezení, nejlépe s členem; otevřeno ukazuje heatmapa na webu.",gear=["farma 3D tiskáren","elektrolab s osciloskopy","pájení, mikropájení a horký vzduch","CNC","svařování","dřevodílna","cyklodílna","autodílna se zvedákem"],lore="Druhý nejstarší český hackerspace, spolek zapsaný 6. 8. 2010. Začínal na adrese s číslem 48, odtud jméno. Dnes dvůr v Králově Poli s garáží a dílnou."),
  en=dict(kind="hackerspace",area="Královo Pole, courtyard at Palackého třída 742/82, also from Mojmírovo nám. 17",who="Membership CZK 1,000 a month, students CZK 600. The public can drop in with virtually no restrictions, ideally with a member; the website heatmap shows when it is open.",gear=["3D printer farm","electro lab with oscilloscopes","soldering, microsoldering and hot air","CNC","welding","wood shop","bike shop","car workshop with a lift"],lore="The second oldest Czech hackerspace, registered on 6 Aug 2010. It started at an address with the number 48, hence the name. Today a courtyard in Královo Pole with a garage and a workshop.")),
 dict(n=3,uid=12,name="Makerspace KJM, IN-centrum",lat=49.1951,lon=16.6085,acc="public",q="náměstí Svobody 15, Brno",web="https://www.kjm.cz/pobocky/in-centrum",mail="incentrum@kjm.cz",
  aliases=["Knihovna Jiřího Mahena", "Jiří Mahen Library"],
  src=[("kjm.cz","https://www.kjm.cz/pobocky/in-centrum"),("KJM: 3D","https://www.kjm.cz/sluzby/3d-tisk"),("Brno Love 11/2026","https://www.brnolove.cz/makerspace-kjm-brno-poprve/")],
  cs=dict(kind="veřejný makerspace v knihovně",area="střed, náměstí Svobody 15, 2. patro Kleinova paláce",who="Dílna je zdarma, platí se jen 3D tisk: 30 Kč + 7 Kč za 10 g. Tisk pouze pro nekomerční účely, obsluha knihovníkem nebo pod jeho dohledem. Pondělí, úterý a čtvrtek 15 až 18; rezervace online, telefonem nebo e-mailem.",gear=["3D tisk (Prusa MK3S+ a MK4S)","VR Meta Quest 2","roboti Ozobot","kurzy digitálních dovedností"],lore="Pobočka Knihovny Jiřího Mahena pro digitální dovednosti. Nabízí také úvodní lekce 3D tisku pro začátečníky."),
  en=dict(kind="public library makerspace",area="centre, náměstí Svobody 15, 2nd floor of Klein Palace",who="The makerspace is free; only 3D printing costs CZK 30 plus CZK 7 per 10 g. Printing is for non-commercial use only, by a librarian or under their supervision. Monday, Tuesday and Thursday 15:00 to 18:00; book online, by phone or e-mail.",gear=["3D printing (Prusa MK3S+ and MK4S)","VR Meta Quest 2","Ozobot robots","digital skills courses"],lore="The Jiří Mahen Library's branch for digital skills. It also offers introductory 3D printing lessons for beginners.")),
 dict(n=4,uid=13,name="strojLAB, FSI VUT",lat=49.2262,lon=16.5755,acc="students",q="Technická 2896/2, Brno",web="https://www.fme.vutbr.cz",mail="david.skaroupka@vut.cz",
  src=[("Interreg DiSTT 2/2026","https://www.interreg-central.eu/?p=41904"),("Prototyp Brno","https://www.prototypbrno.cz/portfolio/strojlab/")],
  cs=dict(kind="univerzitní FabLab",area="Královo Pole, hlavní budova FSI, Technická 2896/2",who="Studenti a zaměstnanci VUT po vstupním školení. Veřejnosti není určen, kontakt přes vedoucího Davida Škaroupku.",gear=["3D tisk","pájení","prototypování","aditivní technologie"],lore="První univerzitní FabLab v Česku, studentům slouží skoro deset let. V únoru 2026 otevřel nový prostor v hlavní budově FSI při akci strojLAB DAY, s projektem DiSTT k digitálním dovednostem."),
  en=dict(kind="university FabLab",area="Královo Pole, FME main building, Technická 2896/2",who="VUT students and staff after an entry training. Not meant for the public; contact via the lead David Škaroupka.",gear=["3D printing","soldering","prototyping","additive technologies"],lore="The first university FabLab in Czechia, serving students for almost ten years. In February 2026 it opened a new space in the FME main building at strojLAB DAY, together with the DiSTT digital skills project.")),
]

# Offsets in SVG units separate nearby workshop buttons on these schematic maps.
# Keep the actual coordinates and the direction links independent of the drawing.
PRAHA_GEO = dict(offsets={2:[-53,-14],8:[57,-5]},box=dict(lon0=14.372,lon1=14.498,lat0=50.054,lat1=50.122),
  rivers=[dict(name="VLTAVA",lat=50.0745,lon=14.4065,rot=-80,pts=[[50.054,14.4165],[50.060,14.4160],[50.0665,14.4165],[50.0725,14.4135],[50.0790,14.4120],[50.0865,14.4115],[50.0910,14.4140],[50.0935,14.4200],[50.0948,14.4290],[50.0968,14.4375],[50.1010,14.4480],[50.1045,14.4605],[50.1090,14.4610],[50.1110,14.4520],[50.1135,14.4380],[50.1140,14.4240],[50.1125,14.4080],[50.1150,14.3960],[50.1220,14.3920]])],
  dpos=[[50.1055,14.4210],[50.0985,14.3900],[50.0740,14.3910],[50.0905,14.4240],[50.0800,14.4600],[50.0725,14.4470],[50.0670,14.3990],[50.0590,14.4420],[50.0960,14.4600]])
BRNO_GEO = dict(offsets={1:[-72,20],2:[28,0],4:[31,15]},box=dict(lon0=16.540,lon1=16.702,lat0=49.170,lat1=49.245),
  rivers=[dict(name="SVRATKA",lat=49.1880,lon=16.5870,rot=-55,pts=[[49.245,16.548],[49.236,16.552],[49.228,16.552],[49.219,16.558],[49.211,16.566],[49.204,16.572],[49.197,16.578],[49.191,16.585],[49.184,16.594],[49.178,16.604],[49.172,16.615],[49.170,16.625]]),
          dict(name="SVITAVA",lat=49.2160,lon=16.6285,rot=-85,pts=[[49.245,16.622],[49.236,16.626],[49.227,16.629],[49.218,16.629],[49.209,16.631],[49.200,16.632],[49.191,16.634],[49.182,16.636],[49.172,16.636]])],
  dpos=[[49.2320,16.5870],[49.2130,16.5690],[49.2040,16.5990],[49.2040,16.6180],[49.1870,16.6060],[49.2230,16.6130],[49.1950,16.5760],[49.2350,16.5640],[49.2170,16.6770]])
CITIES = {
 "praha": dict(P=P_PRAHA, geo=PRAHA_GEO, dir="dilny", search_names=["Praha", "Prague", "Praze", "Prahy"],
   cs=dict(districts=["Holešovice","Dejvice","Strahov","Staré Město","Žižkov","Vinohrady","Smíchov","Nusle","Karlín"]),
   en=dict(districts=["Holešovice","Dejvice","Strahov","Old Town","Žižkov","Vinohrady","Smíchov","Nusle","Karlín"])),
 "brno": dict(P=P_BRNO, geo=BRNO_GEO, dir="dilny/brno", search_names=["Brno", "Brně", "Brna"],
   notice_id="m5", notice_url="https://stehovani.fablabbrno.cz/hobbylab/",
   cs=dict(title="Kde stavět v Brně: FabLab, hackerspace a dílny | PROTO ROBOT", desc="Mapa brněnských dílen, kde se dá tisknout, pájet, řezat laserem a stavět roboty: FabLab Brno, base48, makerspace v knihovně, strojLAB na VUT. Kdo tam smí a co tam je.",
     h1b="v Brně", hlore="Brněnská maker scéna v čase",
     notice_title="Hobbylab se stěhuje", notice_link="Oznámení FabLabu Brno", notice_date="ověřeno 20. 12. 2026",
     notice="Dílna v Rousínově ukončila provoz 18. prosince 2026. Stroje se přesouvají na brněnské výstaviště. Novou společnou dílnu tam FabLab Brno plánuje otevřít na jaře 2027.",
     districts=["Královo Pole","Žabovřesky","střed","Zábrdovice","Štýřice","Černá Pole","Pisárky","Medlánky","Líšeň"],
     timeline=[("2010","Vzniká base48, druhý český hackerspace. Spolek zapsán 6. srpna, jméno podle čísla domu, kde začínal.",""),
       ("2016","Vzniká Hobbylab, řemeslná dílna na dřevo a kov. Na FSI VUT se otevírá studentům strojLAB.",""),
       ("2017","JIC otevírá FabLab Brno v Technologickém parku: 182 m², stroje za 3 miliony od kraje a Honeywellu.",""),
       ("2019","Z FabLabu vyjíždí FabLab Experience, pojízdná dílna o 44 m² s laserem, tiskárnami a robotickou rukou. Hobbylab se stěhuje do Rousínova.",""),
       ("2026","strojLAB otevírá nový prostor v hlavní budově FSI. Knihovna Jiřího Mahena provozuje makerspace v IN-centru na náměstí Svobody.","now")]),
   en=dict(title="Where to build in Brno: FabLab, hackerspace and workshops | PROTO ROBOT", desc="A map of Brno workshops where you can 3D print, solder, laser cut and build robots: FabLab Brno, base48, the library makerspace, strojLAB at VUT. Who can use them and what they have.",
     h1b="in Brno", hlore="Brno's maker scene over time",
     notice_title="Hobbylab is moving", notice_link="FabLab Brno announcement", notice_date="checked 20 Dec 2026",
     notice="The Rousínov workshop closed on 18 December 2026. Its equipment is moving to the Brno Exhibition Centre, where FabLab Brno plans to open a shared workshop in spring 2027.",
     districts=["Královo Pole","Žabovřesky","centre","Zábrdovice","Štýřice","Černá Pole","Pisárky","Medlánky","Líšeň"],
     timeline=[("2010","base48 opens, the second Czech hackerspace. Registered on 6 August, named after the house number where it started.",""),
       ("2016","Hobbylab opens, a craft workshop for wood and metal. strojLAB opens to students at FME VUT.",""),
       ("2017","JIC opens FabLab Brno in the Technology Park: 182 m², CZK 3M of machines funded by the region and Honeywell.",""),
       ("2019","FabLab Experience rolls out of the FabLab, a 44 m² mobile workshop with a laser, printers and a robot arm. Hobbylab moves to Rousínov.",""),
       ("2026","strojLAB opens a new space in the FME main building. The Jiří Mahen Library runs a makerspace at IN-centrum on náměstí Svobody.","now")]),
 ),
}

CITIES["cesko"] = country.overview(P_PRAHA, P_BRNO)
CATALOG_IDS = [p["uid"] for p in CITIES["cesko"]["P"]]
P_PRAHA.extend(country.city_pins(CITIES["cesko"]["P"], "Praha"))
P_BRNO.extend(country.city_pins(CITIES["cesko"]["P"], "Brno"))

# Czech and English labels, then the keyword used in the English equipment tags.
EQUIPMENT = {
    "print": ("3D tisk", "3D printing", "3d print"),
    "laser": ("Laser", "Laser", "laser"),
    "cnc": ("CNC obrábění", "CNC machining", "cnc"),
    "solder": ("Pájení", "Soldering", "solder"),
    "weld": ("Svařování", "Welding", "weld"),
}


def equipment_tags(place):
    # Match the bilingual equipment list only. An embroidery machine does not
    # satisfy the CNC shortcut, nor does a 3D scanner imply access to a printer.
    tags = [s.casefold() for s in place["en"]["gear"]]
    return [key for key, (_, _, token) in EQUIPMENT.items()
            if any(token in tag and "embroidery" not in tag for tag in tags)]


def workshop_data(place):
    # Both languages support the same queries. Historical and negative mentions
    # in the descriptions (e.g. "no 3D printer or laser") are not equipment.
    terms = [place["name"]]
    for lang in ("cs", "en"):
        info = place[lang]
        terms.extend([info["area"], info["kind"], *info["gear"]])
    data = {key: place[key] for key in ("n", "uid", "name", "lat", "lon", "acc")}
    data["tools"] = equipment_tags(place)
    if "region" in place:
        data.update(region=place["region"], mode=place["type"])
        terms.extend((place["city"], *country.REGIONS[place["region"]][:2]))
        city = {"Praha": "praha", "Brno": "brno"}.get(place["city"])
    else:
        city = "praha" if place in P_PRAHA else "brno"
    # Index the actual access category, not access prose (which can mention exclusions).
    for labels in T.values():
        terms.extend([labels["acc"][place["acc"]], labels[place["acc"] + "_label"]])
    # Index inflected city names even when the address names only a district.
    if city:
        terms.extend(CITIES[city]["search_names"])
    # Explicit venue names are searchable without indexing unrelated historical prose.
    terms.extend(place.get("aliases", []))
    # Match the machining label without conflating CNC embroidery with machining.
    if any("cnc" in tag.casefold().split() and "embroidery" not in tag.casefold()
           for tag in place["en"]["gear"]):
        terms.append("CNC machining")
    data["search"] = " ".join(terms)
    return data


def workshop_card(place, lang, labels):
    def link(url, label):
        return f'<a href="{escape(url)}" target="_blank" rel="noopener">{escape(label)}</a>'

    info = place[lang]
    links = []
    if place["web"]:
        links.append(link(place["web"], labels["web"]))
    if place["q"]:
        url = "https://www.google.com/maps/search/?api=1&query=" + quote(place["q"], safe="")
        links.append(link(url, labels["maps"]))
    if place["mail"]:
        address = place["mail"]
        links.append(f'<a class="mail" href="mailto:{quote(address, safe="@")}">{escape(address)}</a>')
    references = info.get("src", place.get("src", []))
    sources = " · ".join(link(url, title) for title, url in references)
    source_note = f'<div class="src">{escape(labels["src"])}: {sources}</div>' if sources else ""
    lore = f'<p class="lore">{escape(info["lore"])}</p>' if info["lore"] else ""
    area, kind = info["area"], info["kind"]
    if "region" in place:
        city = labels["prague"] if place["region"] == "CZ010" else place["city"]
        if area.startswith("Praha "):
            area = city + area[len("Praha"):]
        elif not area.startswith(city):
            area = f'{city}, {area}'
        if place["region"] != "CZ010":
            kind = f'{kind} · {country.region_name(place["region"], lang)}'
        lore = ""
        meta = f'{area} · {kind}'
    else:
        meta = f'{kind} · {area}'
    tags = "".join(f'<span class="tag">{escape(item)}</span>' for item in info["gear"])
    return f'''<article class="card" id="m{place["n"]}" data-access="{escape(place["acc"])}">
  <div class="num">{place["n"]}</div>
  <div><h3 tabindex="-1">{escape(place["name"])}</h3><div class="meta">{escape(meta)}</div></div>
  <div class="body">
    <span class="access">{escape(labels["acc"][place["acc"]])}</span>
    <p>{escape(info["who"])}</p>
    <div class="tags">{tags}</div>
    {lore}
    <div class="links">{"".join(links)}</div>
    {source_note}
  </div>
</article>'''


TPL = open(os.path.join(os.path.dirname(__file__), "tpl.html"), encoding="utf-8").read()
for city, C in CITIES.items():
  for lang, base in T.items():
    t = dict(base); t.update(C[lang])
    cs_url = "https://protorobot.cz/" + C["dir"] + "/"; en_url = "https://protorobot.cz/en/" + C["dir"] + "/"
    t["canon"] = cs_url if lang == "cs" else en_url
    t["alt"] = ("/en/" + C["dir"] + "/") if lang == "cs" else ("/" + C["dir"] + "/")
    t["prague_current"] = ' aria-current="page"' if city == "praha" else ""
    t["brno_current"] = ' aria-current="page"' if city == "brno" else ""
    t["total"] = str(len(C["P"]))
    data = [workshop_data(p) for p in C["P"]]
    html = TPL
    rep = {k: v for k, v in t.items() if isinstance(v, str)}
    rep["lang"] = lang; rep["cs_url"] = cs_url; rep["en_url"] = en_url
    rep["cards"] = "\n".join(workshop_card(p, lang, t) for p in C["P"])
    rep["datajson"] = json.dumps(dict(places=data, ids=CATALOG_IDS, districts=t["districts"], of=t["of"], **C["geo"]), ensure_ascii=False).replace("<", "\\u003c")
    national = city == "cesko"
    rep["country_current"] = ' aria-current="page"' if national else ""
    rep["country_label"] = "Celé Česko" if lang == "cs" else "Czechia"
    rep["cities"] = "Oblast" if lang == "cs" else "Area"
    rep["region_filter"] = country.filters(t,lang) if national else ""
    rep["equipment_filter"] = "".join(
        f'<label class="tool"><input type="checkbox" name="tool" value="{key}">{names[lang == "en"]}</label>'
        for key, names in EQUIPMENT.items() if any(key in p["tools"] for p in data)
    )
    rep["mode_filter"] = (f'<label class="hands-on"><input type="checkbox" id="hands-on">{t["own"]}</label>'
                          if national else "")
    rep["map_height"] = "600" if national else "760"
    rep["drawing"] = country.drawing(lang) if national else ""
    rep["map_credit"] = (f' <a href="https://github.com/jlacko/powerbi-cesko" target="_blank" rel="noopener">{t["boundary"]} · Jindra Lacko</a>'
                         if national else "")
    rep["move_notice"] = ""
    if "notice_url" in C:
        rep["move_notice"] = (f'<aside class="notice" id="{C["notice_id"]}"><h3>{t["notice_title"]}</h3><p>{t["notice"]}</p>'
                              f'<a href="{C["notice_url"]}" target="_blank" rel="noopener">{t["notice_link"]}</a>'
                              f'<span>{t["notice_date"]}</span></aside>')
    rep["timeline"] = "".join(f'<div class="ev {c}"><b>{y}</b><span>{s}</span></div>' for y, s, c in t["timeline"])
    if national:
        rep["timeline"] = f'<p>{t["hint"]}</p>'
    rep["footlinks"] = "".join(f'<a href="{h}">{l}</a>' for h, l in t["footlinks"])
    rep["homehref"] = "/" if lang == "cs" else "/en/"
    rep["selfhref"] = rep["homehref"] + C["dir"] + "/"
    for k, v in rep.items():
        html = html.replace("{{" + k + "}}", v)
    assert "{{" not in html, html[html.index("{{"):html.index("{{")+40]
    out = os.path.join(ROOT, C["dir"] if lang == "cs" else "en/" + C["dir"], "index.html")
    os.makedirs(os.path.dirname(out), exist_ok=True)
    open(out, "w", encoding="utf-8").write(html)
    print("wrote", out)

# the header and the footer are the same on every page: tools/pages/chrome.py puts them in
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import chrome
chrome.apply_all()
