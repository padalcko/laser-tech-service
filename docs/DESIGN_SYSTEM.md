# Дизайн-система Laser Tech Service

## Контактний блок footer

Глобальний footer — компактна чотириколонкова система: бренд і опис із соцмережами; контакти; сервісний центр; реквізити компанії з юридичною адресою. Сервісний центр і юридична адреса мають бути в окремих колонках, обидві з повною адресою та поштовим індексом. PL/RU/EN використовують однакову структуру; локалізуйте заголовки та країну. Під адресою сервісного центру показуйте окреме постійно видиме золоте посилання Google Maps з SVG-іконкою карти, яке відкривається в новій вкладці. Використовуйте чотири наявні круглі SVG-іконки соцмереж, чинні посилання контактів, офіційну пошту `service@lasertechservice.pl` і реквізити без змін. Збережіть чорний фон, фірмове золото, читабельний контраст, логотип, авторське посилання та нижній copyright-рядок. Desktop: чотири `minmax(0, ...)` колонки в одному ряду; tablet: 2 × 2; mobile: одна колонка в порядку бренд, контакти, сервісний центр, реквізити. Не задавайте фіксовану висоту. Джерелом локалізованих шаблонів є footer головних сторінок; `scripts/build-service-menu.py` поширює їх на решту сайту. Не редагуйте скопійовані footer вручну.

Перед роботою відкрийте CSS і HTML найближчого затвердженого компонента. Цей документ фіксує чинні правила, а конкретні значення й адаптивні варіанти визначають файли стилів. Для PL, RU та EN використовуйте спільну розмітку і CSS та перевіряйте, що довгі переклади переносяться в межах контейнера.

## Кольори, типографіка й геометрія

| Призначення | Чинні значення в `css/main.css` |
| --- | --- |
| Фон темної статті | `--black-deep` `#0d0d0e` |
| Темні поверхні | `--black` `#171718`, `--black-card` `#1c1c1e`, `--black-soft` `#202022` |
| Світлі поверхні | `--page-bg` `#ffffff`, `--section-soft` `#f7f7f6` |
| Текст на темному | `--white` `#ffffff`. Основний текст статті використовує `rgba(255, 255, 255, 0.76)`, другорядний вступний текст `rgba(255, 255, 255, 0.69)` |
| Текст на світлому | `--text` `#1c1c1d`, `--text-soft` `#656569` |
| Золотий акцент | `--gold` `#cbb26a`, `--gold-light` `#eadc9d`, `--gold-dark` `#a88d48` |
| Рамки й розділювачі | `--border` `rgba(203, 178, 106, 0.34)`, `--border-soft` `rgba(255, 255, 255, 0.10)` |
| Основний шрифт | `--font-main`, Montserrat із запасним `sans-serif` |
| Загальний контейнер | `--container` `1200px`. Текст статті обмежений `820px`, її H1 — `930px` |
| Заокруглення | `--radius-sm` `8px`, `--radius-md` `14px`, `--radius-lg` `20px`, `--radius-xl` `26px` |
| Переходи | `--transition` `0.3s ease`. Анімація індикатора прогресу діє за `prefers-reduced-motion: no-preference` |

У `css/blog.css` базовий H1 має `clamp(38px, 5vw, 62px)`, вагу 700 і міжряддя 1.1. H2 використовує `clamp(26px, 3vw, 35px)`, вагу 600 і міжряддя 1.3. H3 має `23px / 1.4`, вагу 600 та `--gold-light`. Основний текст має `17px / 1.85`, на мобільних — `16px / 1.8`. Штатні відступи H2 становлять `65px 0 25px` та `50px 0 20px` на мобільних. Відступи всередині інтерактивного компонента визначає його компактний шаблон.

## Статті, реалізації та картки

