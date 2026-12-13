{
  const head = document.querySelector('.site-head');
  const onScroll = () => head && head.classList.toggle('scrolled', window.scrollY > 24);
  onScroll();
  window.addEventListener('scroll', onScroll, { passive: true });

  const items = document.querySelectorAll('.reveal');
  if ('IntersectionObserver' in window) {
    const io = new IntersectionObserver((entries) => {
      for (const e of entries) {
        if (!e.isIntersecting) continue;
        e.target.classList.add('in');
        e.target.querySelectorAll('.modules span').forEach((s, i) => { s.style.transitionDelay = (0.25 + i * 0.05) + 's'; });
        io.unobserve(e.target);
      }
    }, { threshold: 0.2 });
    items.forEach((el) => io.observe(el));
  } else {
    items.forEach((el) => el.classList.add('in'));
  }

  const y = document.querySelector('[data-year]');
  if (y) y.textContent = new Date().getFullYear();
}
