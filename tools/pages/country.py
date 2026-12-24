"""Regional overview. Town and city detail pages keep their own IDs and pins."""
import json
from pathlib import Path
from urllib.parse import urlparse

ROOT = Path(__file__).parent / 'regions'

# Czech and English names, short map labels and badge anchors in the SVG viewBox.
REGIONS = {
    'CZ010': ('Praha', 'Prague', 'Praha', 357, 239),
    'CZ020': ('Středočeský kraj', 'Central Bohemia', 'Středočeský', 419, 275),
    'CZ031': ('Jihočeský kraj', 'South Bohemia', 'Jihočeský', 342, 437),
    'CZ032': ('Plzeňský kraj', 'Plzeň', 'Plzeňský', 178, 318),
    'CZ041': ('Karlovarský kraj', 'Karlovy Vary', 'Karlovarský', 104, 207),
    'CZ042': ('Ústecký kraj', 'Ústí nad Labem', 'Ústecký', 259, 126),
    'CZ051': ('Liberecký kraj', 'Liberec', 'Liberecký', 437, 85),
    'CZ052': ('Královéhradecký kraj', 'Hradec Králové', 'Královéhradecký', 557, 154),
    'CZ053': ('Pardubický kraj', 'Pardubice', 'Pardubický', 612, 267),
    'CZ063': ('Kraj Vysočina', 'Vysočina', 'Vysočina', 531, 370),
    'CZ064': ('Jihomoravský kraj', 'South Moravia', 'Jihomoravský', 663, 455),
    'CZ071': ('Olomoucký kraj', 'Olomouc', 'Olomoucký', 734, 313),
    'CZ072': ('Zlínský kraj', 'Zlín', 'Zlínský', 823, 422),
    'CZ080': ('Moravskoslezský kraj', 'Moravian-Silesian', 'Moravskoslezský', 872, 278),
}

TYPES = {
    'workshop': ('Dílna', 'Workshop'),
    'course': ('Kurzy a kroužky', 'Classes'),
    'service': ('Zakázková výroba', 'Staff-run service'),
}

SHORT = {
    'CZ010': 'PHA', 'CZ020': 'STČ', 'CZ031': 'JHČ', 'CZ032': 'PLK',
    'CZ041': 'KVK', 'CZ042': 'ULK', 'CZ051': 'LBK', 'CZ052': 'HKK',
    'CZ053': 'PAK', 'CZ063': 'VYS', 'CZ064': 'JHM', 'CZ071': 'OLK',
    'CZ072': 'ZLK', 'CZ080': 'MSK',
}

TEXT = {
    'cs': dict(title='Kde stavět v Česku | PROTO ROBOT',
               desc='Najděte dílnu, fablab nebo 3D tisk ve všech 14 krajích Česka. Vyberte si podle města, vybavení a podmínek vstupu.',
               h1b='v Česku', active='míst', checked='14 krajů',
               search_label='Město, název nebo vybavení', example='Např. Plzeň, laser, pájení',
               hmap='Kraje', mapnote='Čísla ukazují počet míst v každém kraji. Vyberte kraj na mapě nebo v nabídce.',
               region='Kraj', all_regions='Všechny kraje', own='Jen dílny pro vlastní práci',
               hlore='Před návštěvou', hint='U každého místa najdete podmínky vstupu. U zakázkové výroby pracuje se strojem obsluha. Před cestou si ověřte dostupnost a rezervaci na webu místa.',
               empty='Výběru neodpovídá žádné místo. Změňte kraj, vybavení nebo přístup.',
               boundary='Hranice krajů'),
    'en': dict(title='Where to build in Czechia | PROTO ROBOT',
               desc='Find makerspaces, fab labs and 3D printing services across all 14 Czech regions. Search by town, equipment and access.',
               h1b='in Czechia', active='places', checked='14 regions',
               search_label='Town, name or equipment', example='Try Plzeň, laser or soldering',
               hmap='Regions', mapnote='Numbers show matching places in each region. Choose a region on the map or from the menu.',
               region='Region', all_regions='All regions', own='Hands-on workshops only',
               hlore='Before you go', hint='Check the access notes for each space. At a staff-run service, the operator makes the part for you. Check availability and booking on the venue’s website before travelling.',
               empty='No matches. Try another region, equipment search or access option.',
               boundary='Region boundaries')
}


