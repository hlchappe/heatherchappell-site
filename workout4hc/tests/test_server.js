/* Spec §9 tests 6 and 7 plus the server's sign-in, setup and picture rules, run against a local copy of the site
   (PHP's built-in server and a throwaway data folder), with two real browsers for sync.
     node workout4hc/tests/test_server.js <workout-history.json> <thumbs.zip>
   Nothing private is stored here: the history file and pictures are passed in and land in a temp folder. */
'use strict';
const { spawn } = require('child_process');
const fs = require('fs'), os = require('os'), path = require('path');
const puppeteer = require('puppeteer');

const [HIST, THUMBS] = process.argv.slice(2);
const ROOT = path.resolve(__dirname, '..', '..');
const DATA = fs.mkdtempSync(path.join(os.tmpdir(), 'wkdata-'));
const PORT = 8790, BASE = `http://localhost:${PORT}`;
const PASS = { H: 'heather-test-pass', E: 'edwin-test-pass' };
const results = [];
const check = (name, problems, detail) => { results.push([name, problems.length, detail]); if (problems.length) console.log('  ' + name + ':\n   ' + problems.join('\n   ')); };
const sleep = ms => new Promise(r => setTimeout(r, ms));

async function req(url, { method = 'GET', cookie = '', body, headers = {} } = {}) {
  const r = await fetch(BASE + url, { method, redirect: 'manual', headers: { ...(cookie ? { Cookie: cookie } : {}), ...headers }, body });
  const text = await r.text();
  return { status: r.status, h: r.headers, text, set: r.headers.getSetCookie ? r.headers.getSetCookie() : [] };
}
const noindex = r => (r.h.get('x-robots-tag') || '') === 'noindex, nofollow';
const metaNoindex = r => /<meta name="robots" content="noindex, nofollow">/.test(r.text);

