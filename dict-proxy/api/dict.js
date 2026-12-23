/* 사전 중계 서버 (Vercel Function) — dict-proxy-20261221
   - 표준국어대사전에서 먼저 찾고, 결과가 없으면 우리말샘에서 찾음
   - API 키는 환경변수(STDICT_KEY, OPENDICT_KEY)에서만 읽음 · 응답에 키를 절대 넣지 않음
   - 허용한 사이트(ALLOW_ORIGINS)에서 온 요청만 처리
   - 돌려주는 형식(사이트의 붙여넣기 정리 결과와 같은 모양):
     { source:'stdict'|'opendict', sourceName, items:[{ term, no, pos, origin, link, senses:[{pos, def, ex:[], cats:[]}], syn:[], ant:[], rel:[] }] } */
'use strict';
const STD = 'https://stdict.korean.go.kr/api';
const OPEN = 'https://opendict.korean.go.kr/api';
const NAMES = { stdict: '표준국어대사전', opendict: '우리말샘' };
const MAX_ITEMS = 6;

const allowList = () => String(process.env.ALLOW_ORIGINS || 'https://hide-refuge.github.io').split(',').map(s => s.trim().replace(/\/+$/, '')).filter(Boolean);

/* ── 응답 JSON을 모양에 덜 기대고 읽기 위한 도우미 ── */
const arr = v => (v == null ? [] : Array.isArray(v) ? v : [v]);
const str = v => (v == null ? '' : String(v)).replace(/<[^>]+>/g, '').replace(/\s+/g, ' ').trim();
const lc = k => String(k).toLowerCase().replace(/_/g, '');
/* obj 안에서 이름이 name(대소문자 · _ 무시)인 값을 모두 찾음 (stop 이름 아래로는 내려가지 않음) */
function deep(obj, name, stop = [], out = []) {
  if (!obj || typeof obj !== 'object') return out;
  for (const [k, v] of Object.entries(obj)) {
    const n = lc(k);
    if (n === lc(name)) out.push(v);
    if (stop.map(lc).includes(n)) continue;
    if (v && typeof v === 'object') deep(v, name, stop, out);
  }
  return out;
}
const first = (obj, name, stop) => { const v = deep(obj, name, stop)[0]; return Array.isArray(v) ? v[0] : v; };
/* 뜻 묶음: definition을 직접 가진 객체들 */
function senseObjs(obj, out = []) {
  if (!obj || typeof obj !== 'object') return out;
  if (!Array.isArray(obj) && Object.keys(obj).some(k => lc(k) === 'definition')) { out.push(obj); return out; }
  for (const v of Object.values(obj)) if (v && typeof v === 'object') senseObjs(v, out);
  return out;
}
const cleanTerm = t => str(t).replace(/[-^]/g, '').replace(/\d+$/, '').trim();
const uniq = a => [...new Set(a.filter(Boolean))];

