#!/usr/bin/env python3
"""Publish the static PL/RU/EN error-code directory from its shared content."""
from collections import Counter
from html import escape
import json
import re
from xml.etree import ElementTree as ET

import site_locales as locales

ROOT = locales.ROOT
BASE = 'https://lasertechservice.pl'
SOCIAL_LOCALES = {'pl': 'pl_PL', 'ru': 'ru_RU', 'en': 'en_GB'}
FIELDS = ('manufacturer', 'model', 'technology', 'category', 'sourceType')
DETAILS = ('possibleCauses', 'operatorAction', 'serviceAction', 'safetyNotice')
GLOBE = ('<svg class="service-link-icon" width="22" height="22" aria-hidden="true" focusable="false">'
         '<use href="/img/icons/service-diagnostics.svg#globe"></use></svg>')


def read(name):
    return json.loads((ROOT / 'content' / f'{name}.json').read_text())


def write(path, content):
    path.parent.mkdir(parents=True, exist_ok=True)
    if not path.exists() or path.read_text() != content:
        path.write_text(content)


def resource_list(links):
    items = [
        f'<li><a class="lts-resource-link" href="{escape(url)}">{GLOBE}'
        f'<span class="lts-resource-link__text">{escape(label)}</span></a></li>'
        for url, label in links
    ]
    return '<ul class="lts-resource-list" role="list">\n' + '\n'.join(items) + '\n</ul>'


def reference(source, section=None):
    revision = f', Rev. {source["sourceRevision"]}' if source.get('sourceRevision') else ''
    return f'{source["title"]} ({source["sourceId"]}{revision}), {section or source["sourceSection"]}'


def entry_heading(record, lang):
    identifier = record.get('code') or record.get('originalMessage') or record['searchMessage']
    return f'{identifier} — {record["localized"][lang]["title"]}'


def equipment_name(record):
    return ' '.join(record[key] for key in ('manufacturer', 'model') if record.get(key))


def render_entry(record, lang, copy, data):
    text = record['localized'][lang]
    details = data['diagnostics'][record['category']][lang] | text
    attrs = ' '.join(f'data-{key.lower()}="{escape(record.get(key, ""))}"' for key in FIELDS)
    attrs += f' data-codes="{escape(" ".join([record.get("code", ""), *record.get("aliases", [])]).strip())}"'
    equipment = equipment_name(record)
    category = copy[record['category']]
    source_label = copy[record['sourceType'] + 'Type']
    tags = ' · '.join(filter(None, (equipment, copy.get(record.get('technology')), category, source_label)))
    heading = escape(entry_heading(record, lang))
    original = record.get('originalMessage')
    parts = [
        f'<article class="error-card" id="{record["id"]}" {attrs}>',
        f'<h3>{heading}</h3>',
        f'<p class="error-card__meta">{escape(tags)}</p>',
        f'<p>{escape(original)}</p>' if original and record.get('code') else '',
        '<details class="article-faq error-card__details">',
        f'<summary>{escape(copy["details"])}</summary>',
        f'<p>{escape(text["meaning"])}</p>' if text['meaning'] != text['title'] else '',
    ]
    fallback = {'operatorAction': 'operatorDefault', 'serviceAction': 'serviceDefault', 'safetyNotice': 'safetyDefault'}
    for key in DETAILS:
        value = details.get(key) or copy.get(fallback.get(key))
        if value:
            parts.append(f'<p><strong>{escape(copy[key])}</strong> {escape(value)}</p>')
    refs = [
        (data['sources'][key]['sourceUrl'],
         reference(data['sources'][key], record['sourceSection'] if index == 0 else None))
        for index, key in enumerate(record.get('sources', []))
    ]
    if 'relatedCaseUrl' in record:
        refs.append((record['relatedCaseUrl'][lang], copy['caseLink']))
    if refs:
        parts.append(resource_list(refs))
    parts.extend(['</details>', '</article>'])
    return '\n'.join(filter(None, parts))


