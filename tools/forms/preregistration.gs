/**
 * PROTO ROBOT Build Season: pre-registration endpoint (Google Apps Script, bound to the sheet).
 * Receives the JSON the forms on /hackathon/ post and appends a row to the tab
 * "Ucastnici" (participants) or "Partneri" (partners). Tabs and headers are created on first use.
 *
 * Deploy: Extensions > Apps Script > paste > Deploy > New deployment > Web app,
 * Execute as: Me, Who has access: Anyone. Put the /exec URL into FORM_ENDPOINT in gen_hackathon.py.
 * After any change of this code: Deploy > Manage deployments > Edit > Version: New version.
 */
var NOTIFY = true;   // e-mail the sheet owner about every new row
var TABS = {
  participant: { name: 'Ucastnici', cols: ['name', 'email', 'role', 'city', 'project', 'hours_per_week', 'consent_partners', 'lang', 'captain', 'track', 'stack', 'stack_other', 'school', 'sim_level', 'hw_experience', 'bring_hw', 'bring_hw_what', 'bring_hw_other', 'looking_for', 'profile_url', 'consent_hiring'] },   // new columns go at the end: older rows stay aligned
  partner:     { name: 'Partneri',  cols: ['name', 'email', 'organisation', 'interest', 'lang'] }
};

function doPost(e) {
  var lock = LockService.getScriptLock();
  try {
    var d = JSON.parse(e.postData.contents);
    var tab = TABS[d.form];
    if (!tab) return out({ ok: false, error: 'form' });
    if (d.website) return out({ ok: true });                       // honeypot: pretend success
    var email = clean(d.email);
    if (!clean(d.name) || !/^[^@\s]+@[^@\s]+\.[^@\s]+$/.test(email)) return out({ ok: false, error: 'fields' });

    lock.waitLock(20000);
    var ss = SpreadsheetApp.getActiveSpreadsheet();
    var sh = ss.getSheetByName(tab.name);
    if (!sh) {
      sh = ss.insertSheet(tab.name);
      sh.appendRow(['received'].concat(tab.cols));
      sh.setFrozenRows(1);
      sh.getRange(1, 1, 1, tab.cols.length + 1).setFontWeight('bold');
    }
    // Write by header name, and add any column the tab does not have yet, so the code and an older tab never drift.
    var head = sh.getRange(1, 1, 1, Math.max(sh.getLastColumn(), 1)).getValues()[0].map(String);
    tab.cols.forEach(function (k) {
      if (head.indexOf(k) < 0) { head.push(k); sh.getRange(1, head.length).setValue(k).setFontWeight('bold'); }
    });
    var row = head.map(function (k) {
      if (k === 'received') return new Date();
      return tab.cols.indexOf(k) < 0 ? '' : clean(d[k]);
    });
    sh.appendRow(row);

    if (NOTIFY) {
      try {
        MailApp.sendEmail({
          to: Session.getEffectiveUser().getEmail(),
          replyTo: email,
          subject: 'Build Season: ' + (d.form === 'partner' ? 'partner' : 'predregistrace') + ' / ' + clean(d.name),
          body: tab.cols.map(function (k) { return k + ': ' + String(d[k] == null ? '' : d[k]).slice(0, 2000); }).join('\n') + '\n\n' + ss.getUrl()
        });
      } catch (mailErr) { /* the row is saved; a failed e-mail must not fail the form */ }
    }
    return out({ ok: true });
  } catch (err) {
    return out({ ok: false, error: 'server' });
  } finally {
    try { lock.releaseLock(); } catch (x) {}
  }
}

function doGet() { return out({ ok: true, service: 'protorobot-preregistration' }); }

// Text only, capped, and never a formula in the sheet.
function clean(v) {
  var s = String(v == null ? '' : v).trim().slice(0, 2000);
  return /^[=+\-@\t\r]/.test(s) ? "'" + s : s;
}

function out(o) {
  return ContentService.createTextOutput(JSON.stringify(o)).setMimeType(ContentService.MimeType.JSON);
}

// Run once from the editor (Run > authorize) to grant access to the sheet and to sending e-mail.
function authorize() {
  SpreadsheetApp.getActiveSpreadsheet().getName();
  MailApp.getRemainingDailyQuota();
}
