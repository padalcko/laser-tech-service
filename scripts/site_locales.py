"""Shared route registry. HTML owns content; only published routes are discoverable."""
import json
import re
from pathlib import Path
from xml.etree import ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
TYPES = {'home', 'services', 'service-detail', 'pricing', 'blog', 'article',
         'case-studies', 'case-study', 'contact', 'partners', 'about', 'error-codes', 'brands', 'warranty-policy'}


def load(path=None):
    data = json.loads((path or ROOT / 'scripts/site-locales.json').read_text())
    assert data['schema_version'] == 1
    assert data['base_url'] == 'https://lasertechservice.pl'
    ids, urls = set(), set()
    for group in data['pages']:
        assert group['id'] and group['id'] not in ids, 'Duplicate page ID'
        ids.add(group['id'])
        assert group['type'] in TYPES, group['id']
        assert group['routes'], group['id']
        for lang, route in group['routes'].items():
            assert lang in data['languages'], lang
            url = route['url']
            assert re.fullmatch(r'/(?:[a-z0-9-]+/)*', url), url
            assert (url.startswith('/' + lang + '/') if lang != 'pl'
                    else not url.startswith(tuple('/' + l + '/' for l in data['languages'] if l != 'pl'))), url
            assert not (group['type'] == 'case-study' and lang == 'en') or url.startswith('/en/case-studies/'), 'English case studies must use /en/case-studies/: ' + url
            assert url not in urls, 'Duplicate route: ' + url
            urls.add(url)
            assert route['status'] in ('planned', 'published'), url
        live = published(group)
        assert group['x_default'] is None or group['x_default'] in live.values(), group['id']
    return data


def published(group):
    return {lang: route['url'] for lang, route in group['routes'].items()
            if route['status'] == 'published'}


def index(data):
    return {route['url']: (group, lang, route['status'])
            for group in data['pages'] for lang, route in group['routes'].items()}


def alternates(group, base):
    result = {lang: base + url for lang, url in published(group).items()}
    if group['x_default'] is not None:
        result['x-default'] = base + group['x_default']
    return result


def refresh_hreflang():
    """The registry owns reciprocal, published language alternatives."""
    from public_site import public_files, route, BASE, Page
    from html import escape
    lookup = index(load())
    for rel in public_files():
        if rel.suffix not in ('.html', '.htm'):
            continue
        source = (ROOT / rel).read_text()
        updated = source
        entry = lookup.get(route(rel))
        if entry and entry[2] == 'published' and dict(Page(source).alternates) != alternates(entry[0], BASE):
            links = '\n'.join(f'<link rel="alternate" hreflang="{lang}" href="{escape(url, quote=True)}" />'
                              for lang, url in alternates(entry[0], BASE).items())
            pattern = r'<link\b[^>]*\bhreflang=["\'][^"\']+["\'][^>]*>'
            existing = re.findall(pattern, updated)
            if existing:
                updated = updated.replace(existing[0], links, 1)
                # Remove old peers without matching the newly inserted links.
                before, after = updated.split(links, 1)
                updated = before + links + re.sub(pattern, '', after)
            else:
                updated = updated.replace('</head>', links + '\n</head>', 1)
        # Scope normalization strictly to hreflang attributes, including
        # unregistered public pages. Other regional settings are untouched.
        updated = re.sub(r'(\bhreflang=["\'])(pl-PL|ru-RU|en-GB|en-US)(["\'])',
                         lambda m: m[1] + m[2].split('-')[0] + m[3], updated)
        if updated != source:
            (ROOT / rel).write_text(updated)


def resolve(routes, data):
    """Resolve legacy service-case route references; registry owns publication state."""
    lookup = index(data)
    groups = []
    for lang, url in routes.items():
        assert url in lookup, 'Unregistered case/service route: ' + url
        group, registered_lang, _ = lookup[url]
        assert registered_lang == lang, url
        groups.append(group)
    assert groups and all(g['id'] == groups[0]['id'] for g in groups), routes
    return groups[0]


def expected_alternates(url):
    """SEO contract for scoped legacy validators, independent of route spelling."""
    data = load()
    assert url.startswith(data['base_url'] + '/'), url
    group, _, status = index(data)[url.removeprefix(data['base_url'])]
    assert status == 'published', url
    return alternates(group, data['base_url'])


def update_sitemap(group, modified):
    base = 'https://lasertechservice.pl'
    path = ROOT / 'sitemap.xml'
    source = path.read_text()
    ns = 'http://www.sitemaps.org/schemas/sitemap/0.9'
    xhtml = 'http://www.w3.org/1999/xhtml'
    ET.register_namespace('html', xhtml)
    tree = ET.fromstring(source)
    language_links = alternates(group, base)
    group_urls = {base + route for route in published(group).values()}
    current = {el.findtext(f'{{{ns}}}loc'): el for el in tree}
    for url in sorted(group_urls):
        entry = current.get(url)
        if entry is None:
            entry = ET.SubElement(tree, f'{{{ns}}}url')
        entry.clear()
        ET.SubElement(entry, f'{{{ns}}}loc').text = url
        ET.SubElement(entry, f'{{{ns}}}lastmod').text = modified
        for lang, href in language_links.items():
            ET.SubElement(entry, f'{{{xhtml}}}link', rel='alternate', hreflang=lang, href=href)
    ET.indent(tree, space='  ')
    result = ET.tostring(tree, encoding='utf-8', xml_declaration=True).decode()
    if result != source:
        path.write_text(result)


