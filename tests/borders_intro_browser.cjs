/* The borders map plays by itself when it opens, unless the visitor asks for less motion or acts first.
   node tests/borders_intro_browser.cjs previews/borders.html
   Set CHROMIUM to a browser path if Playwright's own Chromium isn't installed. */
const path=require('path'),assert=require('assert/strict'),{chromium}=require('playwright');
const url='file://'+path.resolve(process.argv[2]);
(async()=>{const browser=await chromium.launch(process.env.CHROMIUM?{executablePath:process.env.CHROMIUM,args:['--no-sandbox']}:{});try{
  const open=async opts=>{const ctx=await browser.newContext({viewport:{width:1440,height:900},...opts});const p=await ctx.newPage(),errors=[];
    p.on('pageerror',e=>errors.push(e.message));await p.goto(url);await p.waitForFunction(()=>window.taswiraBorders);return {p,ctx,errors};};
  // A plain visit starts playing on its own; Pause stops it.
  let {p,ctx,errors}=await open({});
  assert.equal(await p.evaluate(()=>taswiraBorders.state.playing),false);
  await p.waitForFunction(()=>taswiraBorders.state.playing,null,{timeout:4000});
  assert.equal(await p.locator('#play').textContent(),'Pause');
  await p.locator('#play').click();
  assert.equal(await p.evaluate(()=>taswiraBorders.state.playing),false);
  assert.deepEqual(errors,[]);await ctx.close();
  // Less motion: no opening.
  ({p,ctx,errors}=await open({reducedMotion:'reduce'}));
  await p.waitForTimeout(2500);
  assert.equal(await p.evaluate(()=>taswiraBorders.state.playing),false);
  assert.deepEqual(errors,[]);await ctx.close();
  // A visitor who clicks a year first keeps their view.
  ({p,ctx,errors}=await open({}));
  await p.locator('#b1914').click();
  await p.waitForTimeout(2500);
  assert.equal(await p.evaluate(()=>taswiraBorders.state.playing),false);
  assert.match(await p.evaluate(()=>taswiraBorders.state.date),/^1914/);
  assert.deepEqual(errors,[]);await ctx.close();
  console.log('PASS: borders map plays when it opens, and skips less motion and a visitor who acts first.');
}finally{await browser.close();}})().catch(e=>{console.error(e);process.exitCode=1;});
