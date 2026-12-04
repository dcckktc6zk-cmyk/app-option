// 기준: 6개 모두 SAME. 같은 자료의 .xlsx와 .xls(LibreOffice 변환)를 각각 가져와 인식 결과가 같은지 비교
const { chromium } = require('playwright'); const fs = require('fs');
const SP = require('path').resolve(__dirname, '..') + '/', X = __dirname + '/';
// 비교할 짝: .xlsx는 패키지에 이미 있는 원본, .xls는 LibreOffice로 바꾼 것 (xls/)
const PAIRS = {"big1": "../big/더미_형별계약내역_테스트단지K_1차.xlsx", "big2": "../big/더미_형별계약내역_테스트단지K_2차.xlsx", "demo1": "../../demo/out/데모센트럴자이 가전 계약현황_261020.xlsx", "demo2": "../../demo/out/데모센트럴자이 가전 계약현황_261120.xlsx", "demo3": "../../demo/out/데모센트럴자이 조합 유상옵션 계약현황_261020.xlsx", "demo4": "../../demo/out/데모센트럴자이 조합 유상옵션 계약현황_261120.xlsx"};
const PAGE = SP + 'split/pagem.html', names = (process.argv[2] || Object.keys(PAIRS).join(',')).split(',');
const sleep = ms => new Promise(r => setTimeout(r, ms));
(async () => {
  const b = await chromium.launch(), out = {};
  const load = async file => {
    const ctx = await b.newContext(), p = await ctx.newPage(), errs = [];
    p.on('pageerror', e => errs.push(e.message));
    await p.addInitScript('window.__seed={};'); await p.addInitScript({path: SP + 't/mock.js'});
    await p.goto(require('url').pathToFileURL(PAGE).href + '#manage'); await sleep(300);
    const t0 = Date.now();
    await p.setInputFiles('#impFile', {name: require('path').basename(file), mimeType: 'application/octet-stream', buffer: fs.readFileSync(X + file)});
    await Promise.race([p.waitForSelector('input[name="impMode"]', {timeout: 120000}), p.waitForSelector('.mg .err', {timeout: 120000})]).catch(() => {});
    const ms = Date.now() - t0;
    const d = await p.evaluate(() => {
      const {S} = window.__T(), imp = S.mg.imp || {}, res = imp.res; if (!res) return {err: imp.fatal || imp.err || 'no result'};
      const O = res.options.map(o => ({id: o.id, name: o.name, ch: Object.fromEntries(o.choices.map(c => [c.id, c.name]))}));
      const fl = Object.fromEntries((res.flags || []).map(f => [f.id, f.label]));
      const units = {}; res.units.forEach(u => { const s = {}; O.forEach(o => { if (u.s[o.id] != null) s[o.name] = o.ch[u.s[o.id]]; }); units[u.d + '-' + u.h] = {t: u.t || '', n: u.n || '', c: u.c, cd: u.cd || '', od: u.od || '', m: u.m || '', f: u.f ? fl[u.f] : '', s}; });
      return {sheet: imp.multi ? '(합침) ' + imp.file : imp.sheets[imp.si].name, opts: O.map(o => o.name + '[' + Object.values(o.ch).join('/') + ']'), flags: (res.flags || []).map(f => f.label), units, nUnits: res.units.length, warn: (res.warn || []).length};
    });
    d.ms = ms; d.errs = errs; await ctx.close(); return d;
  };
  for (const n of names) {
    const A = await load(PAIRS[n]), B = await load('xls/' + n + '.xls'), diff = [];
    if (A.err || B.err) { out[n] = {errA: A.err, errB: B.err}; console.log('FAIL', n, A.err, '|', B.err); continue; }
    if (JSON.stringify(A.opts) !== JSON.stringify(B.opts)) diff.push(['options', A.opts.length, B.opts.length, A.opts.filter(x => !B.opts.includes(x)).slice(0, 3), B.opts.filter(x => !A.opts.includes(x)).slice(0, 3)]);
    for (const k of new Set([...Object.keys(A.units), ...Object.keys(B.units)])) {
      const a = A.units[k], c = B.units[k]; if (!a || !c) { diff.push([k, a ? 'xls에 없음' : 'xlsx에 없음']); continue; }
      for (const f of ['t', 'n', 'c', 'cd', 'od', 'm', 'f']) if (String(a[f] ?? '') !== String(c[f] ?? '')) diff.push([k, f, a[f], c[f]]);
      if (JSON.stringify(a.s) !== JSON.stringify(c.s)) diff.push([k, 's', Object.entries(a.s).filter(([o, v]) => c.s[o] !== v).slice(0, 2), Object.entries(c.s).filter(([o, v]) => a.s[o] !== v).slice(0, 2)]);
    }
    out[n] = {units: [A.nUnits, B.nUnits], sheet: [A.sheet, B.sheet], flags: [A.flags, B.flags], ms: [A.ms, B.ms], ndiff: diff.length, diff: diff.slice(0, 8), errs: [...A.errs, ...B.errs]};
    console.log((diff.length ? 'DIFF ' : 'SAME ') + n, JSON.stringify(out[n]).slice(0, 600));
  }
  fs.writeFileSync(__dirname + '/xlscmp.json', JSON.stringify(out, null, 1)); await b.close();
})().catch(e => { console.error('FAIL', e); process.exit(1); });
