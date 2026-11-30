document.querySelectorAll('[data-downtime-calculator]').forEach((calculator) => {
  const defaults = { clients: 4, price: 300, days: 4, distance: 360 };
  const locale = calculator.dataset.locale || 'pl-PL';
  const money = new Intl.NumberFormat(locale, { useGrouping: 'always', maximumFractionDigits: 2 });
  const percent = new Intl.NumberFormat(locale, { minimumFractionDigits: 1, maximumFractionDigits: 1 });
  const fields = Object.fromEntries(Object.keys(defaults).map((key) => [key, calculator.querySelector(`[name="${key}"]`)]));
  const results = Object.fromEntries(['daily', 'lost', 'travel', 'difference', 'percentage'].map((key) => [key, calculator.querySelector(`[data-result="${key}"]`)]));
  const read = (key) => {
    const value = Number(fields[key].value);
    return Number.isFinite(value) && value >= 0 ? Math.min(value, 1000000) : 0;
  };
  const update = () => {
    const daily = read('clients') * read('price');
    const lost = daily * read('days');
    const travel = read('distance') * 1.4;
    const difference = lost - travel;
    for (const [key, value] of Object.entries({ daily, lost, travel, difference })) {
      results[key].textContent = `${money.format(value)} ${calculator.dataset.currency}`;
    }
    results.percentage.textContent = lost > 0 ? `${percent.format(travel / lost * 100)}%` : '—';
  };
  Object.values(fields).forEach((field) => {
    field.addEventListener('input', update);
    field.addEventListener('change', () => {
      if (!Number.isFinite(Number(field.value)) || Number(field.value) < 0) field.value = 0;
      if (Number(field.value) > 1000000) field.value = 1000000;
      update();
    });
  });
  calculator.querySelector('[data-reset]').addEventListener('click', () => {
    for (const [key, value] of Object.entries(defaults)) fields[key].value = value;
    update();
  });
  update();
});
