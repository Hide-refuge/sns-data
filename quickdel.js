/* quickdel-20261223: 목록에서 바로 삭제
   - 추가한 항목마다 오른쪽 위 ✕ → 확인 후 휴지통으로
   - 길게 누르면(0.5초) 여러 개 고르기 → 한 번에 삭제. 스크랩 · 폴더는 기존 '길게 눌러 순서 변경' 안내 창의 「여러 개 선택」으로
   - 삭제 방법은 각 편집 창의 삭제와 같음(프로젝트 → 할 일 연결 해제, 목표 → 프로젝트 연결 해제, 독서 노트 → 진행률 되돌리기)
   - 기본 제공 분류 · 자동 배치판처럼 직접 만들지 않은 항목에는 붙지 않음 */
(()=>{
 if(window.SCRAP_GUEST_MODE||window.archiveQuickDel)return;
 const R=()=>window.archiveRecords,HOLD=500,TOL=10;
 const esc=s=>String(s??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
 const cut=(s,n=30)=>{s=String(s||'').replace(/\s+/g,' ').trim();return s.length>n?s.slice(0,n)+'…':s};
 function toast(t){let el=document.getElementById('planToast');if(!el){el=document.createElement('div');el.id='planToast';el.className='plan-toast';el.setAttribute('aria-live','polite');document.body.append(el)}
  el.textContent=t;el.classList.add('show');clearTimeout(el._t);el._t=setTimeout(()=>el.classList.remove('show'),3200)}
 /* [찾는 곳, 종류, id 읽기, ✕를 붙일지] — 종류 rec: 기록 저장소 / note: 독서 노트 / know: 지식 보관함 / post · folder: 스크랩 */
 const d=k=>e=>e.dataset[k],q=(s,k)=>e=>e.querySelector(s)?.dataset[k];
 const KINDS=[
  ['.memo-card[data-memo-open]','rec',d('memoOpen')],['.pdiary[data-memo-open]','rec',d('memoOpen')],['.wb-card[data-wboard-open]','rec',d('wboardOpen')],
  ['.pj-doc[data-pdoc-open]','rec',d('pdocOpen')],['.ptask[data-task]','rec',d('task')],['.wgoal-card[data-goal-open]','rec',d('goalOpen')],['.wcard:not(.wgoal-card)','rec',q('[data-proj-open]','projOpen')],
  ['.wrow[data-word-open]','rec',d('wordOpen')],['.wfolder[data-wcat-open]','rec',e=>/^(?:(?:zh|ja|en)\.)?(wc-.{12,})$/.exec(e.dataset.wcatOpen)?.[1]||''],['.ccard[data-char-open]','rec',d('charOpen')],
  ['.rbcard[data-rboard-open]','rec',e=>e.querySelector('.rbcard-t em')?'':e.dataset.rboardOpen],['.ppl-card[data-person-open]','rec',d('personOpen')],
  ['.lb-book[data-book-open]','rec',d('bookOpen')],['.lb-lrow[data-book-open]','rec',d('bookOpen')],['.sv-sp[data-book-open]','rec',d('bookOpen'),false],['.sv-t tbody tr','rec',q('[data-book-open]','bookOpen'),false],
  ['.lb-note','note',q('[data-bn="edit"]','v')],['.kc','know',q('[data-kn="edit"]','k')],['.kr','know',q('[data-kn="edit"]','k')],
  ['.folder[data-folder]','folder',d('folder')],['.note[data-font-post]','post',d('fontPost')]];
 const ALL=KINDS.map(k=>k[0]).join(',');
 const area=()=>window.archiveArea?.area||'',view=()=>document.getElementById('view');
 const usable=()=>area()!=='home'&&!view()?.classList.contains('lock-page');
 function info(el){for(const [s,t,f,x] of KINDS)if(el.matches(s)){const id=f(el);return id?{key:t+'|'+id,t,id,x:x!==false}:null}return null}
 const itemOf=n=>{const el=n?.closest?.(ALL);return el&&view()?.contains(el)&&info(el)?el:null};
 /* ── ✕ 붙이기 ── */
 function decorate(){const v=view();if(!v)return;if(!usable()){if(on)leave();return}
  if(on&&place()!==where){leave();return}
  v.querySelectorAll(ALL).forEach(el=>{const i=info(el);if(!i)return;
   if(!el.classList.contains('dx-it')){el.classList.add('dx-it');
    if(i.x&&!el.querySelector('[data-delpost]')){const b=document.createElement(el.tagName==='BUTTON'?'span':'button');if(b.tagName==='BUTTON')b.type='button';else b.setAttribute('role','button');b.className='dx';b.setAttribute('aria-label','삭제');b.innerHTML='<i aria-hidden="true"><svg width="12" height="12" viewBox="0 0 12 12" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><path d="M2 2l8 8M10 2l-8 8"/></svg></i>';el.append(b)}}
   if(on){const s=sel.has(i.key);if(el.classList.contains('dx-on')!==s)el.classList.toggle('dx-on',s)}else if(el.classList.contains('dx-on'))el.classList.remove('dx-on')});
  tips()}
 /* ── 여러 개 고르기 ── */
 let on=false,where='',kind='',sel=new Map(),bar=null,busy=false;
 const place=()=>{const a=window.archiveArea||{};let r='';try{r=route.platform+'/'+route.folder}catch{}return [a.area,a.sub?.[a.area]||'',a.item||'',a.area==='scrap'?r:''].join('|')};
 function enter(el){const i=info(el);if(!i||busy)return;on=true;where=place();kind=KINDS.find(k=>el.matches(k[0]))[0];sel=new Map([[i.key,i]]);document.body.classList.add('dx-mode');
  bar=document.createElement('div');bar.className='dx-bar';bar.setAttribute('role','toolbar');bar.setAttribute('aria-label','여러 개 선택');bar.innerHTML='<button type="button" data-dxb="x">취소</button><b aria-live="polite"></b><button type="button" data-dxb="all">전체 선택</button><button type="button" class="bad" data-dxb="del">삭제</button>';document.body.append(bar);
  navigator.vibrate?.(12);paint()}
 function leave(){on=false;sel.clear();bar?.remove();bar=null;document.body.classList.remove('dx-mode');document.querySelectorAll('.dx-on').forEach(e=>e.classList.remove('dx-on'))}
 const shown=()=>{const m=new Map();view().querySelectorAll(kind||ALL).forEach(e=>{if(!e.offsetParent)return;const i=info(e);if(i)m.set(i.key,i)});return m};
 function paint(){if(!on)return;decorate();if(!on)return;const a=shown();bar.querySelector('b').textContent=`${sel.size}개 선택`;bar.querySelector('[data-dxb="all"]').textContent=a.size&&[...a.keys()].every(k=>sel.has(k))?'선택 해제':'전체 선택';bar.querySelector('[data-dxb="del"]').disabled=!sel.size}
 const toggle=el=>{const i=info(el);if(!i)return;sel.has(i.key)?sel.delete(i.key):sel.set(i.key,i);paint()};
 /* 전체 선택은 처음 고른 것과 같은 종류만 (단어를 고를 때 분류까지 고르지 않게) */
 /* 스크랩: 기존 길게 누르기 안내 창에 단추 추가 */
 function tips(){for(const id of ['itemMoveTip','folderReorderTip']){const t=document.getElementById(id);if(t&&!t.querySelector('[data-dxm]')){const b=document.createElement('button');b.type='button';b.dataset.dxm='';b.textContent='여러 개 선택';t.insertBefore(b,t.querySelector('button'))}}}

 /* ── 삭제 ── */
 const WHAT={memo:'메모',idea:'아이디어',diary:'일기',board:'보드',pdoc:'프로젝트 문서',task:'할 일',project:'프로젝트',goal:'목표',word:'단어',wcat:'단어 분류',character:'캐릭터',relation:'배치판',person:'인물',book:'책',note:'독서 기록',know:'지식 보관함 항목',post:'스크랩',folder:'폴더'};
 const nameOf=r=>cut(r.type==='diary'?(r.title||r.date+' 일기'):(r.term||r.name||r.title||r.text||'제목 없음'));
 async function removeRec(r,all){const at=new Date().toISOString();
  await R().put({...r,...(r.type==='relation'&&r.kind!=='mind'?{kind:'board'}:{}),deletedAt:at});
  const un=r.type==='project'?['task','projectId']:r.type==='goal'?['project','goalId']:null;
  if(r.type==='project')await window.archiveProjDoc?.dropWith(r.id,at);
  if(un)for(const x of all.filter(x=>x.type===un[0]&&x[un[1]]===r.id&&!x.deletedAt)){x[un[1]]='';await R().put({...x})}}
 async function ask(list){if(busy||!list.length)return false;
  const all=await R().all(),by=new Map(all.map(r=>[r.id,r])),rows=[],extra=[];let lostNote=0,fIds=new Set(),pIds=new Set(),names=[];
  for(const i of list){
   if(i.t==='rec'){const r=by.get(i.id);if(!r)continue;
    if(r.type==='wcat'&&all.some(c=>c.type==='wcat'&&c.parentId===r.id&&!c.hidden)){extra.push(`'${nameOf(r)}'은(는) 안에 분류가 있어 지우지 않습니다. 안의 분류를 먼저 지워 주세요.`);continue}
    rows.push({...i,r,w:r.type});names.push(nameOf(r))}
   else if(i.t==='note'){const r=by.get(i.id);if(!r)continue;rows.push({...i,r,w:'note'});names.push(cut(`${r.date||''} ${r.bookTitle||''}`)||'독서 기록')}
   else if(i.t==='know'){const own=i.id.startsWith('k:'),r=by.get(own?i.id.slice(2):i.id.split(':')[1]);if(!r)continue;if(!own)lostNote++;rows.push({...i,r,w:'know'});let n='';if(own)n=nameOf(r);else{const k=i.id.split(':').slice(2).join(':');n=(r.quotes||[]).find(x=>x.id===k)?.text||r.body?.[k]||'항목'}names.push(cut(n))}
   else if(i.t==='folder'){const f=folders.find(x=>x.id===i.id);if(!f)continue;[f.id,...folderDescendants(f.id)].forEach(x=>fIds.add(x));rows.push({...i,w:'folder'});names.push(cut(f.name))}
   else{const p=posts.find(x=>x.id===i.id);if(!p)continue;pIds.add(p.id);rows.push({...i,w:'post'});names.push(cut(p.title||'제목 없음'))}}
  if(!rows.length){toast(extra[0]||'지울 항목을 찾지 못했습니다.');return false}
  const nF=[...fIds].length,has=t=>rows.some(r=>r.w===t);if(nF)posts.filter(p=>fIds.has(p.folderId)).forEach(p=>pIds.add(p.id));
  const scrap=rows.some(r=>r.t==='post'||r.t==='folder'),types=[...new Set(rows.map(r=>r.w))];
  const L=[rows.length===1?`${WHAT[rows[0].w]||'기록'} '${names[0]}'을(를) 삭제할까요?`:`${types.length===1?WHAT[types[0]]+' ':''}${rows.length}개를 삭제할까요?\n${names.slice(0,3).map(n=>'· '+n).join('\n')}${names.length>3?`\n· 그 밖에 ${names.length-3}개`:''}`];
  if(nF)L.push(`폴더 안의 하위 폴더 ${nF-rows.filter(r=>r.t==='folder').length}개와 스크랩까지, 모두 스크랩 ${pIds.size}개가 함께 옮겨집니다.`);
  if(has('project')){L.push('프로젝트에 묶인 할 일은 Schedule에 그대로 남습니다.');const ps=rows.filter(r=>r.w==='project').map(r=>r.r.id),nd=all.filter(x=>x.type==='pdoc'&&ps.includes(x.projectId)).length;if(nd)L.push(`프로젝트 문서 ${nd}개도 함께 휴지통으로 옮겨집니다.`)}if(has('goal'))L.push('목표에 연결된 프로젝트는 그대로 남습니다.');
  if(has('wcat'))L.push('분류에 연결된 단어는 지워지지 않습니다. 한국어 · 중국어 · 일본어 · 영어에서 함께 사라집니다.');if(has('relation'))L.push('캐릭터와 연결선은 그대로 남습니다.');if(has('board'))L.push('보드에 불러온 원본 기록은 지워지지 않습니다.');
  if(has('book'))L.push('책의 독서 노트는 지워지지 않고 남습니다.');if(has('note'))L.push('기록에 적은 문장 · 아이디어 · 질문 · 실천도 지식 보관함에서 함께 빠집니다.');
  L.push(...extra);
  if(lostNote)L.push(`⚠ 독서 노트에서 온 ${lostNote}개는 노트에서도 지워지고, 휴지통으로 가지 않아 되돌릴 수 없습니다.`);
  if(scrap)L.push("관리 메뉴의 '스크랩 휴지통'에서 복원할 수 있습니다.");else if(lostNote<rows.length)L.push(`${lostNote?'나머지는 ':''}기록 휴지통에서 30일 안에 복구할 수 있습니다.`);
  if(!confirm(L.join('\n')))return false;
  busy=true;bar?.classList.add('busy');let ok=0,bad='';
  try{if(scrap){const ids=[...fIds],n=rows.length;await trashItems(ids,[...pIds],n===1?`${WHAT[rows[0].w]} '${names[0]}'`:`선택한 항목 ${n}개`);ok=n}
   else for(const r of rows){try{let done=true;
     if(r.t==='rec')await removeRec(r.r,all);else if(r.t==='note')done=await window.archiveNotes.remove(r.id);else done=!!await window.archiveKnow.remove(r.id);
     if(done)ok++;else bad=bad||'일부 항목을 저장하지 못했습니다.'}catch(e){bad=e?.message||'저장하지 못했습니다.'}}}
  catch(e){bad=e?.message||String(e)}
  busy=false;bar?.classList.remove('busy');
  if(ok&&on)leave();
  if(scrap){try{await refresh()}catch{}}else window.archiveRefresh?.();
  toast(bad?`${ok?`${ok}개를 지웠고, 나머지는 `:''}지우지 못했습니다. ${bad}`:lostNote===rows.length?`${ok}개를 지웠습니다.`:rows.length===1?'휴지통으로 옮겼습니다.':`${ok}개를 휴지통으로 옮겼습니다.`);return true}

 /* ── 누르기 (다른 화면의 '열기'보다 먼저 받음) ── */
 let block=0,held=false;
 const halt=e=>{e.preventDefault();e.stopImmediatePropagation()};
 addEventListener('click',e=>{const t=e.target;if(!(t instanceof Element))return;let x;
  if((x=t.closest('[data-dxb]'))){halt(e);if(busy)return;const k=x.dataset.dxb;if(k==='x')leave();else if(k==='all'){const a=shown(),full=[...a.keys()].every(k=>sel.has(k));sel=full?new Map():new Map([...sel,...a]);paint()}else void ask([...sel.values()]);return}
  if((x=t.closest('[data-dxm]'))){halt(e);const s=document.querySelector('.note.item-selected,.folder.folder-reorder-selected');document.querySelector('#itemMoveCancel,#folderReorderCancel')?.click();if(s)enter(s);return}
  if((held||Date.now()<block)&&itemOf(t)){held=false;block=0;halt(e);return}
  const el=itemOf(t);if(!el||!usable())return;
  if(on){halt(e);if(!busy)toggle(el);return}
  if(t.closest('.dx')){halt(e);void ask([info(el)])}},true);
 addEventListener('keydown',e=>{if(on&&e.key==='Escape'&&!busy){halt(e);leave()}},true);
 /* 고르는 동안에는 기존 끌기 · 순서 변경이 시작되지 않게 막음 */
 for(const n of ['pointerdown','touchstart'])addEventListener(n,e=>{if(on&&itemOf(e.target))e.stopImmediatePropagation()},{capture:true,passive:true});
 /* 길게 누르기 */
 let hold=null;const drop=()=>{if(hold){clearTimeout(hold.t);hold=null}};
 addEventListener('pointerdown',e=>{drop();held=false;if(on||busy||e.button||!usable()||!e.isPrimary)return;const el=itemOf(e.target);if(!el||e.target.closest('.dx'))return;const i=info(el);if(i.t==='post'||i.t==='folder')return;
  /* 카드 안의 다른 단추(완료 체크 · 상태 · 편집)는 제외. 단, 항목을 여는 단추는 포함 */
  const b=e.target.closest('button,a,input,summary,select');if(b&&b!==el&&el.contains(b)&&!b.matches('[data-task-open],[data-proj-open],[data-book-open]'))return;
  hold={x:e.clientX,y:e.clientY,t:setTimeout(()=>{hold=null;if(!el.isConnected||on)return;held=true;getSelection?.()?.removeAllRanges?.();enter(el)},HOLD)}},{passive:true});
 addEventListener('pointermove',e=>{if(hold&&Math.hypot(e.clientX-hold.x,e.clientY-hold.y)>TOL)drop()},{passive:true});
 for(const n of ['pointerup','pointercancel','scroll'])addEventListener(n,()=>{drop();if(n!=='scroll'&&held){held=false;block=Date.now()+400}},{capture:true,passive:true});
 addEventListener('contextmenu',e=>{const el=itemOf(e.target);if(el&&(on||hold||held||Date.now()<block)&&matchMedia('(pointer:coarse)').matches)e.preventDefault()},true);
 const start=()=>{const v=view();if(!v)return;let w=false;const run=()=>{w=false;decorate();if(on)paint()};
  const soon=()=>{if(!w){w=true;queueMicrotask(run)}};new MutationObserver(soon).observe(v,{childList:true,subtree:true});new MutationObserver(soon).observe(v,{attributes:true,attributeFilter:['class']});
  new MutationObserver(()=>tips()).observe(document.body,{childList:true});decorate()};
 if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',start);else start();
 window.archiveQuickDel={leave};
})();
