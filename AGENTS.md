# Laser Tech Service permanent project instructions

## Instruction authority

AGENTS.md is the permanent project instruction contract. Read and follow it before implementing any task. All mandatory requirements apply automatically, even when individual task prompts do not repeat them. Do not require the user to repeat permanent SEO, AEO, GEO, localization, publication, design or build requirements. Explicit task-specific user instructions take precedence.

## Token and credit efficiency

Основна мета агента — виконання конкретного завдання користувача з мінімально необхідним використанням токенів, кредитів, інструментів та обчислювальних ресурсів.

Не розширювати обсяг завдання самостійно.

Для контентних завдань, включно з публікацією статей, реалізацій, перекладів, фотографій, зміною метаданих, перелінкуванням та оновленням AI-артефактів, заборонено без прямої вказівки користувача:

- Виконувати повторні збірки без технічної необхідності.
- Запускати `npm run test:build`.
- Запускати `npm test`.
- Запускати lint.
- Запускати unit-тести.
- Запускати інтеграційні тести.
- Запускати E2E-тести.
- Створювати нові тести.
- Запускати SEO-валідатори.
- Запускати Lighthouse.
- Використовувати Playwright, Puppeteer або інші браузерні інструменти для перевірки сайту.
- Створювати скриншоти.
- Перевіряти сайт на різних розмірах екрана.
- Проводити повний аудит репозиторію.
- Проводити повний SEO/AEO/GEO-аудит.
- Повторно перевіряти незмінені файли та компоненти.
- Повторно аналізувати вже відому архітектуру проєкту.
- Проводити повторне дослідження семантики та конкурентів.
- Створювати допоміжні скрипти без необхідності.
- Створювати додаткові звіти.
- Встановлювати нові залежності.
- Виконувати рефакторинг, не пов'язаний із завданням.

Працювати виключно з файлами, необхідними для виконання поточного завдання.

Використовувати наявні компоненти, шаблони, реєстри та механізми генерації.

Необхідні контентні артефакти оновлювати через чинний механізм генерації в обов’язковій фінальній production-збірці. Не запускати окремо генератори, які вже виконує штатна збірка, та не дублювати операції.

Обов’язкова фінальна production-збірка є частиною виконання завдання, а не додатковим тестуванням. Її запуск не дозволяє додаткові тести, аудити або повторні збірки без технічної необхідності.

Автоматичне тестування залишити наявному GitHub Actions.

Не видаляти, не відключати, не послаблювати та не змінювати чинні тести, валідатори й CI/CD-процеси.

Локальні тести та додаткові перевірки виконувати лише за прямою вказівкою користувача.

Якщо виконання завдання неможливе без додаткової операції, що виходить за встановлені обмеження, коротко повідомити про блокер, а не розширювати завдання самостійно.

Цей розділ має пріоритет над загальними рекомендаціями щодо локального тестування, аудитів та перевірок у AGENTS.md.

## Laser Tech Service publication contract

Кожна нова сторінка Laser Tech Service повинна автоматично включатися до production build без ручного редагування списків файлів.

- Edit source HTML outside `dist/`, or the corresponding generator/data in `scripts/` and `content/`. Never edit `dist/` as source.
- Public HTML routes are discovered recursively outside private directories. PL lives at the root; RU under `ru/`; EN under `en/`. New nested route directories require no packaging list changes. Put photos with public assets or alongside the page.
- `scripts/public_site.py` defines public file types and private directory exclusions. Do not publish secrets, development configuration, reports, or repository documentation. Do not add another build mechanism.
- `scripts/site-locales.json` owns curated translation groups and generated AI resources, not the publication inventory. Register actual localized content; never declare nonexistent translations. New standalone HTML is packaged automatically; self-canonical indexable pages are automatically added to the built sitemap, using their existing hreflang only. Curated AI/translation-group participation still uses the existing content registry.
- `dist/` is ignored and untracked in Git. Netlify builds from source with `npm run build`, publishing `dist`. Keep that single deployment path; GitHub Actions validates but never deploys.
- Preserve design, content, navigation, SEO, analytics and consent integrations. Packaging preserves HTML and asset bytes.
- Rely on the production build's included publication validation. Inspect `reports/dist-validation.json` only to diagnose an actual error or when explicitly requested. Distinguish local build status from remote CI, actual Netlify deployment and indexing.

## Repository Hygiene and Production Build Policy

