"""Extract catalog facts from repair narratives and their existing structured content."""
from collections import defaultdict
import json
import re
import unicodedata
from urllib.parse import urlsplit


EXCLUDED_CLASSES = {
    'case-video-section', 'case-video-wrapper', 'case-gallery', 'case-work-image',
    'case-breadcrumbs', 'article-breadcrumbs', 'article-signature', 'article-back',
    'article-author-card', 'article-faq', 'container__faq', 'footer', 'case-related',
    'service-related', 'service-related-links', 'lts-resource-list', 'service-cases',
    'article-service-form', 'contact-section', 'social-links',
    'partners-section', 'partner-card', 'article-cta', 'realizacje-cta',
}
EXCLUDED_TAGS = {'header', 'footer', 'nav', 'aside', 'form', 'button', 'figure', 'script', 'style'}
EXCLUDED_HEADING = re.compile(
    r'^(?:related\b|more about|contact\b|service photos|professional .* service|'
    r'powiązane|więcej o|wezwanie do kontaktu|kontakt\b|zdjęcia z serwisu|Laser Tech Service\s*[—–-]|'
    r'связанные|дополнительные материалы|подробнее о |контакты|обратитесь|свяжитесь|фото (?:работ|сервиса))',
    re.I,
)
PROMO = re.compile(
    r'\b(?:skontaktuj\w*|wyślij nam|prześlij nam|napisz do nas|zadzwoń|opisz usterkę|'
    r'свяжитесь|отправьте|пришлите|опишите неисправность|обратитесь к нам|'
    r'contact (?:us|our|laser tech service)|send (?:us|your|photos)|get in touch|call us|'
    r'whatsapp|laser tech service (?:provides|oferuje|предлагает|оказывает))\b|\+48\s*\d|@lasertechservice\.pl',
    re.I,
)

