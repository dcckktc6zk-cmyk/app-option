// 옵션 파일을 나중에 따로 추가: A로 단지 → B만 '바뀐 내용만 반영'(새 옵션 추가) → 14개 옵션 모두 정답과 같은지
const { chromium } = require('playwright'); const fs = require('fs'), path = require('path');
const T = '../t/', D = '../big/', R = {};
const seed = fs.readFileSync(fs.existsSync(T + 'seed.json') ? T + 'seed.json' : T + 'seed_demo.json', 'utf8'), EXP = JSON.parse(fs.readFileSync(D + 'expect.json', 'utf8'));
const F = f => ({name: path.basename(f), mimeType: 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet', buffer: fs.readFileSync(f)});
const ND = v => String(v ?? '').replace(/^(\d{4})\/(\d{2})\/(\d{2})$/, '$1-$2-$3'), NC = v => v == null ? v : String(v).replace(/^\d+\.\s*/, '');
function cmpDump(got, exp, keys) { const bad = []; for (const k of keys) { const g = got[k], e = exp[k]; if (!g) { bad.push([k, '없음']); continue; } const d = []; for (const f of ['t', 'n', 'cd', 'od', 'c', 'f']) if (ND(g[f]) !== ND(e[f])) d.push(`${f}: ${g[f]} ≠ ${e[f]}`); for (const f of ['s', 'p']) { const ks = new Set([...Object.keys(g[f] || {}), ...Object.keys(e[f] || {})]); for (const o of ks) if ((g[f] || {})[o] !== NC((e[f] || {})[o])) d.push(`${f}.${o}: ${(g[f] || {})[o]} ≠ ${(e[f] || {})[o]}`); } if (d.length) bad.push([k, d.slice(0, 3).join(' | ')]); } return {checked: keys.length, bad: bad.length, sample: bad.slice(0, 5)}; }
(async () => {
  const b = await chromium.launch(), errs = [];
  const ctx = await b.newContext({viewport: {width: 1440, height: 900}}); await ctx.route(/fonts\.(googleapis|gstatic)\.com/, r => r.abort());
  const page = await ctx.newPage(); page.on('pageerror', e => errs.push(e.message)); page.on('console', m => { if (m.type() === 'error' && !/ERR_FAILED/.test(m.text())) errs.push(m.text()); });
  await page.addInitScript('window.__seed=' + seed + ';'); await page.addInitScript({path: T + 'mock.js'});
  await page.goto(require('url').pathToFileURL(require('path').resolve('pagem.html')).href + '#manage'); await page.waitForTimeout(500);
  const dump = () => page.evaluate(() => { const {opts, meta, units, sel, chName} = window.__T(); const os = opts(), fl = meta().flags || [], out = {}; units().list.forEach(u => { const s = {}, p = {}; os.forEach(o => { const c = sel(u, o); if (c != null) s[o.name] = chName(o, c); if (u.p && u.p[o.id] != null) p[o.name] = chName(o, u.p[o.id]); }); const f = u.f ? ((fl.find(x => x.id === u.f) || {}).color || '?') : ''; out[u.d + '-' + u.h] = {t: u.t || '', n: u.n || '', cd: u.cd || '', od: u.od || '', c: u.c, s, p, f: String(f).toUpperCase()}; }); return out; });
  await page.setInputFiles('#impFile', F('opt2/테스트단지K_옵션A(구조·설비)_1차.xlsx')); await page.waitForSelector('input[name="impMode"]', {timeout: 120000});
  if (!(await page.$('#impNew:checked'))) await page.check('#impNew'); await page.fill('#impName', '테스트 단지 K'); await page.press('#impName', 'Tab');
  await page.click('[data-act="imp-commit"]'); await page.waitForTimeout(700);
  R.afterA = await page.evaluate(() => window.__T().opts().length);
  await page.click('a[data-tab="manage"]'); await page.waitForTimeout(300);
  await page.setInputFiles('#impFile', F('opt2/테스트단지K_옵션B(마감·특화)_1차.xlsx')); await page.waitForSelector('input[name="impMode"]', {timeout: 120000});
  R.defaultMode = await page.$eval('input[name="impMode"]:checked', e => e.value); R.modeHint = await page.$$eval('.mrad ~ p.hint', e => e.map(x => x.textContent.slice(0, 120)));
  await page.check('#impUpd'); await page.waitForSelector('.diffbox', {timeout: 60000});
  R.sums = (await page.textContent('.dsums')).replace(/\s+/g, ' ').trim();
  R.diffMsgs = await page.$$eval('.diffbox .err, .diffbox .hint, .diffbox label.row', e => e.map(x => x.textContent.replace(/\s+/g, ' ').trim().slice(0, 160)));
  await page.$eval('.diffbox', e => e.scrollIntoView()); await page.screenshot({path: 'shots/M_addlater.png'});
  const t0 = Date.now(); await page.click('[data-act="diff-apply"]'); await page.waitForTimeout(1200); R.applyMs = Date.now() - t0;
  R.opts = await page.evaluate(() => window.__T().opts().map(o => o.name));
  const d = await dump(); R.check = cmpDump(d, EXP.dump1, Object.keys(EXP.dump1));
  R.logs = await page.evaluate(() => { const L = Object.values(window.__T().S.logs || {}); return L.filter(x => /새 자료 반영/.test(x.label)).map(x => [x.label, x.items.length, x.part || 0]); });
  await page.click('h1'); await page.keyboard.press('Control+z'); await page.waitForTimeout(900);
  R.afterUndo = await page.evaluate(() => window.__T().opts().length);
  R.errors = errs; console.log(JSON.stringify(R, null, 1)); await b.close();
})().catch(e => { console.error('FAIL', e); process.exit(1); });
