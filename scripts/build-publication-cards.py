#!/usr/bin/env python3
"""Normalize every public blog/case card; never rewrite article copy or metadata."""
import argparse
from datetime import date
from functools import lru_cache
import importlib.util
import json
import re
from html import escape
from public_site import BASE, ROOT, local_path, public_files, route
import site_locales

spec = importlib.util.spec_from_file_location('case_markup', ROOT / 'scripts/build-case-layout.py')
markup = importlib.util.module_from_spec(spec)
spec.loader.exec_module(markup)
spec = importlib.util.spec_from_file_location('case_catalog', ROOT / 'scripts/build-ai-catalog.py')
case_catalog = importlib.util.module_from_spec(spec)
spec.loader.exec_module(case_catalog)
TITLES = json.loads((ROOT / 'scripts/publication-card-titles.json').read_text())
CARD = re.compile(r'<article\b[^>]*class="[^"]*\b(?:blog-card|realizacja-card|service-case)\b[^\"]*"[^>]*>.*?</article>', re.S)
CSS = '<link rel="stylesheet" href="/css/publication-cards.css" />'
LABELS = {'pl': ('Przeczytaj artykuł', 'Zobacz realizację'), 'ru': ('Читать статью', 'Смотреть реализацию'), 'en': ('Read article', 'View case study')}
CATEGORY_RULES = (
    ('co2_laser', r'\bco\s*[₂2]\b|co\s*2\s*laser|лазер\s*co\s*2'),
    ('picosecond_laser', r'picosecond|pikosekund|пикосекунд'),
    ('nd_yag_laser', r'nd\s*:?\s*yag|ndyag|неодимов'),
    ('ipl_elight', r'\bipl\b|e\s*[-–]?\s*light|ipl-манипул'),
    ('rf_vacuum', r'\brf\b|radiofrequency|radio frequency|vacuum|вакуум'),
    ('hifu', r'\bhifu\b|high intensity focused ultrasound'),
    ('autoclave', r'autoclave|autoklaw|автоклав'),
    ('diode_laser', r'diode|diod|диод'),
)

def equipment_category(*values):
    text = ' '.join(str(value) for value in values if value).casefold().replace('co₂','co2')
    for category, pattern in CATEGORY_RULES:
        if re.search(pattern, text, re.I):
            return category
    return 'other_equipment'

def add(node, cls):
    if not node.has(cls):
        node.classes(*node.attrs.get('class', '').split(), cls)

def publication_date(value):
    if not isinstance(value, str):
        return None
    try:
        return date.fromisoformat(value.split('T', 1)[0])
    except ValueError:
        return None

def case_details(files):
    registry = site_locales.index(site_locales.load())
    paths = {route(path): path for path in files if path.suffix == '.html'}

    @lru_cache(maxsize=None)
    def read_case(url):
        path = paths.get(url)
        if path is None:
            return {}
        source = (ROOT / path).read_text()
        tree = case_catalog.ai.Parser(source).root
        tags = list(tree.all())
        meta = {n.attrs.get('name', n.attrs.get('property')): n.attrs.get('content')
                for n in tags if n.tag == 'meta'}
        page = {'canonical': BASE + url, 'meta': meta, 'tags': tags,
                'title': next((n.text() for n in tags if n.tag == 'h1'), ''),
                'schemas': [json.loads(body) for body in case_catalog.ai.SCHEMA_RE.findall(source)]}
        article = case_catalog.schema(page, {'Article', 'BlogPosting'})
        facts = case_catalog.catalog_case(page, article, {}) if any(n.tag == 'main' for n in tags) else {}
        facts['date'] = (publication_date(article.get('datePublished'))
                         or publication_date(meta.get('article:published_time')))
        return facts

    @lru_cache(maxsize=None)
    def details(url, lang):
        group = registry.get(url, ({}, None, None))[0]
        peers = site_locales.published(group) if group else {}
        own = read_case(url)
        localized = read_case(peers.get(lang, url))
        published = own.get('date')
        if published is None:
            peer_dates = {read_case(peer).get('date') for peer in peers.values()} - {None}
            if len(peer_dates) == 1:
                published = peer_dates.pop()
        equipment = localized.get('equipment')
        subject = equipment.get('name') if isinstance(equipment, dict) and equipment.get('@type') == 'Thing' else None
        badge = group.get('card_equipment')
        if isinstance(badge, dict):
            badge = badge.get(lang)
        model = (badge or localized.get('model') or localized.get('equipment_type') or subject)
        equipment_type = localized.get('equipment_type') or group.get('case_facts', {}).get('equipment_type')
        category = equipment_category(equipment_type, localized.get('model'), localized.get('title'), model)
        city = localized.get('city') or own.get('city')
        if not city:
            peer_cities = {read_case(peer).get('city') for peer in peers.values()} - {None}
            if len(peer_cities) == 1:
                city = peer_cities.pop()
        if isinstance(city, tuple):
            city = city[('pl', 'ru', 'en').index(lang)]
        return {'date': published, 'badges': [value for value in (model, city) if value], 'facts': group.get('case_facts', {}), 'city': city, 'equipment': model, 'equipment_type': equipment_type, 'equipment_category': category}
    return details

