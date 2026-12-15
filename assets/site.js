{
  // Home: each slide plays its entrance once, the first time it crosses the middle of the screen,
  // and the slide dots and top nav show which slide you're on.
  const slides = [...document.querySelectorAll('.slide[id]')];
  const links = [...document.querySelectorAll('.dots a, .nav a')];
  const mark = (id) => links.forEach((a) => {
    if (a.hash === '#' + id) a.setAttribute('aria-current', 'true');
    else if (a.hash) a.removeAttribute('aria-current');
  });
  if ('IntersectionObserver' in window && slides.length) {
    const io = new IntersectionObserver((entries) => {
      for (const e of entries) if (e.isIntersecting) { e.target.classList.add('on'); mark(e.target.id); }
    }, { rootMargin: '-45% 0px -45% 0px' });
    slides.forEach((s) => io.observe(s));
  }
  document.querySelectorAll('.slide').forEach((s) => { if (!('IntersectionObserver' in window) || !s.id) s.classList.add('on'); });

  // Home: arrows move the featured-products rail by one card.
  const rail = document.querySelector('.rail');
  document.querySelectorAll('[data-scroll]').forEach((b) => b.addEventListener('click', () => {
    if (!rail) return;
    const card = rail.querySelector('.item');
    const step = card ? card.getBoundingClientRect().width + 20 : 300;
    rail.scrollBy({ left: step * Number(b.dataset.scroll), behavior: 'smooth' });
  }));

  // Shop: category filters. The address hash (#rings) picks a category, so the home page can link to one.
  const chips = [...document.querySelectorAll('.chip[data-filter]')];
  const items = [...document.querySelectorAll('.grid .item')];
  const count = document.querySelector('[data-count]');
  const apply = (cat) => {
    if (!chips.some((c) => c.dataset.filter === cat)) cat = 'all';
    chips.forEach((c) => c.setAttribute('aria-pressed', String(c.dataset.filter === cat)));
    let shown = 0;
    items.forEach((it) => { const on = cat === 'all' || it.dataset.cat === cat; it.hidden = !on; if (on) shown++; });
    if (count) count.textContent = shown;
  };
  if (chips.length) {
    chips.forEach((c) => c.addEventListener('click', () => {
      apply(c.dataset.filter);
      history.replaceState(null, '', c.dataset.filter === 'all' ? location.pathname : '#' + c.dataset.filter);
    }));
    apply(location.hash.slice(1) || 'all');
    window.addEventListener('hashchange', () => apply(location.hash.slice(1) || 'all'));
  }

  // Product page: thumbnails swap the main photo.
  const mainImg = document.querySelector('[data-main]');
  document.querySelectorAll('.thumb').forEach((t, _, all) => t.addEventListener('click', () => {
    if (mainImg) mainImg.src = t.dataset.src;
    all.forEach((x) => x.setAttribute('aria-pressed', String(x === t)));
  }));

  const y = document.querySelector('[data-year]');
  if (y) y.textContent = new Date().getFullYear();
}
