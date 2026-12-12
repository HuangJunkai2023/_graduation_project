// Record a fresh, isolated local browser session. The lower third is commentary, not application output.
const {chromium}=require('playwright'),path=require('node:path'),fs=require('node:fs'),assert=require('node:assert/strict');
const dir=path.resolve(__dirname,'../../../project/qa_system/runtime/midterm-review/video');
fs.mkdirSync(dir,{recursive:true});
(async()=>{
 const browser=await chromium.launch({headless:true,executablePath:process.env.CHROME_BIN||"C:/Program Files/Google/Chrome/Application/chrome.exe"});
 const size={width:1280,height:720};
 const ctx=await browser.newContext({viewport:size,recordVideo:{dir,size}});
 await ctx.route(/^https?:\/\/(?!127\.0\.0\.1:8501)/,r=>r.abort());
 const page=await ctx.newPage(),vid=page.video(), start=Date.now(),marks=[];
 page.setDefaultTimeout(15000);
 const wait=ms=>page.waitForTimeout(ms);
 const click=name=>page.getByRole('button',{name,exact:true}).click();
 const tab=name=>page.getByRole('tab',{name,exact:true}).click();
 const focus=async el=>{await el.evaluate(n=>n.scrollIntoView({block:'center',behavior:'smooth'}));await wait(550)};
 async function title(n,tag,head,sub){
   marks.push({n,seconds:(Date.now()-start)/1000,tag,head,sub});
   await page.evaluate(({n,tag,head,sub})=>{
     let panel=document.querySelector('#movie-caption');
     if(!panel){
       panel=document.createElement('aside');panel.id='movie-caption';
       panel.style.cssText='pointer-events:none;position:fixed;bottom:0;left:0;width:100%;height:93px;border-top:4px solid #32bab0;z-index:2147483646;background:#10365a;color:white;display:flex;align-items:center;gap:28px;padding:8px 40px;font:18px/1.5 "Microsoft YaHei",Arial';
       document.body.append(panel);
     }
     panel.replaceChildren();const mark=document.createElement('strong');mark.style.cssText="color:#78e5d6;font-size:23px;min-width:189px";mark.innerText=n+'   /   '+tag;
     const right=document.createElement('div'),main=document.createElement('b'),low=document.createElement('div');main.style.fontSize='23px';main.innerText=head;low.style.color='#d5e6f6';low.innerText=sub;right.append(main,low);panel.append(mark,right)
   },{n,tag,head,sub});
 }
 try{
  await page.goto('http://127.0.0.1:8501/');await page.locator('.brand').waitFor();await wait(620);
  await title('01','本地检索','先找指定版次，再看原文在哪里。','Local search   /   25 documents and 3,341 passages. No model call.');await wait(3300);
  await click('查找指定旧版');await page.getByText('未收录指定版本',{exact:true}).first().waitFor();
  await focus(page.locator('.answer').first());
  await title('01','本地检索','这份旧版没有入库。系统提示缺版，保留用户指定的年份。','The requested edition is missing. The system does not substitute another year.');await wait(5800);
  await tab('离线回放');
  const area=page.getByRole('tabpanel',{name:'离线回放'});
  await focus(area.getByTestId('stSelectbox').first());
  await area.getByTestId('stSelectbox').nth(1).waitFor();
  await title('02','本机回放','下面两例回放已保存的真实请求，演示期间没有调用外部模型。','Recorded V4 Pro responses   /   No live generation during this demonstration.');await wait(3500);
  await click('读取本机记录');
  await area.getByText('带引文的回答',{exact:true}).waitFor();
  await focus(area.locator('.answer'));
  assert((await area.locator('.ref').innerText()).includes('PDF第6页'));
  assert((await area.locator('.flow').innerText()).includes('deepseek-v4-pro'));
  await title('02','原文可查','试验定义有依据。核对回答下方的标准编号、年份和第 6 页。','Case 003   /   Read the definition, then check the source on PDF page 6.');await wait(7600);
  await area.getByTestId('stSelectbox').first().locator('input').first().click();
  await page.getByText(/test-041.*仪器精度/).first().click();await wait(900);
  await title('03','本机回放','再问同一本标准。扭矩测试仪的精度要求是什么？','Case 041   /   What accuracy does the torque instrument require?');await wait(2900);
  await click('读取本机记录');
  await area.getByText(/量值需核对/).first().waitFor();await focus(area.locator('.answer'));
  assert((await area.locator('.ref').innerText()).includes('PDF第10页'));
  await title('03','暂停展示','文字层把正负号识别成了汉字。系统保留原页入口。','The text layer misread a sign. The quantity check holds the answer for inspection.');await wait(7200);
  await click('放大相关段落');
  const img=area.getByTestId('stImage').first();
  await img.getByText(/定位词.*扭矩测试仪/).first().waitFor();await focus(img);
  await title('04','回看原页','打开文件第 10 页，核对第 5.6.2 条里的对象和符号。','Check the instrument and the sign in clause 5.6.2 on the original page.');await wait(6100);
  await title('04','核查结论','读者可以回到原文，判断数字属于哪件设备、哪项试验。','A reader can verify the source even when the program cannot confirm the quantity.');await wait(4700);
  assert(await page.locator('#movie-caption').isVisible());
  await ctx.close();
  fs.writeFileSync(path.join(dir,'recording.json'),JSON.stringify({path:path.basename(await vid.path()),marks},null,2));
  console.log(marks.map(m=>m.seconds))
 }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
