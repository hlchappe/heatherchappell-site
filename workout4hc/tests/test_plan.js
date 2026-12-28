/* Spec §9 tests 1-5 (plus the week-of-Dec-21 count from test 7 when a history file is given).
     TZ=America/Chicago node workout4hc/tests/test_plan.js [path/to/workout-history.json]
   Runs the built apps' own code. Prints PASS/FAIL per test and exits 1 on any failure. */
'use strict';
const fs = require('fs');
const { load, at } = require('./harness');
const results = [];
const check = (name, problems, detail) => { results.push([name, problems.length, detail]); if (problems.length) console.log('  ' + name + ' problems:\n   ' + problems.slice(0, 12).join('\n   ')); };

const mondays = (from, to) => { const out = []; let d = new Date(from + 'T12:00:00'); const e = new Date(to + 'T12:00:00');
  while (d <= e) { out.push(d.getFullYear() + '-' + String(d.getMonth() + 1).padStart(2, '0') + '-' + String(d.getDate()).padStart(2, '0')); d.setDate(d.getDate() + 7); } return out; };
const WEEKS = mondays('2026-12-14', '2029-03-05');
const COMBOS = [...Array(32)].map((_, i) => ({ trx: !!(i & 1), band: !!(i & 2), db: !!(i & 4), kb: !!(i & 8), bar: !!(i & 16) }));

/* ---------- 1 and 2: rotation, totals, gear, body parts, every week and every switch ---------- */
const runs = [['hc', 'H', false], ['eg', 'E', false], ['eg', 'E', true], ['hc', 'E', false], ['hc', 'E', true]];
const p1 = [], p2 = [];
let n1 = 0;
const seen = {};
for (const [app, me, work] of runs) {
  const { T } = load(app);
  T.setME(me);
  T.ls.set('work_E', work);
  for (const G of COMBOS) {
    T.ls.set('gear_' + me, G); T.memo.clear();
    for (const ws of WEEKS) {
      n1++;
      const tag = `${app}/${me}${work ? '/work' : ''} ${ws} ${JSON.stringify(G)}`;
      const { items } = T.wplan(ws);
      const tot = { U: 0, L: 0, C: 0 };
      for (const it of items) tot[it.g] += it.n;
      const mob = T.flexTotals(ws)[1];
      if (tot.U !== 21 || tot.L !== 25 || tot.C !== 8 || mob !== 28) p1.push(`${tag}: U${tot.U} L${tot.L} C${tot.C} M${mob}`);
      const keys = new Set(), cards = new Set();
      for (const it of items) {
        if (keys.has(it.key)) p1.push(`${tag}: duplicate card key ${it.key}`); keys.add(it.key);
        const k = it.g + '_' + it.ex; if (cards.has(k)) p1.push(`${tag}: duplicate move ${k}`); cards.add(k);
        if (it.ver !== 'work' && !T.avail(it.ex, it.ver, G)) p1.push(`${tag}: ${it.ex}:${it.ver} needs switched-off gear`);
        seen[it.ex] = 1;
        if (/^BB\d/.test(it.ex) && (work || !G.bar || !G.band || ws < '2026-12-28')) p1.push(`${tag}: bar move ${it.ex} where there is no bar`);
      }
      const { plan, mob: m } = T.bpWeek(ws);
      for (const b of T.BP) {
        if (b === 'Hips') continue;
        const v = plan[b] - m[b];
        if (b === 'Calves') { if (v !== 6) p2.push(`${tag}: calves ${v}, want exactly 6`); continue; }
        if (b === 'Back' && v < 10) p2.push(`${tag}: back ${v}, want 10+`);
        if (b === 'Glutes' && v > 15) p2.push(`${tag}: glutes ${v}, want at most 15`);
        if (v < 8 || v > 15) p2.push(`${tag}: ${b} ${v}, want 8-15`);
      }
      const raw = T.plan(ws).items, ht = raw.filter(i => i.slot === 'HB' || i.from === 'HB').reduce((a, i) => a + i.n, 0);
      if (ht !== 3) p2.push(`${tag}: hip thrust slot ${ht} holds, want 3`);
    }
  }
}
check('1. Rotation and totals: U21 / L25 / C8 / Mobility 28, no duplicate cards, no switched-off gear', p1,
  `${WEEKS.length} weeks × 32 gear combos × 5 app views (Heather; Edwin; Edwin At work; Heather’s app in Edwin view, with and without At work) = ${n1} week plans`);

