// Run with node --test tools/pages/menu_focus.test.js.
const { test } = require('node:test');
const assert = require('node:assert/strict');
const { readFileSync } = require('node:fs');
const { resolve } = require('node:path');
const { runInNewContext } = require('node:vm');
const source = readFileSync(resolve(__dirname, '../../site.js'), 'utf8');

function fixture() {
  const node = () => {
    const handlers = {}, classes = new Set();
    return {
      inert: false, hidden: false,
      classList: {
        contains: name => classes.has(name), add: name => classes.add(name),
        remove: name => classes.delete(name),
        toggle: (name, value) => value ? classes.add(name) : classes.delete(name)
      },
      addEventListener: (type, cb) => { (handlers[type] ??= []).push(cb); },
      emit: (type, event = {}) => { for (const cb of handlers[type] || []) cb(event); },
      setAttribute(name, value) { this[name] = value; },
      getAttribute(name) { return this[name] ?? null; },
      hasAttribute(name) { return this[name] != null; },
      getClientRects() { return this.hidden ? [] : [{}]; },
      focus() { document.activeElement = this; }
    };
  };
  const btn = node(), menu = node(), header = node();
  const skip = node(), main = node(), footer = node(), wrap = node(), link = node();
  const first = node(), current = node(), peer = node(), language = node(), body = node();
  first.href = '/akce/'; current.href = '/dilny/'; current['aria-current'] = 'page';
  peer.href = link.href = '/granty/';
  const wide = Object.assign(node(), { matches: false });
  wrap.inert = true;
  menu.hidden = true;
  menu.contains = el => el === link;
  header.contains = el => [btn, first, current, peer, language].includes(el) || menu.contains(el);
  header.querySelectorAll = () => [first, current, peer];
  header.querySelector = s => ({ '.sh__burger': btn, '.sh__menu': menu })[s] || null;
  const document = Object.assign(node(), {
    activeElement: skip, documentElement: node(), body,
    getElementById: id => id === 'sh' ? header : null,
    querySelectorAll: s => s === '.skip, main, footer, .wrap' ? [skip, main, footer, wrap]
      : s === 'main, footer, .wrap' ? [main, footer, wrap] : []
  });
  runInNewContext(source, {
    document, location: { hash: '' }, window: {}, scrollY: 0,
    matchMedia: query => query === '(min-width:1140px)' ? wide : { matches: false }, addEventListener() {}
  });
  const activate = (options = {}, target = '') => {
    link.target = target; link.focus();
    menu.emit('click', { button: 0, target: { closest: () => link }, ...options });
  };
  const resize = matches => { wide.matches = matches; wide.emit('change'); };
  return { document, btn, menu, skip, main, footer, wrap, link, activate, resize, first, current, peer, language, body, header, wide };
}

test('open isolates the skip link and restores pre-existing inert states on Escape', () => {
  const f = fixture();
  f.btn.emit('click');
  assert.equal(f.document.activeElement, f.btn);
  for (const el of [f.skip, f.main, f.footer, f.wrap]) assert.equal(el.inert, true);
  f.document.emit('keydown', { key: 'Escape' });
  assert.equal(f.menu.hidden, true);
  assert.equal(f.btn['aria-expanded'], 'false');
  assert.equal(f.document.activeElement, f.btn);
  for (const el of [f.skip, f.main, f.footer]) assert.equal(el.inert, false);
  assert.equal(f.wrap.inert, true);
});

test('new-tab and cancelled activations retain the open menu and link focus', () => {
  const f = fixture(); f.btn.emit('click');
  for (const [options, target] of [[{}, '_blank'], [{ ctrlKey: true }], [{ metaKey: true }],
    [{ shiftKey: true }], [{ altKey: true }], [{ button: 1 }], [{ defaultPrevented: true }]]) {
    f.activate(options, target);
    assert.equal(f.menu.hidden, false);
    assert.equal(f.document.activeElement, f.link);
    assert.equal(f.skip.inert, true);
  }
});

test('normal navigation closes the menu without leaving focus in hidden content', () => {
  const f = fixture(); f.btn.emit('click'); f.activate();
  assert.equal(f.menu.hidden, true);
  assert.equal(f.document.activeElement, f.btn);
  assert.equal(f.skip.inert, false);
  assert.equal(f.wrap.inert, true);
  f.btn.emit('click'); f.btn.emit('click');
  assert.equal(f.wrap.inert, true);
});