- Edit only required source files or existing generators, and update applicable existing content registries.
- Після завершення будь-яких змін у сайті, включно зі статтями, реалізаціями, перекладами, фотографіями, метаданими та перелінкуванням, обов’язково виконати одну фінальну production-збірку через штатну команду `npm run build`.
- `dist/` завжди має містити актуальну версію сайту. Завдання зі змінами, які впливають на готовий сайт, не завершене без успішної фінальної production-збірки. Окремий дозвіл користувача на цю збірку не потрібний.
- Never edit `dist/` as source or create a second build or deployment mechanism.
- Publication validation remains included in `build-site.py`; do not launch it separately or inspect generated validation reports without an explicit user request.
- Якщо фінальна збірка завершилася помилкою, усунути причину, пов’язану з поточними змінами, та повторити збірку. Не запускати додаткові перевірки чи повторні збірки після успішного завершення без технічної необхідності.
- Store necessary temporary working files outside the repository. Do not create task-specific documentation or temporary JSON reports.
- Do not commit generated reports, Python caches, browser artifacts or `dist/`.
- Keep permanent project documentation in AGENTS.md and docs/DESIGN_SYSTEM.md.
- Do not introduce new dependencies, generators or permanent technical files without a justified architectural requirement.
- Preserve all public routes, language versions, SEO metadata, structured data, AI resources and existing design components.
- Do not commit, push or deploy without explicit user permission.
- Existing GitHub Actions retains all mandatory build and test stages unchanged. The final production build is mandatory locally; additional test stages, including `npm run test:build`, require an explicit user request. Report only checks actually performed and distinguish source changes, local checks, remote CI, deployment and indexing. Git-based content dates require full checkout history (`fetch-depth: 0`); shallow history must not supply guessed lastmod dates.

## Mandatory localization

- All new public articles, case studies and standard service content must be available in Polish (PL), Russian (RU) and English (EN). Polish is the primary language.
- Use existing translation groups, route conventions and content registries. Maintain semantic consistency and the same component structure across versions.
- Localize metadata, headings, CTA, breadcrumbs, FAQ and editorial content. Preserve technical terminology, equipment model names, error codes, stable identifiers and confirmed repair facts.
- Never invent missing technical information. Do not create language versions explicitly excluded by the current task; reciprocal language references must point only to existing translations.

## Mandatory SEO and publication integration

Every new or modified public page must receive applicable SEO through the existing templates and generators:

- Unique localized title and meta description, one meaningful H1, logical H2/H3 hierarchy and semantic HTML.
- Self-referencing canonical for indexable pages, correct `lang`, reciprocal hreflang for existing translations using only `pl`, `ru`, `en` and `x-default`; x-default points to the corresponding published Polish page. Keep HTML and sitemap alternatives consistent; regional codes in other settings remain unchanged.
- Sitemap lastmod uses an explicit substantive content update, then publication date, then a verified substantive source-content change in Git. Never use build dates, generation dates or unverified file mtime; omit lastmod when no reliable date exists. Paginated case catalog lastmod is generated from its ItemList case dates and the latest case publication date that can change page composition.
- Internal editorial and case links point to the existing corresponding language version.
- Appropriate robots directives, Open Graph and Twitter Card metadata, localized breadcrumbs, meaningful internal links and descriptive alt attributes where images exist.
- Stable descriptive URLs, correct publication/modification dates and preservation of existing public routes.
- Automatic sitemap inclusion for eligible pages and participation in applicable localized catalogs, blog/case listings, existing RSS feeds, translation groups and internal publication references through existing sources and registries.

Preserve `robots.txt` and indexing policies. Do not manually maintain packaging inventories for automatically discovered routes, introduce another publication mechanism or manually edit generated sitemap files when the build produces them. Use the existing source inputs required by the current pipeline.

Do not introduce meta keywords, keyword stuffing, hidden SEO text, doorway pages or duplicate pages targeting the same search intent without a justified content requirement. Ordinary content integration does not require a separate SEO audit.

## Mandatory AEO

Structure informational and expert content for direct answers. Use direct answers immediately after relevant question headings, clear definitions, concise summaries, meaningful question-based headings, useful technical tables, structured lists, standalone explanatory paragraphs, relevant FAQ where appropriate and precise terminology. Answers must be understandable without unrelated sections.

Distinguish symptoms, possible causes, diagnostics, repairs and results. Do not add artificial FAQ questions to increase their number, unnecessarily duplicate information or publish developer instructions or SEO terminology in editorial content.

## Mandatory GEO and factual accuracy

