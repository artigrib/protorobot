// Run with node --test tools/pages/meetup_gallery.test.js after regenerating Build Season.
const { test } = require('node:test');
const assert = require('node:assert/strict');
const { readFileSync } = require('node:fs');
const { resolve } = require('node:path');
const { runInNewContext } = require('node:vm');

function fixture(html, supported = true) {
  const node = () => {
    const callbacks = {};
    return {
      addEventListener(type, cb) { callbacks[type] = cb; },
      emit(type, options = {}) {
        let prevented = false;
        callbacks[type]?.({ target: this, button: 0, preventDefault() { prevented = true; }, ...options });
        return prevented;
      }
    };
  };
  const window = node(), viewer = node(), controls = {};
  const grid = html.match(/<div class="meetups__grid">([\s\S]*?)<\/div>/)[1];
  const links = Array.from(grid.matchAll(/<a href="([^"]+)"[^>]*><img src="([^"]+)"[^>]*alt="([^"]+)"/g),
    ([, href, src, alt]) => ({
      ...node(), href, src, alt, querySelector: () => ({ src, alt }),
      getClientRects() { return this.hidden ? [] : [{}]; },
      focus() { document.activeElement = this; }
    }));
  const document = {
    documentElement: { classList: { add() {}, remove() {} } },
    querySelectorAll: s => s === '.meetups__grid a' ? links : [],
    querySelector: s => s === '.viewer' ? viewer : null
  };
  const history = { backs: 0, pushState() {}, back() { this.backs++; } };
  viewer.dataset = { of: html.match(/<dialog [^>]+data-of="([^"]+)"/)[1] };
  viewer.querySelector = s => controls[s] ??= node();
  if (supported) viewer.showModal = () => { viewer.open = true; };
  viewer.close = () => { viewer.open = false; };
  const script = [...html.matchAll(/<script>([\s\S]*?)<\/script>/g)].find(m => m[1].includes('.meetups__grid a'));
  runInNewContext(script[1], { document, window, history });
  return { window, document, viewer, links, history, controls, stage: controls['.viewer__stage'] };
}

for (const path of ['hackathon/index.html', 'en/hackathon/index.html']) {
  const html = readFileSync(resolve(__dirname, '../..', path), 'utf8');
  test(path + ' shows both meetups alongside the registration links', () => {
    const hero = html.split('<div class="hero">')[1].split('</figure>')[0];
    assert.match(hero, /href="#prereg-sec"/);
    assert.match(hero, /href="#partners"/);
    assert.doesNotMatch(hero, /\/1\/#photos/);
    assert.match(hero, path.startsWith('en/') ? /Prague and Brno/ : /Praze a Brně/);
    const { links } = fixture(html);
    assert.equal(new Set(links.map(a => a.href)).size, 4);
    assert.deepEqual(links.slice(0, 3).map(a => a.src.split('/')[2]).sort(), ['0', '0', '1']);
    for (const a of links) assert.equal(a.href, a.src.replace('/g-', '/l-'));
    assert.equal(fixture(html, false).links[0].emit('click'), false);
    assert.equal(links[0].emit('click', { ctrlKey: true }), false);
  });

  test(path + ' cycles through all photos and restores visible focus on Escape or Back', () => {
    const { links, viewer, document, controls, history, window } = fixture(html);
    assert.equal(links[0].emit('click'), true);
    assert.equal(viewer.open, true);
    assert.equal(viewer.emit('keydown', { key: 'ArrowLeft', altKey: true }), false);
    assert.equal(controls.img.src, links[0].href);
    viewer.emit('keydown', { key: 'ArrowLeft' });
    assert.equal(controls.img.src, links[3].href);
    assert.equal(controls.img.alt, links[3].alt);
    controls['.viewer__next'].emit('click');
    assert.equal(controls['.viewer__count'].textContent, path.startsWith('en/') ? '1 of 4' : '1 z 4');
    viewer.emit('cancel');
    assert.equal(viewer.open, false);
    assert.equal(document.activeElement, links[0]);
    links[3].emit('click');
    links[3].hidden = true;
    document.activeElement = viewer;
    window.emit('popstate');
    assert.equal(viewer.open, false);
    assert.equal(document.activeElement, links[0]);
    assert.equal(history.backs, 1);
  });

  test(path + ' a horizontal swipe reaches the fourth photo, a pinch or cancelled swipe does not', () => {
    const { links, stage, controls } = fixture(html);
    links[2].emit('click');
    const from = { identifier: 1, clientX: 120, clientY: 10 };
    const end = () => stage.emit('touchend', { touches: [], changedTouches: [{ ...from, clientX: 8 }] });
    stage.emit('touchstart', { touches: [from, { identifier: 2 }] });
    end();
    stage.emit('touchstart', { touches: [from] });
    stage.emit('touchcancel');
    end();
    assert.equal(controls.img.src, links[2].href);
    stage.emit('touchstart', { touches: [from] });
    end();
    assert.equal(controls.img.src, links[3].href);
  });
}
