/* Progressive enhancement: content remains readable without this script. */
(() => {
  const script = document.currentScript;
  const version = script?.src.split('?')[1] || 'v=20261219';
  const css = '/assets/personale-v1/ritmo.css?' + version;
  const start = () => {
    const main = document.querySelector('main') || document.querySelector('.project-hub')?.parentElement;
    if (!main || document.querySelector('meta[http-equiv="refresh" i]')) return;
    if (!document.querySelector('link[href^="/assets/personale-v1/ritmo.css"]')) {
      const link = document.createElement('link');
      link.rel = 'stylesheet'; link.href = css;
      document.head.append(link);
    }
    const motionOff = matchMedia('(prefers-reduced-motion: reduce)');
    if (!('IntersectionObserver' in window) || motionOff.matches) return;
    const photo = 'figure:not(.vetrina-cover), .geo-hero > picture, .portrait';
    const copy = '.bio-hero-copy > :is(h1,p,a), .bio-section-head, .pol-copy, .ri-copy > :is(h2,h3,p,.bio-row), .ri-hero-copy > *, .imp-method-list > li, .imp-company, .book > :not(figure), .books-hero > div, .lead-grid > div, .body-section > h2, .body-section .note, .cv-hero h1, .cv-direct h2, .cv-social h2, .cv-sites h2, .geo-hero .shell > :is(h1,p), .geo-cards > .geo-card, .geo-section > h2, .geo-method .shell > h2, .geo-percorso-hero .geo-percorso-shell > :is(h1,p), .geo-percorso-library h2, .split-content > .body-copy, .project-hub h2';
    const home = location.pathname === '/' || location.pathname === '/index.html';
    const dossier = main.matches('.report, [data-dossier-edition], .article-shell');
    const ignore = '.vetrina, .vetrina-track, .section-menu, [role="dialog"], form, [hidden], .site-photo-notes, .dossier-index, .geo-discover .geo-card, .geo-percorso-library .geo-card';
    const animation = {
      rise: [
        { opacity: 0, transform: 'translateY(100%)' },
        { opacity: 1, transform: 'none' }
      ],
      fade: [{opacity: 0}, {opacity: 1}]
    };
    const seen = new WeakSet();
    const seenAnimations = new Set();
    function onScreen(el) {
      const box = el.getBoundingClientRect();
      return box.bottom > 0 && box.top < (window.innerHeight || 0);
    }
    let deepLink = null;
    try { if (location.hash) deepLink = document.getElementById(decodeURIComponent(location.hash.slice(1))); } catch {}
    const observer = new IntersectionObserver(entries => {
      entries.forEach(({isIntersecting,target: el}) => {
        if (!isIntersecting) return;
        observer.unobserve(el);
        if (motionOff.matches || !el.animate || el.contains(document.activeElement)) return;
        const fade = el.matches(photo) || dossier;
        const n = Number(el.dataset.ritmoDelay || 0);
        const running = el.animate(fade ? animation.fade : animation.rise, {
          duration: fade ? 2000 : 1250,
          delay: Number.isFinite(n) ? Math.min(400, Math.max(0, n)) : 0,
          easing: 'ease',
          fill: 'backwards'
        });
        el.dataset.ritmoActive = fade ? 'fade' : 'rise';
        seenAnimations.add(running);
        const done = () => { seenAnimations.delete(running); delete el.dataset.ritmoActive; };
        running.addEventListener('finish',done,{once:true});
        running.addEventListener('cancel',done,{once:true});
        el.addEventListener('focusin',()=>running.cancel(),{once:true});
      });
    },{threshold:.02,rootMargin:'0px 0px -24px'});
    const nodes = dossier
      ? main.querySelectorAll('.report-cover, .report-body figure, .article-wrap figure, .sources > h2, .internal-links > h2, .author-box > h2')
      : home
        ? main.querySelectorAll('.spotlight > .section-top h2, .books h2, .paths h2, .search-panel h2, .book-band img, .paths .path-card > h3')
        : main.querySelectorAll(photo + ',' + copy);
    main.querySelectorAll('.imp-method-list, .geo-cards, .ri-actions').forEach(group => {
      Array.from(group.children).slice(0,3).forEach((el,i) => { el.dataset.ritmoDelay = String(200 * i); });
    });
    nodes.forEach(el => {
      if (seen.has(el) || el.closest(ignore) || el.closest('.reveal') || (deepLink && (el.contains(deepLink) || deepLink.contains(el)))) return;
      seen.add(el);
      if (onScreen(el)) return; // Never hide the initially visible content.
      const bounds = el.getBoundingClientRect();
      if (bounds.width && bounds.height && bounds.height < window.innerHeight * 1.15) observer.observe(el);
    });
    const cancelInFlight = () => seenAnimations.forEach(a => a.cancel());
    addEventListener('hashchange',cancelInFlight);
    addEventListener('beforeprint',cancelInFlight);
    motionOff.addEventListener?.('change',()=> { if(motionOff.matches) cancelInFlight(); });
    document.documentElement.dataset.ritmo = '20261219';
  };
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded',start,{once:true});
  else start();
})();
