/* One local service order. Amounts are read from the published catalogue in minor units. */
(() => {
  'use strict';
  const root = document.querySelector('[data-service-order]');
  if (!root) return;
  const lang = document.documentElement.lang.split('-')[0];
  const t = {
    pl: {
      device: 'Urządzenie', model: 'Nazwa lub model urządzenia', optional: 'opcjonalnie',
      add: 'Dodaj urządzenie', remove: 'Usuń urządzenie', job: 'Usługa', choose: 'Wybierz usługę',
      more: 'Dodaj usługę', delete: 'Usuń usługę', rates: 'Prace serwisowe', categories: 'Ceny początkowe i pozostałe usługi',
      location: 'Miejsce wykonania prac', shop: 'W centrum serwisowym we Wrocławiu', visit: 'Dojazd serwisanta do klienta',
      estimate: 'Wstępna wycena', devices: 'Liczba urządzeń', jobs: 'Liczba usług', subtotal: 'Razem za urządzenie',
      labour: 'Koszt prac serwisowych', diagnostics: 'Diagnostyka', travel: 'Koszt dojazdu',
      total: 'Orientacyjny koszt całkowity', partial: 'Znana część kosztów', from: 'od', pending: 'Do ustalenia',
      quote: 'Wycena indywidualna', parts: 'Dodatkowy koszt części do ustalenia', free: 'Bezpłatnie',
      approval: 'Naprawa tego urządzenia została zlecona Laser Tech Service',
      condition: 'Diagnostyka jest bezpłatna po zleceniu naprawy. Sam wybór usługi nie oznacza zlecenia naprawy.',
      conflict: 'Te prace wymagają innego miejsca wykonania. Zmień miejsce lub uzgodnij osobną wycenę.',
      overlap: 'Wybrane pozycje mogą obejmować tę samą pracę. Wybierz jeden wariant lub uzgodnij zakres z serwisem.',
      verify: 'Możliwość wykonania wybranych prac w tym miejscu wymaga potwierdzenia.',
      together: 'Zakres i możliwość łączenia prac wymagają potwierdzenia przez serwis.',
      invalid: 'Wpisz liczbę od 0 do 10 000 km, maksymalnie z dwoma miejscami po przecinku.',
      missing: 'Podaj liczbę kilometrów do rozliczenia.', empty: 'Wybierz usługę, aby zobaczyć wycenę.',
    },
    ru: {
      device: 'Оборудование', model: 'Название или модель аппарата', optional: 'необязательно',
      add: 'Добавить оборудование', remove: 'Удалить аппарат', job: 'Услуга', choose: 'Выберите услугу',
      more: 'Добавить услугу', delete: 'Удалить услугу', rates: 'Сервисные работы', categories: 'Начальные цены и другие услуги',
      location: 'Место выполнения работ', shop: 'В сервисном центре во Вроцлаве', visit: 'Выезд мастера к клиенту',
      estimate: 'Предварительная смета', devices: 'Количество аппаратов', jobs: 'Количество услуг', subtotal: 'Итого за аппарат',
      labour: 'Стоимость сервисных работ', diagnostics: 'Диагностика', travel: 'Стоимость выезда',
      total: 'Ориентировочная общая стоимость', partial: 'Известная часть стоимости', from: 'от', pending: 'Требует уточнения',
      quote: 'Индивидуальный расчёт', parts: 'Дополнительная стоимость запчастей уточняется', free: 'Бесплатно',
      approval: 'Ремонт этого аппарата уже заказан в Laser Tech Service',
      condition: 'Диагностика бесплатна при заказе ремонта. Выбор услуги в калькуляторе не означает заказ ремонта.',
      conflict: 'Для выбранных работ требуется другое место обслуживания. Измените место или согласуйте отдельный расчёт.',
      overlap: 'Выбранные позиции могут включать одну и ту же работу. Выберите один вариант или уточните объём работ.',
      verify: 'Возможность выполнения выбранных работ в этом месте нужно подтвердить.',
      together: 'Объём работ и возможность их совмещения нужно согласовать с сервисным центром.',
      invalid: 'Введите число от 0 до 10 000 км, не более двух знаков после запятой.',
      missing: 'Укажите расчётный километраж.', empty: 'Выберите услугу, чтобы увидеть расчёт.',
    },
    en: {
      device: 'Equipment', model: 'Equipment name or model', optional: 'optional',
      add: 'Add equipment', remove: 'Remove equipment', job: 'Service', choose: 'Choose a service',
      more: 'Add service', delete: 'Remove service', rates: 'Service work', categories: 'Starting prices and other services',
      location: 'Service location', shop: 'At our service centre in Wrocław', visit: "On-site service at the customer's location",
      estimate: 'Preliminary estimate', devices: 'Equipment units', jobs: 'Services', subtotal: 'Equipment subtotal',
      labour: 'Service costs', diagnostics: 'Diagnostics', travel: 'Travel cost',
      total: 'Estimated total cost', partial: 'Known portion of cost', from: 'from', pending: 'To be confirmed',
      quote: 'Individual quotation', parts: 'Additional parts cost to be confirmed', free: 'Free of charge',
      approval: 'I have already commissioned Laser Tech Service to repair this unit',
      condition: 'Diagnostics are free when you commission a repair. Selecting a service here does not place an order.',
      conflict: 'These services require a different location. Change the location or arrange a separate estimate.',
      overlap: 'These items may cover the same work. Choose one option or confirm the scope with the service centre.',
      verify: 'Availability of these services at the selected location needs confirmation.',
      together: 'Please confirm the scope and compatibility of the selected services with the service centre.',
      invalid: 'Enter a number from 0 to 10,000 km, with no more than two decimal places.',
      missing: 'Enter the billable distance.', empty: 'Choose a service to see the estimate.',
    },
  }[lang];
  const formatter = new Intl.NumberFormat(lang === 'en' ? 'en-GB' : lang, {
    style: 'currency', currency: lang === 'en' ? 'EUR' : 'PLN', currencyDisplay: lang === 'en' ? 'code' : 'symbol',
  });
  const money = cents => formatter.format(cents / 100);
  const cents = value => Math.round(Number(value) * 100);
  const locations = { workshop: 'shop', diagnostics: 'visit', onsite: 'visit' };
  const diagnostics = new Set(['diagnostics', 'diode-diagnostics']);
  const rates = new Map();
  for (const row of document.querySelectorAll('#service-rates tbody tr')) {
    const id = row.id.slice('rate-'.length);
    const category = row.cells[0].querySelector('small')?.textContent;
    const { kind, min, max } = row.dataset;
    const general = !!row.closest('.category-rates');
    rates.set(id, {
      id, kind, general, category: category || (general ? t.categories : t.rates),
      label: row.cells[0].textContent.trim(), name: row.cells[0].lastChild.textContent.trim(),
      price: row.cells[1].textContent.trim(), links: [...row.querySelectorAll('a')].map(a => a.pathname),
      diagnosis: diagnostics.has(id), place: locations[id],
      amount: kind === 'quote' ? null : { low: cents(min), high: cents(max), from: kind === 'from' },
    });
  }

  // Never sum alternatives or a broad starting tariff and its specific work.
  function overlaps(a, b) {
    if (a.id === b.id || (a.diagnosis && b.diagnosis)) return true;
    const ids = new Set([a.id, b.id]);
    if (ids.has('head-replacement') && ids.has('head-renewal')) return true;
    if (ids.has('workshop') && ids.has('onsite')) return true;
    if (ids.has('roller') && ids.has('roller-parts')) return true;
    if (a.general === b.general || ids.has('diode-part')) return false;
    return a.links.some(link => b.links.includes(link));
  }

  function sum(values) {
    const known = values.filter(Boolean);
    if (!known.length) return null;
    return known.reduce((a, b) => ({
      low: a.low + b.low, high: a.high + b.high, from: a.from || b.from,
    }));
  }
  function display(value) {
    if (!value) return t.pending;
    if (value.from) return t.from + ' ' + money(value.low);
    if (!value.high) return money(0);
    return money(value.low) + (value.high !== value.low ? ' – ' + money(value.high) : '');
  }

  function travelCost(raw) {
    if (!raw) return { error: t.missing };
    if (!/^\d+(?:[.,]\d{1,2})?$/.test(raw)) return { error: t.invalid };
    const [whole, fraction = ''] = raw.replace(',', '.').split('.');
    const distance = Number(whole) * 100 + Number(fraction.padEnd(2, '0'));
    if (!Number.isSafeInteger(distance) || distance > 10000 * 100) return { error: t.invalid };
    const product = distance * rates.get('travel').amount.low;
    // Keep the published rounding rule: whole euros up, nearest grosz in PLN.
    const charge = lang === 'en' ? Math.ceil(product / 10000) * 100 : Math.round(product / 100);
    return { amount: { low: charge, high: charge } };
  }

  function calculate(units, location, distance) {
    const devices = units.map(unit => {
      const jobs = unit.jobs.map(rate => ({
        rate, amount: rate.diagnosis && unit.approved ? { low: 0, high: 0 } : rate.amount,
      }));
      const conflict = jobs.some(j => j.rate.place && j.rate.place !== location);
      const overlap = jobs.some((a, i) => jobs.slice(i + 1).some(b => overlaps(a.rate, b.rate)));
      const unknown = jobs.filter(j => !j.amount || j.rate.id === 'laser-repair');
      const issue = conflict ? t.conflict : overlap ? t.overlap : '';
      return { jobs, issue, unknown, subtotal: issue ? null : sum(jobs.map(j => j.amount)) };
    });
    const jobs = devices.flatMap(d => d.jobs);
    const travel = location === 'visit' ? travelCost(distance) : null;
    const blocked = devices.some(d => d.issue);
    const partial = !!travel?.error || devices.some(d => d.unknown.length);
    const labour = sum(jobs.filter(j => !j.rate.diagnosis).map(j => j.amount));
    const diagnosis = sum(jobs.filter(j => j.rate.diagnosis).map(j => j.amount));
    const visitCost = travel?.amount?.low ? travel.amount : null;
    const total = blocked || !jobs.length ? null : sum([labour, diagnosis, visitCost]);
    return { devices, jobs, travel, blocked, partial, labour, diagnosis, total };
  }

  // Stable DOM nodes retain each unit's selections and focus when siblings change.
  const list = root.querySelector('#equipment-list');
  const distance = root.querySelector('#distance');
  const km = root.querySelector('#travel-km');
  let serial = 0;
  function element(tag, cls, text) {
    const node = document.createElement(tag);
    if (cls) node.className = cls;
    if (text !== undefined) node.textContent = text;
    return node;
  }
  function button(action, text, cls) {
    const node = element('button', cls, text);
    node.type = 'button';
    node.dataset.action = action;
    return node;
  }
  function field(control, caption) {
    const label = element('label', '', caption);
    label.htmlFor = control.id;
    const field = element('div', 'order-field');
    field.append(label, control);
    return field;
  }
  function pair(parent, title, value, cls = '') {
    const line = element('div', 'order-line ' + cls);
    line.append(element('span', '', title), element('strong', '', value));
    parent.append(line);
  }
  const add = button('add-unit', t.add, 'btn');
  const location = element('select');
  location.id = 'order-location';
  location.add(new Option(t.shop, 'shop'));
  location.add(new Option(t.visit, 'visit'));
  list.after(add, field(location, t.location));
  const summary = element('div', 'order-summary');
  summary.setAttribute('aria-live', 'polite');
  summary.setAttribute('aria-atomic', 'true');
  root.append(summary);

  const choices = element('select', 'order-service');
  choices.add(new Option(t.choose, ''));
  const groups = new Map();
  for (const rate of rates.values()) {
    if (rate.kind === 'km') continue;
    if (!groups.has(rate.category)) {
      const group = element('optgroup');
      group.label = rate.category;
      groups.set(rate.category, group);
      choices.append(group);
    }
    groups.get(rate.category).append(new Option(rate.name, rate.id));
  }
  function addJob(unit) {
    const job = element('div', 'order-job');
    const select = choices.cloneNode(true);
    select.id = 'job-' + ++serial;
    const info = element('div', 'job-price');
    job.append(field(select, t.job), button('delete-job', t.delete, 'order-remove'), info);
    unit.querySelector('.order-jobs').append(job);
    return select;
  }
  function addUnit() {
    const unit = element('fieldset', 'order-unit');
    unit.id = 'unit-' + ++serial;
    const model = element('input', 'order-model');
    model.type = 'text';
    model.id = unit.id + '-model';
    model.autocomplete = 'off';
    model.spellcheck = false;
    const controls = element('div', 'order-controls');
    controls.append(button('add-job', t.more, 'btn-outline'), button('delete-unit', t.remove, 'order-remove'));
    const condition = element('div', 'order-condition');
    const check = element('input');
    check.type = 'checkbox';
    check.id = unit.id + '-approval';
    const label = element('label', '', t.approval);
    label.htmlFor = check.id;
    condition.append(element('p', '', t.condition), check, label);
    unit.append(element('legend'), field(model, t.model + ' (' + t.optional + ')'),
      element('div', 'order-jobs'), controls, condition, element('div', 'order-subtotal'));
    list.append(unit);
    addJob(unit);
    return model;
  }
  function refresh() {
    const units = [...list.children].map((node, i) => {
      const caption = t.device + ' ' + (i + 1);
      const model = node.querySelector('.order-model').value.trim();
      const selects = [...node.querySelectorAll('.order-service')];
      const jobs = selects.map(s => rates.get(s.value)).filter(Boolean);
      const check = node.querySelector('input[type=checkbox]');
      return { node, caption, model, selects, jobs, approved: check.checked };
    });
    const order = calculate(units, location.value, km.value.trim());
    distance.hidden = !order.travel;
    const message = order.travel?.error || '';
    root.querySelector('#travel-error').textContent = message;
    km.setAttribute('aria-invalid', String(!!message));
    const lines = document.createDocumentFragment();
    lines.append(element('h3', '', t.estimate));
    pair(lines, t.devices, units.length);
    pair(lines, t.jobs, order.jobs.length);
    units.forEach(({ node, caption, model, selects, jobs, approved }, i) => {
      const device = order.devices[i];
      const title = caption + (model ? ' · ' + model : '');
      node.querySelector('legend').textContent = caption;
      node.querySelector('[data-action=delete-unit]').setAttribute('aria-label', t.remove + ' · ' + caption);
      const condition = node.querySelector('.order-condition');
      condition.hidden = !jobs.some(r => r.diagnosis);
      if (condition.hidden) condition.querySelector('input').checked = false;
      const selected = new Set(jobs.map(rate => rate.id));
      selects.forEach((select, j) => {
        for (const option of select.options) {
          option.disabled = option.value !== select.value && selected.has(option.value);
        }
        const rate = rates.get(select.value);
        const row = select.closest('.order-job');
        row.querySelector('label').textContent = t.job + ' ' + (j + 1);
        row.querySelector('button').setAttribute('aria-label', [t.delete, caption, j + 1].join(' · '));
        const info = row.querySelector('.job-price');
        info.replaceChildren();
        if (rate) {
          const value = rate.diagnosis && approved ? t.free : rate.price;
          pair(info, rate.label, value);
        }
      });
      const subtotal = node.querySelector('.order-subtotal');
      subtotal.replaceChildren();
      const amount = !jobs.length ? '—' : display(device.subtotal);
      const known = device.unknown.length > 0 && device.subtotal !== null;
      pair(subtotal, known ? t.partial : t.subtotal, amount);
      pair(lines, title, device.issue || (known ? t.partial + ' · ' + amount : amount));
      for (const job of device.unknown) {
        pair(lines, job.rate.label, job.amount ? t.parts : t.quote);
      }
    });
    if (!order.jobs.length) {
      lines.append(element('p', '', t.empty));
    } else {
      if (!order.blocked) {
        if (order.labour) pair(lines, t.labour, display(order.labour));
        if (order.diagnosis) pair(lines, t.diagnostics, order.diagnosis.high ? display(order.diagnosis) : t.free);
        if (order.travel) pair(lines, t.travel, order.travel.amount ? money(order.travel.amount.low) : t.pending);
        if (order.jobs.some(j => !j.rate.place)) lines.append(element('p', 'order-alert', t.verify));
        if (order.devices.some(d => d.jobs.length > 1)) lines.append(element('p', 'order-alert', t.together));
      }
      pair(lines, order.partial && !order.blocked ? t.partial : t.total, display(order.total), 'estimate');
      lines.lastChild.lastChild.id = 'service-total';
    }
    summary.replaceChildren(lines);
  }

  root.addEventListener('click', event => {
    const target = event.target.closest('button[data-action]');
    if (!target) return;
    const unit = target.closest('.order-unit');
    let focus;
    switch (target.dataset.action) {
      case 'add-unit':
        focus = addUnit();
        break;
      case 'add-job':
        focus = addJob(unit);
        break;
      case 'delete-unit':
        focus = (unit.nextElementSibling || unit.previousElementSibling)?.querySelector('.order-model') || add;
        unit.remove();
        if (!list.childElementCount) {
          location.value = 'shop';
          km.value = '';
        }
        break;
      case 'delete-job': {
        const job = target.closest('.order-job');
        focus = (job.nextElementSibling || job.previousElementSibling)?.querySelector('select');
        job.remove();
        if (!focus) focus = addJob(unit);
        break;
      }
    }
    refresh();
    focus?.focus();
  });
  root.addEventListener('change', event => {
    const control = event.target;
    if (control === location && location.value === 'shop') km.value = '';
    if (control.matches('.order-service')) {
      const unit = control.closest('.order-unit');
      if (diagnostics.has(control.value)) unit.querySelector('input[type=checkbox]').checked = false;
    }
    if (control.matches('select, input[type=checkbox]')) refresh();
  });
  root.addEventListener('input', event => {
    if (event.target === km || event.target.matches('.order-model')) refresh();
  });
  addUnit();
  refresh();
})();
