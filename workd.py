# 웹사이트 개선 1차 · D단계 프로젝트와 목표 (work-20261218)
# 1) Work › Project: 카드 목록(상태 필터) ↔ 보드 전환 (휴대폰·태블릿은 진행 전·진행 중·보류·완료 탭으로 한 칸씩), 프로젝트 페이지
# 2) Work › Goal: 연·분기·월 단위 또는 직접 기간, 진행률은 목표마다 자동(연결 프로젝트 평균) 또는 숫자 기록
# 3) 목표 연결은 프로젝트마다 선택, 할 일은 프로젝트에 묶을 수 있음 (Schedule에 📁 표시)
# 4) Home 검색에 할 일·프로젝트·목표 포함, Work 카드에 개수 표시
# 5) 화면 아래쪽 배경 채움, 하단 안내 글을 화면 맨 아래 쪽으로
# ※ 게스트 화면(guest-app.html)은 수정하지 않음 · 저장 형식 변경 없음
# 사용: 사이트 폴더에서 python3 workd.py  (여러 번 실행해도 결과 같음)
# 되돌리기: 만들어진 .bak 파일로 index.html 복원, work.js · work.css 삭제, plan.js · areas.js는 이전 버전으로
import pathlib, shutil, sys, datetime, hashlib

MARK = 'work-20261218'
idx, guest = pathlib.Path('index.html'), pathlib.Path('guest-app.html')
for f in (idx, guest, pathlib.Path('plan.js'), pathlib.Path('records.js')):
    if not f.exists(): sys.exit(f'{f}을(를) 찾지 못했습니다. 사이트 폴더(sns-data)에서 실행해 주세요. 중단합니다.')
s = idx.read_text(encoding='utf-8')
g_md5 = hashlib.md5(guest.read_bytes()).hexdigest()
stamp = datetime.datetime.now().strftime('%Y%m%d-%H%M%S')
changed = []
if 'plan.js?v=' not in s:
    sys.exit('index.html에 C단계(plan) 적용 내용이 없습니다. main 최신 내용에서 브랜치를 만들었는지 확인해 주세요. 중단합니다.')