def filter_controls(copy, records):
    selects = []
    for key in FIELDS:
        values = {r[key] for r in records if key in r}
        if key in ('technology', 'category'):
            choices = {value: copy[value] for value in values}
        elif key == 'sourceType':
            choices = {value: copy[value + 'Type'] for value in values}
        else:
            choices = {value: value for value in values}
        options = [f'<option value="">{escape(copy["all"])}</option>']
        options.extend(f'<option value="{escape(value)}">{escape(label)}</option>'
                       for value, label in sorted(choices.items(), key=lambda item: item[1].casefold()))
        selects.append(f'<label><span>{escape(copy[key])}</span>'
                       f'<select name="{key}">{"".join(options)}</select></label>')
    return f'''<form class="error-catalog__filters" role="search" aria-label="{escape(copy["catalog"])}" hidden>
<label class="error-catalog__query"><span>{escape(copy["search"])}</span><input type="search" name="query"></label>
{"".join(selects)}
<button class="btn btn-outline" type="reset">{escape(copy["reset"])}</button>
<p role="status">{escape(copy["found"])} <span data-error-count>{len(records)}</span></p>
</form>
<p data-error-empty hidden>{escape(copy["empty"])}</p>'''


def render_main(lang, copy, data, groups):
    def route(group):
        return groups[group]['routes'][lang]['url']

    records = data['records']
    counts = Counter(record['sourceType'] for record in records)
    confirmed_models = {
        (r.get('manufacturer'), r['model'])
        for r in records
        if r['sourceType'] in ('manufacturer', 'service')
        and r.get('model')
        and (r.get('code') or r.get('originalMessage'))
    }
    stats = {
        'total': len(records),
        'models': len(confirmed_models),
        **{kind: counts[kind] for kind in ('manufacturer', 'service', 'general')},
    }
    stat_items = '\n'.join(
        f'<div><dt>{escape(copy["stats"][key])}</dt><dd>{value}</dd></div>'
        for key, value in stats.items()
    )
    cards = '\n'.join(render_entry(r, lang, copy, data) for r in records)
    equipment = [(route('realizacje:' + case), name) for name, case in data['equipment'].items()]
    sources = [(source['sourceUrl'], reference(source)) for key, source in data['sources'].items()
               if any(key in r.get('sources', ()) for r in records)]
    sources += [(r['relatedCaseUrl'][lang], equipment_name(r))
                for r in records if 'relatedCaseUrl' in r]
    steps = '\n'.join(f'<li>{escape(step)}</li>' for step in copy['steps'])
    faq = '\n'.join(f'<details class="article-faq"><summary>{escape(q)}</summary><p>{escape(a)}</p></details>'
                     for q, a in copy['faq'])
    cta_title, cta_text, cta_button = map(escape, copy['cta'])
    return f'''<main class="article-page error-codes-page">
<div class="container">
<nav class="article-breadcrumbs" aria-label="{escape(copy["crumbs"])}">
  <a href="{route("home")}">{escape(copy["home"])}</a><span aria-hidden="true">/</span>
  <span aria-current="page">{escape(copy["nav"])}</span>
</nav>
<header class="article-header">
  <span class="article-category">{escape(copy["eyebrow"])}</span>
  <h1>{escape(copy["h1"])}</h1>
  <p class="article-lead">{escape(copy["lead"])}</p>
  <p class="article-lead">{escape(copy["prompt"])}</p>
</header>
<div class="article-content">
  <p>{escape(copy["intro"])}</p>
  <dl class="error-catalog__stats">{stat_items}</dl>
  <h2 id="catalog">{escape(copy["catalog"])}</h2>
  <p>{escape(copy["generalNote"])}</p>
  {filter_controls(copy, records)}
  <div class="error-catalog__grid">
  {cards}
  </div>
  <section>
    <h2>{escape(copy["equipment"])}</h2>
    {resource_list(equipment)}
    <p><a class="lts-inline-link" href="{route("uslugi")}">{escape(copy["serviceLink"])}</a></p>
  </section>
  <section><h2>{escape(copy["unknown"][0])}</h2><p>{escape(copy["unknown"][1])}</p></section>
  <section><h2>{escape(copy["stepsTitle"])}</h2><ol>{steps}</ol></section>
  <section><h2>{escape(copy["faqTitle"])}</h2>{faq}</section>
  <section>
    <h2>{escape(copy["sourceTitle"])}</h2>
    <p>{escape(copy["sourceNote"])}</p>
    {resource_list(sources)}
  </section>
  <div class="article-cta">
    <span class="article-cta__eyebrow">Laser Tech Service</span>
    <h2>{cta_title}</h2><p>{cta_text}</p>
    <div class="article-cta__actions">
      <a class="article-cta__button article-cta__button--primary" href="{route("kontakt")}">{cta_button}</a>
      <a class="article-cta__button article-cta__button--secondary" href="https://wa.me/48790402597">WhatsApp</a>
    </div>
  </div>
  <p class="error-catalog__dates">
    {escape(copy["published"])} <time datetime="{data["datePublished"]}">{data["datePublished"]}</time><br>
    {escape(copy["updated"])} <time datetime="{data["dateModified"]}">{data["dateModified"]}</time>
  </p>
</div>
</div>
</main>'''


