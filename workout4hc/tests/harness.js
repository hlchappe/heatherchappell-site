/* Loads a built app (_app.html) in Node with a fake page, a fake clock and no network, and hands back the app's
   own functions so the tests check the exact code the phones run. No workout data lives in this folder. */
'use strict';
const fs = require('fs'), path = require('path'), vm = require('vm');

function load(app, opts = {}) {
  const file = opts.orig ? path.join(__dirname, '..', '_src', app === 'hc' ? 'heather-app.html' : 'edwin-app.html') : path.join(__dirname, '..', '..', 'workout4' + app, '_app.html');
  const html = fs.readFileSync(file, 'utf8');
  const exJson = fs.readFileSync(path.join(__dirname, '..', 'data', 'ex.json'), 'utf8');
  const start = html.indexOf('<script>\n{');
  const end = html.lastIndexOf('</script>');
  let code = html.slice(start + 8, end);
  const close = code.lastIndexOf('}');
  code = code.slice(0, close) +
    `;globalThis.__T={plan,gplan,wplan,bpWeek,bpPartView,flexTotals,info,wkStart,addD,diffD,today,banterFor,pzIdx,pzInfo,puzzleOpen,isSun,BANTER,PICS,FIX,BP,EXM,memo,ls,GEARS,isWork,FLEX,fdays,S,HELP,bpOf,itemTicks,weekTicks,progress,avail,gearOn,GONE,FAIL,applyHow:typeof applyHow!=='undefined'?applyHow:null,TAG2BP,MOBP,SLOTG,settingsView:typeof settingsView!=='undefined'?settingsView:null,fixStats:typeof fixStats!=='undefined'?fixStats:null,fixWarn:typeof fixWarn!=='undefined'?fixWarn:null,pfApply:typeof pfApply!=='undefined'?pfApply:()=>{},get PF(){return typeof PF!=='undefined'?PF:null},setME(v){ME=v;memo.clear()},get ME(){return ME}};\n` +
    code.slice(close);

  let now = opts.now || Date.UTC(2026, 11, 23, 18);
  const RealDate = Date;
  class FakeDate extends RealDate {
    constructor(...a) { if (a.length) super(...a); else super(now); }
    static now() { return now; }
  }
  const store = new Map();
  const el = () => ({ innerHTML: '', textContent: '', style: { setProperty() {} }, classList: { toggle() {}, add() {}, remove() {}, contains() { return false; } },
    setAttribute() {}, appendChild() {}, querySelector() { return null; }, querySelectorAll() { return []; }, addEventListener() {}, dataset: {} });
  const doc = { querySelector: () => el(), querySelectorAll: () => [], addEventListener() {}, createElement: el, activeElement: null, hidden: false, body: el(), readyState: 'complete' };
  const ctx = {
    console, Math, JSON, Object, Array, Set, Map, String, Number, Boolean, RegExp, Promise, Error, parseInt, parseFloat, isNaN, encodeURIComponent, decodeURIComponent, Intl,
    Date: FakeDate, document: doc, localStorage: { getItem: k => store.has(k) ? store.get(k) : null, setItem: (k, v) => store.set(k, String(v)), removeItem: k => store.delete(k) },
    navigator: { userAgent: 'node', onLine: true }, location: { hash: '', host: 'test', pathname: '/' }, crypto: globalThis.crypto,
    setTimeout: () => 0, clearTimeout() {}, setInterval: () => 0, clearInterval() {}, scrollTo() {}, scrollY: 0, addEventListener() {},
    fetch: async () => ({ json: async () => JSON.parse(exJson) }), WK_CONF: { app, person: app === 'hc' ? 'H' : 'E', api: '/' },
  };
  ctx.window = ctx; ctx.self = ctx; ctx.globalThis = ctx;
  vm.createContext(ctx);
  vm.runInContext(code, ctx, { filename: 'workout4' + app + '/_app.html' });
  const T = ctx.__T;
  for (const e of JSON.parse(exJson)) T.EXM[e.id] = e;   // the boot fetch is async; fill the list now
  T.pfApply({});
  return { T, ctx, setNow(ms) { now = ms; T.memo.clear(); }, store };
}

/* local time helper: Date for a Chicago wall-clock time (tests run with TZ=America/Chicago) */
const at = (y, m, d, h = 12, mi = 0) => new Date(y, m - 1, d, h, mi).getTime();
module.exports = { load, at };
