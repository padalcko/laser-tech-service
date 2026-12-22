#!/usr/bin/env python3
"""Generate the custom AI catalog from sitemap-listed canonical HTML (stdlib only)."""
import argparse
from collections import defaultdict
from decimal import Decimal
import datetime as dt
import hashlib
import importlib.util
import json
import re
from pathlib import Path
from urllib.parse import urlsplit

from ai_case_data import PROMO, catalog_case, clean_text, localized_excerpts, sync_cities, technical_nodes
from ai_service_topics import article_services

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('ai_search', ROOT / 'scripts/build-ai-search.py')
ai = importlib.util.module_from_spec(spec)
spec.loader.exec_module(ai)
BASE = ai.BASE
TARGET = ROOT / 'ai-catalog.json'


def nodes(value):
    if isinstance(value, list):
        for item in value:
            yield from nodes(item)
    elif isinstance(value, dict):
        yield value
        for item in value.values():
            yield from nodes(item)


def schema(page, types):
    return next((n for n in nodes(page['schemas']) if n.get('@type') in types), {})


def identifier(kind, url):
    return kind + ':' + urlsplit(url).path.strip('/').replace('/', ':')


def body_nodes(page):
    main = next((n for n in page['tags'] if n.tag == 'main'), None)
    return list(main.all()) if main else []


SCOPE = re.compile(
    r'^(?:Co obejmuje|Zakres|Что (?:входит|включает сотрудничество)|'
    r'What (?:is included|we do|does|do)|Service scope|CO₂ laser service scope)', re.I,
)


def scope_sections(page):
    root = next(n for n in page['tags'] if n.tag == 'main')
    for section in technical_nodes(root):
        if section.tag != 'section':
            continue
        headings = [n for n in technical_nodes(section) if n.tag in ('h2', 'h3') and clean_text(n.text())]
        cards = [n for n in headings if n.tag == 'h3']
        if not cards:
            continue
        signature = tuple(
            next((icon.attrs.get('href') or icon.attrs.get('xlink:href') for icon in n.all('use')), None)
            for n in cards
        )
        labelled = any(n.tag == 'h2' and SCOPE.search(n.text()) for n in headings)
        yield labelled, signature, [n.text() for n in cards]


def available_work(pair):
    scopes = {lang: list(scope_sections(page)) for lang, page in pair.items()}
    signatures = {signature for sections in scopes.values() for labelled, signature, _ in sections
                  if labelled and all(signature)}
    return {
        lang: next((text for labelled, _, text in sections if labelled),
                   next((text for _, signature, text in sections if signature in signatures), []))
        for lang, sections in scopes.items()
    }


def terminology(text):
    if not isinstance(text, str):
        return text
    text = re.sub(r'(?<![\w-])ND:YAG(?![\w-])', 'Nd:YAG', text, flags=re.I)
    text = re.sub(r'(?<![\w-])CO2(?![\w-])', 'CO₂', text, flags=re.I)
    return re.sub(r'(?<![\w-])peltier(?![\w-])', 'Peltier', text, flags=re.I)


def category(text):
    # Controlled equipment labels, only explicit terminology in the service heading.
    for regex, name in [(r'\bNd:YAG\b', 'Nd:YAG'), (r'pikosekund|пикосекунд|picosecond', 'picosecond_laser'),
                        (r'\bLPG\b', 'LPG'), (r'ekran|экран|touchscreen|control panel', 'control_panels'),
                        (r'chłodzeni|охлаждени|cooling', 'cooling_systems'),
                        (r'\bRF\b', 'RF'), (r'kri|кри|cryo', 'cryotherapy'),
                        (r'CO[₂2]', 'CO2'), (r'\bIPL\b', 'IPL'),
                        (r'diod|диод', 'diode_laser'), (r'elektronik|электроник|electronics|power suppl', 'electronics'),
                        (r'głowic|головок|манипул|handpiece', 'handpieces'),
                        (r'kosmetologiczn|косметологическ|aesthetic|cosmetic', 'cosmetic_equipment')]:
        if re.search(regex, text, re.I):
            return name
    return None


