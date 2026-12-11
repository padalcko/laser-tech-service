(() => {
  const controls = document.querySelector('.case-filters');
  const grid = document.querySelector('.realizacje-grid');
  const indexNode = document.querySelector('[data-case-filter-index]');
  if (!controls || !grid || !indexNode) return;

  const nav = document.querySelector('.case-pagination');
  const selects = [...controls.querySelectorAll('select')];
  const status = controls.querySelector('[role="status"]');
  const original = [...grid.children];
  const staticNav = nav?.innerHTML || '';
  const pages = JSON.parse(controls.dataset.pages);
  const records = JSON.parse(indexNode.textContent);
  const pageForPath = new Map(pages.map((path, i) => [new URL(path, location.origin).pathname, i + 1]));
  const currentPage = pageForPath.get(location.pathname) || 1;
  const cardCache = new Map([[currentPage, original]]);
  let generation = 0;

  const cardPath = card => {
    const link = card.querySelector('.realizacja-card__link, .lts-card__cta');
    return link ? new URL(link.href, location.origin).pathname : '';
  };

  const loadPage = async pageNumber => {
    if (cardCache.has(pageNumber)) return cardCache.get(pageNumber);
    const response = await fetch(pages[pageNumber - 1]);
    if (!response.ok) throw new Error(String(response.status));
    const documentPage = new DOMParser().parseFromString(await response.text(), 'text/html');
    const cards = [...documentPage.querySelectorAll('.realizacje-grid > article')];
    cardCache.set(pageNumber, cards);
    return cards;
  };

  const filteredNav = (pageCount, activePage, token) => {
    if (!nav) return;
    nav.replaceChildren();
    nav.hidden = pageCount < 2;
    for (let page = 1; page <= pageCount; page++) {
      const button = document.createElement('button');
      button.type = 'button';
      button.textContent = String(page);
      if (page === activePage) button.setAttribute('aria-current', 'page');
      button.addEventListener('click', () => renderFiltered(token, page));
      nav.append(button);
    }
  };

  const renderFiltered = async (token, pageNumber) => {
    const values = Object.fromEntries(selects.map(select => [select.dataset.filter, select.value]));
    const matches = records.filter(record =>
      (!values.category || record.category === values.category) &&
      (!values.city || record.city === values.city)
    );
    const pageCount = Math.ceil(matches.length / 12);
    filteredNav(pageCount, pageNumber, token);
    if (!matches.length) {
      grid.replaceChildren();
      status.textContent = controls.dataset.empty;
      return;
    }

    status.textContent = `${controls.dataset.found}${matches.length}. ${controls.dataset.loading}`;
    const visible = matches.slice((pageNumber - 1) * 12, pageNumber * 12);
    try {
      const sourcePages = [...new Set(visible.map(record => pageForPath.get(new URL(pages[record.page - 1], location.origin).pathname)))];
      const groups = await Promise.all(sourcePages.map(async page => [page, await loadPage(page)]));
      if (token !== generation) return;
      const byPath = new Map(groups.flatMap(([, cards]) => cards.map(card => [cardPath(card), card])));
      const result = visible.map(record => byPath.get(new URL(record.href, location.origin).pathname)).filter(Boolean);
      grid.replaceChildren(...result);
      status.textContent = `${controls.dataset.found}${matches.length}`;
    } catch {
      if (token !== generation) return;
      grid.replaceChildren();
      status.textContent = controls.dataset.error;
    }
  };

  const applyFilters = () => {
    const active = selects.some(select => select.value);
    const token = ++generation;
    if (!active) {
      grid.replaceChildren(...original);
      if (nav) {
        nav.innerHTML = staticNav;
        nav.hidden = false;
      }
      status.textContent = '';
      return;
    }
    renderFiltered(token, 1);
  };

  controls.hidden = false;
  for (const select of selects) select.addEventListener('change', applyFilters);
  controls.querySelector('button').addEventListener('click', () => {
    for (const select of selects) select.value = '';
    applyFilters();
  });
})();