FIELD_LABELS = {
    'city': ('miasto', 'lokalizacja', 'город', 'место', 'city', 'location'),
    'fault': ('problem', 'usterka', 'objaw', 'przyczyna zgłoszenia', 'проблема', 'неисправность',
              'симптом', 'причина обращения', 'fault', 'symptom', 'reason for service'),
    'performed_work': ('wykonane prace', 'zakres prac', 'выполненные работы', 'объём работ',
                       'work performed', 'performed work', 'scope of work'),
    'result': ('rezultat', 'wynik', 'efekt', 'результат', 'итог', 'result', 'outcome'),
}
SECTION = {
    'fault': re.compile(r'^(?:problem\b|objaw|usterka|przyczyna zgłoszenia|od czego zaczęliśmy|'
                        r'неисправност|проблем|симптом|причина обращения|с чего начал|'
                        r'fault|symptom|reason for service|where we started)', re.I),
    'performed_work': re.compile(
        r'^(?:naprawa|wykonane prace|zakres (?:prac|naprawy|serwisu)|co obejmował serwis|'
        r'diagnostyka|czyszczenie|kontrola|uszczelnienie|wymiana|demontaż|ponowny montaż|'
        r'ремонт|выполненные работы|что (?:сделали|было сделано|включал сервис)|'
        r'диагностика|очистка|проверка|герметизация|замена|демонтаж|монтаж|'
        r'repair|work performed|maintenance performed|what we did|scope of work|'
        r'(?:power supply|electronics) (?:unit )?repair|dismantling|reinstalling|'
        r'cooling system inspection|internal cleaning|(?:laser diode )?power verification|handpiece housing sealing)',
        re.I),
    'result': re.compile(r'^(?:rezultat|wynik|efekt|uruchomienie i sprawdzenie|'
                         r'результат|итог|запуск и проверка|(?:service )?result|'
                         r'outcome|start-up and post-repair checks)', re.I),
}
# In unlabelled prose, require wording that states a fact about the particular job.
EVIDENCE = {
    'fault': re.compile(
        r'\b(?:zgłosił\w*|usterk[ąęai] (?:był\w*|dotyczył\w*)|problem (?:dotyczył|polegał)|problemem był\w*|'
        r'(?:stwierdzono|wykryto|zauważono) (?:awari\w*|wyciek\w*|uszkodz\w*)|'
        r'(?:заявил\w*|сообщил\w*) (?:об? |что )|проблема (?:касалась|заключалась)|'
        r'(?:обнаружили|выявили) (?:неисправност\w*|утечк\w*|повреждени\w*)|'
        r'reported|the (?:fault|problem) (?:concerned|was|involved)|after discovering (?:a |an )?(?:coolant )?leak|'
        r'(?:found|identified|detected) (?:a |an |the )?(?:leak|fault|damag\w*))\b', re.I),
    'performed_work': re.compile(
        r'\b(?:wymieniliśmy|wymieniono|sprawdziliśmy|sprawdzono|oczyszczono|oczyściliśmy|'
        r'uszczelniono|przeprowadziliśmy|wykonaliśmy|wykonano|naprawiliśmy|naprawiono|'
        r'заменили|очистили|проверили|осмотрели|выполнили|провели|восстановили|'
        r'замен[её]н[аы]?|выполнен[аы]?|проверен[аы]?|'
        r'(?:we|(?:our |the )?technicians) (?:also )?(?:began|carried out|checked|cleaned|diagnosed|inspected|repaired|'
        r'reinstalled|replaced|sealed|tested|renewed|removed|performed)|the next step was to clean|'
        r'(?:was|were) (?:replaced|checked|cleaned|sealed|installed|inspected|tested|completed|drained))\b',
        re.I),
    'result': re.compile(
        r'\b(?:przywrócono|przywróciliśmy|odzyskał\w*|wrócił\w* do|'
        r'działa (?:prawidłowo|stabilnie)|(?:zakończono|zakończyliśmy) (?:serwis|naprawę)|'
        r'(?:sprawdzono|sprawdziliśmy) (?:aparat|urządzenie|działanie)|'
        r'восстановил\w*|восстановлен\w*|работает (?:нормально|стабильно|исправно)|'
        r'вернул\w* в (?:работу|эксплуатацию)|'
        r'returned to (?:service|operation)|resumed (?:operation|normal)|'
        r'(?:was|were) (?:restored|checked after|checked and confirmed|completed|tested after)|'
        r'we started .+ and checked|(?:is|was) ready for (?:use|operation)|gotow\w* do pracy|готов\w* к работе|operated (?:correctly|normally)|passed (?:the )?test)\b',
        re.I),
}
QUALIFIED = re.compile(
    r'^(?:if |when |why |what |how |regular |scheduled maintenance helps|over time|'
    r'jeżeli |jeśli |gdy |dlaczego |jak |regularn\w* |'
    r'если |когда |почему |как |регулярн\w* )|\b(?:can|may|could|może|mogą|может|могут)\s',
    re.I,
)
ORIGIN = re.compile(r'\b(?:klient\w* z|customer from|клиент\w* из)\b', re.I)
SERVICE_LOCATION = re.compile(
    r'\b(?:warsztat\w*|prace|wizyta|serwis\w*|napraw\w*|wykonan\w*|'
    r'мастерск\w*|сервис\w*|ремонт\w*|выезд\w*|провед\w*|'
    r'workshop|on-site|servic\w*|repair\w*|maintenance|technician\w*|travelled)\b', re.I)