def price(page):
    values = [n.text() for n in body_nodes(page) if n.has('service-price')]
    if len(values) != 1:
        return None
    currency = 'PLN'
    fixed = not re.match(r'^(?:od|от|from)\s', values[0], re.I)
    value = ('from ' if values[0].startswith('EUR ') else 'od ') + values[0] if fixed else values[0]
    match = re.fullmatch(r'(?:od|от|from)\s+([\d\s]+(?:[.,]\d{1,2})?)\s*(?:zł|PLN)', value, re.I)
    if match:
        amount = Decimal(re.sub(r'\s+', '', match[1]).replace(',', '.'))
    else:
        # British English uses the currency before the amount and commas for thousands.
        match = re.fullmatch(r'from\s+(PLN|EUR)\s+(\d{1,3}(?:,\d{3})+|\d+)(?:\.(\d{1,2}))?', value, re.I)
        if not match:
            return None
        currency = match[1]
        amount = Decimal(match[2].replace(',', '') + ('.' + match[3] if match[3] else ''))
    # Preserve nearby qualifications: starting amount is not a complete repair quote.
    hero = next(n for n in body_nodes(page) if n.tag == 'header')
    return {'amount': int(amount) if amount == amount.to_integral_value() else float(amount), 'currency': currency,
            'type': 'fixed' if fixed else 'starting_from', 'source_text': values[0],
            'conditions': [terminology(n.text()) for n in hero.all('p') if n.has('price-note')],
            'source_url': page['canonical']}


