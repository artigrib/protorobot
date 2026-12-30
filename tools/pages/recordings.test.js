// Run with node --test tools/pages/recordings.test.js. No media or network access.
const { test } = require('node:test');
const assert = require('node:assert/strict');
const { readFileSync } = require('node:fs');
const { resolve } = require('node:path');
const { runInNewContext } = require('node:vm');

const read = file => readFileSync(resolve(__dirname, '../..', file), 'utf8');
const talk = '#02-vitek-humanoids';
const chapter = '#02-vitek-humanoids-t99';

class Element extends EventTarget {
  constructor(tag = 'div') {
    super();
    this.tagName = tag.toUpperCase();
    this.children = [];
    this.dataset = {};
    this.classList = { add() {}, remove() {}, toggle() {}, contains() { return false; } };
  }
  get firstElementChild() { return this.children[0]; }
  get lastChild() { return this.children.at(-1); }
  set innerHTML(html) { assert.equal(html, ''); this.children = []; }
  append(...nodes) { this.children.push(...nodes); }
  matches() { return false; }
  getBoundingClientRect() { return { top: 0 }; }
  appendChild(child) { this.children.push(child); return child; }
  querySelector(key) { return this[key] ??= new Element(); }
  querySelectorAll() { return []; }
  getAttribute(name) { return this[name]; }
  hasAttribute(name) { return Object.hasOwn(this, name); }
  setAttribute(name, value) { this[name] = value; }
  removeAttribute(name) { delete this[name]; }
  focus() {}
  scrollIntoView() {}
  click(modifiers = {}) {
    const event = Object.assign(new Event('click', { cancelable: true }), { button: 0 }, modifiers);
    this.dispatchEvent(event);
    return event.defaultPrevented;
  }
}