# Patterns are matched as whole words after accent folding, including in route slugs.
CITIES = (
    (('Wrocław', 'Вроцлав', 'Wrocław'), r'wroclaw(?:ia|iu)?|вроцлав[аеу]?' ),
    (('Warszawa', 'Варшава', 'Warsaw'), r'warszaw(?:a|ie|y|e)|warsaw|варшав[аеуы]'),
    (('Poznań', 'Познань', 'Poznań'), r'poznan(?:ia|iu)?|познан[ьи]'),
    (('Legnica', 'Легница', 'Legnica'), r'legnic[aye]|legnicy|легниц[аеуы]'),
    (('Gliwice', 'Гливице', 'Gliwice'), r'gliwic(?:e|ach|)|гливиц(?:е|ах)'),
    (('Lubin', 'Любин', 'Lubin'), r'lubin(?:a|ie)?|люб[иі]н[аеу]?'),
    (('Lublin', 'Люблин', 'Lublin'), r'lublin(?:a|ie)?|люблин[аеу]?'),
    (('Zielona Góra', 'Зелёна-Гура', 'Zielona Góra'), r'zielon(?:a|ej)[ -]gor(?:a|ze|y)|зелен[ао][ -]гур[аеуы]'),
    (('Świdnica', 'Свидница', 'Świdnica'), r'swidnic[aye]|свидниц[аеуы]'),
    (('Kraków', 'Краков', 'Kraków'), r'krakow(?:a|ie)?|cracow|краков[аеу]?'),
    (('Katowice', 'Катовице', 'Katowice'), r'katowic(?:e|ach)?|катовиц(?:е|ах)'),
    (('Łódź', 'Лодзь', 'Łódź'), r'lodz(?:i)?|лодз[ьи]'),
    (('Gdańsk', 'Гданьск', 'Gdańsk'), r'gdansk(?:a|u)?|гданьск[аеу]?'),
    (('Praha', 'Прага', 'Prague'), r'prah[aeuy]|prag[aiu]|prague|праг[аеуы]'),
    (('Görlitz', 'Гёрлиц', 'Görlitz'), r'gorlitz|герлиц[аеу]?'),
    (('Oleśnica', 'Олесница', 'Oleśnica'), r'olesnic[aye]|олесниц[аеуы]'),
)


def technical_nodes(root):
    """Prune entire presentation subtrees before selecting technical evidence."""
    for child in root.children:
        classes = child.attrs.get('class', '').split()
        if (child.tag in EXCLUDED_TAGS or 'hidden' in child.attrs or child.attrs.get('aria-hidden') == 'true'
                or EXCLUDED_CLASSES.intersection(classes)
                or ('contact-card' in classes and 'price-card' not in classes)
                or any(re.search(r'(?:^|[-_])(?:cta|advert|related)(?:[-_]|$)', c) for c in classes)):
            continue
        if child.tag == 'section':
            heading = next(child.all('h2'), None)
            if heading and EXCLUDED_HEADING.search(heading.text()):
                continue
        yield child
        yield from technical_nodes(child)


def clean_text(text):
    return not PROMO.search(text) and bool(text.strip())


def facts(nodes):
    values = {}
    for node in nodes:
        if node.has('case-info__item'):
            label = next((x.text() for x in node.all('span')), '')
            value = next((x.text() for x in node.all('strong')), '')
            if label and value:
                values[label.casefold().strip(': ')] = value
    return values


def field(values, labels):
    return next((values[k] for k in labels if k in values), None)


def literals(value):
    if isinstance(value, str):
        return [value] if clean_text(value) else []
    if isinstance(value, list):
        return [text for item in value for text in literals(item)]
    return []


def summary_sources(root, page):
    hero = next(root.all('header'), None)
    if hero:
        yield from (n.text() for n in hero.all('p') if n.has('case-hero__lead'))
    yield page['meta'].get('description', '')
    yield page['title']


def city_matches(text):
    folded = ''.join(c for c in unicodedata.normalize('NFKD', text.casefold().replace('ł', 'l'))
                     if not unicodedata.combining(c))
    return {names for names, pattern in CITIES if re.search(r'(?<!\w)(?:' + pattern + r')(?!\w)', folded)}


def location_name(value):
    if isinstance(value, dict):
        address = value.get('address', {})
        return (address.get('addressLocality') if isinstance(address, dict) else None) or value.get('name')
    return value


