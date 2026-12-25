// Run with node --test tools/forms/preregistration.test.js. All Apps Script services are local fakes.
const test = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const vm = require('node:vm');
const source = fs.readFileSync(__dirname + '/preregistration.gs', 'utf8');

function fixture() {
  const sheets = {}, mail = [];
  let locked = false;
  const lock = {
    waitLock() { assert.equal(locked, false); locked = true; },
    releaseLock() { locked = false; }
  };
  const book = {
    getSheetByName(name) { assert.ok(locked); return sheets[name]; },
    getUrl: () => 'local',
    insertSheet(name) {
      const rows = [];
      return sheets[name] = {
        rows, setFrozenRows() {},
        appendRow(row) { assert.ok(locked); rows.push([...row]); },
        getLastRow: () => rows.length,
        getLastColumn: () => rows[0].length,
        getRange(r, c, h = 1, w = 1) {
          return {
            setFontWeight() {},
            setValue(value) { rows[r - 1][c - 1] = value; return this; },
            getValues: () => rows.slice(r - 1, r - 1 + h).map(row => row.slice(c - 1, c - 1 + w)),
            createTextFinder(value) {
              const cells = this.getValues().flat();
              return { matchEntireCell: exact => ({ findNext: () => exact && cells.includes(value) }) };
            }
          };
        }
      };
    }
  };
  const app = {
    LockService: { getScriptLock: () => lock },
    SpreadsheetApp: { getActiveSpreadsheet: () => book, flush() { assert.ok(locked); } },
    Session: { getEffectiveUser: () => ({ getEmail: () => 'organiser@example.test' }) },
    MailApp: { sendEmail: message => mail.push(message) },
    ContentService: { MimeType: {}, createTextOutput: s => ({ setMimeType: () => JSON.parse(s) }) }
  };
  vm.runInNewContext(source, app);
  function post(values) {
    const data = { form: 'participant', name: 'Test', email: 'person@example.test', ...values };
    const response = app.doPost({ postData: { contents: JSON.stringify(data) } });
    assert.equal(locked, false);
    return response;
  }
  return { sheets, mail, book, post };
}

const request_id = '4212c679-8699-4bf1-a9cd-6dc0afaaa33a';
test('lost response and retry save one row and notify once per form', () => {
  const { sheets, mail, post } = fixture();
  for (const form of ['participant', 'partner']) {
    post({ form, request_id });
    assert.deepEqual(post({ form, request_id }), { ok: true });
  }
  assert.equal(sheets.Ucastnici.rows.length, 2);
  assert.equal(sheets.Partneri.rows.length, 2);
  assert.equal(mail.length, 2);
  assert.ok(post({ request_id: 'fc82028d-2936-49af-b290-592658222610' }).ok);
  assert.equal(sheets.Ucastnici.rows.length, 3);
});

test('older clients and reordered columns work before and after the ID column is added', () => {
  const { book, post, mail } = fixture();
  const { rows } = book.insertSheet('Ucastnici');
  rows.push(['email', 'notes', 'received', 'name'], ['old@example.test', 'keep', '', 'Old']);
  assert.ok(post({}).ok);
  assert.ok(post({}).ok);
  assert.equal(rows[1][1], 'keep');
  assert.equal(rows[2][3], 'Test');
  assert.equal(rows[3][rows[0].indexOf('request_id')], '');
  rows[1].length = rows[0].length;
  for (const row of rows) row.unshift(row.pop());
  assert.ok(post({ request_id }).ok);
  assert.ok(post({ request_id }).ok);
  assert.equal(rows[4][0], request_id);
  assert.equal(rows.length, 5);
  assert.equal(mail.length, 3);
});

