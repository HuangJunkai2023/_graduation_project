// Drive the normal Streamlit application. Keep raw images and session text local.
const fs = require('fs');
const path = require('path');
const { chromium } = require(process.env.PLAYWRIGHT_MODULE || 'playwright');
const root = path.resolve(__dirname, '../../..');
const work = path.join(root, 'project/qa_system/runtime/midterm-20261211');
const output = path.join(work, 'browser');
fs.mkdirSync(output, { recursive: true });
const result = { observations: [], captured_at: new Date().toISOString() };

async function run() {
  const browser = await chromium.launch({ executablePath: process.env.CHROME_BIN ||
    'C:/Program Files/Google/Chrome/Application/chrome.exe', headless: true });
  try {
    const page = await browser.newPage({ viewport: { width: 1440, height: 900 }, deviceScaleFactor: 1 });
    await page.goto(process.env.MIDTERM_URL || 'http://127.0.0.1:8513');
    const input = page.getByPlaceholder('输入标准号、年份或具体问题', { exact: true });
    const toggle = page.getByLabel('使用 DeepSeek 生成答案', { exact: true });
    await input.waitFor();
    await page.getByRole('button', {name:'清空本次对话'}).click();
    async function ask(q, label, expected, capture=true) {
      const messages = page.locator('[data-testid="stChatMessage"]');
      const count = await messages.count();
      await input.fill(q); await input.press('Enter');
      await page.waitForFunction(n => document.querySelectorAll('[data-testid="stChatMessage"]').length >= n+2, count, {timeout:90000});
      const response = messages.nth(count+1);
      const statusBox = response.getByText(/状态：/).first();
      const actual = (await statusBox.innerText({timeout:60000})).match(/状态：(\w+)/)[1];
      result.observations.push({ label, expected, actual, passed:expected.includes(actual) });
      if (capture) {
        await response.screenshot({ path:path.join(output,label+'.png') });
      }
      if (!expected.includes(actual)) throw new Error(label+' produced '+actual);
      return response;
    }
    // A live call is explicitly enabled only on the first collection run.
    if (process.argv.includes('--live')) {
      await toggle.check({force:true});
      const answer = await ask('依据 TB/T 2074-2020，紧固力矩试验用扭矩测试仪的精度要求是什么？',
        'normal', ['answered','partial']);
      await page.screenshot({path:path.join(output,'normal-screen.png')});
      const first=answer.locator('details').first();
      await first.locator('summary').click();
      await first.getByRole('button',{name:'查看 PDF 原文页'}).click();
      await page.locator('[data-testid="stImage"] img').first().waitFor();
      result.observations.push({label:'original PDF page',passed:true});
      await page.locator('[data-testid="stImage"] img').first().screenshot({path:path.join(output,'page.png')});
      await toggle.uncheck({force:true});
    }
    await page.getByRole('button',{name:'清空本次对话'}).click();
    await page.waitForFunction(()=>document.querySelectorAll('[data-testid="stChatMessage"]').length===0);
    await ask('请比较 TB/T 2073-2020 和 GB/T 32578-2016 的资料。','comparison',['retrieval_only'],false);
    await ask('那该标准的最小长度呢？','clarification',['clarify_context']);
    await ask('我指的是 GB/T 32578-2016','resumed',['retrieval_only']);
    await ask('请查 TB/T 2073-2010 的表面要求。','missing',['missing_edition']);
    await ask('请给出火星城市明天的天气预报。','weather-distractor',['retrieval_only','insufficient_evidence']);
    await ask('ZXQVULTRAPLUME','no-overlap',['insufficient_evidence']);
    await page.getByRole('tab',{name:'知识库',exact:true}).click();
    await page.getByText('当前模型向量',{exact:true}).waitFor();
    await page.screenshot({path:path.join(output,'kb.png')});
    if (await page.locator('[data-testid="stException"]').count()) throw new Error('Streamlit exception');
    result.passed=true;
  } finally {
    await browser.close();
    fs.writeFileSync(path.join(output,process.argv.includes('--live')?'receipt-live.json':'receipt-offline.json'), JSON.stringify(result,null,2));
    console.log(JSON.stringify(result));
  }
}
async function checkDefaultEntry() {
  const browser = await chromium.launch({executablePath:process.env.CHROME_BIN ||
    'C:/Program Files/Google/Chrome/Application/chrome.exe',headless:true});
  try {
    const page=await browser.newPage();
    const url='http://127.0.0.1:8501';
    await page.goto(url);
    await page.getByRole('tab',{name:'知识库',exact:true}).click();
    const counts=page.locator('[data-testid="stMetricValue"]');
    await counts.nth(2).waitFor();
    const values=(await counts.allTextContents()).map(v=>Number(v.replaceAll(',','')));
    if (values.join(',')!=='25,3341,3341') throw new Error('Unexpected collection on the normal entry point: '+values);
    await page.getByRole('tab',{name:'规范问答',exact:true}).click();
    if (await page.getByLabel('使用 DeepSeek 生成答案',{exact:true}).isChecked()) throw new Error('Generation unexpectedly enabled');
    const field=page.getByPlaceholder('输入标准号、年份或具体问题',{exact:true});
    await field.fill('依据 TB/T 2074-2020，紧固力矩试验用扭矩测试仪的精度要求是什么？');
    await field.press('Enter');
    await page.getByText(/状态：retrieval_only/).first().waitFor({timeout:60000});
    const source=page.locator('[data-testid="stChatMessage"] details').first();
    const locator=await source.locator('summary').innerText();
    if (!locator.includes('PDF第10页')) throw new Error('Unexpected first source: '+locator);
    await source.locator('summary').click();
    await source.getByRole('button',{name:'查看 PDF 原文页'}).click();
    await page.locator('[data-testid="stImage"] img').first().waitFor();
    const receipt={url,checked_at:new Date().toISOString(),corpus_counts:values,mode:'BM25 retrieval only',first_pdf_file_page:10,original_page_opened:true,remote_calls:0};
    fs.writeFileSync(path.join(root,'outputs/midterm-defense/validation/demo_entry.json'),JSON.stringify(receipt,null,2)+'\n');
    console.log(JSON.stringify(receipt));
  } finally {await browser.close();}
}

(process.argv.includes('--check-default') ? checkDefaultEntry() : run()).catch(e=>{console.error(e.message);process.exitCode=1;});
