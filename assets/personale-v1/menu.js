(() => {
  const menu = document.querySelector('.section-menu');
  if (!menu) return;
  const toggle = menu.querySelector('summary');

  document.addEventListener('click', (event) => {
    if (!menu.open || menu.contains(event.target)) return;
    if (menu.contains(document.activeElement)) toggle.focus({ preventScroll: true });
    menu.open = false;
  });
  document.addEventListener('keydown', (event) => {
    if (event.key !== 'Escape' || event.defaultPrevented || !menu.open) return;
    if (menu.contains(document.activeElement)) toggle.focus({ preventScroll: true });
    menu.open = false;
  });
  menu.addEventListener('focusout', (event) => {
    if (event.relatedTarget && !menu.contains(event.relatedTarget)) menu.open = false;
  });
  menu.querySelector('nav').addEventListener('click', (event) => {
    const link = event.target.closest('a[aria-current="page"]');
    if (!link || event.metaKey || event.ctrlKey || event.shiftKey || event.altKey || event.button !== 0) return;
    event.preventDefault();
    toggle.focus({ preventScroll: true });
    menu.open = false;
  });
  window.addEventListener('pageshow', () => { menu.open = false; });
})();
