// in-memory stand-in for the viewer's capabilities (test only)
(() => {
  const cols = {}, subs = {}, snapCache = {};
  const colOf = p => p.split('/').slice(0, -1).join('/'), idOf = p => p.split('/').pop();
  const docSnap = (path) => { const c = cols[colOf(path)] || {}, id = idOf(path), b = c[id]; const key = path; const cur = snapCache[key]; if (cur && cur._b === b) return cur; const s = {id, exists: b !== undefined, data: () => b, metadata: {fromCache: false, hasPendingWrites: false}, _b: b}; snapCache[key] = s; return s; };
  const fire = cp => setTimeout(() => (subs[cp] || []).forEach(fn => { const c = cols[cp] || {}; const docs = Object.keys(c).sort().map(id => docSnap(cp + '/' + id)); fn({docs, size: docs.length, empty: !docs.length, docChanges: () => [], metadata: {fromCache: false, hasPendingWrites: false}}); }), 5);
  const doc = path => ({ id: idOf(path), path,
    get: async () => docSnap(path),
    set: async data => { await new Promise(r => setTimeout(r, 3)); (cols[colOf(path)] = cols[colOf(path)] || {})[idOf(path)] = Object.freeze(JSON.parse(JSON.stringify(data))); window.__writes = (window.__writes || 0) + 1; fire(colOf(path)); },
    delete: async () => { const c = cols[colOf(path)]; if (c) delete c[idOf(path)]; fire(colOf(path)); },
  });
  const collection = cp => ({ path: cp, doc: id => doc(cp + '/' + id), onSnapshot: (fn) => { (subs[cp] = subs[cp] || []).push(fn); fire(cp); return () => { subs[cp] = subs[cp].filter(f => f !== fn); }; } });
  const db = {doc, collection};
  window.__mockdb = cols;
  if (window.__seed) for (const [p, b] of Object.entries(window.__seed)) (cols[colOf(p)] = cols[colOf(p)] || {})[idOf(p)] = Object.freeze(b);
  const sample = Object.assign(async () => ({text: '', truncated: false}), { json: async (prompt) => { window.__prompt = prompt; return window.__claudeReply; }, limits: async () => ({maxPromptBytes: 262144}) });
  const downloads = { save: async o => { window.__saved = o; (window.__files = window.__files || []).push(o); return {status: 'saved'}; } };
  const user = { can: async () => true, isOwner: async () => true, canEdit: async () => true, id: async () => 'u_tester0000000000000000', profiles: async ids => { const o = {}; [].concat(ids).forEach(i => o[i] = {id: i, name: i === 'u_tester0000000000000000' ? '테스트 사용자' : '', isMe: i === 'u_tester0000000000000000'}); return o; } };
  const caps = window.__nocaps ? {} : {db, sample, downloads, user};
  window.claude = { use: async n => caps[n] || null };
})();
