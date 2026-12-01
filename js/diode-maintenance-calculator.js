(() => {
  document.querySelectorAll('[data-downtime-calculator]').forEach((calculator) => {
    const fields = {
      treatments: calculator.querySelector('[data-calc-input="treatments"]'),
      price: calculator.querySelector('[data-calc-input="price"]'),
      days: calculator.querySelector('[data-calc-input="days"]'),
    };
    const output = calculator.querySelector('[data-calc-output]');
    const formatter = new Intl.NumberFormat(calculator.dataset.locale || 'pl-PL', {
      maximumFractionDigits: 0,
    });
    const bounds = { treatments: 100, price: 100000, days: 365 };

    const update = () => {
      const values = {};
      for (const [name, field] of Object.entries(fields)) {
        const parsed = field.value === '' ? 0 : Number(field.value);
        values[name] = Number.isFinite(parsed)
          ? Math.min(bounds[name], Math.max(0, parsed))
          : 0;
      }
      const total = values.treatments * values.price * values.days;
      output.textContent = `${formatter.format(Number.isFinite(total) ? total : 0)} PLN`;
    };

    Object.values(fields).forEach((field) => field.addEventListener('input', update));
  });
})();
