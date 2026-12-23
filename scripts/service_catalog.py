"""Render service rows, conditions and calculator from the protected tariff templates."""
from html import escape, unescape
import json
import re
from eur_pricing import ROOT, PL_TOKEN, EN_TOKEN, render

ROUTES = {
    'pl': ('uslugi', 'uslugi/cennik'),
    'ru': ('ru/uslugi', 'ru/uslugi/cennik'),
    'en': ('en/services', 'en/pricing'),
}
COPY = {
    'pl': ('Usługi i ceny', 'Usługa', 'Cena', 'Szczegóły', 'Kalkulator kosztów serwisu',
           'od', 'Dodaj urządzenia i potrzebne usługi, aby obliczyć orientacyjny koszt serwisu.',
           'Wynik kalkulatora ma charakter orientacyjny. Ostateczny koszt uzgadniamy przed wykonaniem usługi.'),
    'ru': ('Услуги и цены', 'Услуга', 'Цена', 'Подробнее', 'Калькулятор стоимости ремонта',
           'от', 'Добавьте оборудование и необходимые услуги, чтобы рассчитать ориентировочную стоимость ремонта.',
           'Результат калькулятора носит ориентировочный характер. Окончательную стоимость согласовываем до выполнения услуги.'),
    'en': ('Services & Pricing', 'Service', 'Price', 'Learn more', 'Service Cost Calculator',
           'from', 'Add your equipment and required services to estimate the total service cost.',
           'The calculator provides an estimate. The final cost is agreed before the service is performed.'),
}
REPAIRS = [
    ('head-replacement', 2), ('head-renewal', 2), ('diode-labour', 1), ('diode-part', 1),
    ('vacuum', None), ('roller', None), ('roller-parts', None), ('calibration', 8), ('laser-repair', 8)
]


def plain(value):
    return unescape(re.sub('<[^>]+>', '', value)).strip()


def extract(tag, source):
    return re.findall(fr'<{tag}\b[^>]*>(.*?)</{tag}>', source, re.S)


def calculator_markup(lang, travel):
    """Reuse the localized billable-distance controls and protected tariff examples."""
    _, _, _, _, title, _, intro, note = COPY[lang]
    route = extract('p', travel)[0]
    distance = re.search(r'<label for="travel-km">.*?</p>', travel, re.S)[0]
    distance = distance.replace(' placeholder="100"', '')
    fallback = extract('noscript', travel)[0]
    return f"""<div class="container">
<div class="section-heading-small"><h2 class="title-2">{title}</h2><p class="section-description">{intro}</p></div>
<div class="price-calculator" data-service-order>
<div id="equipment-list"></div>
<div id="distance" hidden>
{distance}
<p class="price-note">{route}</p>
<p id="travel-error" class="price-calculator__error" role="alert"></p>
</div>
<noscript>{fallback}</noscript>
</div>
<p class="price-note order-note">{note}</p>
</div>"""


