/* kw-20261220 · cnkw-20270101(코딩 개념 · 코드): 4단계 키워드 모아보기
   - 모으는 곳: 인물(키워드 메모 · 태그) · 캐릭터(키워드 칸 · 칸 메모의 #태그) · 단어(다시 찾기 태그) · 메모 · 브레인스토밍(#태그)
   - 키워드 페이지(#/@kw/키워드): 종류별 묶음 · 종류 거르기 · 함께 쓰인 키워드
   - 키워드 목록(#/@kw/*): 많이 쓴 순 · 가나다순 · 최근 순, 많이 쓴 키워드일수록 크게
   - 여는 곳: 화면 어디서든 #태그 누르기 · 홈 검색창에 #로 시작해 검색 · 홈 맨 아래 '키워드 모아보기' 줄 */
(()=>{
 if(window.SCRAP_GUEST_MODE)return;
 const R=()=>window.archiveRecords;
 const esc=s=>String(s??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
 const norm=t=>String(t||'').replace(/^#+/,'').trim();
 const key=t=>norm(t).toLowerCase();
 const kwList=t=>[...new Set(String(t||'').split(/[\s,，、#]+/).map(x=>x.trim()).filter(Boolean))];
 const hashIn=t=>[...String(t||'').matchAll(/#([^\s#,，、.!?()[\]{}<>"'`]{1,30})/g)].map(m=>m[1]);
 const WORDTAG=['genre','mood','feel','dir','style','situ','assoc'];
 const GROUPS=[['person','인물'],['character','캐릭터'],['word','단어'],['memo','메모'],['diary','일기'],['cnote','코딩']];
 /* ── 모으기 ── */
 let idx=null;
 async function collect(){const all=await R().all();const map=new Map();
  const add=(t,r,g,via)=>{const k=key(t);if(!k)return;let e=map.get(k);if(!e){e={k,label:norm(t),items:new Map(),last:''};map.set(k,e)}
   if(!e.items.has(r.id))e.items.set(r.id,{r,g,via});const u=String(r.updatedAt||'');if(u>e.last)e.last=u};
  for(const r of all){
   if(r.type==='person'){(r.tags||[]).forEach(t=>add(t,r,'person','태그'));(r.notes||[]).filter(n=>n.kind==='키워드').forEach(n=>kwList(n.text).forEach(t=>add(t,r,'person','키워드')))}
   else if(r.type==='character'){(r.secs||[]).forEach(s=>{const ws=s.title==='키워드'?kwList(s.memo):hashIn(s.memo);ws.forEach(t=>add(t,r,'character',s.title==='키워드'?'키워드 칸':s.title+' 칸'))})}
   else if(r.type==='word'){WORDTAG.forEach(f=>(r[f]||[]).forEach(t=>add(t,r,'word','다시 찾기 태그')))}
   else if(r.type==='memo'||r.type==='idea'){(r.tags||[]).forEach(t=>add(t,r,'memo',r.type==='idea'?'브레인스토밍':'메모'))}
   else if(r.type==='diary'){(r.tags||[]).forEach(t=>add(t,r,'diary','일기'))}
   else if(r.type==='cnote'&&(r.kind==='con'||r.kind==='code')){(window.archiveCode?.tagsOf(r)||r.tags||[]).forEach(t=>add(t,r,'cnote','코딩'))}}
  idx=map;return map}
 const titleOf=r=>r.type==='word'?r.term:r.type==='person'||r.type==='character'?r.name:(r.title||(r.type==='diary'?r.tplName||`${r.date} 일기`:String(r.text||'').slice(0,40))||'제목 없음');
 const subOf=(r,via)=>{if(r.type==='word')return r.meaning||'';if(r.type==='person')return [r.desc,via].filter(Boolean).join(' · ');if(r.type==='character')return [r.role,via].filter(Boolean).join(' · ');if(r.type==='diary')return [r.date,String(window.archiveDiaryTpl?.snip(r)??r.text??'').replace(/\s+/g,' ').slice(0,60)].filter(Boolean).join(' · ');return String(r.text||'').replace(/\s+/g,' ').slice(0,60)};
 const openAttr=r=>r.type==='person'?`data-person-open="${esc(r.id)}"`:r.type==='character'?`data-char-open="${esc(r.id)}"`:r.type==='word'?`data-word-open="${esc(r.id)}"`:r.type==='cnote'?`data-cnote-open="${esc(r.id)}"`:`data-memo-open="${esc(r.id)}"`;
 const ini=r=>esc(r.type==='diary'?'📔':r.type==='cnote'?(r.kind==='code'?'✂️':'📘'):String(titleOf(r)||'?').trim().slice(0,1));
 const icOf=x=>{const img=x.r.type==='person'?x.r.icon:x.r.type==='character'?x.r.cover:'';return img?`<img class="kw-ic ${x.g} kw-img" src="${esc(img)}" alt="">`:`<span class="kw-ic ${x.g}">${ini(x.r)}</span>`};
 const badge=(r,via)=>r.type==='person'?'인물':r.type==='character'?'캐릭터':r.type==='word'?'단어':r.type==='diary'?'일기':r.type==='cnote'?(r.kind==='code'?'코드':'개념'):via==='브레인스토밍'?'브레인스토밍':'메모';
 /* ── 이동 ── */
 function openKw(t){const st=window.archiveArea;if(!st)return;st.item=t==='*'?'*':norm(t);window.archiveShow?.('kw')}
 /* ── 화면 ── */
 const ui={filter:'',sort:(()=>{try{return localStorage.getItem('kw-sort')||'count'}catch{return 'count'}})(),q:''};
 async function view(v,item){await collect();if(item==='*'||!item){listPage(v);return}
  if(ui.last!==key(item)){ui.filter='';ui.last=key(item)}
  const e=idx.get(key(item));window.archiveCrumb?.([['kw','키워드 모아보기'],['','#'+norm(item)]]);
  if(!e){v.innerHTML=`<div class="wpage-h"><div><span class="wst big">키워드</span><h2 class="wterm">#${esc(norm(item))}</h2><h3>이 키워드가 붙은 기록이 없습니다.</h3></div></div><button type="button" class="btn" data-kw-open="*">키워드 모아보기</button>`;return}
  const items=[...e.items.values()];const cnt=g=>items.filter(x=>x.g===g).length;if(ui.filter&&!cnt(ui.filter))ui.filter='';
  const rel=new Map();items.forEach(x=>{for(const [k2,e2] of idx){if(k2!==e.k&&e2.items.has(x.r.id))rel.set(k2,(rel.get(k2)||0)+1)}});
  const relTop=[...rel.entries()].sort((a,b)=>b[1]-a[1]).slice(0,10);
  const row=x=>`<button type="button" class="panel kw-row" ${openAttr(x.r)}>${icOf(x)}<span class="kw-row-b"><b>${esc(titleOf(x.r))}</b><span>${esc(subOf(x.r,x.via))}</span></span><em>${esc(badge(x.r,x.via))}</em></button>`;
  v.innerHTML=`<div class="wpage-h"><div><span class="wst big">키워드</span><h2 class="wterm">#${esc(e.label)}</h2><h3>기록 ${items.length}개 · ${GROUPS.filter(([g])=>cnt(g)).map(([g,n])=>`${n} ${cnt(g)}`).join(' · ')}</h3></div></div>
   <div class="plan-chips kw-f"><button type="button" data-kwf="" class="${ui.filter?'':'on'}">전체 ${items.length}</button>${GROUPS.filter(([g])=>cnt(g)).map(([g,n])=>`<button type="button" data-kwf="${g}" class="${ui.filter===g?'on':''}">${n} ${cnt(g)}</button>`).join('')}</div>
   ${GROUPS.filter(([g])=>cnt(g)&&(!ui.filter||ui.filter===g)).map(([g,n])=>`<h4 class="memo-h">${n} <span>${cnt(g)}</span></h4>${items.filter(x=>x.g===g).sort((a,b)=>String(b.r.updatedAt||'').localeCompare(String(a.r.updatedAt||''))).map(row).join('')}`).join('')}
   ${relTop.length?`<div class="kw-rel"><span>함께 쓰인 키워드</span>${relTop.map(([k2,n])=>`<button type="button" class="kw-tag" data-kw-open="${esc(idx.get(k2).label)}">#${esc(idx.get(k2).label)} <i>${n}</i></button>`).join('')}</div>`:''}`}
 function listPage(v){window.archiveCrumb?.([['','키워드 모아보기']]);const all=[...idx.values()];const total=new Set(all.flatMap(e=>[...e.items.keys()])).size;
  const draw=()=>{const q=key(ui.q);const l=all.filter(e=>!q||e.k.includes(q)).sort(ui.sort==='name'?(a,b)=>a.label.localeCompare(b.label,'ko'):ui.sort==='recent'?(a,b)=>b.last.localeCompare(a.last)||b.items.size-a.items.size:(a,b)=>b.items.size-a.items.size||a.label.localeCompare(b.label,'ko'));
   const sizes=[...all].map(e=>e.items.size).sort((a,b)=>b-a),t1=sizes[Math.floor(sizes.length*.15)]||99,t2=sizes[Math.floor(sizes.length*.4)]||99;
   const by=e=>GROUPS.map(([g,n])=>{const c=[...e.items.values()].filter(x=>x.g===g).length;return c?`${n} ${c}`:''}).filter(Boolean).join(' · ');
   body.innerHTML=l.length?`<div class="panel kw-cloud">${l.map(e=>{const n=e.items.size;return `<button type="button" class="kw-tag ${n>=t1&&n>1?'l':n>=t2&&n>1?'m':''}" data-kw-open="${esc(e.label)}">#${esc(e.label)} <i>${n}</i></button>`}).join('')}</div>
    <div class="kw-list">${l.map(e=>`<button type="button" class="panel kw-li" data-kw-open="${esc(e.label)}"><b>#${esc(e.label)}</b><span>${esc(by(e))}</span><em>${e.items.size}</em></button>`).join('')}</div>`
    :`<div class="panel area-empty"><b>${all.length?'맞는 키워드가 없습니다':'아직 키워드가 없습니다'}</b><p>인물의 키워드 메모 · 단어의 다시 찾기 태그 · 메모와 일기의 #태그 · 캐릭터의 키워드 칸이 여기에 모입니다.</p></div>`};
  v.innerHTML=`<div class="wpage-h"><div><span class="wst big">키워드</span><h2 class="wterm">키워드 모아보기</h2><h3>키워드 ${all.length}개 · 기록 ${total}개</h3></div></div>
   <div class="memo-tools"><input id="kwQ" type="search" placeholder="키워드 검색" value="${esc(ui.q)}" autocomplete="off"></div>
   <div class="ppl-sort kw-sort" role="group" aria-label="정렬">${[['count','많이 쓴 순'],['name','가나다순'],['recent','최근 순']].map(([k,n])=>`<button type="button" data-kwsort="${k}" class="${ui.sort===k?'on':''}">${n}</button>`).join('')}</div><div id="kwBody"></div>`;
  const body=v.querySelector('#kwBody');draw();v.querySelector('#kwQ').addEventListener('input',e=>{ui.q=e.target.value;draw()})}
 /* ── 홈 줄 · 검색 추천 ── */
 async function addHomeRow(){const body=document.getElementById('areaHomeBody');if(!body||!body.querySelector('.area-cards')||body.querySelector('.kw-homerow'))return;
  const html=`<button type="button" class="panel kw-homerow" data-kw-open="*"><span class="kw-hic" aria-hidden="true">🏷</span><b>키워드 모아보기</b><span class="muted" data-kw-n>…</span><span class="muted">열기 →</span></button>`;
  const tr=body.querySelector('.rtrash-row');if(tr)tr.insertAdjacentHTML('beforebegin',html);else body.insertAdjacentHTML('beforeend',html);
  try{await collect();const n=document.querySelector('.kw-homerow [data-kw-n]');if(n)n.textContent=idx.size?`${idx.size}개`:'아직 없음'}catch{}}
 let sugSeq=0;
 async function suggest(inp){const s=inp.closest('.area-search');if(!s)return;let box=s.nextElementSibling?.classList.contains('kw-drop')?s.nextElementSibling:null;const v=inp.value.trim();
  if(!v.startsWith('#')){box?.remove();return}const seq=++sugSeq;await collect();if(seq!==sugSeq)return;const q=key(v);
  const l=[...idx.values()].filter(e=>!q||e.k.includes(q)).sort((a,b)=>(b.k.startsWith(q)?1:0)-(a.k.startsWith(q)?1:0)||b.items.size-a.items.size).slice(0,6);
  if(!box){box=document.createElement('div');box.className='panel kw-drop';s.after(box)}
  box.innerHTML=l.length?l.map((e,i)=>`<button type="button" class="${i?'':'on'}" data-kw-open="${esc(e.label)}"><span class="kw-tag">#${esc(e.label)}</span><i>기록 ${e.items.size}개</i></button>`).join('')+'<p>Enter를 누르면 첫 키워드로 · 일반 검색 결과는 아래</p>':'<p>맞는 키워드가 없습니다. 일반 검색 결과는 아래에 나옵니다.</p>'}
 /* 캐릭터 칸 메모의 #태그를 누를 수 있게 */
 function linkify(root){root.querySelectorAll('.csec-memo:not([data-kwl])').forEach(p=>{p.dataset.kwl='1';p.innerHTML=p.innerHTML.replace(/(^|[\s>])#([^\s#<,，、.!?()]{1,30})/g,(m,a,t)=>`${a}<button type="button" class="kw-inl" data-kw-open="${esc(t)}">#${esc(t)}</button>`)})}
 /* ── 누르기 ── */
 document.addEventListener('click',e=>{const t=e.target;let b;
  if((b=t.closest('#crumb [data-area="kw"]'))){e.preventDefault();e.stopImmediatePropagation();openKw('*');return}
  if((b=t.closest('[data-kw-open]'))){e.preventDefault();e.stopImmediatePropagation();const s=document.querySelector('.kw-drop');s?.remove();openKw(b.dataset.kwOpen);return}
  if(t.closest('.memo-sheet,.plan-sheet'))return;
  if((b=t.closest('.ppl-tag,.memo-card-m em,.wdlist .memo-tag.plain'))){const txt=norm(b.textContent);if(!txt)return;e.preventDefault();e.stopImmediatePropagation();openKw(txt);return}
  if((b=t.closest('[data-kwf]'))){e.preventDefault();ui.filter=b.dataset.kwf;window.archiveRefresh?.();return}
  if((b=t.closest('[data-kwsort]'))){e.preventDefault();ui.sort=b.dataset.kwsort;try{localStorage.setItem('kw-sort',ui.sort)}catch{}window.archiveRefresh?.();return}
 },true);
 document.addEventListener('input',e=>{if(e.target.id==='areaSearch')suggest(e.target)});
 document.addEventListener('keydown',e=>{if(e.target.id==='areaSearch'&&e.key==='Enter'&&!e.isComposing){const f=document.querySelector('.kw-drop [data-kw-open]');if(f&&e.target.value.trim().startsWith('#')){e.preventDefault();f.click()}}},true);
 const start=()=>{addHomeRow();const v=document.getElementById('view');if(v)new MutationObserver(()=>{addHomeRow();linkify(v)}).observe(v,{childList:true,subtree:true})};
 if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',start);else start();
 window.archiveKw={view,collect,open:openKw};
})();
