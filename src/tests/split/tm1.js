// 여러 파일·시트 합치기: 옵션별 2·3분할, 공구별, 시트 합치기, 동·타입 추정, 2차 분할 파일로 '바뀐 내용만 반영', 1차+2차 충돌(아래쪽 우선)
const { chromium, devices } = require('playwright'); const fs = require('fs'), path = require('path');
const T = '../t/', D = '../big/', R = {};
const seed = fs.readFileSync(fs.existsSync(T + 'seed.json') ? T + 'seed.json' : T + 'seed_demo.json', 'utf8'), EXP = JSON.parse(fs.readFileSync(D + 'expect.json', 'utf8'));
const MIME = 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet';
const F = f => ({name: path.basename(f), mimeType: MIME, buffer: fs.readFileSync(f)});
const F1 = D + '더미_형별계약내역_테스트단지K_1차.xlsx', F2 = D + '더미_형별계약내역_테스트단지K_2차.xlsx';
const ND = v => String(v ?? '').replace(/^(\d{4})\/(\d{2})\/(\d{2})$/, '$1-$2-$3'), NC = v => v == null ? v : String(v).replace(/^\d+\.\s*/, '');
const ONAMES = Object.keys(EXP.dump1['101-201'] ? EXP.dump1['101-201'].s : Object.values(EXP.dump1)[0].s);
function cmpDump(got, exp, keys, o = {}) {
  const bad = []; let n = 0; const only = o.opts ? new Set(o.opts) : null, fields = o.fields || ['t', 'n', 'cd', 'od', 'c', 'f'];
  for (const k of keys) {
    n++; const g = got[k], e = exp[k];
    if (!g) { bad.push([k, '세대 없음']); continue; }
    const diffs = [];
    for (const f of fields) if (ND(g[f]) !== ND(e[f])) diffs.push(`${f}: ${g[f]} ≠ ${e[f]}`);
    for (const f of ['s', 'p']) { const ks = new Set([...Object.keys(g[f] || {}), ...Object.keys(e[f] || {})].filter(x => !only || only.has(x))); for (const op of ks) if ((g[f] || {})[op] !== NC((e[f] || {})[op])) diffs.push(`${f}.${op}: ${(g[f] || {})[op]} ≠ ${(e[f] || {})[op]}`); }
    if (diffs.length) bad.push([k, diffs.slice(0, 4).join(' | ')]);
  }
  return {checked: n, bad: bad.length, sample: bad.slice(0, 6)};
}
const OPTNAMES = ['발코니 확장', '시스템 에어컨', '거실 아트월', '주방 특화(84A·84B 타입)', '주방 상판', '쿡탑', '전기용량 증설', '현관 중문', '드레스룸 시스템장(72·84C·101·125 타입)', '침실 붙박이장(101·125·147P 타입)', '욕실 특화', '바닥재', '스마트홈', '펜트하우스 테라스(147P 타입)'];
let browser; const errs = [];
async function fresh(dev) {
  const ctx = await browser.newContext(dev || {viewport: {width: 1440, height: 900}}); await ctx.route(/fonts\.(googleapis|gstatic)\.com/, r => r.abort());
  const page = await ctx.newPage(); page.on('pageerror', e => errs.push(e.message)); page.on('console', m => { if (m.type() === 'error' && !/ERR_FAILED/.test(m.text())) errs.push(m.text()); });
  await page.addInitScript('window.__seed=' + seed + ';'); await page.addInitScript({path: T + 'mock.js'});
  await page.goto(require('url').pathToFileURL(require('path').resolve('pagem.html')).href + '#manage'); await page.waitForTimeout(500);
  return page;
}
const dump = page => page.evaluate(() => { const {opts, meta, units, sel, chName} = window.__T(); const os = opts(), fl = meta().flags || [], out = {}; units().list.forEach(u => { const s = {}, p = {}; os.forEach(o => { const c = sel(u, o); if (c != null) s[o.name] = chName(o, c); if (u.p && u.p[o.id] != null) p[o.name] = chName(o, u.p[o.id]); }); const f = u.f ? ((fl.find(x => x.id === u.f) || {}).color || '?') : ''; out[u.d + '-' + u.h] = {t: u.t || '', n: u.n || '', cd: u.cd || '', od: u.od || '', c: u.c, s, p, f: String(f).toUpperCase()}; }); return out; });
const mergedInfo = page => page.evaluate(() => { const {S} = window.__T(), imp = S.mg.imp, r = imp.res, M = r && r.merged; return {multi: !!imp.multi, parts: imp.multi ? imp.parts.map(p => p.file) : [imp.file], units: r ? r.units.length : 0, options: r ? r.options.map(o => o.name) : [], flags: r ? r.flags.map(f => f.color + ' ' + f.label) : [], sum: M && M.sum, overlap: M && M.overlap, mixed: M && M.mixed, shared: M && M.shared.length, conflicts: M ? M.conflicts.length : 0, conflictSample: M ? M.conflicts.slice(0, 3) : [], notes: M ? M.notes : [], alerts: M ? M.alerts : [], pname: imp.pname, mode: imp.mode, file: imp.file}; });
async function waitMode(page) { await page.waitForSelector('input[name="impMode"]', {timeout: 150000}); await page.waitForTimeout(100); }
async function commitNew(page, name) {
  if (!(await page.$('#impNew:checked'))) await page.check('#impNew');
  await page.waitForSelector('#impName'); if (name) { await page.fill('#impName', name); await page.press('#impName', 'Tab'); }
  await page.click('[data-act="imp-commit"]'); await page.waitForTimeout(700);
  return page.$eval('#projSel', s => s.options[s.selectedIndex].text).catch(() => '?');
}
const panelText = page => page.$eval('.mg section.panel', e => e.innerText.replace(/\s+/g, ' ').trim());
(async () => {
  browser = await chromium.launch();
  const t0 = Date.now();
  // ── A. 옵션별 2분할 (1차) + 화면 조작 ──
  { const page = await fresh(); const A = 'opt2/테스트단지K_옵션A(구조·설비)_1차.xlsx', B = 'opt2/테스트단지K_옵션B(마감·특화)_1차.xlsx';
    await page.setInputFiles('#impFile', [F(A), F(B)]); await waitMode(page);
    R.A = {info: await mergedInfo(page), text: (await panelText(page)).slice(0, 700)};
    await page.screenshot({path: 'shots/A_multi.png', fullPage: false});
    // ↑ 로 순서 바꾸면 옵션 순서도 바뀜 → 다시 원래대로
    await page.click('[data-act="imp-part-up"][data-v="1"]'); await page.waitForTimeout(150); R.A.afterUp = (await mergedInfo(page)).options[0];
    await page.click('[data-act="imp-part-up"][data-v="1"]'); await page.waitForTimeout(150); R.A.afterUp2 = (await mergedInfo(page)).options[0];
    // 확인·수정 → 파일 하나 화면 → 돌아오기
    await page.click('[data-act="imp-part-edit"][data-v="0"]'); await page.waitForTimeout(150); R.A.editView = {back: !!(await page.$('[data-act="imp-part-back"]')), tag: await page.$eval('.mg section.panel .tag', e => e.textContent), table: !!(await page.$('.mg section.panel table.grid'))};
    await page.screenshot({path: 'shots/A_edit.png'});
    await page.click('[data-act="imp-part-back"] >> nth=0'); await page.waitForTimeout(150); R.A.backToMulti = !!(await page.$('.mparts'));
    // 빼기 → 파일 하나(단일) 화면 → '파일 더 합치기'로 다시 합침
    await page.click('[data-act="imp-part-del"][data-v="1"]'); await page.waitForTimeout(150);
    R.A.afterDel = {multi: !!(await page.$('.mparts')), more: !!(await page.$('#dropMore input[data-ch="imp-more"]')), units: (await mergedInfo(page)).units};
    await page.setInputFiles('#dropMore input[data-ch="imp-more"]', [F(B)]); await waitMode(page);
    const i2 = await mergedInfo(page); R.A.reMerged = {multi: i2.multi, parts: i2.parts, units: i2.units, options: i2.options.length};
    // 같은 파일 다시 추가 → 제외
    await page.setInputFiles('#dropMore input[data-ch="imp-more"]', [F(B)]); await waitMode(page);
    R.A.dupSkip = {parts: (await mergedInfo(page)).parts.length, hint: await page.$$eval('.mg section.panel .hint', e => e.map(x => x.textContent).filter(t => t.includes('제외')))};
    R.A.project = await commitNew(page, '');
    const d = await dump(page); R.A.optOrder = await page.evaluate(() => window.__T().opts().map(o => o.name));
    R.A.optOrderOK = JSON.stringify(R.A.optOrder) === JSON.stringify(OPTNAMES);
    R.A.check = cmpDump(d, EXP.dump1, Object.keys(EXP.dump1)); R.A.units = Object.keys(d).length;
    R.A.flags = await page.evaluate(() => (window.__T().meta().flags || []).map(f => f.label + ' ' + f.color));
    R.A.source = await page.evaluate(() => window.__T().meta().source);
    await page.context().close(); }
  // ── B. 옵션별 3분할 ──
  { const page = await fresh(); await page.setInputFiles('#impFile', [1, 2, 3].map(k => F(`opt3/테스트단지K_옵션${k}.xlsx`))); await waitMode(page);
    R.B = {info: await mergedInfo(page)}; R.B.project = await commitNew(page, '3분할'); const d = await dump(page); R.B.check = cmpDump(d, EXP.dump1, Object.keys(EXP.dump1)); R.B.units = Object.keys(d).length; await page.context().close(); }
  // ── C. 공구별 2파일 ──
  { const page = await fresh(); await page.setInputFiles('#impFile', [F('gong/테스트단지K_1공구.xlsx'), F('gong/테스트단지K_2공구.xlsx')]); await waitMode(page);
    R.C = {info: await mergedInfo(page), text: (await panelText(page)).match(/합친 결과.{0,160}/)?.[0]}; R.C.project = await commitNew(page, '공구'); const d = await dump(page); R.C.check = cmpDump(d, EXP.dump1, Object.keys(EXP.dump1)); R.C.units = Object.keys(d).length; await page.context().close(); }
  // ── D. 한 파일 안의 시트 합치기: 1공구 시트로 바꾼 뒤 2공구 시트 추가 ──
  { const page = await fresh(); await page.setInputFiles('#impFile', F(F1)); await waitMode(page);
    const opts = await page.$$eval('#impSheet option', os => os.map(o => [o.value, o.textContent]));
    const v1 = opts.find(o => o[1].includes('(1공구)'))[0], v2 = opts.find(o => o[1].includes('(2공구)'))[0];
    await page.selectOption('#impSheet', v1); await page.waitForTimeout(200);
    await page.click('[data-act="imp-sh-toggle"]'); await page.waitForTimeout(100);
    R.D = {list: await page.$$eval('input[data-ch="imp-shsel"]', es => es.map(e => e.parentElement.textContent.replace(/\s+/g, ' ').trim()))};
    await page.screenshot({path: 'shots/D_sheets.png'});
    await page.check(`#shs${v2}`); await page.waitForTimeout(100); await page.click('[data-act="imp-sheets-merge"]'); await waitMode(page);
    R.D.info = await mergedInfo(page); R.D.project = await commitNew(page, ''); R.D.source = await page.evaluate(() => window.__T().meta().source);
    const d = await dump(page); R.D.check = cmpDump(d, EXP.dump1, Object.keys(EXP.dump1)); R.D.units = Object.keys(d).length; await page.context().close(); }
  const sub3 = Object.keys(EXP.dump1).filter(k => /^10[12]-/.test(k)), O3 = OPTNAMES.slice(0, 3);
  // ── E. 동별 시트(동 열 없음) → 시트 이름으로 동 추정 ──
  { const page = await fresh(); await page.setInputFiles('#impFile', F('sheets/테스트단지K_동별시트.xlsx')); await waitMode(page);
    const autoE = await page.evaluate(() => !!window.__T().S.mg.imp.multi);   // v1.4.6부터 동별 시트는 자동으로 합침
    if (!autoE) { await page.click('[data-act="imp-sh-toggle"]'); await page.waitForTimeout(100);
      await page.check('input[data-ch="imp-shsel"]:not([disabled])'); await page.waitForTimeout(100); await page.click('[data-act="imp-sheets-merge"]'); await waitMode(page); }
    R.E = {info: await mergedInfo(page), auto: autoE}; R.E.project = await commitNew(page, '동별');
    const d = await dump(page); R.E.units = Object.keys(d).length; R.E.expected = sub3.length; R.E.check = cmpDump(d, EXP.dump1, sub3, {opts: O3, fields: ['t', 'n', 'cd', 'od', 'c']}); await page.context().close(); }
  // ── F. 동별 파일 2개(동 열 없음, 파일 이름에 동 번호) ──
  { const page = await fresh(); await page.setInputFiles('#impFile', [F('nodong/테스트단지K_101동.xlsx'), F('nodong/테스트단지K_102동.xlsx')]); await waitMode(page);
    R.F = {info: await mergedInfo(page)}; R.F.project = await commitNew(page, '동별파일');
    const d = await dump(page); R.F.units = Object.keys(d).length; R.F.check = cmpDump(d, EXP.dump1, sub3, {opts: O3, fields: ['t', 'n', 'cd', 'od', 'c']}); await page.context().close(); }
  // ── G. 동 번호가 어디에도 없는 파일 2개 → 경고 ──
  { const page = await fresh(); await page.setInputFiles('#impFile', [F('nodong/자료_가.xlsx'), F('nodong/자료_나.xlsx')]); await waitMode(page);
    R.G = {info: await mergedInfo(page), warnbox: await page.$$eval('.mg .warnbox', e => e.map(x => x.textContent.slice(0, 90)))}; await page.context().close(); }
  // ── H. 타입별 시트(형 열 없음) → 시트 이름으로 타입 ──
  { const page = await fresh(); await page.setInputFiles('#impFile', F('sheets/테스트단지K_타입별시트.xlsx')); await waitMode(page);
    const autoH = await page.evaluate(() => !!window.__T().S.mg.imp.multi);   // 타입별 시트도 자동으로 합침
    if (!autoH) { await page.click('[data-act="imp-sh-toggle"]'); await page.waitForTimeout(100); await page.check('input[data-ch="imp-shsel"]:not([disabled])'); await page.click('[data-act="imp-sheets-merge"]'); await waitMode(page); }
    R.H = {info: await mergedInfo(page), auto: autoH}; R.H.project = await commitNew(page, '타입별');
    const keys = Object.keys(EXP.dump1).filter(k => ['84A', '59B'].includes(EXP.dump1[k].t)), d = await dump(page);
    R.H.units = Object.keys(d).length; R.H.expected = keys.length; R.H.check = cmpDump(d, EXP.dump1, keys, {opts: [OPTNAMES[0], OPTNAMES[5]], fields: ['t', 'n', 'c']}); await page.context().close(); }
  // ── I. 1차(한 파일)로 단지 → 2차 옵션별 분할 2파일로 '바뀐 내용만 반영' ──
  { const page = await fresh(); await page.setInputFiles('#impFile', F(F1)); await waitMode(page); await commitNew(page, '테스트 단지 K');
    await page.click('a[data-tab="manage"]'); await page.waitForTimeout(300);
    await page.setInputFiles('#impFile', [F('opt2/테스트단지K_옵션A(구조·설비)_2차.xlsx'), F('opt2/테스트단지K_옵션B(마감·특화)_2차.xlsx')]); await waitMode(page);
    R.I = {defaultMode: await page.$eval('input[name="impMode"]:checked', e => e.value)};
    if (R.I.defaultMode !== 'update') await page.check('#impUpd');
    await page.waitForSelector('.diffbox', {timeout: 60000});
    R.I.sums = (await page.textContent('.dsums')).replace(/\s+/g, ' ').trim();
    R.I.expectedSums = `바뀐 항목 ${EXP.v2.nItems}건 · ${EXP.v2.nUnits}세대 / 새 세대 ${EXP.v2.adds.length} / 새 자료에 없는 세대 ${EXP.v2.removed.length}`;
    await page.screenshot({path: 'shots/I_diff.png'});
    await page.click('[data-act="diff-apply"]'); await page.waitForTimeout(900);
    const d = await dump(page); R.I.check = cmpDump(d, EXP.dump2, Object.keys(EXP.dump2)); R.I.units = Object.keys(d).length;
    R.I.log = await page.evaluate(() => (window.__T().S.log || []).slice(-1).map(x => x.label || x));
    await page.context().close(); }
  // ── J. 1차 + 2차 전체 파일을 함께 합침 → 충돌은 아래쪽(2차) 우선 + '거의 같음' 경고 ──
  { const page = await fresh(); await page.setInputFiles('#impFile', [F(F1), F(F2)]); await waitMode(page);
    R.J = {info: await mergedInfo(page)};
    let exp = 0; for (const k of Object.keys(EXP.dump1)) { const a = EXP.dump1[k], b = EXP.dump2[k]; if (!b) continue; for (const o of Object.keys(b.s)) if (a.s[o] != null && a.s[o] !== b.s[o]) exp++; if (a.n !== b.n) exp++; if (a.t !== b.t) exp++; }
    R.J.expectedConflicts = exp; R.J.warnbox = await page.$$eval('.mg .warnbox', e => e.map(x => x.textContent.slice(0, 80)));
    await page.screenshot({path: 'shots/J_conflicts.png'});
    R.J.project = await commitNew(page, '1차+2차'); const d = await dump(page);
    R.J.check2 = cmpDump(d, EXP.dump2, Object.keys(EXP.dump2)); R.J.removedKept = EXP.v2.removed.map(k => !!d[k]); R.J.units = Object.keys(d).length;
    await page.context().close(); }
  // ── K. 끌어다 놓기: 빈 화면에 CSV 2개 → 합침, 이어서 1개 더 놓기 ──
  { const page = await fresh();
    const drop = (sel, files) => page.evaluate(([sel, files]) => { const dt = new DataTransfer(); files.forEach(([n, t]) => dt.items.add(new File([t], n, {type: 'text/csv'}))); const el = document.querySelector(sel); el.dispatchEvent(new DragEvent('dragover', {bubbles: true, cancelable: true, dataTransfer: dt})); el.dispatchEvent(new DragEvent('drop', {bubbles: true, cancelable: true, dataTransfer: dt})); }, [sel, files]);
    await drop('#drop', [['쿡탑.csv', '동,호,쿡탑\n101,1501,인덕션\n101,1502,가스\n'], ['중문.csv', '동,호,중문\n101,1501,슬라이딩\n101,1503,스윙\n']]); await waitMode(page);
    R.K = {first: await mergedInfo(page)};
    await drop('#dropMore', [['메모.csv', '동,호,욕실\n101,1503,고급형\n102,201,기본형\n']]); await waitMode(page);
    R.K.second = await mergedInfo(page); await page.context().close(); }
  // ── L. 휴대폰 화면 ──
  for (const [nm, dev] of [['pixel', devices['Pixel 7']], ['iphone', devices['iPhone 13']]]) {
    const page = await fresh(dev); await page.setInputFiles('#impFile', [F('opt2/테스트단지K_옵션A(구조·설비)_1차.xlsx'), F('opt2/테스트단지K_옵션B(마감·특화)_1차.xlsx')]); await waitMode(page);
    await page.$eval('.mparts', e => e.scrollIntoView({block: 'start'})); await page.evaluate(() => window.scrollBy(0, -60)); await page.waitForTimeout(200);
    await page.screenshot({path: `shots/L_${nm}.png`});
    R['L_' + nm] = await page.evaluate(() => ({sw: document.documentElement.scrollWidth, cw: document.documentElement.clientWidth, partW: [...document.querySelectorAll('.mpart')].map(e => Math.round(e.getBoundingClientRect().right))}));
    await page.click('[data-act="imp-part-del"][data-v="1"]'); await page.waitForTimeout(200); await page.evaluate(() => window.scrollTo(0, 0));
    await page.$eval('#dropMore', e => e.scrollIntoView({block: 'center'})); await page.screenshot({path: `shots/L_${nm}_single.png`});
    await page.context().close();
  }
  R.ms = Date.now() - t0; R.errors = errs;
  fs.writeFileSync('tm1.json', JSON.stringify(R, null, 1)); console.log(JSON.stringify(R, null, 1).slice(0, 14000));
  await browser.close();
})().catch(e => { console.error('FAIL', e); process.exit(1); });
