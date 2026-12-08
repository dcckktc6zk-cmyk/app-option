/* 독립 실행용 저장소: 이 브라우저(localStorage)에 저장하고, 파일은 일반 다운로드로 내보낸다. */
(() => {
  const PRE = 'aptopt/', cols = {}, subs = {}, cache = {};
  let ls = null; try { ls = window.localStorage; ls.setItem('aptopt-test', '1'); ls.removeItem('aptopt-test'); } catch (e) { ls = null; }
  const colOf = p => p.split('/').slice(0, -1).join('/'), idOf = p => p.split('/').pop();
  const put = (p, b) => { (cols[colOf(p)] = cols[colOf(p)] || {})[idOf(p)] = b; };
  if (ls) for (let i = 0; i < ls.length; i++) { const k = ls.key(i); if (k && k.startsWith(PRE)) { try { put(k.slice(PRE.length), JSON.parse(ls.getItem(k))); } catch (e) {} } }
  if (!ls || !ls.getItem('aptopt-seeded')) {
    try { const seed = JSON.parse(document.getElementById('seed').textContent); for (const p in seed) { put(p, seed[p]); if (ls) ls.setItem(PRE + p, JSON.stringify(seed[p])); } if (ls) ls.setItem('aptopt-seeded', '1'); } catch (e) {}
  }
  if (!ls) window.__aptNote = '이 브라우저에서는 저장 공간을 쓸 수 없어, 수정한 내용이 페이지를 닫으면 사라집니다. 관리 화면의 ‘백업 파일로 저장’을 이용해 주세요.';
  const snap = p => { const b = (cols[colOf(p)] || {})[idOf(p)], c = cache[p]; if (c && c._b === b) return c; return cache[p] = {id: idOf(p), exists: b !== undefined, data: () => b, metadata: {fromCache: false, hasPendingWrites: false}, _b: b}; };
  const fire = cp => setTimeout(() => (subs[cp] || []).forEach(fn => { const docs = Object.keys(cols[cp] || {}).sort().map(id => snap(cp + '/' + id)); fn({docs, size: docs.length, empty: !docs.length, docChanges: () => [], metadata: {fromCache: false, hasPendingWrites: false}}); }), 0);
  const doc = p => ({id: idOf(p), path: p,
    get: async () => snap(p),
    set: async data => { const s = JSON.stringify(data); if (ls) { try { ls.setItem(PRE + p, s); } catch (e) { throw {code: 'quota_exceeded', message: 'storage full'}; } } put(p, JSON.parse(s)); fire(colOf(p)); },
    delete: async () => { if (ls) ls.removeItem(PRE + p); const c = cols[colOf(p)]; if (c) delete c[idOf(p)]; fire(colOf(p)); }});
  const collection = cp => ({path: cp, doc: id => doc(cp + '/' + id), onSnapshot: fn => { (subs[cp] = subs[cp] || []).push(fn); fire(cp); return () => { subs[cp] = (subs[cp] || []).filter(f => f !== fn); }; }});
  /* 같은 기기의 다른 창(설치한 앱과 브라우저 탭 등)에서 저장한 내용을 받아 온다.
     안 받으면 옛 내용을 들고 있던 창이 저장할 때(세대는 400개 묶음째 저장) 다른 창에서 한 수정을 덮어쓴다 */
  if (ls) window.addEventListener('storage', e => {
    if (e.storageArea && e.storageArea !== ls) return;
    if (e.key == null) {   // 다른 창에서 저장소를 통째로 비움 → 다시 읽음
      for (const cp in cols) delete cols[cp];
      for (let i = 0; i < ls.length; i++) { const k = ls.key(i); if (k && k.startsWith(PRE)) { try { put(k.slice(PRE.length), JSON.parse(ls.getItem(k))); } catch (err) {} } }
      Object.keys(subs).forEach(fire); return;
    }
    if (!e.key.startsWith(PRE)) return;
    const p = e.key.slice(PRE.length);
    if (e.newValue == null) { const c = cols[colOf(p)]; if (c) delete c[idOf(p)]; }
    else { try { put(p, JSON.parse(e.newValue)); } catch (err) { return; } }
    fire(colOf(p));
  });
  /* 파일 저장: 폰은 공유 창(파일에 저장·카톡 등), PC는 저장 위치를 고르는 창, 둘 다 안 되면 일반 다운로드 */
  const MIME = {xlsx: 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet', json: 'application/json', csv: 'text/csv'};
  const coarse = () => { try { return matchMedia('(pointer:coarse)').matches; } catch (e) { return false; } };
  const downloads = {save: async ({filename, data}) => {
    const ext = ((filename.match(/\.([a-z0-9]+)$/i) || [])[1] || '').toLowerCase(), type = MIME[ext] || 'application/octet-stream';
    const blob = data instanceof Blob ? data : new Blob([data], {type});
    if (coarse() && navigator.canShare && navigator.share) {
      try {
        const file = new File([blob], filename, {type});
        if (navigator.canShare({files: [file]})) { await navigator.share({files: [file], title: filename}); return {status: 'saved'}; }
      } catch (e) { if (e && e.name === 'AbortError') throw {code: 'declined', message: 'cancelled'}; }
    }
    if (typeof window.showSaveFilePicker === 'function' && !coarse()) {
      try {
        const h = await window.showSaveFilePicker({suggestedName: filename, types: MIME[ext] ? [{description: ext.toUpperCase() + ' 파일', accept: {[MIME[ext]]: ['.' + ext]}}] : undefined});
        const w = await h.createWritable(); await w.write(blob); await w.close(); return {status: 'saved'};
      } catch (e) { if (e && e.name === 'AbortError') throw {code: 'declined', message: 'cancelled'}; }
    }
    const url = await new Promise((res, rej) => { const fr = new FileReader(); fr.onload = () => res(fr.result); fr.onerror = () => rej({code: 'unavailable'}); fr.readAsDataURL(blob); });
    const a = document.createElement('a'); a.href = url; a.download = filename; document.body.appendChild(a); a.click(); a.remove(); return {status: 'saved'};
  }};
  const user = {can: async () => true, id: async () => null, profiles: async ids => { const o = {}; [].concat(ids).forEach(id => { o[id] = {id, name: '', isMe: false}; }); return o; }};
  /* 관리 화면의 '이 기기에 저장' 칸에 쓰는 정보.
     usedBytes는 브라우저가 5MB 한도에 세는 크기: 사파리(아이폰·아이패드는 크롬 앱도 사파리 엔진)는 글자당 2바이트로 세어 약 250만 글자에서 막히고,
     크롬·엣지 등은 약 500만 글자에서 막힌다(글자 수 그대로). */
  const ua = navigator.userAgent || '', wk = /iPhone|iPad|iPod/.test(ua) || (/Macintosh/.test(ua) && navigator.maxTouchPoints > 1) || (/Safari\//.test(ua) && !/Chrome|Chromium|Android/.test(ua));
  const info = window.__localInfo = {
    persisted: null, about: '',
    usedBytes: () => { let n = 0; if (ls) for (let i = 0; i < ls.length; i++) { const k = ls.key(i); if (k && k.startsWith('aptopt')) n += k.length + (ls.getItem(k) || '').length; } return wk ? n * 2 : n; },
    requestPersist: async () => { try { info.persisted = await navigator.storage.persist(); } catch (e) { info.persisted = false; } return info.persisted; },
  };
  try { if (navigator.storage && navigator.storage.persisted) navigator.storage.persisted().then(v => { info.persisted = v; }); } catch (e) {}
  if (!ls) delete window.__localInfo;
  /* 옵션 사진: 이 기기의 IndexedDB에 저장 (localStorage 5MB와 별도, 훨씬 큼). 사진은 ArrayBuffer로 보관 */
  if (window.indexedDB) {
    let dbp = null;
    const open = () => dbp || (dbp = new Promise((res, rej) => {
      let r; try { r = indexedDB.open('aptopt-img', 1); } catch (e) { rej(e); return; }
      r.onupgradeneeded = () => { if (!r.result.objectStoreNames.contains('img')) r.result.createObjectStore('img', {keyPath: 'id'}); };
      r.onsuccess = () => res(r.result); r.onerror = () => rej(r.error); r.onblocked = () => rej(new Error('blocked'));
    }));
    const tx = async (mode, fn) => { const db = await open(); return new Promise((res, rej) => { const t = db.transaction('img', mode), q = fn(t.objectStore('img')); let out; if (q) q.onsuccess = () => { out = q.result; }; t.oncomplete = () => res(out); t.onerror = () => rej(t.error); t.onabort = () => rej(t.error || new Error('abort')); }); };
    window.__imgStore = {
      ready: () => open().then(() => true, () => false),
      put: rec => tx('readwrite', st => st.put(rec)),
      get: id => tx('readonly', st => st.get(id)),
      del: id => tx('readwrite', st => st.delete(id)),
      all: () => tx('readonly', st => st.getAll()),
    };
  }
  const caps = {db: {doc, collection}, downloads, user};
  window.__standalone = true;
  window.claude = {use: async n => caps[n] || null};
})();