test('blank contact details and incomplete email domains never reach the sheet or mail', () => {
  const { sheets, mail, post } = fixture();
  for (const data of [{ name: '  ' }, { email: 'name@localhost' }, { city: ' \t ' },
                      { form: 'partner', organisation: '   ' }]) {
    assert.deepEqual(post(data), { ok: false, error: 'fields' });
  }
  assert.deepEqual(sheets, {});
  assert.equal(mail.length, 0);
  assert.ok(post({ city: 'Praha' }).ok);
  assert.ok(post({ form: 'partner', organisation: 'Test' }).ok);
});

test('malformed ID is rejected without creating a tab or sending mail', () => {
  const { sheets, mail, post } = fixture();
  assert.deepEqual(post({ request_id: 'invalid' }), { ok: false, error: 'fields' });
  assert.deepEqual(sheets, {});
  assert.equal(mail.length, 0);
});

test('retired questions stay in the sheet but appear in mail only when answered', () => {
  const { sheets, mail, post } = fixture();
  for (const fields of [{}, { hours_per_week: ' ', stack_other: null },
                        { hours_per_week: '5-10' }, { stack_other: 'Webots' }]) {
    assert.ok(post({ ...fields, captain: 'no', stack: 'ros2' }).ok);
    const rows = sheets.Ucastnici.rows;
    const body = mail.at(-1).body;
    assert.match(body, /^captain: no$/m);
    assert.match(body, /^stack: ros2$/m);
    for (const key of ['hours_per_week', 'stack_other']) {
      const value = (fields[key] || '').trim();
      assert.equal(rows.at(-1)[rows[0].indexOf(key)], value);
      const lines = body.split('\n').filter(line => line.startsWith(key + ':'));
      assert.deepEqual(lines, value ? [key + ': ' + value] : []);
    }
  }
});

test('declining equipment omits stale details from both destinations', () => {
  const { sheets, mail, post } = fixture();
  const details = { bring_hw_what: 'motors', bring_hw_other: 'secret' };
  assert.ok(post({ bring_hw: 'no', ...details, consent_hiring: 'no' }).ok);
  assert.ok(post({ bring_hw: 'maybe', ...details }).ok);
  const [head, no, maybe] = sheets.Ucastnici.rows;
  for (const [key, value] of Object.entries(details)) {
    assert.equal(no[head.indexOf(key)], '');
    assert.equal(maybe[head.indexOf(key)], value);
  }
  assert.equal(no[head.indexOf('consent_hiring')], 'no');
  assert.equal(no[head.indexOf('consent_partners')], '');
  assert.doesNotMatch(mail[0].body, /bring_hw_what|bring_hw_other|motors|secret/);
  assert.match(mail[1].body, /secret/);
});

test('equipment access stays separate from willingness and project items', () => {
  const { sheets, mail, post } = fixture();
  const data = { hw_access: 'cnc, motors', hw_access_other: 'laser cutter',
                 bring_hw_what: 'motors', bring_hw_other: 'weekends' };
  for (const bring_hw of ['yes', 'maybe', 'no', '', undefined]) {
    assert.ok(post({ ...data, bring_hw }).ok);
    const rows = sheets.Ucastnici.rows;
    const value = key => rows.at(-1)[rows[0].indexOf(key)];
    const willing = bring_hw === 'yes' || bring_hw === 'maybe';
    assert.equal(value('hw_access'), data.hw_access);
    assert.equal(value('hw_access_other'), data.hw_access_other);
    assert.equal(value('bring_hw'), bring_hw || '');
    assert.equal(value('bring_hw_what'), willing ? 'motors' : '');
    assert.equal(value('bring_hw_other'), willing ? 'weekends' : '');
    assert.match(mail.at(-1).body, /hw_access: cnc, motors/);
    assert.equal(mail.at(-1).body.includes('weekends'), willing);
  }
  assert.ok(post({ form: 'partner', ...data, bring_hw: 'yes' }).ok);
  assert.ok(!sheets.Partneri.rows[0].includes('hw_access'));
  assert.doesNotMatch(mail.at(-1).body, /cnc|laser cutter|weekends/);
});