/* ---------- 1c. the band bar (from Dec 28) ---------- */
{
  const p = [], used = {}, sets = [];
  for (const [app, me] of [['hc', 'H'], ['eg', 'E']]) {
    const { T } = load(app); T.setME(me);
    for (const ws of WEEKS) {
      T.ls.set('gear_' + me, { trx: true, band: true, db: true, kb: true }); T.memo.clear();   // saved before the bar existed: counts as on
      const on = T.wplan(ws).items, bar = on.filter(i => i.ver === 'bar');
      if (ws < '2026-12-28' ? bar.length : !bar.length) p.push(`${app} ${ws}: ${bar.length} bar cards`);
      if (ws >= '2026-12-28') sets.push(bar.reduce((a, i) => a + i.n, 0));
      if (bar.some(i => i.ex === 'BB2') && bar.some(i => i.ex === 'BB3')) p.push(`${app} ${ws}: bar row and bar deadlift in the same week`);
      for (const i of bar) { used[i.ex] = (used[i.ex] || 0) + 1; if (!T.FAIL[i.ex] || !T.EXM[i.ex].video || !T.EXM[i.ex].thumb) p.push(`${i.ex}: no tag, video or picture`); }
      T.ls.set('gear_' + me, { trx: true, band: true, db: true, kb: true, bar: false }); T.memo.clear();
      const off = T.wplan(ws), a = T.bpWeek(ws).plan;
      if (off.items.some(i => i.ver === 'bar')) p.push(`${app} ${ws}: bar off but still shown`);
      if (off.items.reduce((s, i) => s + i.n, 0) !== 54) p.push(`${app} ${ws}: not 54 with the bar off`);
      T.ls.set('gear_' + me, null); T.memo.clear();
      const b = T.bpWeek(ws).plan; for (const k of T.BP) if (a[k] !== b[k]) p.push(`${app} ${ws}: ${k} ${b[k]} with the bar, ${a[k]} without`);
      T.ls.set('gear_' + me, { trx: true, band: false, db: true, kb: true, bar: true }); T.memo.clear();
      if (T.gearOn().bar || T.wplan(ws).items.some(i => i.ver === 'bar')) p.push(`${app} ${ws}: bar on without bands`);
    }
  }
  for (const id of ['BB1', 'BB2', 'BB3', 'BB4']) if (!used[id]) p.push(id + ' never comes up');
  check('1c. Band bar: from Dec 28 only, every week has one, same body-part counts with it off, needs bands', p, `weeks per move (both apps): ${JSON.stringify(used)}; bar sets a week ${Math.min(...sets)}-${Math.max(...sets)}`);
}

/* ---------- 1d. the two Bulgarian holds, the raised-foot reverse lunge (from Dec 28) and the door-frame split squat (from Jan 4) ---------- */
{
  const p = [], n = { LU8: 0, HA8: 0, LU9: 0, LU10: 0 }, sets = { LU8: 0, HA8: 0, LU9: 0, LU10: 0 };
  for (const [app, me, work] of runs) {
    const { T } = load(app); T.setME(me); T.ls.set('work_E', work);
    for (const ws of WEEKS) {
      const i = Math.round(T.diffD(ws, '2026-12-28') / 7), want = { LU8: i >= 0 && i % 4 === 2, HA8: i >= 0 && i % 4 === 0, LU9: i >= 0 && i % 4 === 0, LU10: i >= 0 && i % 3 === 1 };
      for (const [db, kb] of [[true, true], [true, false], [false, true], [false, false]]) {
        T.ls.set('gear_' + me, { trx: true, band: true, bar: true, db, kb }); T.memo.clear();
        const items = T.wplan(ws).items;
        if (i >= 0 && items.some(x => x.ex === 'LU4')) p.push(`${app}/${me} ${ws}: the plain reverse lunge is still in the plan`);
        for (const id of ['LU8', 'HA8', 'LU9', 'LU10']) {
          const it = items.find(x => x.ex === id), tag = `${app}/${me}${work ? '/work' : ''} ${ws} db ${db} kb ${kb} ${id}`;
          if (!!it !== want[id]) p.push(`${tag}: ${it ? 'shown' : 'missing'}`);
          if (it && it.ver !== (work ? 'work' : id === 'LU9' ? 'bar' : db || kb ? 'weights' : 'body')) p.push(`${tag}: version ${it.ver}`);
          if (it && db && kb && !work) { n[id]++; sets[id] += it.n; }
        }
      }
      if (want.LU9 && !work) for (const [db, kb] of [[true, false], [false, true], [false, false]]) {
        T.ls.set('gear_' + me, { trx: true, band: true, bar: false, db, kb }); T.memo.clear();
        const it = T.wplan(ws).items.find(x => x.ex === 'LU9');
        if (!it || it.ver !== (db || kb ? 'weights' : 'body')) p.push(`${app}/${me} ${ws} bar off db ${db} kb ${kb}: LU9 ${it ? it.ver : 'missing'}`);
      }
    }
    for (const id of ['LU8', 'HA8', 'LU9', 'LU10']) if (!T.FAIL[id] || !T.EXM[id].video || !T.EXM[id].thumb) p.push(`${id}: no tag, video or picture`);
  }
  check('1d. From Dec 28: raised-foot reverse lunge and half split one week in four, ballerina one week in four, door-frame split squat one week in three from Jan 4, no plain reverse lunge; bar, then weights, then no weight', p, `card weeks ${JSON.stringify(n)}, sets ${JSON.stringify(sets)} (3 app views)`);
}