function player(path, hash) {
  const page = read(path + 'index.html');
  assert.match(page, /<script[^>]+src="\/0\/recordings\.js/);
  const window = new EventTarget();
  const data = page.match(/window\.PR_MEDIA_BASE\s*=[\s\S]*?window\.PR_I18N\s*=\s*\{[^\n]*\};/)[0];
  runInNewContext(data, { window });
  const root = new Element(), section = new Element('section');
  root.querySelector('.vp__speed').setAttribute('aria-label',
    page.match(/class="vp__btn vp__speed"[^>]*aria-label="([^"]+)"/)[1]);
  const cards = window.PR_LECTURES.map(talk => {
    const card = new Element('article');
    card.querySelector = key => key === '.rec__play' ? card.button : null;
    card.id = 'rec-' + talk.id;
    assert.ok(page.includes('id="' + card.id + '"'));
    card.button = new Element('button');
    return card;
  });
  const video = Object.assign(root.querySelector('.vp__video'), {
    paused: true, plays: 0, currentTime: 0, readyState: 0, duration: 1800,
    volume: 1, muted: false, playbackRate: 1,
    async play() { this.plays++; this.paused = false; },
    pause() { this.paused = true; },
    ready() { this.readyState = 1; this.dispatchEvent(new Event('loadedmetadata')); }
  });
  Object.defineProperty(video, 'src', {
    get() { return this.source; },
    set(url) {
      this.source = url;
      this.readyState = 0;
      this.currentTime = 0;
      this.paused = true;
    }
  });
  const location = new URL('https://protorobot.cz/' + path + hash);
  const history = { state: {}, replaceState(state, title, url) { location.href = new URL(url, location); } };
  const links = [...page.matchAll(/<a [^>]*href="([^"]+)" hreflang=/g)]
    .map(([, href]) => Object.assign(new Element('a'), { href }));
  assert.equal(links.length, 2);
  const elements = { vp: root, recordings: section, photos: new Element(), sh: new Element() };
  const document = Object.assign(new EventTarget(), {
    documentElement: new Element(),
    getElementById(id) {
      return elements[id] || cards.find(card => card.id === id) ||
        root.querySelector('.vp__chapters').children.find(li => li.id === id) || null;
    },
    querySelectorAll(key) {
      if (key === '#recGrid .rec') return cards;
      if (key === '.sh__lang, .sf a[hreflang]') return links;
      return [];
    },
    createElement: tag => new Element(tag)
  });
  const context = {
    window, history, location, document, Event, scrollY: 0, reduced: { matches: true },
    matchMedia: () => ({ matches: true }), addEventListener: window.addEventListener.bind(window),
    clearTimeout() {}, setTimeout() { return 1; }
  };
  // Exercise the real inline section handler, shared header and player together.
  const navigation = page.slice(page.indexOf("document.addEventListener('click'", page.indexOf('/* ---------- navigation')),
    page.indexOf('const navLinks ='));
  runInNewContext(navigation, context);
  runInNewContext(read('site.js'), context);
  runInNewContext(read('0/recordings.js'), context);
  window.dispatchEvent(new Event('pageshow'));
  return { video, location, cards, section, root, document, talks: window.PR_LECTURES,
    visitSection(id) {
      const anchor = Object.assign(new Element('a'), { href: '#' + id });
      document.closest = () => anchor;
      document.dispatchEvent(Object.assign(new Event('click', { cancelable: true }), { button: 0 }));
    },
    translations() {
      return links.map(link => { link.dispatchEvent(new Event('focus')); return link.href; });
    },
    chapterLinks: () => root.querySelector('.vp__chapters').children.map(li => li.children[0]),
    key(key, modifiers = {}, target = root) {
      const event = Object.assign(new Event('keydown', { cancelable: true }), { key }, modifiers);
      Object.defineProperty(event, 'target', { value: target });
      root.dispatchEvent(event);
      return event.defaultPrevented;
    },
    navigate(hash) { location.hash = hash; window.dispatchEvent(new Event('hashchange')); }
  };
}

for (const path of ['0/', 'en/0/']) {
  test(path + ' every chapter resolves at the same time in the other language', () => {
    const here = player(path, '#recordings');
    const twin = path === '0/' ? 'en/0/' : '0/';
    const there = player(twin, '#recordings');
    here.video.ready();
    there.video.ready();
    here.talks.forEach(({ id, ch }, i) => {
      here.cards[i].button.click();
      const links = here.chapterLinks();
      assert.equal(links.length, ch.length);
      for (const [k, [seconds]] of ch.entries()) {
        links[k].click();
        const hash = '#' + id + (seconds ? '-t' + seconds : '');
        assert.deepEqual(here.translations(), Array(2).fill('/' + twin + hash));
        there.navigate(hash);
        if (!there.video.readyState) there.video.ready();
        assert.ok(there.video.src.includes('/' + id + '.mp4'));
        assert.equal(there.video.currentTime, seconds);
        assert.equal(there.chapterLinks()[k]['aria-current'], 'true');
      }
    });
    assert.equal(there.video.plays, 0);
  });

  test(path + ' opens shared chapters and original recording links without autoplay', () => {
    const p = player(path, chapter);
    assert.match(p.video.src, /\/02-vitek-humanoids\.mp4/);
    assert.equal(p.video.currentTime, 0);
    p.video.ready();
    assert.equal(p.video.currentTime, 99);
    assert.deepEqual(p.chapterLinks().filter(a => a['aria-current']).map(a => a.href), [chapter]);
    p.navigate('#02-vitek-humanoids-t100');
    assert.equal(p.video.currentTime, 99);
    p.navigate('#photos');
    assert.equal(p.video.currentTime, 99);
    p.navigate(talk);
    assert.equal(p.video.currentTime, 0);
    assert.equal(p.video.plays, 0);
  });

  test(path + ' uses real chapter links and respects modified clicks', () => {
    const p = player(path, talk);
    p.video.ready();
    const link = p.chapterLinks()[2];
    assert.equal(link.tagName, 'A');
    assert.equal(link.href, chapter);
    assert.equal(link.lastChild.textContent, path === '0/' ? 'Co je physical AI' : 'What is physical AI');
    assert.equal(link.click({ ctrlKey: true }), false);
    assert.equal(p.location.hash, talk);
    assert.equal(p.video.plays, 0);
    assert.equal(link.click(), true);
    assert.equal(p.location.hash, chapter);
    assert.equal(p.section.dataset.recording, chapter);
    assert.equal(p.video.currentTime, 99);
    assert.equal(p.video.plays, 1);
    p.video.currentTime = 160;
    p.video.dispatchEvent(new Event('timeupdate'));
    assert.equal(p.location.hash, chapter, 'playback does not rewrite a shared link');
    assert.deepEqual(p.chapterLinks().filter(a => a['aria-current']).map(a => a.href), [talk + '-t155']);
  });

  test(path + ' retains a chosen chapter after photos and a change of language', () => {
    const p = player(path, '#recordings');
    const twin = path === '0/' ? 'en/0/' : '0/';
    const check = hash => assert.deepEqual(p.translations(), Array(2).fill('/' + twin + hash));
    check('#recordings');
    p.cards[1].button.click();
    check(talk);
    p.chapterLinks()[2].click();
    check(chapter);
    p.visitSection('photos');
    check('#photos');
    p.visitSection('recordings');
    check(chapter);
    const translated = player(twin, new URL(p.translations()[0], p.location).hash);
    translated.video.ready();
    assert.match(translated.video.src, /\/02-vitek-humanoids\.mp4/);
    assert.equal(translated.video.currentTime, 99);
    assert.equal(translated.video.plays, 0);
  });

  test(path + ' applies only the latest target before metadata arrives', () => {
    const p = player(path, chapter);
    p.navigate('#02-vitek-humanoids-t155');
    p.navigate('#03-danieau-reachy-mini-t70');
    p.video.ready();
    assert.match(p.video.src, /\/03-danieau-reachy-mini\.mp4/);
    assert.equal(p.video.currentTime, 70);
    assert.equal(p.video.plays, 0);
    const start = player(path, chapter);
    start.navigate('#04-bruna-kord');
    start.video.ready();
    assert.equal(start.video.currentTime, 0);
  });
}

for (const path of ['0/', 'en/0/']) {
  test(path + ' preserves browser and assistive-technology keyboard shortcuts', () => {
    const p = player(path, chapter);
    p.video.ready();
    for (const [key, modifiers] of [
      ['f', { ctrlKey: true }], ['k', { ctrlKey: true }],
      ['l', { ctrlKey: true }], ['k', { metaKey: true }],
      ['ArrowLeft', { altKey: true }], ['ArrowRight', { shiftKey: true }],
      ['k', { isComposing: true }]
    ]) {
      assert.equal(p.key(key, modifiers), false, key + ' must not be consumed');
      assert.equal(p.video.currentTime, 99);
      assert.equal(p.video.plays, 0);
    }
    const link = p.chapterLinks()[2];
    link.matches = selector => selector === '.vp__chapters a';
    assert.equal(p.key(' ', { ctrlKey: true }, link), false);
    assert.equal(p.video.plays, 0);
    assert.equal(p.key('ArrowRight'), true);
    assert.equal(p.video.currentTime, 104);
    assert.equal(p.key('ArrowLeft'), true);
    assert.equal(p.video.currentTime, 99);
    assert.equal(p.key('k'), true);
    assert.equal(p.video.plays, 1);
    const range = new Element('input');
    range.matches = selector => selector === 'input[type=range]';
    assert.equal(p.key('ArrowRight', {}, range), false);
    assert.equal(p.video.currentTime, 99);
    assert.equal(p.key(' ', {}, new Element('button')), false);
    assert.equal(p.key(' ', { repeat: true }, link), true);
    assert.equal(p.video.plays, 1);
    assert.equal(p.key(' ', {}, link), true);
    assert.equal(p.video.plays, 2);
    assert.equal(p.location.hash, chapter);
  });
}

for (const path of ['0/', 'en/0/']) {
  test(path + ' restores audible volume and exposes mute state', () => {
    const p = player(path, chapter);
    const mute = p.root.querySelector('.vp__mute');
    const slider = p.root.querySelector('.vp__vol');
    const check = (volume, muted) => {
      assert.equal(p.video.volume, volume);
      assert.equal(p.video.muted, muted);
      assert.equal(+slider.value, volume);
      assert.equal(mute['aria-pressed'], String(muted || volume === 0));
    };
    const set = value => {
      slider.value = String(value);
      slider.dispatchEvent(new Event('input'));
    };
    check(1, false);
    mute.onclick();
    check(1, true);
    assert.equal(p.key('m'), true);
    check(1, false);
    set(0.35);
    check(0.35, false);
    set(0);
    check(0, true);
    mute.onclick();
    check(0.35, false);
    set(0);
    assert.equal(p.key('m'), true);
    check(0.35, false);
    mute.onclick();
    set(0.6);
    check(0.6, false);
    // Native/media-driven changes must update the visible and accessible controls.
    p.video.volume = 0.2;
    p.video.muted = true;
    p.video.dispatchEvent(new Event('volumechange'));
    check(0.2, true);
    p.video.volume = 0;
    p.video.muted = false;
    p.video.dispatchEvent(new Event('volumechange'));
    check(0, false);
    mute.onclick();
    check(0.2, false);
    const fresh = player(path, chapter);
    fresh.root.querySelector('.vp__vol').value = '0';
    fresh.root.querySelector('.vp__vol').dispatchEvent(new Event('input'));
    fresh.root.querySelector('.vp__mute').onclick();
    assert.equal(fresh.video.volume, 1);
    assert.equal(fresh.video.muted, false);
  });
}

for (const path of ['0/', 'en/0/']) {
  test(path + ' exposes playback position and speed to assistive technology', () => {
    const p = player(path, chapter);
    const seek = p.root.querySelector('.vp__seek');
    const speed = p.root.querySelector('.vp__speed');
    const label = path === '0/' ? 'Rychlost' : 'Speed';
    p.video.ready();
    assert.equal(seek['aria-valuetext'], '1:39 / 30:00');
    p.video.currentTime = 600;
    p.video.dispatchEvent(new Event('timeupdate'));
    assert.equal(seek['aria-valuetext'], '10:00 / 30:00');
    seek.matches = selector => selector === ':active';
    seek.value = '500';
    seek.dispatchEvent(new Event('input'));
    assert.equal(p.video.currentTime, 900);
    assert.equal(seek['aria-valuetext'], '15:00 / 30:00');
    p.video.currentTime = 901;
    p.video.dispatchEvent(new Event('timeupdate'));
    assert.equal(seek['aria-valuetext'], '15:00 / 30:00');
    seek.matches = () => false;
    p.video.duration = Infinity;
    p.video.dispatchEvent(new Event('timeupdate'));
    assert.equal(seek['aria-valuetext'], '0:00 / 0:00');
    seek.value = '500';
    seek.dispatchEvent(new Event('input'));
    assert.equal(p.video.currentTime, 901);
    assert.equal(speed['aria-label'], label + ': 1×');
    speed.onclick();
    assert.equal(speed['aria-label'], label + ': 1.25×');
    p.video.playbackRate = 0.75;
    p.video.dispatchEvent(new Event('ratechange'));
    assert.equal(speed.textContent, '0.75×');
    assert.equal(speed['aria-label'], label + ': 0.75×');
  });
}

for (const path of ['0/', 'en/0/']) {
  test(path + ' keeps seeking within the loaded recording', () => {
    const p = player(path, chapter);
    const seek = p.root.querySelector('.vp__seek');
    // A duration from the previous source must not permit seeking before metadata.
    for (const key of ['ArrowRight', 'ArrowLeft', 'j', 'l']) {
      assert.equal(p.key(key), true);
      assert.equal(p.video.currentTime, 0);
    }
    seek.value = '500';
    seek.dispatchEvent(new Event('input'));
    assert.equal(p.video.currentTime, 0);
    p.video.ready();
    assert.equal(p.video.currentTime, 99, 'the shared chapter is not overwritten');
    p.video.currentTime = 2;
    p.key('ArrowLeft');
    assert.equal(p.video.currentTime, 0);
    p.video.currentTime = 1798;
    p.key('l');
    assert.equal(p.video.currentTime, 1800);
    for (const duration of [NaN, Infinity, 0]) {
      p.video.duration = duration;
      p.video.currentTime = 100;
      p.key('ArrowRight');
      assert.equal(p.video.currentTime, 100);
    }
    assert.equal(p.location.hash, chapter);
    assert.equal(p.video.plays, 0);
  });
}

for (const path of ['0/', 'en/0/']) {
  test(path + ' ignores repeated toggle shortcuts but keeps repeated seeking', () => {
    const p = player(path, chapter);
    p.video.ready();
    let fullscreenRequests = 0;
    p.root.requestFullscreen = () => { fullscreenRequests++; };
    for (const key of [' ', 'k', 'K', 'm', 'f']) {
      assert.equal(p.key(key, { repeat: true }), true);
      assert.equal(p.video.plays, 0);
      assert.equal(p.video.paused, true);
      assert.equal(p.video.muted, false);
      assert.equal(fullscreenRequests, 0);
    }
    assert.equal(p.key('k'), true);
    assert.equal(p.video.plays, 1);
    assert.equal(p.key('k', { repeat: true }), true);
    assert.equal(p.video.paused, false);
    assert.equal(p.key(' '), true);
    assert.equal(p.video.paused, true);
    assert.equal(p.key('m'), true);
    assert.equal(p.key('m', { repeat: true }), true);
    assert.equal(p.video.muted, true);
    assert.equal(p.key('f'), true);
    assert.equal(p.key('f', { repeat: true }), true);
    assert.equal(fullscreenRequests, 1);
    for (const key of ['ArrowRight', 'ArrowRight', 'l', 'ArrowLeft', 'j']) {
      assert.equal(p.key(key, { repeat: true }), true);
    }
    assert.equal(p.video.currentTime, 104);
    assert.equal(p.key(' ', { repeat: true }, new Element('button')), false);
    const range = new Element('input');
    range.matches = selector => selector === 'input[type=range]';
    assert.equal(p.key('ArrowRight', { repeat: true }, range), false);
    assert.equal(p.location.hash, chapter);
  });
}

for (const path of ['0/', 'en/0/']) {
  test(path + ' exposes actual fullscreen state, including native video fullscreen', () => {
    const p = player(path, chapter);
    const button = p.root.querySelector('.vp__fs');
    assert.equal(button['aria-pressed'], 'false');
    let requests = 0;
    p.root.requestFullscreen = () => { requests++; };
    button.onclick();
    assert.equal(requests, 1);
    assert.equal(button['aria-pressed'], 'false', 'a request alone is not fullscreen');
    p.document.fullscreenElement = p.root;
    p.document.dispatchEvent(new Event('fullscreenchange'));
    assert.equal(button['aria-pressed'], 'true');
    p.document.fullscreenElement = null;
    p.document.dispatchEvent(new Event('fullscreenchange'));
    assert.equal(button['aria-pressed'], 'false');
    p.document.fullscreenElement = new Element();
    p.document.dispatchEvent(new Event('fullscreenchange'));
    assert.equal(button['aria-pressed'], 'false');
    p.document.fullscreenElement = null;
    p.video.dispatchEvent(new Event('webkitbeginfullscreen'));
    assert.equal(button['aria-pressed'], 'true');
    p.video.dispatchEvent(new Event('webkitendfullscreen'));
    assert.equal(button['aria-pressed'], 'false');
  });
}

for (const path of ['0/', 'en/0/']) {
  test(path + ' uses supported fullscreen API and leaves unrelated fullscreen alone', async () => {
    const p = player(path, chapter);
    const button = p.root.querySelector('.vp__fs');
    const calls = [];
    p.root.requestFullscreen = () => { calls.push('enter'); };
    p.document.exitFullscreen = () => { calls.push('exit'); };
    p.video.webkitEnterFullscreen = () => { calls.push('native enter'); };
    p.video.webkitExitFullscreen = () => { calls.push('native exit'); };
    await button.onclick();
    p.document.fullscreenElement = p.root;
    await button.onclick();
    p.document.fullscreenElement = new Element();
    await button.onclick();
    p.document.fullscreenElement = null;
    p.document.fullscreenEnabled = false;
    await button.onclick();
    p.video.dispatchEvent(new Event('webkitbeginfullscreen'));
    await button.onclick();
    p.video.dispatchEvent(new Event('webkitendfullscreen'));
    delete p.root.requestFullscreen;
    await button.onclick();
    assert.deepEqual(calls, ['enter', 'exit', 'native enter', 'native exit', 'native enter']);
    assert.equal(button['aria-pressed'], 'false');
    assert.equal(p.video.plays, 0);
    assert.equal(p.location.hash, chapter);
  });

  test(path + ' handles denied fullscreen requests without changing playback or pressed state', async () => {
    const p = player(path, chapter);
    const button = p.root.querySelector('.vp__fs');
    const deny = () => Promise.reject(new Error('Fullscreen denied'));
    p.root.requestFullscreen = deny;
    await button.onclick();
    assert.equal(button['aria-pressed'], 'false');
    p.document.fullscreenElement = p.root;
    p.document.dispatchEvent(new Event('fullscreenchange'));
    p.document.exitFullscreen = deny;
    await button.onclick();
    assert.equal(button['aria-pressed'], 'true');
    p.document.fullscreenElement = null;
    p.document.dispatchEvent(new Event('fullscreenchange'));
    p.document.fullscreenEnabled = false;
    p.video.webkitEnterFullscreen = () => { throw new Error('Fullscreen denied'); };
    await button.onclick();
    delete p.video.webkitEnterFullscreen;
    await button.onclick();
    assert.equal(button['aria-pressed'], 'false');
    assert.equal(p.video.plays, 0);
    assert.equal(p.location.hash, chapter);
  });
}

for (const path of ['0/', 'en/0/']) {
  test(path + ' resets the play control when changing recordings without a pause event', () => {
    const p = player(path, chapter);
    const button = p.root.querySelector('.vp__play');
    const play = path === '0/' ? 'Přehrát' : 'Play';
    const pause = path === '0/' ? 'Pauza' : 'Pause';
    const classes = new Set();
    p.root.classList = {
      add(...names) { names.forEach(name => classes.add(name)); },
      remove(...names) { names.forEach(name => classes.delete(name)); },
      toggle(name, on) { on ? classes.add(name) : classes.delete(name); },
      contains(name) { return classes.has(name); }
    };
    p.video.ready();
    p.key('k');
    p.video.dispatchEvent(new Event('play'));
    assert.equal(button['aria-label'], pause);
    assert.ok(classes.has('is-playing'));
    assert.ok(classes.has('has-played'));
    // Like Chromium, the source setter resets paused without a pause event.
    p.navigate('#03-danieau-reachy-mini-t70');
    assert.equal(p.video.paused, true);
    assert.equal(button['aria-label'], play);
    assert.equal(classes.has('is-playing'), false);
    assert.equal(classes.has('has-played'), false);
    p.video.dispatchEvent(new Event('emptied'));
    p.video.ready();
    assert.equal(p.video.currentTime, 70);
    assert.equal(p.video.plays, 1, 'opening a shared chapter does not start playback');
    p.key('k');
    p.video.dispatchEvent(new Event('play'));
    assert.equal(button['aria-label'], pause);
    assert.ok(classes.has('is-playing'));
    p.video.pause();
    p.video.dispatchEvent(new Event('pause'));
    assert.equal(button['aria-label'], play);
    assert.equal(classes.has('is-playing'), false);
    // A queued play event after a pause must not show the pause icon again.
    p.video.dispatchEvent(new Event('play'));
    assert.equal(button['aria-label'], play);
    assert.equal(classes.has('is-playing'), false);
    p.key('k');
    p.video.dispatchEvent(new Event('play'));
    p.video.paused = true;
    p.video.dispatchEvent(new Event('emptied'));
    assert.equal(button['aria-label'], play);
    assert.equal(classes.has('is-playing'), false);
  });
}
