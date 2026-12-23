/* store.js: stands in for Claude's database (window.claude.use('db')) so the app code runs unchanged.
   Same calls the apps use: db.collection(name).where(f,'>=',v).onSnapshot(cb), db.collection(name).onSnapshot(cb),
   db.doc('coll/id').set(obj) / .delete() / .onSnapshot(cb).
   Everything is saved on the phone first (localStorage), then sent to the server from an outbox, so logging works
   with no signal and syncs later. Config comes from window.WK_CONF = {app:'hc'|'eg', person:'H'|'E', api:'…/api/'}. */
(function () {
  'use strict';
  const C = window.WK_CONF || {};
  const P = 'wk_' + C.app + '_';
  const COLLS = ['ticks', 'days', 'settings', 'prefs'];
  const get = (k, d) => { try { const v = localStorage.getItem(P + k); return v == null ? d : JSON.parse(v); } catch (e) { return d; } };
  const put = (k, v) => { try { localStorage.setItem(P + k, JSON.stringify(v)); } catch (e) {} };
  const clone = o => o == null ? o : JSON.parse(JSON.stringify(o));

  let docs = get('docs', {});      // 'coll/id' -> {data, u, deleted}
  let outbox = get('outbox', {});  // 'coll/id' -> {coll, id, data, u, deleted}
  let rev = get('rev', 0);
  let synced = false, syncing = false, again = false, signedOut = false, lastOk = 0;
  const subs = new Set();

  function persist() { put('docs', docs); put('outbox', outbox); put('rev', rev); }

  function collSnap(s) {
    const out = [];
    for (const k in docs) {
      const slash = k.indexOf('/'); if (k.slice(0, slash) !== s.coll) continue;
      const d = docs[k]; if (!d || d.deleted) continue;
      if (s.where && !s.where.every(([f, op, v]) => { const x = d.data && d.data[f];
        return op === '>=' ? x >= v : op === '<=' ? x <= v : op === '==' ? x === v : op === '>' ? x > v : op === '<' ? x < v : true; })) continue;
      const id = k.slice(slash + 1), data = d.data;
      out.push({ id, data: () => clone(data), exists: true });
    }
    return { docs: out, size: out.length, empty: !out.length, metadata: { fromCache: !synced } };
  }
  function docSnap(s) {
    const d = docs[s.coll + '/' + s.id], ok = !!d && !d.deleted;
    return { id: s.id, exists: ok, data: () => ok ? clone(d.data) : undefined, metadata: { fromCache: !synced } };
  }
  function emit() {
    for (const s of subs) { try { s.cb(s.kind === 'doc' ? docSnap(s) : collSnap(s)); } catch (e) { console.error(e); } }
    badge();
  }
  function listen(s) { subs.add(s); setTimeout(() => { if (subs.has(s)) s.cb(s.kind === 'doc' ? docSnap(s) : collSnap(s)); }, 0); return () => subs.delete(s); }

  function write(coll, id, data, deleted) {
    if (!COLLS.includes(coll)) return Promise.reject(new Error('unknown collection ' + coll));
    const key = coll + '/' + id, cur = docs[key];
    const u = Math.max(Date.now(), (cur && cur.u || 0) + 1);
    docs[key] = { data: deleted ? null : clone(data), u, deleted: !!deleted };
    outbox[key] = { coll, id, data: deleted ? null : clone(data), u, deleted: !!deleted };
    persist(); emit(); soon();
    return Promise.resolve();
  }

  let soonT = 0;
  function soon() { clearTimeout(soonT); soonT = setTimeout(sync, 800); }

  async function sync() {
    if (syncing) { again = true; return; }
    if (typeof navigator !== 'undefined' && navigator.onLine === false) { badge(); return; }
    syncing = true;
    try {
      let more = true;
      while (more) {
        const sent = Object.values(outbox).slice(0, 500);
        const r = await fetch(C.api + 'sync.php', { method: 'POST', credentials: 'same-origin', cache: 'no-store',
          headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ since: rev, docs: sent }) });
        if (r.status === 401) { signedOut = true; break; }
        if (!r.ok) throw new Error('sync ' + r.status);
        const j = await r.json();
        signedOut = false;
        for (const s of sent) { const k = s.coll + '/' + s.id; if (outbox[k] && outbox[k].u === s.u) delete outbox[k]; }
        let changed = false;
        for (const d of j.docs || []) {
          const k = d.coll + '/' + d.id, cur = docs[k];
          if (outbox[k]) continue;
          if (!cur || d.u >= cur.u) { docs[k] = { data: d.deleted ? null : d.data, u: d.u, deleted: !!d.deleted }; changed = true; }
        }
        rev = Math.max(rev, j.rev || 0);
        more = !!j.more || Object.keys(outbox).length > 0 && sent.length === 500;
        persist();
        if (changed || !synced) { synced = true; emit(); }
      }
      lastOk = Date.now();
    } catch (e) { /* no signal or server busy: everything stays on the phone and goes later */ }
    syncing = false; badge();
    if (again) { again = false; soon(); }
  }

  /* small status note: only shows when something is waiting or the phone is signed out */
  let bEl = null;
  function badge() {
    if (typeof document === 'undefined' || !document.body) return;
    if (!bEl) { bEl = document.createElement('div'); bEl.id = 'wksync'; bEl.setAttribute('role', 'status');
      bEl.style.cssText = 'position:fixed;left:50%;transform:translateX(-50%);bottom:calc(10px + env(safe-area-inset-bottom));z-index:50;font:600 13px/1.2 system-ui,sans-serif;padding:8px 12px;border-radius:999px;background:#17191c;color:#fff;box-shadow:0 2px 10px rgba(0,0,0,.25);display:none;max-width:92vw;text-align:center';
      document.body.appendChild(bEl); }
    const n = Object.keys(outbox).length;
    if (signedOut) { bEl.innerHTML = 'Signed out on this phone. <a href="./" style="color:#ffd36e">Sign in</a> to sync' + (n ? ' (' + n + ' waiting)' : ''); bEl.style.display = 'block'; }
    else if (n) { bEl.textContent = 'Saved on this phone, will sync (' + n + ')'; bEl.style.display = 'block'; }
    else bEl.style.display = 'none';
  }

  function query(coll, where) {
    return {
      where(f, op, v) { return query(coll, [...(where || []), [f, op, v]]); },
      onSnapshot(cb, err) { return listen({ kind: 'coll', coll, where, cb, err }); },
      get() { return Promise.resolve(collSnap({ coll, where })); },
      doc(id) { return db.doc(coll + '/' + id); },
    };
  }
  const db = {
    collection(name) { return query(name, null); },
    doc(path) {
      const i = path.indexOf('/'), coll = path.slice(0, i), id = path.slice(i + 1);
      return {
        id,
        set(data) { return write(coll, id, data, false); },
        update(patch) { const cur = docs[path]; return write(coll, id, { ...(cur && !cur.deleted ? cur.data : {}), ...patch }, false); },
        delete() { return write(coll, id, null, true); },
        get() { return Promise.resolve(docSnap({ coll, id })); },
        onSnapshot(cb, err) { return listen({ kind: 'doc', coll, id, cb, err }); },
      };
    },
  };

  /* backup in the same shape as the workout history export; restore merges by id and never wipes */
  function backup() {
    const name = C.person === 'E' ? 'edwin' : 'heather';
    const apps = { [name]: { ticks: [], days: [], settings: [], prefs: [] } };
    for (const k in docs) { const d = docs[k]; if (!d || d.deleted) continue; const i = k.indexOf('/'), c = k.slice(0, i);
      if (apps[name][c]) apps[name][c].push({ id: k.slice(i + 1), data: d.data, updatedAt: new Date(d.u).toISOString() }); }
    return { exported_at: new Date().toISOString(), note: 'Backup from ' + location.host + location.pathname, apps };
  }
  function restore(j) {
    let n = 0;
    if (!j || !j.apps) throw new Error('not a backup file');
    for (const app of Object.values(j.apps)) for (const c of COLLS) for (const d of (app && app[c]) || []) {
      if (!d || !d.id || !d.data) continue;
      if (c !== 'settings' && c !== 'prefs' && d.data.p && d.data.p !== C.person) continue;
      const k = c + '/' + d.id, cur = docs[k], u = Date.parse(d.updatedAt) || 1;
      if (cur && cur.u >= u) continue;
      docs[k] = { data: clone(d.data), u, deleted: false };
      outbox[k] = { coll: c, id: String(d.id), data: clone(d.data), u, deleted: false };
      n++;
    }
    persist(); emit(); soon();
    return n;
  }

  window.WKS = { db, sync, backup, restore, status: () => ({ waiting: Object.keys(outbox).length, synced, signedOut, lastOk }) };
  window.claude = window.claude || {};
  window.claude.use = async name => name === 'db' ? db : null;

  addEventListener('online', sync);
  if (typeof document !== 'undefined') document.addEventListener('visibilitychange', () => { if (!document.hidden) sync(); });
  setInterval(sync, 60000);
  if (typeof document !== 'undefined') {
    if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', badge); else badge();
  }
  sync();

  if ('serviceWorker' in navigator && location.protocol === 'https:') {
    addEventListener('load', () => navigator.serviceWorker.register('sw.js').catch(() => {}));
  }
})();
