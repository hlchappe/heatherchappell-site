/* ---------- settings (website version, Dec 2026) ----------
   Heather's changes live in one synced document, prefs/main, so they follow the person to any phone:
   fix: holds a week per slot (overrides FIX), off: moves turned off, swap: {move: replacement},
   video: {move: link}, ack: body parts she kept below the warning on purpose, ls: equipment switches and At work.
   The plan code reads these before gplan, so rotation, equipment switches and At work keep working the same way. */
const PF0={fix:{},off:[],swap:{},video:{},ack:[],ls:{}};
let PF={...PF0},pfApplying=false,fixDraft=null,setMv='',setMsg='';
const GONE0=new Set(GONE),VID0={};
function pfApply(d){PF={...PF0,...(d||{})};
  GONE.clear();for(const x of GONE0)GONE.add(x);for(const x of PF.off||[])GONE.add(x);
  for(const id in EXM){if(!(id in VID0))VID0[id]=EXM[id].video||'';const v=(PF.video||{})[id];EXM[id].video=v||VID0[id]}
  pfApplying=true;try{for(const [k,v] of Object.entries(PF.ls||{}))if(JSON.stringify(ls.get(k,null))!==JSON.stringify(v))ls.set(k,v)}finally{pfApplying=false}
  memo.clear()}
function pfSave(patch){PF={...PF,...patch};if(db)db.doc('prefs/main').set(JSON.parse(JSON.stringify(PF)));pfApply(PF);render()}
function prefLS(k,v){if(pfApplying||!/^(gear_|work_)/.test(k))return;PF={...PF,ls:{...(PF.ls||{}),[k]:v}};if(db)db.doc('prefs/main').set(JSON.parse(JSON.stringify(PF)))}
function swp(s){const [ex,...r]=s.split(':');const to=(PF.swap||{})[ex];return to&&EXM[to]&&!GONE.has(to)?[to,...r].join(':'):s}
const fixNow=()=>({...FIX,...(PF.fix||{})});
function slotName(s,ws){const d=STD.find(x=>x.s===s);if(!d)return s;const ex=swp(rot((d.l2||d.l),ws)).split(':')[0];return (EXM[ex]&&EXM[ex].name)||s}
function fixStats(draft){const ws=wkStart(today()),keep=PF.fix;PF={...PF,fix:draft};memo.clear();
  let tot={U:0,L:0,C:0},parts={};try{for(const it of wplan(ws).items)tot[it.g]+=it.n;const {plan,mob}=bpWeek(ws);for(const b of BP)parts[b]=Math.round((plan[b]-mob[b])*10)/10}
  finally{PF={...PF,fix:keep};memo.clear()}return {tot,parts}}
function fixWarn(parts,ack){const w=[];for(const b of BP){if(b==='Hips')continue;const v=parts[b]||0;if((ack||[]).includes(b))continue;
  if(b==='Calves'){if(v<6)w.push([b,v,6]);continue}if(b==='Back'&&v<10){w.push([b,v,10]);continue}if(v<8)w.push([b,v,8])}return w}
function fixSum(){if(!fixDraft)return '';const {tot,parts}=fixStats(fixDraft),w=fixWarn(parts,PF.ack);
  const pc=BP.filter(b=>parts[b]>0||b!=='Hips').map(b=>`<span class="spart${w.some(x=>x[0]===b)?' low':''}">${esc(b)} ${parts[b]||0}</span>`).join('');
  return `<p class="stot"><b>Upper ${tot.U}</b> · <b>Lower ${tot.L}</b> · <b>Core ${tot.C}</b> · ${tot.U+tot.L+tot.C} a week</p><div class="sparts">${pc}</div>`+
   (w.length?`<div class="swarn" role="alert">${w.map(([b,v,m])=>`${esc(b)} would get ${v} holds a week, under ${m}.`).join(' ')}<label class="sack"><input type="checkbox" id="fixack"> Keep it anyway (I won’t warn about ${w.map(x=>esc(x[0].toLowerCase())).join(', ')} again)</label></div>`:'')}
