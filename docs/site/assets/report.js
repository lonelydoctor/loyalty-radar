(() => {
  const freshness = document.querySelector('.report-freshness');
  const age = document.querySelector('#report-age');
  if (freshness && age) {
    const refreshAge = () => {
      const generated = Date.parse(freshness.dataset.generatedAt);
      const elapsed = Date.now() - generated;
      if (!Number.isFinite(generated) || elapsed < 0) return;
      const days = Math.floor(elapsed / 86400000);
      const stale = elapsed > Number(freshness.dataset.staleDays) * 86400000;
      freshness.dataset.freshness = stale ? 'stale' : 'recent';
      age.textContent = (stale ? freshness.dataset.stale : freshness.dataset.recent).replace('{days}', String(days));
    };
    refreshAge();
    setInterval(refreshAge, 60000);
    document.addEventListener('visibilitychange', refreshAge);
    window.addEventListener('pageshow', refreshAge);
  }
  const form = document.querySelector('.report-filters');
  const search = document.querySelector('#report-search');
  const vertical = document.querySelector('#report-vertical');
  const action = document.querySelector('#report-action');
  const priority = document.querySelector('#report-priority');
  const results = document.querySelector('#report-results');
  const empty = document.querySelector('#report-empty');
  if (!form || !search || !vertical || !action || !priority || !results || !empty) return;
  const cards = [...document.querySelectorAll('.event')].map(card => ({
    node: card,
    search: card.dataset.search.toLowerCase(),
    verticals: JSON.parse(card.dataset.verticals),
  }));
  const apply = () => {
    const words = search.value.trim().toLowerCase().split(/\s+/).filter(Boolean);
    const laneCounts = {};
    let visible = 0;
    cards.forEach(({node, search: haystack, verticals}) => {
      node.hidden = Boolean(
        !words.every(word => haystack.includes(word)) ||
        (vertical.value && !verticals.includes(vertical.value)) ||
        (action.value && node.dataset.action !== action.value) ||
        (priority.value && node.dataset.priority !== priority.value)
      );
      if (!node.hidden) {
        visible += 1;
        laneCounts[node.dataset.lane] = (laneCounts[node.dataset.lane] || 0) + 1;
      }
    });
    results.textContent = results.dataset.template.replace('{count}', String(visible)).replace('{total}', String(cards.length));
    empty.hidden = visible !== 0;
    document.querySelectorAll('[data-lane-count]').forEach(node => {
      node.textContent = String(laneCounts[node.dataset.laneCount] || 0).padStart(2, '0');
    });
    document.querySelectorAll('[data-lane-empty]').forEach(node => {
      node.hidden = Boolean(laneCounts[node.dataset.laneEmpty]);
    });
  };
  search.addEventListener('input', apply);
  [vertical, action, priority].forEach(control => control.addEventListener('change', apply));
  form.addEventListener('submit', event => event.preventDefault());
  form.addEventListener('reset', event => {
    event.preventDefault();
    [search, vertical, action, priority].forEach(control => { control.value = ''; });
    apply();
    search.focus();
  });
  form.hidden = false;
  apply();
})();
