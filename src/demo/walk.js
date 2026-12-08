// 시연 흐름 전체를 설치형 웹앱(PWA)에서 그대로 따라 해 보며 숫자·화면 확인 + 시연용 백업 파일 만들기
// 1차 두 파일 가져오기 → 세대 보기 → 옵션 사진 → 연계 규칙 2개 → 시공 체크(101동 15층) → [준비완료 백업] → 2차 반영 → 재시공 자동 표시 → [최종 백업]
const { chromium } = require('playwright'); const fs = require('fs'); const path = require('path');
const D = __dirname + '/', SH = D + 'shots/', URL0 = 'http://localhost:8099/pwa/upload/';
fs.mkdirSync(SH, {recursive: true});
const E = JSON.parse(fs.readFileSync(D + 'expect.json', 'utf8'));
const X = 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet', f = n => ({name: n, mimeType: X, buffer: fs.readFileSync(D + 'out/' + n)});
const IMG = [['현관중문', '3연동 슬라이딩', '현관중문_3연동슬라이딩.jpg'], ['현관중문', '스윙도어', '현관중문_스윙도어.jpg'], ['거실 아트월', '기본', '거실아트월_기본.jpg'], ['거실 아트월', '대리석', '거실아트월_대리석.jpg'], ['거실 아트월', '세라믹 포세린', '거실아트월_세라믹포세린.jpg'], ['냉장고장', '기본형', '냉장고장_기본형.jpg'], ['냉장고장', '오브제형', '냉장고장_오브제형.jpg']];
const sleep = ms => new Promise(r => setTimeout(r, ms));
const img = n => ({name: n, mimeType: 'image/jpeg', buffer: fs.readFileSync(D + 'out/img/' + n)});   // 경로로 주면 한글 파일명에서 이벤트가 안 감 (시험 도구 문제)
(async () => {
  const b = await chromium.launch(), errs = [], R = {};
  const ctx = await b.newContext({viewport: {width: 1440, height: 900}, acceptDownloads: true});
  await ctx.addInitScript(() => { window.showSaveFilePicker = undefined; });
  const p = await ctx.newPage(); p.on('pageerror', e => errs.push(e.message)); p.on('console', m => { if (m.type() === 'error') errs.push('console ' + m.text()); });
  const txt = async sel => ((await p.textContent(sel).catch(() => '')) || '').replace(/\s+/g, ' ').trim();
  const shot = async (n, full) => p.screenshot({path: SH + n + '.png', fullPage: !!full});
  const go = async h => { await p.evaluate(h => { location.hash = h; }, h); await sleep(500); };
  const download = async (sel, to) => { const [dl] = await Promise.all([p.waitForEvent('download', {timeout: 30000}), p.click(sel)]); await dl.saveAs(to); return fs.statSync(to).size; };

  // 0. 첫 화면
  await p.goto(URL0); await sleep(1200); await shot('d0_welcome');
  R.welcome = (await txt('.welcome')).slice(0, 200);
  // 1. 1차 두 파일 한꺼번에
  await go('#manage'); R.demoRow = await txt('.demo-row');
  const t0 = Date.now();
  await p.setInputFiles('#impFile', [f(E.files['1a']), f(E.files['1b'])]);
  await p.waitForSelector('input[name="impMode"]', {timeout: 60000}); R.t_import1 = Date.now() - t0; await sleep(400);
  R.import1 = (await txt('.mg section.panel')).match(/합친 결과.{0,120}/)?.[0];
  R.pname = await p.$eval('#impName', e => e.value); R.mask = await p.$eval('#impMask', e => e.checked);
  await shot('d1_import');
  await p.click('[data-act="imp-commit"]'); await sleep(1500);
  R.stats1 = (await txt('.stats')).slice(0, 260); await shot('d2_overview');
  // 2. 세대 보기: 102동 1201호 (유상 옵션 많은 세대)
  await go('#units'); await p.click('[data-act="uv-mode"][data-v="view"]').catch(() => {}); await sleep(200);
  await p.click('[data-act="uv-dong"][data-v="102"]'); await sleep(300); await p.click('#cell-102-1201'); await sleep(400);
  R.unit = (await txt('.detail')).slice(0, 300); await shot('d3_unit');
  // 3. 옵션 사진 7장 (관리 → 옵션 구성)
  await go('#manage');
  for (const [on, cn, file] of IMG) {
    const ids = await p.evaluate(([on, cn]) => { const ed = [...document.querySelectorAll('.oedit')].find(e => e.querySelector('input[data-ch="opt-name"]').value === on); const row = [...ed.querySelectorAll('.ch')].find(r => r.querySelector('input[data-ch="ch-name"]').value === cn); const i = row.querySelector('input[type=file]'); return [i.dataset.o, i.dataset.c]; }, [on, cn]);
    await p.setInputFiles(`input[data-ch="img-file"][data-o="${ids[0]}"][data-c="${ids[1]}"]`, img(file)); await sleep(1200);
  }
  R.imgs = await p.$$eval('.oedit .cthumb', e => e.length);
  // 4. 연계 규칙 2개
  const addRule = async (a, ac, bb, bc) => {
    await p.selectOption('#rA', {label: a}); await sleep(250); await p.selectOption('#rAc', {label: ac}); await sleep(250);
    await p.selectOption('#rB', {label: bb}); await sleep(250);
    await p.click(`[data-act="rule-bc"]:text-is("${bc}")`); await sleep(200); await p.click('[data-act="rule-add"]'); await sleep(500);
  };
  await addRule('쿡탑', '4구 인덕션', '전기용량 증설', '신청(+3kW)');
  await addRule('시스템에어컨', '선택3 (5대:전실)', '발코니 확장', '확장');
  R.rules = await p.$$eval('.rl', e => e.map(x => x.textContent.replace(/\s+/g, ' ').trim()));
  await p.locator('.rl').first().scrollIntoViewIfNeeded(); await shot('d4_rules');
  await go('#overview'); R.stats1b = (await txt('.stats')).slice(0, 300);
  R.rulesPanel = await p.evaluate(() => { const s = [...document.querySelectorAll('section.panel')].find(x => /연계 규칙 확인/.test(x.textContent)); return s ? s.textContent.replace(/\s+/g, ' ').trim().slice(0, 400) : null; });
  await p.evaluate(() => { const s = [...document.querySelectorAll('section.panel')].find(x => /연계 규칙 확인/.test(x.textContent)); if (s) s.scrollIntoView(); }); await sleep(200); await shot('d5_overview_rules');
  // 사진 갤러리
  await p.evaluate(() => { const s = [...document.querySelectorAll('section.panel')].find(x => /옵션 사진/.test(x.querySelector('h2')?.textContent || '')); if (s) s.scrollIntoView(); }); await sleep(300); await shot('d5b_gallery');
  // 5. 시공 체크: 시스템에어컨, 101동, 15층 한 번에 완료 + 1501호 메모·사진
  await go('#units'); await p.click('[data-act="uv-mode"][data-v="work"]'); await sleep(300);
  await p.selectOption('#uvWork', {label: '시스템에어컨'}); await sleep(300);
  await p.click('[data-act="uv-dong"][data-v="101"]'); await sleep(300);
  await p.click('[data-act="w-floor"][data-f="15"]'); await sleep(500);
  R.work15 = await p.$$eval('.elev .cell', cs => cs.filter(c => /^15\d\d$/.test(c.textContent)).map(c => c.textContent + ':' + c.className));
  await p.click('#cell-101-1501'); await sleep(400);
  await p.fill('#wsMemo', '배관 위치 재확인 완료'); await p.press('#wsMemo', 'Enter'); await p.locator('#wsMemo').blur(); await sleep(400);
  await p.setInputFiles('input[data-ch="ws-photo"]', {name: 'site.jpg', mimeType: 'image/jpeg', buffer: fs.readFileSync(D + 'out/site_photo.jpg')}); await sleep(1500);
  await shot('d6_worksheet');
  await p.click('.wsheet [data-act="ws-close"]'); await sleep(300);
  R.workSum = await txt('.wsum'); await shot('d7_work');
  // 준비완료 백업 (이 단지만)
  await go('#manage');
  R.bk1 = await download('[data-act="proj-export"]', D + 'out/시연_준비완료_백업.json');
  // 6. 2차 두 파일 → 바뀐 내용만 반영
  const t1 = Date.now();
  await p.setInputFiles('#impFile', [f(E.files['2a']), f(E.files['2b'])]);
  await p.waitForSelector('input[name="impMode"]', {timeout: 60000}); R.t_import2 = Date.now() - t1; await sleep(400);
  R.mode2 = await p.$eval('input[name="impMode"]:checked', e => e.value);
  R.diff = (await txt('.diffbox')).slice(0, 520);
  R.warn = await p.$$eval('.diffbox .warnbox', e => e.map(x => x.textContent.replace(/\s+/g, ' ').trim()));
  await p.locator('.diffbox').scrollIntoViewIfNeeded(); await shot('d8_diff');
  await p.click('[data-act="diff-apply"]'); await sleep(1500);
  R.toast = await txt('#toast'); R.hash = await p.evaluate(() => location.hash);
  R.usage = (await txt('#view section.panel .stats').catch(() => '')) || (await txt('.stats'));
  await shot('d9_history');
  // 7. 재시공 자동 표시
  await go('#units'); await p.click('[data-act="uv-dong"][data-v="101"]'); await sleep(300);
  R.redo = await p.$eval('#cell-101-1502', c => c.className + ' | ' + c.title);
  await shot('d10_redo');
  await go('#overview'); R.stats2 = (await txt('.stats')).slice(0, 320); await shot('d11_overview2');
  await go('#manage'); R.bk2 = await download('[data-act="proj-export"]', D + 'out/시연_최종상태_백업.json');
  R.errors = errs; R.overflow = await p.evaluate(() => document.documentElement.scrollWidth - document.documentElement.clientWidth);
  fs.writeFileSync(D + 'walk.json', JSON.stringify(R, null, 1)); console.log(JSON.stringify(R, null, 1));
  await b.close();
})().catch(e => { console.error('FAIL', e); process.exit(1); });