function moveOpts(sel,blank){return (blank?`<option value="">${blank}</option>`:'')+Object.values(EXM).filter(e=>!GONE0.has(e.id)).sort((a,b)=>a.name.localeCompare(b.name)).map(e=>`<option value="${esc(e.id)}"${e.id===sel?' selected':''}>${esc(e.name)} (${esc(e.id)})${(PF.off||[]).includes(e.id)?' · off':''}</option>`).join('')}
function settingsView(){const ws=wkStart(today());if(!fixDraft)fixDraft=fixNow();
  const slots=Object.keys(FIX).filter(s=>STD.some(d=>d.s===s));
  const rows=['U','L','C'].map(g=>`<h3 class="sg">${GRP[g].n}</h3>`+slots.filter(s=>SLOTG[s]===g).map(s=>`<label class="srow"><span>${esc(slotName(s,ws))}<small>${s}${(PF.fix||{})[s]!=null&&PF.fix[s]!==FIX[s]?' · standard '+FIX[s]:''}</small></span><input type="number" inputmode="numeric" min="0" max="12" data-fix="${s}" value="${fixDraft[s]??0}" aria-label="Holds a week, ${esc(slotName(s,ws))}"></label>`).join('')).join('');
  const m=setMv&&EXM[setMv],off=m&&(PF.off||[]).includes(setMv),sw=m&&(PF.swap||{})[setMv];
  const mbox=m?`<div class="smove"><p><b>${esc(m.name)}</b>${off?' <span class="spart low">off</span>':''}${sw&&EXM[sw]?` <span class="spart">swapped for ${esc(EXM[sw].name)}</span>`:''}</p>
    <button type="button" class="sbtn" data-act="mvoff">${off?'Turn it back on':'Turn it off'}</button>
    <label class="slab">Swap it for<select id="mvsw">${moveOpts(sw||'','Keep this move')}</select></label><button type="button" class="sbtn" data-act="mvswap">Save swap</button>
    <label class="slab">Video link<input type="url" id="mvvid" value="${esc((PF.video||{})[setMv]||VID0[setMv]||'')}" placeholder="https://"></label><button type="button" class="sbtn" data-act="mvvid">Save link</button>${(PF.video||{})[setMv]?'<button type="button" class="sbtn ghost" data-act="mvvid0">Use the original link</button>':''}</div>`:'';
  const ch=[...(PF.off||[]).map(x=>[x,'Turned off']),...Object.entries(PF.swap||{}).map(([a,b])=>[a,'Swapped for '+((EXM[b]||{}).name||b)]),...Object.keys(PF.video||{}).map(x=>[x,'New video link'])];
  const st=window.WKS?WKS.status():{waiting:0};
  return `<div class="wkset"><h1>Settings</h1>${setMsg?`<p class="sok" role="status">${esc(setMsg)}</p>`:''}
   <section><h2>Holds per week</h2><p class="sub">Each slot’s holds a week. The moves keep rotating; totals and body-part counts update as you type.</p>${rows}
    <div id="fixsum">${fixSum()}</div><div class="sbar"><button type="button" class="sbtn main" data-act="fixsave">Save holds</button><button type="button" class="sbtn ghost" data-act="fixreset">Back to the standard plan</button></div></section>
   <section><h2>Moves</h2><p class="sub">Turn a move off, swap it for another from the exercise bank, or change its video link. A move that’s off is replaced the same way as when its equipment is switched off.</p>
    <label class="slab">Move<select id="mvsel">${moveOpts(setMv,'Pick a move')}</select></label>${mbox}
    ${ch.length?`<h3 class="sg">Your changes</h3>${ch.map(([x,t])=>`<p class="schg"><span>${esc((EXM[x]||{}).name||x)}: ${esc(t)}</span><button type="button" class="sbtn ghost" data-act="mvpick" data-id="${esc(x)}">Edit</button></p>`).join('')}`:''}</section>
   <section><h2>Backup</h2><p class="sub">Download everything you’ve logged as a file, or restore from one. Restoring adds what’s missing and never deletes anything.</p>
    <div class="sbar"><button type="button" class="sbtn" data-act="bkdl">Download backup</button><label class="sbtn">Restore from a file<input type="file" id="bkfile" accept=".json,application/json" hidden></label></div></section>
   <section><h2>This phone</h2><p class="sub">${st.waiting?`${st.waiting} saved on this phone, waiting to sync.`:'Everything is synced.'}</p>
    ${ME==='H'&&WK_CONF.person==='H'?'<p><a href="/workout4hc/import/">Import history and pictures</a></p>':''}
    <form method="post" action="api/signout.php"><button type="submit" class="sbtn ghost">Sign out on this phone</button></form></section></div>`}