/* ---------- 1e. the reel's cues are in both apps ---------- */
{
  const p = [];
  for (const app of ['hc', 'eg']) { const X = load(app).T.EXM;
    if (!/facebook\.com\/reel\//.test(X.LU1.video) || !/heels landed/.test(X.LU1.setup) || !/diagonal/.test(X.LU1.hold)) p.push(app + ': LU1 cues missing');
    for (const id of ['LU8', 'HA8']) if ((X[id].watch.match(/soft/g) || []).length !== 1 || !/youtube/.test(X[id].video)) p.push(app + ': ' + id + ' cue or video wrong'); }
  check('1e. The reel\u2019s cues are on LU1, LU8 and HA8 in both apps', p, 'video link on LU1');
}

/* ---------- 1f. the side raise, in Heather's plan only, from Dec 28 ---------- */
{
  const p = [], sets = {};
  for (const [app, me, work] of runs) {
    const { T } = load(app); T.setME(me); T.ls.set('work_E', work);
    for (const ws of WEEKS) for (const [db, band] of [[true, true], [true, false], [false, true]]) {
      T.ls.set('gear_' + me, { trx: true, band, bar: band, db, kb: true }); T.memo.clear();
      const items = T.wplan(ws).items, it = items.find(x => x.ex === 'PU10'), tag = `${app}/${me} ${ws} db ${db} band ${band}`;
      if (me !== 'H' || ws < '2026-12-28') { if (it && db && band) p.push(`${tag}: raise shown`); continue; }
      if (!it) { p.push(`${tag}: no raise`); continue; }
      if (it.ver !== (db ? 'weights' : 'band')) p.push(`${tag}: version ${it.ver}`);
      if (it.n !== 2 && it.n !== 1) p.push(`${tag}: ${it.n} sets`);
      if (!T.raiseOn(ws) || items.some(x => x.ex === 'PL6')) p.push(`${tag}: rotator cuff hold still there`);
      if (db && band) {
        sets[it.n] = (sets[it.n] || 0) + 1;
        if ((it.n === 1) !== items.some(x => x.ex === 'PL2')) p.push(`${tag}: ${it.n} raise sets, reverse fly ${items.some(x => x.ex === 'PL2')}`);
      }
    }
  }
  check('1f. Side raise in Heather\u2019s plan every week from Dec 28 (2 sets, 1 in reverse fly weeks), dumbbell or band; not in Edwin\u2019s or in earlier weeks', p, 'weeks by sets ' + JSON.stringify(sets));
}

/* body-part links: the linked view lists exactly the plan items that count for the part; logging there counts once */
const p2b = [];
{
  const { T } = load('hc');
  for (const ws of WEEKS.slice(0, 12)) for (const b of T.BP) {
    const { items } = T.wplan(ws);
    const want = new Set(items.filter(i => i.slot !== 'MO' && (T.bpOf(i.ex, i.slot) === b || (T.HELP[i.ex] || {})[b])).map(i => i.key));
    const html = T.bpPartView.call(null, b);
  }
  // the view renders for the current week; check it on today's week with real cards
  const ws = T.wkStart(T.today()), { items } = T.wplan(ws);
  for (const b of T.BP) {
    const want = new Set(items.filter(i => i.slot !== 'MO' && (T.bpOf(i.ex, i.slot) === b || (T.HELP[i.ex] || {})[b])).map(i => i.key));
    const html = T.bpPartView(b);
    const got = new Set([...html.matchAll(/data-k="([^"]+)"/g)].map(m => m[1]));
    for (const k of want) if (!got.has(k)) p2b.push(`${b}: missing card ${k}`);
    for (const k of got) if (!want.has(k)) p2b.push(`${b}: extra card ${k}`);
    const it = items.find(i => want.has(i.key));
    if (!it) continue;
    const before = T.bpWeek(ws).done[b], tab = T.itemTicks(it, ws).length;
    const t = { id: 'test-' + b, p: T.ME, slot: it.slot, ex: it.ex, ver: it.ver, day: T.today(), t: Date.now(), secs: 45 };
    T.S.ticks.set(t.id, t); T.memo.clear();
    const credit = (T.bpOf(it.ex, it.slot) === b ? 1 : 0) + ((T.HELP[it.ex] || {})[b] || 0);
    if (T.itemTicks(it, ws).length !== tab + 1) p2b.push(`${b}: hold logged in the linked view doesn't show once on its own tab`);
    if (T.bpWeek(ws).done[b] - before !== credit) p2b.push(`${b}: hold counted ${T.bpWeek(ws).done[b] - before} times in the boxes, want ${credit}`);
    T.S.ticks.delete(t.id); T.memo.clear();
  }
}
check('2. Body parts 8-15 (back 10+, glutes ≤15, calves exactly 6) and the hip thrust slot at 3 a week, in every combo', p2, 'same week plans as test 1');
check('2b. Body-part links list exactly that part’s moves; a hold logged there counts once', p2b, 'all 11 body parts, this week’s cards');

/* ---------- 1b. the website build gives exactly the same plan as the original Claude-hosted apps ---------- */
{
  const p = [];
  let n = 0;
  for (const [app, me, work] of runs) {
    const A = load(app).T, B = load(app, { orig: true }).T;
    for (const T of [A, B]) { T.setME(me); T.ls.set('work_E', work); }
    for (const G of COMBOS) {
      for (const T of [A, B]) { T.ls.set('gear_' + me, G); T.memo.clear(); }
      for (const ws of WEEKS) {
        n++;
        const f = T => JSON.stringify(T.wplan(ws).items.map(i => [i.key, i.g, i.slot, i.ex, i.ver, i.n]));
        if (f(A) !== f(B)) p.push(`${app}/${me}${work ? '/work' : ''} ${ws} ${JSON.stringify(G)}: plan differs from the original`);
        if (JSON.stringify(A.bpWeek(ws).plan) !== JSON.stringify(B.bpWeek(ws).plan)) p.push(`${app} ${ws}: body-part counts differ`);
      }
    }
  }
  check('1b. Website copy gives the identical plan to the original apps (no Settings changes)', p, `${n} week plans compared card by card`);
}

/* ---------- Settings hooks: holds per slot, a move off, a swap ---------- */
{
  const p = [];
  const { T } = load('hc', { now: at(2026, 12, 29) });   // a week with the side raise in it
  const ws = '2027-01-04';
  T.pfApply({ fix: { PA: 5 } });
  let s = { U: 0 }; for (const it of T.wplan(ws).items) if (it.g === 'U') s.U += it.n;
  if (s.U !== 20) p.push('PA 6 -> 5 should make Upper 20, got ' + s.U);
  const w = T.fixWarn(T.fixStats({ ...T.FIX, PA: 2 }).parts, []);
  if (!w.some(x => x[0] === 'Chest')) p.push('lowering push A to 2 should warn about chest');
  if (T.fixWarn(T.fixStats({ ...T.FIX }).parts, []).length) p.push('the standard plan should not warn');
  T.pfApply({ off: ['SQ7'] });
  if (T.wplan(ws).items.some(i => i.ex === 'SQ7')) p.push('SQ7 turned off but still in the plan');
  let tot = 0; for (const it of T.wplan(ws).items) tot += it.n; if (tot !== 54) p.push('with a move off the week should still be 54, got ' + tot);
  T.pfApply({ swap: { SQ7: 'SQ1' } });
  if (!T.wplan(ws).items.some(i => i.ex === 'SQ1') || T.wplan(ws).items.some(i => i.ex === 'SQ7')) p.push('swap SQ7 -> SQ1 not applied');
  T.pfApply({ video: { SQ1: 'https://example.com/v' } });
  if (T.EXM.SQ1.video !== 'https://example.com/v') p.push('video link not applied');
  T.pfApply({});
  if (T.EXM.SQ1.video === 'https://example.com/v') p.push('video link not restored');
  const html = T.settingsView();
  if (!/Holds per week/.test(html) || !/Download backup/.test(html)) p.push('settings screen incomplete');
  check('Settings: holds per slot, warning, move off, swap, video link', p, 'pushes 6 → 5, push 2 (warns chest), SQ7 off, SQ7 → SQ1, a new link');
}

/* ---------- 3. week rollover at 4 AM local, Monday start ---------- */
{
  const p = [];
  const { T, setNow } = load('hc');
  setNow(at(2027, 1, 4, 1, 0));            // Monday 1:00 AM
  if (T.today() !== '2027-01-03') p.push('1 AM Monday: today() = ' + T.today() + ', want Sunday 2027-01-03');
  if (T.wkStart(T.today()) !== '2026-12-28') p.push('1 AM Monday: week = ' + T.wkStart(T.today()) + ', want 2026-12-28');
  const t = { id: 'r1', p: 'H', slot: 'SQ', ex: 'SQ7', ver: 'weights', day: T.today(), t: Date.now(), secs: 40 };
  T.S.ticks.set(t.id, t);
  if (!T.weekTicks('2026-12-28').some(x => x.id === 'r1')) p.push('hold logged at 1 AM Monday is not in Sunday’s week');
  if (T.weekTicks('2027-01-04').some(x => x.id === 'r1')) p.push('hold logged at 1 AM Monday leaked into the new week');
  setNow(at(2027, 1, 4, 3, 59)); if (T.today() !== '2027-01-03') p.push('3:59 AM Monday should still be Sunday');
  setNow(at(2027, 1, 4, 4, 0)); if (T.wkStart(T.today()) !== '2027-01-04') p.push('4:00 AM Monday should start the new week, got ' + T.wkStart(T.today()));
  setNow(at(2027, 3, 15, 2, 30));          // first Monday after the spring clock change
  if (T.today() !== '2027-03-14') p.push('DST Monday 2:30 AM: ' + T.today());
  check('3. Week rollover at 4 AM local, Monday start', p, '1 AM, 3:59 AM and 4 AM Monday, plus the March clock change');
}

/* ---------- 4. puzzle ---------- */
{
  const p = [];
  const { T, setNow } = load('hc');
  if (T.PICS.length !== 104) p.push('puzzle has ' + T.PICS.length + ' pictures, want 104');
  for (const ws of WEEKS) {
    const want = Math.round((new Date(ws + 'T12:00:00') - new Date('2026-12-14T12:00:00')) / 6048e5) % 104;
    if (T.pzIdx(ws) !== want) p.push(ws + ': picture ' + T.pzIdx(ws) + ', want ' + want);
  }
  if (T.pzIdx('2028-12-11') !== 0) p.push('2028-12-11 should start the pictures over (got ' + T.pzIdx('2028-12-11') + ')');
  if (T.pzIdx('2028-12-04') !== 103) p.push('2028-12-04 should be the last picture');
  let sundays = 0;
  for (const ws of WEEKS) { const sun = new Date(ws + 'T12:00:00'); sun.setDate(sun.getDate() + 6); setNow(sun.getTime());
    const [o, n] = T.puzzleOpen(ws); sundays++; if (o !== n) p.push(ws + ' Sunday: ' + o + '/' + n + ' open, want whole'); }
  setNow(at(2026, 12, 13, 12)); if (T.pzInfo(T.wkStart(T.today())).label !== 'U R A BUTTHOLE') p.push('Dec 13 label: ' + T.pzInfo(T.wkStart(T.today())).label);
  check('4. Puzzle: picture = weeks since Dec 14 mod 104, whole on Sundays, Dec 13 = U R A BUTTHOLE', p, `${WEEKS.length} weeks, ${sundays} Sundays`);
}

/* ---------- 5. banter ---------- */
{
  const p = [], named = [];
  const { T } = load('hc');
  const B = T.BANTER, md = (x, n) => ((x % n) + n) % n;
  if (B.n.length !== 110) p.push('new bits: ' + B.n.length + ', want 110');
  const DAYS = ['Sunday', 'Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday'];
  const txt = bit => (bit || []).map(l => l[1]).join(' ');
  let firstRepeat = null, days = 0;
  const firstSeen = new Map();
  for (let d = new Date('2026-12-21T12:00:00'); d <= new Date('2029-03-11T12:00:00'); d.setDate(d.getDate() + 1)) {
    const k = d.getFullYear() + '-' + String(d.getMonth() + 1).padStart(2, '0') + '-' + String(d.getDate()).padStart(2, '0');
    const dw = (d.getDay() + 6) % 7, ws = T.wkStart(k), wk = Math.floor(T.diffD(ws, '2026-12-21') / 7);
    const bit = T.banterFor(k); days++;
    const sp = B.s.find(x => x[0] === dw && x[1] === md(wk, 35));
    if (sp) { if (bit !== sp[2]) p.push(k + ': placed original missing'); }
    else if (dw <= 3) { if (bit !== B.n[md(wk, 110)]) p.push(k + ': Mon-Thu bit is not new bit #' + md(wk, 110));
      const id = md(wk, 110); if (!firstSeen.has(id)) firstSeen.set(id, k); else if (!firstRepeat && dw === 0) firstRepeat = k; }
    else if (!B.o.includes(bit)) p.push(k + ': Fri-Sun bit is not one of the originals');
    const t = txt(bit), today = DAYS[d.getDay()];
    /* a bit names the day wrongly if a line greets or claims the current day: "Monday, Edwin." "Happy Friday" "It's Tuesday" "Today is…" */
    for (const l of (bit || []).map(x => x[1])) for (const nm of DAYS) if (nm !== today && new RegExp('^(' + nm + '[,!]|' + nm + ' again|(happy|it\'s|it is|today is|today\'s)\\s+' + nm + ')', 'i').test(l.trim())) named.push(k + ' (' + today + '): ' + l);
  }
  if (firstRepeat !== '2029-01-29') p.push('first repeat of a Mon-Thu bit: ' + firstRepeat + ', want 2029-01-29');
  const uniqNamed = [...new Set(named.map(x => x.replace(/^\S+ /, '')))];
  for (const x of uniqNamed) p.push('day mismatch ' + x);
  check('5. Banter: new bit Mon-Thu (weeks since Dec 21 mod 110), originals Fri-Sun, 4 placed originals, no wrong day names', p,
    `${days} days through 2029-03-11; first repeat ${firstRepeat}; ${B.s.length} placed originals`);
}

/* ---------- 7 (part). week of Dec 21 from the real history ---------- */
const hist = process.argv[2];
if (hist && fs.existsSync(hist)) {
  const p = [];
  const j = JSON.parse(fs.readFileSync(hist, 'utf8'));
  const { T, setNow } = load('hc');
  setNow(at(2026, 12, 23, 12));
  for (const d of j.apps.heather.ticks) if (d.data.p === 'H') T.S.ticks.set(d.id, { ...d.data, id: d.id });
  for (const d of j.apps.heather.days) if (d.data.p === 'H') T.S.days.set(d.id, d.data);
  T.memo.clear();
  const P = T.progress('2026-12-21');
  const ht = T.wplan('2026-12-21').items.filter(i => i.slot === 'HB');
  const htDone = ht.reduce((a, i) => a + Math.min(T.itemTicks(i, '2026-12-21').length, i.n), 0);
  const sw = T.wplan('2026-12-21').items.filter(i => i.slot === 'SW').reduce((a, i) => a + Math.min(T.itemTicks(i, '2026-12-21').length, i.n), 0);
  if (P.U[0] !== 4) p.push('Heather Upper this week: ' + P.U[0] + ', want 4');
  if (P.L[0] !== 3) p.push('Heather Lower this week: ' + P.L[0] + ', want 3');
  check('7b. Week of Dec 21 from the history: Heather Upper 4, Lower 3', p, `Upper ${P.U[0]}/${P.U[1]}, Lower ${P.L[0]}/${P.L[1]} (hip thrust card ${htDone} of ${ht.reduce((a, i) => a + i.n, 0)}, swing days ${sw})`);
}

console.log('\nRESULTS');
let bad = 0;
for (const [name, n, detail] of results) { console.log((n ? 'FAIL ' : 'PASS ') + name + (n ? ` (${n} problems)` : '') + '\n     ' + detail); if (n) bad++; }
process.exit(bad ? 1 : 0);
