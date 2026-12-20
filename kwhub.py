# 웹사이트 개선 · 4단계 키워드 모아보기 (kw-20261220)
# 1) 모으는 곳: 인물(키워드 메모 · 태그) · 캐릭터(키워드 칸 · 칸 메모의 #태그) · 단어(다시 찾기 태그) · 메모 · 브레인스토밍(#태그)
# 2) 키워드 페이지: 종류별 묶음 · 종류 거르기 · 함께 쓰인 키워드 · 누르면 그 기록으로
# 3) 여는 곳: 화면 어디서든 #태그 누르기 + 홈 검색창에 #로 시작하면 키워드 추천(Enter로 바로 열기)
# 4) 키워드 목록 페이지: 홈 맨 아래 '키워드 모아보기' 줄(기록 휴지통 위) · 많이 쓴 순 · 가나다순 · 최근 순 · 많이 쓴 키워드일수록 크게
# ※ 새 파일: kw.js · kw.css / 바뀌는 파일: areas.js(키워드 페이지 주소 연결) · index.html / 게스트 화면(guest-app.html) 수정 없음 · 기존 기록 그대로
# 사용: 사이트 폴더에서 python3 kwhub.py  (여러 번 실행해도 결과 같음)
# 되돌리기: 만들어진 .bak 파일로 index.html 복원, areas.js는 이전 버전으로, kw.js · kw.css 삭제
import pathlib, shutil, sys, datetime, hashlib

MARK = 'kw-20261220'
idx, guest = pathlib.Path('index.html'), pathlib.Path('guest-app.html')
for f in (idx, guest, pathlib.Path('areas.js'), pathlib.Path('records.js'), pathlib.Path('chars.js'), pathlib.Path('story.js')):
    if not f.exists(): sys.exit(f'{f}을(를) 찾지 못했습니다. 사이트 폴더(sns-data)에서 실행해 주세요. 중단합니다.')
s = idx.read_text(encoding='utf-8')
g_md5 = hashlib.md5(guest.read_bytes()).hexdigest()
stamp = datetime.datetime.now().strftime('%Y%m%d-%H%M%S')
changed = []
if 'people.js?v=link-20261220' not in s:
    sys.exit('index.html에 3단계 기능 연결(link) 적용 내용이 없습니다. main 최신 내용에서 브랜치를 만들었는지 확인해 주세요. 중단합니다.')