def case_city(meta, info, root, page, paragraphs):
    explicit = location_name(meta.get('contentLocation') or meta.get('location') or meta.get('city'))
    explicit = explicit or field(info, FIELD_LABELS['city'])
    origin = [value for value in (explicit, page['title']) if isinstance(value, str) and ORIGIN.search(value)]
    origin_cities = set().union(*(city_matches(value) for value in origin))
    if isinstance(explicit, str) and not ORIGIN.search(explicit):
        found = city_matches(explicit)
        if len(found) == 1:
            return found.pop()
        if not found and explicit == explicit.split(',')[0] and len(explicit.split()) <= 3:
            return explicit

    # An address of the customer does not establish a workshop location.
    for source in (paragraphs[:8], list(summary_sources(root, page))):
        found = set()
        for text in source:
            if clean_text(text) and SERVICE_LOCATION.search(text) and not ORIGIN.search(text):
                found.update(city_matches(text) - origin_cities)
        if len(found) == 1:
            return found.pop()
        if found:
            return None
    if origin or re.search(r'prague-customer|klient-praga', page['canonical']):
        return None
    found = city_matches(urlsplit(page['canonical']).path.rsplit('/', 2)[-2])
    return found.pop() if len(found) == 1 else None


def sentences(text):
    return re.split(r'(?<=[.!?])\s+(?=[A-ZĄĆĘŁŃÓŚŹŻА-ЯЁ])', text)


def evidence(texts, key):
    return [
        sentence for text in texts for sentence in sentences(text)
        if clean_text(sentence) and not QUALIFIED.search(sentence) and EVIDENCE[key].search(sentence)
    ]


def marked_content(nodes, key):
    allowed = set(nodes)
    selected = []
    for heading in nodes:
        if heading.tag not in ('h2', 'h3') or not SECTION[key].search(heading.text()):
            continue
        siblings = heading.parent.children
        for sibling in siblings[siblings.index(heading) + 1:]:
            if sibling.tag in ('h2', 'h3'):
                break
            if sibling not in allowed:
                continue
            if sibling.tag in ('ul', 'ol'):
                selected.extend(n.text() for n in sibling.all('li') if n in allowed and clean_text(n.text()))
            elif sibling.tag == 'p':
                supported = evidence([sibling.text()], key)
                if supported:
                    selected.extend(supported)
                elif (key == 'fault' and not selected and not QUALIFIED.search(sibling.text())
                      and not re.match(r'^(?:od czego|where we|с чего)', heading.text(), re.I)):
                    selected.extend(s for s in sentences(sibling.text()) if clean_text(s))
    return selected


