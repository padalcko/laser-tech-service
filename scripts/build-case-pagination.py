#!/usr/bin/env python3
"""Split the existing ordered case catalogs; recover all cards on subsequent builds."""
import json, re, math, unicodedata, importlib.util
from hashlib import sha256
from html import escape
from public_site import ROOT, BASE, public_files
from pathlib import Path
import site_locales
SIZE=12
ROUTES={'pl':'/realizacje/','ru':'/ru/realizacje/','en':'/en/case-studies/'}
CARD=re.compile(r'<article\b[^>]*class="[^"]*\brealizacja-card\b[^"]*"[^>]*>.*?</article>',re.S)
BLOCK=re.compile(r'<!-- case-catalog-extra:start -->.*?<!-- case-catalog-extra:end -->',re.S)
FAQ={
'pl': [('Ile kosztuje naprawa lasera kosmetycznego?','Koszt zależy od usterki i zakresu prac. W realizacjach podajemy udokumentowane lub szacunkowe koszty prac.'),('Czy cena obejmuje części i dojazd?','Nie. Podane ceny prac nie obejmują części zamiennych ani dojazdu serwisanta.'),('Jak długo trwa naprawa?','Standardowy szacunkowy czas realizacji to jeden dzień. Rzeczywisty czas zależy od usterki i dostępności części.'),('Jaką gwarancję otrzymam?','Warunki zależą od zakresu prac, pochodzenia części i sposobu montażu.'),('Czy oferujecie serwis z dojazdem?','Tak. Serwisujemy urządzenia w warsztacie we Wrocławiu oraz z dojazdem na terenie Polski. Realizowaliśmy także zlecenia w Czechach i Niemczech.')],
'ru': [('Сколько стоит ремонт косметологического лазера?','Стоимость зависит от неисправности и объёма работ. В каталоге указаны подтверждённые или расчётные цены работ.'),('Включены ли запчасти и выезд?','Нет. Указанная стоимость работ не включает запчасти и выезд специалиста.'),('Сколько длится ремонт?','Стандартный ориентировочный срок — один день. Фактический срок зависит от неисправности и наличия деталей.'),('Какая гарантия предоставляется?','Условия зависят от объёма работ, источника детали и способа её установки.'),('Есть ли выездной сервис?','Да. Мы работаем в мастерской во Вроцлаве и выезжаем по Польше. Также выполняли работы в Чехии и Германии.')],
'en': [('How much does cosmetic laser repair cost?','Cost depends on the fault and scope of work. Case studies show documented or estimated labour costs.'),('Are parts and travel included?','No. Listed labour costs exclude spare parts and technician travel.'),('How long does repair take?','The standard estimated duration is one day. Actual duration depends on the fault and parts availability.'),('What warranty is provided?','Terms depend on the work, part source and installation.'),('Do you offer on-site service?','Yes. We operate a workshop in Wrocław and provide on-site service across Poland. We have also completed work in Czechia and Germany.')]}
LABELS={'pl':('Strona','Urządzenie','Miasto','Wszystkie urządzenia','Wyczyść filtry','Najczęściej zadawane pytania','Do 12 mies.','Szczegóły zależą od zakresu prac i części.','Brak wyników','Nie udało się pobrać realizacji.','Znaleziono: ','Ładowanie realizacji…','Wszystkie miasta','Warunki gwarancji'),'ru':('Страница','Оборудование','Город','Все устройства','Сбросить фильтры','Частые вопросы','До 12 мес.','Подробности зависят от работ и деталей.','Нет результатов','Не удалось загрузить реализации.','Найдено: ','Загрузка реализаций…','Все города','Условия гарантии'),'en':('Page','Equipment','City','All devices','Clear filters','Frequently asked questions','Up to 12 months','Details depend on the work and parts.','No results','Could not load case studies.','Found: ','Loading case studies…','All cities','Warranty Terms')}
CATEGORIES={'diode_laser':('Lasery diodowe','Диодные лазеры','Diode lasers'),'co2_laser':('Lasery CO₂','Лазеры CO₂','CO₂ lasers'),'nd_yag_laser':('Lasery Nd:YAG','Лазеры Nd:YAG','Nd:YAG lasers'),'picosecond_laser':('Lasery pikosekundowe','Пикосекундные лазеры','Picosecond lasers'),'ipl_elight':('IPL / E-Light','IPL / E-Light','IPL / E-Light'),'rf_vacuum':('RF / Vacuum','RF / Vacuum','RF / Vacuum'),'hifu':('HIFU','HIFU','HIFU'),'autoclave':('Autoklawy','Автоклавы','Autoclaves'),'other_equipment':('Pozostałe urządzenia','Прочее оборудование','Other equipment')}
def path(url): return ROOT/url.strip('/')/'index.html'
def url(lang,n): return ROUTES[lang]+(f'page/{n}/' if n>1 else '')
def schema(data): return '<script type="application/ld+json" data-case-catalog="true">'+json.dumps({'@context':'https://schema.org',**data},ensure_ascii=False).replace('</','<\\/')+'</script>'
def href(card):
    links=re.findall(r'<a\b[^>]*>',card)
    for link in links:
        if 'lts-card__cta' in link or 'realizacja-card__link' in link:
            return re.search(r'href="([^"]+)"',link)[1]
    raise ValueError('Missing case CTA')
