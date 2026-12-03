"""Match article translation groups to the existing service catalog."""
from collections import Counter, defaultdict
import re
from urllib.parse import urljoin

from ai_case_data import clean_text, technical_nodes


# Keys are PL routes already used to construct the catalog's stable service IDs.
DIAGNOSTICS = 'diagnostyka-laserow-diodowych'
DIODES = 'wymiana-i-kalibracja-diod-laserowych'
HANDPIECES = 'regeneracja-glowic-i-manipulatorow'
COOLING = 'naprawa-ukladow-chlodzenia'
MAINTENANCE = 'konserwacja-urzadzen-kosmetologicznych'
RF = 'naprawa-urzadzen-rf'
VACUUM = 'naprawa-urzadzen-lpg'

TOPICS = [
    (r'(?:wymian\w*|degradacj\w*|spalon\w*) (?:moduł\w* |laserow\w* )?diod\w*|'
     r'(?:замен\w*|деградац\w*|перегоревш\w*) (?:лазерн\w* )?диод\w*|'
     r'diode (?:module )?(?:replacement|degradation)|burn(?:ed|t)[- ]out (?:laser )?diode', (DIODES,)),
    (r'moc\w* (?:laser\w*|diod\w*)|мощност\w* (?:лазер\w*|диод\w*)|'
     r'(?:laser|diode) (?:output|power)|optical output', (DIAGNOSTICS, DIODES)),
    (r'manipuł|głowic|манипул|сапфиров|handpiece|sapphire tip', (HANDPIECES,)),
    (r'peltier|пельтье|\bTEC\b|water flow|water filter|coolant|cooling|chłodzeni|'
     r'chłodziw|układ\w* wodn\w*|охлаждени|теплоносител|обводн\w*|'
     r'(?:pompa|pump|помпа)\w*', (COOLING,)),
    (r'przegrzew|przegrzan|przegrzewa|перегрев|overheat', (COOLING, DIAGNOSTICS)),
    (r'zasilacz|blok\w* zasilania|блок\w* питания|power suppl|elektroni|электрони|electronics', ('naprawa-zasilaczy-i-elektroniki',)),
    (r'\b(?:IPL|SHR)\b|lamp\w* impulsow\w*|импульсн\w* ламп\w*|flashlamps?', ('serwis-ipl',)),
    (r'\bNd\s*[:–-]?\s*YAG\b', ('serwis-laserow-nd-yag',)),
    (r'\bCO[₂2]\b', ('serwis-laserow-co2',)),
    (r'pikosekund|пикосекунд|picosecond', ('serwis-laserow-pikosekundowych',)),
    (r'\bRF\b|radiofrequenc|radiofrekwenc|радиочастот', (RF,)),
    (r'beauty planet 3d contour|\b3d contour\b', (RF, VACUUM)),
    (r'\b(?:LPG|RSL)\b|masaż\w* (?:próżni|podciśn)|вакуумн\w* массаж\w*|vacuum massage', (VACUUM,)),
    (r'sanepid|\bMDR\b|dokumentacj\w* (?:lasera|urządzeni)|документаци\w* (?:лазер|аппарат)|'
     r'(?:laser|equipment) documentation', (MAINTENANCE, DIAGNOSTICS)),
    (r'konserwacj|przegląd|profilaktyk|czyszczeni|профилактик|техобслуживани|очистк|'
     r'maintenance|preventive servicing|cleaning', (MAINTENANCE,)),
    (r'kod\w* błęd|код\w* ошиб|error codes?', (DIAGNOSTICS,)),
]
TOPICS = [(re.compile(pattern, re.I), slugs) for pattern, slugs in TOPICS]


def article_services(groups, services, service_ids):
    available = {service['id'] for service in services}
    by_slug = {service['primary_url'].rstrip('/').rsplit('/', 1)[-1]: service['id'] for service in services}
    result = {}
    for group, translations in groups.items():
        explicit = set()
        scores = Counter()
        for page, meta, record in translations:
            root = next(n for n in page['tags'] if n.tag == 'main')
            nodes = list(technical_nodes(root))
            links = {urljoin(page['canonical'], n.attrs.get('href', '')).split('#')[0]
                     for n in nodes if n.tag == 'a' and clean_text(n.text())}
            explicit.update(service_ids[url] for url in links if url in service_ids)
            declared = meta.get('related_services', [])
            if isinstance(declared, list):
                explicit.update(value for value in declared if isinstance(value, str) and value in available)

            metadata = ' '.join(map(str, (meta.get('about', ''), meta.get('keywords', ''),
                                          page['meta'].get('keywords', ''), record['topics'])))
            overview = page['title'] + ' ' + record['description']
            content = ' '.join(n.text() for n in nodes if n.tag in ('h2', 'h3', 'p') and clean_text(n.text()))
            page_scores = defaultdict(int)
            for pattern, slugs in TOPICS:
                priority = (5 if pattern.search(metadata) else 0) + (4 if pattern.search(overview) else 0)
                matches = sum(1 for _ in pattern.finditer(content))
                if not priority and matches >= 3:
                    priority = 2 if pattern.search(' '.join(n.text() for n in nodes if n.tag in ('h2', 'h3'))) else 0
                for slug in slugs:
                    if slug in by_slug:
                        sid = by_slug[slug]
                        page_scores[sid] = max(page_scores[sid], priority)
            # Multiple translations can support a theme without outvoting stronger evidence.
            for sid, score in page_scores.items():
                scores[sid] = max(scores[sid], score)

        ranked = sorted((sid for sid, score in scores.items() if score > 0 and sid not in explicit),
                        key=lambda sid: (-scores[sid], sid))
        result[group] = sorted(explicit.union(ranked[:max(0, 3 - len(explicit))]))
    return result