def catalogue(lang, template, rates, config):
    title, service, price, more, _, lower, _, _ = COPY[lang]
    token = EN_TOKEN if lang == 'en' else PL_TOKEN
    diagnostics, maintenance_name, description, travel_note = {
        'pl': ('Diagnostyka urządzeń', 'Konserwacja i profilaktyka urządzeń',
               'Diagnostyka urządzenia pozwala ustalić przyczynę usterki. W przypadku zlecenia naprawy w Laser Tech Service diagnostyka jest bezpłatna.',
               'Dojazd specjalisty jest płatny osobno.'),
        'ru': ('Диагностика оборудования', 'Техническое обслуживание и профилактика оборудования',
               'Диагностика оборудования позволяет определить причину неисправности. При заказе ремонта в Laser Tech Service диагностика проводится бесплатно.',
               'Выезд специалиста оплачивается отдельно.'),
        'en': ('Equipment diagnostics', 'Equipment maintenance and preventive servicing',
               'Equipment diagnostics helps identify the cause of a malfunction. Diagnostics is free of charge when you order a repair from Laser Tech Service.',
               'Specialist travel is charged separately.'),
    }[lang]
    currency = 'EUR' if lang == 'en' else 'PLN'
    listing, tariffs = extract('template', template)
    info, repairs, maintenance, travel, faq, _, cleaning = extract('section', tariffs)
    cards = re.findall(r'<article.*?</article>', info, re.S)[:2]
    diagnostic_price = plain(extract('p', cards[0])[1]).split('+')[0].strip()
    cards[0] = (f'<article class="contact-card price-card"><h3>{diagnostics}</h3>'
                f'<p class="price-amount">{diagnostic_price}</p><p>{description}</p></article>')
    items = extract('li', listing)
    links = [re.findall(r'href="([^"]+)"', item) for item in items]
    quote = extract('dd', repairs)[3]
    rows, offers = [], []

    def row(key, label, value, urls, category=''):
        name = (category+' — ' if category else '') + label
        match = token.search(value)
        kind = 'quote'
        attrs = ''
        offer = {'@type': 'Offer', 'itemOffered': {'@type': 'Service', 'name': name}}
        if len(urls) == 1:
            target = urls[0]
            if target.startswith('#'):
                target = '/' + ROUTES[lang][0] + '/' + target
            offer['url'] = 'https://lasertechservice.pl' + target
        if match:
            numbers = [x.replace(' ', '').replace('\xa0', '').replace(',', '' if currency == 'EUR' else '.')
                       for x in match.groups() if x]
            kind = 'km' if key == 'travel' else 'from' if value.startswith(lower+' ') else 'range' if len(numbers)>1 else 'fixed'
            attrs = f' data-min="{numbers[0]}" data-max="{numbers[-1]}"'
            spec = {'@type': 'UnitPriceSpecification' if kind == 'km' else 'PriceSpecification',
                    'priceCurrency': currency}
            spec['minPrice' if kind in ('from', 'range') else 'price'] = numbers[0]
            if kind == 'range':
                spec['maxPrice'] = numbers[1]
            if kind == 'km':
                spec['unitCode'] = 'KMT'
            offer['priceSpecification'] = spec
            if '+' in value:
                offer['description'] = value.split('+',1)[1].strip()
        offers.append(offer)
        detail = ' · '.join(f'<a href="{url}" aria-label="{escape(more+": "+name)}">{escape(more)}</a>' for url in urls)
        heading = (f'<small>{escape(category)}</small> ' if category else '') + escape(label)
        rows.append(f'<tr id="rate-{key}" data-kind="{kind}"{attrs}><th scope="row">{heading}</th>'
                    f'<td>{escape(value)}</td><td>{detail or "—"}</td></tr>')

    row('diagnostics', diagnostics, diagnostic_price, links[0])
    travel_name = 'On-site service travel' if lang == 'en' else plain(extract('h3', cards[1])[0])
    row('travel', travel_name, plain(extract('p', cards[1])[0]), [])
    notes = [f'<p>{extract("p",info)[0]}</p>']
    repair_types = iter(REPAIRS)
    for article in extract('article', repairs):
        category = plain(extract('h3', article)[0])
        for label, value in zip(extract('dt', article), extract('dd', article)):
            key, index = next(repair_types)
            urls = [] if index is None else links[index]
            if index == 8:
                urls = ['#laser-services']
            row(key, plain(label), plain(value), urls, category)
        if 'CO₂' in category:
            destinations = ' / '.join(
                f'<a href="{links[i][0]}">{escape(plain(items[i]))}</a>' for i in (8, 9)
            )
            article = re.sub(r'<h3>.*?</h3>', f'<h3 id="laser-services">{destinations}</h3>', article)
        notes.append(re.sub(r'<dl.*?</dl>', '', article, flags=re.S))
    maintenance_price = plain(extract('p', extract('article', maintenance)[0])[0])
    row('maintenance', maintenance_name, maintenance_price, links[13])
    row('deep-cleaning', plain(extract('h3',cleaning)[0]), plain(extract('dd',cleaning)[0]),
        [re.search('href="([^"]+)"', cleaning)[1]])
    specific_count = len(rows)
    # General starting rates are separate from the specific operations above.
    # Read the published service tariff, never a similarly priced repair row.
    for i, item in enumerate(items[1:], 1):
        name = plain(item).split(' — ')[0]
        value, key = quote, 'output'
        if links[i]:
            url = links[i][0]
            key = url.strip('/').split('/')[-1]
            landing = (ROOT / url.strip('/') / 'index.html').read_text()
            price_tag = re.search(r'<[^>]+class="service-price"[^>]*>(.*?)</', landing, re.S)
            assert price_tag, url
            value = plain(price_tag[1])
        row(key, name, value, links[i])
    assert len(rows) == 28
    notes.append('<p>'+extract('p',cleaning)[-1]+'</p>')
    notes.append(re.search(r'<p><a class="lts-inline-link".*?</p>', tariffs)[0])
    conditions = listing.split('</ul>')[1]
    if lang == 'en':
        conditions = conditions.format(calibration=render(rates[14],config),repair=render(rates[15],config)).replace('repair or maintenance', 'repair')
    scope = re.sub(r'<article.*?</article>', '', maintenance, flags=re.S)
    scope = re.sub(r'</?(?:div|article)\b[^>]*>', '', scope)
    scope = re.sub(r'<span class="section-eyebrow">.*?</span>', '', scope)
    scope = re.sub(r'<h2.*?</h2>', '', scope)
    notes.append('<h3>'+maintenance_name+'</h3>'+scope)
    for question, answer in zip(re.findall(r'<button[^>]*><span>(.*?)</span>',faq),extract('p',faq)[1:]):
        if answer.count(diagnostic_price) >= 2:
            answer = f'{description} {travel_note}'
        notes.append(f'<h3>{question}</h3><p>{answer}</p>')
    travel = calculator_markup(lang, travel)
    # Keep unit, limits and amounts on the visible rows; the calculator reads that same DOM.
    block = f"""<section class="section service-rates price-page" id="ceny"><div class="container">
<h2 class="title-1">{escape(title)}</h2>
<p>{extract('p',repairs)[0]}</p>
<table data-markdown="table" id="service-rates"><thead><tr><th scope="col">{service}</th><th scope="col">{price}</th><th scope="col">{more}</th></tr></thead>
<tbody>{chr(10).join(rows[:specific_count])}</tbody>
<tbody class="category-rates">{chr(10).join(rows[specific_count:])}</tbody></table>
{conditions}
<details class="rate-terms"><summary>{extract('h2',faq)[0]}</summary>{''.join(notes)}</details>
<div class="price-grid">{''.join(cards)}</div>
<div class="service-estimate">{travel}</div>
</div></section>"""
    return block, {'@type':'OfferCatalog','name':title,'itemListElement':offers}


def refresh(lang, template, rates, config, check):
    path = ROOT / ROUTES[lang][0] / 'index.html'
    source = path.read_text()
    block, offers = catalogue(lang, template, rates, config)
    def schema(match):
        data = json.loads(match[1])
        if data.get('@type') != 'Service':
            return match[0]
        data['hasOfferCatalog'] = offers
        return '<script type="application/ld+json">\n'+json.dumps(data,ensure_ascii=False,indent=2)+'\n</script>'
    result = re.sub(r'<script type="application/ld\+json">(.*?)</script>', schema, source, flags=re.S)
    result, count = re.subn(r'<!-- service-prices -->.*?<!-- /service-prices -->',
                            lambda _: '<!-- service-prices -->\n'+block+'\n<!-- /service-prices -->',result,flags=re.S)
    assert count == 1 and 'hasOfferCatalog' in result, path
    if check:
        assert result == source, path
    elif result != source:
        path.write_text(result)