def refresh_sitemap():
    """Canonical public HTML inventory; content dates, never build timestamps."""
    from public_site import public_files, Page, route, BASE
    from html import unescape
    import subprocess
    ns = 'http://www.sitemaps.org/schemas/sitemap/0.9'
    xhtml = 'http://www.w3.org/1999/xhtml'
    ET.register_namespace('', ns)
    ET.register_namespace('html', xhtml)
    path = ROOT / 'sitemap.xml'
    old = ET.parse(path)
    previous = {e.findtext(f'{{{ns}}}loc'): e.findtext(f'{{{ns}}}lastmod') for e in old.getroot()}
    dates, pages, catalog_case_urls, case_publication_dates = {}, {}, {}, {}
    registered = index(load())

    def valid(value):
        from datetime import date
        try:
            return date.fromisoformat(str(value)[:10]).isoformat()
        except (ValueError, TypeError):
            return None

    def content(text):
        main = re.search(r'<main\b.*?</main>', text, re.S)
        if not main:
            return ''
        return re.sub(r'\s+', ' ', unescape(re.sub(r'<[^>]+>', ' ', main.group()))).strip()

    def git_date(rel, source):
        # Only accept a committed, substantive main-content change. Global shell
        # edits, regenerated markup and uncommitted content cannot supply a date.
        def git(*args):
            result = subprocess.run(['git', *args], cwd=ROOT, capture_output=True, text=True)
            return result.stdout if result.returncode == 0 else ''
        # A shallow boundary can look like a root commit: unavailable parent
        # content is not proof of a substantive update. CI fetches full history.
        if git('rev-parse', '--is-shallow-repository').strip() == 'true':
            return None
        rows = git('log', '--format=%H %cd', '--date=short', '--', str(rel)).splitlines()
        current = content(source)
        for row in rows:
            revision, day = row.split()
            committed = content(git('show', f'{revision}:{rel}'))
            if not committed or committed != current:
                return None  # Uncommitted substantive content has no Git date.
            parent = content(git('show', f'{revision}^:{rel}'))
            if committed != parent:
                return valid(day)
        return None

    for rel in public_files():
        if rel.suffix not in ('.html', '.htm'):
            continue
        source = (ROOT / rel).read_text()
        page, url = Page(source), BASE + route(rel)
        if page.noindex or page.canonicals != [url]:
            continue
        pages[url] = page
        route_group = registered.get(url.removeprefix(BASE), ({},))[0]
        is_case_catalog = route_group.get('type') == 'case-studies'
        is_case_page = route_group.get('type') == 'case-study'
        structured = []
        published_dates = []
        listed_cases = []
        def collect(value):
            if isinstance(value, dict):
                # Ignore dates on related entities and reviews.
                if value.get('@type') in ('WebPage', 'AboutPage', 'Article', 'BlogPosting', 'CollectionPage'):
                    modified, published = valid(value.get('dateModified')), valid(value.get('datePublished'))
                    structured.extend(filter(None, (modified, published)))
                    if is_case_page and published:
                        published_dates.append(published)
                if is_case_catalog and value.get('@type') == 'ItemList':
                    listed_cases.extend(item['url'] for item in value.get('itemListElement', [])
                                        if isinstance(item, dict) and item.get('url'))
                for child in value.values(): collect(child)
            elif isinstance(value, list):
                for child in value: collect(child)
        for raw in re.findall(r'<script\b[^>]*type=[\"\']application/ld\+json[\"\'][^>]*>(.*?)</script>', source, re.S):
            collect(json.loads(raw))
        dates[url] = max(structured) if structured else valid(previous.get(url)) or git_date(rel, source)
        if is_case_page and published_dates:
            case_publication_dates[url] = max(published_dates)
        if is_case_catalog:
            catalog_case_urls[url] = listed_cases
    # Catalog changes include additions/updates to their canonical descendants.
    for url in pages:
        children = [day for child, day in dates.items() if child != url and child.startswith(url) and day]
        if children and registered.get(url.removeprefix(BASE), ({},))[0].get('type') in ('services', 'blog', 'case-studies', 'brands'):
            dates[url] = max(children + ([dates[url]] if dates[url] else []))
    # Each static case catalog page describes its ItemList and also changes
    # when a newly published case shifts cards between pagination pages.
    latest_case_publication = max(case_publication_dates.values(), default=None)
    for url, listed in catalog_case_urls.items():
        item_dates = [dates[item] for item in listed if item in dates and dates[item]]
        catalog_dates = item_dates + ([latest_case_publication] if latest_case_publication else [])
        if catalog_dates:
            dates[url] = max(catalog_dates + ([dates[url]] if dates[url] else []))
    tree = ET.Element(f'{{{ns}}}urlset')
    for url, page in sorted(pages.items()):
        entry = ET.SubElement(tree, f'{{{ns}}}url')
        ET.SubElement(entry, f'{{{ns}}}loc').text = url
        if dates[url]:
            ET.SubElement(entry, f'{{{ns}}}lastmod').text = dates[url]
            if not previous.get(url): print(f'Added content lastmod: {url} {dates[url]}')
        for lang, href in page.alternates:
            ET.SubElement(entry, f'{{{xhtml}}}link', rel='alternate', hreflang=lang, href=href)
    ET.indent(tree, space='  ')
    path.write_text(ET.tostring(tree, encoding='unicode', xml_declaration=True))
    print(f'Sitemap: {len(pages)} canonical URLs; {sum(bool(d) for d in dates.values())} with lastmod; {sum(not d for d in dates.values())} without lastmod')


if __name__ == '__main__':
    refresh_hreflang()
    refresh_sitemap()