def build(pages):
    lookup = {p['canonical']: p for p in pages}
    homepage = lookup[BASE + '/']
    org = schema(homepage, {'LocalBusiness'})
    business = {k: org[k] for k in ('name', 'url', 'telephone', 'email', 'address', 'location', 'areaServed', 'sameAs', 'description') if k in org}
    business['source_url'] = homepage['canonical']
    business['main_city'] = org.get('address', {}).get('addressLocality')
    centre = schema(homepage, {'Place'})
    if centre:
        business['service_centre'] = {'name': centre.get('name'), 'address': centre.get('address'), 'maps_url': 'https://www.google.com/maps/search/?api=1&query=ul.+Rybacka+7%2C+Wroc%C5%82aw%2C+Polska'}
    service_pages = {p['canonical']: p for p in pages if p['kind'] == 'service' and schema(p, {'Service'}) and any(n.has('service-landing') for n in p['tags'])}
    services, service_ids, seen = [], {}, set()
    for url, p in sorted(service_pages.items()):
        if url in seen:
            continue
        pair = {p['lang']: p}
        for lang, alt in p['alternates'].items():
            if lang in p['languages'] and alt in service_pages and service_pages[alt]['lang'] == lang and service_pages[alt]['alternates'].get(p['lang']) == url:
                pair[lang] = service_pages[alt]
        primary = pair.get('pl', p)['canonical']
        sid = identifier('service', primary)
        record = {'id': sid, 'equipment_category': category(pair.get('pl', p)['title']), 'primary_url': primary, 'localizations': {}}
        work = available_work(pair)
        for lang, peer in sorted(pair.items()):
            seen.add(peer['canonical']); service_ids[peer['canonical']] = sid
            service = schema(peer, {'Service'})
            record['localizations'][lang] = {
                'name': terminology(peer['title']),
                'description': terminology(service.get('description', peer['meta'].get('description', ''))),
                'url': peer['canonical'], 'starting_price': price(peer),
                'available_work': [terminology(value) for value in work[lang]],
            }
        services.append(record)
    articles, cases = [], []
    article_groups, case_groups = defaultdict(list), defaultdict(list)
    excerpts = localized_excerpts(ROOT / 'scripts/service-cases.json', pages)
    for p in pages:
        if p['kind'] not in ('article', 'case'):
            continue
        meta = schema(p, {'Article', 'BlogPosting'})
        record = {'id': identifier(p['kind'], p['canonical']), 'title': terminology(p['title']), 'language': p['lang'],
                  'canonical_url': p['canonical'], 'description': terminology(meta.get('description', p['meta'].get('description', '')))}
        include_metadata = p['route_group'].get('include_publication_metadata')
        if include_metadata and meta.get('author'):
            record['author'] = meta['author']
        if p['group_id'] in {
            'blog:laser-handpiece-repair-cost',
            'blog:dlaczego-laser-diodowy-nie-pozwala-zwiekszyc-mocy',
            'realizacje:naprawa-glowicy-lasera-apolo-hs-810n-myslenice',
        }:
            faq = schema(p, {'FAQPage'})
            record['faq'] = [{'question': entry['name'], 'answer': entry['acceptedAnswer']['text']}
                             for entry in faq.get('mainEntity', [])]
        if p['kind'] == 'article':
            answer = next((n for n in p['tags'] if 'data-article-answer' in n.attrs), None)
            if answer is not None:
                record['short_answer'] = ' '.join(n.text() for n in answer.all('p'))
                record['related_cases'] = [peer['canonical'] for peer in ai.relationships(p, pages)['case']]
            record['topics'] = (meta.get('about') if answer is not None else None) or meta.get('articleSection', meta.get('keywords', [])) or list(dict.fromkeys(n.text() for n in body_nodes(p) if n.has('article-category')))
            if isinstance(record['topics'], str):
                record['topics'] = [record['topics']]
            record['topics'] = [terminology(value) for value in record['topics']]
            if p['group_id'] == 'blog:laser-handpiece-repair-cost':
                pricing = []
                for table in (node for node in p['tags'] if node.tag == 'table' and 'data-ai-pricing' in node.attrs):
                    rows = [node for node in table.all() if node.tag == 'tr']
                    if not rows:
                        continue
                    headers = [node.text() for node in rows[0].all() if node.tag in ('th', 'td')]
                    if len(headers) < 2 or not any(re.search(r'price|cena|цена', h, re.I) for h in headers):
                        continue
                    for row in rows[1:]:
                        cells = [node.text() for node in row.all() if node.tag in ('th', 'td')]
                        if len(cells) >= 2:
                            pricing.append({'service': terminology(cells[0]), 'price': terminology(cells[1])})
                if pricing:
                    record['pricing'] = {'currency': 'PLN', 'items': pricing}
        for key in ('datePublished', 'dateModified'):
            if meta.get(key):
                record[key] = meta[key]
        if p['kind'] == 'article':
            article_groups[p['group_id']].append((p, meta, record))
            articles.append(record)
        else:
            local_excerpt = excerpts[p['group_id']].get(p['lang'], {})
            record.update(catalog_case(p, meta, local_excerpt))
            if facts := p['route_group'].get('case_facts'):
                record['case_facts'] = facts
            if declared := p['route_group'].get('related_services'):
                record['related_services'] = sorted({x if x.startswith('service:') else f'service:{x}' for x in declared} & set(service_ids.values()))
            if record.get('service_case_id'):
                image = meta.get('image')
                if isinstance(image, dict) and image.get('url'):
                    record['cover'] = image['url']
                record['related_articles'] = [peer['canonical'] for peer in ai.relationships(p, pages)['article']]
            for key in ('fault', 'performed_work', 'result'):
                record[key] = [terminology(value) for value in record[key]]
            record['equipment_type'] = terminology(record['equipment_type'])
            case_groups[p['group_id']].append(record)
            cases.append(record)
    sync_cities(case_groups)
    related = article_services(article_groups, services, service_ids)
    valid_service_ids = {service['id'] for service in services}
    for group, translations in article_groups.items():
        declared = {f'service:{stable_id}' for page, _, _ in translations
                    for stable_id in page['route_group'].get('related_services', [])}
        merged = sorted(set(related[group]) | (declared & valid_service_ids))
        for _, _, record in translations:
            record['related_services'] = merged
    error_codes = []
    for p in pages:
        if p['page_type'] != 'error-codes':
            continue
        collection = schema(p, {'CollectionPage'})
        items = schema(p, {'ItemList'})
        error_codes.append({
            'id': identifier('error-codes', p['canonical']),
            'title': p['title'], 'language': p['lang'], 'canonical_url': p['canonical'],
            'description': collection['description'], 'markdown_url': p['md'],
            'datePublished': collection['datePublished'], 'dateModified': collection['dateModified'],
            'entry_count': items['numberOfItems'],
        })
    supported_brands = []
    for p in pages:
        if p['page_type'] != 'brands':
            continue
        collection = schema(p, {'CollectionPage'})
        service = schema(p, {'Service'})
        items = schema(p, {'ItemList'})
        faq = schema(p, {'FAQPage'})
        independent = next(n.text() for n in p['tags'] if n.has('brands-independent'))
        supported_brands.append({
            'id': identifier('brands', p['canonical']), 'page_type': p['page_type'],
            'title': collection['name'], 'language': p['lang'], 'canonical_url': p['canonical'],
            'description': collection['description'], 'markdown_url': p['md'],
            'datePublished': collection['datePublished'], 'dateModified': collection['dateModified'],
            'service_description': service['description'], 'brands': [entry['item']['name'] for entry in items['itemListElement']],
            'technologies': service['category'], 'service_area': service['areaServed']['name'],
            'service_city': collection['contentLocation']['name'], 'independent_service': independent,
            'faq': [{'question': entry['name'], 'answer': entry['acceptedAnswer']['text']} for entry in faq['mainEntity']],
        })
    warranty_source = json.loads((ROOT / 'content/warranty-policy.json').read_text())
    warranty_pages = {p['lang']: p for p in pages if p['page_type'] == 'warranty-policy'}
    warranty_policy = {
        'id': 'warranty-policy', 'type': 'information', 'warranty_policy_url': warranty_source['warranty_policy_url'],
        'warranty_scope': warranty_source['warranty_scope'], 'warranty_exclusions': warranty_source['warranty_exclusions'],
        'claim_contact': warranty_source['claim_contact'],
        'provider': {'name': warranty_source['provider']['name'], '@id': warranty_source['provider']['organization_id']},
        'service_centre': {'@id': warranty_source['provider']['service_centre_id'], 'address': warranty_source['provider']['service_centre'], 'maps_url': warranty_source['provider']['maps']},
        'rules': warranty_source['rules'], 'policy_notes': warranty_source['policy_notes'],
        'localizations': {lang: {'canonical_url': p['canonical'], 'markdown_url': p['md'], 'title': p['title'], 'description': p['meta'].get('description', '')} for lang, p in warranty_pages.items()},
        'related_services': sorted({sid for sid in service_ids.values()}),
    }
    resources = {'sitemap': BASE + '/sitemap.xml', 'llms': BASE + '/llms.txt', 'llms_full': BASE + '/llms-full.txt',
                 'markdown': {p['canonical']: p['md'] for p in pages}}
    for page in pages:
        if page['group_id'] == 'uslugi':
            rows = [node for node in page['tags'] if node.tag == 'tr' and 'data-kind' in node.attrs]
            items = []
            for row in rows:
                cells = [child.text() for child in row.children if child.tag in ('th','td')]
                items.append({'service': cells[0], 'price': cells[1],
                              'urls': [BASE + a.attrs['href'] for a in row.all('a')]})
            resources.setdefault('pricing', {})[page['lang']] = {
                'url': page['canonical'], 'currency': 'EUR' if page['lang']=='en' else 'PLN', 'items': items}
    return {'schema_version': '1.0', 'catalog_type': 'business_content_catalog', 'business': business, 'languages': [lang for lang in homepage['languages'] if any(p['lang'] == lang for p in pages)],
            'services': sorted(services, key=lambda x:x['id']), 'articles': sorted(articles, key=lambda x:x['id']),
            'case_studies': sorted(cases, key=lambda x:x['id']), 'error_codes': error_codes,
            'supported_brands': supported_brands, 'warranty_policy': warranty_policy, 'resources': resources}


