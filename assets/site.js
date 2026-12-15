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

  // Marketplace: category filters. The address hash (#rings) picks a category, so the home page can link to one.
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

  // Product page: thumbnails switch the photo; the photo opens full screen, with arrows and keys for more.
  const media = document.querySelector('[data-photos]');
  if (media) {
    const photos = JSON.parse(media.dataset.photos);
    const main = media.querySelector('[data-main]');
    const thumbs = [...media.querySelectorAll('.thumb')];
    const box = document.querySelector('.lightbox');
    const big = box && box.querySelector('[data-lightbox-img]');
    const counter = box && box.querySelector('[data-lb-count]');
    let current = 0;
    const show = (i) => {
      current = (i + photos.length) % photos.length;
      const ph = photos[current];
      main.src = ph.src; main.alt = ph.alt;
      thumbs.forEach((t, n) => t.setAttribute('aria-pressed', String(n === current)));
      if (big) { big.src = ph.full; big.alt = ph.alt; }
      if (counter) counter.textContent = `${current + 1} of ${photos.length}`;
    };
    thumbs.forEach((t) => t.addEventListener('click', () => show(Number(t.dataset.index))));
    if (box && box.showModal) {
      media.querySelector('[data-zoom]').addEventListener('click', () => { show(current); box.showModal(); });
      box.addEventListener('click', (ev) => {
        const step = ev.target.closest('[data-step]');
        if (step) show(current + Number(step.dataset.step));
        else if (ev.target.closest('[data-close]') || ev.target === box) box.close();
      });
      box.addEventListener('keydown', (ev) => {
        if (photos.length > 1 && ev.key === 'ArrowRight') show(current + 1);
        if (photos.length > 1 && ev.key === 'ArrowLeft') show(current - 1);
      });
    }
  }

  // Small screens: the Menu button opens the main links; choosing one closes it.
  const menuBtn = document.querySelector('.menu-btn');
  const nav = document.getElementById('site-nav');
  if (menuBtn && nav) {
    const setOpen = (open) => { nav.classList.toggle('open', open); menuBtn.setAttribute('aria-expanded', String(open)); menuBtn.textContent = open ? 'Close' : 'Menu'; };
    menuBtn.addEventListener('click', () => setOpen(!nav.classList.contains('open')));
    nav.addEventListener('click', (ev) => { if (ev.target.closest('a')) setOpen(false); });
    document.addEventListener('keydown', (ev) => { if (ev.key === 'Escape') setOpen(false); });
  }

  const y = document.querySelector('[data-year]');
  if (y) y.textContent = new Date().getFullYear();
}
