/* plan-20261218 (+ work-20261218 프로젝트 연결): C단계 날짜 기록 — 달력 · Diary · Schedule(할 일) · 데일리 노트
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
 const moodOf=v=>v?window.archiveMood?.face(v)||M()?.MOODS?.[v-1]?.[0]||'':'';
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
 const taskRow=(t,o)=>{const over=!t.done&&t.date&&t.date<ds();const lk=(t.links||[]).length;
  return `<div class="ptask ${t.done?'done':''} p${t.priority||2}" data-task="${esc(t.id)}">
   <button type="button" class="ptask-chk" data-task-done="${esc(t.id)}" aria-label="${t.done?'완료 취소':'완료'}"></button>
   <button type="button" class="ptask-main" data-task-open="${esc(t.id)}"><span class="ptask-t">${esc(t.title||'제목 없음')}</span>
    <span class="ptask-m">${t.date?`<em class="${over?'over':''}">${rel(t.date)} · ${label(t.date)}</em>`:'<em>날짜 없음</em>'}${t.repeat?`<em>↻ ${repLabel(t.repeat)}</em>`:''}${lk?`<em>🔗 ${lk}</em>`:''}${typeof o?.proj==='string'?(o.proj?`<em class="proj">${esc(o.proj)}</em>`:''):t.projectId&&window.archiveWork?.pname(t.projectId)?`<em class="proj">📁 ${esc(window.archiveWork.pname(t.projectId))}</em>`:''}<em class="pri">${PRI.find(p=>p[0]===(t.priority||2))[1]}</em></span></button></div>`};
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
  const stg=()=>projs.find(p=>p.id===t.projectId)?.stages||[]; /* projtabs-20261231: 프로젝트의 단계 */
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
   ${stg().length?`<div class="plan-field"><label>단계</label><div class="plan-chips">${[{id:'',name:'단계 없음'},...stg()].map(x=>`<button type="button" data-t="stage" data-v="${esc(x.id)}" class="${(stg().some(y=>y.id===t.stage)?t.stage:'')===x.id?'on':''}">${esc(x.name)}</button>`).join('')}</div></div>`:''}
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
   if(k==='proj'){keep();if(t.projectId!==b.dataset.v){delete t.stage;delete t.srcDoc;delete t.srcText}t.projectId=b.dataset.v;draw();return}
   if(k==='stage'){keep();if(b.dataset.v)t.stage=b.dataset.v;else delete t.stage;draw();return}
   if(k==='pri'){keep();t.priority=Number(b.dataset.v);draw();return}
   if(k==='rep'){keep();t.repeat=b.dataset.v;if(t.repeat&&!t.date)t.date=ds();draw();return}
   if(k==='unlink'){keep();t.links.splice(Number(b.dataset.v),1);draw();return}
   if(k==='link'){keep();t.links=[...(t.links||[]),{kind:b.dataset.kind,id:b.dataset.v}];draw();return}
   if(k==='del'){if(!confirm('이 할 일을 삭제할까요?'))return;t.deletedAt=new Date().toISOString();await R().put(t);close();window.archiveRefresh?.();return}
   if(k==='save'){keep();if(!t.title.trim()){wrap.querySelector('[data-t="title"]').focus();toast('할 일을 적어 주세요.');return}t.title=t.title.trim();await R().put(t);close();toast(isNew?'할 일을 추가했습니다.':'저장했습니다.');window.archiveRefresh?.()}});
  wrap.addEventListener('change',e=>{if(e.target.matches('[data-t="datein"]')){keep();t.date=e.target.value;draw()}});
  wrap.addEventListener('input',e=>{if(e.target.matches('[data-t="linkq"]'))searchLinks(e.target.value)});
  wrap.addEventListener('keydown',e=>{if(e.key==='Escape')close();if(e.key==='Enter'&&!e.isComposing&&e.keyCode!==229&&e.target.matches('[data-t="title"]'))wrap.querySelector('[data-t="save"]').click()})}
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
 /* diarycard-20261225: 날짜(2026.12.25) · 키워드 · 시각 — 제목은 화면 읽기와 도움말(title)로만 */
 const diaryCard=d=>{const name=d.title||d.tplName||'제목 없는 일기',dt=String(d.date||'').replace(/-/g,'.'),tags=d.tags||[];
  return `<button type="button" class="pdiary" data-memo-open="${esc(d.id)}" title="${esc(name)}" aria-label="${esc(`${dt} 일기 · ${name}${tags.length?' · '+tags.join(', '):''}`)}"><span class="pdiary-mw">${moodOf(d.mood)||'<span class="pdiary-nf" aria-hidden="true"></span>'}${wOf(d.weather)}</span><span class="pdiary-b"><b>${esc(dt)}</b><span class="${tags.length?'pdiary-k':'pdiary-k no'}">${tags.length?tags.map(t=>`<i>#${esc(t)}</i>`).join(' '):'키워드 없음'}</span></span><span class="pdiary-t">${d.pinned?'📌 ':''}${new Date(d.createdAt).toLocaleTimeString('ko-KR',{hour:'2-digit',minute:'2-digit'})}</span></button>`};
 async function viewDiary(v){const all=(await R().all('diary')).sort((a,b)=>String(b.date).localeCompare(String(a.date))||String(b.createdAt).localeCompare(String(a.createdAt)));
  const marks={};all.forEach(d=>{const m=marks[d.date]||(marks[d.date]={l:[]});m.l.push(d)});
  Object.values(marks).forEach(m=>{const last=m.l[0];m.html=`<i class="pmood">${moodOf(last.mood)||'•'}</i>${m.l.length>1?`<i class="pcnt">${m.l.length}</i>`:''}`;m.aria=`일기 ${m.l.length}편`});
  const mon=(calMonth.diary||ds()).slice(0,7);const inMon=all.filter(d=>String(d.date).startsWith(mon));
  const pins=all.filter(d=>d.pinned),rest=inMon.filter(d=>!d.pinned);
  v.insertAdjacentHTML('beforeend',`<div class="memo-tools"><span class="pdiary-sum">${mon.replace('-','년 ')}월 · 일기 ${inMon.length}편</span><button type="button" class="btn" data-dt-open>📋 템플릿</button><button type="button" class="btn primary" data-diary-new="${ds()}">＋ 오늘 일기</button></div>
   ${calendar('diary',marks,'')}
   ${!all.length?`<div class="panel area-empty"><b>아직 일기가 없습니다</b><p>하루에 여러 편 쓸 수 있고, 기분과 날씨를 함께 남길 수 있습니다. 달력의 날짜를 누르면 그날의 데일리 노트가 열립니다.</p></div>`:''}
   ${pins.length?`<h4 class="memo-h">📌 고정 <span>${pins.length}</span></h4><div class="pdiary-list">${pins.map(diaryCard).join('')}</div>`:''}
   ${rest.length?`<h4 class="memo-h">${pins.length?'일기':`${Number(mon.slice(5))}월 일기`} <span>${rest.length}</span></h4><div class="pdiary-list">${rest.map(diaryCard).join('')}</div>`:''}`)}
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
 async function viewToday(box){await window.archiveWork?.load?.().catch(()=>{});const t=ds(),d=await dayData(t),mood=await (window.archiveMood?.html().catch(()=>'')||'');
  box.innerHTML=`${mood}<div class="section-head"><div><h2>오늘</h2><h3>${longLabel(t)} · 데일리 노트</h3></div><div class="actions"><button type="button" class="btn" data-day="${t}">오늘 전체 보기 →</button></div></div><div class="pday-today">${dayHtml(t,d,true)}</div>`}
 window.archiveViews=Object.assign(window.archiveViews||{},{schedule:viewSchedule,diary:viewDiary});
 window.archivePlan={calendar,viewDay,viewToday,taskSheet,taskRow,sortTasks,ds,longLabel};
})();
