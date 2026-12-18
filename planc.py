# 웹사이트 개선 1차 · C단계 일정과 일기 (plan-20261218)
# 1) Work › Schedule: 할 일(날짜·중요도·완료·반복·메모/스크랩 연결), 일요일 시작 달력, 지난/오늘/예정 구분, Enter 빠른 추가
# 2) Memories › Diary: 하루 여러 편, 기분 5단계 · 날씨 선택, 달력에 기분 표시
# 3) 데일리 노트: 달력 날짜를 누르면 그날의 할 일·일기·메모·스크랩 모아보기 (#/@day/날짜)
# 4) Home 「오늘」 = 오늘의 데일리 노트 (지난 할 일 포함, 바로 완료 체크)
# ※ 게스트 화면(guest-app.html)은 수정하지 않음 · 저장 형식 변경 없음(기록 저장소 그대로 사용)
# 사용: 사이트 폴더에서 python3 planc.py  (여러 번 실행해도 결과 같음)
# 되돌리기: 만들어진 .bak 파일로 index.html 복원, plan.js · plan.css 삭제, memo.js · areas.js는 이전 버전으로
import pathlib, shutil, sys, datetime, hashlib

MARK = 'plan-20261218'
idx, guest = pathlib.Path('index.html'), pathlib.Path('guest-app.html')
for f in (idx, guest, pathlib.Path('memo.js'), pathlib.Path('records.js')):
    if not f.exists(): sys.exit(f'{f}을(를) 찾지 못했습니다. 사이트 폴더(sns-data)에서 실행해 주세요. 중단합니다.')
s = idx.read_text(encoding='utf-8')
g_md5 = hashlib.md5(guest.read_bytes()).hexdigest()
stamp = datetime.datetime.now().strftime('%Y%m%d-%H%M%S')
changed = []
if 'memo.js?v=' not in s:
    sys.exit('index.html에 B단계(memo) 적용 내용이 없습니다. main 최신 내용에서 브랜치를 만들었는지 확인해 주세요. 중단합니다.')

