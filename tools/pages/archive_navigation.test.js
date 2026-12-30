// Run with node --test tools/pages/archive_navigation.test.js.
const { test } = require('node:test');
const assert = require('node:assert/strict');
const { readFileSync } = require('node:fs');
const { resolve } = require('node:path');
const { runInNewContext } = require('node:vm');

function fixture(path, reducedMotion = false) {
  const html = readFileSync(resolve(__dirname, '../..', path), 'utf8');
  const source = html.split('/* ---------- navigation ---------- */')[1].split('const navLinks')[0];
  let click;
  const calls = [];
  const attrs = new Map();
  const target = {
    dataset: {},
    scrollIntoView: options => calls.push(['scroll', options.behavior, options.block]),
    focus: options => calls.push(['focus', options.preventScroll]),
    hasAttribute: name => attrs.has(name),
    setAttribute: (name, value) => attrs.set(name, value)
  };
  runInNewContext(source, {
    reduced: { matches: reducedMotion },
    document: {
      addEventListener(type, cb) { assert.equal(type, 'click'); click = cb; },
      getElementById: id => id === 'photos' ? target : null
    },
    history: { replaceState: (state, title, hash) => calls.push(['hash', hash]) }
  });
  return {
    calls, attrs,
    activate(options = {}, href = '#photos') {
      const a = href === null ? null : { getAttribute: () => href };
      const event = {
        button: 0, target: { closest: () => a },
        preventDefault: () => calls.push(['prevent']), ...options
      };
      click(event);
    }
  };
}

for (const path of ['0/index.html', 'en/0/index.html', '1/index.html', 'en/1/index.html']) {
  test(`${path}: modified and cancelled clicks remain native`, () => {
    const f = fixture(path);
    for (const options of [{ ctrlKey: true }, { metaKey: true }, { shiftKey: true },
      { altKey: true }, { button: 1 }, { button: 2 }, { defaultPrevented: true }]) {
      f.activate(options);
      assert.deepEqual(f.calls, [], JSON.stringify(options));
      assert.equal(f.attrs.size, 0);
    }
  });
  test(`${path}: plain and keyboard activations navigate and focus`, () => {
    for (const reduced of [false, true]) {
      const f = fixture(path, reduced);
      f.activate({}, '#missing');
      f.activate({}, null);
      assert.deepEqual(f.calls, []);
      f.activate({ detail: 0 }); // keyboard-generated click
      assert.deepEqual(f.calls, [['prevent'], ['scroll', reduced ? 'auto' : 'smooth', 'start'],
        ['focus', true], ['hash', '#photos']]);
      assert.equal(f.attrs.get('tabindex'), '-1');
      f.calls.length = 0;
      f.activate({ detail: 1 });
      assert.deepEqual(f.calls, [['prevent'], ['scroll', reduced ? 'auto' : 'smooth', 'start'],
        ['focus', true], ['hash', '#photos']]);
    }
  });
}