document.addEventListener('input',ev=>{const el=ev.target;if(!el.dataset||!el.dataset.fix||!fixDraft)return;const n=parseInt(el.value,10);fixDraft[el.dataset.fix]=isNaN(n)?0:Math.max(0,Math.min(12,n));const s=$('#fixsum');if(s)s.innerHTML=fixSum()});
document.addEventListener('change',ev=>{const el=ev.target;
  if(el.id==='mvsel'){setMv=el.value;setMsg='';render()}
  else if(el.id==='bkfile'&&el.files&&el.files[0]){const f=el.files[0];f.text().then(t=>{try{const n=WKS.restore(JSON.parse(t));setMsg=n?`Restored ${n} entries from the backup.`:'Nothing new in that backup.'}catch(e){setMsg='That file isn’t a backup from this app.'}render()})}});
document.addEventListener('click',ev=>{const el=ev.target.closest('[data-act]');if(!el)return;const a=el.dataset.act;
  if(a==='fixsave'){const {parts}=fixStats(fixDraft),w=fixWarn(parts,PF.ack),ack=$('#fixack');
    if(w.length&&!(ack&&ack.checked)){setMsg='Not saved yet: tick “Keep it anyway” or raise the low body parts.';render();return}
    const fix={};for(const s in fixDraft)if(fixDraft[s]!==FIX[s])fix[s]=fixDraft[s];pfSave({fix,ack:[...new Set([...(PF.ack||[]),...(ack&&ack.checked?w.map(x=>x[0]):[])])]});fixDraft=fixNow();setMsg='Holds saved. The new totals start this week.';render()}
  else if(a==='fixreset'){fixDraft={...FIX};setMsg='Standard plan restored in the boxes. Tap Save holds to keep it.';render()}
  else if(a==='mvoff'&&setMv){const o=new Set(PF.off||[]);o.has(setMv)?o.delete(setMv):o.add(setMv);pfSave({off:[...o]});setMsg=o.has(setMv)?'Move turned off.':'Move turned back on.';render()}
  else if(a==='mvswap'&&setMv){const v=($('#mvsw')||{}).value||'',s={...(PF.swap||{})};if(v&&v!==setMv)s[setMv]=v;else delete s[setMv];pfSave({swap:s});setMsg=v?'Swap saved.':'Swap removed.';render()}
  else if(a==='mvvid'&&setMv){const v=(($('#mvvid')||{}).value||'').trim(),o={...(PF.video||{})};if(v&&!/^https:\/\//.test(v)){setMsg='Video links need to start with https://';render();return}if(v&&v!==VID0[setMv])o[setMv]=v;else delete o[setMv];pfSave({video:o});setMsg='Video link saved.';render()}
  else if(a==='mvvid0'&&setMv){const o={...(PF.video||{})};delete o[setMv];pfSave({video:o});setMsg='Original video link back.';render()}
  else if(a==='mvpick'){setMv=el.dataset.id;setMsg='';render()}
  else if(a==='bkdl'){const b=new Blob([JSON.stringify(WKS.backup(),null,1)],{type:'application/json'}),u=URL.createObjectURL(b),l=document.createElement('a');
    l.href=u;l.download=`workout-backup-${WK_CONF.person==='E'?'edwin':'heather'}-${today()}.json`;document.body.appendChild(l);l.click();setTimeout(()=>{URL.revokeObjectURL(u);l.remove()},1000)}});
addEventListener('hashchange',()=>{if(parseHash()!=='settings'){fixDraft=null;setMsg=''}});
