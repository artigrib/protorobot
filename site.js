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
    .map(link => ({ link, path: link.getAttribute('href').split('#')[0] }));
  const syncSection = () => {
    const id = location.hash.slice(1);
    const known = id && (document.getElementById(id) || document.getElementById('rec-' + id));
    const filters = cityLink?.hash;
    const fragment = filters?.startsWith('#find?') ? filters : (known ? location.hash : '');
    for (const { link, path } of languageLinks) {
      // The national workshop finder can carry region and comparison state
      // that is deliberately absent from the city navigation links.
      const explicit = link.dataset?.filters;
      link.setAttribute('href', path + (explicit?.startsWith('#find?') ? explicit : fragment));
    }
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
  const background = new Map();
  const setOpen = open => {
    if (open === isOpen()) return;
    sh.classList.toggle('sh--open', open);
    menu.hidden = !open;
    btn.setAttribute('aria-expanded', String(open));
    root.classList.toggle('sh-lock', open);
    if (open) {
      sh.classList.remove('sh--away');
      if (!sh.contains(document.activeElement)) btn.focus();
      document.querySelectorAll('.skip, main, footer, .wrap').forEach(el => {
        background.set(el, el.inert);
        el.inert = true;
      });
    } else {
      for (const [el, inert] of background) el.inert = inert;
      background.clear();
    }
  };
  sh.addEventListener('focusin', () => sh.classList.remove('sh--away'));
  btn.addEventListener('click', () => setOpen(!isOpen()));
  menu.addEventListener('click', e => {
    const link = e.target.closest('a');
    // New-tab and modified clicks leave this page open; keep its focus intact.
    if (!link || e.defaultPrevented || e.button !== 0 || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey || link.target === '_blank') return;
    if (menu.contains(document.activeElement)) btn.focus();
    setOpen(false);
  });
  document.addEventListener('keydown', e => { if (e.key === 'Escape' && isOpen()) { setOpen(false); btn.focus(); } });
  const desktopLinks = [...sh.querySelectorAll('.sh__nav a, .sh__sub a, .sh__cta')];
  const focusDesktop = (href = null) => {
    const visible = desktopLinks.filter(link => link.getClientRects().length);
    const peer = href && visible.find(link => link.getAttribute('href') === href);
    (peer || visible.find(link => link.hasAttribute('aria-current')) || visible[0])?.focus({ preventScroll: true });
  };
  // Some browsers blur a link hidden by the media query before dispatching
  // its change event. Recover only focus lost from the disappearing controls.
  sh.addEventListener('focusout', e => {
    if (!wide.matches && !e.relatedTarget && desktopLinks.includes(e.target) && !e.target.getClientRects().length) {
      btn.focus({ preventScroll: true });
    } else if (wide.matches && !isOpen() && !e.relatedTarget && e.target === btn && !btn.getClientRects().length) {
      focusDesktop();
    }
  });
  wide.addEventListener?.('change', () => {
    if (!wide.matches) {
      if (desktopLinks.includes(document.activeElement)) btn.focus({ preventScroll: true });
      return;
    }
    if (!isOpen()) {
      if (document.activeElement === btn) focusDesktop();
      return;
    }
    // The burger and mobile links disappear at this breakpoint. Capture the
    // focused destination before closing, then move focus to a visible peer.
    const active = document.activeElement;
    const fromMenu = menu.contains(active);
    const needsFocus = fromMenu || active === btn || active === document.body || !active;
    const href = fromMenu ? active.getAttribute('href') : null;
    setOpen(false);
    if (needsFocus) focusDesktop(href);
  });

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
  // A hidden phone header must not stay hidden after a viewport change.
  phone.addEventListener?.('change', () => {
    lastY = scrollY;
    sh.classList.remove('sh--away');
  });
  addEventListener('scroll', () => {
    const y = scrollY, d = y - lastY;
    if (Math.abs(d) < 6) return;
    lastY = y;
    sh.classList.toggle('sh--away', phone.matches && d > 0 && y > 160 && !isOpen() && !sh.contains(document.activeElement));
  }, { passive: true });

  /* ---------- the wordmark on the home page goes back to the top instead of reloading ---------- */
  const brand = sh.querySelector('.sh__brand');
  if (brand && sh.classList.contains('sh--home')) {
    brand.addEventListener('click', e => {
      if (e.defaultPrevented || e.button !== 0 || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return;
      e.preventDefault();
      setOpen(false);
      // Returning to the top is navigation too: clear the old section, keep
      // the query string and let Back return to the previous section.
      if (location.hash) {
        history.pushState(history.state, '', location.pathname + location.search);
        syncSection();
      }
      // The wordmark becomes hidden over the hero. Move focus to the
      // existing main landmark before scrolling so keyboard navigation continues there.
      document.getElementById('main')?.focus({ preventScroll: true });
      scrollTo({ top: 0, behavior: reduced.matches ? 'auto' : 'smooth' });
    });
  }
})();
