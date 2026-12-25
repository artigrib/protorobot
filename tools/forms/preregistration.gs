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
  participant: { name: 'Ucastnici', cols: ['name', 'email', 'role', 'city', 'project', 'hours_per_week', 'consent_partners', 'lang', 'captain', 'track', 'stack', 'stack_other', 'school', 'sim_level', 'hw_experience', 'bring_hw', 'bring_hw_what', 'bring_hw_other', 'looking_for', 'profile_url', 'consent_hiring', 'hw_access', 'hw_access_other'] },   // new columns go at the end: older rows stay aligned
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
    // Older clients may omit this field. Reject a supplied value that trims to nothing.
    var requiredField = d.form === 'partner' ? 'organisation' : 'city';
    if (requiredField in d && !clean(d[requiredField])) return out({ ok: false, error: 'fields' });
    // Older clients omit the UUID. Never deduplicate by email or by a blank ID.
    var id = d.request_id == null ? '' : String(d.request_id).toLowerCase();
    if (id && !/^[0-9a-f]{8}-[0-9a-f]{4}-4[0-9a-f]{3}-[89ab][0-9a-f]{3}-[0-9a-f]{12}$/.test(id)) return out({ ok: false, error: 'fields' });
    var columns = tab.cols.concat('request_id');
    var answers = tab.cols.filter(function (k) {
      return d.bring_hw === 'yes' || d.bring_hw === 'maybe' || (k !== 'bring_hw_what' && k !== 'bring_hw_other');
    });

    lock.waitLock(20000);
    var ss = SpreadsheetApp.getActiveSpreadsheet();
    var sh = ss.getSheetByName(tab.name);
    if (!sh) {
      sh = ss.insertSheet(tab.name);
      sh.appendRow(['received'].concat(columns));
      sh.setFrozenRows(1);
      sh.getRange(1, 1, 1, columns.length + 1).setFontWeight('bold');
    }
    // Write by header name, and add any column the tab does not have yet, so the code and an older tab never drift.
    var head = sh.getRange(1, 1, 1, Math.max(sh.getLastColumn(), 1)).getValues()[0].map(String);
    columns.forEach(function (k) {
      if (head.indexOf(k) < 0) { head.push(k); sh.getRange(1, head.length).setValue(k).setFontWeight('bold'); }
    });
    // Check and write under the same lock. A retry acknowledges the original row without sending mail again.
    if (id && sh.getLastRow() > 1) {
      var ids = sh.getRange(2, head.indexOf('request_id') + 1, sh.getLastRow() - 1, 1);
      if (ids.createTextFinder(id).matchEntireCell(true).findNext()) return out({ ok: true });
    }
    var row = head.map(function (k) {
      if (k === 'received') return new Date();
      if (k === 'request_id') return id;
      return answers.indexOf(k) < 0 ? '' : clean(d[k]);
    });
    sh.appendRow(row);
    SpreadsheetApp.flush();

    if (NOTIFY) {
      try {
        // Retired questions still have columns for submissions from older forms.
        var mailFields = answers.filter(function (k) {
          return (k !== 'hours_per_week' && k !== 'stack_other') || clean(d[k]) !== '';
        });
        MailApp.sendEmail({
          to: Session.getEffectiveUser().getEmail(),
          replyTo: email,
          subject: 'Build Season: ' + (d.form === 'partner' ? 'partner' : 'predregistrace') + ' / ' + clean(d.name),
          body: mailFields.map(function (k) { return k + ': ' + String(d[k] == null ? '' : d[k]).slice(0, 2000); }).join('\n') + '\n\n' + ss.getUrl()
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
