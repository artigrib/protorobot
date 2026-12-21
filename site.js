/* Shared header behaviour for every page of protorobot.cz. Markup: tools/pages/chrome.py, styles: /site.css. */
(() => {
  'use strict';
  const sh = document.getElementById('sh');
  if (!sh) return;
  const root = document.documentElement;
  const btn = sh.querySelector('.sh__burger'), menu = sh.querySelector('.sh__menu');
  const wide = matchMedia('(min-width:1140px)'), phone = matchMedia('(max-width:820px)');
  const reduced = matchMedia('(prefers-reduced-motion: reduce)');
  if (sh.querySelector('.sh__sub')) root.classList.add('sh-has-sub');

  // Keep the section or recording when switching languages. The workshop
  // finder already serializes its active filters into the other city's link;
  // reuse that fragment rather than maintaining a second filter format here.
  const finder = document.getElementById('finder');
  const cityLink = finder && document.querySelector('.cities a:not([aria-current])');
  const languageLinks = [...document.querySelectorAll('.sh__lang, .sf a[hreflang]')]
    .map(link => ({ link, path: link.getAttribute('href') }));
  const syncSection = () => {
    const id = location.hash.slice(1);
    const known = id && (document.getElementById(id) || document.getElementById('rec-' + id));
    const filters = cityLink?.hash;
    const fragment = filters?.startsWith('#find?') ? filters : (known ? location.hash : '');
    for (const { link, path } of languageLinks) link.setAttribute('href', path + fragment);
  };
  syncSection();
  addEventListener('hashchange', syncSection);
  addEventListener('pageshow', syncSection);
  for (const { link } of languageLinks) {
    for (const event of ['focus', 'pointerdown', 'click']) link.addEventListener(event, syncSection);
  }
  if (cityLink) {
    finder.addEventListener('input', syncSection);
    // The finder updates its city link in a frame after native form reset.
    finder.addEventListener('reset', () => requestAnimationFrame(syncSection));
  }

  /* ---------- the menu behind the burger ---------- */
  const isOpen = () => sh.classList.contains('sh--open');
  const setOpen = open => {
    sh.classList.toggle('sh--open', open);
    menu.hidden = !open;
    btn.setAttribute('aria-expanded', String(open));
    root.classList.toggle('sh-lock', open);
    document.querySelectorAll('main, footer, .wrap').forEach(el => { el.inert = open; });
    if (open) sh.classList.remove('sh--away');
  };
  sh.addEventListener('focusin', () => sh.classList.remove('sh--away'));
  btn.addEventListener('click', () => setOpen(!isOpen()));
  menu.addEventListener('click', e => { if (e.target.closest('a')) setOpen(false); });
  document.addEventListener('keydown', e => { if (e.key === 'Escape' && isOpen()) { setOpen(false); btn.focus(); } });
  wide.addEventListener?.('change', () => { if (wide.matches && isOpen()) setOpen(false); });

  /* ---------- over a hero the bar is clear; past it, and on pages without one, it is solid ---------- */
  const hero = sh.classList.contains('sh--over') ? document.querySelector('.hero') : null;
  let heroVisible = !!hero;
  const paint = () => { sh.classList.toggle('sh--solid', !heroVisible); sh.classList.toggle('sh--overhero', heroVisible); };
  paint();
  if (hero && 'IntersectionObserver' in window) {
    new IntersectionObserver(([e]) => { heroVisible = e.isIntersecting; paint(); }, { threshold: 0.08 }).observe(hero);
  }

  /* ---------- on phones the bar steps away while reading down and returns on any scroll up ---------- */
  let lastY = scrollY;
  addEventListener('scroll', () => {
    const y = scrollY, d = y - lastY;
    if (Math.abs(d) < 6) return;
    lastY = y;
    sh.classList.toggle('sh--away', phone.matches && d > 0 && y > 160 && !isOpen() && !sh.contains(document.activeElement));
  }, { passive: true });

  /* ---------- the wordmark on the home page goes back to the top instead of reloading ---------- */
  const brand = sh.querySelector('.sh__brand');
  if (brand && sh.classList.contains('sh--home')) {
    brand.addEventListener('click', e => { e.preventDefault(); setOpen(false); scrollTo({ top: 0, behavior: reduced.matches ? 'auto' : 'smooth' }); });
  }
})();
