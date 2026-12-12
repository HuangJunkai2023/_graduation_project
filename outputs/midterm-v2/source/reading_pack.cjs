// Print the current notes with live references. Chrome layout measurements catch page overflow.
const {chromium}=require("playwright"),fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict');
const base=path.resolve(__dirname,'..'), read=name=>fs.readFileSync(path.join(base,name),'utf8').replaceAll('\r','');
const lit=read("research/相关工作与研究定位.md"),diag=read("research/逐题分析与复核方案.md"),edition=read("research/双版本条款验证.md"),admin=read("training/中期核对与导师沟通.md");
function inline(s){
 return s.replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;')
 .replace(/\[([^\]]+)\]\((https?:\/\/[^)]+)\)/g,'<a href="$2">$1</a>')
 .replace(/\[([^\]]+)\]\((?!http)[^)]+\)/g,'$1').replace(/\*\*(.+?)\*\*/g,'<b>$1</b>').replaceAll('\x60','');
}
function md(s){
 return s.trim().split(/\n\n+/).map(chunk=>{
  if(chunk.startsWith('|')){
   const rows=chunk.split('\n').filter(l=>!l.includes('---'));
   return '<table>'+rows.map((l,i)=>'<tr>'+l.split('|').slice(1,-1).map(c=>'<td>'+inline(c.trim())+'</td>').join('')+'</tr>').join('')+'</table>';
  }
  if(chunk.startsWith('##'))return '<h3>'+inline(chunk.replace(/^#+ /,''))+'</h3>';
  if(chunk.startsWith('- ')||chunk.startsWith('1. '))return chunk.split('\n').map(z=>'<p class="step">'+inline(z.replace(/^- /,''))+'</p>').join('');
  return '<p>'+inline(chunk)+'</p>';
 }).join('');
}
const cut=(s,a,b)=>{let start=s.indexOf(a),end=b?s.indexOf(b,start+1):s.length;assert(start>=0&&end>start);return s.slice(start,end).trim()};
const citations=lit.split('\n').filter(x=>/^\*\*\[\d+\]/.test(x));assert.equal(citations.length,17);
function sources(a,b){
 return citations.slice(a-1,b).map((r,i)=>{
  let [headline,summary]=r.slice(2).split('**');
  return '<section><span>'+String(a+i).padStart(2,"0")+'</span><div><strong>'+inline(headline.replace(/^\[\d+\] /,''))+'</strong><p>'+inline(summary)+'</p></div></section>'
 }).join('')
}
const book=[
 ['研究定位','一条有出处的回答，为什么还会答偏？',
  '<aside>'+md(cut(lit,'**一句话回答**','## 三个研究'))+'</aside>'+md(cut(lit,'### 先分清','### 如何解释'))+
  '<h3>给评委看的一个细节</h3><p>第 041 题问仪器精度。装配力矩允许偏差和仪器精度出现在同一页，前者使用力矩单位，后者使用百分数。寻找原页后，还要继续核对测量对象和条件。</p>'],
 ['相关工作','开题六篇文献各自支持什么',sources(1,6)+'<aside>最容易说错的是把借鉴说成复现。向量检索用 BGE-M3，原文核查使用项目的评分规则。这里没有重新训练 DPR，也没有直接套用 RAGAs 自动评分。</aside>'],
 ['补充研读','从检索基线到铁路规范',sources(7,12)],
 ['补充研读','旧版干扰、证据充分性与引用质量',sources(13,17)+md(cut(lit,'## 检索范围','[逐题对照及分母]'))],
 ['实测结果','找到指定证据和完整答对相差在哪里',md(cut(diag,'Hybrid 在','## 2　'))],
 ['受控比较','检索得失与门控的实际效果',md(cut(diag,'| 比较','## 3　'))],
 ['跨版检索','同一条款号可以指向不同试验',md(cut(edition,'把 TB/T','## 证据定位'))],
 ['原件索引','八对条文怎样选，怎样核对',md(cut(edition,'下表页码','- 运行前核验'))+'<aside>对照 2010 和 2020 两个年份。条款只用于检索研究，不能据此决定现场操作或版本适用性。四份原件和转录段落仅留在许可设备上。</aside>'],
 ['汇报准备','怎样用自己的话讲清贡献',md(cut(lit,'### 如何解释','## 研读索引'))+'<aside>建议合上讲稿回答三个问题。为什么只报告 61 次命中还不够？第 3.8 条为何要带年份？如何解释门控删去 22 个段落而无依据回答数不变？</aside>']
];
const sheet=[
 ['会前核对','请导师重点核对三个研究判断',md(cut(admin,'## 建议带到','## 可发给导师'))],
 ['实际记录','讨论提纲与后续行动',md(cut(admin,'## 可发给导师')).replace('<table>','<table class="blank">')+'<aside>记录后核对实际指导日期、反馈和落实证据。将正式中文纪要交导师确认，英文 Journal 的发布与认可另行记录。此表不代替教务系统或学校表格。</aside>']
];
const css='@page{size:A4;margin:0}*{box-sizing:border-box}body{margin:0;font:15px/1.6 Arial,"Microsoft YaHei",sans-serif;color:#193047;-webkit-print-color-adjust:exact}article{height:297mm;width:210mm;page-break-after:always;padding:15mm 16mm;position:relative}article:last-child{page-break-after:auto}header,footer{display:flex;justify-content:space-between;font-size:13px;color:#52677b;align-items:center}header{border-top:6px solid #124d91;padding-top:11px}header b{color:#08716b;letter-spacing:1px}footer{position:absolute;bottom:11mm;left:16mm;right:16mm;border-top:1px solid #cfdae5;padding-top:8px}h1{color:#11477c;letter-spacing:.1px;font-size:29px;line-height:1.28;margin:23px 0 19px}h3{margin:16px 0 6px;color:#086c68;font-size:1.12em}p{margin:0 0 12px}aside{margin:13px 0;padding:13px 16px;background:#eef6fa;border-left:4px solid #087c78}aside p:last-child{margin:0}table{border-collapse:collapse;font-size:.94em;margin:11px 0 18px;width:100%;line-height:1.55}td{padding:8px;border-bottom:1px solid #dce6ed}tr:first-child td{font-weight:bold;background:#164d83;color:white}tr:nth-child(odd):not(:first-child){background:#f4f7fb}td:first-child{min-width:78px;font-weight:bold}td:nth-child(2){min-width:90px}tr:not(:first-child) td{vertical-align:top}.blank td:first-child{width:35%}.blank tr:not(:first-child){height:75px}.step{margin:6px 0}a{color:#105d94;text-decoration:underline;text-underline-offset:2px}section{display:flex;margin:0;padding:12px 0;border-top:1px solid #d5e0ea;line-height:1.46}section strong{font-size:.97em;color:#123e65}section span{color:#05726c;min-width:47px;font-size:24px;font-weight:bold}section p{margin:4px 0 0}';
async function print(pg,rows,name){
 const pages=rows.map(([k,t,b],i)=>'<article><header><b>OCS　 /　'+k+'</b><div>西南交通大学－利兹学院　 ·　黄俊凯　2023115799</div></header><main><h1>'+t+'</h1>'+b+'</main><footer><div>中期答辩　/　2026.12.13　 ·　技术文档学习与查询</div><strong>'+String(i+1).padStart(2,'0')+'  /  '+String(rows.length).padStart(2,'0')+'</strong></footer></article>').join('');
 await pg.setContent('<!doctype html><html lang="zh-CN"><meta charset="utf-8"><title>'+name+'</title><style>'+css+'</style>'+pages+'</html>');
 await pg.emulateMedia({media:'print'});
 let measured=await pg.evaluate(async()=>{
  await document.fonts.ready;
  return Array.from(document.querySelectorAll('article'),a=>{
   const m=a.querySelector('main'),f=a.querySelector('footer');
   const gap=()=>f.getBoundingClientRect().top-m.getBoundingClientRect().bottom;
   let size=16.2;
   do {m.style.fontSize=size+'px';size-=.2}while(gap()<18&&size>12.5);
   return [Math.round(gap()),+(size+.2).toFixed(1),m.scrollWidth-m.clientWidth]
  });
 });
 console.log(name,measured);assert(measured.every(([gap,font,over])=>gap>=10&&over<=1));
 await pg.pdf({path:path.join(base,'training',name+'.pdf'),printBackground:true,preferCSSPageSize:true,tagged:true});
}
(async()=>{
 const browser=await chromium.launch({headless:true,executablePath:process.env.CHROME_BIN||"C:/Program Files/Google/Chrome/Application/chrome.exe"});
 try{
  const pg=await browser.newPage();await pg.route(/^https?:/,r=>r.abort());
  await print(pg,book,'文献研读与实验答辩手册');
  await print(pg,sheet,'导师沟通与中期核对单')
 }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1})
