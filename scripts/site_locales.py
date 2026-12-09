"""Shared route registry. HTML owns content; only published routes are discoverable."""
import json
import re
from pathlib import Path
from xml.etree import ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
TYPES = {'home', 'services', 'service-detail', 'pricing', 'blog', 'article',
         'case-studies', 'case-study', 'contact', 'partners', 'about', 'error-codes', 'brands'}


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
    tags = group.get('hreflang', {})
    result = {tags.get(lang, lang): base + url for lang, url in published(group).items()}
    if group['x_default'] is not None:
        result['x-default'] = base + group['x_default']
    return result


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
    dates, pages = {}, {}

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
        row = git('log', '-1', '--format=%H %cs', '--', str(rel)).split()
        if len(row) != 2:
            return None
        revision, day = row
        committed = content(git('show', f'{revision}:{rel}'))
        parent = content(git('show', f'{revision}^:{rel}'))
        if committed and committed == content(source) and committed != parent:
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
        structured = []
        def collect(value):
            if isinstance(value, dict):
                # Ignore dates on related entities and reviews.
                if value.get('@type') in ('WebPage', 'Article', 'BlogPosting', 'CollectionPage'):
                    structured.extend(filter(None, (valid(value.get('dateModified')), valid(value.get('datePublished')))))
                for child in value.values(): collect(child)
            elif isinstance(value, list):
                for child in value: collect(child)
        for raw in re.findall(r'<script\b[^>]*type=[\"\']application/ld\+json[\"\'][^>]*>(.*?)</script>', source, re.S):
            collect(json.loads(raw))
        dates[url] = max(structured) if structured else valid(previous.get(url)) or git_date(rel, source)
    # Catalog changes include additions/updates to their canonical descendants.
    for url in pages:
        children = [day for child, day in dates.items() if child != url and child.startswith(url) and day]
        if children and url != BASE + '/' and len(url.removeprefix(BASE).strip('/').split('/')) <= (2 if '/en/' in url or '/ru/' in url else 1):
            dates[url] = max(children + ([dates[url]] if dates[url] else []))
    tree = ET.Element(f'{{{ns}}}urlset')
    for url, page in sorted(pages.items()):
        entry = ET.SubElement(tree, f'{{{ns}}}url')
        ET.SubElement(entry, f'{{{ns}}}loc').text = url
        if dates[url]: ET.SubElement(entry, f'{{{ns}}}lastmod').text = dates[url]
        for lang, href in page.alternates:
            ET.SubElement(entry, f'{{{xhtml}}}link', rel='alternate', hreflang=lang, href=href)
    ET.indent(tree, space='  ')
    path.write_text(ET.tostring(tree, encoding='unicode', xml_declaration=True))
    print(f'Sitemap: {len(pages)} canonical URLs; {sum(bool(d) for d in dates.values())} with lastmod; {sum(not d for d in dates.values())} without lastmod')


if __name__ == '__main__':
    refresh_sitemap()
