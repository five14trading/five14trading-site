{
  const head = document.querySelector('.site-head');
  const onScroll = () => head && head.classList.toggle('scrolled', window.scrollY > 16);
  onScroll();
  window.addEventListener('scroll', onScroll, { passive: true });

  // Product cards rise in once, when the grid first comes into view.
  const grid = document.querySelector('.products');
  if (grid) {
    if ('IntersectionObserver' in window) {
      const io = new IntersectionObserver((entries) => {
        if (entries.some((e) => e.isIntersecting)) { grid.classList.add('in'); io.disconnect(); }
      }, { threshold: 0.15 });
      io.observe(grid);
    } else {
      grid.classList.add('in');
    }
  }

  const y = document.querySelector('[data-year]');
  if (y) y.textContent = new Date().getFullYear();
}