Make new content suitable for retrieval, interpretation and citation by generative AI systems. Maintain clear, factual semantic relationships between Laser Tech Service, manufacturers, equipment models and technologies, technical symptoms, confirmed faults, diagnostic procedures, performed repairs, maintenance, technical results, relevant services, actual service locations and confirmed technical authors.

Distinguish confirmed facts, possible causes, manufacturer requirements, general maintenance recommendations, technical observations and actual repair results. Prioritize precise terminology and useful explanations. Never invent measurements, customer statements, certifications, manufacturer requirements or repair outcomes, or add arbitrary numerical claims without supporting information. Do not add competitor names, advertising or competitor links unless explicitly requested.

## Mandatory structured data

Use the existing JSON-LD architecture for every new or modified public page. Apply only relevant existing types, such as Organization, LocalBusiness, WebSite, WebPage, Service, Article/BlogPosting, Person, BreadcrumbList and FAQPage; do not add every type indiscriminately.

Use centralized author data and localized names (Oleksandr Padalko in PL/EN, Александр Падалко in RU), with one stable Person `@id` across languages. Use stable existing `@id` values and preserve relationships between author, publisher, organization, services and pages. Preserve existing organization and author entities without duplicates. Structured data must match visible content, including FAQPage questions and answers. Do not invent ratings, reviews, prices, author qualifications, images or service results. Reuse existing generators and shared components; ordinary publications require no separate structured-data audit.

## Image relevance and technical authenticity

- Усі фотографії повинні безпосередньо відповідати темі матеріалу, типу обладнання, технічному компоненту або описаному процесу.
- Заборонено використовувати фотографії іншого обладнання для ілюстрації конкретної технології, несправності або ремонту.
- Заборонено використовувати фотографії діодних лазерів для ілюстрації специфічної конструкції пікосекундних, CO₂, ND:YAG та IPL-систем і навпаки.
- Заборонено використовувати нерелевантні фотографії як умовні приклади.
- Заборонено використовувати випадкові фотографії з інших статей для заповнення шаблону.
- Заборонено використовувати нейтральні фотографії, декоративні заглушки та інші зображення, які не несуть інформаційної цінності для конкретного матеріалу.
- Заборонено вигадувати підписи, які намагаються виправдати використання нерелевантної фотографії.
- Заборонено створювати фіктивні фотографії виконаних ремонтів, діагностики, вимірювань або технічного обслуговування.
- ALT, caption, title та інші описи зображень повинні відповідати виключно їхньому фактичному змісту.
- SEO-оптимізація зображення не повинна суперечити його фактичному змісту.
- Не шукати та не генерувати нові зображення без відповідного завдання користувача.
- Якщо релевантної фотографії немає, публікувати матеріал без фотографії.
- Відсутність фотографії не є помилкою або блокером публікації.
- Не вигадувати реалізації, клієнтів, результати ремонтів, вимірювання, технічні характеристики, ціни, відгуки, статистику або інші фактичні відомості.

Правило поширюється на всі мовні версії та всі типи контенту:

- Blog.
- Realizacje.
- Usługi.
- Marki.
- Сторінки партнерів.
- Обкладинки.
- Картки матеріалів.
- Open Graph.
- Twitter Card.
- JSON-LD.
- Markdown.
- AI-каталоги.

Технічна достовірність має вищий пріоритет, ніж декоративне оформлення, SEO-ключі або заповнення шаблону.

**No image is better than a misleading image.**

## Mandatory editorial standards

Use the approved blog template with a meaningful H1, publication date, appropriate confirmed author, clear introduction, structured main content, relevant internal links, technical conclusions where appropriate, FAQ where useful and the standard localized CTA.

Do not require photographs for text-only articles, generate artificial repair photographs or add competitor advertising or unrelated partner promotion. Blog cards follow the text-only shared standard below. Preserve the editorial link patterns below.

## Еталон оформлення реалізацій

- Єдиний еталон для всіх нових реалізацій PL/RU/EN — `ru/realizacje/przeglad-serwis-pharaon-1470-wroclaw/index.html` (Pharaon 1470).
- Повторювати структуру, компоненти, CSS-класи, відступи, оформлення галереї, блоку технічної інформації та стандартного CTA еталона. Зберігати власні тексти, підтверджені факти ремонту та справжні фотографії реалізації. Не створювати альтернативних макетів. Дати публікації мають відповідати чинному спільному стандарту карток.
- Авторські підписи, рекламні блоки партнерів та окремі списки SEO-посилань додавати в реалізації лише за прямою вказівкою користувача.

