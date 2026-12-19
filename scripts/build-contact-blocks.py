#!/usr/bin/env python3
"""Render the shared four-card contact component on the localized home/contact pages."""
from pathlib import Path
import json
import re

ROOT = Path(__file__).resolve().parents[1]
PAGES = {
    'index.html': 'pl', 'kontakt/index.html': 'pl',
    'ru/index.html': 'ru', 'ru/kontakt/index.html': 'ru',
    'en/index.html': 'en', 'en/contact/index.html': 'en',
}
SCHEMA_PAGES = {**PAGES, 'uslugi/index.html':'pl', 'ru/uslugi/index.html':'ru', 'en/services/index.html':'en'}
LABELS = {
    'pl': ['Centrum serwisowe', 'Adres rejestrowy', 'Telefon i social media', 'E-mail', 'Zobacz na mapie', 'Odpowiadamy możliwie najszybciej', 'Polska'],
    'ru': ['Сервисный центр', 'Юридический адрес', 'Телефон и соцсети', 'Электронная почта', 'Посмотреть на карте', 'Отвечаем в ближайшее возможное время', 'Польша'],
    'en': ['Service centre', 'Registered office', 'Phone and social media', 'Email', 'View on map', 'We reply as soon as possible', 'Poland'],
}
MAPS = 'https://www.google.com/maps/search/?api=1&query=Rybacka+7+53-656+Wroclaw'
SOCIALS = [('WhatsApp', 'https://wa.me/48790402597', 'gold-whatsapp.svg'), ('Instagram', 'https://www.instagram.com/lasertech.service/', 'gold-instagram.svg'), ('Facebook', 'https://www.facebook.com/profile.php?id=61580851687389', 'gold-facebook.svg'), ('Telegram', 'https://t.me/lasertechservice', 'gold-telegram.svg')]
ICONS = [
    '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M20 10c0 5-8 12-8 12S4 15 4 10a8 8 0 1 1 16 0Z"/><circle cx="12" cy="10" r="2.5"/></svg>',
    '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M3 21h18M6 21V4h9v17M15 9h3v12M9 7h2M9 11h2M9 15h2"/></svg>',
    '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M22 16.92v3a2 2 0 0 1-2.18 2 19.79 19.79 0 0 1-8.63-3.07 19.5 19.5 0 0 1-6-6 19.79 19.79 0 0 1-3.07-8.67A2 2 0 0 1 4.11 2h3a2 2 0 0 1 2 1.72c.12.9.33 1.78.62 2.63a2 2 0 0 1-.45 2.11L8 9.73a16 16 0 0 0 6 6l1.27-1.27a2 2 0 0 1 2.11-.45c.85.29 1.73.5 2.63.62A2 2 0 0 1 22 16.92Z"/></svg>',
    '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="3" y="5" width="18" height="14" rx="2"/><path d="m3 7 9 6 9-6"/></svg>',
]

def cards(lang):
    centre, office, phone, email, map_label, reply, country = LABELS[lang]
    socials = ''.join(f'<a href="{url}" target="_blank" rel="noopener noreferrer" class="contact-card__secondary contact-card__social-link"><img class="contact-card__social-icon" src="/img/icons/{icon}" alt="" aria-hidden="true" width="20" height="20" />{name}</a>' for name, url, icon in SOCIALS)
    map_icon = '<svg class="contact-card__map-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="m3 6 6-3 6 3 6-3v15l-6 3-6-3-6 3V6Z"/><path d="M9 3v15M15 6v15"/></svg>'
    ext = '<svg class="contact-card__external-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M14 4h6v6M20 4l-9 9"/><path d="M18 13v6a1 1 0 0 1-1 1H5a1 1 0 0 1-1-1V7a1 1 0 0 1 1-1h6"/></svg>'
    data = [
        (centre, f'<address><span class="contact-card__primary">ul. Rybacka 7<br />53-656 Wrocław<br />{country}</span></address><a class="contact-card__map-link" href="tel:+48575254431"><img src="/img/icons/gold-phone.svg" alt="" aria-hidden="true" width="16" height="16" /><span>575 254 431</span></a><a class="contact-card__map-link" href="{MAPS}" target="_blank" rel="noopener noreferrer">{map_icon}<span>{map_label}</span>{ext}</a>'),
        (office, f'<address>ul. Marsz. Józefa Piłsudskiego 74 lok. 320<br />50-020 Wrocław<br />{country}</address>'),
        (phone, f'<a href="tel:+48790402597" class="contact-card__primary">+48 790 402 597</a>{socials}'),
        (email, f'<a href="mailto:service@lasertechservice.pl" class="contact-card__primary">service@lasertechservice.pl</a><span>{reply}</span>'),
    ]
    return '<div class="contact-grid">' + ''.join(f'<article class="contact-card"><div class="contact-card__icon" aria-hidden="true">{ICONS[i]}</div><div class="contact-card__content"><h3 class="contact-card__heading">{title}</h3>{body}</div></article>' for i, (title, body) in enumerate(data)) + '</div>'

for rel, lang in SCHEMA_PAGES.items():
    path = ROOT / rel
    text = path.read_text()
    if rel in PAGES:
        section = re.search(r'(<section\b(?=[^>]*\bcontact-section\b)[\s\S]*?</section>)', text)
        if not section:
            raise SystemExit(f'Contact section not found: {rel}')
        block = re.search(r'<div class="contact-grid">[\s\S]*?</div>\s*</div>', section.group(1))
        if not block:
            raise SystemExit(f'Contact grid not found: {rel}')
        replacement = cards(lang) + '\n      </div>'
        updated_section = section.group(1)[:block.start()] + replacement + section.group(1)[block.end():]
        text = text[:section.start()] + updated_section + text[section.end():]
    # Keep service location and registered office semantically distinct in LocalBusiness JSON-LD.
    def update_schema(match):
        raw = match.group(1)
        try:
            obj = json.loads(raw)
        except json.JSONDecodeError:
            return match.group(0)
        if obj.get('@type') != 'LocalBusiness':
            return match.group(0)
        obj['address'] = {'@type':'PostalAddress','streetAddress':'ul. Rybacka 7','addressLocality':'Wrocław','postalCode':'53-656','addressCountry':'PL'}
        obj['legalAddress'] = {'@type':'PostalAddress','streetAddress':'ul. Marsz. Józefa Piłsudskiego 74 lok. 320','addressLocality':'Wrocław','postalCode':'50-020','addressCountry':'PL'}
        obj.pop('branchOf', None)
        return '<script type="application/ld+json">\n' + json.dumps(obj, ensure_ascii=False, indent=2) + '\n</script>'
    text = re.sub(r'<script type="application/ld\+json">\s*(\{[\s\S]*?\})\s*</script>', update_schema, text, count=0)
    path.write_text(text)
