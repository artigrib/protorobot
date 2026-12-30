// Run with node --test tools/pages/language_navigation.test.js.
const { test } = require('node:test');
const assert = require('node:assert/strict');
const { readFileSync } = require('node:fs');
const { resolve } = require('node:path');
const { runInNewContext } = require('node:vm');
const source = readFileSync(resolve(__dirname, '../../site.js'), 'utf8');

function fixture(path, { workshop = true, hash = '', filters = '', explicit = null } = {}) {
  const frames = [];
  const page = new EventTarget();
  const location = { hash };
  const node = () => Object.assign(new EventTarget(), {
    classList: { add() {}, remove() {}, toggle() {}, contains() { return false; } },
    setAttribute() {}
  });
  const finder = node();
  const city = { hash: filters };
  // The actual finder registers these handlers before the deferred header script.
  let next = filters;
  finder.addEventListener('input', () => { city.hash = next; });
  finder.addEventListener('reset', () => frames.push(() => { city.hash = ''; }));
  page.addEventListener('pageshow', () => { city.hash = next; });
  const links = Array.from({ length: 2 }, () => Object.assign(node(), {
    href: path + (explicit || ''),
    dataset: explicit === null ? {} : { filters: explicit },
    getAttribute() { return this.href; },
    setAttribute(name, value) { assert.equal(name, 'href'); this.href = value; }
  }));
  const button = node(), menu = node();
  const header = Object.assign(node(), {
    querySelector(selector) {
      return { '.sh__burger': button, '.sh__menu': menu }[selector] || null;
    },
    querySelectorAll(selector) {
      assert.equal(selector, '.sh__nav a, .sh__sub a, .sh__cta');
      return []; // Desktop menu focus is exercised separately in menu_focus.test.js.
    }
  });
  const document = Object.assign(node(), {
    documentElement: node(),
    getElementById(id) {
      if (id === 'sh') return header;
      if (id === 'finder') return workshop ? finder : null;
      return ['m5', 'h-list', 'rec-01', 'photos'].includes(id) ? {} : null;
    },
    querySelector(selector) {
      return workshop && selector === '.cities a:not([aria-current])' ? city : null;
    },
    querySelectorAll(selector) {
      return selector === '.sh__lang, .sf a[hreflang]' ? links : [];
    }
  });
  runInNewContext(source, {
    document, location, window: page, scrollY: 0,
    matchMedia: () => ({ matches: false }),
    addEventListener: page.addEventListener.bind(page),
    requestAnimationFrame: cb => frames.push(cb)
  });
  const emit = (target, type) => target.dispatchEvent(new Event(type));
  return {
    check(suffix) { assert.deepEqual(links.map(a => a.href), [path + suffix, path + suffix]); },
    input(value) { next = value; emit(finder, 'input'); },
    explicit(value) { links.forEach(a => { a.dataset.filters = value; }); },
    reset() { next = ''; emit(finder, 'reset'); frames.splice(0).forEach(cb => cb()); },
    restore(value) { next = value; emit(page, 'pageshow'); },
    navigate(value) { location.hash = value; emit(page, 'hashchange'); },
    activate(value, event = 'click') { location.hash = value; links.forEach(a => emit(a, event)); }
  };
}

for (const path of ['/en/dilny/', '/dilny/', '/en/dilny/brno/', '/dilny/brno/']) {
  test(`${path} preserves bilingual workshop filters in both links`, () => {
    const f = fixture(path, { filters: '#find?q=3D+tisk&access=public' });
    f.check('#find?q=3D+tisk&access=public');
    f.input('#find?q=p%C3%A1jen%C3%AD+%26+CNC&access=members&access=students');
    f.check('#find?q=p%C3%A1jen%C3%AD+%26+CNC&access=members&access=students');
    f.navigate('#h-list');
    f.check('#find?q=p%C3%A1jen%C3%AD+%26+CNC&access=members&access=students');
    f.reset();
    f.check('#h-list');
    f.navigate('');
    f.check('');
    f.restore('#find?access=public');
    f.check('#find?access=public');
  });
}

test('keeps the existing section and recording behavior without filters', () => {
  const f = fixture('/en/0/', { workshop: false, hash: '#photos' });
  f.check('#photos');
  f.activate('#01');
  f.check('#01');
  f.navigate('#unknown');
  f.check('');
  const brno = fixture('/en/dilny/brno/', { hash: '#m5' });
  brno.check('#m5');
});

test('national and city workshop links preserve full finder state without a duplicate fragment', () => {
  for (const path of ['/en/dilny/cesko/', '/dilny/cesko/', '/en/dilny/', '/dilny/']) {
    const shared = '#find?q=laser&access=public&tool=laser&pick=one';
    const full = shared + '&region=JM&hands=1&compare=1';
    const f = fixture(path, { filters: shared, explicit: full });
    f.check(full);
    f.navigate('#h-list');
    f.check(full);
    const changed = '#find?region=PR&hands=1';
    f.explicit(changed);
    f.input('');
    f.check(changed);
    f.explicit('');
    f.reset();
    f.check('#h-list');
    f.navigate('');
    f.check('');
  }
});

test('refreshes both language links before keyboard and pointer navigation', () => {
  for (const path of ['/en/0/', '/0/']) {
    const f = fixture(path, { workshop: false });
    for (const event of ['focus', 'pointerdown', 'click']) {
      f.activate('#photos', event);
      f.check('#photos');
      f.activate('#unknown', event);
      f.check('');
    }
  }
});
