(() => {
  const locales = { pl: 'pl-PL', ru: 'ru-RU', en: 'en-GB' };
  const unavailable = {
    pl: 'Brak dostępnych dodatkowych godzin',
    ru: 'Нет доступных дополнительных часов',
    en: 'No additional working hours available',
  };

  for (const calculator of document.querySelectorAll('[data-downtime-calculator][data-locale]')) {
    const fields = [...calculator.querySelectorAll('[data-downtime-input]')];
    if (!fields.length) continue;

    const language = calculator.dataset.locale;
    const number = new Intl.NumberFormat(locales[language], { maximumFractionDigits: 2 });
    const money = value => number.format(value) + '\u00a0PLN';
    const outputs = calculator.querySelectorAll('[data-downtime-value]');
    const update = () => {
      const values = {};
      let valid = true;
      for (const field of fields) {
        field.setAttribute('aria-invalid', String(!field.validity.valid));
        valid &&= field.validity.valid;
        values[field.dataset.downtimeInput] = field.value === '' ? null : field.valueAsNumber;
      }

      const {price, clients, days, minutes, repair, travel, shipping, reschedule, extraHours, hourly} = values;
      const appointments = clients * days;
      const moved = Math.round(appointments * reschedule / 100);
      const lost = (appointments - moved) * price;
      const hours = moved * minutes / 60;
      const recovery = extraHours > 0 ? number.format(Math.ceil(hours / extraHours))
        : hours === 0 ? '0' : unavailable[language];
      const onsite = repair + travel;
      const shipped = shipping === null ? null : repair + shipping;
      const staffing = hourly === null ? null : hours * hourly;
      const difference = shipped === null || staffing === null ? null : onsite - (shipped + staffing + lost);
      const results = [
        money(price * clients), money(price * appointments), number.format(appointments), money(lost),
        number.format(moved), number.format(hours), recovery, money(onsite),
        shipped === null ? null : money(shipped), staffing === null ? null : money(staffing),
        difference === null ? null : money(difference),
      ];

      for (const output of outputs) {
        const value = valid ? results[Number(output.dataset.downtimeValue)] : null;
        output.parentElement.hidden = value === null;
        output.textContent = value ?? '';
      }
    };
    calculator.addEventListener('input', update);
    update();
  }
})();
