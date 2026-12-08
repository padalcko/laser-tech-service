# Laser Tech Service publication contract

Кожна нова сторінка Laser Tech Service повинна автоматично включатися до production build без ручного редагування списків файлів.

- Edit source HTML outside `dist/`, or the corresponding generator/data in `scripts/` and `content/`. Never edit `dist/` as source.
- Public HTML routes are discovered recursively outside private directories. PL lives at the root; RU under `ru/`; EN under `en/`. New nested route directories require no packaging list changes. Put photos with public assets or alongside the page.
- `scripts/public_site.py` defines public file types and private directory exclusions. Do not publish secrets, development configuration, reports, or repository documentation. Do not add another build mechanism.
- `scripts/site-locales.json` owns curated translation groups and generated AI resources, not the publication inventory. Do not invent translations. New standalone HTML is packaged automatically; self-canonical indexable pages are automatically added to the built sitemap, using their existing hreflang only. Curated AI/translation-group participation still uses the existing content registry.
- `dist/` is ignored and untracked in Git. Netlify builds from source with `npm run build`, publishing `dist`. Keep that single deployment path; GitHub Actions validates but never deploys.
- Preserve design, content, navigation, SEO, analytics and consent integrations. Packaging preserves HTML and asset bytes.
- Inspect the production build's `reports/dist-validation.json` and confirm every new route is present. Report local checks separately from remote CI and actual Netlify deployment.

## Repository Hygiene and Build Policy

- Do not create implementation reports, audit reports, screenshots, temporary JSON files or task-specific documentation unless explicitly requested.
- Do not create dedicated test scripts for individual blog articles or case studies.
- Reuse existing generators, components and shared validation scripts.
- Store temporary working files outside the repository.
- Do not commit generated reports, Python caches, browser test artifacts or the dist directory.
- Keep permanent project documentation in AGENTS.md and docs/DESIGN_SYSTEM.md.
- For ordinary content updates and new publications, run npm run build once.
- Do not repeat validate-dist.py after a successful production build because it is already included in build-site.py.
- Run browser tests only for components affected by the current task.
- Run test-publication.py only when the publication pipeline has changed.
- Never perform a full-site audit without explicit user permission.
- Do not introduce new dependencies, generators or permanent technical files without a justified architectural requirement.
- Preserve all public routes, language versions, SEO metadata, structured data, AI resources and existing design components.
- Do not commit, push or deploy without explicit user permission.

## Еталон оформлення реалізацій

- Єдиний еталон для всіх нових реалізацій PL/RU/EN — `ru/realizacje/przeglad-serwis-pharaon-1470-wroclaw/index.html` (Pharaon 1470).
- Повторювати структуру, компоненти, CSS-класи, відступи, оформлення галереї, блоку технічної інформації та стандартного CTA еталона. Зберігати власні тексти й фотографії реалізації.
- Авторські підписи, рекламні блоки партнерів та окремі списки SEO-посилань додавати в реалізації лише за прямою вказівкою користувача.

## Shared blog and case card standard (PL/RU/EN)

- Never include photos or thumbnails in blog article cards in PL, RU or EN. Blog article cards are text-only.
- Every blog/case card, including About and service-page excerpts, uses the shared `lts-card` component in `css/publication-cards.css`. `scripts/build-publication-cards.py` discovers and normalizes all public cards during the existing build, after content generators. Do not add per-card geometry or locale-specific style fixes.
- Keep card headings at the shared 20px / 1.4 typography with a three-line reserved block. Write concise, meaningful card-only titles in `scripts/publication-card-titles.json` when needed; do not truncate with ellipsis or hide text. Never alter article H1, body, SEO/GEO, metadata or URLs to fit a card.
- Preserve the existing brand, original photos and complete descriptions. Shared grid/subgrid tracks align images, categories, titles and descriptions; cards have equal height per row and CTA controls align at the bottom. Service excerpt cards share the same component with their existing symptom/cause/result rows.
- Every CTA must have visible, localized text and a valid destination; an arrow alone is invalid. Check Primelase and all other cards, not only recent publications.
- When a task affects publication cards, verify the affected layouts on desktop, tablet and mobile. Titles must actually fit within three lines without clipping; check row alignment, photos, CTA visibility and horizontal overflow. Keep short titles separate from full article titles.

### Mandatory UI and Design System Rules

All new pages, blog articles, case studies and interactive components must follow the existing Laser Tech Service design system.

Before implementing any visual component, read docs/DESIGN_SYSTEM.md and inspect the relevant existing reusable component.

Existing visual patterns and shared CSS classes are the primary source of truth.

The following rules are mandatory:

