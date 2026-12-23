/* booksearch-20261223: Library 7단계 — 책 정보 자동 채우기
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