## Blog card standard (PL/RU/EN)

- Blog cards are text-only; retain existing lts-card geometry, 20px/1.4 headings and three-line title reservation, complete descriptions and localized CTA. Use publication-card-titles.json for short titles.

## Case study card standard (PL/RU/EN)

- All case cards use lts-case-card via build-publication-cards.py and publication-cards.css; retain technical realizacja-card/service-case classes. White cards, 16:9 original images, overlay service/status badges, identity, heading, description, 2×2 facts, CTA and 12px price note. Grid 3/2/1, 24px gap; align internal tracks without truncation. Preserve service symptom/cause/result.
- Shared case_facts in site-locales.json: documented dates first, otherwise publication date labelled as such; documented duration first, otherwise estimated one day. Preserve each historical warranty fact exactly; never retroactively apply the current policy to completed repairs. For new work, use the centralized policy in content/warranty-policy.json and distinguish labor from parts: 3 months for repair work without new parts; 6 months for installing a new part supplied by the customer; 12 months for a new part sold by LTS regardless of installer; 12 months on both work and parts when LTS supplies and installs the new part; used-part terms are agreed individually. A null period means no standard term for that category, not removal of customer rights. Do not invent warranty promises. Planned consumables alone are maintenance. Prices in PLN, estimated from own tariff unless documented; exclude parts/travel and link localized pricing #ceny. Never invent model, brand or equipment type, and do not conflate brand, model and equipment type. Leave unverified brands as null. Synchronize AI resources and Lazar's published knowledge with the policy; uncertain claim outcomes require specialist assessment.
- Keep blog and detailed Pharaon layout unchanged. No per-card styles or parallel generators. Explicit CTA class; no last-link assumption. No browser checks unless requested.

## Mobile First

Mobile First is the primary design and development principle. Implement new pages, components and content for mobile devices first and progressively adapt them to larger screens.

Reuse the existing responsive design system; preserve readable typography, logical content order, accessible navigation and CTA controls, mobile contact buttons and appropriate touch targets. Prevent horizontal overflow through existing responsive components, use responsive tables and media, and optimize image sizes and loading behavior. Allow long Polish, Russian and English text to wrap naturally. Avoid unnecessary JavaScript and heavy dependencies; preserve analytics and consent behavior.

Mobile First is an implementation requirement, not an instruction to perform browser testing, viewport checks, screenshots or device emulation. Run those only when explicitly requested.

## Mandatory UI and Design System Rules

`docs/DESIGN_SYSTEM.md` is the authoritative visual design reference. All new pages, blog articles, case studies and interactive components must follow it. Preserve the approved header, footer, navigation, contact controls, publication cards and unrelated pages. Do not create publication-specific CSS when existing components are sufficient. Browser-based design verification requires an explicit request.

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

## Mandatory Editorial Link Styling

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

- Every new article, case study, service page or relevant content update must participate in the existing AI generation pipeline. Maintain `llms.txt`, `llms-full.txt`, `ai-catalog.json`, existing Markdown representations, translation registries, applicable `related_services` and other already implemented AI resources.
- Do not manually duplicate generated content or create additional AI file formats without explicit permission.
- For case studies, preserve the confirmed city, device, manufacturer/model when known, symptom, fault, performed work, result, publication date, repair date when known and related services. Preserve stable identifiers. Do not invent facts to populate fields; unknown values remain unknown.

- Не додавайте сирі службові URL чи метадані до основного тексту реалізацій; штатні CTA та змістовні посилання зберігайте.
- Генеруйте AI-файли з канонічного HTML, чинного реєстру маршрутів і спільних структурованих джерел. Виправляйте генератор або джерело замість ручного редагування згенерованих файлів.
- Виключайте CTA, контакти, форми, рекламу, навігацію та службові блоки з технічних полів. Дані реалізації мають описувати фактичне місце виконання робіт, причину звернення, виконані роботи й результат, якщо ці відомості підтверджено. Невідомі значення залишайте порожніми.
- Узгоджуйте зміст локалізацій за чинним ID групи перекладів. Використовуйте однакову технічну термінологію й однакові семантичні зв’язки з послугами у PL, RU та EN. Зберігайте оригінальні назви моделей, повідомлення, коди, URL та ID.
- Формуйте `related_services` для нових статей, якщо є релевантні послуги. Використовуйте тільки чинні стабільні ID.
- Зберігайте пряме посилання на `ai-catalog.json` у `llms.txt`. Штатна збірка повинна відтворювати всі ці правила. Повторна генерація AI-файлів не змінює дати публікації або оновлення матеріалів.
- Визначайте дату публікації під час створення реалізації. Для старих сторінок без підтвердженої дати використовуйте перше додавання саме цього матеріалу до локальної Git-історії, перевіряючи перейменування й копії шаблонів. Дата публікації не є датою ремонту.
- Для планового ТО вказуйте причину звернення без вигаданої несправності. Задоволеність клієнта належить до видимого опису, а технічний результат має містити перевірений підсумок або факт завершення робіт. Не додавайте непідтверджених вимірювань і висновків щодо безпечності.
- Для доповнення викладених фактів використовуйте чинний еталон Pharaon 1470 і видимі позначені факти в реалізації. Авторські підписи й рекламні блоки LTS Market у реалізації не додавайте.

