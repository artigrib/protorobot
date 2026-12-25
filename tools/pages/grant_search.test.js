// Run with node --test tools/pages/grant_search.test.js after regenerating the catalogue.
const {test} = require("node:test");
const assert = require("node:assert/strict");
const {readFileSync} = require("node:fs");
const {resolve} = require("node:path");

function catalogue(page, instant = "2026-12-21T11:00:00Z") {
  const html = readFileSync(resolve(__dirname, "../..", page), "utf8");
  const source = html.match(/<script>\s*([\s\S]*?)\/\/ Render catalogue/)[1];
  const current = () => typeof instant === "function" ? instant() : instant;
  class Clock extends Date {
    constructor(...args) { super(...(args.length ? args : [current()])); }
    static now() { return Date.parse(current()); }
  }
  const {selectGrants, D} = new Function("Date", source + "\nreturn {selectGrants,D};")(Clock);
  return (query = "", category = "all", status = "listed") =>
    selectGrants(D.items, query, category, status);
}

for (const page of ["granty/index.html", "en/granty/index.html"]) {
  test(page + " filters programmes and calendar together, then resets", () => {
    const find = catalogue(page);
    const initial = find();
    assert.deepEqual(initial.dates.map(d => d.date), [
      "2026-12-31", "2027-01-04", "2027-01-20", "2027-03-17", "2027-03-18"
    ]);
    assert.deepEqual(find("JLC", "eu"), {items: [], dates: []});
    const hw = find("jLc", "hw", "dated");
    assert.deepEqual(hw.items.map(g => g.name), ["JLC Hardware Accelerator"]);
    assert.deepEqual(hw.dates.map(d => [d.g.name, d.kind]), [["JLC Hardware Accelerator", "end"]]);
    assert.equal(find("op tak", "cz", "dated").dates.length, 0);
    assert.deepEqual(find(), initial);
  });

  test(page + " separates paused, future, undated and closed calls", () => {
    const find = catalogue(page);
    const paused = find("nrb", "cz", "paused");
    assert.deepEqual(paused.items.map(g => g.name), ["NRB: Expanze úvěry"]);
    assert.equal(paused.dates.length, 0);
    assert.equal(find("nrb", "cz", "rolling").items.length, 0);
    assert.deepEqual(find("nadace cez", "school", "upcoming").dates.map(d => d.kind), ["open"]);
    assert.equal(find("StartupYard", "accel", "watch").items.length, 1);
    assert.equal(find("Y Combinator").items.length, 0);
    assert.equal(find("Y Combinator", "accel", "closed").items.length, 1);
    assert.equal(find("", "all", "all").items.length, find().items.length + find("", "all", "closed").items.length);
  });

  test(page + " keeps rolling applications available across Brussels cut-offs", () => {
    const eic = time => catalogue(page, time)("EIC Accelerator", "eu", "rolling");
    const before = eic("2027-01-20T15:59:00Z");
    assert.deepEqual(before.dates.map(d => [d.kind, d.time]), [["batch", "17:00"], ["batch", "17:00"]]);
    assert.deepEqual(eic("2027-01-20T16:00:00Z").dates.map(d => d.date), ["2027-03-17"]);
    const after = eic("2027-11-04T16:00:00Z");
    assert.equal(after.items.length, 1);
    assert.equal(after.dates.length, 0);
  });
}

test("equivalent searches work in either language without Czech accents", () => {
  for (const page of ["granty/index.html", "en/granty/index.html"]) {
    const find = catalogue(page);
    for (const query of ["3D tisk", "3d printing", "osazeni DPS", "pcb assembly"]) {
      assert.deepEqual(find(query, "hw", "dated").items.map(g => g.name), ["JLC Hardware Accelerator"]);
    }
    assert.equal(find("GPU", "compute", "rolling").items[0].name, "EuroHPC AI Factories");
    assert.equal(find("zzyyxx").items.length, 0);
  }
});

for (const page of ["granty/index.html", "en/granty/index.html"]) {
  test(page + " refreshes dates and status in the same page instance", () => {
    let time = "2026-12-31T22:59:00Z";
    const find = catalogue(page, () => time);
    assert.deepEqual(find("JLC", "hw", "dated").dates.map(d => d.date), ["2026-12-31"]);
    time = "2026-12-31T23:00:00Z";
    assert.equal(find("JLC").items.length, 0);
    assert.equal(find("JLC", "hw", "closed").items.length, 1);
    time = "2027-01-20T15:59:00Z";
    assert.deepEqual(find("EIC Accelerator", "eu", "rolling").dates.map(d => d.date), ["2027-01-20", "2027-03-17"]);
    time = "2027-01-20T16:00:00Z";
    assert.deepEqual(find("EIC Accelerator", "eu", "rolling").dates.map(d => d.date), ["2027-03-17"]);
    time = "2027-11-04T16:00:00Z";
    const rolling = find("EIC Accelerator", "eu", "rolling");
    assert.equal(rolling.items.length, 1);
    assert.equal(rolling.items[0].next, undefined);
    assert.equal(rolling.dates.length, 0);
    time = "2026-12-31T22:59:00Z";
    assert.equal(find("JLC", "hw", "dated").items.length, 1);
    assert.equal(find("NRB", "cz", "paused").items.length, 1);
  });
}

for (const page of ["granty/index.html", "en/granty/index.html"]) {
  test(page + " matches AI, AR and VR as acronyms, not substrings", () => {
    const find = catalogue(page);
    for (const query of ["AI", "AR", "VR", "ai", "ar", "vr"]) {
      const expected = find("", "all", "all").items.filter(g => g.search.split(" ").includes(query.toLowerCase()));
      assert.deepEqual(find(query, "all", "all").items.map(g => g.name), expected.map(g => g.name));
    }
    assert.equal(find("AI", "support", "all").items.some(g => g.name === "Pražský inovační institut"), false);
    assert.equal(find("AI", "hw", "all").items.some(g => g.name === "JLC Hardware Accelerator"), false);
    assert.equal(find("AI Factories", "compute", "rolling").items.some(g => g.name === "EuroHPC AI Factories"), true);
    assert.equal(find("JLC", "hw", "dated").dates.length, 1);
  });
}