- **Блог.** Використовуйте `.article-page`, `.article-header` і `.article-content` з `css/blog.css`. Зберігайте графітовий фон, світлий текст, золоті посилання, крихти, наявну структуру підпису й CTA. [Опис шаблону статті](blog-layout-maintenance.md)
- **Реалізації.** Використовуйте еталон Pharaon 1470 і `css/realizacje.css`. Збережіть hero, порядок фото й тексту в робочих рядах, чергування світлих секцій, технічну інформацію, галерею, темний блок результату та штатний CTA. Базовий заголовок hero використовує `clamp(42px, 5vw, 66px)`. [Опис шаблону реалізацій](case-layout-pharaon.md)
- **Картки статей.** Текстові `.lts-card`, чинні 20px / 1.4 та три рядки заголовка.
- **Калькулятор простою.** Спільний компонент `[data-downtime-calculator]` використовує темну палітру статті, наявні токени полів і карток, дві колонки на широкому екрані та одну до 650 px. Одна логіка `js/handpiece-downtime.js` обслуговує PL/RU/EN і реалізації.
- **Картки реалізацій.** `.lts-case-card`: білий фон, радіус 14px, фото 16:9, дві плашки поверх фото, бренд/місто, заголовок, опис, характеристики 2×2, CTA та примітка 12px. Сітка 3/2/1, gap 24px, спільні треки без обрізання. Гарантійні факти беруться з `case_facts` і зберігають умови конкретного ремонту; не переносити на історичні роботи чинну політику. Ціна робіт PLN без запчастин і виїзду, посилання на локалізований прайс. Оцінки позначаються окремо. Детальні сторінки Pharaon незмінні.

Блок фактів реалізації `.case-info__grid` використовує одну колонку до 650 px, дві від 651 px і чотири від 901 px. Колонки однакової ширини, комірки розтягуються на висоту ряду, мають однакові відступи `20px 24px` і текст зверху ліворуч. Розділювачі проходять лише між рядами й колонками. Стиль підпису застосовується тільки до безпосереднього `span`, зберігаючи звичайний текст вкладених значень. Значення починаються з великої літери й не мають кінцевої крапки; формулювання залишаються компактними та фактологічними.

## Повторно використовувані компоненти

Нові інформаційні та юридичні сторінки повторно використовують наявні компоненти LTS для Hero, заголовків секцій, карток, таблиць, FAQ та CTA. Не додавайте для них власну типографіку, карткову систему чи альтернативну дизайн-систему; локальні стилі обмежуйте необхідним компонуванням.

| Компонент | Правило |
| --- | --- |
| Кнопки та CTA | Застосовуйте `.btn` для основної золотої кнопки і `.btn.btn-outline` для другорядної. Базова мінімальна висота — `50px`, заокруглення — `--radius-sm`. Для статей використовуйте `.article-cta` і її primary/secondary модифікатори. У реалізаціях повторюйте CTA еталона Pharaon. Довгі написи мають переноситися. |
| Таблиці | Зберігайте семантичні `table`, `thead`, `th` і `tbody`. У темних статтях використовуйте обгортку `.lts-maintenance-table` з локальним горизонтальним прокручуванням за потреби. Стандартні комірки мають відступ `12px` і переносять текст. |
| FAQ | Використовуйте `details` і `summary` у `.article-faq`. Акцентуйте запитання золотим, залишайте видимий текст та фокус на `summary`. Зберігайте відповідність тексту й структурованих даних. |
| Форми та поля введення | Повторюйте `.article-service-form` і пов’язані класи з `css/blog.css` або чинну форму відповідного розділу. Зв’язуйте видимий підпис із полем. Для темних інструментів беріть за зразок поля `.lts-diode-calculator`: `--black-soft`, `--white`, `--border`, `--radius-sm` і `color-scheme: dark`. |
| Select | Використовуйте нативний контроль, видимий текст кожного стану, контрастну рамку і фокус. Поля чекліста мають однакову ширину в колонці й висоту `44px`; на вузькому екрані поле займає весь рядок під підписом. |
| Checkbox і radio | Використовуйте нативні поля з видимим асоційованим підписом і `accent-color: var(--gold)` у темній статті. У наявному чеклісті технічного обслуговування checkbox має `22px`, а зона натискання включає увесь підпис. Для radio наслідуйте ту саму палітру, групуйте пов’язані варіанти через `fieldset` і `legend`. |
| Калькулятори | Використовуйте чинні патерни `css/maintenance-tools.css` і `css/diode-maintenance-article.css`: обмежена ширина вмісту, графітова панель, видимі підписи, локалізовані одиниці, окремі результати й повідомлення про помилки. На вузьких екранах поля переходять в одну колонку. |
| Інтерактивні чеклісти | Використовуйте спільний патерн `.lts-interactive` з `css/sanepid-checklist.css` або наявний `.lts-maintenance-checklist` для простого двійкового списку. Для статусного чекліста панель має рамку `--border`, радіус `--radius-lg`, відступи `24px` і `16px` до `600px`. Використовуйте компактні групи, окремі лічильники та спільну панель результатів. |
| Стани та фокус | У статусному чеклісті `--interactive-ready` — `#86ad95`, `--interactive-attention` — `var(--gold)`, `--interactive-na` — `#a4a4a8`. Ці змінні належать компоненту. Підписуйте кожен стан текстом. Для контролів і кнопок у темному інструменті використовуйте `2px solid var(--gold-light)` і відступ контуру `4px`, як у чинному чеклісті та формі статті. |
| Progress bar | Використовуйте підписаний нативний `progress` та окреме числове значення. У статусному чеклісті смуга має `8px`, трек `--black-deep`, заповнення `--gold` і заокруглення `--radius-sm`. |
| Інформаційні блоки й попередження | Використовуйте наявний блок підказки або примітки відповідного розділу. У темній статті придатні `.lts-diode-used` і `.lts-diode-calculator__note`. Залишайте повідомлення видимим текстом і поруч із відповідними даними або контролом. |
| Графіки та інтерактивні схеми | Повторюйте підписані смуги `.lts-maintenance-bar` з `css/maintenance-tools.css` або схему `.lts-diode-flow` з `css/diode-maintenance-article.css`. Використовуйте чинні поверхні й золотий акцент. Зберігайте значення та послідовність у тексті. На мобільних підпорядковуйте розкладку порядку читання. |
| Друк чекліста | Використовуйте білу поверхню, чорний текст, видимі назви, вибрані стани й підсумок. Дія друку чекліста виключає навігацію, кнопки й інший вміст статті. |

