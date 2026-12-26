(() => {
  'use strict';
  const root = document.getElementById('vp'); if (!root) return;
  const base = window.PR_MEDIA_BASE, list = window.PR_LECTURES, S = window.PR_I18N;
  const q = s => root.querySelector(s);
  const v = q('.vp__video'), seek = q('.vp__seek'), time = q('.vp__time'), vol = q('.vp__vol'), spd = q('.vp__speed');
  const ulC = q('.vp__chapters'), cards = [...document.querySelectorAll('#recGrid .rec')];
  const speeds = [1, 1.25, 1.5, 1.75, 2, 0.75];
  let cur = -1, idleT;
  const fmt = s => { s = Math.max(0, Math.floor(s || 0)); const h = Math.floor(s / 3600), m = Math.floor(s / 60) % 60, x = String(s % 60).padStart(2, '0'); return h ? `${h}:${String(m).padStart(2, '0')}:${x}` : `${m}:${x}`; };
  const avail = l => l.ready !== false;
  const section = document.getElementById('recordings');
  const side = q('.vp__side');
  let pendingStart = null;
  let currentLink = null;

  // A chapter at zero keeps the original talk URL. Accept only published starts.
  const fragment = (talk, seconds) => '#' + talk.id + (seconds ? '-t' + seconds : '');
  const destinations = new Map();
  list.forEach((talk, i) => {
    if (!avail(talk)) return;
    destinations.set(fragment(talk, 0), [i, 0]);
    for (const [seconds] of talk.ch) destinations.set(fragment(talk, seconds), [i, seconds]);
  });

  function showChapters(talk, i) {
    currentLink = null;
    ulC.innerHTML = '';
    side.scrollTop = 0;
    for (const [seconds, title] of talk.ch) {
      const li = document.createElement('li');
      const link = document.createElement('a');
      const hash = fragment(talk, seconds);
      // The shared language switch recognises rec-<fragment> for talks and chapters.
      if (seconds) li.id = 'rec-' + hash.slice(1);
      link.href = hash;
      const stamp = document.createElement('time');
      stamp.dateTime = 'PT' + seconds + 'S';
      stamp.textContent = fmt(seconds);
      const label = document.createElement('span');
      label.textContent = title;
      link.append(stamp, label);
      link.addEventListener('click', e => {
        if (e.defaultPrevented || e.button !== 0 || e.ctrlKey || e.metaKey || e.shiftKey || e.altKey) return;
        e.preventDefault();
        select(i, seconds);
      });
      li.appendChild(link);
      ulC.appendChild(li);
    }
  }

  cards.forEach((c, i) => {
    c.querySelector('.rec__play').addEventListener('click', () => {
      select(i, 0);
      q('.vp__play').focus({ preventScroll: true });
      root.scrollIntoView({ behavior: matchMedia('(prefers-reduced-motion: reduce)').matches ? 'instant' : 'smooth', block: 'start' });
    });
  });

  function load(i, seconds) {
    const talk = list[i];
    if (i !== cur) {
      cur = i;
      v.src = base + talk.id + '.mp4' + (talk.v ? '?v=' + talk.v : '');
      v.poster = '/img/0/vp-' + talk.id + '.webp';
      const speaker = q('.vp__spk');
      const profile = cards[i]?.querySelector('.spk__name a');
      speaker.textContent = '';
      if (profile) {
        const a = document.createElement('a');
        a.href = profile.href;
        a.target = '_blank';
        a.rel = 'noopener';
        a.textContent = talk.speaker;
        speaker.append(a, ' · ' + talk.org);
      } else {
        speaker.textContent = talk.speaker + ' · ' + talk.org;
      }
      q('.vp__ttl').textContent = talk.title;
      q('.vp__note').textContent = cards[i]?.querySelector('.spk__note')?.textContent || '';
      showChapters(talk, i);
      cards.forEach((c, k) => c.classList.toggle('is-on', k === i));
      root.classList.remove('has-played');
      // Replacing src resets paused without dispatching a pause event.
      syncPlayback();
    }
    // A later choice supersedes any pending seek, even across video changes.
    pendingStart = v.readyState || !seconds ? null : seconds;
    if (v.readyState) v.currentTime = seconds;
    updateProgress(seconds);
  }

  function playFrom(hash) {
    section.dataset.recording = hash;
    if (location.hash !== hash) {
      try { history.replaceState(history.state, '', hash); } catch { /* Playback still works in a sandbox. */ }
    }
    v.play().catch(() => {});
  }

  function select(i, seconds) {
    if (!avail(list[i])) return;
    load(i, seconds);
    playFrom(fragment(list[i], seconds));
  }

  function toggle() {
    if (!v.paused) v.pause();
    else if (cur >= 0) playFrom(section.dataset.recording || fragment(list[cur], 0));
  }

  q('.vp__big').onclick = toggle; q('.vp__play').onclick = toggle; v.onclick = toggle;
  function syncPlayback() {
    const playing = !v.paused;
    root.classList.toggle('is-playing', playing);
    q('.vp__play').setAttribute('aria-label', playing ? S.pause : S.play);
  }
  v.addEventListener('play', () => {
    if (!v.paused) {
      if (document.activeElement === q('.vp__big')) q('.vp__play').focus({ preventScroll: true });
      root.classList.add('has-played');
    }
    syncPlayback();
  });
  v.addEventListener('pause', syncPlayback);
  v.addEventListener('emptied', syncPlayback);
  function updateProgress(position) {
    const d = Number.isFinite(v.duration) && v.duration > 0 ? v.duration : 0;
    time.textContent = fmt(position) + ' / ' + fmt(d);
    if (!seek.matches(':active')) {
      const current = d ? Math.min(d, Math.max(0, position)) : 0;
      seek.value = d ? Math.round(current / d * 1000) : 0;
      seek.setAttribute('aria-valuetext', fmt(current) + ' / ' + fmt(d));
    }
    let active = null;
    list[cur].ch.forEach(([start], k) => {
      if (start <= position) active = ulC.children[k].firstElementChild;
    });
    if (active === currentLink) return;
    currentLink?.removeAttribute('aria-current');
    currentLink = active;
    currentLink?.setAttribute('aria-current', 'true');
  }
  v.addEventListener('timeupdate', () => updateProgress(pendingStart ?? v.currentTime));
  v.addEventListener('loadedmetadata', () => {
    if (pendingStart !== null) v.currentTime = pendingStart;
    pendingStart = null;
    updateProgress(v.currentTime);
  });
  const canSeek = () => v.readyState >= 1 && Number.isFinite(v.duration) && v.duration > 0;
  function seekBy(delta) {
    if (!canSeek()) return;
    v.currentTime = Math.max(0, Math.min(v.duration, v.currentTime + delta));
  }
  seek.addEventListener('input', () => {
    if (!canSeek()) return;
    const position = seek.value / 1000 * v.duration;
    v.currentTime = position;
    seek.setAttribute('aria-valuetext', fmt(position) + ' / ' + fmt(v.duration));
  });
  const mute = q('.vp__mute');
  let lastVolume = v.volume || 1;
  function syncVolume() {
    if (v.volume > 0) lastVolume = v.volume;
    const silent = v.muted || v.volume === 0;
    root.classList.toggle('is-muted', silent);
    mute.setAttribute('aria-pressed', String(silent));
    vol.value = v.volume;
  }
  function toggleMute() {
    if (v.muted || v.volume === 0) {
      // Unmuting after setting the slider to zero must restore audible volume.
      if (v.volume === 0) v.volume = lastVolume;
      v.muted = false;
    } else {
      v.muted = true;
    }
    syncVolume();
  }
  vol.addEventListener('input', () => {
    v.volume = +vol.value;
    v.muted = v.volume === 0;
    syncVolume();
  });
  mute.onclick = toggleMute;
  v.addEventListener('volumechange', syncVolume);
  syncVolume();
  const speedLabel = spd.getAttribute('aria-label');
  function syncSpeed() {
    const rate = v.playbackRate + '×';
    spd.textContent = rate;
    spd.setAttribute('aria-label', speedLabel + ': ' + rate);
  }
  spd.onclick = () => {
    v.playbackRate = speeds[(speeds.indexOf(v.playbackRate) + 1) % speeds.length];
    syncSpeed();
  };
  v.addEventListener('ratechange', syncSpeed);
  syncSpeed();
  const fsButton = q('.vp__fs');
  let nativeFullscreen = false;
  function syncFullscreen() {
    fsButton.setAttribute('aria-pressed', String(document.fullscreenElement === root || nativeFullscreen));
  }
  document.addEventListener('fullscreenchange', syncFullscreen);
  v.addEventListener('webkitbeginfullscreen', () => { nativeFullscreen = true; syncFullscreen(); });
  v.addEventListener('webkitendfullscreen', () => { nativeFullscreen = false; syncFullscreen(); });
  syncFullscreen();
  const fs = async () => {
    try {
      if (document.fullscreenElement === root) await document.exitFullscreen();
      else if (nativeFullscreen) v.webkitExitFullscreen?.();
      else if (document.fullscreenElement) return; // Do not exit another component's fullscreen.
      else if (document.fullscreenEnabled !== false && root.requestFullscreen) await root.requestFullscreen();
      else v.webkitEnterFullscreen?.(); // iOS, including browsers with a disabled standard API.
    } catch { /* A denied fullscreen request must not interrupt playback. */ }
  };
  fsButton.onclick = fs; v.ondblclick = fs;
  const wake = () => { root.classList.remove('is-idle'); clearTimeout(idleT); idleT = setTimeout(() => root.classList.add('is-idle'), 2500); };
  root.addEventListener('pointermove', wake); root.addEventListener('touchstart', wake, { passive: true });
  root.addEventListener('keydown', e => {
    // Leave browser, assistive-technology and IME shortcuts to their owners.
    if (e.defaultPrevented || e.isComposing || e.ctrlKey || e.metaKey || e.altKey || e.shiftKey) return;
    if (e.key === ' ' && e.target.matches('.vp__chapters a')) {
      e.preventDefault();
      if (!e.repeat) e.target.click();
      return;
    }
    if (e.target.matches('input[type=range]') && /Arrow/.test(e.key)) return;
    const k = e.key.toLowerCase(), h = { ' ': toggle, k: toggle, f: fs, m: toggleMute,
      arrowleft: () => seekBy(-5), arrowright: () => seekBy(5), j: () => seekBy(-10), l: () => seekBy(10) }[k];
    if (h && !(k === ' ' && e.target.tagName === 'BUTTON')) {
      e.preventDefault();
      // Holding a toggle key must not repeatedly play, pause, mute or enter fullscreen.
      // Keep native key repeat for seeking, so a held arrow still scans the recording.
      if (e.repeat && [' ', 'k', 'm', 'f'].includes(k)) return;
      h(); wake();
    }
  });

  function restoreRecording() {
    const target = destinations.get(location.hash);
    if (!target) return false;
    const [i, seconds] = target;
    load(i, seconds);
    section.dataset.recording = location.hash;
    // Scroll only the chapter pane while locating a deep link within the player.
    if (seconds && currentLink) {
      const link = currentLink.getBoundingClientRect(), pane = side.getBoundingClientRect();
      if (link.top < pane.top || link.bottom > pane.bottom) side.scrollTop += link.top - pane.top - 12;
    } else {
      side.scrollTop = 0;
    }
    root.scrollIntoView({ block: 'start' });
    return true;
  }
  if (!restoreRecording()) {
    const first = list.findIndex(avail);
    if (first >= 0) load(first, 0);
  }
  addEventListener('hashchange', restoreRecording);
})();