FILES = {
 'plan.js': r'''/* plan-20261218: C단계 날짜 기록 — 달력 · Diary · Schedule(할 일) · 데일리 노트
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
    <span class="ptask-m">${t.date?`<em class="${over?'over':''}">${rel(t.date)} · ${label(t.date)}</em>`:'<em>날짜 없음</em>'}${t.repeat?`<em>↻ ${repLabel(t.repeat)}</em>`:''}${lk?`<em>🔗 ${lk}</em>`:''}<em class="pri">${PRI.find(p=>p[0]===(t.priority||2))[1]}</em></span></button></div>`};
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
  const n=e.target.closest('[data-task-new]');if(n){e.preventDefault();e.stopPropagation();taskSheet(null,n.dataset.taskNew||ds())}},true);
 function toast(t){let el=document.getElementById('planToast');if(!el){el=document.createElement('div');el.id='planToast';el.className='plan-toast';el.setAttribute('aria-live','polite');document.body.append(el)}
  el.textContent=t;el.classList.add('show');clearTimeout(el._t);el._t=setTimeout(()=>el.classList.remove('show'),2600)}
 /* 할 일 편집 창 */
 async function taskSheet(t,date){const isNew=!t;t=t?JSON.parse(JSON.stringify(t)):{id:uidP(),type:'task',title:'',date:date||ds(),priority:2,repeat:'',done:false,links:[]};
  const recs=(await R().all()).filter(r=>['memo','idea','diary'].includes(r.type));
  const wrap=document.createElement('div');wrap.className='memo-sheet plan-sheet';wrap.setAttribute('role','dialog');wrap.setAttribute('aria-modal','true');
  const linkName=l=>{if(l.kind==='post'){const p=(typeof posts!=='undefined'?posts:[]).find(x=>x.id===l.id);return p?'스크랩 · '+(p.title||''):'삭제된 스크랩'}const r=recs.find(x=>x.id===l.id);return r?({memo:'메모',idea:'아이디어',diary:'일기'}[r.type])+' · '+(r.title||(r.date?label(r.date):'제목 없음')):'삭제된 기록'};
  const draw=()=>{wrap.innerHTML=`<div class="memo-panel plan-panel">
   <div class="memo-top"><button type="button" class="memo-x" data-t="close" aria-label="닫기">✕</button><span class="memo-kind">할 일</span><span class="memo-state"></span>${isNew?'':'<button type="button" class="memo-ic danger" data-t="del" aria-label="삭제">🗑</button>'}</div>
   <input class="memo-title" data-t="title" placeholder="할 일을 적어 주세요" maxlength="140" value="${esc(t.title)}">
   <div class="plan-field"><label>날짜</label><div class="plan-chips"><button type="button" data-t="date" data-v="${ds()}" class="${t.date===ds()?'on':''}">오늘</button><button type="button" data-t="date" data-v="${addDays(ds(),1)}" class="${t.date===addDays(ds(),1)?'on':''}">내일</button><input type="date" data-t="datein" value="${esc(t.date||'')}"><button type="button" data-t="date" data-v="" class="${!t.date?'on':''}">날짜 없음</button></div></div>
   <div class="plan-field"><label>중요도</label><div class="plan-chips">${PRI.map(([v,n,c])=>`<button type="button" data-t="pri" data-v="${v}" class="${(t.priority||2)===v?'on':''} ${c}">${n}</button>`).join('')}</div></div>
   <div class="plan-field"><label>반복</label><div class="plan-chips">${REP.map(([k,n])=>`<button type="button" data-t="rep" data-v="${k}" class="${(t.repeat||'')===k?'on':''}">${n}</button>`).join('')}</div>${t.repeat&&!t.date?'<p class="plan-hint">반복하려면 날짜가 필요합니다.</p>':''}</div>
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
 async function viewSchedule(v){const all=sortTasks(await tasks()),today=ds();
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
 async function viewDay(v,date){const d=await dayData(date);const today=ds();
  v.innerHTML=`<div class="pday-top"><button type="button" class="pcal-nav" data-day="${addDays(date,-1)}" aria-label="전날">‹</button><div><h2>${longLabel(date)}</h2><h3>${rel(date)} · 데일리 노트</h3></div><button type="button" class="pcal-nav" data-day="${addDays(date,1)}" aria-label="다음 날">›</button>${date!==today?`<button type="button" class="pcal-today" data-day="${today}">오늘</button>`:''}</div>${dayHtml(date,d,false)}`}
 async function viewToday(box){const t=ds(),d=await dayData(t);
  box.innerHTML=`<div class="section-head"><div><h2>오늘</h2><h3>${longLabel(t)} · 데일리 노트</h3></div><div class="actions"><button type="button" class="btn" data-day="${t}">오늘 전체 보기 →</button></div></div><div class="pday-today">${dayHtml(t,d,true)}</div>`}
 window.archiveViews=Object.assign(window.archiveViews||{},{schedule:viewSchedule,diary:viewDiary});
 window.archivePlan={calendar,viewDay,viewToday,taskSheet,ds,longLabel};
})();
''',
 'plan.css': r'''/* plan-20261218: 달력 · Diary · Schedule · 데일리 노트 */
.pcal{padding:14px!important;margin-bottom:14px}
.pcal-h{display:flex;align-items:center;gap:6px;margin-bottom:10px}
.pcal-h b{flex:1;text-align:center;font-size:16px;color:#16244A}
.pcal-nav,.pcal-today{min-width:44px;height:40px;border-radius:12px;border:1px solid rgba(255,255,255,.9);background:rgba(255,255,255,.7);font:inherit;font-size:18px;color:#1E50E6;cursor:pointer}
.pcal-today{font-size:13px;padding:0 12px;font-weight:600}
.pcal-g{display:grid;grid-template-columns:repeat(7,1fr);gap:4px;text-align:center}
.pcal-g em{font-style:normal;font-size:12px;color:#8A97B8;padding:4px 0}
.pcal-g em.sun,.pcal-d.sun span{color:#E2553A}
.pcal-d{position:relative;min-height:46px;display:flex;flex-direction:column;align-items:center;justify-content:flex-start;gap:2px;padding:6px 0 4px;border:0;border-radius:12px;background:transparent;font:inherit;cursor:pointer;color:#16244A}
.pcal-d span{font-size:14px;line-height:1.2;width:26px;height:26px;display:inline-flex;align-items:center;justify-content:center;border-radius:50%}
.pcal-d:hover{background:rgba(255,255,255,.7)}
.pcal-d.today span{background:#1E50E6;color:#fff!important;font-weight:700}
.pdot{font-style:normal;font-size:10px;font-weight:700;min-width:16px;height:16px;line-height:16px;border-radius:999px;background:#FF5C1F;color:#fff;padding:0 4px}
.pdot.all{background:#0E8A7A}
.pmood{font-style:normal;font-size:15px;line-height:1}
.pcnt{position:absolute;left:calc(50% + 10px);top:2px;font-style:normal;font-size:9.5px;font-weight:700;color:#1E50E6;background:#E3ECFF;border-radius:999px;padding:0 4px}
@media (max-width:699px){.pcal-d{min-height:42px}.pcal-d span{width:24px;height:24px;font-size:13px}}
/* 할 일 */
.ptask-quick{flex:1 1 220px}
.ptask-list{padding:6px!important;display:flex;flex-direction:column;gap:4px;margin-bottom:8px}
.ptask{display:flex;align-items:center;gap:4px;border-radius:14px;background:rgba(255,255,255,.6);padding:4px 6px 4px 4px}
.ptask-chk{flex:0 0 auto;width:44px;height:44px;border:0;background:transparent;cursor:pointer;position:relative}
.ptask-chk::before{content:"";position:absolute;left:11px;top:11px;width:20px;height:20px;border-radius:50%;border:2px solid #7C93C9;background:#fff}
.ptask.p1 .ptask-chk::before{border-color:#FF5C1F}
.ptask.done .ptask-chk::before{background:#0E8A7A;border-color:#0E8A7A;box-shadow:inset 0 0 0 3px #fff}
.ptask-main{flex:1;min-width:0;display:flex;flex-direction:column;align-items:flex-start;gap:3px;border:0;background:transparent;text-align:left;font:inherit;cursor:pointer;padding:6px 4px;min-height:44px}
.ptask-t{font-size:15px;font-weight:600;color:#16244A}
.ptask.done .ptask-t{color:#8A97B8;text-decoration:line-through}
.ptask-m{display:flex;flex-wrap:wrap;gap:6px;font-size:12px;color:#5B6B90}
.ptask-m em{font-style:normal}
.ptask-m em.over{color:#E2553A;font-weight:600}
.ptask-m em.pri{color:#8A97B8}
.ptask.p1 .ptask-m em.pri{color:#FF5C1F;font-weight:600}
.memo-h.over{color:#E2553A}
.ptask-done summary{cursor:pointer;margin:16px 2px 8px;font-weight:600;color:#5B6B90;min-height:44px;display:flex;align-items:center}
/* 할 일 편집 창 */
.plan-panel{height:auto;max-height:min(88vh,860px);overflow-y:auto}
.memo-kind{font-weight:700;color:#1E50E6;padding:0 10px}
.plan-field{display:flex;flex-direction:column;gap:6px}
.plan-field>label{font-size:13px;color:#5B6B90;font-weight:600}
.plan-chips{display:flex;flex-wrap:wrap;gap:6px;align-items:center}
.plan-chips button,.plan-chips input{min-height:40px;padding:0 14px;border-radius:999px;border:1px solid #D9E3F4;background:#fff;font:inherit;font-size:14px;color:#16244A;cursor:pointer}
.plan-chips button.on{background:#1E50E6;border-color:#1E50E6;color:#fff}
.plan-chips button.hi.on{background:#FF5C1F;border-color:#FF5C1F}
.plan-chips button.lo.on{background:#5B6B90;border-color:#5B6B90}
.plan-links{display:flex;flex-wrap:wrap;gap:6px}
.plan-linkq{min-height:42px;padding:0 14px;border-radius:12px;border:1px solid #D9E3F4;background:#fff;font:inherit;font-size:14px}
.plan-linkres{display:flex;flex-direction:column;gap:4px}
.plan-linkres button{text-align:left;min-height:40px;padding:0 12px;border-radius:10px;border:1px dashed #BFD2FB;background:#fff;font:inherit;font-size:13.5px;cursor:pointer;color:#16244A}
.plan-hint{margin:0;font-size:12.5px;color:#E2553A}
.plan-actions{display:flex;justify-content:flex-end;padding-top:6px}
.plan-actions .btn{min-height:46px;min-width:110px}
@media (max-width:699px){.plan-panel{max-height:none}}
/* 일기 */
.diary-row{display:flex;flex-wrap:wrap;gap:8px;align-items:center}
.diary-date{min-height:40px;padding:0 10px;border-radius:12px;border:1px solid #D9E3F4;background:#fff;font:inherit;font-size:14px}
.diary-pick{display:flex;gap:3px;padding:3px;border-radius:14px;background:#E6ECF8}
.diary-pick button{width:40px;height:38px;border:0;border-radius:11px;background:transparent;font-size:19px;cursor:pointer;opacity:.55}
.diary-pick button.on{background:#fff;opacity:1;box-shadow:0 2px 8px rgba(30,80,230,.14)}
.pdiary-sum{flex:1;font-weight:600;color:#16244A}
.pdiary-list{display:flex;flex-direction:column;gap:8px;margin-bottom:8px}
.pdiary{display:flex;align-items:center;gap:12px;text-align:left;min-height:64px;padding:12px 14px;border-radius:16px;border:1px solid rgba(255,255,255,.9);background:rgba(255,255,255,.66);box-shadow:0 4px 14px rgba(30,80,230,.06);font:inherit;cursor:pointer}
.pdiary-mw{flex:0 0 auto;font-size:22px;letter-spacing:2px}
.pdiary-b{flex:1;min-width:0;display:flex;flex-direction:column;gap:2px}
.pdiary-b b{font-size:15px;color:#16244A}
.pdiary-b span{font-size:13px;color:#5B6B90;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.pdiary-t{flex:0 0 auto;font-size:12px;color:#8A97B8}
/* 데일리 노트 */
.pday-top{display:flex;align-items:center;gap:10px;margin:0 0 14px}
.pday-top>div{flex:1}
.pday-top h2{margin:0;font-size:22px;color:#1E50E6}
.pday-top h3{margin:2px 0 0;font-size:13px;color:#5B6B90;font-weight:400}
.pday-sec{margin-bottom:14px}
.pday-h{display:flex;align-items:center;justify-content:space-between;gap:8px;margin:6px 2px 8px}
.pday-h h4{margin:0;font-size:15px;color:#16244A}
.pday-h h4 span{font-size:12px;color:#5B6B90;background:rgba(255,255,255,.7);border-radius:999px;padding:1px 8px;margin-left:4px}
.pday-h .btn{min-height:40px}
.pday-none{margin:0 4px 6px;font-size:13.5px;color:#8A97B8}
.pday-today{margin-bottom:10px}
/* 알림 */
.plan-toast{position:fixed;left:50%;bottom:calc(110px + env(safe-area-inset-bottom));transform:translate(-50%,20px);opacity:0;z-index:80;background:#16244A;color:#fff;border-radius:999px;padding:9px 16px;font-size:14px;box-shadow:0 10px 24px rgba(22,36,74,.25);transition:.25s;pointer-events:none;max-width:88vw;text-align:center}
.plan-toast.show{opacity:1;transform:translate(-50%,0)}
''',
 'memo.js': r'''/* memo-20261218: Memories › Memo · Brainstorm (B단계)
   - 간단 서식 편집기(굵게·목록·체크리스트·사진·폰트)
   - 작성한 글을 선택해 '카드 블록'으로 만들기 (이동·색·아이콘·폰트·브레인스토밍으로 보내기·해제·삭제)
   - #단어 → 키워드 자동 인식, 키워드 추천
   - Brainstorm: 주제별 카드 묶음 */
(()=>{
 if(window.SCRAP_GUEST_MODE)return;
 const R=()=>window.archiveRecords;
 const esc=s=>String(s??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
 const uidM=()=>crypto.randomUUID?.()||Date.now()+'-'+Math.random().toString(36).slice(2);
 const COLORS=[['blue','#E3ECFF'],['sky','#E0F2FE'],['mint','#DDF3EF'],['yellow','#FFF6D6'],['peach','#FFE9DF'],['lilac','#EEE7FF'],['gray','#EEF1F6']];
 const MOODS=[['😢','아주 나쁨'],['😕','나쁨'],['😐','보통'],['🙂','좋음'],['😄','아주 좋음']];
 const WEATHER=[['sun','☀️','맑음'],['partly','⛅','구름 조금'],['cloud','☁️','흐림'],['rain','🌧️','비'],['snow','❄️','눈']];
 const todayStr=(d=new Date())=>`${d.getFullYear()}-${String(d.getMonth()+1).padStart(2,'0')}-${String(d.getDate()).padStart(2,'0')}`;
 const ICONS=['💡','📌','⭐','✅','❗','📝','🎯','📚','💬','🔖','🌱','🧩'];
 /* ── 폰트 목록 (사이트에 등록된 글꼴) ── */
 let FONTS=[{id:'',name:'기본 글꼴',family:''}];const loaded=new Set();
 fetch('./guest-fonts.json',{cache:'no-cache'}).then(r=>r.ok?r.json():null).then(d=>{if(!d?.fonts)return;
  FONTS=[{id:'',name:'기본 글꼴',family:''},...d.fonts.filter(f=>f.path||f.files).map(f=>({id:f.id,name:f.name,family:f.family,files:f.files||[{path:f.path,weight:400}]}))]}).catch(()=>{});
 const fontFamily=id=>{const f=FONTS.find(x=>x.id===id);if(!f||!f.family)return '';
  if(!loaded.has(f.id)&&window.FontFace){loaded.add(f.id);(f.files||[]).forEach(x=>{try{const ff=new FontFace(f.family,`url(${encodeURI(x.path)})`,{weight:String(x.weight||400)});ff.load().then(l=>document.fonts.add(l)).catch(()=>{})}catch{}})}
  return `"${f.family}",inherit`};
 const fontOptions=sel=>FONTS.map(f=>`<option value="${esc(f.id)}" ${f.id===sel?'selected':''}>${esc(f.name)}</option>`).join('');
 /* ── 저장된 글을 안전하게 다시 표시 (허용한 태그·속성만) ── */
 const OK_TAGS=new Set(['DIV','P','BR','B','STRONG','I','EM','U','S','UL','OL','LI','IMG','SPAN','H3']);
 function clean(html){const doc=new DOMParser().parseFromString(`<div>${html||''}</div>`,'text/html');const root=doc.body.firstChild;
  const walk=n=>{[...n.childNodes].forEach(c=>{if(c.nodeType===3)return;if(c.nodeType!==1||!OK_TAGS.has(c.tagName)){if(c.nodeType===1&&!['SCRIPT','STYLE','IFRAME','OBJECT'].includes(c.tagName)){walk(c);c.replaceWith(...c.childNodes)}else c.remove();return}
   [...c.attributes].forEach(a=>{const k=a.name,v=a.value;
    const keep=(k==='class'&&/^(mblk|mblk-h|mblk-c|mchk)( |$)/.test(v))||(k==='data-color'&&COLORS.some(x=>x[0]===v))||(k==='data-icon'&&v.length<=4)||(k==='data-font'&&/^[\w-]*$/.test(v))||(k==='data-done'&&/^[01]$/.test(v))||(k==='data-sent'&&/^[\w-]+$/.test(v))||(k==='contenteditable'&&v==='false')||(k==='src'&&c.tagName==='IMG'&&/^data:image\/(png|jpeg|webp|gif);base64,/.test(v))||(k==='alt'&&c.tagName==='IMG');
    if(!keep)c.removeAttribute(k)});walk(c)})};
  walk(root);return root.innerHTML}
 const textOf=html=>{const d=document.createElement('div');d.innerHTML=html||'';d.querySelectorAll('.mblk-h').forEach(x=>x.remove());d.querySelectorAll('br').forEach(x=>x.replaceWith('\n'));d.querySelectorAll('div,p,li,h3').forEach(x=>x.append('\n'));return (d.textContent||'').replace(/[ \t]+\n/g,'\n').replace(/\n{3,}/g,'\n\n').trim()};
 /* ── 키워드: #단어 인식 · 추천 ── */
 const hashTags=text=>[...new Set((String(text).match(/(^|[\s(])#([가-힣A-Za-z0-9_]{1,30})/g)||[]).map(x=>x.replace(/^[\s(]*#/,'')))];
 const PARTICLE=/(은|는|이|가|을|를|에|의|도|로|으로|와|과|에서|에게|까지|부터|처럼|보다|하고|이다|입니다|합니다|해요|했다)$/;
 const suggest=(text,have)=>{
  const words=String(text).replace(/https?:\/\/\S+/g,' ').replace(/#[^\s]+/g,' ').match(/[가-힣A-Za-z0-9]{2,}/g)||[];
  const stop=new Set(['그리고','하지만','그래서','있는','없는','대한','관련','정보','내용','정리','위한','오늘','이번','정도','같은','this','that','with','from','the','and']);
  const cnt={};words.forEach(w=>{let k=w.length>2?w.replace(PARTICLE,''):w;k=k.toLowerCase();if(k.length<2||stop.has(k)||have.includes(k))return;cnt[k]=(cnt[k]||0)+1});
  return Object.entries(cnt).sort((a,b)=>b[1]-a[1]||b[0].length-a[0].length).slice(0,5).map(x=>x[0])};
 /* ── 목록 화면 ── */
 const fmt=s=>{const d=new Date(s);if(isNaN(d))return '';const t=new Date();return d.toDateString()===t.toDateString()?d.toLocaleTimeString('ko-KR',{hour:'2-digit',minute:'2-digit'}):`${d.getMonth()+1}. ${d.getDate()}.`};
 const snippet=r=>esc(String(r.text||'').replace(/\s+/g,' ').slice(0,90));
 const card=r=>`<button type="button" class="memo-card" data-memo-open="${esc(r.id)}" data-color="${esc(r.color||'')}">
   <span class="memo-card-t">${r.pinned?'<i class="memo-pin" aria-label="고정">📌</i>':''}${r.icon?`<i>${esc(r.icon)}</i>`:''}${esc(r.title||'제목 없음')}</span>
   ${r.text?`<span class="memo-card-s">${snippet(r)}</span>`:''}
   <span class="memo-card-m">${(r.tags||[]).slice(0,4).map(t=>`<em>#${esc(t)}</em>`).join('')}<b>${r.type==='idea'&&r.sourceId?'메모에서 · ':''}${fmt(r.updatedAt)}</b></span></button>`;
 let memoQ='',ideaTopic='';
 async function viewMemo(v){const list=(await R().all('memo')).sort((a,b)=>String(b.updatedAt).localeCompare(String(a.updatedAt)));
  const q=memoQ.trim().toLowerCase();const shown=q?list.filter(r=>[r.title,r.text,(r.tags||[]).join(' ')].join(' ').toLowerCase().includes(q)):list;
  const pin=shown.filter(r=>r.pinned),rest=shown.filter(r=>!r.pinned);
  v.insertAdjacentHTML('beforeend',`<div class="memo-tools"><input id="memoSearch" type="search" placeholder="메모 검색 · 제목 · 내용 · #키워드" value="${esc(memoQ)}" autocomplete="off"><button type="button" class="btn primary" data-memo-new="memo">＋ 새 메모</button></div>
  <div id="memoListBody">${!list.length?emptyBox('memo'):!shown.length?'<p class="memo-none">찾는 메모가 없습니다.</p>':`${pin.length?`<h4 class="memo-h">📌 고정</h4><div class="memo-grid">${pin.map(card).join('')}</div>`:''}${rest.length?`<h4 class="memo-h">${pin.length?'최근':'전체 메모'} <span>${rest.length}</span></h4><div class="memo-grid">${rest.map(card).join('')}</div>`:''}`}</div>`);
  const s=document.getElementById('memoSearch');s.addEventListener('input',()=>{memoQ=s.value;clearTimeout(s._t);s._t=setTimeout(()=>window.archiveShow?.('records','memo'),250)});if(memoQ){s.focus();s.setSelectionRange(s.value.length,s.value.length)}}
 async function viewIdea(v){const list=(await R().all('idea')).sort((a,b)=>String(b.updatedAt).localeCompare(String(a.updatedAt)));
  const topics=[...new Set(list.map(r=>r.topic||'미분류'))].sort((a,b)=>a==='미분류'?1:b==='미분류'?-1:a.localeCompare(b,'ko'));
  if(ideaTopic&&!topics.includes(ideaTopic))ideaTopic='';
  const groups=(ideaTopic?[ideaTopic]:topics).map(t=>[t,list.filter(r=>(r.topic||'미분류')===t)]);
  v.insertAdjacentHTML('beforeend',`<div class="memo-tools"><div class="idea-topics">${['',...topics].map(t=>`<button type="button" data-idea-topic="${esc(t)}" class="${t===ideaTopic?'on':''}">${t?esc(t):'전체'}${t?` <span>${list.filter(r=>(r.topic||'미분류')===t).length}</span>`:''}</button>`).join('')}</div><button type="button" class="btn primary" data-memo-new="idea">＋ 아이디어</button></div>
  ${!list.length?emptyBox('idea'):groups.map(([t,rs])=>`<section class="idea-group"><h4 class="memo-h">${esc(t)} <span>${rs.length}</span></h4><div class="memo-grid">${rs.map(card).join('')}</div></section>`).join('')}`)}
 const emptyBox=k=>`<div class="panel area-empty"><b>${k==='memo'?'아직 메모가 없습니다':'아직 아이디어가 없습니다'}</b><p>${k==='memo'?'＋ 버튼으로 바로 적어 보세요. 글 일부를 선택해 카드 블록으로 만들 수도 있습니다.':'메모 속 카드 블록을 보내거나 ＋ 아이디어로 직접 추가하세요. 주제별로 모아 보여 줍니다.'}</p></div>`;
 document.addEventListener('click',e=>{const t=e.target.closest('[data-idea-topic]');if(t){ideaTopic=t.dataset.ideaTopic;window.archiveShow?.('records','idea')}});
 /* ── 편집기 ── */
 let cur=null,sheet=null,saveT=null,dirty=false,manualTags=[];
 let preset={};
 function open(rec,kind,pre){if(kind)openType=kind;preset=pre||{};cur=rec?JSON.parse(JSON.stringify(rec)):null;manualTags=[...(cur?.manualTags||[])];dirty=false;
  const type=cur?.type||openType;const dv=cur||preset;
  sheet?.remove();sheet=document.createElement('div');sheet.className='memo-sheet';sheet.setAttribute('role','dialog');sheet.setAttribute('aria-modal','true');
  sheet.innerHTML=`<div class="memo-panel">
   <div class="memo-top"><button type="button" class="memo-x" data-m="close" aria-label="닫기">✕</button>
    ${type==='diary'?'<span class="memo-kind" data-kind="diary">일기</span>':`<div class="memo-type" role="tablist"><button type="button" data-m="type" data-v="memo" class="${type==='memo'?'on':''}">메모</button><button type="button" data-m="type" data-v="idea" class="${type==='idea'?'on':''}">아이디어</button></div>`}
    <span class="memo-state" aria-live="polite">${cur?'저장됨':'새 기록'}</span>
    <button type="button" class="memo-ic ${cur?.pinned?'on':''}" data-m="pin" aria-label="고정">📌</button>
    <button type="button" class="memo-ic" data-m="color" aria-label="색">🎨</button>
    <button type="button" class="memo-ic danger" data-m="del" aria-label="삭제">🗑</button></div>
   <div class="memo-pop memo-colors" hidden>${COLORS.map(([k,c])=>`<button type="button" data-m="setcolor" data-v="${k}" style="background:${c}" aria-label="${k}"></button>`).join('')}<button type="button" data-m="setcolor" data-v="" aria-label="색 없음">∅</button></div>
   <input class="memo-title" placeholder="제목" maxlength="120" value="${esc(cur?.title||'')}">
   ${type==='diary'?`<div class="diary-row"><input type="date" class="diary-date" value="${esc(dv.date||todayStr())}" aria-label="일기 날짜"><div class="diary-pick" data-pick="mood" role="radiogroup" aria-label="기분">${MOODS.map((m,i)=>`<button type="button" data-m="mood" data-v="${i+1}" class="${Number(dv.mood)===i+1?'on':''}" aria-label="${m[1]}">${m[0]}</button>`).join('')}</div><div class="diary-pick" data-pick="weather" role="radiogroup" aria-label="날씨">${WEATHER.map(([k,e,n])=>`<button type="button" data-m="weather" data-v="${k}" class="${dv.weather===k?'on':''}" aria-label="${n}">${e}</button>`).join('')}</div></div>`:''}
   <div class="memo-topic-row" ${type==='idea'?'':'hidden'}><label>주제</label><input class="memo-topic" list="memoTopicList" placeholder="예: 사이트 개편, 여행" value="${esc(cur?.topic||'')}"><datalist id="memoTopicList"></datalist></div>
   <div class="memo-tb" role="toolbar" aria-label="서식">
    <button type="button" data-m="bold" title="굵게"><b>B</b></button>
    <button type="button" data-m="ul" title="목록">•≡</button>
    <button type="button" data-m="chk" title="체크리스트">☑</button>
    <button type="button" data-m="img" title="사진">🖼</button>
    <label class="memo-font" title="메모 전체 글꼴">Aa<select data-m="font">${fontOptions(cur?.font||'')}</select></label>
    <button type="button" class="memo-blockify" data-m="blockify" title="선택한 글을 카드 블록으로">▣ 블록으로</button>
    <input type="file" accept="image/*" class="memo-file" hidden></div>
   <div class="memo-body" contenteditable="true" spellcheck="false" data-placeholder="여기에 자유롭게 적어 보세요. 글을 선택한 뒤 「▣ 블록으로」를 누르면 카드 블록이 됩니다. #키워드 를 쓰면 자동으로 키워드가 됩니다.">${clean(cur?.html||'')}</div>
   <div class="memo-kw"><div class="memo-tags"></div><button type="button" class="memo-suggest" data-m="suggest"># 키워드 추천</button><div class="memo-sugs"></div></div>
   <div class="memo-btb" hidden>
    <button type="button" data-b="up" title="위로">↑</button><button type="button" data-b="down" title="아래로">↓</button>
    <button type="button" data-b="color" title="색">🎨</button><button type="button" data-b="icon" title="아이콘">😀</button>
    <label class="memo-font" title="블록 글꼴">Aa<select data-b="font">${fontOptions('')}</select></label>
    <button type="button" data-b="send" title="브레인스토밍 카드로 보내기">💡 보내기</button>
    <button type="button" data-b="unwrap" title="블록 해제">해제</button><button type="button" data-b="del" class="danger" title="블록 삭제">삭제</button>
    <div class="memo-pop memo-bcolors" hidden>${COLORS.map(([k,c])=>`<button type="button" data-b="setcolor" data-v="${k}" style="background:${c}"></button>`).join('')}</div>
    <div class="memo-pop memo-bicons" hidden>${ICONS.map(i=>`<button type="button" data-b="seticon" data-v="${i}">${i}</button>`).join('')}<button type="button" data-b="seticon" data-v="">없음</button></div></div>
  </div>`;
  document.body.append(sheet);document.body.classList.add('memo-open');
  const body=q('.memo-body');applyFont();body.querySelectorAll('.mblk').forEach(decorate);refreshTags();
  R().all('idea').then(l=>{q('#memoTopicList').innerHTML=[...new Set(l.map(r=>r.topic).filter(Boolean))].map(t=>`<option value="${esc(t)}">`).join('')});
  if(!cur)setTimeout(()=>q('.memo-title').focus(),50);
  wire()}
 let openType='memo';
 const q=s=>sheet.querySelector(s);
 const curType=()=>q('.memo-kind')?.dataset.kind||q('.memo-type .on')?.dataset.v||'memo';
 function applyFont(){const id=q('[data-m="font"]').value;q('.memo-body').style.fontFamily=fontFamily(id)}
 function decorate(b){if(!b.querySelector(':scope>.mblk-h')){const h=document.createElement('div');h.className='mblk-h';h.contentEditable='false';b.prepend(h)}
  if(!b.querySelector(':scope>.mblk-c')){const c=document.createElement('div');c.className='mblk-c';[...b.childNodes].filter(n=>!(n.classList&&n.classList.contains('mblk-h'))).forEach(n=>c.append(n));b.append(c)}
  const h=b.querySelector(':scope>.mblk-h');h.textContent=b.dataset.icon||'';h.hidden=!b.dataset.icon;
  b.querySelector(':scope>.mblk-c').style.fontFamily=b.dataset.font?fontFamily(b.dataset.font):'';
  b.classList.toggle('sent',!!b.dataset.sent)}
 function topBlocks(range){const body=q('.memo-body');
  const hit=[...body.childNodes].filter(n=>range.intersectsNode(n)&&!(n.nodeType===1&&n.classList.contains('mblk'))&&(n.nodeType===1||n.textContent.trim()));
  // 줄 바꿈 없이 바로 적힌 글은 한 줄 단위(div)로 감싼 뒤 블록에 넣음
  return hit.map(n=>{if(n.nodeType===1)return n;const d=document.createElement('div');n.replaceWith(d);d.append(n);return d})}
 function blockify(){const sel=getSelection();if(!sel.rangeCount||sel.isCollapsed){flash('블록으로 만들 글을 먼저 선택해 주세요.');return}
  const range=sel.getRangeAt(0);if(!q('.memo-body').contains(range.commonAncestorContainer)){flash('본문의 글을 선택해 주세요.');return}
  if(range.commonAncestorContainer.closest?.('.mblk')||range.commonAncestorContainer.parentElement?.closest('.mblk')){flash('이미 블록 안에 있는 글입니다.');return}
  const els=topBlocks(range);if(!els.length){flash('선택한 줄을 찾지 못했습니다.');return}
  const b=document.createElement('div');b.className='mblk';b.dataset.color='blue';b.dataset.icon='💡';
  els[0].before(b);const c=document.createElement('div');c.className='mblk-c';els.forEach(el=>c.append(el));b.append(c);decorate(b);
  const r=document.createRange();r.selectNodeContents(c);r.collapse(false);sel.removeAllRanges();sel.addRange(r);focusBlock(b);changed()}
 let activeB=null;
 function focusBlock(b){activeB=b;q('.memo-body').querySelectorAll('.mblk.on').forEach(x=>x.classList.remove('on'));const bar=q('.memo-btb');
  if(!b){bar.hidden=true;return}b.classList.add('on');bar.hidden=false;bar.querySelector('[data-b="font"]').value=b.dataset.font||'';bar.querySelectorAll('.memo-pop').forEach(p=>p.hidden=true)}
 async function sendIdea(b){const c=b.querySelector('.mblk-c');const html=clean(c.innerHTML),text=textOf(html);if(!text&&!c.querySelector('img')){flash('블록이 비어 있습니다.');return}
  await ensureSaved();
  const title=text.split('\n')[0].slice(0,60)||'메모에서 가져온 아이디어';
  const tags=[...new Set([...hashTags(text),...suggest(text,[]).slice(0,3)])].slice(0,6);
  const idea={id:b.dataset.sent||uidM(),type:'idea',title,html,text,tags,topic:q('.memo-title').value.trim()||'미분류',color:b.dataset.color||'',icon:b.dataset.icon||'',font:b.dataset.font||'',sourceId:cur.id};
  await R().put(idea);b.dataset.sent=idea.id;decorate(b);changed();flash('Brainstorm에 카드로 보냈습니다. (주제: '+idea.topic+')')}
 function flash(t){const s=q('.memo-state');s.textContent=t;s.classList.add('note');clearTimeout(s._t);s._t=setTimeout(()=>{s.classList.remove('note');s.textContent=dirty?'저장 중…':'저장됨'},2600)}
 function refreshTags(){const text=textOf(q('.memo-body').innerHTML);const hs=hashTags(text);const all=[...new Set([...hs,...manualTags])];
  q('.memo-tags').innerHTML=all.map(t=>`<span class="memo-tag ${hs.includes(t)?'hash':''}">#${esc(t)}${hs.includes(t)?'':`<button type="button" data-m="untag" data-v="${esc(t)}" aria-label="키워드 삭제">×</button>`}</span>`).join('')||'<span class="memo-tag-hint">#단어 를 쓰면 키워드가 됩니다</span>';return all}
 function changed(){dirty=true;q('.memo-state').textContent='저장 중…';refreshTags();clearTimeout(saveT);saveT=setTimeout(save,600)}
 async function save(){clearTimeout(saveT);if(!sheet)return;const body=q('.memo-body');const html=clean(body.innerHTML),text=textOf(html),title=q('.memo-title').value.trim();
  if(!cur&&!title&&!text&&!body.querySelector('img')){dirty=false;return}
  const tags=[...new Set([...hashTags(text),...manualTags])];
  const rec={...(cur||{id:uidM()}),type:curType(),title,html,text,tags,manualTags,font:q('[data-m="font"]').value,topic:curType()==='idea'?(q('.memo-topic').value.trim()||'미분류'):(cur?.topic||'')};
  if(rec.type==='diary'){rec.date=q('.diary-date').value||todayStr();rec.mood=Number(q('[data-m="mood"].on')?.dataset.v)||0;rec.weather=q('[data-m="weather"].on')?.dataset.v||''}
  cur=await R().put(rec);dirty=false;if(!q('.memo-state').classList.contains('note'))q('.memo-state').textContent='저장됨'}
 async function ensureSaved(){if(!cur||dirty){if(!q('.memo-title').value.trim())q('.memo-title').value=textOf(q('.memo-body').innerHTML).split('\n')[0].slice(0,40)||'새 메모';await save()}}
 async function close(){await save();sheet?.remove();sheet=null;cur=null;document.body.classList.remove('memo-open');window.archiveRefresh?.()}
 function insertImage(file){if(!file)return;if(file.size>15*1024*1024){flash('사진은 15MB 이하만 넣을 수 있습니다.');return}
  const img=new Image(),url=URL.createObjectURL(file);img.onload=()=>{const k=Math.min(1,1280/Math.max(img.width,img.height));const cv=document.createElement('canvas');cv.width=Math.round(img.width*k);cv.height=Math.round(img.height*k);cv.getContext('2d').drawImage(img,0,0,cv.width,cv.height);URL.revokeObjectURL(url);
   const data=cv.toDataURL('image/jpeg',.82);q('.memo-body').focus();document.execCommand('insertHTML',false,`<div><img src="${data}" alt="첨부 사진"></div><div><br></div>`);changed()};img.src=url}
 function wire(){const body=q('.memo-body');
  sheet.addEventListener('click',async e=>{const m=e.target.closest('[data-m]'),bb=e.target.closest('[data-b]');
   if(m){const k=m.dataset.m;
    if(k==='close')return close();
    if(k==='mood'||k==='weather'){const was=m.classList.contains('on');m.parentElement.querySelectorAll('.on').forEach(x=>x.classList.remove('on'));if(!was)m.classList.add('on');changed();return}
    if(k==='type'){q('.memo-type .on')?.classList.remove('on');m.classList.add('on');q('.memo-topic-row').hidden=m.dataset.v!=='idea';changed();return}
    if(k==='pin'){await ensureSaved();cur.pinned=!cur.pinned;m.classList.toggle('on',cur.pinned);cur=await R().put(cur);flash(cur.pinned?'목록 위에 고정했습니다.':'고정을 풀었습니다.');return}
    if(k==='color'){const p=q('.memo-colors');p.hidden=!p.hidden;return}
    if(k==='setcolor'){await ensureSaved();cur.color=m.dataset.v;cur=await R().put(cur);q('.memo-colors').hidden=true;q('.memo-panel').dataset.color=cur.color;return}
    if(k==='del'){if(!cur){sheet.remove();sheet=null;document.body.classList.remove('memo-open');return}if(!confirm('이 기록을 삭제할까요?'))return;cur.deletedAt=new Date().toISOString();await R().put(cur);sheet.remove();sheet=null;cur=null;document.body.classList.remove('memo-open');window.archiveRefresh?.();return}
    if(k==='bold'){body.focus();document.execCommand('bold');changed();return}
    if(k==='ul'){body.focus();document.execCommand('insertUnorderedList');changed();return}
    if(k==='chk'){body.focus();document.execCommand('insertUnorderedList');const n=getSelection().anchorNode;const ul=(n?.nodeType===1?n:n?.parentElement)?.closest('ul');if(ul){ul.className='mchk';ul.querySelectorAll('li').forEach(li=>li.dataset.done=li.dataset.done||'0')}changed();return}
    if(k==='img'){q('.memo-file').click();return}
    if(k==='blockify')return blockify();
    if(k==='untag'){manualTags=manualTags.filter(t=>t!==m.dataset.v);changed();return}
    if(k==='suggest'){const have=refreshTags().map(t=>t.toLowerCase());const sg=suggest(textOf(body.innerHTML)+' '+q('.memo-title').value,have);
     q('.memo-sugs').innerHTML=sg.length?sg.map(t=>`<button type="button" data-m="addtag" data-v="${esc(t)}">＋ ${esc(t)}</button>`).join(''):'<span class="memo-tag-hint">추천할 키워드가 없습니다. 글을 조금 더 적어 보세요.</span>';return}
    if(k==='addtag'){if(!manualTags.includes(m.dataset.v))manualTags.push(m.dataset.v);m.remove();changed();return}
   }
   if(bb&&activeB){const k=bb.dataset.b,b=activeB;
    if(k==='up'){const p=b.previousElementSibling;if(p){p.before(b);changed()}return}
    if(k==='down'){const n=b.nextElementSibling;if(n){n.after(b);changed()}return}
    if(k==='color'){q('.memo-bicons').hidden=true;const p=q('.memo-bcolors');p.hidden=!p.hidden;return}
    if(k==='icon'){q('.memo-bcolors').hidden=true;const p=q('.memo-bicons');p.hidden=!p.hidden;return}
    if(k==='setcolor'){b.dataset.color=bb.dataset.v;q('.memo-bcolors').hidden=true;changed();return}
    if(k==='seticon'){if(bb.dataset.v)b.dataset.icon=bb.dataset.v;else delete b.dataset.icon;decorate(b);q('.memo-bicons').hidden=true;changed();return}
    if(k==='send')return sendIdea(b);
    if(k==='unwrap'){const c=b.querySelector('.mblk-c');b.replaceWith(...c.childNodes);focusBlock(null);changed();return}
    if(k==='del'){if(!confirm('이 블록을 삭제할까요?'))return;b.remove();focusBlock(null);changed();return}
   }
   const li=e.target.closest('ul.mchk>li');if(li&&e.offsetX<26){li.dataset.done=li.dataset.done==='1'?'0':'1';changed()}
  });
  sheet.addEventListener('change',e=>{if(e.target.matches('[data-m="font"]')){applyFont();changed()}
   if(e.target.matches('[data-b="font"]')&&activeB){activeB.dataset.font=e.target.value;decorate(activeB);changed()}
   if(e.target.matches('.memo-file')){insertImage(e.target.files[0]);e.target.value=''}});
  body.addEventListener('input',changed);q('.memo-title').addEventListener('input',changed);q('.diary-date')?.addEventListener('change',changed);q('.memo-topic').addEventListener('input',changed);
  const pick=()=>{if(!sheet)return;const sel=getSelection(),n=sel.anchorNode;
   q('.memo-blockify').classList.toggle('ready',!!n&&!sel.isCollapsed&&body.contains(n));
   if(!n||!body.contains(n))return; /* 도구 막대를 누른 경우 등: 선택한 블록 유지 */
   const b=(n.nodeType===1?n:n.parentElement)?.closest?.('.mblk');focusBlock(b&&body.contains(b)?b:null)};
  document.addEventListener('selectionchange',pick);body.addEventListener('click',e=>{const b=e.target.closest('.mblk');if(b)focusBlock(b)});
  sheet.addEventListener('keydown',e=>{if(e.key==='Escape')close()})}
 /* ── 연결: 영역 화면 · ＋ 버튼 · 홈 ── */
 document.addEventListener('click',async e=>{const o=e.target.closest('[data-memo-open]');if(o){e.preventDefault();const list=await R().all();const r=list.find(x=>x.id===o.dataset.memoOpen);if(r){openType=r.type;open(r)}return}
  const n=e.target.closest('[data-memo-new]');if(n){e.preventDefault();openType=n.dataset.memoNew||'memo';open(null)}},true);
 window.archiveViews=Object.assign(window.archiveViews||{},{memo:viewMemo,idea:viewIdea});
 window.archiveMemo={MOODS,WEATHER,todayStr,open,recent:async n=>(await R().all()).filter(r=>r.type==='memo'||r.type==='idea').sort((a,b)=>String(b.updatedAt).localeCompare(String(a.updatedAt))).slice(0,n),clean,textOf,hashTags,suggest};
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
 const st={area:'home',sub:{records:'memo',work:'schedule'},q:'',day:''};let searchSeq=0;
 window.archiveArea=st;
 /* ── 주소(#/@home, #/@records/memo, #/@work/schedule, #/@scrap) ── */
 const hashOf=()=>st.area==='day'?'#/@day/'+st.day:st.area==='scrap'?(route.platform?'#/'+encodeURIComponent(route.platform)+(route.folder?'/'+encodeURIComponent(route.folder):''):'#/@scrap'):st.area==='home'?'#/':'#/@'+st.area+'/'+st.sub[st.area];
 const setHash=()=>{try{history.replaceState({navkit:1,p:route.platform,f:route.folder,navDepth:0,area:st.area},'',hashOf())}catch{}};
 (()=>{const h=location.hash||'';const dm=/^#\/@day\/(\d{4}-\d{2}-\d{2})/.exec(h);if(dm){st.area='day';st.day=dm[1];return}const m=/^#\/@(records|work|scrap)(?:\/([a-z]+))?/.exec(h);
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
 window.archiveShow=show;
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
  v.innerHTML=`<div class="area-search"><input id="areaSearch" type="search" autocomplete="off" placeholder="전체 기록 검색 · 스크랩 · 메모 · 일기 · 할 일" value="${esc(st.q)}" aria-label="전체 기록 검색"></div>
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
    <button type="button" class="panel area-card" data-area="work">${icon('work',26)}<div><strong>Work</strong><div class="muted">일정 · 프로젝트 · 목표</div></div><span class="muted">열기 →</span></button>
   </div>
   <div id="areaRecent"></div>
   <div class="section-head"><div><h2>최근 스크랩</h2><h3>마지막으로 저장한 스크랩입니다.</h3></div></div>
   <div class="area-list panel">${recent(4).map(postRow).join('')||'<p class="area-empty-t">아직 스크랩이 없습니다.</p>'}</div>`;
   if(window.archivePlan){const tb=$('areaToday');if(tb)window.archivePlan.viewToday(tb).catch(()=>{})}
   if(window.archiveMemo){window.archiveMemo.recent(4).then(rs=>{const box=$('areaRecent');if(box&&rs.length)box.innerHTML=`<div class="section-head"><div><h2>최근 기록</h2><h3>Memo · Brainstorm에서 마지막으로 고친 기록입니다.</h3></div></div><div class="area-list panel">${rs.map(recRow).join('')}</div>`;
    window.archiveRecords.all().then(all=>{const c=$('areaRecCount');if(c&&all.length)c.textContent=` · 기록 ${all.length}개`})}).catch(()=>{})}};
  draw();const inp=$('areaSearch');inp.addEventListener('input',()=>{st.q=inp.value;draw()})}
 const recRow=r=>`<button type="button" class="area-row" data-memo-open="${esc(r.id)}"><span class="area-row-t">${r.icon?esc(r.icon)+' ':''}${esc(r.title||'제목 없음')}</span><span class="area-row-m">${r.type==='idea'?'Brainstorm'+(r.topic?' · '+esc(r.topic):''):'Memo'} · ${fmt(r.updatedAt)}</span></button>`;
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
  if(st.area==='home')drawHome(v);else drawSection(v,st.area);queueMicrotask(()=>window.scrapFontApply?.())}
 /* ── 이동 막대: 하단 탭 · 레일 · 사이드바 ── */
 const tab=document.createElement('nav');tab.className='nav-tabbar area-tabbar';tab.setAttribute('aria-label','영역 이동');
 tab.innerHTML=['scrap','records','work'].map(k=>`<button type="button" data-area="${k}" data-areatab="${k}"><b>${icon(k)}</b><span>${AREAS[k].name}</span></button>`).join('');
 const side=document.createElement('nav');side.className='area-side';side.setAttribute('aria-label','영역 이동');
 side.innerHTML=`<button type="button" class="area-side-home" data-area="home" data-areatab="home">${icon('home',20)}<span>Home</span></button>`+
  ['scrap','records','work'].map(k=>`<div class="area-side-g"><button type="button" class="area-side-a" data-area="${k}" data-areatab="${k}">${icon(k,20)}<span>${AREAS[k].name}</span></button>
  <div class="area-side-sub">${AREAS[k].sub.map(([s,n])=>`<button type="button" data-area="${k}/${s}" data-areasub="${k}/${s}">${esc(n)}</button>`).join('')}</div></div>`).join('');
 function syncNav(){const cur=st.area,sub=cur==='scrap'?route.platform:st.sub[cur];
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
  if(window.archiveMemo){window.archiveMemo.open(null,sub==='idea'?'idea':'memo')}});
 const syncFab=()=>{fab.hidden=!(window.archiveMemo&&(st.area==='home'||st.area==='day'||(st.area==='records'&&(['memo','idea'].includes(st.sub.records)||(st.sub.records==='diary'&&window.archivePlan)))||(st.area==='work'&&st.sub.work==='schedule'&&window.archivePlan)))};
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
OLD = ('<link rel="stylesheet" href="./memo.css?v=memo-20261218"><script src="./memo.js?v=memo-20261218"></script>'
       '<script src="./areas.js?v=memo-20261218"></script>')
NEW = (f'<link rel="stylesheet" href="./memo.css?v=memo-20261218"><script src="./memo.js?v={MARK}"></script>'
       f'<link rel="stylesheet" href="./plan.css?v={MARK}"><script src="./plan.js?v={MARK}"></script>'
       f'<script src="./areas.js?v={MARK}"></script>')
if NEW not in s:
    assert s.count(OLD) == 1, 'index.html에서 memo.js · areas.js 연결 위치를 찾지 못했습니다. 중단합니다.'
    s = s.replace(OLD, NEW)
if s != s0:
    shutil.copy(idx, f'index.html.before-plan-{stamp}.bak')
    idx.write_text(s, encoding='utf-8'); changed.append('index.html')

assert hashlib.md5(guest.read_bytes()).hexdigest() == g_md5, '게스트 화면 파일이 바뀌었습니다. 중단합니다.'
print('변경된 파일:', ', '.join(changed) if changed else '없음 (이미 적용됨)')
print('게스트 화면(guest-app.html): 변경 없음')