def source_link(link, lang):
    if isinstance(link, str):
        return urlparse(link).hostname, link
    return link[lang], link['url']


def overview(prague, brno):
    # Reuse the detailed listings, without assigning fictional street coordinates.
    places = []
    for code, city, rows in [('CZ010', 'Praha', prague), ('CZ064', 'Brno', brno)]:
        for place in rows:
            mode = {'Maker Institute': 'course', 'PrusaLab': 'service'}.get(place['name'], 'workshop')
            entry = dict(place, region=code, city=city, type=mode)
            if mode != 'workshop':
                for i, lang in enumerate(('cs', 'en')):
                    entry[lang] = dict(place[lang], kind=TYPES[mode][i])
            places.append(entry)
    other = json.loads((ROOT / 'places.json').read_text(encoding='utf-8'))
    for item in other:
        item.update(q=item['street'] + ', ' + item['city'] + ', Česko', lat=None, lon=None, mail='')
        for i, lang in enumerate(('cs', 'en')):
            item[lang].update(area=item['street'], kind=TYPES[item['type']][i], lore='',
                              src=[source_link(link, lang) for link in item['extra']])
        places.append(item)
    # Keep shared links valid when the source records are moved or reordered.
    seen = set()
    for place in places:
        uid = place['uid']
        if type(uid) is not int or uid <= 0 or uid in seen:
            raise ValueError(f"Invalid or duplicate workshop uid {uid} for {place['name']}")
        seen.add(uid)
        place['n'] = uid
    labels = {lang: dict(values, districts=[], timeline=[]) for lang, values in TEXT.items()}
    return dict(P=places, dir='dilny/cesko', geo=dict(national=True), **labels)


def city_pins(places, city):
    """Project new national entries onto a city map without changing existing IDs."""
    for place in places:
        if place['city'] == city and 'pin' in place:
            local = dict(place)
            del local['region']
            local.update(local.pop('pin'))
            yield local


def region_name(code, lang):
    return REGIONS[code][lang == 'en']


def filters(t, lang):
    options = ''.join(f'<option value="{code}">{region_name(code,lang)}</option>' for code in REGIONS)
    return f'''<div class="scope">
    <label class="query-label" for="region">{t['region']}</label>
    <div class="region-select"><select id="region" name="region"><option value="">{t['all_regions']}</option>{options}</select></div>
  </div>'''


def drawing(lang):
    # Draw Prague last so its button remains clickable inside Central Bohemia.
    paths = json.loads((ROOT / 'paths.json').read_text())
    svg, captions = [], []
    for code in sorted(REGIONS, key=lambda k: k == 'CZ010'):
        cs, en, label, x, y = REGIONS[code]
        name = region_name(code, lang)
        caption = label if lang == 'cs' else en
        tx, ty = (290, 245) if code == 'CZ010' else (x, y+50)
        if code == 'CZ020':
            tx = 391
        captions.append(f'''<text class="region-name" x="{tx}" y="{ty}" data-for="{code}" aria-hidden="true"><tspan>{caption}</tspan><tspan class="short">{SHORT[code]}</tspan></text>''')
        svg.append(f'''<g class="region" data-region="{code}" data-name="{name}" role="button" aria-label="{name}" aria-pressed="false" tabindex="0" aria-controls="cards">
  <title>{name}</title><path d="{paths[code]}" fill-rule="evenodd"/>
  <circle cx="{x}" cy="{y}" r="26"/>
  <text class="region-count" x="{x}" y="{y+9}"></text>
</g>''')
    return '\n'.join(svg + captions)
