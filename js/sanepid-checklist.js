(() => {
  'use strict';
  const checklist = document.querySelector('[data-sanepid-checklist]');
  if (!checklist) return;

  const storageKey = 'lts-sanepid-checklist-v1';
  const items = [...checklist.querySelectorAll('select')];
  const controls = checklist.querySelector('[data-check-controls]');
  const result = checklist.querySelector('[data-check-result]');
  const notice = checklist.querySelector('[data-check-notice]');
  const progress = checklist.querySelector('progress');
  const states = ['ready', 'attention', 'na'];
  const labels = checklist.dataset;
  const totals = states.map(state => {
    const stat = controls.querySelector(`[data-state="${state}"]`);
    stat.querySelector('dt').textContent = labels[state];
    return stat.querySelector('dd');
  });
  const groups = [...checklist.querySelectorAll('.lts-interactive__section')].map(section => ({
    counter: section.querySelector('[data-group-progress]'),
    items: [...section.querySelectorAll('select')]
  }));

  for (const item of items) {
    for (const state of states) {
      item.add(new Option(labels[state], state, state === 'attention', state === 'attention'));
    }
  }

  try {
    const saved = JSON.parse(localStorage.getItem(storageKey));
    if (Array.isArray(saved)) {
      items.forEach((item, index) => {
        if (states.includes(saved[index])) item.value = saved[index];
      });
    }
  } catch {
    // The checklist remains usable when storage is disabled.
  }

  function update() {
    const counts = { ready: 0, attention: 0, na: 0 };
    for (const item of items) {
      counts[item.value]++;
      item.dataset.state = item.value;
      item.closest('li').dataset.printState = item.selectedOptions[0].textContent;
    }
    for (const { counter, items: groupItems } of groups) {
      const ready = groupItems.filter(item => item.value === 'ready').length;
      counter.textContent = `${labels.ready}: ${ready}/${groupItems.length}`;
      counter.hidden = false;
    }

    const applicable = counts.ready + counts.attention;
    const percent = applicable ? Math.round(counts.ready / applicable * 100) : 0;
    states.forEach((state, index) => { totals[index].textContent = counts[state]; });
    progress.value = percent;
    progress.hidden = !applicable;
    result.textContent = applicable ? `${labels.progress}: ${percent}%` : labels.none;
    const complete = applicable > 0 && counts.attention === 0;
    notice.hidden = !complete;
    notice.textContent = complete ? labels.complete : '';
  }

  function save() {
    try {
      localStorage.setItem(storageKey, JSON.stringify(items.map(item => item.value)));
    } catch {
      // Progress remains available for the current page.
    }
    update();
  }

  items.forEach(item => { item.hidden = false; });
  controls.hidden = false;
  checklist.addEventListener('change', save);
  checklist.querySelector('[data-check-reset]').addEventListener('click', () => {
    items.forEach(item => { item.value = 'attention'; });
    save();
  });
  checklist.querySelector('[data-check-print]').addEventListener('click', () => {
    document.body.classList.add('lts-sanepid-print');
    try {
      window.print();
    } finally {
      document.body.classList.remove('lts-sanepid-print');
    }
  });
  update();
})();
