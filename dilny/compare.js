/* Enhance the static cards after the inline workshop finder has initialised.
   Only national IDs are shared. Source cards may be hidden by filters. */
(() => {
  "use strict";
  if (typeof comparison.showModal !== "function") return;
  const byId = id => document.getElementById(id);
  const bar = byId("selection-bar");
  const openLink = byId("compare-open");
  const countryPath = openLink.getAttribute("href");
  const labels = comparison.dataset;
  const names = byId("compare-names");
  const table = comparison.querySelector("table");
  const manual = byId("copy-manual");
  const status = byId("copy-status");
  const more = byId("compare-more");
  const places = new Map();
  let lastPick;
  let copyRevision = 0;

  function element(tag, text) {
    const node = document.createElement(tag);
    if (text !== undefined) node.textContent = text;
    return node;
  }

  for (const place of P) {
    const uid = String(place.uid);
    const card = byId("m" + place.n);
    const button = element("button");
    button.type = "button";
    button.className = "compare-pick";
    button.addEventListener("click", () => {
      lastPick = button;
      if (picked.has(uid)) picked.delete(uid);
      else picked.add(uid);
      sync();
    });
    places.set(uid, {place, card, button});
    card.querySelector(".links").append(button);
  }

  // This link contains the chosen venues only, never the sender's search text.
  function shareURL() {
    const params = new URLSearchParams();
    for (const uid of picked) params.append("pick", uid);
    params.set("compare", "1");
    return countryPath + "#find?" + params;
  }

  function sync(updateURL = true) {
    for (const [uid, {button, place, card}] of places) {
      const active = picked.has(uid);
      const label = active ? labels.picked : labels.pick;
      button.textContent = label;
      button.setAttribute("aria-label", label + " · " + place.name);
      button.setAttribute("aria-pressed", String(active));
      card.classList.toggle("chosen", active);
    }
    bar.hidden = !picked.size;
    byId("pick-count").textContent = picked.size;
    openLink.href = shareURL();
    apply(updateURL);
  }

  function resetCopy() {
    // Invalidate pending clipboard results, even if the same selection is reopened.
    copyRevision++;
    manual.hidden = true;
    status.textContent = "";
  }

  function remove(uid) {
    const index = [...picked].indexOf(uid);
    picked.delete(uid);
    if (!picked.size) {
      comparison.close();
      sync();
      focusAfterClear();
      return;
    }
    sync();
    fillTable();
    const remaining = names.querySelectorAll("button");
    remaining[Math.min(index, remaining.length - 1)].focus();
  }

  // Copy the display fields, not the articles, to avoid duplicate IDs or actions.
  const fields = {meta: ".meta", access: ".access", conditions: ".body > p",
                  tags: ".tags", links: ".links"};
  const rows = [...table.querySelectorAll("[data-field]")];
  const equipment = tools.map(input => {
    const row = element("tr");
    row.className = "feature";
    const title = element("th", input.closest("label").textContent.trim());
    title.scope = "row";
    row.append(title);
    table.querySelector('[data-field="conditions"]').before(row);
    return {row, key: input.value};
  });

  function fillTable() {
    resetCopy();
    const chosen = [...picked].map(id => places.get(id));
    more.hidden = chosen.length !== 1;
    table.style.setProperty("--columns", chosen.length);
    for (const row of [names, ...rows, ...equipment.map(item => item.row)]) {
      row.replaceChildren(row.firstElementChild);
    }
    for (const {place, card} of chosen) {
      const header = element("th");
      header.scope = "col";
      const button = element("button", "×");
      button.type = "button";
      button.setAttribute("aria-label", labels.remove + " · " + place.name);
      button.addEventListener("click", () => remove(String(place.uid)));
      header.append(button, element("span", place.name));
      names.append(header);
      for (const row of rows) {
        const cell = element("td");
        const content = card.querySelector(fields[row.dataset.field]).cloneNode(true);
        for (const action of content.querySelectorAll(".compare-pick, .map-action")) action.remove();
        cell.dataset.access = place.acc;
        cell.append(content);
        row.append(cell);
      }
    }
    for (const {row, key} of equipment) {
      row.hidden = !chosen.some(({place}) => place.tools.includes(key));
      for (const {place} of chosen) {
        const yes = place.tools.includes(key);
        const cell = element("td", yes ? labels.yes : "—");
        if (yes) cell.className = "available";
        else cell.setAttribute("aria-label", labels.unknown);
        row.append(cell);
      }
    }
  }

  function canCompareHere() {
    return picked.size > 0 && [...picked].every(uid => places.has(uid));
  }

  function show() {
    fillTable();
    if (!comparison.open) comparison.showModal();
    const viewport = comparison.querySelector(".compare-grid");
    viewport.scrollTop = viewport.scrollLeft = 0;
    apply(true);
  }

  // A city page has only local cards. Mixed selections follow the real link
  // to the national directory instead of silently dropping the other cities.
  openLink.addEventListener("click", e => {
    if (e.metaKey || e.ctrlKey || e.shiftKey || e.altKey || !canCompareHere()) return;
    e.preventDefault();
    show();
  });
  function focusAfterClear() {
    (lastPick && lastPick.getClientRects().length ? lastPick : search).focus();
  }
  byId("compare-clear").addEventListener("click", () => {
    picked.clear();
    sync();
    focusAfterClear();
  });
  byId("compare-close").addEventListener("click", () => comparison.close());
  comparison.addEventListener("close", () => {
    if (comparison.open) return;
    resetCopy();
    apply(true);
    if (picked.size && document.activeElement === document.body) openLink.focus({preventScroll:true});
  });
  byId("compare-copy").addEventListener("click", async () => {
    const url = openLink.href;
    resetCopy();
    const revision = copyRevision;
    const isCurrent = () => revision === copyRevision && comparison.open && url === openLink.href;
    try {
      await navigator.clipboard.writeText(url);
      if (isCurrent()) status.textContent = labels.copied;
    } catch {
      if (!isCurrent()) return;
      manual.value = url;
      manual.hidden = false;
      status.textContent = labels.manual;
      manual.focus();
      manual.select();
    }
  });

  function restoreView() {
    const params = new URLSearchParams(location.hash.slice(6));
    if (params.get("compare") === "1" && canCompareHere()) show();
    else if (comparison.open) comparison.close();
    sync(false);
  }
  window.addEventListener("hashchange", restoreView);
  restoreView();
})();