## Final response policy

For ordinary implementation tasks, report only what was implemented, new or modified public URLs if applicable, and actual blockers or unresolved errors. Report the mandatory final production build status and whether additional tests were run. Do not launch additional tests to prepare the final response. Keep the response concise. Do not provide extensive file inventories, audit tables, implementation reports or repeated summaries of mandatory requirements unless explicitly requested. Do not claim remote deployment or indexing unless confirmed.

## Порядок партнерів

Кожного нового партнера розміщуйте першим у PL/RU/EN, якщо користувач прямо не вказав інше місце. У `scripts/partners.json` задавайте йому `priority` вище за поточний максимум. Зберігайте взаємний порядок решти партнерів.

## Approved global components

Header і Footer є затвердженими глобальними компонентами сайту. Заборонено самовільно змінювати їхню структуру, дизайн, геометрію, навігацію, кількість колонок, додавати або видаляти посилання, заголовки чи інші елементи. Будь-які зміни цих компонентів дозволені виключно за прямою вказівкою власника завдання. Створення нових сторінок, послуг, каталогів, статей та реалізацій не є підставою для зміни Header або Footer.

Адреси компанії розмежовуйте в усьому вмісті, локальних блоках, структурованих даних і AI-ресурсах: юридична/реєстрова адреса — `ul. Marsz. Józefa Piłsudskiego 74 lok. 320, 50-020 Wrocław, Polska`; сервісний центр — `ul. Rybacka 7, 53-656 Wrocław, Polska`. Не підмінюйте одну адресу іншою й не приписуйте сервісному центру непідтверджені координати чи години роботи. У Contacts та About чітко розмежовуйте сервісний центр і юридичну адресу. У глобальному footer тримайте їх в окремих колонках із повною адресою, поштовим індексом, містом і країною; під адресою сервісного центру показуйте окреме видиме посилання Google Maps. Footer має чотири колонки: бренд із соцмережами, контакти, сервісний центр, реквізити з юридичною адресою; desktop 4 колонки, tablet 2 × 2, mobile одна колонка в тому самому порядку. Джерелом глобальних локалізованих footer є шаблони головних сторінок, які поширює `scripts/build-service-menu.py`; змінюйте джерела, а не скопійовані сторінки. Єдина офіційна контактна адреса сайту — `service@lasertechservice.pl`; підтримуйте її в централізованих джерелах, формах, JSON-LD та AI-ресурсах.

## Canonical AI files

AI-файли llms.txt, llms-full.txt та ai-catalog.json мають єдині канонічні версії в корені сайту. Під час оновлення існуючі файли перезаписуються. Заборонено створювати нумеровані копії, резервні файли, історичні дублікати та альтернативні версії. Історія змін зберігається виключно в Git. Штатні копії у production-каталозі допускаються лише тоді, коли цього вимагає архітектура збірки.

### Case catalog pagination
Keep 12 case cards per index page, static crawlable page routes and reciprocal PL/RU/EN registry entries. Run the existing production pipeline; the pagination generator preserves the complete ordered card inventory across pages. Add new cases at the start of the first catalog in each language. Never discard cards on later pages. Case card headings are H3 under section H2. Generate equipment and city filter options at build time from the full case registry; use stable equipment category IDs, localized labels, unique alphabetized cities, and omit empty categories. Filters must work independently and together across all catalog pages, update result counts and pagination, and never create indexable filter URLs. Newly registered cases automatically join pagination and filters. Use separate localized default labels for equipment and city filters. FAQ and FAQPage belong to the first catalog page; ItemList describes only the visible static page. Historical estimates are not active offers.
