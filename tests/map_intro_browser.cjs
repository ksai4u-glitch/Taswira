/* The conflict map's opening: a plain visit plays every month at 4x, then settles on the whole period.
   node tests/map_intro_browser.cjs docs/conflict.html <folder with leaflet.js, leaflet.css, leaflet-heat.js>
   Set CHROMIUM to a browser path if Playwright's own Chromium isn't installed. */
const fs=require('fs'),path=require('path'),assert=require('assert/strict'),{chromium}=require('playwright');
const [,,page,libs]=process.argv;
async function open(browser,hash='',opts={}){
  const ctx=await browser.newContext({viewport:{width:1440,height:900},...opts});
  const p=await ctx.newPage(),errors=[];p.on('pageerror',e=>errors.push(e.message));
  await p.route('**/*',r=>{const u=r.request().url(),n=u.includes('leaflet-heat')?'leaflet-heat.js':u.includes('leaflet.css')?'leaflet.css':u.includes('leaflet.js')?'leaflet.js':null;
    if(u.startsWith('http://taswira.test/'))return r.fulfill({contentType:'text/html',body:fs.readFileSync(page)});
    return n?r.fulfill({contentType:n.endsWith('css')?'text/css':'application/javascript',body:fs.readFileSync(path.join(libs,n))}):r.abort();});
  await p.goto('http://taswira.test/'+hash);await p.waitForFunction(()=>typeof anim!=='undefined');
  return {p,ctx,errors};
}
(async()=>{const browser=await chromium.launch(process.env.CHROMIUM?{executablePath:process.env.CHROMIUM,args:['--no-sandbox']}:{});try{
  // A plain visit plays from the first month at 4x, with the play box showing 4x.
  let {p,ctx,errors}=await open(browser);
  await p.waitForFunction(()=>anim.playing,null,{timeout:5000});
  assert.equal(await p.evaluate(()=>[intro.on,anim.speed].join()),'true,4');
  assert.match(await p.locator('.pb-speed').textContent(),/^4/);
  assert.equal(await p.evaluate(()=>document.body.classList.contains('playing')),true);
  // At the end it holds the last month, then goes back to every year at 1x.
  await p.evaluate(()=>{anim.cursor=anim.to-1;});
  await p.waitForFunction(()=>!anim.on&&!intro.on,null,{timeout:8000});
  assert.equal(await p.evaluate(()=>[year,month,anim.speed].join()),',,1');
  assert.deepEqual(errors,[]);await ctx.close();

  // A click in the panel ends the opening straight away.
  ({p,ctx,errors}=await open(browser));
  await p.waitForFunction(()=>anim.playing,null,{timeout:5000});
  await p.locator('#year-all').click();
  assert.equal(await p.evaluate(()=>[intro.on,anim.on,anim.speed].join()),'false,false,1');
  assert.deepEqual(errors,[]);await ctx.close();

  // Pause in the play box keeps the visitor in a normal play, at 1x.
  ({p,ctx,errors}=await open(browser));
  await p.waitForFunction(()=>anim.playing,null,{timeout:5000});
  await p.locator('.pb-play').click();
  assert.equal(await p.evaluate(()=>[intro.on,anim.on,anim.playing,anim.speed].join()),'false,true,false,1');
  assert.deepEqual(errors,[]);await ctx.close();

  // A shared link opens its own view, and less motion means no opening.
  for(const [hash,opts] of [['#country=Nigeria',{}],['',{reducedMotion:'reduce'}]]){
    ({p,ctx,errors}=await open(browser,hash,opts));
    await p.waitForTimeout(1800);
    assert.equal(await p.evaluate(()=>anim.on),false,`no opening for ${hash||'reduced motion'}`);
    assert.deepEqual(errors,[]);await ctx.close();
  }
  console.log('PASS: conflict map opening plays at 4x, ends on input or at the last month, and skips links and less motion.');
}finally{await browser.close();}})().catch(e=>{console.error(e);process.exitCode=1;});