/* 한 표제어(상세 응답 또는 검색 결과 한 줄) → 정리된 모양 */
/* loancat: 외래어 — 다듬은 말(‘○○’으로 순화)과 본말(‘○○’을 줄여 이르는 말) 찾기 */
const Q = '[‘\'"“]', QE = '[’\'"”]';
const PURE_RE = new RegExp(`((?:${Q}[^’'"”]{1,30}${QE}\\s*(?:,|또는|이나|나|과|와)?\\s*)+)(?:으)?로\\s*(?:순화|다듬)`, 'g');
const FULL_RE = new RegExp(`${Q}([^’'"”]{1,30})${QE}\\s*(?:을|를)\\s*(?:줄여|일상적으로|흔히|속되게)\\s*이르는\\s*말|${Q}([^’'"”]{1,30})${QE}\\s*의\\s*준말`, 'g');
const quoted = t => [...String(t).matchAll(new RegExp(`${Q}([^’'"”]{1,30})${QE}`, 'g'))].map(m => cleanTerm(m[1])).filter(Boolean);
const pureFrom = def => [...String(def).matchAll(PURE_RE)].flatMap(m => quoted(m[1]));
const fullFrom = def => [...String(def).matchAll(FULL_RE)].map(m => cleanTerm(m[1] || m[2])).filter(Boolean);
function normalize(node, fallback = {}) {
  const wordInfo = first(node, 'word_info') || first(node, 'wordinfo') || node;
  const term = cleanTerm(first(wordInfo, 'word', ['sense_info', 'senseinfo', 'lexical_info', 'relation_info', 'sense']) || fallback.term || '');
  const no = str(first(node, 'sup_no') || first(node, 'supno') || fallback.no || '');
  const origin = uniq(deep(node, 'original_language').map(str)).join('').replace(/\s+/g, '');
  const senses = [];
  const syn = [], ant = [], rel = [], pure = [], full = [];
  const lang = uniq(deep(node, 'language_type').map(str)).filter(x => x && !/한자|고유어/.test(x)).join('·');
  const posBlocks = deep(node, 'pos_info').flatMap(arr);
  const blocks = posBlocks.length ? posBlocks : [node];
  for (const b of blocks) {
    const bpos = str(first(b, 'pos', ['sense_info', 'senseinfo']) || '');
    for (const s of senseObjs(b)) {
      const def = str(first(s, 'definition', ['example_info', 'lexical_info']));
      if (!def) continue;
      const pos = str(s.pos || s.POS || '') || bpos || str(fallback.pos || '');
      const ex = uniq(deep(s, 'example').map(str)).slice(0, 4);
      const cats = uniq(deep(s, 'cat').map(str).filter(Boolean)).slice(0, 4); /* 전문 분야(「식물」 등) — 분류 추천에 사용 */
      const sp = pureFrom(def), sf = fullFrom(def);
      senses.push({ pos, def, ex, cats, pure: sp, full: sf });
      pure.push(...sp); full.push(...sf);
      for (const l of deep(s, 'lexical_info').flatMap(arr)) {
        const w = cleanTerm(l && (l.word || l.WORD)); const t = str(l && (l.type || l.TYPE));
        if (!w) continue;
        if (/순화|다듬/.test(t)) pure.push(w); else if (/본말/.test(t)) full.push(w); else if (/비슷|유의/.test(t)) syn.push(w); else if (/반대|반의/.test(t)) ant.push(w); else rel.push(w);
      }
    }
  }
  for (const r of deep(node, 'relation_info').flatMap(arr)) {
    const w = cleanTerm(r && r.word); const t = str(r && r.type);
    if (!w) continue;
    if (/순화|다듬/.test(t)) pure.push(w); else if (/본말/.test(t)) full.push(w); else if (/비슷|유의/.test(t)) syn.push(w); else if (/반대|반의/.test(t)) ant.push(w); else rel.push(w);
  }
  const link = str(first(node, 'link') || fallback.link || '');
  const fullU = uniq(full).filter(x => x !== term).slice(0, 4);
  return { term, no, pos: senses[0]?.pos || str(fallback.pos || ''), origin, lang, link, senses, syn: uniq(syn), ant: uniq(ant), rel: uniq([...fullU, ...rel]).slice(0, 12), pure: uniq(pure).filter(x => x !== term).slice(0, 6), full: fullU };
}