def sort_key(value):
    value=unicodedata.normalize('NFKD',value.casefold())
    value=value.replace('ł','l')
    return ''.join(char for char in value if not unicodedata.combining(char))
def attribute(card,name):
    match=re.search(r'\b'+re.escape(name)+r'="([^"]*)"',card)
    return match[1] if match else ''
def set_card_filters(card,category,city):
    opening=re.match(r'<article\b[^>]*>',card)
    if not opening: raise ValueError('Missing case article opening tag')
    attrs=opening[0]
    for name,value in (('data-equipment-category',category),('data-city',city or '')):
        encoded=escape(value,quote=True)
        if re.search(r'\b'+name+r'="[^"]*"',attrs):
            attrs=re.sub(r'\b'+name+r'="[^"]*"',name+'="'+encoded+'"',attrs)
        else: attrs=attrs[:-1]+' '+name+'="'+encoded+'">'
    return attrs+card[opening.end():]
def run():
    map_path = 'img/case-map.svg'
    map_version = sha256((ROOT / map_path).read_bytes()).hexdigest()[:16]
    map_url = f'/{map_path}?v={map_version}'
    regpath=ROOT/'scripts/site-locales.json'; reg=json.loads(regpath.read_text()); reg['pages']=[g for g in reg['pages'] if not g['id'].startswith('case-catalog-page-')]
    spec=importlib.util.spec_from_file_location('publication_cards',ROOT/'scripts/build-publication-cards.py');publication_cards=importlib.util.module_from_spec(spec);spec.loader.exec_module(publication_cards)
    details_for=publication_cards.case_details(public_files(ROOT))
    valid={r['url'] for g in reg['pages'] if g['type']=='case-study' for r in g['routes'].values() if r['status']=='published'}
    totals=set()
    for lang,base in ROUTES.items():
        source=path(base).read_text(); source=BLOCK.sub('',source); source=re.sub(r'<script type="application/ld\+json" data-case-catalog="true">.*?</script>','',source,flags=re.S)
        old=sorted(path(base).parent.glob('page/*/index.html'),key=lambda p:int(p.parent.name))
        cards={}
        for text in [source]+[p.read_text() for p in old]:
            for m in CARD.finditer(text):
                key=href(m[0]);
                if key in valid: cards.setdefault(key,m[0])
        assert set(cards)=={r['url'] for g in reg['pages'] if g['type']=='case-study' for l,r in g['routes'].items() if l==lang and r['status']=='published'}, ('Missing catalog cases',lang)
        items=list(cards.values()); total=math.ceil(len(items)/SIZE); totals.add(total)
        matches=list(CARD.finditer(source)); assert matches
        prefix=source[:matches[0].start()]; suffix=source[matches[-1].end():]
        # Insert filters before the grid, navigation immediately after it.
        prefix=re.sub(r'(<div class="realizacje-grid"[^>]*>)\s*$',r'\1',prefix)
        l=LABELS[lang]
        pages=[url(lang,n) for n in range(1,total+1)]
        inventory={}
        for group in reg['pages']:
            if group.get('type')!='case-study' or lang not in group.get('routes',{}): continue
            route=group['routes'][lang]
            if route.get('status')!='published': continue
            info=details_for(route['url'],lang)
            city=info.get('city') or group.get('case_facts',{}).get('service_city')
            if isinstance(city,tuple): city=city[('pl','ru','en').index(lang)]
            inventory[route['url']]={'category':info.get('equipment_category') or 'other_equipment','city':city}
        filter_records=[];category_ids=set();cities=set()
        for pos,card in enumerate(items):
            link=href(card);record=inventory.get(link)
            if record is None: raise ValueError(f'Case missing from localized registry: {lang} {link}')
            category=record['category'];city=record['city'] or attribute(card,'data-city') or None
            category_ids.add(category)
            if city: cities.add(city)
            filter_records.append({'href':link,'category':category,'city':city,'page':pos//SIZE+1})
        city_labels={}
        for city in sorted(cities,key=sort_key): city_labels.setdefault(sort_key(city),city)
        for record in filter_records:
            if record['city']: record['city']=city_labels[sort_key(record['city'])]
        for pos,record in enumerate(filter_records):
            items[pos]=set_card_filters(items[pos],record['category'],record['city'])
        cities=set(city_labels.values())
        category_options=''.join(f'<option value="{escape(key,quote=True)}">{escape(CATEGORIES[key][("pl","ru","en").index(lang)])}</option>' for key in CATEGORIES if key in category_ids)
        city_options=''.join(f'<option value="{escape(city,quote=True)}">{escape(city)}</option>' for city in sorted(cities,key=sort_key))
        controls=f'<div class="case-filters" hidden data-pages="{escape(json.dumps(pages),quote=True)}" data-empty="{escape(l[8])}" data-error="{escape(l[9])}" data-found="{escape(l[10],quote=True)}" data-loading="{escape(l[11],quote=True)}"><label>{l[1]} <select data-filter="category"><option value="">{l[3]}</option>{category_options}</select></label><label>{l[2]} <select data-filter="city"><option value="">{l[12]}</option>{city_options}</select></label><button type="button">{l[4]}</button><p role="status"></p></div>'
        filter_index='<script type="application/json" data-case-filter-index>'+json.dumps(filter_records,ensure_ascii=False,separators=(',',':')).replace('<','\\u003c')+'</script>'
        prefix=prefix.replace('<div class="realizacje-grid">','<!-- case-catalog-extra:start -->'+controls+filter_index+'<!-- case-catalog-extra:end --><div class="realizacje-grid">')
        for n in range(1,total+1):
            current=url(lang,n); subset=items[(n-1)*SIZE:n*SIZE]
            nav='<nav class="case-pagination" aria-label="'+l[0]+'">'+''.join(f'<a href="{u}"'+(' aria-current="page"' if u==current else '')+f'>{i}</a>' for i,u in enumerate(pages,1))+'</nav>'
            tail=re.sub(r'</div>',lambda m:m[0]+'<!-- case-catalog-extra:start -->'+nav+'<!-- case-catalog-extra:end -->',suffix,count=1)
            policy_url={'pl':'/warunki-gwarancji/','ru':'/ru/warunki-gwarancji/','en':'/en/warranty-terms/'}[lang]
            faq='<section class="container case-catalog-faq"><h2>'+l[5]+'</h2>'+''.join(f'<details><summary><h3>{escape(q)}</h3></summary><p>{escape(a)}</p></details>' for q,a in FAQ[lang])+f'<p><a href="{policy_url}">{escape(l[13])}</a></p></section>'
            if n==1: tail=tail.replace('</main>','<!-- case-catalog-extra:start -->'+faq+'<!-- case-catalog-extra:end --></main>',1)
            hero=prefix
            if n==1:
                alt={
                    'pl':'Mapa prac serwisowych Laser Tech Service w Polsce z centrum we Wrocławiu',
                    'ru':'Карта сервисных работ Laser Tech Service в Польше с центром во Вроцлаве',
                    'en':'Laser Tech Service work across Poland, with Wrocław as the service hub',
                }[lang]
                image=f'<!-- case-catalog-extra:start --><img class="case-map" src="{map_url}" width="540" height="510" alt="{alt}"><!-- case-catalog-extra:end -->'
                hero=re.sub(r'(<header class="realizacje-hero">.*?</div>)(\s*</div>\s*</header>)',
                            lambda m:m[1]+image+m[2],prefix,count=1,flags=re.S)
            text=hero+'\n'+'\n'.join(subset)+tail
            text=re.sub(r'<strong>3[–-]6 (?:mies\.|мес\.|months)</strong>\s*<span>.*?</span>',f'<strong>{l[6]}</strong><span>{l[7]}</span>',text,flags=re.S)
            if n>1:
                head,body=text.split('</head>',1)
                head=head.replace(BASE+base+'"',BASE+current+'"')
                head=re.sub(r'</title>',f' – {l[0]} {n}</title>',head,count=1)
                head=re.sub(r'(<meta\s+name="description"\s+content="[^"]*)"',rf'\1 {l[0]} {n}."',head,count=1)
                head=head.replace(BASE+base+'index.md',BASE+current+'index.md')
                head=re.sub(r'(<meta\s+(?:property="og:title"|name="twitter:title")\s+content="[^"]*)"',rf'\1 – {l[0]} {n}."',head)
                body=re.sub(r'(<h1\b[^>]*>)(.*?)(</h1>)',lambda m:m[1]+m[2]+f' – {l[0]} {n}'+m[3],body,count=1,flags=re.S)
                text=head+'</head>'+body
            data={'@type':'ItemList','numberOfItems':len(subset),'itemListElement':[{'@type':'ListItem','position':(n-1)*SIZE+i,'url':BASE+href(c)} for i,c in enumerate(subset,1)]}
            extra=schema(data)
            if n==1: extra+=schema({'@type':'FAQPage','mainEntity':[{'@type':'Question','name':q,'acceptedAnswer':{'@type':'Answer','text':a}} for q,a in FAQ[lang]]})
            text=text.replace('</head>',extra+'<!-- case-catalog-extra:start --><script defer src="/js/case-catalog.js"></script><!-- case-catalog-extra:end --></head>',1)
            p=path(current); p.parent.mkdir(parents=True,exist_ok=True); p.write_text(text)
        for p in old:
            if int(p.parent.name)>total:
                p.unlink(); p.with_suffix('.md').unlink(missing_ok=True)
        print(f'{lang}: {len(category_ids)} equipment categories, {len(cities)} cities, {len(filter_records)} filter records')
    assert len(totals)==1, 'Unequal language catalog sizes'
    for n in range(2,totals.pop()+1):
        reg['pages'].append({'id':f'case-catalog-page-{n}','type':'case-studies','x_default':url('pl',n),'routes':{l:{'url':url(l,n),'status':'published'} for l in ROUTES}})
    regpath.write_text(json.dumps(reg,ensure_ascii=False,indent=2)+'\n')
if __name__=='__main__': run()
