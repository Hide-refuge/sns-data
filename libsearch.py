# Library 7단계(책 정보 자동 채우기) 적용 스크립트 — 저장소 맨 위 폴더에서: python3 libsearch.py
# 고치는 파일: books.js, index.html, dict-proxy/vercel.json, dict-proxy/README.md / 새 파일: booksearch.js, booksearch.css, dict-proxy/api/book.js
import hashlib, os, sys
md = lambda b: hashlib.md5(b).hexdigest()
BEFORE = {'books.js': '6c52119950650ed04bf398fbfa75456b', 'dict-proxy/vercel.json': 'e5309fbbd24a4d9446ea784170c568c0', 'dict-proxy/README.md': '3c9040c0ac5724bf133d8ffeb3068d1f', 'index.html': '782bfc672e8796271feb584dd9ee7afb'}
AFTER = {'books.js': 'bdf37abd6950569093926fee0ae65476', 'dict-proxy/vercel.json': 'ffe1ecb3b17e6023fdaa742d3974a7e6', 'dict-proxy/README.md': '3130b4e092521de8ff4f4695b5aeb85c', 'index.html': 'df840b5e8c38a7457b99e2c1a96655ac', 'booksearch.js': '2d92d6da2248e9e8201432f409897c5c', 'booksearch.css': 'e8f489bdf92f4f1b8a8748fb44000f33', 'dict-proxy/api/book.js': '3e61a7b8e5b5ed36482d68553adc61df'}
EDITS = [('books.js', " const cover=(b,cls='')=>okImg(b.cover)?", ' /* 7단계: 국립중앙도서관 표지 주소만 허용. 그림을 못 불러오면 아래에 깔린 색 표지가 보임 */\n const okNet=s=>/^https:\\/\\/www\\.nl\\.go\\.kr\\/seoji\\/[^\\s"\'<>]+$/.test(String(s||\'\'));\n document.addEventListener(\'error\',e=>{const i=e.target;if(i?.tagName===\'IMG\'&&i.parentElement?.classList.contains(\'net\'))i.remove()},true);\n const cover=(b,cls=\'\')=>okImg(b.cover)?'), ('books.js', '`<span class="lb-cover ${cls}" style="background:linear-gradient(160deg,${colorOf(b).join(\',\')})" aria-hidden="true"><i>${esc(b.title)}</i><em>${esc(b.author||\'\')}</em></span>`', '`<span class="lb-cover ${okNet(b.cover)?\'net \':\'\'}${cls}" style="background:linear-gradient(160deg,${colorOf(b).join(\',\')})" aria-hidden="true"><i>${esc(b.title)}</i><em>${esc(b.author||\'\')}</em>${okNet(b.cover)?`<img src="${esc(b.cover)}" alt="" loading="lazy" referrerpolicy="no-referrer">`:\'\'}</span>`'), ('books.js', 'open=s;const w=s.w;\n  const F=', 'open=s;const w=s.w;\n  const fs=isNew?window.archiveBookSearch?.create({get:()=>b,redraw:()=>draw(),root:()=>w}):null;\n  const F='), ('books.js', "  const keep=()=>{w.querySelectorAll('[data-f]')", "  const keep=()=>{fs?.keep();w.querySelectorAll('[data-f]')"), ('books.js', "   ${F('title','제목 <small>(필수)</small>'", "   ${fs?fs.html():''}${F('title','제목 <small>(필수)</small>'"), ('books.js', 'w.querySelector(\'[data-f="title"]\')?.focus(),40)', '(w.querySelector(\'[data-bq]\')||w.querySelector(\'[data-f="title"]\'))?.focus(),40)'), ('books.js', "closeSafe()}else if(e.key==='Enter'&&e.target.matches('input:not([type=file])')", "closeSafe()}else if(fs?.key(e))return;else if(e.key==='Enter'&&e.target.matches('input:not([type=file])')"), ('books.js', "{closeSafe();return}keep();\n   if(k==='status')", "{closeSafe();return}keep();if(fs?.click(k,v))return;\n   if(k==='status')"), ('dict-proxy/vercel.json', '"functions": { "api/dict.js": { "maxDuration": 15 } }', '"functions": { "api/dict.js": { "maxDuration": 15 }, "api/book.js": { "maxDuration": 15 } }'), ('dict-proxy/README.md', '- 서버 위치: 서울(icn1)\n', "- 서버 위치: 서울(icn1)\n\n## 책 검색 (api/book.js)\nLibrary의 도서 추가 창에서 **'제목 · ISBN 검색'**을 누르면 국립중앙도서관 'ISBN 서지정보' Open API에 대신 물어봅니다.\n- `NLK_KEY` : 국립중앙도서관 Open API 인증키 (Environment Variables에만 넣음)\n- `GET /api/book?q=제목 또는 ISBN` : 검색 결과\n- `GET /api/book?health=1` : 키 설정 여부만 확인\n- `GET /api/book?q=제목&diag=1` : 결과 건수만 확인 (책 내용 · 키 표시 안 함)\n"), ('index.html', '<script src="./books.js?v=stats-20261223"></script>', '<link rel="stylesheet" href="./booksearch.css?v=booksearch-20261223"><script src="./books.js?v=booksearch-20261223"></script><script src="./booksearch.js?v=booksearch-20261223"></script>')]
NEW = {'booksearch.js': r'''/* booksearch-20261223: Library 7단계 — 책 정보 자동 채우기
   - 도서 추가 창 맨 위의 '제목 · ISBN 검색' 칸. 중계 서버(hide-dict의 /api/book)를 거쳐 국립중앙도서관에서 찾음
   - 빈칸만 채움: 직접 적은 칸은 그대로 두고, 앞서 자동으로 채운 칸만 새로 고른 책으로 바꿈 */
(()=>{
 if(window.SCRAP_GUEST_MODE||window.archiveBookSearch)return;
 const api=()=>window.archiveBooks.api;
 const FIELDS=[['title','제목'],['subtitle','부제'],['author','저자'],['translator','번역자'],['publisher','출판사'],['pubDate','출간일'],['isbn','ISBN'],['pages','쪽수'],['cover','표지']];
 const digits=s=>String(s||'').replace(/[^\dXx]/g,'').toUpperCase();
 async function ask(q){
  const base=String(window.DICT_PROXY_URL||'').replace(/\/+$/,'');
  if(!base)throw Error('책 검색 서버 주소가 설정되지 않았습니다.');
  if(navigator.onLine===false)throw Error('인터넷에 연결되어 있지 않습니다.');
  const ac=new AbortController(),t=setTimeout(()=>ac.abort(),12000);let r,j={};
  try{r=await fetch(`${base}/api/book?q=${encodeURIComponent(q)}`,{signal:ac.signal,credentials:'omit',referrerPolicy:'no-referrer'});j=await r.json().catch(()=>({}))}
  catch{throw Error('책 검색 서버에 연결하지 못했습니다.')}finally{clearTimeout(t)}
  if(r.status===404)throw Error('책 검색 서버가 아직 준비되지 않았습니다.');
  if(!r.ok||!Array.isArray(j.items))throw Error(j.message||'책 정보를 가져오지 못했습니다.');
  return j.items}
 /* 도서 추가 창 하나에 붙는 검색 칸. get: 지금 입력 중인 책, redraw: 창 다시 그리기 */
 function create({get,redraw,root}){
  let q='',st='',msg='',items=[],seq=0,auto={},note=null;
  const inShelf=i=>{const {C,norm}=api();return C().books.some(b=>b.isbn&&digits(b.isbn)===i.isbn||norm(b.title)===norm(i.title)&&norm(b.author)===norm(i.author))};
  const list=()=>{const {esc,cover}=api();
   if(st==='load')return '<p class="bq-msg" role="status">찾는 중입니다…</p>';
   if(st==='msg')return `<p class="bq-msg warn" role="status">${esc(msg)}<br>아래 칸에 직접 적어도 됩니다.</p>`;
   if(st==='list')return `<div class="bq-head"><b role="status">검색 결과 ${items.length}권</b><button type="button" data-s="bq-x">결과 닫기</button></div><div class="bq-list">${items.map((i,n)=>`<button type="button" class="bq-row" data-s="bq-pick" data-v="${n}">${cover({...i,id:i.isbn},'xs')}<span class="t"><b>${esc(i.title)}</b><small>${esc([i.author||'저자 정보 없음',i.publisher,i.pubDate.slice(0,4)].filter(Boolean).join(' · '))}</small><small>${esc([i.pages?i.pages+'쪽':'쪽수 정보 없음',i.form].filter(Boolean).join(' · '))}${inShelf(i)?' <em>서재에 있음</em>':''}</small></span></button>`).join('')}</div>`;
   if(note)return `<div class="bq-note" role="status"><b>✓ ${esc(note.done)}</b>${note.lines.map(l=>`<span>${esc(l)}</span>`).join('')}</div>`;
   return ''};
  const box=()=>`<div data-bqout>${list()}</div>`;
  const paint=()=>{const o=root().querySelector('[data-bqout]');if(o)o.innerHTML=list();const g=root().querySelector('[data-s="bq-go"]');if(g)g.disabled=st==='load'};
  async function go(){const i=root().querySelector('[data-bq]');q=(i?.value||'').trim();
   if(!q){q=(get().title||'').trim();if(i)i.value=q}
   if(!q){st='msg';msg='찾을 책 제목이나 ISBN을 적어 주세요.';paint();i?.focus();return}
   const my=++seq;st='load';note=null;paint();
   try{const r=await ask(q);if(my!==seq||!root().isConnected)return;items=r;if(r.length)st='list';else{st='msg';msg=`'${q}'에 맞는 책을 찾지 못했습니다. 띄어쓰기를 바꾸거나 ISBN으로 찾아 보세요.`}}
   catch(e){if(my!==seq||!root().isConnected)return;st='msg';msg=e.message}
   paint()}
  function pick(i){const b=get(),done=[],kept=[];
   for(const [k,n] of FIELDS){const v=i[k]||'',cur=b[k]||'',mine=cur&&!(k in auto&&auto[k]===cur);
    if(mine){if(v&&String(cur)!==String(v))kept.push(n);continue}
    if(v){b[k]=v;auto[k]=v;done.push(n)}else{if(k==='cover')delete b[k];else b[k]=k==='pages'?0:'';delete auto[k]}}
   const lines=[];
   if(kept.length)lines.push(`직접 적은 칸은 그대로 두었습니다: ${kept.join(', ')}`);
   if(!i.pages&&!b.pages)lines.push('이 책은 쪽수 정보가 없습니다. 전체 쪽수를 직접 적어 주세요.');
   else if(done.includes('쪽수'))lines.push('쪽수는 실제 책과 다를 수 있습니다. 한 번 확인해 주세요.');
   note={done:done.length?`빈칸을 채웠습니다: ${done.join(' · ')}`:'새로 채울 빈칸이 없습니다.',lines};
   st='';items=[];redraw();root().querySelector('.lb-spanel')?.scrollTo?.({top:0})}
  return {
   html:()=>`<div class="bq-box"><label for="lbBq">제목 · ISBN 검색 <small>(책 정보 자동 채우기)</small></label><div class="bq-in"><input id="lbBq" data-bq type="search" enterkeyhint="search" autocomplete="off" maxlength="60" placeholder="책 제목, 저자 또는 ISBN" value="${api().esc(q)}"><button type="button" data-s="bq-go">검색</button></div>${box()}<p class="bq-src">책 정보: 국립중앙도서관 ISBN 서지정보</p></div>`,
   keep:()=>{const i=root().querySelector('[data-bq]');if(i)q=i.value},
   key:e=>{if(e.key!=='Enter'||e.isComposing||!e.target.matches('[data-bq]'))return false;e.preventDefault();go();return true},
   click:(k,v)=>{if(k==='bq-go')go();else if(k==='bq-x'){seq++;st='';items=[];paint();root().querySelector('[data-bq]')?.focus()}else if(k==='bq-pick'){const i=items[+v];if(i)pick(i)}else return false;return true}}}
 window.archiveBookSearch={create};
})();
''', 'booksearch.css': r'''/* booksearch-20261223: 도서 추가 창의 책 검색 */
.bq-box{flex:0 0 auto;padding:14px;border-radius:18px;background:#EEF3FF;border:1px solid #D5E0FB}
.bq-box>label{display:block;margin-bottom:8px;font-size:14px;font-weight:700;color:#16244A}
.bq-box>label small{font-weight:400;font-size:12.5px;color:#4A5A80}
.bq-in{display:flex;gap:8px}
.bq-in input{flex:1;min-width:0;box-sizing:border-box;min-height:46px;border-radius:12px;border:1px solid #C9D7F5;background:#fff;padding:0 12px;font:inherit;font-size:16px;color:#16244A;-webkit-appearance:none;appearance:none}
.bq-in input::placeholder{color:#6B7894}
.bq-in button{flex:0 0 auto;min-height:46px;padding:0 18px;border:0;border-radius:12px;background:#1E50E6;color:#fff;font:inherit;font-size:15px;font-weight:700;white-space:nowrap}
.bq-in button:disabled{opacity:.55}
.bq-msg{margin:12px 2px 0;font-size:13.5px;line-height:1.55;color:#3A4A70}
.bq-msg.warn{color:#9A3412}
.bq-head{display:flex;align-items:center;justify-content:space-between;margin-top:8px;font-size:13px;color:#3A4A70}
.bq-head button{min-height:40px;padding:0 4px;border:0;background:none;font:inherit;font-size:13px;font-weight:600;color:#1E50E6}
.bq-list{max-height:318px;overflow-y:auto;overscroll-behavior:contain;border-radius:14px;background:#fff;border:1px solid #DFE6F5}
.bq-row{display:flex;align-items:center;gap:12px;width:100%;box-sizing:border-box;padding:10px 12px;border:0;border-bottom:1px solid #E6ECFA;background:none;text-align:left;font:inherit}
.bq-row:last-child{border-bottom:0}
.bq-row:focus-visible{outline:2px solid #1E50E6;outline-offset:-2px}
@media(hover:hover){.bq-row:hover{background:#F4F7FE}}
.bq-row .t{flex:1;min-width:0}
.bq-row .t b{display:-webkit-box;-webkit-line-clamp:2;-webkit-box-orient:vertical;overflow:hidden;font-size:14.5px;line-height:1.35;color:#16244A;word-break:keep-all;overflow-wrap:anywhere}
.bq-row .t small{display:block;margin-top:2px;font-size:12.5px;color:#4A5A80;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.bq-row .t em{font-style:normal;font-weight:700;color:#B93C0A}
.bq-note{display:flex;flex-direction:column;gap:4px;margin-top:12px;font-size:13px;line-height:1.5;color:#3A4A70}
.bq-note b{color:#1E6B45;font-size:13.5px}
.bq-src{margin:10px 2px 0!important;font-size:12px;color:#4A5A80}
/* 주소로 불러오는 표지: 색 표지 위에 겹쳐 두어, 그림이 없으면 색 표지가 그대로 보임 */
.lb-cover.net>img{position:absolute;inset:0;width:100%;height:100%;object-fit:cover;background:#E6ECFA}
''', 'dict-proxy/api/book.js': r'''/* 책 검색 중계 서버 (Vercel Function) — book-20261223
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
'''}

