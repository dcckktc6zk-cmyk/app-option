const { chromium } = require('playwright'); const fs = require('fs');
const seed = fs.readFileSync(fs.existsSync('seed.json') ? 'seed.json' : 'seed_demo.json', 'utf8'), D = '../dummy2/';
const MIME = {xlsx: 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet', csv: 'text/csv'};
const F = f => ({name: f.split('/').pop(), mimeType: MIME[f.split('.').pop()], buffer: fs.readFileSync(f)});
const files = process.argv.slice(2).length ? process.argv.slice(2) : ['테스트5_세로형_옵션상세.xlsx', '테스트6_수량금액형.xlsx', '테스트7_다중선택_패키지형.xlsx', '테스트8_옵션코드형.xlsx', '테스트9_CSV_한글.csv'];
(async () => {
  const b = await chromium.launch(); const errs = []; const out = {};
  const ctx = await b.newContext({viewport: {width: 1440, height: 900}}); await ctx.route(/fonts\.(googleapis|gstatic)\.com/, r => r.abort());
  const page = await ctx.newPage(); page.on('pageerror', e => errs.push(e.message)); page.on('console', m => { if (m.type() === 'error' && !/ERR_FAILED/.test(m.text())) errs.push(m.text()); });
  await page.addInitScript('window.__seed=' + seed + ';'); await page.addInitScript({path: 'mock.js'});
  for (const f of files) {
    await page.goto(require('url').pathToFileURL(require('path').resolve('page.html')).href + '#manage'); await page.reload(); await page.waitForTimeout(500);
    await page.setInputFiles('#impFile', F(D + f));
    try { await page.waitForFunction(() => { const s = document.querySelector('.steps'); return s && !/파일을 읽는 중/.test(s.textContent) && (/인식 결과|찾지 못했습니다|읽지 못했습니다|없습니다/.test(s.textContent)); }, null, {timeout: 20000}); } catch (e) {}
    const steps = (await page.textContent('.steps')).replace(/\s+/g, ' ');
    const table = await page.$$eval('.steps table tbody tr', trs => trs.map(tr => tr.textContent.replace(/\s+/g, ' ').trim()));
    const res = {summary: (steps.match(/인식 결과.{0,70}?(?=옵션 항목|$)/) || [steps.slice(0, 260)])[0], err: (steps.match(/[^.]*(찾지 못했습니다|읽지 못했습니다)[^.]*\./) || [''])[0], mode: await page.$eval('input[name="impMode"]:checked', e => e.value).catch(() => null), table, warn: await page.$$eval('.steps ul li', e => e.map(x => x.textContent)).catch(() => [])};
    if (process.env.COMMIT && await page.$('[data-act="imp-commit"]')) { await page.click('[data-act="imp-commit"]'); await page.waitForTimeout(400); res.stats = (await page.textContent('.stats').catch(() => '')).replace(/\s+/g, ' '); res.project = await page.$eval('#projSel', s => s.options[s.selectedIndex].text); if (process.env.SHOT) { await page.screenshot({path: `../dummy2/shot_${f.split('_')[0]}.png`}); } }
    out[f] = res;
  }
  out.errors = errs; fs.writeFileSync('../dummy2/t10.json', JSON.stringify(out, null, 1));
  for (const [k, v] of Object.entries(out)) console.log(k, JSON.stringify(v).slice(0, 700));
  await b.close();
})();
