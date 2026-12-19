  /* hiraya-ui portal fixes start (v2) - added by hiraya-ui.py; runs inside portal-core.js */
  (function () {
    var STAFF_DEL_FOLDERS = P.STAFF_FOLDERS || { 'Intake documents': 1 };

    /* 1. one record per Save press: a second identical save (double-click, slow network)
          within 20 seconds gets the first save's answer instead of making a new record */
    var recentSaves = {}, origSave = P.save;
    P.save = function (action, rec) {
      if (rec && rec.id) return origSave.call(P, action, rec);
      var fp = action + '|' + JSON.stringify(rec || {}), hit = recentSaves[fp];
      if (hit && Date.now() - hit.t < 20000) return hit.p;
      var p = origSave.call(P, action, rec);
      recentSaves[fp] = { t: Date.now(), p: p };
      p.catch(function () { delete recentSaves[fp]; });
      return p;
    };

    /* 2. the same file picked twice within a minute is uploaded once */
    var recentUploads = {}, origUpload = P.upload;
    P.upload = function (pid, file, category) {
      var k = [pid, category, file && file.name, file && file.size, file && file.lastModified].join('|'), hit = recentUploads[k];
      if (hit && Date.now() - hit.t < 60000) return hit.p;
      var p = origUpload.call(P, pid, file, category);
      recentUploads[k] = { t: Date.now(), p: p };
      p.catch(function () { delete recentUploads[k]; });
      return p;
    };

    /* 3. delete: files go to Google Drive Trash, records are removed from their Sheet tab */
    function filePid(fileId) {
      if (P.demo) { var f = (P.db.files || []).filter(function (x) { return x.id === fileId; })[0]; return f ? f.patientId : ''; }
      for (var pid in P.fileCache) {
        var c = P.fileCache[pid];
        if (c && (c.files || []).some(function (x) { return x.id === fileId; })) return pid;
      }
      return '';
    }
    function findFile(fileId) {
      var pid = filePid(fileId), list = P.demo ? (P.db.files || []) : ((P.fileCache[pid] || {}).files || []);
      return list.filter(function (x) { return x.id === fileId; })[0] || null;
    }
    P.deleteFile = function (pid, fileId) {
      if (P.demo) {
        P.db.files = (P.db.files || []).filter(function (x) { return x.id !== fileId; });
        demoSave(); return Promise.resolve({ ok: true });
      }
      P.setSync('', 'Deleting…');
      return post({ action: 'deleteFile', patientId: pid, fileId: fileId }).then(function (d) {
        if (!d || !d.ok) throw new Error(d && d.error || 'Not deleted');
        var c = P.fileCache[pid];
        if (c) c.files = (c.files || []).filter(function (x) { return x.id !== fileId; });
        P.setSync('', d.blind ? 'Deleted — refresh to confirm' : 'Moved to Google Drive Trash');
        return d;
      });
    };
    var KIND_LIST = { visit: 'visits', rx: 'prescriptions', appt: 'appointments' };
    P.deleteRecord = function (kind, id) {
      var list = KIND_LIST[kind];
      function dropLocal() {
        var rec = (P.db[list] || []).filter(function (x) { return x.id === id; })[0];
        P.db[list] = (P.db[list] || []).filter(function (x) { return x.id !== id; });
        if (rec && rec.patientId) delete P.fileCache[rec.patientId];
        if (P.demo) P.db.files = (P.db.files || []).filter(function (x) { return String(x.name).indexOf(id) < 0; });
      }
      if (P.demo) { dropLocal(); demoSave(); return Promise.resolve({ ok: true }); }
      P.setSync('', 'Deleting…');
      return post({ action: 'deleteRecord', kind: kind, id: id }).then(function (d) {
        if (!d || !d.ok) throw new Error(d && d.error || 'Not deleted');
        dropLocal(); P.setSync('', 'Deleted'); return d;
      });
    };

    /* Delete buttons next to files, visit notes, prescriptions and appointments */
    var CSS = '.hy-frow{display:flex;align-items:center;gap:6px}.hy-frow>.frow{flex:1;min-width:0}' +
      '.hy-del{background:transparent;border:1px solid rgba(162,59,59,.35);color:#a23b3b;border-radius:999px;padding:4px 11px;font:600 12px/1.4 inherit;cursor:pointer;white-space:nowrap}' +
      '.hy-del:hover{background:rgba(162,59,59,.08)}.hy-del[disabled]{opacity:.5;cursor:wait}';
    function delBtn(kind, id, extraCls) {
      return '<button type="button" class="hy-del' + (extraCls ? ' ' + extraCls : '') + '" data-hydel="' + kind + '" data-hyid="' + P.esc(id) + '">Delete</button>';
    }
    var origFilesHTML = P.filesHTML;
    P.filesHTML = function (files) {
      if (!files || !files.length) return origFilesHTML.call(P, files || []);
      return files.map(function (f) {
        var can = P.role === 'doctor' || STAFF_DEL_FOLDERS[f.folder];
        return '<div class="hy-frow">' + origFilesHTML.call(P, [f]) + (can ? delBtn('file', f.id) : '') + '</div>';
      }).join('');
    };
    function addAfter(el, kind, id) {
      if (el.getAttribute('data-hydone')) return;
      el.setAttribute('data-hydone', '1');
      el.insertAdjacentHTML('afterend', delBtn(kind, id, 'btn sm ghost'));
    }
    function decorate() {
      [].forEach.call(document.querySelectorAll('button[data-editv]'), function (b) { addAfter(b, 'visit', b.getAttribute('data-editv')); });
      if (P.role === 'doctor') [].forEach.call(document.querySelectorAll('button[data-print]'), function (b) {
        var id = b.getAttribute('data-print'), r = (P.db.prescriptions || []).filter(function (x) { return x.id === id; })[0];
        if (r && r.doctor === P.doctor) addAfter(b, 'rx', id);
      });
      if (P.role !== 'doctor') [].forEach.call(document.querySelectorAll('button[data-appt]'), function (b) { addAfter(b, 'appt', b.getAttribute('data-appt')); });
    }
    var ASK = {
      file: 'Delete this file? It moves to Google Drive Trash, where it can be restored for 30 days.',
      visit: 'Delete this visit note? It is removed from the records, and its PDF moves to Google Drive Trash.',
      rx: 'Delete this prescription? It is removed from the records, and its PDF moves to Google Drive Trash.',
      appt: 'Delete this appointment? It is removed from the schedule.'
    };
    function onDelete(e) {
      var b = e.target.closest && e.target.closest('[data-hydel]'); if (!b) return;
      e.preventDefault(); e.stopPropagation();
      var kind = b.getAttribute('data-hydel'), id = b.getAttribute('data-hyid');
      var label = kind === 'file' ? ((findFile(id) || {}).name || 'this file') : id;
      if (!window.confirm(ASK[kind] + '\n\n' + String(label).replace(/^\d{4}-\d{2}-\d{2} /, ''))) return;
      b.disabled = true; b.textContent = 'Deleting…';
      var job = kind === 'file' ? P.deleteFile(filePid(id), id) : P.deleteRecord(kind, id);
      job.then(function () {
        P.toast(kind === 'file' ? 'Moved to Google Drive Trash' : 'Deleted');
        if (kind === 'file') { var row = b.closest('.hy-frow'); if (row) row.remove(); }
        else { var rb = document.getElementById('refreshBtn'); if (rb) rb.click(); }
      }).catch(function (err) {
        b.disabled = false; b.textContent = 'Delete';
        P.setSync('err', 'Not deleted — ' + err.message); P.toast('Could not delete: ' + err.message);
      });
    }
    function boot() {
      var st = document.createElement('style'); st.textContent = CSS; document.head.appendChild(st);
      document.addEventListener('click', onDelete, true);
      decorate();
      new MutationObserver(function () { decorate(); }).observe(document.body, { childList: true, subtree: true });
    }
    if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', boot); else boot();

    /* 4. "Confirmed" step in the appointment pipeline: Scheduled -> Confirmed -> Arrived.
          Setting it emails the patient a confirmation (done by the CRM script, once). */
    if (P.APPT_STATUSES && P.APPT_STATUSES.indexOf('Confirmed') < 0) {
      var si = P.APPT_STATUSES.indexOf('Scheduled');
      P.APPT_STATUSES.splice(si < 0 ? 0 : si + 1, 0, 'Confirmed');
    }
    function confirmStyle() {
      if (document.getElementById('hy-confirmed-css')) return;
      var st = document.createElement('style'); st.id = 'hy-confirmed-css';
      st.textContent = '.pill.Confirmed{background:#E2F1E8;color:#1E6B45}.appt.s-Confirmed{border-left-color:#2E8B57}';
      (document.head || document.documentElement).appendChild(st);
    }
    if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', confirmStyle); else confirmStyle();
  })();
  /* hiraya-ui portal fixes end */
