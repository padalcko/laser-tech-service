"""Pinned NBP conversion; PLN HTML remains authoritative. No network at build time."""
import json
import re
from decimal import Decimal, ROUND_CEILING
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PL_NUMBER = r'(?:\d{1,3}(?:[ \u00a0]\d{3})+|\d+)(?:,\d{1,2})?'
PL_TOKEN = re.compile(r'(' + PL_NUMBER + r')(?:[–−-](' + PL_NUMBER + r'))?\s*zł')
EN_NUMBER = r'(?:\d{1,3}(?:,\d{3})+|\d+)(?:\.\d{1,2})?'
EN_TOKEN = re.compile(r'\b(?:PLN|EUR)\s+(' + EN_NUMBER + r')(?:[–−-](' + EN_NUMBER + r'))?')

def config():
    c = json.loads((ROOT / 'scripts/eur-pricing.json').read_text())
    assert c['nbp']['table'] == 'A' and c['nbp']['code'] == 'EUR'
    assert Decimal(c['nbp']['rate']) > 0 and Decimal(c['markup']) == Decimal('0.20')
    return c

def convert(pln, c=None):
    c = c or config()
    return int((Decimal(pln) * (Decimal('1') + Decimal(c['markup'])) / Decimal(c['nbp']['rate'])).to_integral_value(rounding=ROUND_CEILING))

def source_amount(ref):
    matches = list(PL_TOKEN.finditer((ROOT / ref['file']).read_text()))
    value = matches[ref['token']].group(ref['endpoint'])
    assert value is not None, ref
    return Decimal(value.replace(' ', '').replace('\u00a0', '').replace(',', '.'))

def amount(ref, c=None):
    value = source_amount(ref)
    if ref.get('multiplier'):
        # The approved travel tariff is rounded first, then multiplied by distance.
        return convert(value, c) * int(ref['multiplier'])
    return convert(value, c)

def render(refs, c=None):
    return 'EUR ' + '–'.join(format(amount(ref, c), ',') for ref in refs)

def completed_repair_pages(commercial, legacy):
    """Recognize documented PLN repair costs and articles citing those repairs."""
    registry = json.loads((ROOT / 'scripts/site-locales.json').read_text())
    cases = {}
    articles = []
    for group in registry['pages']:
        route = group['routes'].get('en', {})
        if route.get('status') != 'published':
            continue
        url = route['url']
        path = url.lstrip('/') + 'index.html'
        if path in commercial or path in legacy:
            continue
        facts = group.get('case_facts', {})
        if group['type'] == 'article':
            articles.append(path)
        elif (group['type'] == 'case-study' and facts.get('status') == 'repair'
              and facts.get('price_basis') in ('actual', 'actual_invoice')
              and facts.get('completion_date') and facts.get('price_pln') is not None):
            source = (ROOT / path).read_text()
            amount = facts['price_pln']
            if f'data-case-cost="repair_cost" value="{amount}"' in source:
                cases[url] = amount
                yield path, amount, source
    for path in articles:
        source = (ROOT / path).read_text()
        if 'PLN' not in source:
            continue
        for url, amount in cases.items():
            if f'href="{url}"' in source and registry['base_url'] + url + '#article' in source:
                yield path, amount, source
                break


def bindings():
    data = json.loads((ROOT / 'scripts/en-price-bindings.json').read_text())
    pages = data['pages']
    for path, amount, source in completed_repair_pages(pages, data['historical_pages']):
        # Every currency mention must match the completed service, including metadata.
        remainder = re.sub(rf'\bPLN {amount:,}(?![\d,]|\.\d)|(?<![\w.,]){amount} PLN\b', '', source)
        assert remainder != source and not re.search(r'\b(?:PLN|EUR|zł)\b|€', remainder), path
        data['historical_pages'].append(path)
    catalogue = pages['en/services/index.html']
    tariff = data['tariff_template']['en/pricing/index.html']
    # Preserve the original bindings for category rates. Reuse the price-list
    # bindings in visible order: rows, category notes, terms, cards and travel.
    data['category_rates'] = catalogue
    rows = (1, 2, 3, 4, 5, 7, 8, 9, 10, 11, 12, 21)
    terms = (6, 19, 20)
    pages['en/services/index.html'] = ([tariff[i] for i in rows] +
        catalogue[1:] + [tariff[i] for i in terms] + tariff[1:3] + tariff[14:17])
    return data

def update(source, refs, c):
    matches = list(EN_TOKEN.finditer(source))
    assert len(matches) == len(refs), 'Price occurrence count changed: review the explicit source bindings'
    result = source
    for match, bound in reversed(list(zip(matches, refs))):
        result = result[:match.start()] + render(bound, c) + result[match.end():]
    return result