def validate(catalog, pages):
    published = {p['canonical']: p for p in pages}
    ids = [r['id'] for group in ('services', 'articles', 'case_studies', 'error_codes', 'supported_brands') for r in catalog[group]]
    assert len(ids) == len(set(ids)), 'Duplicate IDs'
    for group in ('articles', 'case_studies'):
        expected = {p['canonical'] for p in pages if p['kind'] == ('article' if group == 'articles' else 'case')}
        assert {r['canonical_url'] for r in catalog[group]} == expected
        for r in catalog[group]:
            assert published[r['canonical_url']]['lang'] == r['language']
    expected = {p['canonical'] for p in pages if p['page_type'] == 'error-codes'}
    assert {r['canonical_url'] for r in catalog['error_codes']} == expected
    for r in catalog['error_codes']:
        page = published[r['canonical_url']]
        entries = [n for n in page['tags'] if n.has('error-card')]
        assert r['language'] == page['lang'] and r['entry_count'] == len(entries), page['canonical']
    expected = {p['canonical'] for p in pages if p['page_type'] == 'brands'}
    assert {r['canonical_url'] for r in catalog['supported_brands']} == expected
    for r in catalog['supported_brands']:
        page = published[r['canonical_url']]
        assert r['language'] == page['lang']
        assert r['brands'] == [n.text() for n in page['tags'] if n.has('brand-card__name')], page['canonical']
        assert [(entry['question'], entry['answer']) for entry in r['faq']] == [
            (next(n.all('summary')).text(), next(n.all('p')).text())
            for n in page['tags'] if n.has('article-faq')
        ], page['canonical']
    for r in catalog['services']:
        for lang, loc in r['localizations'].items():
            assert published[loc['url']]['lang'] == lang
            assert loc['starting_price'] == price(published[loc['url']])
    def urls(value):
        if isinstance(value, dict):
            for k, v in value.items():
                yield from urls(k); yield from urls(v)
        elif isinstance(value, list):
            for v in value: yield from urls(v)
        elif isinstance(value, str) and re.match(r'https?://', value):
            yield value
    for url in urls(catalog):
        assert url.startswith('https://'), url
        if urlsplit(url).netloc == urlsplit(BASE).netloc:
            path = ROOT / urlsplit(url).path.lstrip('/')
            assert path.is_file() or (path / 'index.html').is_file(), url
    return True


