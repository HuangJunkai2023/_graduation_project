// UI-only smoke run. Temp inputs live in an isolated browser context and are never exported as study records.
const {chromium}=require("playwright"), fs=require("node:fs"),path=require("path"),assert=require("node:assert/strict");
const {pathToFileURL}=require('url');
(async()=>{
 const home=path.resolve(__dirname,'../../../project/qa_system/runtime/midterm-review');
 const browser=await chromium.launch({headless:true,executablePath:process.env.CHROME_BIN||"C:/Program Files/Google/Chrome/Application/chrome.exe"});
 try{
 const ctx=await browser.newContext({viewport:{width:1350,height:880}});
 const pg=await ctx.newPage(),errors=[],network=[];
 pg.on('pageerror',e=>errors.push(e.message));pg.on('request',r=>{if(/^http/.test(r.url()))network.push(r.url())});
 const view=pathToFileURL(path.join(home,'20题原文复核.html')).href;
 await pg.goto(view);
 assert.equal(await pg.locator('#list button').count(),20);
 assert.equal(await pg.innerText('#state'),'已评 0 / 20');
 const seen=new Set();
 for(let i=0;i<20;i++){
   await pg.locator('#list button').nth(i).click();
   if(await pg.isDisabled('#ref'))continue;
   const opts=await pg.locator('#ref option').allTextContents();
   for(let j=0;j<opts.length;j++){
     await pg.selectOption('#ref',{index:j});
     let key=await pg.locator('#page').evaluate(async el=>{await el.decode();return [el.naturalWidth,el.naturalHeight,el.src.slice(-450)]});
     assert(key[0]>=1438);seen.add(key.join('|'))
   }
 }
 assert.equal(seen.size,18);
 await pg.locator('#list button').first().click();
 await pg.fill('#name','UI TEST ONLY');await pg.selectOption('#role','student');
 await pg.selectOption('#verdict','unclear');await pg.selectOption('#support','unclear');await pg.fill('#note','SYNTHETIC UI TEST');
 assert.equal(await pg.innerText('#state'),'已评 1 / 20');
 await pg.reload();assert.equal(await pg.innerText('#state'),'已评 1 / 20');
 const [d]=await Promise.all([pg.waitForEvent('download'),pg.click('#save')]);
 const sample=fs.readFileSync(await d.path());assert.equal(Object.keys(JSON.parse(sample).items).length,1);
 await pg.evaluate(()=>localStorage.clear());await pg.reload();
 await pg.setInputFiles('#file',{name:'ui-only-test.json',mimeType:'application/json',buffer:sample});
 await pg.getByText('已评 1 / 20').waitFor();await d.delete();
 await pg.setViewportSize({width:390,height:850});assert(await pg.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1));
 assert.deepEqual(errors,[]);assert.deepEqual(network,[]);
 await ctx.close();
 fs.writeFileSync(path.resolve(__dirname,'../validation/review_desk.json'),JSON.stringify({scope:"Synthetic UI inputs in a disposable context. No research scores.",items:20,originalPages:seen.size,localSaveAndExportImport:true,errors,network},null,2)+'\n');
 console.log("20 items and 18 pages passed. No external calls.");
 }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
