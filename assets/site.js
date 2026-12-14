{
  // Each slide plays its entrance once, the first time it comes into view,
  // and the slide dots and top nav show which slide you're on.
  const slides = [...document.querySelectorAll('.slide')];
  const links = [...document.querySelectorAll('.dots a, .nav a')];
  const mark = (id) => links.forEach((a) => {
    if (a.hash === '#' + id) a.setAttribute('aria-current', 'true'); else a.removeAttribute('aria-current');
  });

  if ('IntersectionObserver' in window && slides.length) {
    const io = new IntersectionObserver((entries) => {
      for (const e of entries) {
        if (e.isIntersecting) { e.target.classList.add('on'); mark(e.target.id); }
      }
    }, { rootMargin: '-45% 0px -45% 0px' }); // a slide counts once it crosses the middle of the screen
    slides.forEach((s) => io.observe(s));
  } else {
    slides.forEach((s) => s.classList.add('on'));
  }

  const y = document.querySelector('[data-year]');
  if (y) y.textContent = new Date().getFullYear();
}
