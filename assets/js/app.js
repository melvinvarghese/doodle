/* Doodle lightweight client interactions: mobile nav, live filtering, download tracking */
(function () {
  // Mobile menu toggle
  const toggle = document.querySelector('[data-nav-toggle]');
  const nav = document.querySelector('[data-nav-list]');
  if (toggle && nav) {
    toggle.addEventListener('click', () => {
      const expanded = toggle.getAttribute('aria-expanded') === 'true';
      toggle.setAttribute('aria-expanded', String(!expanded));
      nav.classList.toggle('is-open', !expanded);
    });
  }

  // Live search & filter on /coloring-pages/
  const grid = document.querySelector('[data-filter-grid]');
  const searchInput = document.querySelector('#filter-search');
  const collectionSelect = document.querySelector('#filter-collection');
  const difficultySelect = document.querySelector('#filter-difficulty');
  const statusEl = document.querySelector('#filter-status');

  if (grid && searchInput && collectionSelect && difficultySelect) {
    const cards = Array.from(grid.querySelectorAll('[data-sheet-card]'));
    const applyFilters = () => {
      const terms = searchInput.value.trim().toLowerCase().split(/\s+/).filter(Boolean);
      const col = collectionSelect.value;
      const diff = difficultySelect.value;
      let visible = 0;

      for (const card of cards) {
        const hay = (card.dataset.search || '').toLowerCase();
        const matchTerms = terms.every((t) => hay.includes(t));
        const matchCol = !col || card.dataset.collection === col;
        const matchDiff = !diff || card.dataset.difficulty === diff;
        const show = matchTerms && matchCol && matchDiff;
        card.hidden = !show;
        if (show) visible += 1;
      }

      if (statusEl) {
        statusEl.textContent = visible === 0
          ? 'No coloring pages matched your filter. Try clearing the search box.'
          : `Showing ${visible} of ${cards.length} free printable coloring pages.`;
      }
    };

    searchInput.addEventListener('input', applyFilters);
    collectionSelect.addEventListener('change', applyFilters);
    difficultySelect.addEventListener('change', applyFilters);
  }

  // Privacy-friendly GA4 download event tracking (fires only if gtag is loaded)
  document.addEventListener('click', (event) => {
    const link = event.target.closest('a[data-track-download]');
    if (!link) return;
    if (typeof window.gtag === 'function') {
      window.gtag('event', 'file_download', {
        file_name: link.dataset.trackFile || '',
        paper_size: link.dataset.trackSize || '',
        collection_name: link.dataset.trackCollection || ''
      });
    }
  });
})();
