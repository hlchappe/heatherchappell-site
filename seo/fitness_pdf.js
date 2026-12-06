// Makes the two /fitness handout PDFs. Serve the site at localhost:8766 (python3 -m http.server 8766), then: node seo/fitness_pdf.js
const p=require('puppeteer');
(async()=>{const b=await p.launch({executablePath:'/usr/bin/google-chrome',args:['--no-sandbox']});
for(const [u,n] of [['protein-score','h1'],['three-tiny-workouts','h2']]){const pg=await b.newPage();await pg.setViewport({width:900,height:1100});
await pg.goto('http://localhost:8766/fitness/'+u+'/',{waitUntil:'networkidle0'});await pg.evaluate(()=>document.fonts.ready);
const o=await pg.evaluate(()=>{const s=document.querySelector('.sheet');return [s.scrollHeight,s.clientHeight]});console.log(n,o);
await pg.screenshot({path:'/tmp/fit/'+n+'.png',fullPage:true});
await pg.emulateMediaType('print');
await pg.pdf({path:'fitness/'+(n=='h1'?'protein-score':'three-tiny-workouts')+'.pdf',format:'letter',printBackground:true,preferCSSPageSize:true,margin:{top:0,bottom:0,left:0,right:0}});}
await b.close();})();