def insert_before(parent, sibling, node):
    node.move(parent)
    parent.children.remove(node)
    parent.children.insert(parent.children.index(sibling), node)

def case_card(card, heading, service, details, lang, href):
    f = details['facts']
    if not f:
        return False
    labels = {
        'pl': ('Data interwencji','Data publikacji','Czas realizacji','Szacowany czas','Gwarancja','Koszt prac','Szacowany koszt prac','Nie dotyczy','1 dzień','2,5 godz.','Cena nie obejmuje części zamiennych ani','dojazdu specjalisty','/uslugi/#ceny'),
        'ru': ('Дата выезда','Дата публикации','Время выполнения','Ориентировочное время','Гарантия','Стоимость работ','Расчётная стоимость работ','Не применяется','1 день','2,5 часа','В стоимость не включены запасные части и','выезд специалиста','/ru/uslugi/#ceny'),
        'en': ('Service date','Publication date','Service duration','Estimated duration','Warranty','Service cost','Estimated service cost','Not applicable','1 day','2.5 hours','The price does not include spare parts or','specialist travel costs','/en/services/#ceny')
    }[lang]
    types = {'pl': ('Serwis stacjonarny','Serwis mobilny','Serwis gwarancyjny','Serwis'), 'ru': ('Ремонт в сервисе','Выездной сервис','Гарантийное обслуживание','Сервис'), 'en': ('Workshop service','On-site service','Warranty service','Service')}[lang]
    statuses = {'pl': ('Naprawa zakończona','Przegląd zakończony','Odmowa naprawy','Naprawa w toku — oczekiwanie na części'), 'ru': ('Ремонт завершён','Обслуживание завершено','Отказ от ремонта','Ремонт продолжается — ожидание запчастей'), 'en': ('Repair completed','Maintenance completed','Repair declined','Repair in progress — awaiting spare parts')}[lang]
    countries = {'pl': {'PL':'Polska','CZ':'Czechy','DE':'Niemcy'}, 'ru': {'PL':'Польша','CZ':'Чехия','DE':'Германия'}, 'en': {'PL':'Poland','CZ':'Czechia','DE':'Germany'}}[lang]
    typ = types[('workshop','onsite','warranty','service').index(f['service_type'])]
    status = statuses[('repair','maintenance','declined','in_progress').index(f['status'])]
    months = max((m for m in (f.get('warranty_months'), f.get('warranty_parts_months')) if m is not None), default=None)
    warranty = labels[7]
    if f.get('warranty_status') == 'none':
        warranty = {'pl':'Brak gwarancji', 'ru':'Без гарантии', 'en':'No warranty'}[lang]
    if months is not None:
        few = months % 10 in (2, 3, 4) and months % 100 not in (12, 13, 14)
        unit = {
            'pl': 'miesiąc' if months == 1 else 'miesiące' if few else 'miesięcy',
            'ru': 'месяц' if months % 10 == 1 and months % 100 != 11 else 'месяца' if few else 'месяцев',
            'en': 'month' if months == 1 else 'months',
        }[lang]
        warranty = f'{months} {unit}'
    d = f.get('completion_date') or f.get('service_date'); published = details['date']
    iso = d or (published.isoformat() if published else '')
    display = '.'.join(reversed(iso.split('-'))) if iso else '—'
    date_html = f'<time datetime="{escape(iso)}">{escape(display)}</time>' if iso else display
    duration_display = f.get('duration_display')
    duration = duration_display.get(lang) if isinstance(duration_display, dict) else None
    duration = duration or (labels[9] if f.get('duration_minutes') == 150 else ({'pl':'3 godz.','ru':'3 часа','en':'3 hours'}[lang] if f.get('duration_minutes') == 180 else labels[8]))
    duration_label = f.get('duration_label')
    if isinstance(duration_label, dict): duration_label = duration_label.get(lang)
    duration_label = duration_label or (labels[2] if f['duration_basis']=='documented' else labels[3])
    included = f.get('parts_included') or f.get('travel_included')
    if f.get('price_pln') is not None:
        price = f"{f['price_pln']:,}".replace(',', ' ') + ' PLN*'
        display = f.get('price_display')
        if isinstance(display, dict):
            if display.get('pl', '').startswith('od '):
                price = {'pl':'od ', 'ru':'от ', 'en':'from '}[lang] + price
            elif (display.get('pl') == display.get('ru') == f"{f['price_pln']} PLN"
                  and display.get('en') == f"PLN {f['price_pln']:,}"):
                price = display[lang] + '*'
    else:
        price = {'pl':'Wycena indywidualna','ru':'Индивидуальный расчёт','en':'Individual estimate'}[lang]
    completion_labels = {'pl':'Data zakończenia','ru':'Дата завершения','en':'Completion date'}
    date_label = completion_labels[lang] if f.get('completion_date') else (labels[0] if f.get('service_date') else labels[1])
    values = [(date_label,date_html),(duration_label,escape(duration)),(labels[4],escape(warranty)),(labels[5] if f['price_basis'] in ('actual','actual_invoice') else labels[6],escape(price))]
    icons = ['<rect x="3" y="5" width="18" height="16" rx="2"/><path d="M7 3v4m10-4v4M3 10h18"/>','<circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/>','<path d="M12 3l8 3v6c0 5-8 9-8 9s-8-4-8-9V6zM8 12l3 3 5-6"/>','<path d="M3 3h8l10 10-8 8L3 11z"/><circle cx="7.5" cy="7.5" r="1"/>']
    facts = ''.join(f'<div><dt><svg viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="1.6">{icon}</svg>{escape(label)}</dt><dd>{value}</dd></div>' for (label,value),icon in zip(values,icons))
    image = next(iter(card.all(tag='img')), None)
    media = image.render() if image else ''
    if image:
        media = f'<a class="realizacja-card__image" href="{escape(href,quote=True)}">{media}</a>'
    summary = next(iter(card.all('lts-card__case-summary')),None)
    paragraphs = summary.children if summary else card.all(tag='p')
    description = ''.join(n.render() for n in paragraphs if isinstance(n,markup.Node) and n.tag=='p')
    if not description:
        description = ''.join(n.render() for n in card.all('lts-card__description'))
    equipment = ' '.join(v for v in (f.get('brand'),f.get('model')) if v) or details.get('equipment') or {'pl':'Urządzenie kosmetologiczne','ru':'Косметологическое оборудование','en':'Aesthetic equipment'}[lang]
    city = f.get('service_city') or details.get('city') or ''
    identity = ' · '.join(v for v in (equipment, ', '.join(v for v in (city,countries.get(f['country_code'],'')) if v)) if v)
    heading.tag = 'h3'; heading.dirty = True; heading.end = '</h3>'
    card.set('data-equipment', str(details.get('equipment_type') or details.get('equipment') or ''))
    card.set('data-equipment-category', details.get('equipment_category') or equipment_category(details.get('equipment_type'), equipment, heading.text()))
    card.set('data-city', str(city))
    card.classes('service-case' if service else 'realizacja-card','lts-card','lts-card--case','lts-case-card')
    waiting = f.get('parts_waiting_display')
    waiting_note = f'<small class="lts-case-note">{escape(waiting[lang])}</small>' if isinstance(waiting, dict) and waiting.get(lang) else ''
    if included or ('travel_included' in f and f['travel_included'] is None):
        note = {'pl': 'Koszt dotyczy tej konkretnej naprawy.', 'ru': 'Стоимость указана для этого ремонта.', 'en': 'The cost applies to this repair only.'}[lang]
        price_note = f'<small class="lts-case-note">* {note}</small>'
    else:
        price_note = f'<small class="lts-case-note">* {escape(labels[10])} <a href="{labels[12]}">{escape(labels[11])}</a>.</small>'
    card.children = [f'<figure class="lts-case-media">{media}<div class="lts-case-badges"><span>{escape(typ)}</span><span data-status="{f["status"]}">{escape(status)}</span></div></figure>',f'<div class="lts-case-identity">{escape(identity)}</div>',heading.render(),f'<div class="lts-case-description lts-card__description">{description}</div>',f'<dl class="lts-case-facts">{facts}</dl>',f'<a class="lts-card__cta realizacja-card__link" href="{escape(href,quote=True)}">{LABELS[lang][1]} <span aria-hidden="true">→</span></a>',price_note if not waiting_note else f'<div>{waiting_note}{price_note}</div>']
    return True