FILES = {
 'kw.js': r'''/* kw-20261220: 4단계 키워드 모아보기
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
 const GROUPS=[['person','인물'],['character','캐릭터'],['word','단어'],['memo','메모']];
 /* ── 모으기 ── */
 let idx=null;
 async function collect(){const all=await R().all();const map=new Map();
  const add=(t,r,g,via)=>{const k=key(t);if(!k)return;let e=map.get(k);if(!e){e={k,label:norm(t),items:new Map(),last:''};map.set(k,e)}
   if(!e.items.has(r.id))e.items.set(r.id,{r,g,via});const u=String(r.updatedAt||'');if(u>e.last)e.last=u};
  for(const r of all){
   if(r.type==='person'){(r.tags||[]).forEach(t=>add(t,r,'person','태그'));(r.notes||[]).filter(n=>n.kind==='키워드').forEach(n=>kwList(n.text).forEach(t=>add(t,r,'person','키워드')))}
   else if(r.type==='character'){(r.secs||[]).forEach(s=>{const ws=s.title==='키워드'?kwList(s.memo):hashIn(s.memo);ws.forEach(t=>add(t,r,'character',s.title==='키워드'?'키워드 칸':s.title+' 칸'))})}
   else if(r.type==='word'){WORDTAG.forEach(f=>(r[f]||[]).forEach(t=>add(t,r,'word','다시 찾기 태그')))}
   else if(r.type==='memo'||r.type==='idea'){(r.tags||[]).forEach(t=>add(t,r,'memo',r.type==='idea'?'브레인스토밍':'메모'))}}
  idx=map;return map}
 const titleOf=r=>r.type==='word'?r.term:r.type==='person'||r.type==='character'?r.name:(r.title||String(r.text||'').slice(0,40)||'제목 없음');
 const subOf=(r,via)=>{if(r.type==='word')return r.meaning||'';if(r.type==='person')return [r.desc,via].filter(Boolean).join(' · ');if(r.type==='character')return [r.role,via].filter(Boolean).join(' · ');return String(r.text||'').replace(/\s+/g,' ').slice(0,60)};
 const openAttr=r=>r.type==='person'?`data-person-open="${esc(r.id)}"`:r.type==='character'?`data-char-open="${esc(r.id)}"`:r.type==='word'?`data-word-open="${esc(r.id)}"`:`data-memo-open="${esc(r.id)}"`;
 const ini=r=>esc(String(titleOf(r)||'?').trim().slice(0,1));
 const badge=(r,via)=>r.type==='person'?'인물':r.type==='character'?'캐릭터':r.type==='word'?'단어':via==='브레인스토밍'?'브레인스토밍':'메모';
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
  const row=x=>`<button type="button" class="panel kw-row" ${openAttr(x.r)}><span class="kw-ic ${x.g}">${ini(x.r)}</span><span class="kw-row-b"><b>${esc(titleOf(x.r))}</b><span>${esc(subOf(x.r,x.via))}</span></span><em>${esc(badge(x.r,x.via))}</em></button>`;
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
    :`<div class="panel area-empty"><b>${all.length?'맞는 키워드가 없습니다':'아직 키워드가 없습니다'}</b><p>인물의 키워드 메모 · 단어의 다시 찾기 태그 · 메모의 #태그 · 캐릭터의 키워드 칸이 여기에 모입니다.</p></div>`};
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
''',
 'kw.css': r'''/* kw-20261220: 키워드 모아보기 */
.kw-f{margin:2px 0 10px}
.kw-row{display:flex;align-items:center;gap:12px;width:100%;padding:12px 14px!important;margin:0 0 8px;border:0;font:inherit;color:inherit;text-align:left;cursor:pointer}
.kw-row-b{display:flex;flex-direction:column;gap:2px;min-width:0}
.kw-row-b b{font-size:15px;color:#16244A}.kw-row-b span{font-size:12.5px;color:#5B6B90;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.kw-row em{margin-left:auto;flex:0 0 auto;font-style:normal;font-size:11px;font-weight:700;color:#5B6B90;background:#EEF2F8;border-radius:6px;padding:1px 7px}
.kw-ic{flex:0 0 40px;height:40px;border-radius:12px;display:flex;align-items:center;justify-content:center;font-weight:700;color:#1E50E6;background:linear-gradient(135deg,#DCE7FF,#F0E6FF)}
.kw-ic.character{background:#12A38A;color:#fff}.kw-ic.word{background:#FFF1E6;color:#C25A12}.kw-ic.memo{background:#EEF2F8;color:#5B6B90}
.kw-rel{display:flex;flex-wrap:wrap;gap:6px;align-items:center;margin:14px 0 4px}.kw-rel>span{font-size:12px;color:#8A97B8;font-weight:700;margin-right:2px}
.kw-tag{display:inline-flex;align-items:center;gap:4px;padding:5px 12px;border-radius:999px;background:#EEF3FF;color:#1E50E6;font:inherit;font-size:13px;font-weight:600;border:0;cursor:pointer}
.kw-tag i{font-style:normal;font-size:11px;color:#8A97B8;font-weight:600}
.kw-cloud{display:flex;flex-wrap:wrap;gap:8px;padding:14px!important;margin:0 0 12px}
.kw-cloud .kw-tag.l{font-size:17px;padding:7px 15px}.kw-cloud .kw-tag.m{font-size:15px;padding:6px 13px}
.kw-sort{margin:0 0 10px}
.kw-list{display:flex;flex-direction:column;gap:8px}
.kw-li{display:flex;align-items:center;gap:10px;width:100%;padding:12px 14px!important;border:0;font:inherit;color:inherit;text-align:left;cursor:pointer}
.kw-li b{font-size:15px;color:#1E50E6}.kw-li span{font-size:12.5px;color:#5B6B90}.kw-li em{margin-left:auto;font-style:normal;font-size:12px;font-weight:700;color:#8A97B8}
.kw-homerow{display:flex;align-items:center;gap:10px;width:100%;margin:14px 0 4px;padding:14px 16px!important;border:0;font:inherit;color:inherit;text-align:left;cursor:pointer}
.kw-homerow b{font-size:15px;color:#16244A}.kw-homerow [data-kw-n]{margin-left:auto}.kw-hic{font-size:18px}
.kw-homerow+.rtrash-row{margin-top:8px}
.kw-drop{margin:-4px 0 12px;padding:8px!important;display:flex;flex-direction:column;gap:2px;border:1.5px solid #C9D8FB!important}
.kw-drop button{display:flex;align-items:center;gap:8px;padding:8px 10px;border-radius:10px;border:0;background:none;font:inherit;cursor:pointer;text-align:left}
.kw-drop button.on{background:#EEF3FF}.kw-drop button i{margin-left:auto;font-style:normal;font-size:12px;color:#8A97B8}
.kw-drop p{margin:4px 10px 2px;font-size:12px;color:#8A97B8}
.ppl-tag,.memo-card-m em,.wdlist .memo-tag.plain{cursor:pointer}
.kw-inl{border:0;background:#EEF3FF;color:#1E50E6;font:inherit;font-weight:600;border-radius:999px;padding:0 8px;cursor:pointer}
''',
 'areas.js': r'''/* areas-20261218: 영역 구조(홈 · 스크랩 · 기록 · 업무 · 스토리) — A단계 뼈대
   - 하단 탭(휴대폰) · 아이콘 레일(태블릿) · 사이드바(컴퓨터)
   - 홈 대시보드, 기록·업무 영역 첫 화면 틀
   - 스크랩 화면은 기존 코드를 그대로 사용 */
(()=>{
 if(window.SCRAP_GUEST_MODE)return; /* 게스트 화면에서는 작동하지 않음 */
 const PHONE='(max-width:699px)',SIDE='(min-width:1024px)';
 const esc=s=>String(s??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
 const IC={
  home:'<path d="M4 11l8-7 8 7v9h-5v-6H9v6H4z"/>',
  scrap:'<path d="M7 3h10a1 1 0 0 1 1 1v17l-6-4-6 4V4a1 1 0 0 1 1-1z"/>',
  records:'<path d="M5 4h10l4 4v12H5z"/><path d="M15 4v4h4M8 12h8M8 16h5"/>',
  work:'<rect x="3" y="7" width="18" height="13" rx="2"/><path d="M9 7V5h6v2M3 12h18"/>',
  memo:'<path d="M5 4h14v16H5z"/><path d="M8 9h8M8 13h8M8 17h5"/>',
  diary:'<path d="M6 3h11a2 2 0 0 1 2 2v16H8a2 2 0 0 1-2-2z"/><path d="M6 17a2 2 0 0 1 2-2h11"/>',
  idea:'<path d="M9 18h6M10 21h4M12 3a6 6 0 0 0-4 10.5c.8.8 1 1.5 1 2.5h6c0-1 .2-1.7 1-2.5A6 6 0 0 0 12 3z"/>',
  schedule:'<rect x="3" y="5" width="18" height="16" rx="2"/><path d="M3 10h18M8 3v4M16 3v4"/>',
  project:'<path d="M3 7a2 2 0 0 1 2-2h4l2 2h8a2 2 0 0 1 2 2v8a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2z"/>',
  goal:'<circle cx="12" cy="12" r="8"/><circle cx="12" cy="12" r="4"/><circle cx="12" cy="12" r=".6"/>',
  story:'<path d="M12 6c-2-1.5-5-2-8-1.5V19c3-.5 6 0 8 1.5 2-1.5 5-2 8-1.5V4.5c-3-.5-6 0-8 1.5z"/><path d="M12 6v14.5"/>',
  words:'<path d="M4 18l4.5-12L13 18M5.7 14h5.6"/><path d="M15 10.5c.6-.6 1.4-1 2.4-1 1.6 0 2.6.9 2.6 2.4V18m0-3.5c-.8 2.3-2.2 3.6-3.7 3.6-1.2 0-2-.7-2-1.8 0-1.6 1.8-2.3 5.7-2.3"/>',
  characters:'<circle cx="12" cy="8" r="4"/><path d="M4 21c1-4.2 4-6.5 8-6.5s7 2.3 8 6.5"/>',
  relations:'<circle cx="6" cy="7" r="2.5"/><circle cx="18" cy="7" r="2.5"/><circle cx="12" cy="18" r="2.5"/><path d="M8.3 8.2l2.6 7.6M15.7 8.2l-2.6 7.6M8.5 7h7"/>',
  people:'<circle cx="9" cy="8" r="3.2"/><path d="M3.5 19c.8-3.4 3-5.2 5.5-5.2s4.7 1.8 5.5 5.2"/><path d="M15 6.2a3 3 0 1 1 1.6 5.6M17 13.9c2 .5 3.2 2.2 3.6 5.1"/>'};
 const icon=(n,s=22)=>`<svg width="${s}" height="${s}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">${IC[n]||''}</svg>`;
 const AREAS={
  scrap:{name:'Scrap',ko:'스크랩',sub:Object.entries(platforms).map(([k,v])=>[k,k==='naverblog'?'블로그':k==='twitter'?'X':v.name])},
  records:{name:'Memories',ko:'메모 · 일기 · 브레인스토밍',sub:[['memo','Memo'],['diary','Diary'],['idea','Brainstorm']],stage:{memo:'B',diary:'C',idea:'B'}},
  work:{name:'Work',ko:'일정 · 프로젝트 · 목표',sub:[['schedule','Schedule'],['project','Project'],['goal','Goal']],stage:{schedule:'C',project:'D',goal:'D'}},
  story:{name:'Story',ko:'단어 · 캐릭터 · 관계도 · 실존 인물',sub:[['words','Words'],['characters','Characters'],['relations','Relations'],['people','People']],stage:{words:'Story 1',characters:'Story 2',relations:'Story 3',people:'Story 4'}}};
 const DESC={memo:['아직 메모가 없습니다','빠르게 적고, 고정하고, 색으로 구분하는 메모장입니다.'],
  diary:['아직 일기가 없습니다','날짜별 한 편, 사진과 오늘의 기분을 함께 남기는 일기장입니다.'],
  idea:['아직 아이디어가 없습니다','떠오른 생각을 카드로 적고 묶음별로 정리하는 보드입니다.'],
  schedule:['예정된 할 일이 없습니다','마감일과 중요도로 할 일을 관리하고 달력에서 한눈에 봅니다.'],
  project:['진행 중인 프로젝트가 없습니다','상태·기간과 관련 메모·스크랩을 한 페이지에 모읍니다.'],
  goal:['설정한 목표가 없습니다','목표 → 세부 결과 → 할 일로 나누고 진행률을 확인합니다.'],
  words:['아직 단어가 없습니다','분류별로 단어·뜻·예문을 모으는 집필용 단어 저장소입니다.'],
  characters:['캐릭터 설정 카드','단어 저장소의 분류에서 카드를 가져와 이름·설정·첨부를 정리합니다.'],
  relations:['인물 관계도 배치판','인물을 배치하고 연결선에 관계·사건을 적고, 기록에서 감정선을 추적합니다.'],
  people:['실존 인물 참고 카드','나무위키 · 위키백과 링크와 문서 내용으로 정보를 정리하고, 캐릭터 참고 메모를 붙입니다.']};
 const st={area:'home',sub:{records:'memo',work:'schedule',story:'words'},q:'',day:'',item:''};
 const PAGE={proj:['work','project'],goalv:['work','goal'],wcat:['story','words'],word:['story','words'],char:['story','characters'],rboard:['story','relations'],person:['story','people'],kw:['home','kw']};let searchSeq=0;
 window.archiveArea=st;
 /* ── 주소(#/@home, #/@records/memo, #/@work/schedule, #/@scrap) ── */
 const hashOf=()=>st.area==='day'?'#/@day/'+st.day:PAGE[st.area]?'#/@'+st.area+'/'+encodeURIComponent(st.item):st.area==='scrap'?(route.platform?'#/'+encodeURIComponent(route.platform)+(route.folder?'/'+encodeURIComponent(route.folder):''):'#/@scrap'):st.area==='home'?'#/':'#/@'+st.area+'/'+st.sub[st.area];
 const setHash=()=>{try{history.replaceState({navkit:1,p:route.platform,f:route.folder,navDepth:0,area:st.area},'',hashOf())}catch{}};
 (()=>{const h=location.hash||'';const dm=/^#\/@day\/(\d{4}-\d{2}-\d{2})/.exec(h);if(dm){st.area='day';st.day=dm[1];return}const pm=/^#\/@(proj|goalv|wcat|word|char|rboard|person|kw)\/([^/?#]+)/.exec(h);if(pm){st.area=pm[1];st.item=decodeURIComponent(pm[2]);return}const m=/^#\/@(records|work|scrap|story)(?:\/([a-z]+))?/.exec(h);
  if(m){st.area=m[1];if(m[2]&&AREAS[m[1]].sub.some(x=>x[0]===m[2]))st.sub[m[1]]=m[2]}
  else if(/^#\/[^@]/.test(h))st.area='scrap';else st.area='home'})();
 /* ── 기존 화면 그리기·이동 감싸기 ── */
 const origRender=render;
 render=function(){if(st.area!=='scrap'){drawArea();return}origRender.apply(this,arguments);decorateScrap()};
 const prevGo=go;
 go=function(p=null,f=null){st.area='scrap';const r=prevGo(p,f);if(!p&&!f)render();setHash();syncNav();return r};
 window.go=go;
 const show=(area,sub)=>{st.area=area;if(sub)st.sub[area]=sub;if(area==='scrap'){go(null,null);return}
  route.platform=null;route.folder=null;st.q='';render();setHash();syncNav();scrollTo({top:0})};
 window.archiveShow=show;window.archiveCrumb=parts=>crumb(parts);
 /* 경로의 「홈」·사이트 제목 → 홈 대시보드 */
 document.addEventListener('click',e=>{
  const h=e.target.closest('#crumb [data-nav="home"],#archiveTitle,#archiveEyebrow');
  if(h){e.preventDefault();e.stopPropagation();show('home');return}
  const a=e.target.closest('[data-area]');if(a){e.preventDefault();e.stopPropagation();const [ar,sb]=a.dataset.area.split('/');
   if(ar==='scrap'&&sb){go(sb,null);return}show(ar,sb);return}
  const dy=e.target.closest('[data-day]');if(dy&&window.archivePlan){e.preventDefault();e.stopPropagation();st.day=dy.dataset.day;show('day');return}
  const p=e.target.closest('[data-area-post]');if(p){e.preventDefault();e.stopPropagation();const x=posts.find(y=>y.id===p.dataset.areaPost);if(x)go(x.platform,x.folderId)}
 },true);
 /* ── 스크랩 화면 꾸미기: 경로에 「스크랩」 추가, 플랫폼 탭 ── */
 function decorateScrap(){const c=$('crumb');if(c&&!c.querySelector('.area-crumb-scrap')){const home=c.querySelector('[data-nav="home"]');
   if(home){home.textContent='Home';const sep=document.createElement('span');sep.textContent='›';const b=document.createElement('button');b.type='button';b.dataset.area='scrap';b.className='area-crumb-scrap';b.textContent='Scrap';
    if(route.platform)home.after(sep,b);else{const s2=document.createElement('strong');s2.className='area-crumb-scrap';s2.textContent='Scrap';home.after(sep,s2)}}}
  const v=$('view');if(!v||!route.platform||v.querySelector('.area-seg'))return;
  const seg=document.createElement('div');seg.className='area-seg area-seg-scrap';seg.setAttribute('role','tablist');
  seg.innerHTML=AREAS.scrap.sub.map(([k,n])=>`<button type="button" role="tab" data-area="scrap/${k}" class="${k===route.platform?'on':''}" aria-selected="${k===route.platform}">${esc(n)}</button>`).join('');
  v.prepend(seg)}
 /* ── 홈 · 기록 · 업무 화면 ── */
 function crumb(parts){const c=$('crumb');if(!c)return;
  c.innerHTML=`<button data-nav="home">Home</button>`+parts.map((p,i)=>`<span>›</span>${i===parts.length-1?`<strong>${esc(p[1])}</strong>`:`<button type="button" data-area="${p[0]}">${esc(p[1])}</button>`}`).join('')}
 const fmt=s=>{const d=new Date(s);return isNaN(d)?'':`${d.getMonth()+1}. ${d.getDate()}.`};
 const recent=n=>[...posts].sort((a,b)=>String(b.createdAt||'').localeCompare(String(a.createdAt||''))).slice(0,n);
 const postRow=p=>{const f=folders.find(x=>x.id===p.folderId);return `<button type="button" class="area-row" data-area-post="${esc(p.id)}"><span class="area-row-t">${esc(p.title||'제목 없음')}</span><span class="area-row-m">${esc(platforms[p.platform]?.name||'')}${f?' · '+esc(f.name):''} · ${fmt(p.createdAt)}</span></button>`};
 function drawHome(v){crumb([]);$('crumb').innerHTML='<strong>Home</strong>';
  const nF=folders.length,nP=posts.length;
  v.innerHTML=`<div class="area-search"><input id="areaSearch" type="search" autocomplete="off" placeholder="전체 검색 · 스크랩 · 메모 · 일기 · 할 일 · 프로젝트" value="${esc(st.q)}" aria-label="전체 기록 검색"></div>
  <div id="areaHomeBody"></div>`;
  const body=$('areaHomeBody');
  const draw=()=>{const q=st.q.trim().toLocaleLowerCase();
   if(q){const list=posts.filter(p=>[p.title,p.summary,(p.keywords||[]).join(' '),folders.find(f=>f.id===p.folderId)?.name||''].join(' ').toLocaleLowerCase().includes(q));
    const seq=++searchSeq;
    const paint=recs=>{if(seq!==searchSeq)return;body.innerHTML=`<div class="section-head"><div><h2>검색 결과</h2><h3>기록 ${recs.length}개 · 스크랩 ${list.length}개</h3></div></div>${recs.length?`<div class="area-list panel">${recs.slice(0,30).map(recRow).join('')}</div>`:''}<div class="area-list panel">${list.slice(0,30).map(postRow).join('')||'<p class="area-empty-t">찾는 스크랩이 없습니다.</p>'}</div>`};
    paint([]);(window.archiveRecords?.all()||Promise.resolve([])).then(all=>paint(all.filter(r=>r.type!=='wcat'&&r.type!=='pcat'&&!(r.type==='relation'&&r.kind!=='board')&&[r.title,r.text,(r.tags||[]).join(' '),r.topic||''].join(' ').toLocaleLowerCase().includes(q)))).catch(()=>{});return}
   body.innerHTML=`<div id="areaToday">${window.archivePlan?'':`<div class="section-head"><div><h2>오늘</h2><h3>${new Date().getMonth()+1}월 ${new Date().getDate()}일 · 할 일과 기록을 한눈에</h3></div></div>
   <div class="area-today">
    <button type="button" class="panel area-tile" data-area="work/schedule">${icon('schedule')}<b>오늘 할 일</b><span>0개 · 일정 기능 준비 중</span></button>
    <button type="button" class="panel area-tile" data-area="records/diary">${icon('diary')}<b>오늘 일기</b><span>아직 없음 · 일기 기능 준비 중</span></button>
   </div>`}</div>
   <div class="section-head"><div><h2>영역</h2><h3>Scrap · Memories · Work · Story로 이동합니다.</h3></div></div>
   <div class="area-cards">
    <button type="button" class="panel area-card" data-area="scrap">${icon('scrap',26)}<div><strong>Scrap</strong><div class="muted">플랫폼 4개 · 폴더 ${nF}개 · 스크랩 ${nP}개</div></div><span class="muted">열기 →</span></button>
    <button type="button" class="panel area-card" data-area="records">${icon('records',26)}<div><strong>Memories</strong><div class="muted">메모 · 일기 · 브레인스토밍<span id="areaRecCount"></span></div></div><span class="muted">열기 →</span></button>
    <button type="button" class="panel area-card" data-area="work">${icon('work',26)}<div><strong>Work</strong><div class="muted">일정 · 프로젝트 · 목표<span id="areaWorkCount"></span></div></div><span class="muted">열기 →</span></button>
    <button type="button" class="panel area-card" data-area="story">${icon('story',26)}<div><strong>Story</strong><div class="muted">단어 · 캐릭터 · 관계도 · 인물<span id="areaStoryCount"></span></div></div><span class="muted">열기 →</span></button>
   </div>
   <div id="areaRecent"></div>
   <div class="section-head"><div><h2>최근 스크랩</h2><h3>마지막으로 저장한 스크랩입니다.</h3></div></div>
   <div class="area-list panel">${recent(4).map(postRow).join('')||'<p class="area-empty-t">아직 스크랩이 없습니다.</p>'}</div>`;
   if(window.archivePlan){const tb=$('areaToday');if(tb)window.archivePlan.viewToday(tb).catch(()=>{})}
   if(window.archiveMemo){window.archiveMemo.recent(4).then(rs=>{const box=$('areaRecent');if(box&&rs.length)box.innerHTML=`<div class="section-head"><div><h2>최근 기록</h2><h3>Memo · Brainstorm에서 마지막으로 고친 기록입니다.</h3></div></div><div class="area-list panel">${rs.map(recRow).join('')}</div>`;
    window.archiveRecords.all().then(all=>{const n=all.filter(r=>['memo','idea','diary'].includes(r.type)).length,c=$('areaRecCount');if(c&&n)c.textContent=` · 기록 ${n}개`;
     const np=all.filter(r=>r.type==='project'&&r.status!=='done').length,ng=all.filter(r=>r.type==='goal').length,w=$('areaWorkCount');if(w&&(np||ng))w.textContent=` · 진행 프로젝트 ${np} · 목표 ${ng}`;
     const nw=all.filter(r=>r.type==='word').length,nc=all.filter(r=>r.type==='character').length,npp=all.filter(r=>r.type==='person').length,sw=$('areaStoryCount');if(sw&&(nw||nc||npp))sw.textContent=[nw?` · 단어 ${nw}개`:'',nc?` · 캐릭터 ${nc}명`:'',npp?` · 인물 ${npp}명`:''].join('')})}).catch(()=>{})}};
  draw();const inp=$('areaSearch');inp.addEventListener('input',()=>{st.q=inp.value;draw()})}
 const RT={memo:'Memo',idea:'Brainstorm',diary:'Diary',task:'할 일',project:'Project',goal:'Goal',word:'Word',character:'Character',relation:'Relations',person:'People'};
 const recRow=r=>{const at=r.type==='person'?`data-person-open="${esc(r.id)}"`:r.type==='relation'?`data-rboard-open="${esc(r.id)}"`:r.type==='character'?`data-char-open="${esc(r.id)}"`:r.type==='word'?`data-word-open="${esc(r.id)}"`:r.type==='task'?`data-task-open="${esc(r.id)}"`:r.type==='project'?`data-proj-open="${esc(r.id)}"`:r.type==='goal'?`data-goal-open="${esc(r.id)}"`:`data-memo-open="${esc(r.id)}"`;
  return `<button type="button" class="area-row" ${at}><span class="area-row-t">${r.icon?esc(r.icon)+' ':''}${esc(r.title||(r.date?r.date:'제목 없음'))}</span><span class="area-row-m">${RT[r.type]||'기록'}${r.type==='idea'&&r.topic?' · '+esc(r.topic):''} · ${fmt(r.updatedAt)}</span></button>`};
 function calendar(){const t=new Date(),y=t.getFullYear(),m=t.getMonth(),first=new Date(y,m,1).getDay(),days=new Date(y,m+1,0).getDate();
  let cells='';for(let i=0;i<first;i++)cells+='<i></i>';for(let d=1;d<=days;d++)cells+=`<i class="${d===t.getDate()?'today':''}">${d}</i>`;
  return `<div class="panel area-cal"><div class="area-cal-h"><b>${y}년 ${m+1}월</b></div><div class="area-cal-g">${'일월화수목금토'.split('').map(x=>`<em>${x}</em>`).join('')}${cells}</div></div>`}
 function drawSection(v,area){const A=AREAS[area],sub=st.sub[area],name=A.sub.find(x=>x[0]===sub)[1];crumb([[area,A.name],[area+'/'+sub,name]]);
  const [t,d]=DESC[sub];
  v.innerHTML=`<div class="section-head"><div><h2>${A.name}</h2><h3>${A.ko}</h3></div></div>
  <div class="area-seg" role="tablist">${A.sub.map(([k,n])=>`<button type="button" role="tab" data-area="${area}/${k}" class="${k===sub?'on':''}" aria-selected="${k===sub}">${icon(k,17)}${esc(n)}</button>`).join('')}</div>
  `;
  if(window.archiveViews?.[sub]&&window.archiveRecords){window.archiveViews[sub](v).then(()=>queueMicrotask(()=>window.scrapFontApply?.())).catch(err=>v.insertAdjacentHTML('beforeend',`<div class="warning">기록을 불러오지 못했습니다. ${esc(err.message)}</div>`));return}
  v.insertAdjacentHTML('beforeend',`<div class="panel area-empty">${icon(sub,34)}<b>${t}</b><p>${d}</p><span class="area-stage">${A.stage[sub]}단계에서 열립니다</span></div>`)}
 function drawArea(){const v=$('view');if(!v)return;v.classList.remove('home-search-idle');
  if(st.area==='day'&&window.archivePlan){crumb([['day','Daily'],['day',window.archivePlan.longLabel(st.day)]]);window.archivePlan.viewDay(v,st.day).then(()=>queueMicrotask(()=>window.scrapFontApply?.()));return}
  const PF={proj:()=>window.archiveWork?.viewProjectPage,goalv:()=>window.archiveWork?.viewGoalPage,wcat:()=>window.archiveStory?.viewCatPage,word:()=>window.archiveStory?.viewWordPage,char:()=>window.archiveChars?.viewCharPage,rboard:()=>window.archiveRel?.viewBoardPage,person:()=>window.archivePeople?.viewPersonPage,kw:()=>window.archiveKw?.view}[st.area]?.();
  if(PAGE[st.area]&&PF){const f=PF;f(v,st.item).then(()=>queueMicrotask(()=>window.scrapFontApply?.())).catch(err=>v.innerHTML=`<div class="warning">불러오지 못했습니다. ${esc(err.message)}</div>`);return}
  if(st.area==='home')drawHome(v);else drawSection(v,st.area);queueMicrotask(()=>window.scrapFontApply?.())}
 /* ── 이동 막대: 하단 탭 · 레일 · 사이드바 ── */
 const tab=document.createElement('nav');tab.className='nav-tabbar area-tabbar';tab.setAttribute('aria-label','영역 이동');
 tab.innerHTML=['scrap','records','work','story'].map(k=>`<button type="button" data-area="${k}" data-areatab="${k}"><b>${icon(k)}</b><span>${AREAS[k].name}</span></button>`).join('');
 const side=document.createElement('nav');side.className='area-side';side.setAttribute('aria-label','영역 이동');
 side.innerHTML=`<button type="button" class="area-side-home" data-area="home" data-areatab="home">${icon('home',20)}<span>Home</span></button>`+
  ['scrap','records','work','story'].map(k=>`<div class="area-side-g"><button type="button" class="area-side-a" data-area="${k}" data-areatab="${k}">${icon(k,20)}<span>${AREAS[k].name}</span></button>
  <div class="area-side-sub">${AREAS[k].sub.map(([s,n])=>`<button type="button" data-area="${k}/${s}" data-areasub="${k}/${s}">${esc(n)}</button>`).join('')}</div></div>`).join('');
 function syncNav(){const cur=PAGE[st.area]?PAGE[st.area][0]:st.area,sub=PAGE[st.area]?PAGE[st.area][1]:cur==='scrap'?route.platform:st.sub[cur];
  document.querySelectorAll('[data-areatab]').forEach(b=>{const on=b.dataset.areatab===cur;b.classList.toggle('on',on);b.setAttribute('aria-current',on?'page':'false')});
  document.querySelectorAll('[data-areasub]').forEach(b=>b.classList.toggle('on',b.dataset.areasub===cur+'/'+sub));
  const sideMode=matchMedia(SIDE).matches?'side':matchMedia(PHONE).matches?'':'rail';
  document.body.classList.toggle('area-mode-side',sideMode==='side');document.body.classList.toggle('area-mode-rail',sideMode==='rail');
  document.body.classList.toggle('area-on',true);syncFab?.()}
 const fab=document.createElement('button');fab.type='button';fab.className='area-fab';fab.setAttribute('aria-label','빠른 기록');fab.textContent='＋';
 fab.addEventListener('click',e=>{const sub=st.area==='records'?st.sub.records:st.area==='work'?st.sub.work:st.area==='story'?st.sub.story:'';
  if(window.archiveChars&&st.area==='story'&&sub==='characters'){window.archiveChars.charSheet(null);return}
  if(window.archiveRel&&st.area==='story'&&sub==='relations'){window.archiveRel.boardSheet(null);return}
  if(window.archivePeople&&st.area==='story'&&sub==='people'){window.archivePeople.personSheet(null);return}
  if(window.archiveRel&&st.area==='rboard'){window.archiveRel.addNodes(st.item);return}
  const S=window.archiveStory;if(S&&((st.area==='story'&&sub==='words')||st.area==='word')){S.wordSheet(null);return}if(S&&st.area==='wcat'){S.load().then(c=>{const k=c.cats.find(x=>x.id===st.item);S.wordSheet(null,{cat:k&&k.parentId?k.id:''})});return}const today=window.archivePlan?.ds?.();
  if(st.area==='work'&&sub==='schedule'&&window.archivePlan){window.archivePlan.taskSheet(null,today);return}
  if(st.area==='records'&&sub==='diary'&&window.archiveMemo){window.archiveMemo.open(null,'diary',{date:today});return}
  if(st.area==='day'&&window.archiveMemo){window.archiveMemo.open(null,'diary',{date:st.day});return}
  const W=window.archiveWork;if(W){if(st.area==='work'&&sub==='project'){W.projectSheet(null);return}if(st.area==='work'&&sub==='goal'){W.goalSheet(null);return}
   if(st.area==='proj'&&window.archivePlan){window.archivePlan.taskSheet(null,'',{projectId:st.item});return}if(st.area==='goalv'){W.projectSheet(null,{goalId:st.item,stay:true});return}}
  if(window.archiveMemo){window.archiveMemo.open(null,sub==='idea'?'idea':'memo')}});
 const syncFab=()=>{fab.hidden=!(window.archiveMemo&&(st.area==='home'||st.area==='day'||(st.area==='records'&&(['memo','idea'].includes(st.sub.records)||(st.sub.records==='diary'&&window.archivePlan)))||(st.area==='work'&&st.sub.work==='schedule'&&window.archivePlan)||(window.archiveWork&&(st.area==='proj'||st.area==='goalv'||(st.area==='work'&&['project','goal'].includes(st.sub.work))))||(window.archiveStory&&(st.area==='wcat'||st.area==='word'||(st.area==='story'&&st.sub.story==='words')))||(window.archiveChars&&st.area==='story'&&st.sub.story==='characters')||(window.archivePeople&&st.area==='story'&&st.sub.story==='people')||(window.archiveRel&&(st.area==='rboard'||(st.area==='story'&&st.sub.story==='relations')))))};
 window.archiveRefresh=()=>{if(st.area!=='scrap')render()};
 const start=()=>{document.body.append(tab,side,fab);syncNav();
  new MutationObserver(()=>{if(st.area==='scrap')decorateScrap();syncNav()}).observe($('view'),{childList:true});
  addEventListener('resize',syncNav);if(st.area!=='scrap')render()};
 if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',start);else start();
})();
''',
}
for name, body in FILES.items():
    p = pathlib.Path(name)
    if not p.exists() or p.read_text(encoding='utf-8') != body:
        p.write_text(body, encoding='utf-8'); changed.append(name)

s0 = s
REPL = [
 ('<script src="./areas.js?v=people-20261219"></script>', f'<link rel="stylesheet" href="./kw.css?v={MARK}"><script src="./kw.js?v={MARK}"></script><script src="./areas.js?v={MARK}"></script>'),
]
for old, new in REPL:
    if new in s: continue
    assert s.count(old) == 1, f'index.html에서 연결 위치를 찾지 못했습니다: {old} — 중단합니다.'
    s = s.replace(old, new)
if s != s0:
    shutil.copy(idx, f'index.html.before-kw-{stamp}.bak')
    idx.write_text(s, encoding='utf-8'); changed.append('index.html')

assert hashlib.md5(guest.read_bytes()).hexdigest() == g_md5, '게스트 화면 파일이 바뀌었습니다. 중단합니다.'
print('변경된 파일:', ', '.join(changed) if changed else '없음 (이미 적용됨)')
print('게스트 화면(guest-app.html): 변경 없음')
