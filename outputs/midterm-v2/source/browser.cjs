// Exercise only the local Streamlit interface. Never publish raw PDF imagery.
const {chromium} = require("playwright");
const fs = require("fs"), path = require("path"), assert = require("node:assert/strict");
const folder = path.resolve(__dirname, "../../../project/qa_system/runtime/midterm-20261212/browser");
fs.mkdirSync(folder,{recursive:true});
const file = x => path.join(folder,x+".png");
const log = {time:new Date().toISOString(), checks:[], live:process.argv.includes("--live")};
(async()=>{
 const browser = await chromium.launch({executablePath:process.env.CHROME_BIN || "C:/Program Files/Google/Chrome/Application/chrome.exe",headless:true});
 const page = await browser.newPage({viewport:{width:1440,height:940},deviceScaleFactor:1.5});
 try {
   await page.goto("http://127.0.0.1:8501/",{timeout:45000});
   await page.locator(".brand").waitFor({timeout:30000});
   const header = await page.locator(".stats").innerText();
   log.counts = header.match(/[\d,]+/g).map(x=>Number(x.replace(",","")));
   assert.deepEqual(log.counts,[25,3341,3341]);
   const click = label => page.getByRole("button",{name:label,exact:true}).click();
   const clear = async()=>{await click("清空本次对话");await page.getByRole("button",{name:"核对仪器精度"}).waitFor()};
   await clear();
   await page.screenshot({path:file("start")});
   async function ask(q,key,expected,button=false){
     if(button) await click(q);
     else {
       const input=page.locator("textarea").first();
       await input.fill(q); await input.press("Enter");
     }
     await page.waitForFunction(expected=>document.querySelector(".answer .lbl")?.innerText.includes(expected),expected,{timeout:25000});
     await page.waitForTimeout(600);
     const el = page.locator(".answer");
     const status = await el.locator(".lbl").innerText();
     const flow = await page.locator(".flow").innerText();
     log.checks.push({key,status,flow});
     await el.screenshot({path:file(key+"-result")});
     await page.screenshot({path:file(key)});
     return flow;
   }
   await ask("核对仪器精度","local","仅检索",true);
   const ref=await page.locator(".ref").innerText();
   assert(ref.includes("PDF第10页"));
   log.first_pdf_file_page=10;
   await click("放大相关段落");
   await page.locator('[data-testid="stImage"] img').first().waitFor();
   await page.waitForTimeout(600);
   log.detail=await page.locator('[data-testid="stImage"]').first().innerText();
   await page.screenshot({path:file("zoom")});
   await click("查看 PDF 原文页");
   await page.getByText(/文件第 10 页.*整页/).first().waitFor();
   log.original_page_opened=true;
   await clear();
   await ask("查找指定旧版","missing","未收录指定版本",true);
   await clear();
   await ask("按上面那一版，允许的公差是多少？","context","需要补充上文");
   await clear();
   await ask("我想比较TB/T2073-2020与GB/T32578-2016。","comparison","仅检索");
   await ask("那该标准的最小长度呢？","choice","需要补充上文");
   await ask("选择 TBT2073-2020","resume","依据不足",true);
   assert((await page.locator(".flow").innerText()).includes("TBT2073-2020"));
   await clear();
   await ask("如何烹饪意大利番茄酱","none","依据不足");
   if(log.live){
      await clear();
      await page.getByText("使用 DeepSeek 生成答案",{exact:true}).click();
      await page.getByText(/仅将问题/).first().waitFor();
      const flow = await ask("查试验定义","accepted","带引文的回答",true);
      assert(flow.includes("deepseek-v4-pro"));
      await clear();
      await ask("核对仪器精度","held","量值需核对",true);
      await click("放大相关段落");
      await page.locator('[data-testid="stImage"] img').first().waitFor();
      await page.waitForTimeout(500);
      await page.screenshot({path:file("held-zoom")});
   }
   await clear();
   await page.getByRole("tab",{name:"离线回放"}).click();
   await click("读取本机记录");
   await page.getByText("带引文的回答",{exact:true}).waitFor();
   const tab=page.getByRole("tabpanel",{name:"离线回放"});
   const captureReplay = async function(key, expected) {
     await page.waitForTimeout(650);
     const ref=await tab.locator(".ref").innerText();
     const choice = await tab.getByTestId("stSelectbox").last().evaluate(el=>[el.innerText,...Array.from(el.querySelectorAll("input")).map(f=>f.value||f.placeholder||f.getAttribute("aria-valuetext"))].join("").trim());
     assert(ref.includes(expected) && choice.includes(expected), JSON.stringify({ref,choice}));
     log.checks.push({key,ref,choice});
     const top=await tab.locator(".ask").boundingBox();
     const bottom=await tab.locator(".answer").boundingBox();
     await page.screenshot({path:file(key),clip:{x:top.x-4, y:top.y-8, width:top.width+8, height:bottom.y+bottom.height-top.y+16}});
     await page.screenshot({path:file(key+"-full")});
   };
   await captureReplay("archive003","PDF第6页");
   await tab.getByTestId("stSelectbox").first().locator("input").first().click();
   await page.getByText(/test-041.*仪器精度/).first().click({timeout:6000});
   await page.waitForTimeout(500);
   await click("读取本机记录");
   await page.getByText(/量值需核对/).first().waitFor();
   await captureReplay("archive041","PDF第10页");
   await click("放大相关段落");
   await page.getByText(/定位词.*扭矩测试仪/).first().waitFor();
   log.focus=await tab.getByTestId("stImage").first().innerText();
   log.passed=true;
   fs.writeFileSync(path.join(folder, log.live?"live.json":"offline.json"),JSON.stringify(log,null,2));
   console.log(log);
 } catch(e) {
   await page.screenshot({path:file("problem")});
   console.log(log, (await page.locator("body").innerText()).slice(0,660));
   throw e;
 } finally { await browser.close() }
})().catch(e=>{console.error(e);process.exitCode=1;});
