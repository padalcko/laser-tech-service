#!/usr/bin/env python3
"""Keep approved service submenu links and remove the unapproved footer brands block."""
import argparse
import json
import re
from html import escape
import site_locales as locales

B2B_LABELS = {'pl': 'Dla sieci i salonów', 'ru': 'Для сетей и салонов', 'en': 'For Chains & Salons'}
FOOTER_LINK = re.compile(r'\n[ \t]*<li data-footer-brands>.*?</li>', re.S)
FOOTER = re.compile(r'<footer class="footer">.*?</footer>', re.S)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    args = parser.parse_args()
    groups = {g['id']: g for g in locales.load()['pages']}
    b2b = groups['uslugi:serwis-dla-sieci-salonow']
    pricing = next(g for g in groups.values() if g['type'] == 'pricing')
    brands = groups['brands']
    brand_labels = {
        lang: copy['name'] for lang, copy in json.loads(
            (locales.ROOT / 'content/brands-page.json').read_text()
        )['localizations'].items()
    }
    targets = {locales.ROOT / r['url'].lstrip('/') / 'index.html': (lang, r['url'])
               for g in groups.values() for lang, r in g['routes'].items()
               if r['status'] == 'published'}
    targets[locales.ROOT / '404.html'] = ('pl', '/404.html')
    footer_templates = {}
    for lang, url in {'pl': '/', 'ru': '/ru/', 'en': '/en/'}.items():
        home = (locales.ROOT / url.lstrip('/') / 'index.html').read_text()
        match = FOOTER.search(home)
        assert match, f'Missing {lang} footer template: {home}'
        footer_templates[lang] = match[0]
    stale = []
    for path, (lang, route) in targets.items():
        source = path.read_text()
        menu = re.search(r'<ul class="nav-submenu" id="servicesSubmenu"[^>]*>.*?</ul>', source, re.S)
        assert menu, f'Missing services submenu: {path}'
        b2b_url, brands_url = (g['routes'][lang]['url'] for g in (b2b, brands))
        block = menu[0]
        for url in (b2b_url, brands_url):
            block = re.sub(r'<li><a href="' + re.escape(url) + r'"[^>]*>.*?</a></li>', '', block)
        price = re.search(r'<li><a href="' + re.escape(pricing['routes'][lang]['url']) + r'"[^>]*>.*?</a></li>', block)
        assert price, f'Missing price entry: {path}'
        current = ' aria-current="page"' if route == b2b_url else ''
        entry = f'<li><a href="{b2b_url}"{current}>{escape(B2B_LABELS[lang])}</a></li>'
        block = block[:price.end()] + entry + block[price.end():]
        current = ' aria-current="page"' if route == brands_url else ''
        brand_link = f'<a href="{brands_url}"{current}>{escape(brand_labels[lang])}</a>'
        block = block.removesuffix('</ul>') + f'<li>{brand_link}</li></ul>'
        updated = source[:menu.start()] + block + source[menu.end():]

        # Restore the approved footer without altering its other markup or styles.
        updated = FOOTER_LINK.sub('', updated)
        footer = FOOTER.search(updated)
        assert footer, f'Missing footer: {path}'
        updated = updated[:footer.start()] + footer_templates[lang] + updated[footer.end():]

        if route == '/404.html':
            match = re.search(r'(<script id="error-locales" type="application/json">)(.*?)(</script>)', updated, re.S)
            data = json.loads(match[2])
            for language, label in brand_labels.items():
                data['text'][language][brand_labels['pl']] = label
                data['routes'][language][brands_url] = brands['routes'][language]['url']
            localized = '\n' + json.dumps(data, ensure_ascii=False, indent=2) + '\n    '
            updated = updated[:match.start(2)] + localized + updated[match.end(2):]

        if updated != source:
            stale.append(str(path.relative_to(locales.ROOT)))
            if not args.check:
                path.write_text(updated)
    print(f'Service menus and restored footers: {len(targets)}; {"stale" if args.check else "updated"}: {len(stale)}')
    if args.check and stale:
        raise SystemExit(1)


if __name__ == '__main__':
    main()
