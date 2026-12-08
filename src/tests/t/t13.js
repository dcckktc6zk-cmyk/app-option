// 대형 더미(테스트 단지 K) 1차 → 새 단지, 2차 → 바뀐 내용만 반영, 연계 위반 조건 검색, 되돌리기 검증
const { chromium } = require('playwright'); const fs = require('fs');
const seed = fs.readFileSync(fs.existsSync('seed.json') ? 'seed.json' : 'seed_demo.json', 'utf8'), D = '../big/', R = {};
const EXP = JSON.parse(fs.readFileSync(D + 'expect.json', 'utf8'));
const MIME = 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet';
const F = f => ({name: f.split('/').pop(), mimeType: MIME, buffer: fs.readFileSync(f)});
const F1 = D + '더미_형별계약내역_테스트단지K_1차.xlsx', F2 = D + '더미_형별계약내역_테스트단지K_2차.xlsx';
fs.mkdirSync(D + 'shots', {recursive: true});
const ND = v => String(v ?? '').replace(/^(\d{4})\/(\d{2})\/(\d{2})$/, '$1-$2-$3'), NC = v => v == null ? v : String(v).replace(/^\d+\.\s*/, '');
const cmpDump = (got, exp, keys) => {
  const bad = []; let n = 0;
  for (const k of keys) {
    n++; const g = got[k], e = exp[k];
    if (!g) { bad.push([k, '세대 없음']); continue; }
    const diffs = [];
    for (const f of ['t', 'n', 'cd', 'od', 'c', 'f']) if (ND(g[f]) !== ND(e[f])) diffs.push(`${f}: ${g[f]} ≠ ${e[f]}`);
    for (const f of ['s', 'p']) { const ks = new Set([...Object.keys(g[f] || {}), ...Object.keys(e[f] || {})]); for (const o of ks) if ((g[f] || {})[o] !== NC((e[f] || {})[o])) diffs.push(`${f}.${o}: ${(g[f] || {})[o]} ≠ ${(e[f] || {})[o]}`); }
    if (diffs.length) bad.push([k, diffs.slice(0, 4).join(' | ')]);
  }
  return {checked: n, bad: bad.length, sample: bad.slice(0, 8)};
};
(async () => {
  const b = await chromium.launch(); const errs = [];
  const ctx = await b.newContext({viewport: {width: 1440, height: 900}}); await ctx.route(/fonts\.(googleapis|gstatic)\.com/, r => r.abort());
  const page = await ctx.newPage(); page.on('pageerror', e => errs.push(e.message)); page.on('console', m => { if (m.type() === 'error' && !/ERR_FAILED/.test(m.text())) errs.push(m.text()); });
  await page.addInitScript('window.__seed=' + seed + ';'); await page.addInitScript({path: 'mock.js'});
  await page.goto(require('url').pathToFileURL(require('path').resolve('page13.html')).href + '#manage'); await page.waitForTimeout(600);
  const txt = async sel => (await page.textContent(sel)).replace(/\s+/g, ' ').trim();
  const dump = () => page.evaluate(() => { const {S, opts, meta, units, sel, chName, baseId, overlapRatio, optMatchRate, getDiff, diffItems, ukey} = window.__T(); const os = opts(), fl = meta().flags || [], out = {}; units().list.forEach(u => { const s = {}, p = {}; os.forEach(o => { const c = sel(u, o); if (c != null) s[o.name] = chName(o, c); if (u.p && u.p[o.id] != null) p[o.name] = chName(o, u.p[o.id]); }); const f = u.f ? ((fl.find(x => x.id === u.f) || {}).color || '?') : ''; out[u.d + '-' + u.h] = {t: u.t || '', n: u.n || '', cd: u.cd || '', od: u.od || '', c: u.c, s, p, f: String(f).toUpperCase()}; }); return out; });
  // ── 1차: 현재 단지(실제 단지 또는 가상 단지)가 열린 상태에서 올림 ──
  let t0 = Date.now();
  await page.setInputFiles('#impFile', F(F1)); await page.waitForSelector('input[name="impMode"]', {timeout: 90000});
  R.v1 = {readMs: Date.now() - t0, sheet: await page.$eval('#impSheet', s => s.options[s.selectedIndex].text).catch(() => null),
    recog: (await txt('.steps')).match(/인식 결과.{0,80}?(?=옵션 항목)/)?.[0], defaultMode: await page.$eval('input[name="impMode"]:checked', e => e.value),
    overlap: await page.evaluate(() => { const {S, opts, meta, units, sel, chName, baseId, overlapRatio, optMatchRate, getDiff, diffItems, ukey} = window.__T(); return Math.round(overlapRatio(S.mg.imp.res) * 100); }), optMatch: await page.evaluate(() => { const {S, opts, meta, units, sel, chName, baseId, overlapRatio, optMatchRate, getDiff, diffItems, ukey} = window.__T(); return Math.round(optMatchRate(S.mg.imp.res) * 100); }),
    options: await page.$$eval('.steps table tbody tr', trs => trs.map(tr => tr.textContent.replace(/\s+/g, ' ').trim())), warn: await page.$$eval('.steps ul li', e => e.map(x => x.textContent)).catch(() => [])};
  await page.screenshot({path: D + 'shots/1_recog.png'});
  if (R.v1.defaultMode !== 'new') await page.check('#impNew');
  await page.waitForSelector('#impName'); await page.fill('#impName', '테스트 단지 K'); await page.press('#impName', 'Tab');
  t0 = Date.now(); await page.click('[data-act="imp-commit"]'); await page.waitForTimeout(800);
  R.v1.commitMs = Date.now() - t0; R.v1.project = await page.$eval('#projSel', s => s.options[s.selectedIndex].text); R.v1.stats = await txt('.stats').catch(() => '');
  R.v1.flags = await page.evaluate(() => { const {S, opts, meta, units, sel, chName, baseId, overlapRatio, optMatchRate, getDiff, diffItems, ukey} = window.__T(); return (meta().flags || []).map(f => f.label + ' ' + f.color); });
  R.v1.optNames = await page.evaluate(() => { const {S, opts, meta, units, sel, chName, baseId, overlapRatio, optMatchRate, getDiff, diffItems, ukey} = window.__T(); return opts().map(o => o.name + ' [' + o.choices.map(c => c.name + (c.b ? '(기본)' : '')).join(', ') + ']'); });
  const d1 = await dump(); R.v1.units = Object.keys(d1).length;
  R.v1.check = cmpDump(d1, EXP.dump1, Object.keys(EXP.dump1));
  R.v1.extraKeys = Object.keys(d1).filter(k => !EXP.dump1[k]).slice(0, 5);
  // 타입별 집계 (사이트 계산) vs 집계표 시트
  const siteCounts = await page.evaluate(() => { const {S, opts, meta, units, sel, chName, baseId, overlapRatio, optMatchRate, getDiff, diffItems, ukey} = window.__T(); const out = {}, os = opts(); units().list.forEach(u => { for (const t of [u.t, '합계']) { const r = out[t] = out[t] || {세대: 0, 체결: 0}; r.세대++; if (u.c === 1) r.체결++; os.forEach(o => { const c = sel(u, o); if (c != null && c !== baseId(o) && u.c === 1) { const k = o.name + '|' + chName(o, c); r[k] = (r[k] || 0) + 1; } }); } }); return out; });
  const cmpCounts = (got, exp) => { const bad = []; for (const [t, rec] of Object.entries(exp)) for (const [k0, v] of Object.entries(rec)) { const k = k0.includes('|') ? k0.split('|')[0] + '|' + NC(k0.split('|')[1]) : k0; if ((got[t] || {})[k] !== v && !(v === 0 && !(got[t] || {})[k])) bad.push(`${t} ${k}: 사이트 ${(got[t] || {})[k] || 0} / 시트 ${v}`); } return bad; };
  R.v1.countsBad = cmpCounts(siteCounts, EXP.v1.counts);
  // 연계 규칙 위반 찾기 (조건 검색과 같은 조건)
  R.v1.viol = await page.evaluate(() => { const {S, opts, meta, units, sel, chName, baseId, overlapRatio, optMatchRate, getDiff, diffItems, ukey} = window.__T(); const os = opts(), by = n => os.find(o => o.name.startsWith(n)), ch = (o, n) => o.choices.find(c => c.name.includes(n)).id;
    const bal = by('발코니'), air = by('시스템 에어컨'), cook = by('쿡탑'), el = by('전기용량');
    const L = units().list; return {air: L.filter(u => sel(u, bal) === ch(bal, '비확장') && sel(u, air) === ch(air, '전실')).map(ukey), ind: L.filter(u => sel(u, cook) === ch(cook, '4구') && sel(u, el) === ch(el, '미신청')).map(ukey)}; });
  R.v1.violExpected = EXP.v1.viol.map(v => v[0]);
  // 화면 확인: 현황, 세대별, 비교(조건)
  await page.click('a[data-tab="overview"]'); await page.waitForTimeout(400); await page.screenshot({path: D + 'shots/2_overview.png'});
  await page.click('a[data-tab="units"]'); await page.waitForTimeout(400); await page.screenshot({path: D + 'shots/3_units.png'});
  // 조건 검색 UI: 발코니 확장=비확장 + 시스템 에어컨=전실(5대)
  const ids = await page.evaluate(() => { const {S, opts, meta, units, sel, chName, baseId, overlapRatio, optMatchRate, getDiff, diffItems, ukey} = window.__T(); const os = opts(), by = n => os.find(o => o.name.startsWith(n)), ch = (o, n) => o.choices.find(c => c.name.includes(n)).id; const bal = by('발코니'), air = by('시스템 에어컨'); return {bal: bal.id, nb: ch(bal, '비확장'), air: air.id, jeon: ch(air, '전실')}; });
  await page.click('a[data-tab="compare"]'); await page.waitForTimeout(400);
  try {
    await page.click('[data-act="cmp-fd-all"]'); await page.waitForTimeout(150);
    await page.click('[data-act="cond-add"]'); await page.selectOption('#cdO0', ids.bal); await page.waitForTimeout(80); await page.click(`[data-act="cond-c"][data-i="0"][data-v="${ids.nb}"]`);
    await page.click('[data-act="cond-add"]'); await page.selectOption('#cdO1', ids.air); await page.waitForTimeout(80); await page.click(`[data-act="cond-c"][data-i="1"][data-v="${ids.jeon}"]`);
    await page.waitForTimeout(300); R.v1.condUI = (await page.textContent('.cmp-top .panel .row .muted.num').catch(() => '')).trim();
    await page.screenshot({path: D + 'shots/4_cond.png'});
  } catch (e) { R.v1.condUIerr = e.message.slice(0, 200); }
  // ── 2차: 바뀐 내용만 반영 ──
  await page.click('a[data-tab="manage"]'); await page.waitForTimeout(300);
  t0 = Date.now(); await page.setInputFiles('#impFile', F(F2)); await page.waitForSelector('input[name="impMode"]', {timeout: 90000});
  R.v2 = {readMs: Date.now() - t0, defaultMode: await page.$eval('input[name="impMode"]:checked', e => e.value)};
  if (R.v2.defaultMode !== 'update') await page.check('#impUpd');
  await page.waitForSelector('.diffbox', {timeout: 60000});
  R.v2.sums = await txt('.dsums'); R.v2.hints = await page.$$eval('.diffbox .hint, .diffbox .err', e => e.map(x => x.textContent.trim()));
  R.v2.expectedSums = `바뀐 항목 ${EXP.v2.nItems}건 · ${EXP.v2.nUnits}세대 / 새 세대 ${EXP.v2.adds.length} / 새 자료에 없는 세대 ${EXP.v2.removed.length}`;
  const items = await page.evaluate(() => { const {S, opts, meta, units, sel, chName, baseId, overlapRatio, optMatchRate, getDiff, diffItems, ukey} = window.__T(); const df = getDiff(S.mg.imp); return {items: diffItems(df, S.mg.imp), added: df.added.map(nu => nu.d + '-' + nu.h), missing: df.missing.map(ukey)}; });
  const norm = it => it.join('|');
  const expItems = EXP.v2.items.map(x => [x[0], x[2], x[1] === 'flag' ? '' : NC(ND(x[3])), x[1] === 'flag' ? '' : NC(ND(x[4]))]);
  const gotItems = items.items.map(x => [x[0], x[1], x[1] === '색상 표시' ? '' : x[2], x[1] === '색상 표시' ? '' : x[3]]);
  const gs = new Set(gotItems.map(norm)), es = new Set(expItems.map(norm));
  R.v2.itemCheck = {got: gotItems.length, exp: expItems.length, missingInSite: expItems.filter(x => !gs.has(norm(x))).slice(0, 6), extraInSite: gotItems.filter(x => !es.has(norm(x))).slice(0, 6)};
  R.v2.added = [items.added.sort().join(','), EXP.v2.adds.map(a => a[0]).sort().join(',')]; R.v2.missing = [items.missing.sort().join(','), EXP.v2.removed.sort().join(',')];
  R.v2.flagRows = items.items.filter(x => x[1] === '색상 표시').slice(0, 3);
  await page.screenshot({path: D + 'shots/5_diff.png'});
  await page.$eval('.diffbox', e => e.scrollIntoView()); await page.screenshot({path: D + 'shots/5b_diff.png'});
  t0 = Date.now(); await page.click('[data-act="diff-apply"]'); await page.waitForTimeout(800); R.v2.applyMs = Date.now() - t0;
  R.v2.hash = await page.evaluate(() => location.hash);
  await page.screenshot({path: D + 'shots/6_history.png'});
  const d2 = await dump(); R.v2.units = Object.keys(d2).length;
  R.v2.check = cmpDump(d2, EXP.dump2, Object.keys(EXP.dump2));
  R.v2.removedKept = EXP.v2.removed.map(k => !!d2[k]);
  R.v2.flags = await page.evaluate(() => { const {S, opts, meta, units, sel, chName, baseId, overlapRatio, optMatchRate, getDiff, diffItems, ukey} = window.__T(); return (meta().flags || []).map(f => f.label + ' ' + f.color); });
  R.v2.newlyP = EXP.v2.newly.slice(0, 3).map(k => d2[k] && d2[k].p);
  // 되돌리기
  await page.click('h1'); await page.keyboard.press('Control+z'); await page.waitForTimeout(800);
  const d3 = await dump(); R.undo = {units: Object.keys(d3).length, check: cmpDump(d3, EXP.dump1, Object.keys(EXP.dump1))};
  R.errors = errs;
  fs.writeFileSync(D + 't13.json', JSON.stringify(R, null, 1)); console.log(JSON.stringify(R, null, 1).slice(0, 9000));
  await b.close();
})();
