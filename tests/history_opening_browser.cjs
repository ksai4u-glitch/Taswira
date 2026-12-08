/* The history map starts playing by itself on a plain visit, and only then.
   node tests/history_opening_browser.cjs <built HTML> <local dependency directory>
   Set CHROMIUM to a browser path if Playwright's own Chromium isn't installed. */
const fs=require('fs'),path=require('path'),assert=require('assert/strict'),{chromium}=require('playwright');
const [html,deps]=process.argv.slice(2);
(async()=>{const browser=await chromium.launch(process.env.CHROMIUM?{executablePath:process.env.CHROMIUM,args:['--no-sandbox']}:{});try{
  const open=async(hash,opts={})=>{const ctx=await browser.newContext({viewport:{width:1440,height:900},...opts});const p=await ctx.newPage(),errors=[];
    p.on('pageerror',e=>errors.push(e.message));
    await p.route('**/*',r=>{const u=r.request().url();
      if(u.startsWith('https://taswira.test/'))return r.fulfill({contentType:'text/html',body:fs.readFileSync(html)});
      const n=u.includes('leaflet.css')?'leaflet.css':u.includes('leaflet.js')?'leaflet.js':u.includes('d3-array')?'d3-array.js':u.includes('d3-geo')?'d3-geo.js':null;
      return n?r.fulfill({contentType:n.endsWith('.css')?'text/css':'application/javascript',body:fs.readFileSync(path.join(deps,n))}):r.abort();});
    await p.addInitScript(()=>{try{localStorage.clear();}catch{}});
    await p.goto('https://taswira.test/history.html'+hash);await p.waitForFunction(()=>window.taswira&&state.drawn!==null);return {p,ctx,errors};};
  let {p,ctx,errors}=await open('');
  await p.waitForFunction(()=>state.playing,null,{timeout:6000});
  assert.equal(await p.locator('#play').textContent(),'Pause');
  await p.locator('#play').click();
  assert.equal(await p.evaluate(()=>state.playing),false);
  assert.deepEqual(errors,[]);await ctx.close();
  for(const [hash,opts,why] of [['#chapter=nok&scene='+'x',{},'a link'],['',{reducedMotion:'reduce'},'less motion']]){
    ({p,ctx,errors}=await open(hash,opts));
    await p.waitForTimeout(3000);
    assert.equal(await p.evaluate(()=>state.playing),false,`no opening for ${why}`);
    assert.deepEqual(errors,[]);await ctx.close();
  }
  // A page driven by a script keeps the state it is given.
  ({p,ctx,errors}=await open(''));
  await p.evaluate(()=>window.taswira.info(0,0));
  await p.waitForTimeout(3000);
  assert.equal(await p.evaluate(()=>state.playing),false);
  await ctx.close();
  console.log('PASS: history map plays on a plain visit; links, less motion and scripted pages keep still.');
}finally{await browser.close();}})().catch(e=>{console.error(e);process.exitCode=1;});
