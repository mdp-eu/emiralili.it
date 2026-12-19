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

;(() => {
  if (document.querySelector('script[src^="/assets/personale-v1/ritmo.js"]')) return;
  const node=document.createElement('script');
  node.src='/assets/personale-v1/ritmo.js?v=20261219';
  document.head.appendChild(node);
})();