def catalog_case(page, meta, excerpts):
    root = next(n for n in page['tags'] if n.tag == 'main')
    nodes = list(technical_nodes(root))
    info = facts(nodes)
    confirmed = defaultdict(list)
    withheld = set()
    for node in nodes:
        if key := node.attrs.get('data-case-field'):
            confirmed[key].extend(literals(node.text()))
        withheld.update(node.attrs.get('data-case-unknown', '').split())
    paragraphs = [n.text() for n in nodes if n.tag == 'p' and clean_text(n.text())]
    location = confirmed.get('city')
    if location:
        meta = {**meta, 'contentLocation': location[0]}
    case = {
        'city': case_city(meta, info, root, page, paragraphs),
        'equipment_type': field(info, ('urządzenie', 'typ urządzenia', 'оборудование', 'тип оборудования', 'equipment', 'equipment type', 'device')),
        'equipment': meta.get('about') or None,
    }
    if country := root.attrs.get('data-case-country'):
        case['country'] = country
    for key in ('service_case_id', 'service_date', 'brand', 'manufacturer', 'region', 'service_type',
                'equipment_supplier', 'service_provider', 'repair_status', 'completion_date', 'response_time_minutes',
                'diagnostics_time_minutes', 'initial_visit_minutes', 'pulse_failure_range', 'pcb',
                'damaged_components_count', 'suspected_component', 'cooling_leak'):
        if value := root.attrs.get('data-case-' + key.replace('_', '-')):
            case[key] = int(value) if key in {'response_time_minutes', 'diagnostics_time_minutes', 'initial_visit_minutes', 'damaged_components_count'} else value
    if months := root.attrs.get('data-case-operating-period-months'):
        case['operating_period_months'] = int(months)
    if reported := root.attrs.get('data-case-major-faults-reported'):
        case['major_faults_reported'] = reported == 'true'
    if feedback := confirmed.get('customer_feedback'):
        case['customer_feedback'] = feedback[0]
    for key in ('equipment_type', 'model', 'error_code'):
        if confirmed.get(key):
            case[key] = confirmed[key][0]
    if confirmed.get('cause_summary'):
        case['cause'] = '. '.join(confirmed['cause_summary'] + confirmed.get('cause_context', []))
    replacement = next((n.attrs['data-case-heating-elements-replaced'] for n in nodes
                        if 'data-case-heating-elements-replaced' in n.attrs), None)
    if replacement is not None:
        case['heating_elements_replaced'] = replacement == 'true'
    amounts = {n.attrs['data-case-cost']: int(n.attrs['value']) for n in nodes
               if n.tag == 'data' and 'data-case-cost' in n.attrs}
    if amounts:
        case['service_provider'] = 'Laser Tech Service'
        if 'repair_cost' in amounts:
            case['repair_cost'] = dict(amount=amounts['repair_cost'], currency='PLN', status='actual_completed_repair')
        if 'authorised_repair_quote' in amounts:
            case['authorised_repair_quote'] = dict(amount=amounts['authorised_repair_quote'], currency='PLN',
                                                   source='customer_reported', independently_verified=False)
        if 'new_equipment_price' in amounts:
            case['new_equipment_price'] = dict(amount=amounts['new_equipment_price'], currency='PLN', approximate=True)
        for key, compared in (('savings_vs_reported_quote', 'authorised_repair_quote'),
                              ('savings_vs_new_equipment', 'new_equipment_price')):
            if 'repair_cost' in amounts and compared in amounts:
                saving = amounts[compared] - amounts['repair_cost']
                case[key] = dict(amount=saving, currency='PLN', percentage=round(saving / amounts[compared] * 100, 2))
    for key, limit in (('fault', 3), ('performed_work', 12), ('result', 4)):
        if key in withheld or (key == 'fault' and confirmed.get('maintenance_reason')):
            case[key] = []
            continue
        if confirmed.get(key):
            case[key] = list(dict.fromkeys(confirmed[key]))
            continue
        explicit = literals(meta.get(key)) or literals(field(info, FIELD_LABELS[key]))
        if key == 'fault':
            explicit = explicit or literals(excerpts.get('symptom'))
        elif key == 'result':
            explicit = explicit or literals(excerpts.get('result'))
        marked = marked_content(nodes, key)
        if key == 'performed_work':
            marked += [n.text() for node in nodes if node.has('case-service-list')
                       for n in node.all('li') if n in nodes and clean_text(n.text())]
        values = explicit or marked or evidence(paragraphs, key) or evidence(summary_sources(root, page), key)
        case[key] = list(dict.fromkeys(values))[:limit]
    return case


def localized_excerpts(path, pages):
    """Join editorial service excerpts through the case translation registry."""
    groups = {urlsplit(p['canonical']).path: p['group_id'] for p in pages if p['kind'] == 'case'}
    result = defaultdict(dict)
    for service in json.loads(path.read_text()).values():
        for case in service.get('cases', []):
            matched = {groups[url] for url in case['pages'].values() if url in groups}
            if len(matched) == 1:
                group = matched.pop()
                for lang, content in case['content'].items():
                    result[group].setdefault(lang, {}).update(content)
    return result


def sync_cities(groups):
    for entries in groups.values():
        confirmed = {r['city'] for r in entries if r['city']}
        for record in entries:
            city = record['city'] or (next(iter(confirmed)) if len(confirmed) == 1 else None)
            if isinstance(city, tuple):
                record['city'] = city[('pl', 'ru', 'en').index(record['language'])]
            elif city:
                record['city'] = city