1. Never introduce an independent visual style inside an existing page.
2. Never place a light-themed component inside a dark-themed article unless explicitly requested.
3. Never introduce arbitrary colors, typography, spacing, shadows or border radii when existing design tokens are available.
4. Always reuse existing buttons, CTA components, tables, forms and layout patterns.
5. Calculators, checklists, quizzes, charts and interactive tools must inherit the visual theme of their parent page.
6. All language versions must share the same component structure and styles.
7. Do not duplicate component CSS across articles or language versions.
8. Do not introduce inline styling for new components.
9. New reusable UI patterns must be documented in the design system.
10. Maintain readable text contrast and accessible interactive controls.
11. Preserve consistent component widths and alignment.
12. Use compact spacing and avoid unnecessary vertical whitespace.
13. Ensure long translated text can wrap without breaking the layout.
14. Preserve the existing responsive design.
15. Do not create alternative CTA designs inside individual articles.
16. Do not redesign unrelated pages or components without explicit instructions.
17. Do not add developer instructions, placeholders or TODO text to published content.
18. If a design decision is not explicitly specified, follow the nearest existing approved component.
19. If an individual task conflicts with the existing design system, follow explicit user instructions and report the exception.
20. Do not perform full-site audits or unrelated visual refactoring as part of article integration.

The design system is a permanent project requirement, not an optional recommendation.

### Mandatory Editorial Link Styling

Laser Tech Service uses two distinct editorial link patterns: inline links and resource links.

1. Inline links inside paragraphs, sentences, tables, FAQ answers and ordinary editorial content must never display globe icons or decorative external-link icons.

2. Inline links must preserve the existing brand color, underline, hover state and focus state.

3. Links in dedicated resource lists, official sources, references, bibliographies, useful links and additional resource sections must display the existing Laser Tech Service globe icon before the link text.

4. Link appearance is determined by its editorial context, not by whether the destination is internal or external.

5. Never add globe icons globally to all article links.

6. Always reuse the shared resource-list component when creating dedicated lists of links.

7. Multiline resource links must use consistent hanging indentation, with subsequent lines aligned to the link text rather than the icon.

8. Use the existing SVG globe icon. Do not use emoji or alternative icon styles.

9. All PL, RU and EN versions must share identical link components and styling.

10. Navigation, breadcrumbs, CTA buttons, cards, header and footer links must retain their existing approved design.

11. Visual link styling must not alter destination URLs or SEO-related link attributes.

12. These rules apply to all future blog articles, case studies and editorial pages.

These rules are mandatory and must be followed whenever new editorial content is integrated.

## Error Codes Knowledge Base

- Нові записи додавайте до єдиної бази `content/error-codes.json`. Для відомих кодів зазначайте виробника й точну модель. Загальні повідомлення позначайте окремим типом.
- Підтверджуйте кожний цифровий код документацією конкретної моделі. Не переносіть коди між моделями без джерела. Зазначайте редакцію документа та розділ або сторінку, якщо їх встановлено.
- Позначайте підтверджені ремонти окремим типом джерела й посилайтеся на опубліковану реалізацію. Нові реалізації можуть доповнювати базу, якщо в них підтверджено повідомлення про помилку.
- Розрізняйте можливі причини і встановлені несправності. Не публікуйте інструкцій з обходу захисних систем.
- Локалізуйте кожний запис польською, російською й англійською. Зберігайте його ідентифікатор, щоб існуючі посилання на якір продовжували діяти.
- Штатна збірка включає записи до статичного HTML і формує з нього Markdown та AI-ресурси. Статистика і списки фільтрів обчислюються із записів. Змінюйте дату оновлення в базі після фактичної зміни опублікованих даних.

## AI-ready Content Generation

- Генеруйте AI-файли з канонічного HTML, чинного реєстру маршрутів і спільних структурованих джерел. Виправляйте генератор або джерело замість ручного редагування згенерованих файлів.
- Виключайте CTA, контакти, форми, рекламу, навігацію та службові блоки з технічних полів. Дані реалізації мають описувати фактичне місце виконання робіт, причину звернення, виконані роботи й результат, якщо ці відомості підтверджено. Невідомі значення залишайте порожніми.
- Узгоджуйте зміст локалізацій за чинним ID групи перекладів. Використовуйте однакову технічну термінологію й однакові семантичні зв’язки з послугами у PL, RU та EN. Зберігайте оригінальні назви моделей, повідомлення, коди, URL та ID.
- Формуйте `related_services` для нових статей, якщо є релевантні послуги. Використовуйте тільки чинні стабільні ID.
- Зберігайте пряме посилання на `ai-catalog.json` у `llms.txt`. Штатна збірка повинна відтворювати всі ці правила. Повторна генерація AI-файлів не змінює дати публікації або оновлення матеріалів.
- Визначайте дату публікації під час створення реалізації. Для старих сторінок без підтвердженої дати використовуйте перше додавання саме цього матеріалу до локальної Git-історії, перевіряючи перейменування й копії шаблонів. Дата публікації не є датою ремонту.
- Для планового ТО вказуйте причину звернення без вигаданої несправності. Задоволеність клієнта належить до видимого опису, а технічний результат має містити перевірений підсумок або факт завершення робіт. Не додавайте непідтверджених вимірювань і висновків щодо безпечності.
- Для доповнення викладених фактів використовуйте чинний еталон Pharaon 1470 і видимі позначені факти в реалізації. Авторські підписи й рекламні блоки LTS Market у реалізації не додавайте.
