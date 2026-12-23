/* 책 검색 중계 서버 (Vercel Function) — book-20261223
   - 국립중앙도서관 'ISBN 서지정보' Open API에 대신 물어보고 정리해서 돌려줌
   - 인증키는 환경변수(NLK_KEY)에서만 읽음 · 응답과 기록에 키를 절대 넣지 않음
   - 허용한 사이트(ALLOW_ORIGINS)에서 온 요청만 처리
   - 돌려주는 형식: { q, source, items:[{ title, subtitle, author, translator, publisher, pubDate, isbn, pages, cover, form }] } */
'use strict';
const API = 'https://www.nl.go.kr/seoji/SearchApi.do';
const SOURCE = '국립중앙도서관 ISBN 서지정보';
const MAX_ITEMS = 20;

const allowList = () => String(process.env.ALLOW_ORIGINS || 'https://hide-refuge.github.io').split(',').map(s => s.trim().replace(/\/+$/, '')).filter(Boolean);
const ENT = { amp: '&', lt: '<', gt: '>', quot: '"', '#39': "'", apos: "'" };
const str = v => (v == null ? '' : String(v)).replace(/<[^>]+>/g, '').replace(/&(amp|lt|gt|quot|#39|apos);/g, (m, e) => ENT[e]).replace(/\s+/g, ' ').trim();
const uniq = a => [...new Set(a.filter(Boolean))];
const flat = s => String(s).toLowerCase().replace(/[^\p{L}\p{N}]/gu, '');

/* ── ISBN ── */
const sum13 = d => [...d].reduce((a, c, i) => a + Number(c) * (i % 2 ? 3 : 1), 0);
const ok13 = s => /^97[89]\d{10}$/.test(s) && sum13(s) % 10 === 0;
const ok10 = s => /^\d{9}[\dX]$/.test(s) && [...s].reduce((a, c, i) => a + (c === 'X' ? 10 : Number(c)) * (10 - i), 0) % 11 === 0;
function toIsbn13(v) {
  const s = String(v || '').toUpperCase().replace(/[\s-]/g, '');
  if (ok13(s)) return s;
  if (!ok10(s)) return '';
  const b = '978' + s.slice(0, 9);
  return b + (10 - sum13(b) % 10) % 10;
}

/* ── 저자 · 번역자 나누기 ──
   '지은이: 김가상 ; 옮긴이: 이번역', '저자 : A;삽화가(그림작가) : B;', '한강 지음 ; 김화영 옮김' 모두 처리 */
const TR = /^(옮긴이|옮김|역|역자|번역|번역자|공역|편역|譯)$/;
const AU = /^(지은이|지음|저|저자|공저|글|글쓴이|글·그림|글·사진|글그림|저자명|엮은이|엮음|편저|편저자|편|편자|작가|원작|원저|원저자|著|撰)$/;
const roleKey = r => r.replace(/\([^)]*\)/g, '').replace(/\s*[·,/&]\s*/g, '·').trim();
const role = r => { const k = roleKey(r); return TR.test(k) ? 'tr' : AU.test(k) ? 'au' : ''; };
const names = s => s.split(/\s*,\s*/).map(x => x.trim()).filter(Boolean);
function people(raw) {
  const au = [], tr = [], etc = []; let last = 'au';
  for (const part of str(raw).split(/\s*;\s*,?\s*/).map(x => x.trim()).filter(Boolean)) {
    let who = '', k = '';
    const pre = part.match(/^([^:：]{1,20}?)\s*[:：]\s*(.+)$/);
    if (pre) { k = role(pre[1]) || 'etc'; who = pre[2]; }
    else {
      const w = part.split(' ');
      for (const n of [3, 2, 1]) if (w.length > n && role(w.slice(-n).join(' '))) { k = role(w.slice(-n).join(' ')); who = w.slice(0, -n).join(' '); break; }
      if (!k && w.length > 1 && /^(그림|사진|삽화|감수|해설|추천|기획)$/.test(w[w.length - 1])) { k = 'etc'; who = w.slice(0, -1).join(' '); }
      if (!k) { k = last; who = part; }
    }
    last = k;
    (k === 'tr' ? tr : k === 'au' ? au : etc).push(...names(who));
  }
  return { author: uniq(au.length ? au : tr.length ? [] : etc).join(', ').slice(0, 120), translator: uniq(tr).join(', ').slice(0, 80) };
}

/* 쪽수: '256 p.', 'xii, 256 p.' → 256 · 0이나 1처럼 뜻 없는 값은 비움 */
function pageNo(v) {
  const s = str(v).replace(/(\d),(?=\d{3}\b)/g, '$1');
  const m = s.match(/(\d+)\s*(?:p|쪽|면|페이지)/i);
  const n = m ? Number(m[1]) : Math.max(0, ...(s.match(/\d+/g) || []).map(Number));
  return n >= 10 && n <= 9999 ? n : 0;
}
function dateOf(v) {
  const m = str(v).replace(/[^\d]/g, '').match(/^(\d{4})(\d{2})(\d{2})$/);
  if (!m) return '';
  const d = new Date(Date.UTC(+m[1], +m[2] - 1, +m[3]));
  return +m[1] >= 1900 && d.getUTCMonth() === +m[2] - 1 && d.getUTCDate() === +m[3] ? `${m[1]}-${m[2]}-${m[3]}` : '';
}
/* 표지: 국립중앙도서관 주소만 통과 (옛 주소 seoji.nl.go.kr → www.nl.go.kr/seoji) */
function coverOf(v) {
  const s = str(v); if (!s) return '';
  try {
    const u = new URL(s);
    if (!/(^|\.)nl\.go\.kr$/.test(u.hostname) || u.port || u.username) return '';
    let p = u.pathname; if (u.hostname === 'seoji.nl.go.kr' && !p.startsWith('/seoji/')) p = '/seoji' + p;
    return p.startsWith('/seoji/') && /\.(jpe?g|png|gif|webp)$/i.test(p) ? 'https://www.nl.go.kr' + p : '';
  } catch { return ''; }
}
function toItem(d) {
  let title = str(d.TITLE), subtitle = '';
  const cut = title.match(/^(.+?)\s+:\s+(.+)$/);
  if (cut) { title = cut[1].trim(); subtitle = cut[2].trim(); }
  const vol = str(d.VOL);
  if (vol && !flat(title).endsWith(flat(vol))) title += ' ' + vol;
  const isbn = toIsbn13(d.EA_ISBN);
  if (!title || !isbn) return null;                       // 세트 묶음 · 잘못된 번호는 제외
  const form = str(d.FORM) || (str(d.EBOOK_YN) === 'Y' ? '전자책' : '');
  return { title: title.slice(0, 200), subtitle: subtitle.slice(0, 200), ...people(d.AUTHOR), publisher: str(d.PUBLISHER).slice(0, 80), pubDate: dateOf(d.PUBLISH_PREDATE), isbn, pages: pageNo(d.PAGE), cover: coverOf(d.TITLE_URL), form };
}
/* 찾는 말과 제목이 같은 책 → 시작하는 책 → 들어 있는 책 순서. 점자 · 오디오북은 뒤로, 같으면 최근 책 먼저 */
function rank(items, q) {
  const f = flat(q);
  const point = i => { const t = flat(i.title), a = flat(i.author);
    let n = t === f || flat(i.title + i.subtitle) === f ? 100 : t.startsWith(f) ? 70 : t.includes(f) ? 50 : a.includes(f) ? 40 : 10;
    if (/점자/.test(i.publisher) || /점자|오디오/.test(i.form)) n -= 60; else if (/전자/.test(i.form)) n -= 5;
    if (i.pages) n += 2; if (i.cover) n += 2; return n; };
  return items.map((i, k) => ({ i, k, n: point(i) })).sort((a, b) => b.n - a.n || b.i.pubDate.localeCompare(a.i.pubDate) || a.k - b.k).map(x => x.i);
}

class Fail extends Error { constructor(code) { super(code); this.code = code; } }
async function ask(key, param, ms = 6500) {
  const ac = new AbortController(); const t = setTimeout(() => ac.abort(), ms);
  try {
    const sp = new URLSearchParams({ cert_key: key, result_style: 'json', page_no: '1', page_size: '50', ...param });
    const r = await fetch(`${API}?${sp}`, { signal: ac.signal, headers: { accept: 'application/json' } });
    const text = await r.text();
    if (!r.ok) throw new Fail('upstream');
    let j; try { j = JSON.parse(text); } catch { throw new Fail('upstream'); }
    if (Array.isArray(j)) j = j[0] || {};
    if (Array.isArray(j.docs)) return j.docs;
    const code = String(j.ERR_CODE ?? j.ERROR_CODE ?? j.error_code ?? j.errorCode ?? j.resultCode ?? j.RESULT_CODE ?? j.code ?? '');
    if (/^0?1[01]$/.test(code) || /인증키|cert_key/i.test(text)) throw new Fail('key');
    if (j.TOTAL_COUNT != null && Number(j.TOTAL_COUNT) === 0) return [];
    throw new Fail('upstream');
  } catch (e) { throw e instanceof Fail ? e : new Fail('upstream'); }
  finally { clearTimeout(t); }
}
async function search(key, q) {
  const isbn = toIsbn13(q);
  let docs;
  if (isbn) docs = await ask(key, { isbn });
  else {
    /* 제목과 저자를 함께 찾음 — 한쪽만 답이 와도 그 결과를 씀 */
    const r = await Promise.allSettled([ask(key, { title: q }), ask(key, { author: q })]);
    const good = r.filter(x => x.status === 'fulfilled');
    if (!good.length) throw r[0].reason;
    docs = good.flatMap(x => x.value);
  }
  const seen = new Map();
  for (const it of docs.map(toItem)) {
    if (!it || (isbn && it.isbn !== isbn)) continue;
    const old = seen.get(it.isbn);
    /* 같은 번호가 여러 줄이면 점자도서관 기록이 아닌 것을 씀 */
    if (!old || (/점자/.test(old.publisher) && !/점자/.test(it.publisher))) seen.set(it.isbn, it);
  }
  return rank([...seen.values()], q).slice(0, MAX_ITEMS);
}

const MSG = { key: '국립중앙도서관 인증키를 쓸 수 없습니다. 승인 상태와 Vercel의 NLK_KEY 값을 확인해 주세요.', upstream: '국립중앙도서관에서 답을 받지 못했습니다. 잠시 후 다시 시도해 주세요.' };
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
  const key = String(process.env.NLK_KEY || '').trim();
  if (url.searchParams.get('health')) return send(200, { ok: true, nlk: !!key, region: process.env.VERCEL_REGION || '' });
  const diag = url.searchParams.get('diag') === '1';      /* 점검용: 건수와 채워진 칸 수만 보여 줌 */
  if (!okOrigin && !diag) return send(403, { error: 'origin', message: '허용한 사이트에서만 쓸 수 있습니다.' });
  const q = String(url.searchParams.get('q') || '').normalize('NFC').replace(/\s+/g, ' ').trim();
  if (!q || q.length > 60 || !/[\p{L}\p{N}]/u.test(q)) return send(400, { error: 'query', message: '책 제목이나 ISBN을 1~60자로 적어 주세요.' });
  if (!key) return send(500, { error: 'nokey', message: '책 검색 인증키가 아직 등록되지 않았습니다.' });
  try {
    const items = await search(key, q);
    if (diag) { const n = f => items.filter(i => i[f]).length; return send(200, { ok: true, count: items.length, pages: n('pages'), cover: n('cover'), author: n('author'), translator: n('translator'), pubDate: n('pubDate') }); }
    return send(200, { q, source: SOURCE, items }, 'public, s-maxage=86400, stale-while-revalidate=86400');
  } catch (e) { const c = MSG[e.code] ? e.code : 'upstream'; return send(502, { error: c, message: MSG[c] }); }
};
module.exports._test = { people, pageNo, dateOf, coverOf, toItem, toIsbn13, rank };
