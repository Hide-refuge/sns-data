/* 외국어 사전 중계 (Vercel Function) — dictpage-20261227
   - 한국어로 찾으면: 한국어기초사전(국립국어원) 번역 → 중국어 · 일본어 · 영어 단어와 한국어 뜻풀이
   - 그 언어로 바로 찾으면: Wiktionary(영어판) → 읽는 법 · 뜻(영어)
   - 인증키는 환경변수(KRDICT_KEY)에서만 읽음 · 응답과 기록에 키를 절대 넣지 않음
   - 허용한 사이트(ALLOW_ORIGINS)에서 온 요청만 처리
   - 돌려주는 형식: { q, lang, source, sourceName, items:[{ term, alt, reading, pos, ko, link, senses:[{ pos, def, fdef, ex:[] }] }] } */
'use strict';
const { parseXML } = require('./dict.js')._test;
const KRDICT = 'https://krdict.korean.go.kr/api/search';
const WIKT = 'https://en.wiktionary.org';
const UA = 'sns-data-dict/1.0 (https://hide-refuge.github.io/sns-data/)';
const NAMES = { krdict: '한국어기초사전', wiktionary: 'Wiktionary' };
const LANG = { zh: { kr: '11', wk: 'zh', sec: 'Chinese' }, ja: { kr: '2', wk: 'ja', sec: 'Japanese' }, en: { kr: '1', wk: 'en', sec: 'English' } };
const allowList = () => String(process.env.ALLOW_ORIGINS || 'https://hide-refuge.github.io').split(',').map(s => s.trim().replace(/\/+$/, '')).filter(Boolean);
const arr = v => (v == null || v === '' ? [] : Array.isArray(v) ? v : [v]);
const uniq = a => [...new Set(a.filter(Boolean))];
const ENT = { amp: '&', lt: '<', gt: '>', quot: '"', apos: "'", nbsp: ' ' };
const unent = t => t.replace(/&(#x[0-9a-f]+|#\d+|[a-z]+);/gi, (m, e) => { if (e[0] !== '#') return ENT[e.toLowerCase()] ?? m; const n = /^#x/i.test(e) ? parseInt(e.slice(2), 16) : parseInt(e.slice(1), 10); try { return String.fromCodePoint(n); } catch { return ''; } });
const plain = v => typeof v === 'object' || v == null ? '' : String(v).replace(/\s+/g, ' ').trim();
const html = v => unent(String(v ?? '').replace(/<(style|script)[\s\S]*?<\/\1>/gi, '').replace(/<[^>]+>/g, '')).replace(/\s+/g, ' ').replace(/ ([,.;:)])/g, '$1').trim();

async function get(url, ms = 7000) {
  const ac = new AbortController(), t = setTimeout(() => ac.abort(), ms);
  try { const r = await fetch(url, { signal: ac.signal, headers: { accept: 'application/json, text/xml;q=0.9', 'user-agent': UA, 'api-user-agent': UA } }); return { status: r.status, ok: r.ok, text: await r.text() }; }
  finally { clearTimeout(t); }
}

/* ── 한국어기초사전: 한국어 → 번역 ── */
/* '없음'을 뜻하는 안내 문구는 단어가 아니므로 뺌 */
const NONE = /^(?:\(?\s*(?:no equivalent(?: expression)?|none)\s*\)?|无对应词汇|無對應詞彙|対訳語無し|対訳語なし|없음)$/i;
/* 괄호 안의 쉼표에서는 나누지 않음 */
function splitWords(s) {
  const out = []; let cur = '', depth = 0;
  for (const c of String(s || '')) {
    if (/[(（【\[「『]/.test(c)) depth++; else if (/[)）】\]」』]/.test(c)) depth = Math.max(0, depth - 1);
    if (!depth && /[,，、;；。\n]/.test(c)) { out.push(cur); cur = ''; } else cur += c;
  }
  return [...out, cur].map(x => x.trim()).filter(x => x && !NONE.test(x));
}
/* 일본어: 'ゆうやけ【夕焼け】' → 표기 夕焼け · 읽는 법 ゆうやけ */
function word(raw, lang) {
  const m = lang === 'ja' && raw.match(/^([\p{Script=Hiragana}\p{Script=Katakana}ー・]+)\s*【([^】]+)】$/u);
  if (!m) return { term: raw, reading: '', alt: '' };
  const k = m[2].split(/[・,、，／/]/).map(x => x.trim()).filter(Boolean);
  return { term: k[0] || m[1], reading: m[1], alt: k.slice(1).join(' · ') };
}
function fromKrdict(xml, q, lang) {
  const root = parseXML(xml), err = root && root.error;
  if (err) { const code = plain(err.error_code); throw Object.assign(new Error('krdict ' + code), { code, key: code === '020' || code === '021', limit: code === '010' }); }
  if (!root || !('channel' in root)) throw Object.assign(new Error('krdict format'), { code: 'format' });
  const rows = arr(root.channel.item).filter(x => x && typeof x === 'object'), map = new Map(); let untranslated = 0;
  for (const it of rows) {
    const kw = plain(it.word).replace(/[-^]/g, ''); if (kw !== q) continue;
    const no = plain(it.sup_no), pos = plain(it.pos), link = plain(it.link);
    for (const s of arr(it.sense)) {
      const def = plain(s && s.definition); if (!def) continue;
      const words = arr(s.translation).flatMap(t => splitWords(plain(t && t.trans_word)).map(w => ({ ...word(w, lang), fdef: plain(t.trans_dfn) })));
      if (!words.length) untranslated++;
      for (const w of words) {
        const k = w.term + '|' + w.reading;
        if (!map.has(k)) map.set(k, { term: w.term, alt: w.alt, reading: w.reading, pos, ko: q, link: /^https:\/\/krdict\.korean\.go\.kr\//.test(link) ? link : '', senses: [] });
        const x = map.get(k); if (!x.senses.some(y => y.def === def)) x.senses.push({ pos, def, fdef: w.fdef, ex: [], no: no === '0' ? '' : no });
      }
    }
  }
  return { items: [...map.values()].slice(0, 20), rows: rows.length, untranslated };
}
async function krdict(q, lang, key) {
  const sp = new URLSearchParams({ key, q, part: 'word', num: '20', translated: 'y', trans_lang: LANG[lang].kr, advanced: 'y', method: 'exact' });
  const r = await get(`${KRDICT}?${sp}`);
  if (!r.ok) throw Object.assign(new Error('krdict http ' + r.status), { code: 'http' + r.status });
  return fromKrdict(r.text, q, lang);
}

/* ── Wiktionary: 그 언어로 바로 찾기 ── */
const POS = { noun: '명사', 'proper noun': '명사', pronoun: '명사', numeral: '명사', number: '명사', verb: '동사', adjective: '형용사', adverb: '부사', idiom: '관용구', phrase: '관용구', proverb: '관용구', 'prepositional phrase': '관용구', ideophone: '의성어·의태어' };
const posKo = p => { const k = String(p || '').toLowerCase(); return POS[k] || (!k || k === 'definitions' ? '' : '기타'); };
function section(wt, name) {
  const m = new RegExp(`^==\\s*${name}\\s*==\\s*$`, 'm').exec(wt || ''); if (!m) return '';
  const rest = wt.slice(m.index + m[0].length), end = rest.search(/^==[^=]/m); return end < 0 ? rest : rest.slice(0, end);
}
const args = s => s.split('|').map(x => x.trim()).filter(x => x && !x.includes('='));
const bare = s => s.replace(/\[\[(?:[^\]|]*\|)?([^\]]*)\]\]/g, '$1').replace(/[\^%'-]/g, '').trim();
/* 간체 → 번체, 가나 → 한자 표제어: '다른 표제어 참고' 틀을 따라감 */
function seeAlso(sec, lang) {
  const m = lang === 'en' ? null : sec.match(lang === 'zh' ? /\{\{zh-see\|([^{}]+)\}\}/ : /\{\{ja-see(?:-kango)?\|([^{}]+)\}\}/);
  return m ? uniq(args(m[1]).map(bare)).slice(0, lang === 'zh' ? 1 : 3) : [];
}
function reading(sec, lang) {
  if (lang === 'zh') { const m = sec.match(/\{\{zh-pron[^}]*?\|\s*m=([^\n|}]+)/); return m ? args(m[1].replace(/,/g, '|')).filter(x => /\p{L}/u.test(x)).slice(0, 2).join(' · ') : ''; }
  if (lang === 'ja') { for (const m of sec.matchAll(/\{\{ja-(?:pron|noun|verb|verb-suru|adj|pos|phrase|adverb)\|([^{}]*)/g)) { const k = args(m[1]).map(bare).find(x => /^[\p{Script=Hiragana}\p{Script=Katakana}ー\s]+$/u.test(x)); if (k) return k.replace(/\s/g, ''); } return ''; }
  const m = sec.match(/\{\{IPA\|en\|([^{}]*)/); return m ? args(m[1]).find(x => /^\/.+\/$/.test(x)) || '' : '';
}
function simplified(sec) { const m = sec.match(/\{\{zh-forms\|([^{}]*)/), s = m && m[1].split('|').find(x => /^s=/.test(x.trim())); return s ? bare(s.trim().slice(2)).split(/[,，/]/)[0] : ''; }
async function wikitext(titles) {
  const sp = new URLSearchParams({ action: 'query', prop: 'revisions', rvprop: 'content', rvslots: 'main', titles: titles.join('|'), format: 'json', formatversion: '2' });
  const r = await get(`${WIKT}/w/api.php?${sp}`); if (!r.ok) throw Object.assign(new Error('wiktionary http ' + r.status), { code: 'http' + r.status });
  const map = new Map(); for (const p of JSON.parse(r.text).query?.pages || []) map.set(p.title, p.missing ? null : p.revisions?.[0]?.slots?.main?.content || ''); return map;
}
async function defs(title, lang) {
  const r = await get(`${WIKT}/api/rest_v1/page/definition/${encodeURIComponent(title)}`);
  if (r.status === 404) return []; if (!r.ok) throw Object.assign(new Error('wiktionary http ' + r.status), { code: 'http' + r.status });
  const list = arr(JSON.parse(r.text)[LANG[lang].wk]), out = [];
  for (const g of list) { let n = 0; for (const d of arr(g.definitions)) { const def = html(d.definition); if (!def || n >= 6 || out.length >= 16) continue; n++;
    out.push({ pos: posKo(g.partOfSpeech), def: def.slice(0, 400), fdef: '', ex: arr(d.parsedExamples).map(e => [html(e.example), html(e.translation)].filter(Boolean).join(' — ')).filter(Boolean).slice(0, 2).map(x => x.slice(0, 240)) }); } }
  return out;
}
async function wiktionary(q, lang) {
  const low = q.toLowerCase(), titles = lang === 'en' ? uniq([low, q]) : [q];
  const wt = await wikitext(titles), items = [];
  const one = async (title, sec, seen) => {
    const senses = await defs(title, lang); if (!senses.length) return;
    const it = { term: title, alt: '', reading: reading(sec, lang), pos: senses.map(s => s.pos).find(Boolean) || '', ko: '', link: `${WIKT}/wiki/${encodeURIComponent(title)}#${LANG[lang].sec}`, senses };
    if (lang === 'zh') { const s = simplified(sec); if (seen && seen !== title) { it.term = seen; it.alt = title; } else if (s && s !== title) it.alt = s; }
    if (lang === 'ja' && !it.reading && seen && /^[\p{Script=Hiragana}\p{Script=Katakana}ー]+$/u.test(seen)) it.reading = seen;
    items.push(it);
  };
  for (const t of titles) {
    const sec = section(wt.get(t), LANG[lang].sec); if (!sec) continue;
    const see = seeAlso(sec, lang);
    if (see.length) { const more = await wikitext(see), got = await Promise.all(see.map(async s => [s, section(more.get(s), LANG[lang].sec)])); for (const [s, x] of got) if (x) await one(s, x, t); }
    if (!see.length || !items.length) await one(t, sec);
    if (items.length) break;
  }
  return { items, rows: items.length };
}

module.exports = async function handler(req, res) {
  const origin = String(req.headers.origin || '').replace(/\/+$/, ''), okOrigin = origin && allowList().includes(origin);
  res.setHeader('Vary', 'Origin'); res.setHeader('X-Content-Type-Options', 'nosniff');
  if (okOrigin) { res.setHeader('Access-Control-Allow-Origin', origin); res.setHeader('Access-Control-Allow-Methods', 'GET, OPTIONS'); }
  if (req.method === 'OPTIONS') { res.statusCode = okOrigin ? 204 : 403; return res.end(); }
  const send = (code, body, cache) => { res.statusCode = code; res.setHeader('Content-Type', 'application/json; charset=utf-8'); res.setHeader('Cache-Control', cache || 'no-store'); res.end(JSON.stringify(body)); };
  if (req.method !== 'GET') return send(405, { error: 'method' });
  const p = new URL(req.url, 'http://x').searchParams, key = String(process.env.KRDICT_KEY || '').trim();
  if (p.get('health')) return send(200, { ok: true, krdict: !!key });
  const diag = p.get('diag') === '1'; /* 점검용: 찾은 단어와 개수만(키는 절대 표시 안 함) */
  if (!okOrigin && !diag) return send(403, { error: 'origin', message: '허용한 사이트에서만 쓸 수 있습니다.' });
  const q = String(p.get('q') || '').normalize('NFC').replace(/’/g, "'").replace(/\s+/g, ' ').trim(), lang = p.get('lang');
  if (!Object.hasOwn(LANG, lang || '')) return send(400, { error: 'lang', message: '언어를 골라 주세요.' });
  if (!q || q.length > 40 || !/^[\p{L}\p{M}\p{N}\s\-·'.]+$/u.test(q)) return send(400, { error: 'query', message: '찾을 단어를 1~40자로 적어 주세요.' });
  const src = /\p{Script=Hangul}/u.test(q) ? 'krdict' : 'wiktionary';
  if (src === 'krdict' && !key) return send(500, { error: 'key', message: '한국어기초사전 인증키가 아직 등록되지 않았습니다. Vercel에 KRDICT_KEY를 넣어 주세요.' });
  try {
    const r = src === 'krdict' ? await krdict(q, lang, key) : await wiktionary(q, lang);
    if (diag) return send(200, { q, lang, source: src, rows: r.rows, untranslated: r.untranslated, items: r.items.map(i => ({ term: i.term, alt: i.alt, reading: i.reading, pos: i.pos, senses: i.senses.length })) });
    return send(200, { q, lang, source: src, sourceName: NAMES[src], items: r.items }, `public, s-maxage=${r.items.length ? 604800 : 3600}`);
  } catch (e) {
    const code = String(e.code || e.cause?.code || e.name || 'error').slice(0, 40);
    return send(e.key ? 500 : 502, { error: e.key ? 'key' : 'upstream', ...(diag ? { source: src, code } : {}), message: e.key ? '한국어기초사전 인증키를 확인해 주세요. 신청 직후라면 승인까지 시간이 걸릴 수 있습니다.' : e.limit ? '한국어기초사전의 오늘 사용 한도를 넘었습니다. 내일 다시 시도해 주세요.' : `${NAMES[src]}에서 답을 받지 못했습니다. 잠시 후 다시 시도해 주세요.` });
  }
};
module.exports._test = { fromKrdict, splitWords, word, section, seeAlso, reading, simplified, html };
