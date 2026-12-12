const {chromium}=require("playwright"),fs=require("fs"),assert=require("node:assert/strict"),path=require("path");
const {pathToFileURL}=require("url");
(async()=>{
 const browser=await chromium.launch({headless:true,executablePath:process.env.CHROME_BIN||"C:/Program Files/Google/Chrome/Application/chrome.exe"});
 const page=await browser.newPage({viewport:{width:1376,height:900}}), errors=[],external=[];
 page.on("pageerror",e=>errors.push(e.message));
 page.on("request",r=>{if(/^https?:/.test(r.url()))external.push(r.url())});
 try{
  const file=path.resolve(__dirname,"../training/中期答辩练习室.html");
  await page.goto(pathToFileURL(file).href);
  await page.waitForFunction(()=>document.querySelectorAll("#pages button").length===16,undefined,{timeout:10000});
  await page.click("#timer");await page.waitForTimeout(1200);await page.click("#timer");assert((await page.innerText("#clock"))!=="00:00");
  await page.click("#hide");assert(await page.isHidden("#notes"));await page.click("#hide");
  for(let i=0;i<16;i++){
   await page.locator("#pages button").nth(i).click();
   await page.locator("#slide").evaluate(n=>n.decode());
   assert(await page.locator("#slide").evaluate(n=>n.naturalWidth===1440));
   assert((await page.innerText("#text")).length>5);
   if(i===13)await page.screenshot({path:path.resolve(__dirname,"../previews/练习室.png")});
  }
  for(let i=0;i<4;i++){await page.locator("#backup button").nth(i).click();await page.locator("#slide").evaluate(n=>n.decode())}
  await page.selectOption("#route","short");await page.selectOption("#lang","en");
  assert.equal(await page.locator("#pages button").count(),15);
  await page.locator("#pages button").nth(5).click();await page.click("#next");
  assert.equal(await page.innerText("#position"),"第 8 页");assert((await page.innerText("#text")).startsWith("The system"));
  await page.click("#exam");
  for(let k=0;k<24;k++){
   await page.selectOption("#question",String(k));await page.click("#reveal");
   for(const name of ["#qtitle","#zanswer","#eanswer","#follow","#followAns"])assert((await page.textContent(name)).length>5);
  }
  await page.click("#random");assert(await page.isHidden("#answers"));
  await page.setViewportSize({width:390,height:820});
  for(const tab of ["#speak","#exam"]){
   await page.click(tab);
   assert(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1));
  }
  assert.deepEqual(errors,[]);assert.deepEqual(external,[]);
  fs.writeFileSync(path.resolve(__dirname,"../validation/practice.json"),JSON.stringify({full:16,backup:4,short:15,bilingualQA:24,externalRequests:0,errors,desktopAndMobile:true,timer:true},null,2));
  console.log("Offline 20 pages, short route, 24 questions, timer, desktop and phone passed.");
 }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