test('widening an open menu transfers focus to the matching desktop link', () => {
  const f = fixture(); f.btn.emit('click'); f.link.focus();
  f.resize(false);
  assert.equal(f.menu.hidden, false);
  f.resize(true);
  assert.equal(f.document.activeElement, f.peer);
  assert.equal(f.menu.hidden, true);
  assert.equal(f.btn['aria-expanded'], 'false');
  assert.equal(f.document.documentElement.classList.contains('sh-lock'), false);
  assert.equal(f.skip.inert, false);
  assert.equal(f.wrap.inert, true);
});

test('widening restores visible focus if the peer or burger disappears', () => {
  for (const target of ['btn', 'body', 'link']) {
    const f = fixture(); f.btn.emit('click'); f[target].focus();
    f.peer.hidden = true;
    f.resize(true);
    assert.equal(f.document.activeElement, f.current);
  }
  const f = fixture(); f.btn.emit('click'); f.link.focus();
  f.peer.hidden = true; delete f.current['aria-current'];
  f.resize(true);
  assert.equal(f.document.activeElement, f.first);
});

test('widening preserves focus on the language link and does nothing to a closed menu', () => {
  const f = fixture(); f.btn.emit('click'); f.language.focus();
  f.resize(true);
  assert.equal(f.document.activeElement, f.language);
  assert.equal(f.menu.hidden, true);
  f.main.focus(); f.resize(false); f.resize(true);
  assert.equal(f.document.activeElement, f.main);
});

test('narrowing moves focused desktop controls to the closed burger', () => {
  for (const target of ['first', 'current', 'peer']) {
    const f = fixture(); f.resize(true); f[target].focus();
    f.resize(false);
    assert.equal(f.document.activeElement, f.btn);
    assert.equal(f.menu.hidden, true);
    assert.equal(f.main.inert, false);
  }
});

test('narrowing recovers focus when CSS hides a control before the change event', () => {
  const f = fixture(); f.resize(true); f.peer.focus();
  f.wide.matches = false;
  f.peer.hidden = true;
  f.body.focus();
  f.header.emit('focusout', { target: f.peer, relatedTarget: null });
  f.resize(false);
  assert.equal(f.document.activeElement, f.btn);
  assert.equal(f.menu.hidden, true);
});

test('narrowing does not steal focus or recover an ordinary blur', () => {
  for (const target of ['language', 'main', 'body']) {
    const f = fixture(); f.resize(true); f[target].focus(); f.resize(false);
    assert.equal(f.document.activeElement, f[target]);
  }
  const f = fixture(); f.resize(true); f.wide.matches = false;
  f.body.focus();
  f.header.emit('focusout', { target: f.peer, relatedTarget: null });
  assert.equal(f.document.activeElement, f.body);
  f.peer.hidden = true; f.language.focus();
  f.header.emit('focusout', { target: f.peer, relatedTarget: f.language });
  assert.equal(f.document.activeElement, f.language);
});

test('widening a closed menu transfers burger focus to the current desktop link', () => {
  const f = fixture(); f.btn.focus(); f.resize(true);
  assert.equal(f.document.activeElement, f.current);
  assert.equal(f.menu.hidden, true);
  assert.equal(f.main.inert, false);
  assert.equal(f.wrap.inert, true);
});

test('widening a closed menu recovers focus when CSS hides the burger first', () => {
  const f = fixture(); f.btn.focus();
  f.wide.matches = true; f.btn.hidden = true; f.body.focus();
  f.header.emit('focusout', { target: f.btn, relatedTarget: null });
  f.resize(true);
  assert.equal(f.document.activeElement, f.current);
  assert.equal(f.menu.hidden, true);
});

test('widening a closed menu uses a visible fallback and never steals unrelated focus', () => {
  const f = fixture(); f.current.hidden = true; f.btn.focus(); f.resize(true);
  assert.equal(f.document.activeElement, f.first);
  for (const target of ['language', 'main', 'body']) {
    const g = fixture(); g[target].focus(); g.resize(true);
    assert.equal(g.document.activeElement, g[target]);
  }
  const g = fixture(); g.wide.matches = true; g.btn.hidden = true; g.language.focus();
  g.header.emit('focusout', { target: g.btn, relatedTarget: g.language });
  assert.equal(g.document.activeElement, g.language);
});