def metadata(group, lang, copy, data, home):
    url = BASE + group['routes'][lang]['url']
    itemlist = {'@type': 'ItemList', '@id': url+'#catalog', 'numberOfItems': len(data['records']),
                'itemListElement': [{'@type': 'ListItem', 'position': i, 'url': url+'#'+r['id'],
                                     'name': entry_heading(r, lang)}
                                    for i, r in enumerate(data['records'], 1)]}
    schemas = {'@context': 'https://schema.org', '@graph': [
        {'@type': 'CollectionPage', '@id': url+'#page', 'url': url, 'name': copy['h1'],
         'description': copy['description'], 'inLanguage': lang, 'datePublished': data['datePublished'],
         'dateModified': data['dateModified'], 'mainEntity': {'@id': itemlist['@id']},
         'breadcrumb': {'@id': url+'#breadcrumbs'}},
        itemlist,
        {'@type': 'BreadcrumbList', '@id': url+'#breadcrumbs', 'itemListElement': [
            {'@type': 'ListItem', 'position': i, 'name': name, 'item': address}
            for i, (name, address) in enumerate([(copy['home'], BASE + home), (copy['nav'], url)], 1)]},
        {'@type': 'FAQPage', '@id': url+'#faq', 'mainEntity': [
            {'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': a}}
            for q, a in copy['faq']]},
    ]}
    title, description = escape(copy['title']), escape(copy['description'])
    alternates = '\n'.join(f'<link rel="alternate" hreflang="{l}" href="{u}">'
                           for l, u in locales.alternates(group, BASE).items())
    og_alts = '\n'.join(f'<meta property="og:locale:alternate" content="{label}">'
                         for l, label in SOCIAL_LOCALES.items() if l != lang)
    structured = json.dumps(schemas, ensure_ascii=False, indent=2).replace('<', '\\u003c')
    return f'''<title>{title}</title>
<meta name="description" content="{description}">
<link rel="canonical" href="{url}">
{alternates}
<meta property="og:title" content="{title}">
<meta property="og:description" content="{description}">
<meta property="og:url" content="{url}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="Laser Tech Service">
<meta property="og:image" content="{BASE}/img/urzadzenia-laserowe-w-gabinecie.webp">
<meta property="og:locale" content="{SOCIAL_LOCALES[lang]}">
{og_alts}
<meta name="twitter:card" content="summary">
<meta name="twitter:title" content="{title}">
<meta name="twitter:description" content="{description}">
<link rel="stylesheet" href="/css/service-landing.css">
<link rel="stylesheet" href="/css/error-codes.css">
<script type="application/ld+json">
{structured}
</script>
<script defer src="/js/error-codes.js"></script>
'''