## Статистичні картки

У статистичних блоках числовий показник завжди розташовується над підписом. Усі числові показники вирівнюються по одному горизонтальному рівню незалежно від довжини локалізованих підписів. Картки мають однакові розміри, відступи та типографіку.

Фінансове порівняння в темній статті використовує `.lts-maintenance-comparison` зі спільними смугами `.lts-maintenance-bar`. Назву та суму показуйте поруч зі смугою у звичайному HTML. Золотим виділяйте основне значення. Для відсотків використовуйте `.lts-maintenance-comparison__savings` і розміщуйте числовий результат над підписом.

## Адаптивність

Breakpoints належать компонентам. Шаблон блогу в `css/blog.css` використовує `1000px`, `760px` і `420px`, форма статті — `768px` і `480px`. Реалізації в `css/realizacje.css` використовують `900px`, `650px` і `420px`, спільні картки — `650px`. У статусному чеклісті рядок складається вертикально до `600px`, статистика й кнопки — до `420px`. Зберігайте спільні межі контейнерів, дозволяйте перенос тексту і не допускайте горизонтального прокручування сторінки через компонент. Широкі таблиці можуть прокручуватися лише всередині власної обгортки.

## Editorial Links and Resource Lists

Контекст визначає оформлення редакційного посилання. Посилання в реченні, таблиці, FAQ, описі послуги або інформаційному блоці залишається частиною тексту. Окремі списки джерел, бібліографії, корисних посилань і рекомендованих матеріалів використовують компонент списку ресурсів. Обидва шаблони підходять для внутрішніх і зовнішніх адрес.

### Посилання в тексті

Додавайте `.lts-inline-link` до звичайного `<a>`. У блозі `css/blog.css` задає `--gold-light`, підкреслення з відступом `4px` і `--gold` під час наведення. Спільний `css/service-landing.css` задає для клавіатурного фокуса контур `2px solid var(--gold)` із відступом `2px`. Анкор переноситься разом з абзацом. Довгі слова можуть переноситися в межах доступної ширини.

```html
<p>Przed zakupem warto <a class="lts-inline-link" href="/kontakt/">skontaktować się z serwisem</a>.</p>
```

### Списки ресурсів

Підключайте `css/service-landing.css`. Використовуйте `ol` або `ul` із класом `.lts-resource-list`, `.lts-resource-link` на посиланні й `.lts-resource-link__text` на текстовому елементі. Глобус використовує наявний `.service-link-icon` і символ `/img/icons/service-diagnostics.svg#globe`. Розміщуйте SVG та текст усередині одного `<a>`. Приховуйте декоративний SVG від допоміжних технологій через `aria-hidden="true"` і `focusable="false"`.

Іконка має розмір `22px`, колір `--gold-dark`, верхній відступ `2px` і проміжок `12px` до тексту. Між пунктами списку є `10px`. Підкреслення назви з’являється під час наведення й клавіатурного фокуса. Контур фокуса такий самий, як у посилань у тексті. На мобільних іконка зберігає розмір, назва займає доступний простір і продовжується від початку текстової колонки. Кожне посилання має мінімальну висоту `44px`.