def stop(msg):
    print('중단:', msg); print('아무 파일도 바꾸지 않았습니다.'); sys.exit(1)

if not all(os.path.exists(f) for f in BEFORE): stop('저장소 맨 위 폴더에서 실행해 주세요.')
now = {f: open(f, 'rb').read() for f in BEFORE}
if all(os.path.exists(f) and md(open(f, 'rb').read()) == h for f, h in AFTER.items()):
    print('이미 적용되어 있습니다.'); sys.exit(0)
for f, h in BEFORE.items():
    if md(now[f]) != h: stop(f + ' 내용이 예상과 다릅니다. main 최신본인지 확인해 주세요.')
for f in NEW:
    if os.path.exists(f): stop(f + ' 파일이 이미 있습니다.')
out = {f: b.decode('utf-8') for f, b in now.items()}
for f, old, new in EDITS:
    if out[f].count(old) != 1: stop(f + ' 에서 바꿀 곳을 찾지 못했습니다.')
    out[f] = out[f].replace(old, new)
out.update(NEW)
out = {f: s.encode('utf-8') for f, s in out.items()}
for f, h in AFTER.items():
    if md(out[f]) != h: stop(f + ' 결과가 테스트본과 다릅니다.')
for f, b in out.items():
    with open(f, 'wb') as w: w.write(b)
    print('적용:', f, md(b))
print('완료 - Library 7단계(책 정보 자동 채우기)')
