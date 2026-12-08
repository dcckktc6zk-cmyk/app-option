// v1.4 설치형 웹앱(폰): 나뉜 파일 2개를 한 번에 → 합쳐서 저장 → 다시 열어도 그대로, 하나씩 추가하는 길도 확인
const { chromium, devices } = require('playwright'); const fs = require('fs');
const SH = '../mob/', S2 = '../split/';
const F = f => ({name: f.split('/').pop(), mimeType: 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet', buffer: fs.readFileSync(f)});
const sleep = ms => new Promise(r => setTimeout(r, ms));
const A = S2 + 'opt2/테스트단지K_옵션A(구조·설비)_1차.xlsx', B = S2 + 'opt2/테스트단지K_옵션B(마감·특화)_1차.xlsx';
(async () => {
  const URL0 = 'http://localhost:8099/pwa/upload/', R = {}, errs = [];
  const b = await chromium.launch();
  for (const [nm, dev] of [['pixel', devices['Pixel 7']], ['iphone', devices['iPhone 13']]]) {
    const ctx = await b.newContext({...dev}); const p = await ctx.newPage(); const r = R[nm] = {};
    p.on('pageerror', e => errs.push(nm + ' ' + e.message)); p.on('console', m => { if (m.type() === 'error') errs.push(nm + ' console ' + m.text()); });
    const txt = async sel => ((await p.textContent(sel).catch(() => '')) || '').replace(/\s+/g, ' ').trim();
    await p.goto(URL0 + '#manage'); await sleep(900);
    r.version = await p.evaluate(() => (window.__localInfo || {}).about);
    r.multipleAttr = await p.$eval('#impFile', e => e.multiple); r.dropHint = (await txt('#drop')).includes('여러 개');
    if (nm === 'pixel') {   // 한 번에 두 파일
      await p.setInputFiles('#impFile', [F(A), F(B)]);
    } else {                // 하나 올리고 '파일 더 합치기'
      await p.setInputFiles('#impFile', F(A)); await p.waitForSelector('#dropMore input', {timeout: 120000});
      await p.$eval('#dropMore', e => e.scrollIntoView({block: 'center'})); await sleep(150); await p.screenshot({path: SH + `m14_${nm}_single.png`});
      await p.setInputFiles('#dropMore input', F(B));
    }
    await p.waitForSelector('.mparts', {timeout: 120000}); await p.waitForSelector('input[name="impMode"]', {timeout: 120000}); await sleep(300);
    r.summary = (await txt('.mg section.panel')).match(/합친 결과.{0,100}/)?.[0];
    r.maskDefault = await p.$eval('#impMask', e => e.checked); r.pname = await p.$eval('#impName', e => e.value).catch(() => null);
    r.overflow = await p.evaluate(() => document.documentElement.scrollWidth - document.documentElement.clientWidth);
    await p.$eval('.mparts', e => e.scrollIntoView({block: 'start'})); await p.evaluate(() => scrollBy(0, -70)); await sleep(200);
    await p.screenshot({path: SH + `m14_${nm}_multi.png`});
    await p.click('[data-act="imp-commit"]'); await sleep(1500);
    await p.reload(); await sleep(1300);
    await p.goto(URL0 + '#overview'); await sleep(800);
    r.statsAfterReload = (await txt('.stats')).slice(0, 140);
    r.project = await p.$eval('#projSel', s => s.options[s.selectedIndex].text).catch(() => null);
    await p.goto(URL0 + '#manage'); await sleep(600);
    r.source = (await txt('.mg')).match(/가져온 파일: [^ ]+ \+ [^ ]+/)?.[0];
    r.optCount = (await txt('.mg')).match(/(\d+)개 항목/)?.[1];
    await ctx.close();
  }
  R.errors = errs; console.log(JSON.stringify(R, null, 1)); await b.close();
})().catch(e => { console.error('FAIL', e); process.exit(1); });
