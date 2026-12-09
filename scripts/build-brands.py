#!/usr/bin/env python3
"""Render the localized supported brands directory in the existing site shell."""
from html import escape
import json
import re

import site_locales as locales

HERO = '/img/marki/laser-equipment-hero'
SOCIAL_LOCALES = {'pl': 'pl_PL', 'ru': 'ru_RU', 'en': 'en_GB'}
PAGE_HEAD = re.compile(
    r'<!--.*?-->|<title>.*?</title>|'
    r'<script\b[^>]*type="application/ld\+json"[^>]*>.*?</script>|'
    r'<meta\s+(?:name="(?:description|twitter:[^"]+)"|property="og:[^"]+")[^>]*>|'
    r'<link\b[^>]*(?:rel="canonical"|hreflang=|intlTelInput\.min\.css|rel="describedby"|type="text/markdown")[^>]*>',
    re.S,
)


def brand_cards(brands, route, base, lang):
    cards, items = [], []
    for position, brand in enumerate(brands, 1):
        name, asset = escape(brand['name']), escape(brand['asset'])
        label = f'<span class="brand-card__name">{name}</span>'
        alt = escape(brand.get('alt', {}).get(lang, ''), quote=True)
        image = f'<span class="brand-card__media"><img src="{asset}" width="320" height="120" alt="{alt}" loading="lazy" decoding="async"></span>'
        item = {'@type': 'Brand', 'name': brand['name']}
        target = route(brand['landingGroup']) if brand.get('landingGroup') else None
        if target:
            item['url'] = base + target
            image = f'<a class="brand-card__link" href="{escape(target)}">{image}{label}</a>'
            label = ''
        cards.append(f'<li class="brand-card">{image}{label}</li>')
        items.append({'@type': 'ListItem', 'position': position, 'item': item})
    return '\n'.join(cards), items


def render_main(lang, copy, brands, cards, route, related_groups):
    title, accent = copy['h1'].removesuffix(copy['accent']).rstrip(), copy['accent']
    title_html = escape(title)
    if lang == 'pl':
        first_line, _, second_line = title.rpartition(' ')
        title_html = f'<span class="brands-hero__title-first">{escape(first_line)}</span> {escape(second_line)}'
    intro = '\n'.join(f'<p>{escape(paragraph)}</p>' for paragraph in copy['intro'])
    links = {
        key: f'<a class="lts-inline-link" href="{escape(route(group))}">{escape(copy["relatedLabels"][key])}</a>'
        for key, group in related_groups.items()
    }
    cases = ', '.join(
        f'<a class="lts-inline-link" href="{escape(route(brand["caseGroup"]))}">{escape(brand["name"])}</a>'
        for brand in brands if brand.get('caseGroup') and route(brand['caseGroup'])
    )
    case_links = f'<p>{escape(copy["caseLabel"])}: {cases}.</p>' if cases else ''
    faq = '\n'.join(
        f'<details class="article-faq" data-article-faq><summary>{escape(question)}</summary><p>{escape(answer)}</p></details>'
        for question, answer in copy['faq']
    )
    contact = escape(route('kontakt')) + '#contactid'
    srcset = ', '.join(f'{HERO}-{width}.webp {width}w' for width in (640, 960, 1648))
    return f'''<main class="article-page brands-page">
  <header class="brands-hero">
    <div class="container">
      <nav class="article-breadcrumbs" aria-label="{escape(copy["breadcrumbs"])}">
        <a href="{route("home")}"><span class="brands-icon brands-icon--home" aria-hidden="true"></span>{escape(copy["home"])}</a>
        <span aria-hidden="true">/</span><span aria-current="page">{escape(copy["name"])}</span>
      </nav>
      <div class="article-header">
        <h1>{title_html} <span class="brands-hero__accent">{escape(accent)}</span></h1>
        <p class="article-lead">{escape(copy["lead"])}</p>
        <a class="btn brands-cta" href="{contact}">{escape(copy["booking"])}<img src="/img/icons/brands-arrow.svg" width="20" height="20" alt=""></a>
      </div>
    </div>
    <img class="brands-hero__image" src="{HERO}-1648.webp" srcset="{srcset}" sizes="100vw"
         width="1648" height="927" fetchpriority="high" alt="{escape(copy["heroAlt"])}">
  </header>

  <div class="container">
    <section class="brands-catalog" aria-labelledby="brands-catalog">
      <div class="brands-catalog__intro article-content">
        <h2 class="title-1" id="brands-catalog">{escape(copy["name"])}</h2>
        {intro}
        <p>{escape(copy["relatedText"]).format(**links)}</p>
      </div>
      <ul class="brands-grid" role="list">
        {cards}
      </ul>
      <div class="brands-catalog__intro article-content">{case_links}</div>
    </section>

    <section class="brands-support" aria-labelledby="brands-support">
      <span class="brands-icon brands-icon--support" aria-hidden="true"></span>
      <div>
        <h2 class="title-2" id="brands-support">{escape(copy["supportTitle"])}</h2>
        <p>{escape(copy["supportText"])}</p>
      </div>
      <a class="btn brands-cta" href="{contact}">{escape(copy["supportCTA"])}<img src="/img/icons/brands-arrow.svg" width="20" height="20" alt=""></a>
    </section>
    <p class="brands-independent">{escape(copy["independent"])}</p>

    <section class="article-content brands-faq" id="faq" aria-labelledby="brands-faq">
      <h2 class="title-1" id="brands-faq">{escape(copy["faqTitle"])}</h2>
      {faq}
    </section>
  </div>
</main>'''


