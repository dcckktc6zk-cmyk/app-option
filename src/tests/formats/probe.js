// 양식 점검 (기준: 27/27 PASS). 먼저 python tests/split/mkm.py로 pagem.html을 만든다.
// 각 파일을 앱의 가져오기에 넣어 자동 인식 결과를 정답과 비교
const { chromium } = require('playwright'); const fs = require('fs'); const path = require('path');
const SP = require('path').resolve(__dirname, '..') + '/', D = __dirname + '/';   // tests 폴더 (split/pagem.html, t/mock.js)
const PAGE = SP + 'split/pagem.html', E = JSON.parse(fs.readFileSync(D + 'expect.json', 'utf8'));
const only = process.argv[2] ? new RegExp(process.argv[2]) : null;
const sleep = ms => new Promise(r => setTimeout(r, ms));
(async () => {
  const b = await chromium.launch(), out = {};
  for (const name of Object.keys(E).sort()) {
    if (only && !only.test(name)) continue;
    const ctx = await b.newContext({viewport: {width: 1280, height: 900}}), p = await ctx.newPage(), errs = [];
    p.on('pageerror', e => errs.push(e.message));
    await p.addInitScript('window.__seed={};'); await p.addInitScript({path: SP + 't/mock.js'});
    await p.goto(require('url').pathToFileURL(PAGE).href + '#manage'); await sleep(400);
    await p.setInputFiles('#impFile', {name, mimeType: 'application/octet-stream', buffer: fs.readFileSync(D + 'v/' + name)});
    await Promise.race([p.waitForSelector('input[name="impMode"]', {timeout: 20000}), p.waitForSelector('.mg .err', {timeout: 20000})]).catch(() => {});
    await sleep(300);
    const r = await p.evaluate(exp => {
      const {S} = window.__T(), imp = S.mg.imp || {}, res = imp.res;
      const o = {err: imp.fatal || imp.err || null, sheet: imp.sheets ? imp.sheets[imp.si] && imp.sheets[imp.si].name : null};
      if (!res) return o;
      const nm = s => String(s || '').replace(/\s/g, '');
      const opts = res.options.map(x => ({id: x.id, name: x.name, ch: Object.fromEntries(x.choices.map(c => [c.id, c.name]))}));
      o.options = opts.map(x => x.name + '[' + Object.values(x.ch).join('/') + ']');
      o.units = res.units.length; o.warn = (res.warn || []).slice(0, 4);
      const got = {}; res.units.forEach(u => { got[u.d + '-' + u.h] = u; });
      const bad = [], miss = [], extra = Object.keys(got).filter(k => !exp.units[k]);
      for (const [k, e] of Object.entries(exp.units)) {
        const u = got[k]; if (!u) { miss.push(k); continue; }
        if ((u.t || '') !== e.t) bad.push([k, '타입', u.t, e.t]);
        if ((u.n || '') !== e.n) bad.push([k, '계약자', u.n, e.n]);
        for (const [on, v] of Object.entries(e.s)) {
          const op = opts.find(x => nm(x.name) === nm(on));
          if (!op) { bad.push([k, on, '(옵션 없음)', v]); continue; }
          const gv = u.s[op.id] != null ? op.ch[u.s[op.id]] : null;
          if (gv !== v) bad.push([k, on, gv, v]);
        }
      }
      const fl = (res.flags || []); o.flags = fl.map(f => f.color + ':' + f.label);
      o.yellow = res.units.filter(u => u.f && fl.find(f => f.id === u.f && /FFFF00/i.test(f.color))).map(u => u.d + '-' + u.h).sort();
      o.miss = miss.length; o.extra = extra.length; o.nbad = bad.length; o.bad = bad.slice(0, 6); o.missEx = miss.slice(0, 4); o.extraEx = extra.slice(0, 4);
      return o;
    }, E[name]);
    const okY = JSON.stringify(r.yellow || []) === JSON.stringify(E[name].yellow);
    r.pass = !r.err && r.units === Object.keys(E[name].units).length && !r.miss && !r.extra && !r.nbad && okY;
    if (!okY) r.yellowExp = E[name].yellow;
    r.note = E[name].note; r.errors = errs; out[name] = r;
    console.log((r.pass ? 'PASS ' : 'FAIL ') + name + ' — ' + r.note + (r.pass ? '' : ' | ' + JSON.stringify({err: r.err, units: r.units, miss: r.miss, extra: r.extra, nbad: r.nbad, bad: r.bad, opts: r.options, yellow: okY ? 'ok' : r.yellow, errors: errs}).slice(0, 700)));
    await ctx.close();
  }
  fs.writeFileSync(D + 'probe.json', JSON.stringify(out, null, 1));
  const n = Object.values(out).filter(x => x.pass).length; console.log(`\n${n}/${Object.keys(out).length} PASS`);
  await b.close();
})().catch(e => { console.error('FAIL', e); process.exit(1); });
