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
        city = localized.get('city') or own.get('city')
        if not city:
            peer_cities = {read_case(peer).get('city') for peer in peers.values()} - {None}
            if len(peer_cities) == 1:
                city = peer_cities.pop()
        if isinstance(city, tuple):
            city = city[('pl', 'ru', 'en').index(lang)]
        return {'date': published, 'badges': [value for value in (model, city) if value]}
    return details

def insert_before(parent, sibling, node):
    node.move(parent)
    parent.children.remove(node)
    parent.children.insert(parent.children.index(sibling), node)

def case_card(card, heading, service, details):
    add(card, 'lts-card--case')
    parent = heading.parent
    meta = next(iter(card.all('realizacja-card__meta')), None)
    if meta is None:
        meta = markup.element('div', 'realizacja-card__meta', parent)
    for time in card.all(tag='time'):
        time.parent.children.remove(time)
    if details['badges']:
        status = next((node for node in meta.all(tag='span') if 'data-card-status' in node.attrs), None)
        meta.children = [''.join(f'<span>{escape(value)}</span>' for value in details['badges'])]
        if status is not None:
            meta.children.append(status)
    insert_before(parent, heading, meta)
    if published := details['date']:
        time = markup.element('time', 'lts-card__publication-date', parent)
        time.set('datetime', published.isoformat())
        time.children = [published.strftime('%d.%m.%Y')]
        insert_before(parent, heading, time)
    if service and not card.all('lts-card__case-summary'):
        paragraphs = [node for node in card.all(tag='p') if node.parent is parent]
        if paragraphs:
            summary = markup.element('div', 'lts-card__case-summary', parent)
            insert_before(parent, paragraphs[0], summary)
            for paragraph in paragraphs:
                paragraph.move(summary)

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
        links = c.all(tag='a'); cta = links[-1]
        add(cta, 'lts-card__cta')
        href = cta.attrs['href']
        if not blog:
            url = local_path(href, page_route)
            if url:
                url = url.removesuffix('/index.html').rstrip('/') + '/'
                details = details_for(url, lang)
                if not details['date']:
                    missing_dates.add(url)
                case_card(c, heading, service, details)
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