```html
<h2>Oficjalne źródła</h2>
<ol class="lts-resource-list" role="list">
  <li>
    <a class="lts-resource-link" href="https://eli.gov.pl/eli/DU/2022/974/ogl"><svg class="service-link-icon" width="22" height="22" aria-hidden="true" focusable="false"><use href="/img/icons/service-diagnostics.svg#globe"></use></svg><span class="lts-resource-link__text">Ustawa z dnia 7 kwietnia 2022 r. o wyrobach medycznych</span></a>
  </li>
</ol>
```

### Заборонені приклади

```html
<p>Więcej informacji zawiera <a class="lts-inline-link" href="/kontakt/">🌐 strona kontaktowa</a>.</p>
<ol class="lts-resource-list"><li>🌐 <a href="https://www.gov.pl/web/urpl">URPL</a></li></ol>
```

Декоративні іконки, emoji та стрілки в посиланнях усередині речень заборонені. Розміщення глобуса поза клікабельним посиланням також заборонено. Клас компонента визначає зовнішній вигляд незалежно від `href`, протоколу, домену чи `target`. Шаблони редакційних посилань не застосовуються до навігації, крихт, карток, CTA, хедера або футера. Візуальна зміна зберігає `href`, `rel`, `target` та інші SEO-атрибути.

## Каталог кодів помилок

У всіх трьох мовах каталог використовує темний шаблон внутрішньої сторінки `.article-page`, наявні крихти, заголовок, FAQ і `.article-cta`. Компонент `.error-catalog__grid` розміщує компактні картки у дві колонки та переходить на одну до 650 px. Картка `.error-card` має стабільний HTML-якір, заголовок із кодом або повідомленням, модель, систему обладнання й тип джерела. Деталі діагностики розкриваються через нативні `details` і `summary` та доступні у вихідному HTML.

Поля пошуку та фільтрів використовують нативні контроли з видимими підписами, темною палітрою та золотим контуром фокуса. Кнопка очищення використовує `.btn.btn-outline`. Лічильник результатів повідомляє про зміни через `role="status"`. Модельні варіанти залежать від обраного виробника. Посилання у списках джерел і реалізацій використовують `.lts-resource-list` і спільний SVG-глобус.

## Каталог брендів

Компонент `.brands-grid` використовує дві колонки на телефонах, три від 650 px і чотири від 1000 px. Картка `.brand-card` має світлу панель для пропорційного SVG і темний підпис із видимою назвою. Картка стає посиланням за наявності опублікованої локалізованої сторінки бренду. Блок `.brands-support` використовує спільну кнопку `.btn` і переходить від вертикальної до горизонтальної розкладки від 1000 px.

### Case catalog navigation

The first catalog Hero pairs its existing copy with the transparent `/img/case-map.svg` in an 11:9 grid above 900px. Stack the map below the copy on smaller screens. Keep localized alt text in the pagination generator and reduced-motion styles inside the shared SVG.
Use 12 cards per static page (3/2/1 responsive grid), numbered crawlable pagination, 44px minimum navigation/filter controls, current-page state, and equipment/city filters across the entire catalog. Generate localized filter choices during production build from the full case registry, using stable equipment category IDs; sort unique cities alphabetically and omit empty categories. New cases automatically join pagination and filters. Keep existing card design. Use H3 for card titles. First page includes five localized FAQ entries; later pages retain navigation without duplicating FAQ. Link warranty summaries to the current localized warranty policy; retain historical case-specific warranty facts.

## Warranty policy page

Use the shared `warranty-policy` page generator and central policy source. Match the service landing Hero (`.header`, `.header__wrapper`, `.header__title`, `.header__text`, `.price-breadcrumbs`), compact legal headings (`.warranty-heading`), advantage/contact cards (`.contact-card`, `.price-card`, `.contact-card__icon`), comparison table (`.lts-maintenance-table`), FAQ (`.container__faq`, `.faq__item`) and shared buttons. Keep the lower CTA, global header and footer unchanged. The legal content uses a white surface and dark text; local CSS sets compact legal typography, page-specific layout, responsive columns and light-surface adaptations. Do not apply marketing `.section`, `.section-heading-small` or `.title-1` classes to legal document sections. Use left-aligned 26px desktop / 22px mobile headings, 16px body, 960px document container, 32px section spacing, one visible numbering sequence and a light FAQ. Use a text-link colour with at least 4.5:1 contrast on white. Keep four cards responsive 4/2/1, numbered contents links and the semantic table. Do not add a separate typographic or card system, stock imagery or decorative components. The footer copyright may contain one gold localized warranty-policy link after the company name and a vertical separator; preserve the four-column footer and creator credit.