FILES = {
 'work.js': r'''/* work-20261218: D단계 Work — Project · Goal
   - Project: 카드 목록(상태 필터) ↔ 칸반 보드 전환(휴대폰·태블릿은 상태 탭을 눌러 한 칸씩), 프로젝트 페이지(상태 · 기간 · 할 일 · 설명 · 연결)
   - Goal: 연·분기·월 단위 또는 직접 기간, 진행률은 목표마다 자동(연결 프로젝트) 또는 숫자 입력
   - 목표 연결은 프로젝트마다 선택 (연결 안 해도 됨), 할 일은 프로젝트에 묶을 수 있음 */
(()=>{
 if(window.SCRAP_GUEST_MODE)return;
 const R=()=>window.archiveRecords,P=()=>window.archivePlan;
 const esc=s=>String(s??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
 const uid=()=>crypto.randomUUID?.()||Date.now()+'-'+Math.random().toString(36).slice(2);
 const ds=(d=new Date())=>`${d.getFullYear()}-${String(d.getMonth()+1).padStart(2,'0')}-${String(d.getDate()).padStart(2,'0')}`;
 const parse=s=>{const [y,m,d]=String(s||'').split('-').map(Number);return new Date(y,(m||1)-1,d||1)};
 const short=s=>{if(!s)return '';const d=parse(s);return `${d.getMonth()+1}. ${d.getDate()}.`};
 const dday=s=>{if(!s)return '';const n=Math.round((parse(s)-parse(ds()))/864e5);return n===0?'D-day':n>0?`D-${n}`:`D+${-n}`};
 const ST=[['todo','진행 전'],['doing','진행 중'],['hold','보류'],['done','완료']];
 const stName=k=>ST.find(x=>x[0]===k)?.[1]||'진행 전';
 const UNIT=[['year','연간'],['quarter','분기'],['month','월간'],['custom','직접']];
 const unitName=k=>UNIT.find(x=>x[0]===k)?.[1]||'직접';
 const KIND={memo:'메모',idea:'아이디어',diary:'일기'};
 /* ── 데이터 ── */
 let cache={projects:[],goals:[],tasks:[]};
 async function load(){const all=await R().all();cache={projects:all.filter(r=>r.type==='project'),goals:all.filter(r=>r.type==='goal'),tasks:all.filter(r=>r.type==='task'),recs:all.filter(r=>['memo','idea','diary'].includes(r.type))};return cache}
 const pname=id=>cache.projects.find(p=>p.id===id)?.title||'';
 const projTasks=p=>cache.tasks.filter(t=>t.projectId===p.id);
 function projProg(p){if(p.status==='done')return 100;const l=projTasks(p);return l.length?Math.round(l.filter(t=>t.done).length/l.length*100):0}
 const goalProjects=g=>cache.projects.filter(p=>p.goalId===g.id);
 function goalProg(g){if(g.mode==='number'){const t=Number(g.target)||0;return t>0?Math.max(0,Math.min(100,Math.round((Number(g.current)||0)/t*100))):0}
  const l=goalProjects(g);return l.length?Math.round(l.reduce((a,p)=>a+projProg(p),0)/l.length):0}
 /* 기간 */
 function periodOf(g){const y=Number(g.py)||new Date().getFullYear();
  if(g.period==='year')return {start:`${y}-01-01`,end:`${y}-12-31`,label:`${y}년`};
  if(g.period==='quarter'){const q=Number(g.pq)||1,sm=(q-1)*3+1,em=q*3,last=new Date(y,em,0).getDate();return {start:`${y}-${String(sm).padStart(2,'0')}-01`,end:`${y}-${String(em).padStart(2,'0')}-${last}`,label:`${y}년 ${q}분기`}}
  if(g.period==='month'){const m=Number(g.pm)||1,last=new Date(y,m,0).getDate();return {start:`${y}-${String(m).padStart(2,'0')}-01`,end:`${y}-${String(m).padStart(2,'0')}-${last}`,label:`${y}년 ${m}월`}}
  return {start:g.start||'',end:g.end||'',label:g.start||g.end?`${short(g.start)||'시작 미정'} ~ ${short(g.end)||'마감 미정'}`:'기간 미정'}}
 const bar=(n,cls='')=>`<div class="wbar ${cls}" role="progressbar" aria-valuenow="${n}" aria-valuemin="0" aria-valuemax="100"><i style="width:${n}%"></i></div>`;
 function toast(t){let el=document.getElementById('planToast');if(!el){el=document.createElement('div');el.id='planToast';el.className='plan-toast';el.setAttribute('aria-live','polite');document.body.append(el)}
  el.textContent=t;el.classList.add('show');clearTimeout(el._t);el._t=setTimeout(()=>el.classList.remove('show'),2600)}
 const refresh=()=>window.archiveRefresh?.();
 /* ── 카드 ── */
 function projCard(p,board){const n=projProg(p),l=projTasks(p),open=l.filter(t=>!t.done).length,g=cache.goals.find(x=>x.id===p.goalId);const over=p.due&&p.status!=='done'&&p.due<ds();
  const i=ST.findIndex(x=>x[0]===(p.status||'todo'));
  return `<div class="panel wcard st-${esc(p.status||'todo')}"><button type="button" class="wcard-main" data-proj-open="${esc(p.id)}">
   <span class="wcard-top"><span class="wst">${stName(p.status)}</span>${p.due?`<em class="${over?'over':''}">${short(p.due)} · ${dday(p.due)}</em>`:''}</span>
   <b class="wcard-t">${p.icon?esc(p.icon)+' ':''}${esc(p.title||'제목 없는 프로젝트')}</b>
   ${bar(n)}<span class="wcard-m"><span>${n}%</span><span>할 일 ${l.length?`${l.length-open}/${l.length}`:'없음'}</span>${g?`<span class="wgoal">◎ ${esc(g.title)}</span>`:''}</span></button>
   ${board?`<div class="wcard-mv"><button type="button" data-proj-move="${esc(p.id)}" data-v="-1" ${i<=0?'disabled':''} aria-label="이전 상태로">‹ ${i>0?ST[i-1][1]:''}</button><button type="button" data-proj-move="${esc(p.id)}" data-v="1" ${i>=ST.length-1?'disabled':''} aria-label="다음 상태로">${i<ST.length-1?ST[i+1][1]:''} ›</button></div>`:''}</div>`}
 function goalCard(g){const n=goalProg(g),pr=periodOf(g),l=goalProjects(g);
  return `<button type="button" class="panel wcard wgoal-card" data-goal-open="${esc(g.id)}"><span class="wcard-top"><span class="wunit u-${esc(g.period||'custom')}">${unitName(g.period)}</span><em>${esc(pr.label)}${pr.end&&pr.end>=ds()?' · '+dday(pr.end):''}</em></span>
   <b class="wcard-t">${g.icon?esc(g.icon)+' ':''}${esc(g.title||'제목 없는 목표')}</b>${bar(n,'goal')}
   <span class="wcard-m"><span class="wpct">${n}%</span><span>${g.mode==='number'?`${esc(g.current||0)} / ${esc(g.target||0)} ${esc(g.unit||'')}`:`프로젝트 ${l.length}개`}</span></span></button>`}
 /* ── Project 화면 ── */
 const ui={view:(()=>{try{return localStorage.getItem('archive-project-view')||'list'}catch{return 'list'}})(),filter:'active',col:(()=>{try{return localStorage.getItem('archive-project-col')||''}catch{return ''}})()};
 async function viewProject(v){await load();const all=cache.projects.sort((a,b)=>String(a.due||'9999').localeCompare(String(b.due||'9999'))||String(b.updatedAt).localeCompare(String(a.updatedAt)));
  const cnt=k=>all.filter(p=>(p.status||'todo')===k).length;
  const FL=[['active','진행 중·전',all.filter(p=>['todo','doing'].includes(p.status||'todo')).length],['all','전체',all.length],...ST.map(([k,n])=>[k,n,cnt(k)])];
  v.insertAdjacentHTML('beforeend',`<div class="wtools"><div class="wtoggle" role="group" aria-label="보기 방식"><button type="button" data-wview="list" class="${ui.view==='list'?'on':''}">☰ 목록</button><button type="button" data-wview="board" class="${ui.view==='board'?'on':''}">▦ 보드</button></div><button type="button" class="btn primary" data-proj-new="">＋ 프로젝트</button></div>`);
  if(!all.length){v.insertAdjacentHTML('beforeend',`<div class="panel area-empty"><b>아직 프로젝트가 없습니다</b><p>＋ 프로젝트로 시작하세요. 상태·기간·할 일·관련 메모를 한 페이지에 모으고, 원하면 목표에 연결할 수 있습니다.</p></div>`);return}
  if(ui.view==='board'){if(!ST.some(x=>x[0]===ui.col))ui.col=cnt('doing')?'doing':(ST.find(x=>cnt(x[0]))||ST[0])[0];
   v.insertAdjacentHTML('beforeend',`<div class="wboard-tabs" role="tablist" aria-label="상태 선택">${ST.map(([k,n])=>`<button type="button" role="tab" data-wcol="${k}" class="st-${k} ${ui.col===k?'on':''}" aria-selected="${ui.col===k}">${n}<span>${cnt(k)}</span></button>`).join('')}</div>
   <div class="wboard">${ST.map(([k,n])=>{const l=all.filter(p=>(p.status||'todo')===k);return `<section class="wcol st-${k} ${ui.col===k?'on':''}"><h4 class="memo-h">${n} <span>${l.length}</span></h4>${l.map(p=>projCard(p,true)).join('')||'<p class="pday-none">없음</p>'}<button type="button" class="wcol-add" data-proj-new="${k}">＋ 추가</button></section>`}).join('')}</div>`);return}
  const list=all.filter(p=>ui.filter==='all'?true:ui.filter==='active'?['todo','doing'].includes(p.status||'todo'):(p.status||'todo')===ui.filter);
  v.insertAdjacentHTML('beforeend',`<div class="plan-chips wfilter" role="tablist">${FL.map(([k,n,c])=>`<button type="button" data-wfilter="${k}" class="${ui.filter===k?'on':''}">${n} ${c}</button>`).join('')}</div>
   <div class="wgrid">${list.map(p=>projCard(p,false)).join('')||'<p class="pday-none">이 상태의 프로젝트가 없습니다.</p>'}</div>`)}
 /* ── 프로젝트 페이지 ── */
 async function viewProjectPage(v,id){await load();const p=cache.projects.find(x=>x.id===id);
  if(!p){window.archiveCrumb?.([['work','Work'],['work/project','Project'],['','찾을 수 없음']]);v.innerHTML='<div class="panel area-empty"><b>프로젝트를 찾지 못했습니다</b><p>삭제되었거나 다른 기기에서 아직 동기화되지 않았습니다.</p><button type="button" class="btn" data-area="work/project">Project로</button></div>';return}
  window.archiveCrumb?.([['work','Work'],['work/project','Project'],['',p.title||'프로젝트']]);
  const n=projProg(p),l=P()?.sortTasks?P().sortTasks(projTasks(p)):projTasks(p),g=cache.goals.find(x=>x.id===p.goalId),row=P()?.taskRow||(t=>esc(t.title));
  v.innerHTML=`<div class="wpage-h"><div><span class="wst big st-${esc(p.status||'todo')}">${stName(p.status)}</span><h2>${p.icon?esc(p.icon)+' ':''}${esc(p.title||'제목 없는 프로젝트')}</h2>
    <h3>${p.start||p.due?`${short(p.start)||'시작 미정'} ~ ${short(p.due)||'마감 미정'}${p.due&&p.status!=='done'?' · '+dday(p.due):''}`:'기간 미정'}</h3></div>
    <button type="button" class="btn" data-proj-edit="${esc(p.id)}">편집</button></div>
   <div class="plan-chips wst-chips" role="group" aria-label="상태 바꾸기">${ST.map(([k,nm])=>`<button type="button" data-proj-status="${k}" data-id="${esc(p.id)}" class="${(p.status||'todo')===k?'on':''} st-${k}">${nm}</button>`).join('')}</div>
   <div class="panel wprog"><div class="wprog-h"><b>${n}%</b><span>${l.length?`할 일 ${l.filter(t=>t.done).length}/${l.length} 완료`:p.status==='done'?'완료된 프로젝트':'할 일을 추가하면 진행률이 계산됩니다'}</span></div>${bar(n)}
    <div class="wprog-g">${g?`<button type="button" class="memo-tag" data-goal-open="${esc(g.id)}">◎ 목표 · ${esc(g.title)}</button>`:'<span class="memo-tag-hint">연결된 목표 없음 · 편집에서 목표를 고를 수 있습니다</span>'}</div></div>
   <section class="pday-sec"><div class="pday-h"><h4>할 일 <span>${l.filter(t=>!t.done).length}/${l.length}</span></h4><button type="button" class="btn" data-task-new="" data-project="${esc(p.id)}">＋ 할 일</button></div>
    <div class="memo-tools"><input id="projQuick" class="ptask-quick" placeholder="＋ 이 프로젝트에 할 일 빠르게 추가 (Enter)" autocomplete="off"></div>
    ${l.length?`<div class="panel ptask-list">${l.map(row).join('')}</div>`:'<p class="pday-none">아직 할 일이 없습니다.</p>'}</section>
   <section class="pday-sec"><div class="pday-h"><h4>설명</h4></div>${p.desc?`<div class="panel wdesc">${esc(p.desc).replace(/\n/g,'<br>')}</div>`:'<p class="pday-none">설명이 없습니다. 편집에서 적을 수 있습니다.</p>'}</section>
   <section class="pday-sec"><div class="pday-h"><h4>연결한 메모 · 스크랩 <span>${(p.links||[]).length}</span></h4></div>${linksHtml(p.links)}</section>`;
  const qk=document.getElementById('projQuick');qk?.addEventListener('keydown',async e=>{if(e.key!=='Enter'||e.isComposing)return;const t=qk.value.trim();if(!t)return;
   await R().put({id:uid(),type:'task',title:t,date:'',priority:2,repeat:'',done:false,links:[],projectId:p.id});qk.value='';toast('할 일을 추가했습니다.');refresh()})}
 function linkName(l){if(l.kind==='post'){const x=(typeof posts!=='undefined'?posts:[]).find(y=>y.id===l.id);return x?'스크랩 · '+(x.title||''):'삭제된 스크랩'}const r=(cache.recs||[]).find(y=>y.id===l.id);return r?KIND[r.type]+' · '+(r.title||(r.date||'제목 없음')):'삭제된 기록'}
 function linksHtml(ls){if(!ls||!ls.length)return '<p class="pday-none">연결한 항목이 없습니다. 편집에서 붙일 수 있습니다.</p>';
  return `<div class="area-list panel">${ls.map(l=>l.kind==='post'?`<button type="button" class="area-row" data-area-post="${esc(l.id)}"><span class="area-row-t">${esc(linkName(l))}</span></button>`:`<button type="button" class="area-row" data-memo-open="${esc(l.id)}"><span class="area-row-t">${esc(linkName(l))}</span></button>`).join('')}</div>`}
 /* ── Goal 화면 ── */
 async function viewGoal(v){await load();const today=ds(),all=cache.goals.map(g=>({g,pr:periodOf(g)}));
  const ORD={year:0,quarter:1,month:2,custom:3};const srt=l=>l.sort((a,b)=>(ORD[a.g.period||'custom']-ORD[b.g.period||'custom'])||String(a.pr.end||'9999').localeCompare(String(b.pr.end||'9999')));
  const now=srt(all.filter(x=>(!x.pr.start||x.pr.start<=today)&&(!x.pr.end||x.pr.end>=today))),next=srt(all.filter(x=>x.pr.start&&x.pr.start>today)),past=all.filter(x=>x.pr.end&&x.pr.end<today).sort((a,b)=>b.pr.end.localeCompare(a.pr.end));
  v.insertAdjacentHTML('beforeend',`<div class="wtools"><span class="pdiary-sum">목표 ${all.length}개 · 진행 중 ${now.length}개</span><button type="button" class="btn primary" data-goal-new="">＋ 목표</button></div>`);
  if(!all.length){v.insertAdjacentHTML('beforeend',`<div class="panel area-empty"><b>설정한 목표가 없습니다</b><p>＋ 목표로 연간·분기·월간 목표를 세우세요. 진행률은 연결한 프로젝트로 자동 계산하거나 숫자로 직접 기록합니다.</p></div>`);return}
  const sec=(t,l)=>l.length?`<h4 class="memo-h">${t} <span>${l.length}</span></h4><div class="wgrid">${l.map(x=>goalCard(x.g)).join('')}</div>`:'';
  v.insertAdjacentHTML('beforeend',`${sec('진행 중',now)}${sec('예정',next)}${past.length?`<details class="ptask-done"><summary>지난 목표 ${past.length}</summary><div class="wgrid">${past.map(x=>goalCard(x.g)).join('')}</div></details>`:''}`)}
 async function viewGoalPage(v,id){await load();const g=cache.goals.find(x=>x.id===id);
  if(!g){window.archiveCrumb?.([['work','Work'],['work/goal','Goal'],['','찾을 수 없음']]);v.innerHTML='<div class="panel area-empty"><b>목표를 찾지 못했습니다</b><p>삭제되었거나 다른 기기에서 아직 동기화되지 않았습니다.</p><button type="button" class="btn" data-area="work/goal">Goal로</button></div>';return}
  window.archiveCrumb?.([['work','Work'],['work/goal','Goal'],['',g.title||'목표']]);
  const n=goalProg(g),pr=periodOf(g),l=goalProjects(g),others=cache.projects.filter(p=>p.goalId!==g.id&&p.status!=='done');
  v.innerHTML=`<div class="wpage-h"><div><span class="wunit big u-${esc(g.period||'custom')}">${unitName(g.period)} 목표</span><h2>${g.icon?esc(g.icon)+' ':''}${esc(g.title||'제목 없는 목표')}</h2><h3>${esc(pr.label)}${pr.end&&pr.end>=ds()?' · '+dday(pr.end):pr.end?' · 기간 종료':''}</h3></div><button type="button" class="btn" data-goal-edit="${esc(g.id)}">편집</button></div>
   <div class="panel wprog goal"><div class="wprog-h"><b>${n}%</b><span>${g.mode==='number'?'숫자로 기록하는 목표':l.length?`연결한 프로젝트 ${l.length}개의 평균`:'프로젝트를 연결하면 진행률이 계산됩니다'}</span></div>${bar(n,'goal')}
    ${g.mode==='number'?`<div class="wnum"><button type="button" class="btn" data-goal-step="-1" data-id="${esc(g.id)}" aria-label="1 줄이기">−</button><label><input type="number" inputmode="decimal" id="goalCur" value="${esc(g.current||0)}" aria-label="현재 값"><span>/ ${esc(g.target||0)} ${esc(g.unit||'')}</span></label><button type="button" class="btn" data-goal-step="1" data-id="${esc(g.id)}" aria-label="1 늘리기">＋</button></div>`:''}</div>
   <section class="pday-sec"><div class="pday-h"><h4>연결한 프로젝트 <span>${l.length}</span></h4><button type="button" class="btn" data-proj-new="" data-goal="${esc(g.id)}">＋ 새 프로젝트</button></div>
    ${l.length?`<div class="wgrid">${l.map(p=>projCard(p,false)).join('')}</div>`:'<p class="pday-none">연결한 프로젝트가 없습니다.</p>'}
    ${others.length?`<div class="wlink-pick"><label for="goalLinkSel">기존 프로젝트 연결</label><select id="goalLinkSel"><option value="">프로젝트 선택…</option>${others.map(p=>`<option value="${esc(p.id)}">${esc(p.title||'제목 없음')}${p.goalId?' (다른 목표에서 옮김)':''}</option>`).join('')}</select></div>`:''}</section>
   <section class="pday-sec"><div class="pday-h"><h4>설명</h4></div>${g.desc?`<div class="panel wdesc">${esc(g.desc).replace(/\n/g,'<br>')}</div>`:'<p class="pday-none">설명이 없습니다. 편집에서 적을 수 있습니다.</p>'}</section>`;
  const cur=document.getElementById('goalCur');cur?.addEventListener('change',async()=>{g.current=Number(cur.value)||0;await R().put(g);refresh()});
  const sel=document.getElementById('goalLinkSel');sel?.addEventListener('change',async()=>{const p=cache.projects.find(x=>x.id===sel.value);if(!p)return;p.goalId=g.id;await R().put(p);toast('프로젝트를 연결했습니다.');refresh()})}
 /* ── 편집 창 (프로젝트 · 목표 공용 틀) ── */
 function sheet(kind,html,onClick,after){const wrap=document.createElement('div');wrap.className='memo-sheet plan-sheet';wrap.setAttribute('role','dialog');wrap.setAttribute('aria-modal','true');wrap.dataset.kind=kind;
  document.body.append(wrap);document.body.classList.add('memo-open');const close=()=>{wrap.remove();document.body.classList.remove('memo-open')};
  const draw=()=>{wrap.innerHTML=`<div class="memo-panel plan-panel">${html()}</div>`;after?.(wrap)};draw();setTimeout(()=>wrap.querySelector('[data-w="title"]')?.focus(),40);
  wrap.addEventListener('click',e=>{const b=e.target.closest('[data-w]');if(!b)return;if(b.dataset.w==='close')return close();onClick(b,{wrap,draw,close})});
  wrap.addEventListener('keydown',e=>{if(e.key==='Escape')close()});return {wrap,draw,close}}
 const top=(name,isNew)=>`<div class="memo-top"><button type="button" class="memo-x" data-w="close" aria-label="닫기">✕</button><span class="memo-kind">${name}</span><span class="memo-state"></span>${isNew?'':'<button type="button" class="memo-ic danger" data-w="del" aria-label="삭제">🗑</button>'}</div>`;
 const chips=(w,list,cur)=>`<div class="plan-chips">${list.map(([k,n])=>`<button type="button" data-w="${w}" data-v="${esc(k)}" class="${String(cur??'')===String(k)?'on':''} st-${esc(k)}">${esc(n)}</button>`).join('')}</div>`;
 async function projectSheet(p,pre={}){await load();const isNew=!p;p=p?JSON.parse(JSON.stringify(p)):{id:uid(),type:'project',title:'',status:pre.status||'todo',start:ds(),due:'',goalId:pre.goalId||'',desc:'',links:[]};
  const keep=w=>{p.title=w.querySelector('[data-w="title"]').value;p.desc=w.querySelector('[data-w="desc"]').value;p.start=w.querySelector('[data-w="start"]').value;p.due=w.querySelector('[data-w="due"]').value};
  const goals=cache.goals.filter(g=>{const pr=periodOf(g);return !pr.end||pr.end>=ds()||g.id===p.goalId});
  const s=sheet('project',()=>`${top('프로젝트',isNew)}<input class="memo-title" data-w="title" placeholder="프로젝트 이름" maxlength="120" value="${esc(p.title)}">
   <div class="plan-field"><label>상태</label>${chips('st',ST,p.status||'todo')}</div>
   <div class="plan-field"><label>기간</label><div class="plan-chips"><input type="date" data-w="start" value="${esc(p.start||'')}" aria-label="시작일"><span>~</span><input type="date" data-w="due" value="${esc(p.due||'')}" aria-label="마감일"></div></div>
   <div class="plan-field"><label>목표 연결 <small>(선택)</small></label>${chips('goal',[['','연결 안 함'],...goals.map(g=>[g.id,'◎ '+(g.title||'제목 없음')])],p.goalId||'')}</div>
   <div class="plan-field"><label>설명</label><textarea class="wta" data-w="desc" rows="4" placeholder="목적, 범위, 메모 등">${esc(p.desc||'')}</textarea></div>
   <div class="plan-field"><label>연결</label><div class="plan-links">${(p.links||[]).map((l,i)=>`<span class="memo-tag">🔗 ${esc(linkName(l))}<button type="button" data-w="unlink" data-v="${i}" aria-label="연결 해제">×</button></span>`).join('')||'<span class="memo-tag-hint">관련 메모·일기·스크랩을 붙일 수 있습니다.</span>'}</div>
    <input type="search" class="plan-linkq" data-w-q="1" placeholder="연결할 메모·스크랩 검색"><div class="plan-linkres"></div></div>
   <div class="plan-actions"><button type="button" class="btn primary" data-w="save">${isNew?'만들기':'저장'}</button></div>`,
   async(b,{wrap,draw,close})=>{const k=b.dataset.w;keep(wrap);
    if(k==='st'){p.status=b.dataset.v;draw();return}
    if(k==='goal'){p.goalId=b.dataset.v;draw();return}
    if(k==='unlink'){p.links.splice(Number(b.dataset.v),1);draw();return}
    if(k==='link'){p.links=[...(p.links||[]),{kind:b.dataset.kind,id:b.dataset.v}];draw();return}
    if(k==='del'){if(!confirm('이 프로젝트를 삭제할까요? 묶여 있던 할 일은 Schedule에 그대로 남습니다.'))return;p.deletedAt=new Date().toISOString();await R().put(p);
     for(const t of cache.tasks.filter(t=>t.projectId===p.id)){t.projectId='';await R().put(t)}close();toast('프로젝트를 삭제했습니다.');if(window.archiveArea?.area==='proj')window.archiveShow?.('work','project');else refresh();return}
    if(k==='save'){if(!p.title.trim()){wrap.querySelector('[data-w="title"]').focus();toast('프로젝트 이름을 적어 주세요.');return}p.title=p.title.trim();p.text=p.desc||'';await R().put(p);close();toast(isNew?'프로젝트를 만들었습니다.':'저장했습니다.');
     if(isNew&&!pre.stay)openPage('proj',p.id);else refresh()}},
   w=>linkSearch(w,()=>p.links));
  return s}
 function linkSearch(w,cur){const inp=w.querySelector('[data-w-q]');if(!inp)return;inp.addEventListener('input',()=>{const q=inp.value.trim().toLowerCase(),box=w.querySelector('.plan-linkres');if(!q){box.innerHTML='';return}
  const have=new Set((cur()||[]).map(l=>l.id));
  const a=(cache.recs||[]).filter(r=>!have.has(r.id)&&[r.title,r.text].join(' ').toLowerCase().includes(q)).slice(0,6).map(r=>`<button type="button" data-w="link" data-kind="record" data-v="${esc(r.id)}">${KIND[r.type]} · ${esc(r.title||r.date||'제목 없음')}</button>`);
  const ps=(typeof posts!=='undefined'?posts:[]).filter(x=>!have.has(x.id)&&[x.title,x.summary].join(' ').toLowerCase().includes(q)).slice(0,6).map(x=>`<button type="button" data-w="link" data-kind="post" data-v="${esc(x.id)}">스크랩 · ${esc(x.title||'')}</button>`);
  box.innerHTML=[...a,...ps].join('')||'<span class="memo-tag-hint">찾는 항목이 없습니다.</span>'})}
 async function goalSheet(g){await load();const isNew=!g;const now=new Date();
  g=g?JSON.parse(JSON.stringify(g)):{id:uid(),type:'goal',title:'',period:'quarter',py:now.getFullYear(),pq:Math.floor(now.getMonth()/3)+1,pm:now.getMonth()+1,start:ds(),end:'',mode:'auto',current:0,target:10,unit:'',desc:''};
  const keep=w=>{const q=s=>w.querySelector(`[data-w="${s}"]`);g.title=q('title').value;g.desc=q('desc').value;if(q('start'))g.start=q('start').value;if(q('end'))g.end=q('end').value;
   if(q('cur')){g.current=Number(q('cur').value)||0;g.target=Number(q('tgt').value)||0;g.unit=q('uname').value}};
  const stepLabel=()=>g.period==='year'?`${g.py}년`:g.period==='quarter'?`${g.py}년 ${g.pq}분기`:`${g.py}년 ${g.pm}월`;
  const s=sheet('goal',()=>`${top('목표',isNew)}<input class="memo-title" data-w="title" placeholder="목표 (예: 책 12권 읽기)" maxlength="120" value="${esc(g.title)}">
   <div class="plan-field"><label>기간 단위</label>${chips('unit',UNIT.map(([k,n])=>[k,n==='직접'?'직접 설정':n]),g.period)}
    ${g.period==='custom'?`<div class="plan-chips"><input type="date" data-w="start" value="${esc(g.start||'')}" aria-label="시작일"><span>~</span><input type="date" data-w="end" value="${esc(g.end||'')}" aria-label="마감일"></div>`
     :`<div class="wstep"><button type="button" data-w="step" data-v="-1" aria-label="이전">‹</button><b>${stepLabel()}</b><button type="button" data-w="step" data-v="1" aria-label="다음">›</button><span>${(()=>{const pr=periodOf(g);return `${short(pr.start)} ~ ${short(pr.end)}`})()}</span></div>`}</div>
   <div class="plan-field"><label>진행률</label>${chips('mode',[['auto','자동 · 연결한 프로젝트'],['number','숫자로 기록']],g.mode)}
    ${g.mode==='number'?`<div class="plan-chips wnum-in"><input type="number" inputmode="decimal" data-w="cur" value="${esc(g.current||0)}" aria-label="현재 값"><span>/</span><input type="number" inputmode="decimal" data-w="tgt" value="${esc(g.target||0)}" aria-label="목표 값"><input data-w="uname" value="${esc(g.unit||'')}" placeholder="단위 (권, km…)" maxlength="10" aria-label="단위"></div>`:'<p class="plan-hint muted-hint">연결한 프로젝트들의 진행률 평균으로 계산합니다. 프로젝트 편집에서 이 목표를 고르면 연결됩니다.</p>'}</div>
   <div class="plan-field"><label>설명</label><textarea class="wta" data-w="desc" rows="3" placeholder="왜 이 목표인지, 기준 등">${esc(g.desc||'')}</textarea></div>
   <div class="plan-actions"><button type="button" class="btn primary" data-w="save">${isNew?'만들기':'저장'}</button></div>`,
   async(b,{wrap,draw,close})=>{const k=b.dataset.w;keep(wrap);
    if(k==='unit'){g.period=b.dataset.v;if(g.period==='custom'){const pr=periodOf({...g,period:g.period});g.start=g.start||ds()}draw();return}
    if(k==='step'){const d=Number(b.dataset.v);if(g.period==='year')g.py+=d;else if(g.period==='quarter'){g.pq+=d;if(g.pq<1){g.pq=4;g.py--}if(g.pq>4){g.pq=1;g.py++}}else{g.pm+=d;if(g.pm<1){g.pm=12;g.py--}if(g.pm>12){g.pm=1;g.py++}}draw();return}
    if(k==='mode'){g.mode=b.dataset.v;draw();return}
    if(k==='del'){if(!confirm('이 목표를 삭제할까요? 연결된 프로젝트는 그대로 남습니다.'))return;g.deletedAt=new Date().toISOString();await R().put(g);
     for(const p of cache.projects.filter(p=>p.goalId===g.id)){p.goalId='';await R().put(p)}close();toast('목표를 삭제했습니다.');if(window.archiveArea?.area==='goalv')window.archiveShow?.('work','goal');else refresh();return}
    if(k==='save'){if(!g.title.trim()){wrap.querySelector('[data-w="title"]').focus();toast('목표를 적어 주세요.');return}
     if(g.mode==='number'&&!(Number(g.target)>0)){toast('목표 값은 0보다 커야 합니다.');return}
     g.title=g.title.trim();const pr=periodOf(g);if(g.period!=='custom'){g.start=pr.start;g.end=pr.end}g.text=g.desc||'';await R().put(g);close();toast(isNew?'목표를 만들었습니다.':'저장했습니다.');if(isNew)openPage('goalv',g.id);else refresh()}});
  return s}
 /* ── 클릭 처리 ── */
 function openPage(area,id){const st=window.archiveArea;if(!st)return;st.item=id;window.archiveShow?.(area)}
 document.addEventListener('click',async e=>{const t=e.target;let b;
  if((b=t.closest('[data-proj-open]'))){e.preventDefault();e.stopPropagation();openPage('proj',b.dataset.projOpen);return}
  if((b=t.closest('[data-goal-open]'))){e.preventDefault();e.stopPropagation();openPage('goalv',b.dataset.goalOpen);return}
  if((b=t.closest('[data-proj-new]'))){e.preventDefault();e.stopPropagation();projectSheet(null,{status:b.dataset.projNew||'todo',goalId:b.dataset.goal||'',stay:!!b.dataset.goal||ui.view==='board'});return}
  if((b=t.closest('[data-goal-new]'))){e.preventDefault();e.stopPropagation();goalSheet(null);return}
  if((b=t.closest('[data-proj-edit]'))){e.preventDefault();e.stopPropagation();await load();const p=cache.projects.find(x=>x.id===b.dataset.projEdit);if(p)projectSheet(p);return}
  if((b=t.closest('[data-goal-edit]'))){e.preventDefault();e.stopPropagation();await load();const g=cache.goals.find(x=>x.id===b.dataset.goalEdit);if(g)goalSheet(g);return}
  if((b=t.closest('[data-proj-status]'))){e.preventDefault();e.stopPropagation();await load();const p=cache.projects.find(x=>x.id===b.dataset.id);if(!p)return;p.status=b.dataset.projStatus;await R().put(p);toast(`상태: ${stName(p.status)}`);refresh();return}
  if((b=t.closest('[data-proj-move]'))){e.preventDefault();e.stopPropagation();await load();const p=cache.projects.find(x=>x.id===b.dataset.projMove);if(!p)return;const i=ST.findIndex(x=>x[0]===(p.status||'todo'))+Number(b.dataset.v);if(i<0||i>=ST.length)return;p.status=ST[i][0];await R().put(p);toast(`${p.title} → ${ST[i][1]}`);refresh();return}
  if((b=t.closest('[data-goal-step]'))){e.preventDefault();e.stopPropagation();await load();const g=cache.goals.find(x=>x.id===b.dataset.id);if(!g)return;g.current=Math.max(0,(Number(g.current)||0)+Number(b.dataset.goalStep));await R().put(g);refresh();return}
  if((b=t.closest('[data-wview]'))){e.preventDefault();ui.view=b.dataset.wview;try{localStorage.setItem('archive-project-view',ui.view)}catch{}refresh();return}
  if((b=t.closest('[data-wcol]'))){e.preventDefault();ui.col=b.dataset.wcol;try{localStorage.setItem('archive-project-col',ui.col)}catch{}refresh();return}
  if((b=t.closest('[data-wfilter]'))){e.preventDefault();ui.filter=b.dataset.wfilter;refresh();return}
 },true);
 window.archiveViews=Object.assign(window.archiveViews||{},{project:viewProject,goal:viewGoal});
 window.archiveWork={load,pname,projectSheet,goalSheet,viewProjectPage,viewGoalPage,projects:()=>cache.projects};
 load().catch(()=>{});
})();
''',
 'work.css': r'''/* work-20261218: Project · Goal */
.wtools{display:flex;align-items:center;gap:10px;flex-wrap:wrap;margin:0 0 14px}
.wtools .btn{min-height:46px;margin-left:auto}
.wtoggle{display:flex;gap:3px;padding:3px;border-radius:14px;background:#E6ECF8}
.wtoggle button{min-height:40px;padding:0 14px;border:0;border-radius:11px;background:transparent;font:inherit;font-size:14px;color:#5B6B90;cursor:pointer;white-space:nowrap}
.wtoggle button.on{background:#fff;color:#1E50E6;font-weight:700;box-shadow:0 2px 8px rgba(30,80,230,.14)}
.wfilter{margin:0 0 14px;flex-wrap:nowrap;overflow-x:auto;padding-bottom:4px;scrollbar-width:none}
.wfilter::-webkit-scrollbar{display:none}
.wfilter button{white-space:nowrap;flex:0 0 auto}
.wgrid{display:grid;grid-template-columns:repeat(auto-fill,minmax(260px,1fr));gap:12px;margin-bottom:10px}
@media (max-width:699px){.wgrid{grid-template-columns:1fr}}
.wcard{padding:0!important;display:flex;flex-direction:column;overflow:hidden;text-align:left;position:relative}
.wcard::before{content:"";position:absolute;left:0;top:0;bottom:0;width:4px;background:#9DB0D9}
.wcard.st-doing::before{background:#1E50E6}.wcard.st-hold::before{background:#E8A33A}.wcard.st-done::before{background:#0E8A7A}.wgoal-card::before{background:#FF5C1F}
.wgoal-card{font:inherit;cursor:pointer;padding:14px 16px!important;gap:8px}
.wcard-main{display:flex;flex-direction:column;gap:8px;padding:14px 16px;border:0;background:transparent;font:inherit;text-align:left;cursor:pointer;width:100%;color:inherit}
.wcard-top{display:flex;align-items:center;justify-content:space-between;gap:8px;font-size:12px;color:#5B6B90}
.wcard-top em{font-style:normal}.wcard-top em.over{color:#E2553A;font-weight:600}
.wcard-t{font-size:16px;color:#16244A;line-height:1.35}
.wcard.st-done .wcard-t{color:#5B6B90}
.wcard-m{display:flex;flex-wrap:wrap;gap:4px 10px;font-size:12.5px;color:#5B6B90}
.wcard-m .wgoal{color:#FF5C1F}.wpct{font-weight:700;color:#16244A}
.wst,.wunit{display:inline-flex;align-items:center;height:22px;padding:0 9px;border-radius:999px;font-size:12px;font-weight:700;background:#E6ECF8;color:#5B6B90}
.st-doing .wst,.wst.st-doing{background:#E3ECFF;color:#1E50E6}.st-hold .wst,.wst.st-hold{background:#FFF1DC;color:#B26A00}.st-done .wst,.wst.st-done{background:#DDF3EF;color:#0E7A6C}
.wunit{background:#FFE9E0;color:#D2470F}.wunit.u-quarter{background:#E3ECFF;color:#1E50E6}.wunit.u-month{background:#DDF3EF;color:#0E7A6C}.wunit.u-custom{background:#E6ECF8;color:#5B6B90}
.wst.big,.wunit.big{height:26px;font-size:13px;padding:0 12px}
.wbar{height:8px;border-radius:999px;background:#E6ECF8;overflow:hidden}
.wbar i{display:block;height:100%;border-radius:999px;background:linear-gradient(90deg,#4F7BFF,#1E50E6);transition:width .3s}
.wbar.goal i{background:linear-gradient(90deg,#FF8A5B,#FF5C1F)}
.wcard-mv{display:flex;border-top:1px solid rgba(30,80,230,.08)}
.wcard-mv button{flex:1;min-height:40px;border:0;background:transparent;font:inherit;font-size:12.5px;color:#1E50E6;cursor:pointer}
.wcard-mv button+button{border-left:1px solid rgba(30,80,230,.08)}
.wcard-mv button:disabled{color:#B8C3DC;cursor:default}
/* 보드 */
.wboard{display:grid;grid-template-columns:repeat(4,minmax(220px,1fr));gap:12px;align-items:start;overflow-x:auto;padding-bottom:8px;scroll-snap-type:x mandatory}
.wcol{display:flex;flex-direction:column;gap:10px;padding:10px;border-radius:18px;background:rgba(230,236,248,.55);min-height:120px;scroll-snap-align:start}
.wcol .memo-h{margin:2px 4px 2px}
.wcol-add{min-height:42px;border:1px dashed #BFD2FB;border-radius:12px;background:rgba(255,255,255,.5);font:inherit;font-size:13.5px;color:#1E50E6;cursor:pointer}
/* 상태 탭: 휴대폰·태블릿에서 한 칸씩 보기 (PC는 네 칸 나란히) */
.wboard-tabs{display:none}
@media (max-width:1023px){
 .wboard-tabs{display:grid;grid-template-columns:repeat(4,1fr);gap:3px;padding:3px;border-radius:16px;background:#E6ECF8;margin:0 0 12px}
 .wboard-tabs button{min-height:44px;border:0;border-radius:13px;background:transparent;font:inherit;font-size:14px;font-weight:600;color:#5B6B90;cursor:pointer;display:flex;align-items:center;justify-content:center;gap:5px;padding:0 4px;white-space:nowrap}
 .wboard-tabs button span{font-size:11.5px;min-width:18px;height:18px;line-height:18px;border-radius:999px;background:rgba(255,255,255,.75);color:#5B6B90;padding:0 5px}
 .wboard-tabs button.on{background:#fff;color:#1E50E6;box-shadow:0 2px 8px rgba(30,80,230,.14)}
 .wboard-tabs button.on.st-hold{color:#B26A00}.wboard-tabs button.on.st-done{color:#0E7A6C}.wboard-tabs button.on.st-todo{color:#16244A}
 .wboard-tabs button.on span{background:#E3ECFF;color:#1E50E6}
 .wboard{display:block;overflow:visible;padding:0}
 .wcol{display:none;background:transparent;padding:0;min-height:0}
 .wcol.on{display:flex}
 .wcol>.memo-h{display:none}
}
@media (min-width:700px) and (max-width:1023px){.wcol.on{display:grid;grid-template-columns:repeat(2,1fr);align-items:start}.wcol.on .pday-none,.wcol.on .wcol-add{grid-column:1/-1}}
/* 페이지 */
.wpage-h{display:flex;align-items:flex-start;gap:12px;margin:0 0 12px}
.wpage-h>div{flex:1;min-width:0;display:flex;flex-direction:column;align-items:flex-start;gap:6px}
.wpage-h h2{margin:0;font-size:24px;color:#16244A;line-height:1.3;word-break:keep-all}
.wpage-h h3{margin:0;font-size:13.5px;color:#5B6B90;font-weight:400}
.wpage-h .btn{min-height:44px}
.wst-chips{margin:0 0 12px}
.wst-chips button.on.st-doing{background:#1E50E6;border-color:#1E50E6}.wst-chips button.on.st-hold{background:#E8A33A;border-color:#E8A33A}.wst-chips button.on.st-done{background:#0E8A7A;border-color:#0E8A7A}.wst-chips button.on.st-todo{background:#5B6B90;border-color:#5B6B90}
.wprog{padding:14px 16px!important;margin-bottom:14px;display:flex;flex-direction:column;gap:10px}
.wprog-h{display:flex;align-items:baseline;gap:10px;flex-wrap:wrap}
.wprog-h b{font-size:28px;color:#1E50E6}.wprog.goal .wprog-h b{color:#FF5C1F}
.wprog-h span{font-size:13px;color:#5B6B90}
.wprog .wbar{height:10px}
.wprog-g .memo-tag{border:0;cursor:pointer;font:inherit;font-size:13px;min-height:34px;color:#D2470F;background:#FFE9E0}
.wnum{display:flex;align-items:center;gap:8px;flex-wrap:wrap}
.wnum .btn{min-width:48px;min-height:46px;font-size:20px}
.wnum label{display:flex;align-items:center;gap:8px;font-size:15px;color:#16244A}
.wnum input{width:96px;min-height:46px;padding:0 10px;border-radius:12px;border:1px solid #D9E3F4;background:#fff;font:inherit;font-size:18px;font-weight:700;text-align:center}
.wdesc{padding:14px 16px!important;font-size:14.5px;line-height:1.65;color:#16244A}
.wlink-pick{display:flex;align-items:center;gap:8px;flex-wrap:wrap;margin-top:8px}
.wlink-pick label{font-size:13px;color:#5B6B90;font-weight:600}
.wlink-pick select{flex:1 1 220px;min-height:44px;border-radius:12px;border:1px solid #D9E3F4;background:#fff;font:inherit;font-size:14px;padding:0 10px}
/* 편집 창 */
.wta{width:100%;box-sizing:border-box;border-radius:12px;border:1px solid #D9E3F4;background:#fff;font:inherit;font-size:14.5px;padding:10px 12px;resize:vertical;line-height:1.5}
.plan-field label small{font-weight:400;color:#8A97B8}
.wstep{display:flex;align-items:center;gap:6px;flex-wrap:wrap}
.wstep button{width:44px;height:42px;border-radius:12px;border:1px solid #D9E3F4;background:#fff;font:inherit;font-size:18px;color:#1E50E6;cursor:pointer}
.wstep b{min-width:120px;text-align:center;font-size:15px;color:#16244A}
.wstep span{font-size:12.5px;color:#5B6B90}
.wnum-in input[type=number]{width:90px}
.wnum-in input:not([type]){width:120px;cursor:text}
.muted-hint{color:#5B6B90!important}
.ptask-m em.proj{color:#1E50E6}
.plan-chips input[type=date]{flex:1 1 140px;min-width:0}
/* 배경: 화면 아래쪽(내용이 길거나 짧을 때, 끝까지 당겨 볼 때)도 배경색으로 채움 — 위쪽은 기존 배경과 같은 흐름, 아래쪽은 배경 마지막 색으로 이어짐 */
html{background:#DEEAFA}
html body{background:#DEEAFA linear-gradient(180deg,#FAFBFE 0,#ECF2FC 60vh,#DEEAFA 100vh) no-repeat!important;min-height:100vh;min-height:100dvh}
/* 하단 안내 글: 내용이 짧아도 화면 맨 아래 조금 위에 표시, 위 내용(추가 버튼 등)과 간격 확보 */
html body .app{display:flex;flex-direction:column;min-height:100vh;min-height:100dvh}
html body .app>footer.footer{margin-top:auto;padding:48px 84px 18px 0}
@media (max-width:699px){html body .app>footer.footer{padding:44px 0 10px}}
''',
 'plan.js': r'''/* plan-20261218 (+ work-20261218 프로젝트 연결): C단계 날짜 기록 — 달력 · Diary · Schedule(할 일) · 데일리 노트
   - 달력은 일요일 시작
   - Diary: 하루 여러 편, 기분 5단계 · 날씨 (편집은 memo.js 편집기 사용)
   - Schedule: 날짜 · 중요도 · 완료 · 반복(매일·매주·매월) · 메모/스크랩 연결
   - 데일리 노트: 달력에서 날짜를 누르거나 Home의 「오늘」에서 열림 */
(()=>{
 if(window.SCRAP_GUEST_MODE)return;
 const R=()=>window.archiveRecords,M=()=>window.archiveMemo;
 const esc=s=>String(s??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
 const uidP=()=>crypto.randomUUID?.()||Date.now()+'-'+Math.random().toString(36).slice(2);
 const ds=(d=new Date())=>`${d.getFullYear()}-${String(d.getMonth()+1).padStart(2,'0')}-${String(d.getDate()).padStart(2,'0')}`;
 const parse=s=>{const [y,m,d]=String(s||'').split('-').map(Number);return new Date(y,(m||1)-1,d||1)};
 const addDays=(s,n)=>{const d=parse(s);d.setDate(d.getDate()+n);return ds(d)};
 const addMonths=(s,n)=>{const d=parse(s),day=d.getDate();d.setDate(1);d.setMonth(d.getMonth()+n);const last=new Date(d.getFullYear(),d.getMonth()+1,0).getDate();d.setDate(Math.min(day,last));return ds(d)};
 const WD='일월화수목금토';
 const label=s=>{const d=parse(s);return `${d.getMonth()+1}월 ${d.getDate()}일 (${WD[d.getDay()]})`};
 const longLabel=s=>{const d=parse(s);return `${d.getFullYear()}. ${d.getMonth()+1}. ${d.getDate()}. (${WD[d.getDay()]})`};
 const rel=s=>{const t=ds(),diff=Math.round((parse(s)-parse(t))/864e5);return diff===0?'오늘':diff===1?'내일':diff===-1?'어제':diff<0?`${-diff}일 지남`:`${diff}일 뒤`};
 const PRI=[[1,'높음','hi'],[2,'보통','md'],[3,'낮음','lo']];
 const REP=[['','반복 없음'],['daily','매일'],['weekly','매주'],['monthly','매월']];
 const repLabel=k=>REP.find(x=>x[0]===k)?.[1]||'';
 const moodOf=v=>M()?.MOODS?.[v-1]?.[0]||'';
 const wOf=k=>M()?.WEATHER?.find(x=>x[0]===k)?.[1]||'';
 const dayOf=iso=>iso?ds(new Date(iso)):'';
 /* ── 달력 부품 (일요일 시작) ── */
 const calMonth={};
 function calendar(key,marks,sel){const base=calMonth[key]||sel||ds();const d0=parse(base);const y=d0.getFullYear(),m=d0.getMonth();
  const first=new Date(y,m,1).getDay(),days=new Date(y,m+1,0).getDate(),today=ds();let cells='';
  for(let i=0;i<first;i++)cells+='<i class="pad"></i>';
  for(let d=1;d<=days;d++){const s=ds(new Date(y,m,d)),mk=marks[s];
   cells+=`<button type="button" class="pcal-d ${s===today?'today':''} ${s===sel?'sel':''} ${new Date(y,m,d).getDay()===0?'sun':''}" data-day="${s}" aria-label="${label(s)}${mk?.aria?' · '+mk.aria:''}"><span>${d}</span>${mk?.html||''}</button>`}
  return `<div class="panel pcal" data-cal="${key}"><div class="pcal-h"><button type="button" class="pcal-nav" data-calnav="${key}" data-v="-1" aria-label="이전 달">‹</button><b>${y}년 ${m+1}월</b><button type="button" class="pcal-nav" data-calnav="${key}" data-v="1" aria-label="다음 달">›</button><button type="button" class="pcal-today" data-calnav="${key}" data-v="0">오늘</button></div>
   <div class="pcal-g">${[...WD].map((w,i)=>`<em class="${i===0?'sun':''}">${w}</em>`).join('')}${cells}</div></div>`}
 document.addEventListener('click',e=>{const n=e.target.closest('[data-calnav]');if(!n)return;const k=n.dataset.calnav,v=Number(n.dataset.v);
  calMonth[k]=v===0?ds():addMonths((calMonth[k]||ds()).slice(0,8)+'01',v);window.archiveRefresh?.()});
 /* ── 할 일 ── */
 const taskRow=t=>{const over=!t.done&&t.date&&t.date<ds();const lk=(t.links||[]).length;
  return `<div class="ptask ${t.done?'done':''} p${t.priority||2}" data-task="${esc(t.id)}">
   <button type="button" class="ptask-chk" data-task-done="${esc(t.id)}" aria-label="${t.done?'완료 취소':'완료'}"></button>
   <button type="button" class="ptask-main" data-task-open="${esc(t.id)}"><span class="ptask-t">${esc(t.title||'제목 없음')}</span>
    <span class="ptask-m">${t.date?`<em class="${over?'over':''}">${rel(t.date)} · ${label(t.date)}</em>`:'<em>날짜 없음</em>'}${t.repeat?`<em>↻ ${repLabel(t.repeat)}</em>`:''}${lk?`<em>🔗 ${lk}</em>`:''}${t.projectId&&window.archiveWork?.pname(t.projectId)?`<em class="proj">📁 ${esc(window.archiveWork.pname(t.projectId))}</em>`:''}<em class="pri">${PRI.find(p=>p[0]===(t.priority||2))[1]}</em></span></button></div>`};
 async function tasks(){return (await R().all('task'))}
 const sortTasks=l=>l.sort((a,b)=>(a.done-b.done)||String(a.date||'9999').localeCompare(String(b.date||'9999'))||(a.priority||2)-(b.priority||2)||String(a.createdAt).localeCompare(String(b.createdAt)));
 async function toggleDone(id){const all=await tasks(),t=all.find(x=>x.id===id);if(!t)return;
  t.done=!t.done;t.doneAt=t.done?new Date().toISOString():null;
  if(!t.done&&t.nextId){const n=all.find(x=>x.id===t.nextId);if(n&&!n.done){n.deletedAt=new Date().toISOString();await R().put(n)}if(!n||!n.done)t.nextId=null}
  await R().put(t);
  if(t.done&&t.repeat&&t.date&&!t.nextId){const next=t.repeat==='daily'?addDays(t.date,1):t.repeat==='weekly'?addDays(t.date,7):addMonths(t.date,1);
   const n={...t,id:uidP(),date:next,done:false,doneAt:null,createdAt:null,nextId:null,prevId:t.id};delete n.updatedAt;await R().put(n);t.nextId=n.id;await R().put(t);toast(`반복 할 일 · 다음: ${label(next)}`)}
  window.archiveRefresh?.()}
 document.addEventListener('click',e=>{const c=e.target.closest('[data-task-done]');if(c){e.preventDefault();e.stopPropagation();toggleDone(c.dataset.taskDone);return}
  const o=e.target.closest('[data-task-open]');if(o){e.preventDefault();e.stopPropagation();tasks().then(l=>{const t=l.find(x=>x.id===o.dataset.taskOpen);if(t)taskSheet(t)});return}
  const n=e.target.closest('[data-task-new]');if(n){e.preventDefault();e.stopPropagation();taskSheet(null,n.dataset.project?(n.dataset.taskNew||''):(n.dataset.taskNew||ds()),{projectId:n.dataset.project||''})}},true);
 function toast(t){let el=document.getElementById('planToast');if(!el){el=document.createElement('div');el.id='planToast';el.className='plan-toast';el.setAttribute('aria-live','polite');document.body.append(el)}
  el.textContent=t;el.classList.add('show');clearTimeout(el._t);el._t=setTimeout(()=>el.classList.remove('show'),2600)}
 /* 할 일 편집 창 */
 async function taskSheet(t,date,pre={}){const isNew=!t;t=t?JSON.parse(JSON.stringify(t)):{id:uidP(),type:'task',title:'',date:date==null?ds():date,priority:2,repeat:'',done:false,links:[],projectId:pre.projectId||''};
  await window.archiveWork?.load?.().catch(()=>{});const projs=(window.archiveWork?.projects?.()||[]).filter(p=>p.status!=='done'||p.id===t.projectId);
  const recs=(await R().all()).filter(r=>['memo','idea','diary'].includes(r.type));
  const wrap=document.createElement('div');wrap.className='memo-sheet plan-sheet';wrap.setAttribute('role','dialog');wrap.setAttribute('aria-modal','true');
  const linkName=l=>{if(l.kind==='post'){const p=(typeof posts!=='undefined'?posts:[]).find(x=>x.id===l.id);return p?'스크랩 · '+(p.title||''):'삭제된 스크랩'}const r=recs.find(x=>x.id===l.id);return r?({memo:'메모',idea:'아이디어',diary:'일기'}[r.type])+' · '+(r.title||(r.date?label(r.date):'제목 없음')):'삭제된 기록'};
  const draw=()=>{wrap.innerHTML=`<div class="memo-panel plan-panel">
   <div class="memo-top"><button type="button" class="memo-x" data-t="close" aria-label="닫기">✕</button><span class="memo-kind">할 일</span><span class="memo-state"></span>${isNew?'':'<button type="button" class="memo-ic danger" data-t="del" aria-label="삭제">🗑</button>'}</div>
   <input class="memo-title" data-t="title" placeholder="할 일을 적어 주세요" maxlength="140" value="${esc(t.title)}">
   <div class="plan-field"><label>날짜</label><div class="plan-chips"><button type="button" data-t="date" data-v="${ds()}" class="${t.date===ds()?'on':''}">오늘</button><button type="button" data-t="date" data-v="${addDays(ds(),1)}" class="${t.date===addDays(ds(),1)?'on':''}">내일</button><input type="date" data-t="datein" value="${esc(t.date||'')}"><button type="button" data-t="date" data-v="" class="${!t.date?'on':''}">날짜 없음</button></div></div>
   <div class="plan-field"><label>중요도</label><div class="plan-chips">${PRI.map(([v,n,c])=>`<button type="button" data-t="pri" data-v="${v}" class="${(t.priority||2)===v?'on':''} ${c}">${n}</button>`).join('')}</div></div>
   <div class="plan-field"><label>반복</label><div class="plan-chips">${REP.map(([k,n])=>`<button type="button" data-t="rep" data-v="${k}" class="${(t.repeat||'')===k?'on':''}">${n}</button>`).join('')}</div>${t.repeat&&!t.date?'<p class="plan-hint">반복하려면 날짜가 필요합니다.</p>':''}</div>
   ${projs.length?`<div class="plan-field"><label>프로젝트</label><div class="plan-chips"><button type="button" data-t="proj" data-v="" class="${!t.projectId?'on':''}">없음</button>${projs.map(p=>`<button type="button" data-t="proj" data-v="${esc(p.id)}" class="${t.projectId===p.id?'on':''}">📁 ${esc(p.title||'제목 없음')}</button>`).join('')}</div></div>`:''}
   <div class="plan-field"><label>연결</label><div class="plan-links">${(t.links||[]).map((l,i)=>`<span class="memo-tag">🔗 ${esc(linkName(l))}<button type="button" data-t="unlink" data-v="${i}" aria-label="연결 해제">×</button></span>`).join('')||'<span class="memo-tag-hint">관련 메모·일기·스크랩을 붙일 수 있습니다.</span>'}</div>
    <input type="search" class="plan-linkq" data-t="linkq" placeholder="연결할 메모·스크랩 검색"><div class="plan-linkres"></div></div>
   <div class="plan-actions"><button type="button" class="btn primary" data-t="save">${isNew?'추가':'저장'}</button></div></div>`};
  draw();document.body.append(wrap);document.body.classList.add('memo-open');setTimeout(()=>wrap.querySelector('[data-t="title"]')?.focus(),40);
  const close=()=>{wrap.remove();document.body.classList.remove('memo-open')};
  const keep=()=>{t.title=wrap.querySelector('[data-t="title"]').value};
  const searchLinks=qv=>{const q=qv.trim().toLowerCase(),box=wrap.querySelector('.plan-linkres');if(!q){box.innerHTML='';return}
   const have=new Set((t.links||[]).map(l=>l.id));
   const a=recs.filter(r=>!have.has(r.id)&&[r.title,r.text].join(' ').toLowerCase().includes(q)).slice(0,6).map(r=>`<button type="button" data-t="link" data-kind="record" data-v="${esc(r.id)}">${({memo:'메모',idea:'아이디어',diary:'일기'}[r.type])} · ${esc(r.title||(r.date?label(r.date):'제목 없음'))}</button>`);
   const ps=(typeof posts!=='undefined'?posts:[]).filter(p=>!have.has(p.id)&&[p.title,p.summary].join(' ').toLowerCase().includes(q)).slice(0,6).map(p=>`<button type="button" data-t="link" data-kind="post" data-v="${esc(p.id)}">스크랩 · ${esc(p.title||'')}</button>`);
   box.innerHTML=[...a,...ps].join('')||'<span class="memo-tag-hint">찾는 항목이 없습니다.</span>'};
  wrap.addEventListener('click',async e=>{const b=e.target.closest('[data-t]');if(!b)return;const k=b.dataset.t;
   if(k==='close')return close();
   if(k==='date'){keep();t.date=b.dataset.v;if(!t.date)t.repeat='';draw();return}
   if(k==='proj'){keep();t.projectId=b.dataset.v;draw();return}
   if(k==='pri'){keep();t.priority=Number(b.dataset.v);draw();return}
   if(k==='rep'){keep();t.repeat=b.dataset.v;if(t.repeat&&!t.date)t.date=ds();draw();return}
   if(k==='unlink'){keep();t.links.splice(Number(b.dataset.v),1);draw();return}
   if(k==='link'){keep();t.links=[...(t.links||[]),{kind:b.dataset.kind,id:b.dataset.v}];draw();return}
   if(k==='del'){if(!confirm('이 할 일을 삭제할까요?'))return;t.deletedAt=new Date().toISOString();await R().put(t);close();window.archiveRefresh?.();return}
   if(k==='save'){keep();if(!t.title.trim()){wrap.querySelector('[data-t="title"]').focus();toast('할 일을 적어 주세요.');return}t.title=t.title.trim();await R().put(t);close();toast(isNew?'할 일을 추가했습니다.':'저장했습니다.');window.archiveRefresh?.()}});
  wrap.addEventListener('change',e=>{if(e.target.matches('[data-t="datein"]')){keep();t.date=e.target.value;draw()}});
  wrap.addEventListener('input',e=>{if(e.target.matches('[data-t="linkq"]'))searchLinks(e.target.value)});
  wrap.addEventListener('keydown',e=>{if(e.key==='Escape')close();if(e.key==='Enter'&&e.target.matches('[data-t="title"]'))wrap.querySelector('[data-t="save"]').click()})}
 /* ── Schedule 화면 ── */
 async function viewSchedule(v){await window.archiveWork?.load?.().catch(()=>{});const all=sortTasks(await tasks()),today=ds();
  const marks={};all.forEach(t=>{if(!t.date)return;const m=marks[t.date]||(marks[t.date]={n:0,o:0});m.n++;if(!t.done)m.o++});
  Object.values(marks).forEach(m=>{m.html=`<i class="pdot ${m.o?'':'all'}">${m.o||'✓'}</i>`;m.aria=`할 일 ${m.n}개`});
  const open=all.filter(t=>!t.done),done=all.filter(t=>t.done).sort((a,b)=>String(b.doneAt).localeCompare(String(a.doneAt)));
  const over=open.filter(t=>t.date&&t.date<today),tod=open.filter(t=>t.date===today),up=open.filter(t=>t.date&&t.date>today),none=open.filter(t=>!t.date);
  const sec=(t,l,cls='')=>l.length?`<h4 class="memo-h ${cls}">${t} <span>${l.length}</span></h4><div class="panel ptask-list">${l.map(taskRow).join('')}</div>`:'';
  const upByDay=[...new Set(up.map(t=>t.date))].slice(0,10).map(d=>sec(label(d)+' · '+rel(d),up.filter(t=>t.date===d))).join('');
  v.insertAdjacentHTML('beforeend',`<div class="memo-tools"><input class="ptask-quick" id="taskQuick" placeholder="＋ 오늘 할 일 빠르게 추가 (Enter)" autocomplete="off"><button type="button" class="btn primary" data-task-new="${today}">＋ 할 일</button></div>
   ${calendar('schedule',marks,'')}
   ${!all.length?`<div class="panel area-empty"><b>예정된 할 일이 없습니다</b><p>위 칸에 적고 Enter를 누르거나 ＋ 할 일로 추가하세요. 날짜·중요도·반복·메모 연결을 정할 수 있습니다.</p></div>`:''}
   ${sec('지난 할 일',over,'over')}${sec('오늘',tod)}${upByDay}${sec('날짜 없음',none)}
   ${done.length?`<details class="ptask-done"><summary>완료 ${done.length}</summary><div class="panel ptask-list">${done.slice(0,30).map(taskRow).join('')}</div></details>`:''}`);
  const qk=document.getElementById('taskQuick');qk.addEventListener('keydown',async e=>{if(e.key!=='Enter'||e.isComposing)return;const v2=qk.value.trim();if(!v2)return;
   await R().put({id:uidP(),type:'task',title:v2,date:today,priority:2,repeat:'',done:false,links:[]});qk.value='';toast('오늘 할 일에 추가했습니다.');window.archiveRefresh?.()})}
 /* ── Diary 화면 ── */
 const diaryCard=d=>`<button type="button" class="pdiary" data-memo-open="${esc(d.id)}"><span class="pdiary-mw">${moodOf(d.mood)}${wOf(d.weather)}</span><span class="pdiary-b"><b>${esc(d.title||'제목 없는 일기')}</b><span>${esc(String(d.text||'').replace(/\s+/g,' ').slice(0,80))}</span></span><span class="pdiary-t">${new Date(d.createdAt).toLocaleTimeString('ko-KR',{hour:'2-digit',minute:'2-digit'})}</span></button>`;
 async function viewDiary(v){const all=(await R().all('diary')).sort((a,b)=>String(b.date).localeCompare(String(a.date))||String(b.createdAt).localeCompare(String(a.createdAt)));
  const marks={};all.forEach(d=>{const m=marks[d.date]||(marks[d.date]={l:[]});m.l.push(d)});
  Object.values(marks).forEach(m=>{const last=m.l[0];m.html=`<i class="pmood">${moodOf(last.mood)||'•'}</i>${m.l.length>1?`<i class="pcnt">${m.l.length}</i>`:''}`;m.aria=`일기 ${m.l.length}편`});
  const mon=(calMonth.diary||ds()).slice(0,7);const inMon=all.filter(d=>String(d.date).startsWith(mon));
  const days=[...new Set(inMon.map(d=>d.date))];
  v.insertAdjacentHTML('beforeend',`<div class="memo-tools"><span class="pdiary-sum">${mon.replace('-','년 ')}월 · 일기 ${inMon.length}편</span><button type="button" class="btn primary" data-diary-new="${ds()}">＋ 오늘 일기</button></div>
   ${calendar('diary',marks,'')}
   ${!all.length?`<div class="panel area-empty"><b>아직 일기가 없습니다</b><p>하루에 여러 편 쓸 수 있고, 기분과 날씨를 함께 남길 수 있습니다. 달력의 날짜를 누르면 그날의 데일리 노트가 열립니다.</p></div>`:''}
   ${days.map(d=>`<h4 class="memo-h">${label(d)} <span>${marks[d].l.length}</span></h4><div class="pdiary-list">${marks[d].l.map(diaryCard).join('')}</div>`).join('')}`)}
 document.addEventListener('click',e=>{const n=e.target.closest('[data-diary-new]');if(n){e.preventDefault();e.stopPropagation();M()?.open(null,'diary',{date:n.dataset.diaryNew||ds()})}},true);
 /* ── 데일리 노트 ── */
 async function dayData(date){const all=await R().all();const ps=(typeof posts!=='undefined'?posts:[]);
  return {diary:all.filter(r=>r.type==='diary'&&r.date===date).sort((a,b)=>String(a.createdAt).localeCompare(String(b.createdAt))),
   task:sortTasks(all.filter(r=>r.type==='task'&&(r.date===date||(date===ds()&&!r.done&&r.date&&r.date<date)))),
   notes:all.filter(r=>(r.type==='memo'||r.type==='idea')&&(dayOf(r.createdAt)===date||dayOf(r.updatedAt)===date)),
   scraps:ps.filter(p=>dayOf(p.createdAt)===date)}}
 const noteRow=r=>`<button type="button" class="area-row" data-memo-open="${esc(r.id)}"><span class="area-row-t">${r.icon?esc(r.icon)+' ':''}${esc(r.title||'제목 없음')}</span><span class="area-row-m">${r.type==='idea'?'Brainstorm':'Memo'}${dayOf(r.createdAt)===dayOf(r.updatedAt)?'':' · 수정'}</span></button>`;
 const scrapRow=p=>`<button type="button" class="area-row" data-area-post="${esc(p.id)}"><span class="area-row-t">${esc(p.title||'제목 없음')}</span><span class="area-row-m">${esc((typeof platforms!=='undefined'&&platforms[p.platform]?.name)||p.platform||'')}</span></button>`;
 function dayHtml(date,d,compact){const sec=(t,body,act='')=>`<section class="pday-sec"><div class="pday-h"><h4>${t}</h4>${act}</div>${body}</section>`;
  return `${sec(`할 일 <span>${d.task.filter(t=>!t.done).length}/${d.task.length}</span>`,d.task.length?`<div class="panel ptask-list">${d.task.map(taskRow).join('')}</div>`:'<p class="pday-none">할 일이 없습니다.</p>',`<button type="button" class="btn" data-task-new="${date}">＋ 할 일</button>`)}
   ${sec(`일기 <span>${d.diary.length}</span>`,d.diary.length?`<div class="pdiary-list">${d.diary.map(diaryCard).join('')}</div>`:'<p class="pday-none">아직 쓴 일기가 없습니다.</p>',`<button type="button" class="btn" data-diary-new="${date}">＋ 일기</button>`)}
   ${!compact||d.notes.length?sec(`메모 · 아이디어 <span>${d.notes.length}</span>`,d.notes.length?`<div class="area-list panel">${d.notes.map(noteRow).join('')}</div>`:'<p class="pday-none">이날 쓴 메모가 없습니다.</p>'):''}
   ${!compact||d.scraps.length?sec(`저장한 스크랩 <span>${d.scraps.length}</span>`,d.scraps.length?`<div class="area-list panel">${d.scraps.map(scrapRow).join('')}</div>`:'<p class="pday-none">이날 저장한 스크랩이 없습니다.</p>'):''}`}
 async function viewDay(v,date){await window.archiveWork?.load?.().catch(()=>{});const d=await dayData(date);const today=ds();
  v.innerHTML=`<div class="pday-top"><button type="button" class="pcal-nav" data-day="${addDays(date,-1)}" aria-label="전날">‹</button><div><h2>${longLabel(date)}</h2><h3>${rel(date)} · 데일리 노트</h3></div><button type="button" class="pcal-nav" data-day="${addDays(date,1)}" aria-label="다음 날">›</button>${date!==today?`<button type="button" class="pcal-today" data-day="${today}">오늘</button>`:''}</div>${dayHtml(date,d,false)}`}
 async function viewToday(box){await window.archiveWork?.load?.().catch(()=>{});const t=ds(),d=await dayData(t);
  box.innerHTML=`<div class="section-head"><div><h2>오늘</h2><h3>${longLabel(t)} · 데일리 노트</h3></div><div class="actions"><button type="button" class="btn" data-day="${t}">오늘 전체 보기 →</button></div></div><div class="pday-today">${dayHtml(t,d,true)}</div>`}
 window.archiveViews=Object.assign(window.archiveViews||{},{schedule:viewSchedule,diary:viewDiary});
 window.archivePlan={calendar,viewDay,viewToday,taskSheet,taskRow,sortTasks,ds,longLabel};
})();
''',
 'areas.js': r'''/* areas-20261218: 영역 구조(홈 · 스크랩 · 기록 · 업무) — A단계 뼈대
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
  goal:'<circle cx="12" cy="12" r="8"/><circle cx="12" cy="12" r="4"/><circle cx="12" cy="12" r=".6"/>'};
 const icon=(n,s=22)=>`<svg width="${s}" height="${s}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">${IC[n]||''}</svg>`;
 const AREAS={
  scrap:{name:'Scrap',ko:'스크랩',sub:Object.entries(platforms).map(([k,v])=>[k,k==='naverblog'?'블로그':k==='twitter'?'X':v.name])},
  records:{name:'Memories',ko:'메모 · 일기 · 브레인스토밍',sub:[['memo','Memo'],['diary','Diary'],['idea','Brainstorm']],stage:{memo:'B',diary:'C',idea:'B'}},
  work:{name:'Work',ko:'일정 · 프로젝트 · 목표',sub:[['schedule','Schedule'],['project','Project'],['goal','Goal']],stage:{schedule:'C',project:'D',goal:'D'}}};
 const DESC={memo:['아직 메모가 없습니다','빠르게 적고, 고정하고, 색으로 구분하는 메모장입니다.'],
  diary:['아직 일기가 없습니다','날짜별 한 편, 사진과 오늘의 기분을 함께 남기는 일기장입니다.'],
  idea:['아직 아이디어가 없습니다','떠오른 생각을 카드로 적고 묶음별로 정리하는 보드입니다.'],
  schedule:['예정된 할 일이 없습니다','마감일과 중요도로 할 일을 관리하고 달력에서 한눈에 봅니다.'],
  project:['진행 중인 프로젝트가 없습니다','상태·기간과 관련 메모·스크랩을 한 페이지에 모읍니다.'],
  goal:['설정한 목표가 없습니다','목표 → 세부 결과 → 할 일로 나누고 진행률을 확인합니다.']};
 const st={area:'home',sub:{records:'memo',work:'schedule'},q:'',day:'',item:''};
 const PAGE={proj:['project','projectPage'],goalv:['goal','goalPage']};let searchSeq=0;
 window.archiveArea=st;
 /* ── 주소(#/@home, #/@records/memo, #/@work/schedule, #/@scrap) ── */
 const hashOf=()=>st.area==='day'?'#/@day/'+st.day:PAGE[st.area]?'#/@'+st.area+'/'+encodeURIComponent(st.item):st.area==='scrap'?(route.platform?'#/'+encodeURIComponent(route.platform)+(route.folder?'/'+encodeURIComponent(route.folder):''):'#/@scrap'):st.area==='home'?'#/':'#/@'+st.area+'/'+st.sub[st.area];
 const setHash=()=>{try{history.replaceState({navkit:1,p:route.platform,f:route.folder,navDepth:0,area:st.area},'',hashOf())}catch{}};
 (()=>{const h=location.hash||'';const dm=/^#\/@day\/(\d{4}-\d{2}-\d{2})/.exec(h);if(dm){st.area='day';st.day=dm[1];return}const pm=/^#\/@(proj|goalv)\/([^/?#]+)/.exec(h);if(pm){st.area=pm[1];st.item=decodeURIComponent(pm[2]);return}const m=/^#\/@(records|work|scrap)(?:\/([a-z]+))?/.exec(h);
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
    paint([]);(window.archiveRecords?.all()||Promise.resolve([])).then(all=>paint(all.filter(r=>[r.title,r.text,(r.tags||[]).join(' '),r.topic||''].join(' ').toLocaleLowerCase().includes(q)))).catch(()=>{});return}
   body.innerHTML=`<div id="areaToday">${window.archivePlan?'':`<div class="section-head"><div><h2>오늘</h2><h3>${new Date().getMonth()+1}월 ${new Date().getDate()}일 · 할 일과 기록을 한눈에</h3></div></div>
   <div class="area-today">
    <button type="button" class="panel area-tile" data-area="work/schedule">${icon('schedule')}<b>오늘 할 일</b><span>0개 · 일정 기능 준비 중</span></button>
    <button type="button" class="panel area-tile" data-area="records/diary">${icon('diary')}<b>오늘 일기</b><span>아직 없음 · 일기 기능 준비 중</span></button>
   </div>`}</div>
   <div class="section-head"><div><h2>영역</h2><h3>Scrap · Memories · Work로 이동합니다.</h3></div></div>
   <div class="area-cards">
    <button type="button" class="panel area-card" data-area="scrap">${icon('scrap',26)}<div><strong>Scrap</strong><div class="muted">플랫폼 4개 · 폴더 ${nF}개 · 스크랩 ${nP}개</div></div><span class="muted">열기 →</span></button>
    <button type="button" class="panel area-card" data-area="records">${icon('records',26)}<div><strong>Memories</strong><div class="muted">메모 · 일기 · 브레인스토밍<span id="areaRecCount"></span></div></div><span class="muted">열기 →</span></button>
    <button type="button" class="panel area-card" data-area="work">${icon('work',26)}<div><strong>Work</strong><div class="muted">일정 · 프로젝트 · 목표<span id="areaWorkCount"></span></div></div><span class="muted">열기 →</span></button>
   </div>
   <div id="areaRecent"></div>
   <div class="section-head"><div><h2>최근 스크랩</h2><h3>마지막으로 저장한 스크랩입니다.</h3></div></div>
   <div class="area-list panel">${recent(4).map(postRow).join('')||'<p class="area-empty-t">아직 스크랩이 없습니다.</p>'}</div>`;
   if(window.archivePlan){const tb=$('areaToday');if(tb)window.archivePlan.viewToday(tb).catch(()=>{})}
   if(window.archiveMemo){window.archiveMemo.recent(4).then(rs=>{const box=$('areaRecent');if(box&&rs.length)box.innerHTML=`<div class="section-head"><div><h2>최근 기록</h2><h3>Memo · Brainstorm에서 마지막으로 고친 기록입니다.</h3></div></div><div class="area-list panel">${rs.map(recRow).join('')}</div>`;
    window.archiveRecords.all().then(all=>{const n=all.filter(r=>['memo','idea','diary'].includes(r.type)).length,c=$('areaRecCount');if(c&&n)c.textContent=` · 기록 ${n}개`;
     const np=all.filter(r=>r.type==='project'&&r.status!=='done').length,ng=all.filter(r=>r.type==='goal').length,w=$('areaWorkCount');if(w&&(np||ng))w.textContent=` · 진행 프로젝트 ${np} · 목표 ${ng}`})}).catch(()=>{})}};
  draw();const inp=$('areaSearch');inp.addEventListener('input',()=>{st.q=inp.value;draw()})}
 const RT={memo:'Memo',idea:'Brainstorm',diary:'Diary',task:'할 일',project:'Project',goal:'Goal'};
 const recRow=r=>{const at=r.type==='task'?`data-task-open="${esc(r.id)}"`:r.type==='project'?`data-proj-open="${esc(r.id)}"`:r.type==='goal'?`data-goal-open="${esc(r.id)}"`:`data-memo-open="${esc(r.id)}"`;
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
  if(PAGE[st.area]&&window.archiveWork){const f=st.area==='proj'?window.archiveWork.viewProjectPage:window.archiveWork.viewGoalPage;f(v,st.item).then(()=>queueMicrotask(()=>window.scrapFontApply?.())).catch(err=>v.innerHTML=`<div class="warning">불러오지 못했습니다. ${esc(err.message)}</div>`);return}
  if(st.area==='home')drawHome(v);else drawSection(v,st.area);queueMicrotask(()=>window.scrapFontApply?.())}
 /* ── 이동 막대: 하단 탭 · 레일 · 사이드바 ── */
 const tab=document.createElement('nav');tab.className='nav-tabbar area-tabbar';tab.setAttribute('aria-label','영역 이동');
 tab.innerHTML=['scrap','records','work'].map(k=>`<button type="button" data-area="${k}" data-areatab="${k}"><b>${icon(k)}</b><span>${AREAS[k].name}</span></button>`).join('');
 const side=document.createElement('nav');side.className='area-side';side.setAttribute('aria-label','영역 이동');
 side.innerHTML=`<button type="button" class="area-side-home" data-area="home" data-areatab="home">${icon('home',20)}<span>Home</span></button>`+
  ['scrap','records','work'].map(k=>`<div class="area-side-g"><button type="button" class="area-side-a" data-area="${k}" data-areatab="${k}">${icon(k,20)}<span>${AREAS[k].name}</span></button>
  <div class="area-side-sub">${AREAS[k].sub.map(([s,n])=>`<button type="button" data-area="${k}/${s}" data-areasub="${k}/${s}">${esc(n)}</button>`).join('')}</div></div>`).join('');
 function syncNav(){const cur=PAGE[st.area]?'work':st.area,sub=PAGE[st.area]?PAGE[st.area][0]:cur==='scrap'?route.platform:st.sub[cur];
  document.querySelectorAll('[data-areatab]').forEach(b=>{const on=b.dataset.areatab===cur;b.classList.toggle('on',on);b.setAttribute('aria-current',on?'page':'false')});
  document.querySelectorAll('[data-areasub]').forEach(b=>b.classList.toggle('on',b.dataset.areasub===cur+'/'+sub));
  const sideMode=matchMedia(SIDE).matches?'side':matchMedia(PHONE).matches?'':'rail';
  document.body.classList.toggle('area-mode-side',sideMode==='side');document.body.classList.toggle('area-mode-rail',sideMode==='rail');
  document.body.classList.toggle('area-on',true);syncFab?.()}
 const fab=document.createElement('button');fab.type='button';fab.className='area-fab';fab.setAttribute('aria-label','빠른 기록');fab.textContent='＋';
 fab.addEventListener('click',e=>{const sub=st.area==='records'?st.sub.records:st.area==='work'?st.sub.work:'';const today=window.archivePlan?.ds?.();
  if(st.area==='work'&&sub==='schedule'&&window.archivePlan){window.archivePlan.taskSheet(null,today);return}
  if(st.area==='records'&&sub==='diary'&&window.archiveMemo){window.archiveMemo.open(null,'diary',{date:today});return}
  if(st.area==='day'&&window.archiveMemo){window.archiveMemo.open(null,'diary',{date:st.day});return}
  const W=window.archiveWork;if(W){if(st.area==='work'&&sub==='project'){W.projectSheet(null);return}if(st.area==='work'&&sub==='goal'){W.goalSheet(null);return}
   if(st.area==='proj'&&window.archivePlan){window.archivePlan.taskSheet(null,'',{projectId:st.item});return}if(st.area==='goalv'){W.projectSheet(null,{goalId:st.item,stay:true});return}}
  if(window.archiveMemo){window.archiveMemo.open(null,sub==='idea'?'idea':'memo')}});
 const syncFab=()=>{fab.hidden=!(window.archiveMemo&&(st.area==='home'||st.area==='day'||(st.area==='records'&&(['memo','idea'].includes(st.sub.records)||(st.sub.records==='diary'&&window.archivePlan)))||(st.area==='work'&&st.sub.work==='schedule'&&window.archivePlan)||(window.archiveWork&&(PAGE[st.area]||(st.area==='work'&&['project','goal'].includes(st.sub.work))))))};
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
OLD = '<script src="./plan.js?v=plan-20261218"></script><script src="./areas.js?v=plan-20261218"></script>'
NEW = (f'<script src="./plan.js?v={MARK}"></script>'
       f'<link rel="stylesheet" href="./work.css?v={MARK}"><script src="./work.js?v={MARK}"></script>'
       f'<script src="./areas.js?v={MARK}"></script>')
if NEW not in s:
    assert s.count(OLD) == 1, 'index.html에서 plan.js · areas.js 연결 위치를 찾지 못했습니다. 중단합니다.'
    s = s.replace(OLD, NEW)
if s != s0:
    shutil.copy(idx, f'index.html.before-work-{stamp}.bak')
    idx.write_text(s, encoding='utf-8'); changed.append('index.html')

assert hashlib.md5(guest.read_bytes()).hexdigest() == g_md5, '게스트 화면 파일이 바뀌었습니다. 중단합니다.'
print('변경된 파일:', ', '.join(changed) if changed else '없음 (이미 적용됨)')
print('게스트 화면(guest-app.html): 변경 없음')