def transform(source, page_route, details_for, missing_dates):
    lang = re.search(r'<html\b[^>]*lang="([^"]+)"', source)[1]
    def card(match):
        tree = markup.Tree(match[0]); c = tree.root.all(tag='article')[0]
        blog, service = c.has('blog-card'), c.has('service-case')
        # Image/caption-only equipment panels are not publication cards.
        if not any(n.tag in ('h2', 'h3') for n in c.all()): return match[0]
        add(c, 'lts-card')
        if service: add(c, 'lts-card--service')
        heading = next(n for n in c.all() if n.tag in ('h2', 'h3'))
        add(heading, 'lts-card__title')
        if not blog and not service:
            for extra in list(c.all()):
                if extra.has('realizacja-card__tags') or extra.has('realizacja-card__services'):
                    extra.parent.children.remove(extra)
        links = c.all(tag='a'); cta = next((n for n in links if n.has('lts-card__cta')), links[-1])
        add(cta, 'lts-card__cta')
        href = cta.attrs['href']
        if not blog:
            url = local_path(href, page_route)
            if url:
                url = url.removesuffix('/index.html').rstrip('/') + '/'
                details = details_for(url, lang)
                if not details['date']:
                    missing_dates.add(url)
                if title := TITLES.get(href):
                    target = heading.all(tag='a')[0] if heading.all(tag='a') else heading
                    target.children = [escape(title)]
                if case_card(c, heading, service, details, lang, href):
                    return tree.root.render()
        title = TITLES.get(href)
        if title and (not service or len(title) < len(heading.text().strip())):
            target = heading.all(tag='a')[0] if heading.all(tag='a') else heading
            target.children = [escape(title)]
        if not re.search(r'[^\W\d_]', cta.text(), re.UNICODE):
            cta.children = [LABELS[lang][0 if blog else 1] + ' <span aria-hidden="true">→</span>']
        for n in c.all():
            if n.has('blog-card__content') or n.has('realizacja-card__content'): add(n, 'lts-card__body')
            if n.has('blog-card__description') or n.has('realizacja-card__text') or n.has('realizacja-card__description'): add(n, 'lts-card__description')
        return tree.root.render()
    updated = CARD.sub(card, source)
    if updated != source:
        updated = re.sub(r'[ \t]+(?=\n)', '', updated)
    if 'lts-card__title' in updated and CSS not in updated:
        updated = updated.replace('</head>', '  ' + CSS + '\n</head>', 1)
    if 'lts-card__title' not in updated:
        updated = updated.replace('  ' + CSS + '\n', '')
    return updated

def run():
    parser = argparse.ArgumentParser(); parser.add_argument('--check', action='store_true'); args = parser.parse_args()
    changed=[]; count=0
    files = public_files()
    details_for = case_details(files)
    missing_dates = set()
    for rel in files:
        if rel.suffix != '.html': continue
        path=ROOT/rel; source=path.read_text()
        if not CARD.search(source): continue
        updated=transform(source, route(rel), details_for, missing_dates)
        count += updated.count('lts-card__title')
        if updated != source:
            changed.append(str(rel))
            if not args.check: path.write_text(updated)
    print(f'{count} publication cards; {len(changed)} '+('stale pages' if args.check else 'pages updated'))
    if missing_dates:
        print('Case card dates unavailable: ' + ', '.join(sorted(missing_dates)))
    if args.check and changed: raise SystemExit(1)

if __name__ == '__main__': run()