def render_page(group, lang, copy, data, groups):
    # Reuse the locale's list-page shell and its existing site header and footer.
    def source(key):
        return (ROOT / groups[key]['routes'][lang]['url'].lstrip('/') / 'index.html').read_text()

    head, body = source('blog').split('</head>', 1)
    head = re.sub(r'<!-- AI resources: generated -->.*?<!-- /AI resources -->|'
                  r'<!--.*?-->|<title>.*?</title>|<script\b[^>]*type="application/ld\+json"[^>]*>.*?</script>|'
                  r'<meta\s+(?:name="(?:description|author|twitter:[^"]+)"|property="og:[^"]+")[^>]*>|'
                  r'<link\b[^>]*(?:rel="canonical"|hreflang=|href="/css/publication-cards.css")[^>]*>',
                  '', head, flags=re.S)
    # The contact-page shell supplies the site's current GA4 setup when absent on the listing.
    if 'G-6QFRWP5RX5' not in head:
        analytics = [s for s in re.findall(r'<script\b[^>]*>.*?</script>', source('kontakt'), re.S)
                     if 'G-6QFRWP5RX5' in s]
        assert len(analytics) == 2, lang
        head += '\n'.join(analytics) + '\n'
    head = re.sub(r'\n[ \t]*\n(?:[ \t]*\n)*', '\n', head)
    body = re.sub(r'<main\b.*?</main>', lambda _: render_main(lang, copy, data, groups), body, count=1, flags=re.S)
    home = groups['home']['routes'][lang]['url']
    return head + metadata(group, lang, copy, data, home) + '</head>' + body


def update_sitemap(group, modified):
    path = ROOT / 'sitemap.xml'
    source = path.read_text()
    ns = 'http://www.sitemaps.org/schemas/sitemap/0.9'
    xhtml = 'http://www.w3.org/1999/xhtml'
    ET.register_namespace('html', xhtml)
    tree = ET.fromstring(source)
    alternates = locales.alternates(group, BASE)
    group_urls = {BASE + route for route in locales.published(group).values()}
    current = {el.findtext(f'{{{ns}}}loc'): el for el in tree}
    for url in sorted(group_urls):
        entry = current.get(url)
        if entry is None:
            entry = ET.SubElement(tree, f'{{{ns}}}url')
        entry.clear()
        ET.SubElement(entry, f'{{{ns}}}loc').text = url
        ET.SubElement(entry, f'{{{ns}}}lastmod').text = modified
        for lang, href in alternates.items():
            ET.SubElement(entry, f'{{{xhtml}}}link', rel='alternate', hreflang=lang, href=href)
    ET.indent(tree, space='  ')
    result = ET.tostring(tree, encoding='utf-8', xml_declaration=True).decode()
    write(path, result)


def main():
    registry = locales.load()
    groups = {g['id']: g for g in registry['pages']}
    group = groups['error-codes']
    copy = read('error-codes-page')
    data = read('error-codes')
    ids = set()
    for r in data['records']:
        assert re.fullmatch(r'[a-z0-9]+(?:-[a-z0-9]+)*', r['id']) and r['id'] not in ids, r['id']
        assert set(r['localized']) == set(copy), r['id']
        assert r['sourceType'] in ('manufacturer', 'service', 'general'), r['id']
        if r['sourceType'] == 'manufacturer':
            assert all(r.get(key) for key in ('manufacturer', 'model', 'sourceId', 'sourceUrl', 'sources')), r['id']
        elif r['sourceType'] == 'service':
            assert set(r['relatedCaseUrl']) == set(copy), r['id']
        else:
            assert 'code' not in r and 'searchMessage' in r, r['id']
        ids.add(r['id'])
    assert ids, 'The directory must contain published records'
    for lang, url in locales.published(group).items():
        write(ROOT / url.lstrip('/') / 'index.html', render_page(group, lang, copy[lang], data, groups))
    update_sitemap(group, data['dateModified'])
    print(f'Error-code directory: {len(ids)} entries in {len(copy)} languages')


if __name__ == '__main__':
    main()