def metadata(group, lang, copy, data, items, base, home):
    url = base + group['routes'][lang]['url']
    image = base + HERO + '-1648.webp'
    item_list = {
        '@type': 'ItemList', '@id': url + '#brands-catalog',
        'name': copy['name'], 'numberOfItems': len(items), 'itemListElement': items,
    }
    service = {
        '@type': 'Service', '@id': url + '#service', 'name': copy['h1'], 'url': url,
        'description': copy['lead'], 'provider': {'@id': base + '/#organization'},
        'areaServed': {'@type': 'Country', 'name': copy['country']}, 'category': copy['technologies'],
    }
    faq = {
        '@type': 'FAQPage', '@id': url + '#faq', 'inLanguage': lang,
        'mainEntity': [
            {'@type': 'Question', 'name': question, 'acceptedAnswer': {'@type': 'Answer', 'text': answer}}
            for question, answer in copy['faq']
        ],
    }
    breadcrumbs = {
        '@type': 'BreadcrumbList', '@id': url + '#breadcrumbs',
        'itemListElement': [
            {'@type': 'ListItem', 'position': 1, 'name': copy['home'], 'item': base + home},
            {'@type': 'ListItem', 'position': 2, 'name': copy['name'], 'item': url},
        ],
    }
    page = {
        '@type': 'CollectionPage', '@id': url + '#page', 'url': url,
        'name': copy['name'], 'description': copy['description'], 'inLanguage': lang,
        'datePublished': data['datePublished'], 'dateModified': data['dateModified'],
        'publisher': service['provider'], 'primaryImageOfPage': {'@type': 'ImageObject', 'url': image},
        'contentLocation': {'@type': 'City', 'name': 'Wrocław'},
        'about': {'@id': service['@id']}, 'mainEntity': {'@id': item_list['@id']},
        'breadcrumb': {'@id': breadcrumbs['@id']}, 'hasPart': {'@id': faq['@id']},
    }
    schemas = {'@context': 'https://schema.org', '@graph': [page, item_list, service, breadcrumbs, faq]}
    json_ld = json.dumps(schemas, ensure_ascii=False, indent=2).replace('<', '\\u003c')

    title, description, alt = map(escape, (copy['title'], copy['description'], copy['heroAlt']))
    alternates = '\n'.join(f'<link rel="alternate" hreflang="{tag}" href="{href}">'
                           for tag, href in locales.alternates(group, base).items())
    og_alternates = '\n'.join(f'<meta property="og:locale:alternate" content="{label}">'
                              for other, label in SOCIAL_LOCALES.items() if other != lang)
    return f'''<title>{title}</title>
<meta name="description" content="{description}">
<link rel="canonical" href="{url}">
{alternates}
<meta property="og:type" content="website">
<meta property="og:site_name" content="Laser Tech Service">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{description}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{image}">
<meta property="og:image:alt" content="{alt}">
<meta property="og:image:width" content="1648">
<meta property="og:image:height" content="927">
<meta property="og:locale" content="{SOCIAL_LOCALES[lang]}">
{og_alternates}
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{title}">
<meta name="twitter:description" content="{description}">
<meta name="twitter:image" content="{image}">
<meta name="twitter:image:alt" content="{alt}">
<link rel="stylesheet" href="/css/blog.css">
<link rel="stylesheet" href="/css/service-landing.css">
<link rel="stylesheet" href="/css/brands.css">
<script type="application/ld+json">
{json_ld}
</script>
'''


def render_page(shell, meta, main):
    # The localized contact shell includes shared chrome and the existing tracking setup.
    head, body = shell.split('</head>', 1)
    head = PAGE_HEAD.sub('', head)
    head = re.sub(r'\n[ \t]*\n(?:[ \t]*\n)*', '\n', head)
    head = head.replace('data-lazar-enabled="false"', 'data-lazar-enabled="true"')
    body = body.replace('class="nav-list__link nav-list__link--active" aria-current="page"', 'class="nav-list__link"')
    body = re.sub(r'<main\b.*?</main>', lambda _: main, body, count=1, flags=re.S)
    body = re.sub(r'^\s*<script src="/js/service-lead-form.js"></script>\n', '\n', body, flags=re.M)
    return head + meta + '</head>' + body


def build():
    registry = locales.load()
    base = registry['base_url']
    groups = {group['id']: group for group in registry['pages']}
    group = groups['brands']
    root = locales.ROOT
    brands = json.loads((root / 'content/brands.json').read_text())
    data = json.loads((root / 'content/brands-page.json').read_text())
    for lang, url in locales.published(group).items():
        def route(group_id):
            return locales.published(groups[group_id]).get(lang)

        copy = data['localizations'][lang]
        cards, items = brand_cards(brands, route, base, lang)
        main = render_main(lang, copy, brands, cards, route, data['relatedGroups'])
        meta = metadata(group, lang, copy, data, items, base, route('home'))
        shell = (root / route('kontakt').lstrip('/') / 'index.html').read_text()
        destination = root / url.lstrip('/') / 'index.html'
        destination.parent.mkdir(parents=True, exist_ok=True)
        destination.write_text(render_page(shell, meta, main))
    locales.update_sitemap(group, data['dateModified'])
    print(f'Supported brands: {len(brands)} entries in {len(group["routes"])} languages')


if __name__ == '__main__':
    build()