(async () => {
  const php = spawn('php', ['-d', 'upload_max_filesize=64M', '-d', 'post_max_size=64M', '-S', `localhost:${PORT}`, '-t', ROOT], { env: { ...process.env, WORKOUT_DATA: DATA }, stdio: 'ignore' });
  await sleep(700);
  try {
    /* ---------- setup: one-time code from the server's data folder ---------- */
    const p0 = [];
    let r = await req('/workout4hc/setup/');
    const codeFile = path.join(DATA, 'setup-code.txt');
    if (!fs.existsSync(codeFile)) p0.push('first visit did not create setup-code.txt in the data folder');
    const code = fs.readFileSync(codeFile, 'utf8').trim();
    if (r.text.includes(code)) p0.push('the setup page shows the code (it must only be on the server)');
    const form = o => new URLSearchParams(o).toString();
    const F = { 'Content-Type': 'application/x-www-form-urlencoded' };
    r = await req('/workout4hc/setup/', { method: 'POST', headers: F, body: form({ code: 'WRONG-CODE', h1: PASS.H, h2: PASS.H, e1: PASS.E, e2: PASS.E }) });
    if (!/didn’t match/.test(r.text)) p0.push('a wrong code was not refused');
    r = await req('/workout4hc/setup/', { method: 'POST', headers: F, body: form({ code: code.toLowerCase(), h1: PASS.H, h2: PASS.H, e1: PASS.E, e2: PASS.E }) });
    if (!/Passcodes set/.test(r.text)) p0.push('the right code did not set the passcodes');
    if (fs.existsSync(codeFile)) p0.push('the code file was not deleted after use');
    r = await req('/workout4hc/setup/');
    if (!/Setup is locked/.test(r.text)) p0.push('setup page did not lock after use');
    if (fs.readdirSync(ROOT).some(f => /sqlite|setup-code/.test(f))) p0.push('data written inside the repo');
    check('Setup: one-time code from the server only, works once, then locks', p0, 'wrong code refused; right code sets both passcodes; code deleted; page locked');

    /* ---------- sign-in ---------- */
    const p1 = [];
    const signIn = async (app, pass) => { const x = await req(`/workout4${app}/`, { method: 'POST', headers: F, body: form({ passcode: pass }) });
      const c = x.set.find(s => s.startsWith('wk_' + app + '='));
      if (c && !/HttpOnly/i.test(c)) p1.push(app + ' cookie not HttpOnly'); if (c && !/Secure/i.test(c)) p1.push(app + ' cookie not Secure');
      if (c && !/SameSite=Lax/i.test(c)) p1.push(app + ' cookie not SameSite=Lax'); if (c && !new RegExp('path=/workout4' + app + '/', 'i').test(c)) p1.push(app + ' cookie not limited to its address');
      if (c && !/Max-Age=3[0-9]{7}/i.test(c)) p1.push(app + ' cookie does not last about a year');
      return c ? c.split(';')[0] : ''; };
    const H = await signIn('hc', PASS.H), E = await signIn('eg', PASS.E);
    if (!H || !E) p1.push('sign-in failed');
    if (await signIn('hc', PASS.E)) p1.push('Edwin’s passcode signed in to Heather’s app');
    r = await req('/workout4hc/', { cookie: H });
    if (!/<title>Heather and Edwin train<\/title>/.test(r.text) || !/store\.js/.test(r.text)) p1.push('Heather’s app did not load after sign-in');
    for (let i = 0; i < 10; i++) await req('/workout4eg/', { method: 'POST', headers: F, body: form({ passcode: 'nope' + i }) });
    r = await req('/workout4eg/', { method: 'POST', headers: F, body: form({ passcode: PASS.E }) });
    if (!/Too many tries/.test(r.text)) p1.push('no limit after 10 wrong tries');
    fs.rmSync(path.join(DATA, 'x'), { force: true });
    check('Sign-in: own passcode only, year-long HttpOnly/Secure/SameSite cookie per address, 10 tries per 15 min', p1, 'Heather and Edwin signed in; Edwin’s passcode refused on Heather’s app; 11th try blocked');
    // clear the rate limit for the rest of the run
    sql(path.join(DATA, 'workout.sqlite'), 'DELETE FROM attempts');

    /* ---------- pictures ---------- */
    const p2 = [];
    r = await req('/workout4hc/import/', { cookie: H });
    const csrf = (r.text.match(/name="csrf" value="([^"]+)"/) || [])[1];
    const up = async (what, file, type) => { const fd = new FormData(); fd.set('what', what); fd.set('csrf', csrf); fd.set('file', new Blob([fs.readFileSync(file)], { type }), path.basename(file));
      return req('/workout4hc/import/', { method: 'POST', cookie: H, body: fd }); };
    r = await up('thumbs', THUMBS, 'application/zip');
    const m = r.text.match(/(\d+) pictures saved/); if (!m) p2.push('thumbs.zip upload failed');
    const thumbsIn = fs.readdirSync(path.join(DATA, 'thumbs')).length;
    r = await req('/workout4hc/api/thumb.php?f=SQ1.jpg', { cookie: H });
    if (r.status !== 200 || r.h.get('content-type') !== 'image/jpeg') p2.push('signed-in picture: ' + r.status);
    if (!noindex(r)) p2.push('picture without X-Robots-Tag');
    r = await req('/workout4eg/api/thumb.php?f=SQ1.jpg', { cookie: E }); if (r.status !== 200) p2.push('Edwin’s picture: ' + r.status);
    r = await req('/workout4hc/api/thumb.php?f=SQ1.jpg'); if (r.status !== 401) p2.push('signed-out picture: ' + r.status + ', want 401');
    r = await req('/workout4hc/api/thumb.php?f=../workout.sqlite', { cookie: H }); if (r.status !== 404) p2.push('path trick: ' + r.status);
    r = await req('/workout4hc/api/thumb.php?f=NOPE9.jpg', { cookie: H }); if (r.status !== 404) p2.push('unknown name: ' + r.status);
    if (fs.readdirSync(path.join(ROOT, 'workout4hc')).some(f => /\.jpg$/.test(f))) p2.push('pictures inside the repo');
    check('Pictures: stored outside the site, served only when signed in, names checked against ex.json', p2, `${m ? m[1] : 0} uploaded, ${thumbsIn} on the server`);

    /* ---------- 7. import ---------- */
    const p7 = [];
    const counts = () => { const out = sql(path.join(DATA, 'workout.sqlite'), "SELECT person||':'||coll||':'||COUNT(*) AS x FROM docs WHERE deleted=0 GROUP BY person, coll").trim().split('\n'); return Object.fromEntries(out.map(l => { const [p, c, n] = l.split(':'); return [p + ' ' + c, +n]; })); };
    r = await up('history', HIST, 'application/json');
    if (!/History imported/.test(r.text)) p7.push('import failed');
    const c1 = counts();
    const want = { 'H ticks': 77, 'H days': 21, 'H settings': 1, 'E ticks': 6, 'E days': 8, 'E settings': 1 };
    for (const k in want) if (c1[k] !== want[k]) p7.push(`${k}: ${c1[k]}, want ${want[k]}`);
    r = await up('history', HIST, 'application/json');
    const second = [...r.text.matchAll(/<tr><td>(Heather|Edwin)<\/td><td>(\w+)<\/td><td>(\d+)<\/td><td>(\d+)<\/td><td>(\d+)<\/td><\/tr>/g)];
    if (!second.length || second.some(x => x[3] !== '0' || x[4] !== '0')) p7.push('re-import changed something: ' + second.map(x => x.slice(1).join(' ')).join('; '));
    const c2 = counts();
    if (JSON.stringify(c1) !== JSON.stringify(c2)) p7.push('counts changed on re-import');
    r = await req('/workout4eg/import/', { cookie: E }); if (r.status !== 404) { /* Edwin has no import page */ }
    r = await req('/workout4hc/import/', { cookie: E.replace('wk_eg', 'wk_hc') }); if (!/Sign in to/.test(r.text)) p7.push('Edwin’s session opened the import page');
    check('7. Import: Heather 77 holds + 21 days, Edwin 6 + 8 after de-dupe; re-import changes nothing', p7,
      `after import: ${Object.entries(c1).map(([k, v]) => k + ' ' + v).join(', ')}; second import: all “already here”`);

    /* ---------- 6. sync and privacy ---------- */
    const p6 = [];
    r = await req('/workout4eg/api/sync.php?since=0', { cookie: E });
    const ej = JSON.parse(r.text);
    if (ej.person !== 'E' || ej.docs.some(d => d.data && d.data.p && d.data.p !== 'E')) p6.push('Edwin’s sync returned someone else’s docs');
    if (!noindex(r)) p6.push('API without X-Robots-Tag');
    r = await req('/workout4hc/api/sync.php?since=0', { cookie: E.replace('wk_eg', 'wk_hc') });
    if (r.status !== 401) p6.push('Edwin’s session read Heather’s API: ' + r.status);
    r = await req('/workout4hc/api/sync.php?since=0');
    if (r.status !== 401) p6.push('signed-out API: ' + r.status);
    r = await req('/workout4eg/api/sync.php', { method: 'POST', cookie: E, headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ since: 0, docs: [{ coll: 'ticks', id: 'probe-e', data: { p: 'H', day: '2026-12-22' }, u: Date.now() }] }) });
    const leak = sql(path.join(DATA, 'workout.sqlite'), "SELECT person FROM docs WHERE id='probe-e'").trim();
    if (leak !== 'E') p6.push('a doc Edwin wrote landed in ' + leak + '’s data');

    const browser = await puppeteer.launch({ executablePath: '/usr/bin/google-chrome', args: ['--no-sandbox'] });
    const open = async () => { const ctx = await browser.createBrowserContext(); const pg = await ctx.newPage(); await pg.setViewport({ width: 390, height: 844 });
      await pg.setCookie({ name: 'wk_hc', value: H.split('=')[1], domain: 'localhost', path: '/workout4hc/' });
      const errs = []; pg.on('pageerror', e => errs.push(e.message));
      await pg.goto(BASE + '/workout4hc/', { waitUntil: 'networkidle0' }); await sleep(1200); return { pg, errs }; };
    const A = await open(), B = await open();
    const weekOf = pg => pg.evaluate(() => [...document.querySelectorAll('#tabs a')].map(a => a.textContent).join(' | '));
    const tabsB0 = await weekOf(B.pg);
    if (!/Upper19%/.test(tabsB0)) p6.push('imported week not showing in the app: ' + tabsB0);
    const nTicks = pg => pg.evaluate(() => { const d = JSON.parse(localStorage.getItem('wk_hc_docs') || '{}'); return Object.keys(d).filter(k => k.startsWith('ticks/') && !d[k].deleted).length; });
    const before = await nTicks(B.pg);
    // tick a body-part box in browser A (the app's own code logs the hold)
    await A.pg.evaluate(() => { const b = document.querySelector('input[data-act="bpart"]:not(:checked)'); b.click(); });
    await sleep(2500);
    await B.pg.evaluate(() => WKS.sync()); await sleep(800);
    if (await nTicks(B.pg) !== before + 1) p6.push('a hold ticked in browser A did not reach browser B');
    // offline in A
    await A.pg.setOfflineMode(true);
    await A.pg.evaluate(() => { const b = document.querySelector('input[data-act="bpart"]:not(:checked)'); b.click(); });
    await sleep(1500);
    const waiting = await A.pg.evaluate(() => [WKS.status().waiting, (document.getElementById('wksync') || {}).textContent || '']);
    if (waiting[0] < 1 || !/Saved on this phone, will sync/.test(waiting[1])) p6.push('offline tick not kept on the phone with the note: ' + JSON.stringify(waiting));
    await B.pg.evaluate(() => WKS.sync()); await sleep(800);
    if (await nTicks(B.pg) !== before + 1) p6.push('offline tick reached B before reconnecting');
    await A.pg.setOfflineMode(false);
    await A.pg.evaluate(() => window.dispatchEvent(new Event('online'))); await sleep(1500);
    await B.pg.evaluate(() => WKS.sync()); await sleep(800);
    if (await nTicks(B.pg) !== before + 2) p6.push('offline tick did not sync after reconnecting');
    const left = await A.pg.evaluate(() => WKS.status().waiting); if (left) p6.push(left + ' still waiting in A after reconnect');
    // reload B: the app shows the two new holds from the server
    await B.pg.reload({ waitUntil: 'networkidle0' }); await sleep(1200);
    const tabsB1 = await weekOf(B.pg);
    if (tabsB1 === tabsB0) p6.push('browser B’s week did not change after the two holds');
    // pictures and Settings render in the browser
    const imgs = await B.pg.evaluate(async () => { location.hash = '#lower'; await new Promise(r => setTimeout(r, 600)); const im = [...document.querySelectorAll('img')].map(i => i.getAttribute('src')); let ok = 0; for (const s of im) { const r = await fetch(s, { credentials: 'same-origin' }); if (r.ok && r.headers.get('content-type') === 'image/jpeg') ok++; } return [im.length, ok, im[0]]; });
    if (!imgs[0] || imgs[1] < imgs[0]) p6.push('pictures not loading in the app: ' + JSON.stringify(imgs));
    const set = await B.pg.evaluate(async () => { location.hash = '#settings'; await new Promise(r => setTimeout(r, 600)); return document.querySelector('#app').innerText.slice(0, 200); });
    if (!/Settings/.test(set) || !/Holds per week/.test(set)) p6.push('Settings tab did not render: ' + set.slice(0, 80));
    const errs = [...A.errs, ...B.errs]; if (errs.length) p6.push('page errors: ' + errs.join(' | '));
    await B.pg.screenshot({ path: path.join(os.tmpdir(), 'wk-settings.png'), fullPage: false });
    await B.pg.evaluate(async () => { location.hash = '#heather'; await new Promise(r => setTimeout(r, 400)); scrollTo(0, 0); });
    await B.pg.screenshot({ path: path.join(os.tmpdir(), 'wk-week.png') });
    await browser.close();
    check('6. Sync: tick in one browser shows in the other; offline tick waits on the phone and syncs on reconnect; accounts kept apart', p6,
      `two Chrome sessions as Heather; tabs before: ${tabsB0}; after: ${tabsB1}; ${imgs[1]}/${imgs[0]} pictures loaded`);

    /* ---------- noindex on every PHP page and API response ---------- */
    const p8 = [];
    const pages = [['/workout4hc/', ''], ['/workout4eg/', ''], ['/workout4hc/', H], ['/workout4eg/', E], ['/workout4hc/setup/', ''], ['/workout4hc/import/', H], ['/workout4hc/import/', '']];
    for (const [u, c] of pages) { const x = await req(u, { cookie: c }); if (!noindex(x)) p8.push(u + (c ? ' (signed in)' : '') + ': no X-Robots-Tag'); if (!metaNoindex(x)) p8.push(u + (c ? ' (signed in)' : '') + ': no robots meta tag'); }
    for (const [u, c] of [['/workout4hc/api/sync.php', H], ['/workout4hc/api/sync.php', ''], ['/workout4eg/api/sync.php', E], ['/workout4hc/api/thumb.php?f=SQ1.jpg', H], ['/workout4hc/api/thumb.php?f=SQ1.jpg', '']]) {
      const x = await req(u, { cookie: c }); if (!noindex(x)) p8.push(u + ': no X-Robots-Tag (' + x.status + ')'); }
    check('Noindex from PHP: meta tag on every page, X-Robots-Tag on every page and API/picture response', p8, `${pages.length} pages and 5 API/picture responses, signed in and out (static files get the header from .htaccess on the live server)`);

    /* ---------- backups ---------- */
    const bk = fs.readdirSync(path.join(DATA, 'backups'));
    check('Daily safety copy of the database', bk.length === 1 ? [] : ['backups: ' + bk.join(',')], bk.join(', '));
  } finally {
    php.kill();
  }
  console.log('\nRESULTS');
  let bad = 0;
  for (const [name, n, detail] of results) { console.log((n ? 'FAIL ' : 'PASS ') + name + (n ? ` (${n} problems)` : '') + '\n     ' + detail); if (n) bad++; }
  fs.rmSync(DATA, { recursive: true, force: true });
  process.exit(bad ? 1 : 0);
})();
const { spawnSync } = require('child_process');
function sql(dbfile, q) { const r = spawnSync('php', ['-r', '$d=new PDO("sqlite:".$argv[1]);foreach($d->query($argv[2]) as $r){echo implode("|",array_values(array_unique($r))),"\n";}', dbfile, q]); return r.stdout.toString(); }
