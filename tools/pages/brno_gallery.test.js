// Run with node --test tools/pages/brno_gallery.test.js.
const { test } = require('node:test');
const assert = require('node:assert/strict');
const { readFileSync } = require('node:fs');
const { resolve } = require('node:path');
const { runInNewContext } = require('node:vm');

function fixture(html) {
  const node = () => {
    const listeners = {};
    return {
      classList: { add() {}, remove() {} },
      addEventListener(type, cb) { (listeners[type] ??= []).push(cb); },
      emit(type, options = {}) {
        let intercepted = false;
        const event = { button: 0, target: this, preventDefault() { intercepted = true; }, ...options };
        for (const cb of listeners[type] || []) cb(event);
        return intercepted;
      },
      focus(opts) { document.activeElement = this; this.preventScroll = opts.preventScroll; }
    };
  };
  const page = node(), dialog = node();
  const links = Array.from({ length: 20 }, (_, i) => ({
    ...node(), href: i + '.jpg', dataset: { full: i + '.webp' }, querySelector: () => ({ alt: String(i) })
  }));
  const controls = {};
  dialog.querySelector = s => controls[s] ??= node();
  dialog.dataset = { of: 'of' };
  dialog.showModal = () => { dialog.open = true; };
  dialog.close = () => { dialog.open = false; };
  const document = Object.assign(node(), {
    documentElement: node(),
    getElementById: id => id === 'lb' ? dialog : null,
    querySelectorAll: s => s === '.gal a[data-full]' ? links : []
  });
  const history = {
    backCalls: 0, back() { this.backCalls++; }, pushState() {}
  };
  const viewer = html.match(/<script>\s*(\/\* photo viewer:[\s\S]*?)<\/script>/)[1];
  runInNewContext(viewer, { document, history, Image: class {}, addEventListener: page.addEventListener });
  return { page, dialog, links, document, history,
    stage: controls['.lb__stage'], original: controls['.lb__orig'] };
}

for (const path of ['1/index.html', 'en/1/index.html']) {
  const html = readFileSync(resolve(__dirname, '../..', path), 'utf8');
  test(path + ' leaves modified clicks on original photos to the browser', () => {
    const f = fixture(html);
    for (const opts of [{ metaKey: true }, { ctrlKey: true }, { altKey: true }, { shiftKey: true },
      { button: 1 }, { button: 2 }, { defaultPrevented: true }]) {
      assert.equal(f.links[0].emit('click', opts), false);
      assert.ok(!f.dialog.open);
    }
  });

  test(path + ' restores the opener on Escape and Back after changing photos', () => {
    const f = fixture(html);
    assert.equal(f.links[0].emit('click'), true);
    assert.equal(f.document.emit('keydown', { key: 'ArrowLeft', altKey: true }), false);
    assert.equal(f.original.href, f.links[0].href);
    assert.equal(f.document.emit('keydown', { key: 'ArrowLeft' }), true);
    assert.equal(f.original.href, f.links[19].href);
    f.dialog.emit('cancel');
    assert.equal(f.dialog.open, false);
    assert.equal(f.document.activeElement, f.links[0]);
    assert.equal(f.links[0].preventScroll, true);
    f.links[3].emit('click');
    f.document.emit('keydown', { key: 'ArrowRight' });
    f.page.emit('popstate');
    assert.equal(f.dialog.open, false);
    assert.equal(f.document.activeElement, f.links[3]);
    assert.equal(f.history.backCalls, 1);
  });

  test(path + ' only an uninterrupted one-finger swipe changes the photo', () => {
    const f = fixture(html);
    f.links[0].emit('click');
    const finger = (identifier, clientX) => ({ identifier, clientX, clientY: 0 });
    const start = (...touches) => f.stage.emit('touchstart', { touches });
    const end = (...changedTouches) => f.stage.emit('touchend', { touches: [], changedTouches });
    start(finger(0, 100)); start(finger(0, 100), finger(1, 200)); end(finger(1, 245));
    assert.equal(f.original.href, f.links[0].href);
    start(finger(0, 100)); f.stage.emit('touchcancel'); end(finger(0, 10));
    assert.equal(f.original.href, f.links[0].href);
    start(finger(0, 100)); end(finger(0, 10));
    assert.equal(f.original.href, f.links[1].href);
  });
}