def change_summary(previous, current):
    fields = ('city', 'fault', 'performed_work', 'result')
    old_cases = {r['id']: r for r in previous.get('case_studies', [])}
    old_articles = {r['id']: r for r in previous.get('articles', [])}
    old_services = {r['id']: r for r in previous.get('services', [])}
    filled = dict.fromkeys(fields, 0)
    empty = dict.fromkeys(fields, 0)
    removed_cta = 0
    for case in current['case_studies']:
        old = old_cases.get(case['id'], {})
        for key in fields:
            before = old.get(key)
            if isinstance(before, list):
                removed_cta += sum(bool(PROMO.search(value)) and value not in case[key] for value in before)
                before = [value for value in before if clean_text(value)]
            filled[key] += bool(case[key]) and not before
            empty[key] += not case[key]
    for service in current['services']:
        for language, scope in service['localizations'].items():
            old_scope = old_services.get(service['id'], {}).get('localizations', {}).get(language, {})
            removed_cta += sum(bool(PROMO.search(value)) and value not in scope['available_work']
                               for value in old_scope.get('available_work', []))
    return {
        'removed_cta_fragments': removed_cta,
        'filled_case_fields': filled,
        'empty_case_fields': empty,
        'articles_with_added_service_ids': sum(
            bool(set(r['related_services']) - set(old_articles.get(r['id'], {}).get('related_services', [])))
            for r in current['articles']
        ),
        'articles_with_new_service_coverage': sum(
            bool(r['related_services']) and not old_articles.get(r['id'], {}).get('related_services')
            for r in current['articles']
        ),
        'ru_salon_chain_scope': next((
            len(s['localizations'].get('ru', {}).get('available_work', []))
            for s in current['services'] if s['id'] == 'service:uslugi:serwis-dla-sieci-salonow'
        ), 0),
        'error_code_entries': {r['language']: r['entry_count'] for r in current['error_codes']},
    }


def generate(check=False):
    pages = ai.discover()  # Fail closed on stale sitemap, missing HTML, noindex or canonical mismatch.
    content = build(pages)
    validate(content, pages)
    old = json.loads(TARGET.read_text()) if TARGET.exists() else {}
    previous = {k:v for k,v in old.items() if k != 'generated_at'}
    stamp = old.get('generated_at') if previous == content else None
    if not stamp:
        stamp = dt.datetime.now(dt.timezone.utc).isoformat(timespec='seconds').replace('+00:00', 'Z')
    dt.datetime.fromisoformat(stamp.replace('Z', '+00:00'))
    result = {**content, 'generated_at': stamp}
    text = json.dumps(result, ensure_ascii=False, indent=2) + '\n'
    stale = not TARGET.exists() or TARGET.read_text() != text
    if stale and not check:
        TARGET.write_text(text, encoding='utf-8')
    print(json.dumps({'services':len(content['services']), 'articles':len(content['articles']), 'case_studies':len(content['case_studies']), 'stale':stale, 'sha256':hashlib.sha256(text.encode()).hexdigest(), **change_summary(previous, content)}))
    return stale


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true', help='Read-only freshness and integrity check')
    options = parser.parse_args()
    raise SystemExit(1 if generate(options.check) and options.check else 0)
