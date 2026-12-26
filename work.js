/* work-20261218: D단계 Work — Project · Goal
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
 async function viewProjectPage(v,id){await load();await window.archiveProjDoc?.load();const p=cache.projects.find(x=>x.id===id);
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
   ${window.archiveProjDoc?.section(p)||''}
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
    if(k==='del'){const nd=(await R().all('pdoc')).filter(d=>d.projectId===p.id).length;if(!confirm(`이 프로젝트를 삭제할까요? 묶여 있던 할 일은 Schedule에 그대로 남습니다.${nd?`\n프로젝트 문서 ${nd}개도 함께 휴지통으로 옮겨집니다.`:''}`))return;p.deletedAt=new Date().toISOString();await R().put(p);await window.archiveProjDoc?.dropWith(p.id,p.deletedAt);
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