/* dictcat4: 아주 작은 XML 읽기 도우미 (상세 보기는 XML로만 오는 경우가 있음) — 같은 이름이 여러 번이면 배열 */
const ENT = { amp: '&', lt: '<', gt: '>', quot: '"', apos: "'" };
const unent = t => String(t).replace(/&(#x[0-9a-f]+|#\d+|amp|lt|gt|quot|apos);/gi, (m, e) => e[0] === '#' ? String.fromCodePoint(e[1] === 'x' || e[1] === 'X' ? parseInt(e.slice(2), 16) : parseInt(e.slice(1), 10)) : ENT[e.toLowerCase()]);
function parseXML(xml) {
  const src = String(xml).replace(/<\?[\s\S]*?\?>/g, '').replace(/<!--[\s\S]*?-->/g, '').replace(/<!DOCTYPE[^>]*>/gi, '');
  const root = { name: '#root', kids: [], text: '' }; const stack = [root];
  const re = /<!\[CDATA\[([\s\S]*?)\]\]>|<\/([^\s>]+)\s*>|<([^\s/>]+)[^>]*?(\/?)>|([^<]+)/g; let m;
  while ((m = re.exec(src))) {
    const top = stack[stack.length - 1];
    if (m[1] != null) top.text += m[1];
    else if (m[2]) { if (stack.length > 1 && top.name === m[2]) stack.pop(); }
    else if (m[3]) { const n = { name: m[3], kids: [], text: '' }; top.kids.push(n); if (!m[4]) stack.push(n); }
    else if (m[5]) top.text += unent(m[5]);
  }
  const flat = n => n.text + n.kids.map(flat).join('');
  const conv = n => {
    if (!n.kids.length) return n.text.trim();
    if (n.text.trim()) return flat(n).trim();          // 글자 사이에 꾸밈 태그가 섞인 경우 → 글자만
    const o = {}, multi = new Set();
    for (const k of n.kids) { const v = conv(k); if (k.name in o) { if (!multi.has(k.name)) { o[k.name] = [o[k.name]]; multi.add(k.name); } o[k.name].push(v); } else o[k.name] = v; }
    return o;
  };
  return conv(root);
}
async function getJSON(url, ms = 7000) {
  const ac = new AbortController(); const t = setTimeout(() => ac.abort(), ms);
  try {
    const r = await fetch(url, { signal: ac.signal, headers: { accept: 'application/json, text/xml;q=0.9' } });
    const text = await r.text();
    if (!r.ok) throw new Error('upstream ' + r.status);
    try { return JSON.parse(text); } catch { /* JSON이 아니면 XML로 읽어 봄 */ }
    if (/^\s*</.test(text)) { try { const x = parseXML(text); Object.defineProperty(x, '__xml', { value: true }); return x; } catch { /* 무시 */ } }
    return {};    // 결과가 없으면 빈 응답이 오기도 함
  } finally { clearTimeout(t); }
}

/* 검색 → 표제어별 상세 → 정리 */
async function lookup(kind, q, key, diag, depth = 0) {
  const base = kind === 'stdict' ? STD : OPEN;
  const sp = new URLSearchParams({ key, q, req_type: 'json', num: '20', advanced: 'y', method: 'exact' });
  if (kind === 'stdict') sp.set('type_search', 'search'); else sp.set('part', 'word');
  const res = await getJSON(`${base}/search${kind === 'stdict' ? '.do' : ''}?${sp}`);
  const rows = deep(res, 'item').flatMap(arr).filter(x => x && typeof x === 'object');
  if (diag) diag.push({ kind, step: 'search', rows: rows.length, keys: Object.keys(res || {}).slice(0, 6) });
  /* 같은 표제어 번호(target_code)끼리 묶음 */
  const groups = new Map();
  for (const r of rows) {
    const code = str(r.target_code || first(r, 'target_code') || '');
    const k = code || `${str(r.word)}|${str(r.sup_no)}`;
    if (!groups.has(k)) groups.set(k, { code, rows: [] });
    groups.get(k).rows.push(r);
  }
  const list = [...groups.values()].slice(0, MAX_ITEMS);
  const items = await Promise.all(list.map(async g => {
    const fb = { term: g.rows[0].word, no: g.rows[0].sup_no, pos: g.rows[0].pos || first(g.rows[0], 'pos'), link: first(g.rows[0], 'link') };
    if (g.code) {
      /* dictcat3: 상세 요청 방식(method) 표기가 사전마다 달라 대문자 → 소문자 순서로 시도 */
      const word = cleanTerm(fb.term), wq = word + (str(fb.no) && str(fb.no) !== '0' ? str(fb.no) : '');
      const tries = [['json', 'target_code', g.code], ['xml', 'target_code', g.code], ['json', 'TARGET_CODE', g.code], ['xml', 'word_info', wq]];
      for (const [rt, method, vq] of tries) {
        try {
          const vp = new URLSearchParams({ key, q: vq, req_type: rt, method });
          const v = await getJSON(`${base}/view${kind === 'stdict' ? '.do' : ''}?${vp}`);
          const n = normalize(first(v, 'item') || v, fb);
          if (diag) diag.push({ kind, step: 'view', code: g.code, rt, method, keys: Object.keys(v || {}).slice(0, 6), senses: n.senses.length, examples: n.senses.reduce((a, x) => a + x.ex.length, 0), origin: !!n.origin, cats: n.senses.reduce((a, x) => a + x.cats.length, 0) });
          if (n.senses.length) return n;
        } catch (e) { if (diag) diag.push({ kind, step: 'view', code: g.code, rt, method, error: String(e.message || e).replace(/key=[^&\s]+/g, 'key=***').slice(0, 80) }); }
      }
    }
    return normalize({ item: g.rows }, fb);
  }));
  const out = items.filter(i => i.senses.length);
  /* loancat: 준말이라 다듬은 말이 없으면 본말을 한 번 더 찾아 그 다듬은 말을 가져옴 (예: 프로 → 프로페셔널 → 전문가) */
  if (!depth) {
    const want = uniq(out.flatMap(i => i.senses.filter(x => !x.pure.length).flatMap(x => x.full))).slice(0, 3);
    const found = new Map();
    await Promise.all(want.map(async f => {
      try { const got = await lookup(kind, f, key, null, 1); const src = got.find(g => g.pure.length); if (src) found.set(f, src); } catch { /* 본말을 못 찾아도 그대로 */ }
    }));
    for (const i of out) {
      for (const x of i.senses) if (!x.pure.length) for (const f of x.full) if (found.has(f)) x.pure = uniq([...x.pure, ...found.get(f).pure]).slice(0, 6);
      i.pure = uniq([...i.pure, ...i.senses.flatMap(x => x.pure)]).filter(x => x !== i.term).slice(0, 8);
      if (!i.lang) { const l = i.full.map(f => found.get(f)?.lang).find(Boolean); if (l) i.lang = l; }
    }
  }
  return out;
}

module.exports = async function handler(req, res) {
  const origin = String(req.headers.origin || '').replace(/\/+$/, '');
  const okOrigin = origin && allowList().includes(origin);
  res.setHeader('Vary', 'Origin');
  res.setHeader('X-Content-Type-Options', 'nosniff');
  if (okOrigin) { res.setHeader('Access-Control-Allow-Origin', origin); res.setHeader('Access-Control-Allow-Methods', 'GET, OPTIONS'); }
  if (req.method === 'OPTIONS') { res.statusCode = okOrigin ? 204 : 403; return res.end(); }
  const send = (code, body, cache) => { res.statusCode = code; res.setHeader('Content-Type', 'application/json; charset=utf-8'); res.setHeader('Cache-Control', cache || 'no-store'); res.end(JSON.stringify(body)); };
  if (req.method !== 'GET') return send(405, { error: 'method' });
  const url = new URL(req.url, 'http://x');
  if (url.searchParams.get('health')) return send(200, { ok: true, stdict: !!process.env.STDICT_KEY, opendict: !!process.env.OPENDICT_KEY, region: process.env.VERCEL_REGION || '' });
  const diagOn = url.searchParams.get('diag') === '1';   /* 점검용: 결과 모양만 보여 줌(키는 절대 표시 안 함) */
  if (!okOrigin && !diagOn) return send(403, { error: 'origin', message: '허용한 사이트에서만 쓸 수 있습니다.' });
  const q = String(url.searchParams.get('q') || '').normalize('NFC').trim();
  if (!q || q.length > 30 || !/^[\p{L}\p{N}\s\-^·]+$/u.test(q)) return send(400, { error: 'query', message: '찾을 단어를 1~30자로 적어 주세요.' });
  const tried = [];
  try {
    for (const kind of ['stdict', 'opendict']) {
      const key = kind === 'stdict' ? process.env.STDICT_KEY : process.env.OPENDICT_KEY;
      if (!key) continue;
      tried.push(kind);
      const diag = diagOn ? [] : null;
      const items = await lookup(kind, q, key, diag);
      if (diagOn) { if (items.length || kind === 'opendict' || !process.env.OPENDICT_KEY) return send(200, { q, source: kind, diag, items: items.map(i => ({ term: i.term, no: i.no, pos: i.pos, origin: i.origin, senses: i.senses.length, examples: i.senses.reduce((a, x) => a + x.ex.length, 0), cats: [...new Set(i.senses.flatMap(x => x.cats))] })) }); continue; }
      if (items.length) return send(200, { q, source: kind, sourceName: NAMES[kind], items }, 'public, s-maxage=604800, stale-while-revalidate=86400');
    }
    if (!tried.length) return send(500, { error: 'key', message: '사전 API 키가 아직 설정되지 않았습니다.' });
    return send(200, { q, source: tried[tried.length - 1], sourceName: tried.map(k => NAMES[k]).join(' · '), items: [] }, 'public, s-maxage=86400');
  } catch (e) {
    return send(502, { error: 'upstream', message: '사전 서버에서 답을 받지 못했습니다. 잠시 후 다시 시도해 주세요.' });
  }
};
module.exports._test = { normalize, lookup, deep, parseXML };
