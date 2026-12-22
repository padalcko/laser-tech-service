#!/usr/bin/env python3
"""Generate EN commercial prices from explicitly bound PLN HTML and a pinned NBP rate."""
import argparse
from decimal import Decimal
from service_catalog import ROUTES, refresh
import re
from eur_pricing import PL_TOKEN, ROOT, config, bindings, update, amount

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('--check', action='store_true')
args = parser.parse_args()
c = config()
data = bindings()
stale = []
# Repeated amounts in cards, explanatory text and FAQ follow their primary row.
path = ROOT / 'uslugi/cennik/index.html'
original = path.read_text()
prices = [m[0] for m in PL_TOKEN.finditer(original)]
for duplicate, primary in {1:0, 6:5, 14:2, 16:2, 17:0, 18:0, 19:5, 20:2}.items():
    prices[duplicate] = prices[primary]
example = Decimal(prices[2].split()[0].replace(',', '.')) * 100
prices[15] = format(example.normalize(), 'f').replace('.', ',') + ' zł'
values = iter(prices)
polish = PL_TOKEN.sub(lambda _: next(values), original)
if polish != original:
    stale.append(str(path))
    if not args.check:
        path.write_text(polish)
for relative, refs in {**data['pages'], **data['tariff_template']}.items():
    if relative == 'en/services/index.html':
        continue  # Render after updating the localized source templates.
    path = ROOT / relative
    source = path.read_text()
    updated = update(source, refs, c)
    if relative == 'en/pricing/index.html':
        tariff = amount(data['travel_tariff'], c)
        updated = re.sub(r'data-eur-km="\d+"', f'data-eur-km="{tariff}"', updated)
    assert update(updated, refs, c) == updated, relative
    if source != updated:
        stale.append(relative)
        if not args.check: path.write_text(updated)
# RU uses the same PLN amounts, with a second reference to deep cleaning.
for lang, (route, source) in ROUTES.items():
    path = ROOT / source / 'index.html'
    template = path.read_text()
    if lang == 'ru':
        values = iter(prices[:3] + prices[-1:] + prices[3:])
        localized = PL_TOKEN.sub(lambda _: next(values), template)
        assert next(values, None) is None
        if localized != template:
            stale.append(source)
            if not args.check:
                path.write_text(localized)
            template = localized
    refresh(lang, template, data['category_rates'], c, args.check)
    if lang == 'en':
        page = (ROOT / route / 'index.html').read_text()
        assert update(page, data['pages'][route+'/index.html'], c) == page
print(f'EN commercial prices: {sum(len(x) for x in data["pages"].values())} occurrences, {len(data["pages"])} pages; stale: {len(stale)}')
if args.check and stale: raise SystemExit(1)
