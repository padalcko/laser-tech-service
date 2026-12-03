(() => {
  const page = document.querySelector('.error-codes-page');
  const form = page.querySelector('.error-catalog__filters');
  const { query, manufacturer, model, technology, category, sourceType } = form.elements;
  const count = form.querySelector('[data-error-count]');
  const empty = page.querySelector('[data-error-empty]');
  const fold = value => value.normalize('NFKC').toLowerCase();
  const compactCodes = value => value.replace(/\b([a-z])(?:\s*[-–]\s*|\s+)(\d+)\b/g, '$1$2');
  const entries = Array.from(page.querySelectorAll('.error-card'), card => ({
    card,
    fields: card.dataset,
    text: compactCodes(fold(card.textContent.replace(/\s+/g, ' '))),
    codes: fold(card.dataset.codes).split(' ')
  }));
  const knownCodes = new Set(entries.flatMap(({ codes }) => codes).filter(Boolean));
  const modelOptions = Array.from(model.options);
  const filters = [[manufacturer, 'manufacturer'], [model, 'model'], [technology, 'technology'],
    [category, 'category'], [sourceType, 'sourcetype']];

  function updateModels() {
    const previous = model.value;
    const available = new Set(entries
      .filter(({ fields }) => !manufacturer.value || fields.manufacturer === manufacturer.value)
      .map(({ fields }) => fields.model));
    model.replaceChildren(...modelOptions.filter(option => !option.value || available.has(option.value)));
    model.value = available.has(previous) ? previous : '';
  }

  function updateResults() {
    const terms = compactCodes(fold(query.value.trim())).split(/\s+/).filter(Boolean);
    let matches = 0;
    for (const { card, fields, text, codes } of entries) {
      const match = filters.every(([control, field]) => !control.value || fields[field] === control.value)
        && terms.every(term => {
          if (knownCodes.has(term)) return codes.includes(term);
          if (/^[a-z]\d+$/.test(term)) return new RegExp('\\b' + term + '\\b').test(text);
          return text.includes(term);
        });
      card.hidden = !match;
      if (match) matches++;
    }
    count.textContent = matches;
    empty.hidden = matches !== 0;
  }

  function expandFragment() {
    const entry = entries.find(({ card }) => '#' + card.id === location.hash);
    if (!entry) return;
    if (entry.card.hidden) form.reset();
    entry.card.querySelector('details').open = true;
  }

  form.addEventListener('submit', event => event.preventDefault());
  query.addEventListener('input', updateResults);
  form.addEventListener('change', event => {
    if (event.target === manufacturer) updateModels();
    updateResults();
  });
  form.addEventListener('reset', () => {
    // Restore every option before the native reset, then read the reset values.
    model.replaceChildren(...modelOptions);
    setTimeout(updateResults, 0);
  });
  window.addEventListener('hashchange', expandFragment);
  updateModels();
  updateResults();
  expandFragment();
  form.hidden = false;
})();
