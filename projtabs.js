/* projtabs-20261231: 프로젝트 페이지의 탭 — 개요 · 할 일(단계) · 문서 · 작업 기록 · 자료
   - 단계: 프로젝트 기록의 stages [{id,name}], 할 일에는 stage(단계 id)만 저장 — 단계를 지워도 할 일은 남음
   - 문서: 작업일(workDate) 순서, 종류(tplName) 고르기, 이 프로젝트 안에서 제목 · 본문 검색
   - 작업 기록: 따로 적지 않고 할 일 · 문서 · 자료의 날짜에서 모음. 상태 변경만 프로젝트 기록의 stlog에 남김
   - 자료: 링크 res [{id,url,name,memo,icon,at}] · 연결한 메모/스크랩(links)
   - 창은 .pj-sheet 사용(링크를 복사하러 다른 앱에 다녀와도 비밀번호를 묻지 않음)
   - 검색 중에는 목록만 다시 그림(입력칸을 새로 만들면 한글 · 핀인 조합이 끊김) */
(()=>{
 if(window.SCRAP_GUEST_MODE||window.archiveProjTabs)return;
 const R=()=>window.archiveRecords,P=()=>window.archivePlan,D=()=>window.archiveProjDoc;
 const esc=s=>String(s??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
 const uid=()=>crypto.randomUUID?.()||Date.now()+'-'+Math.random().toString(36).slice(2);
 const ds=(d=new Date())=>`${d.getFullYear()}-${String(d.getMonth()+1).padStart(2,'0')}-${String(d.getDate()).padStart(2,'0')}`;
 const parse=s=>{const [y,m,d]=String(s||'').split('-').map(Number);return new Date(y,(m||1)-1,d||1)};
 const WD='일월화수목금토',md=s=>{const d=parse(s);return `${d.getMonth()+1}. ${d.getDate()}.`},wd=s=>WD[parse(s).getDay()];
 const dayOf=iso=>{const d=new Date(iso||'');return isNaN(d)?'':ds(d)};
 const hm=iso=>{const d=new Date(iso);return `${String(d.getHours()).padStart(2,'0')}:${String(d.getMinutes()).padStart(2,'0')}`};
 const norm=s=>String(s||'').replace(/[\u200b\ufeff]/g,'').replace(/\s+/g,' ').trim();
 function toast(t){let el=document.getElementById('planToast');if(!el){el=document.createElement('div');el.id='planToast';el.className='plan-toast';el.setAttribute('aria-live','polite');document.body.append(el)}
  el.textContent=t;el.classList.add('show');clearTimeout(el._t);el._t=setTimeout(()=>el.classList.remove('show'),2600)}
 const refresh=()=>window.archiveRefresh?.();
 const TABS=[['home','개요'],['task','할 일'],['doc','문서'],['log','작업 기록'],['res','자료']];
 /* 화면 상태는 프로젝트마다 이 기기에서만 기억 (새로고침하면 개요부터) */
 const states=new Map(),stateOf=id=>{if(!states.has(id))states.set(id,{tab:'home',q:'',kind:'',sort:'new',log:'',month:'',stage:'',fold:{}});return states.get(id)};
 const setTab=(id,t)=>{stateOf(id).tab=t};
 let cur=null; /* {p,tasks,docs,el,linkName} */
 /* 저장 직전에 최신 기록을 다시 읽어 그 칸만 바꿈 */
 async function edit(id,fn){const p=(await R().all('project')).find(x=>x.id===id);if(!p){toast('프로젝트를 찾지 못했습니다.');return null}if(fn(p)===false)return null;return R().put(p)}
 /* ── 문서 ── */
 const docIcon=d=>d.icon||'📄',kindOf=d=>d.tplName||'기타 문서';
 function workDay(d){if(/^\d{4}-\d{2}-\d{2}$/.test(d.workDate||''))return d.workDate;const m=/^\s*(\d{4}-\d{2}-\d{2})(?!\d)/.exec(d.title||'');if(m&&ds(parse(m[1]))===m[1])return m[1];return dayOf(d.createdAt)||ds()}
 const words=q=>norm(q).toLowerCase().split(' ').filter(Boolean);
 function hl(s,q){const w=words(q);if(!w.length)return esc(s);const re=new RegExp('('+w.map(x=>x.replace(/[.*+?^${}()|[\]\\]/g,'\\$&')).join('|')+')','gi');return String(s).split(re).map((x,i)=>i%2?`<mark>${esc(x)}</mark>`:esc(x)).join('')}
 function snip(d,q){const w=words(q);if(!w.length)return '';const t=norm(d.text),low=t.toLowerCase(),at=Math.min(...w.map(x=>{const i=low.indexOf(x);return i<0?1e9:i}));if(at===1e9)return '';const a=Math.max(0,at-18);return `<span class="pt-snip">${a?'… ':''}${hl(t.slice(a,a+80),q)}${a+80<t.length?' …':''}</span>`}
 function docRow(d,q=''){const w=workDay(d),u=dayOf(d.updatedAt),b=(d.budget?.rows||[]).reduce((a,r)=>a+(r.a||0),0);
  return `<button type="button" class="area-row pj-doc pt-doc" data-pdoc-open="${esc(d.id)}"><span class="pt-date"><b>${md(w)}</b><em>${w.slice(0,4)===ds().slice(0,4)?wd(w):w.slice(0,4)}</em></span><span class="pt-dt"><span class="area-row-t">${esc(docIcon(d))} ${hl(d.title||'제목 없는 문서',q)}</span><span class="area-row-m">${esc([kindOf(d),b?`합계 ${b.toLocaleString('ko-KR')}원`:'',u&&u!==w?`수정 ${md(u)}`:''].filter(Boolean).join(' · '))}</span>${snip(d,q)}</span></button>`}
 const byWork=(a,b)=>workDay(b).localeCompare(workDay(a))||String(b.createdAt).localeCompare(String(a.createdAt));
 const startStrip=p=>`<p class="pday-none">아직 문서가 없습니다. 템플릿을 고르면 제목과 안내 글이 채워진 문서로 시작합니다.</p><div class="dt-strip pj-start"><div>${['p-plan','p-spec','p-log'].map(id=>{const t=D()?.BASE.find(x=>x.id===id);return t?`<button type="button" data-pdoc-tpl="${id}" data-p="${esc(p.id)}">${t.emoji} ${t.name}</button>`:''}).join('')}<button type="button" class="more" data-pdoc-new="${esc(p.id)}">전체 보기</button></div></div>`;
 function docList(){const {p,docs}=cur,s=stateOf(p.id),w=words(s.q);
  const l=docs.filter(d=>(!s.kind||kindOf(d)===s.kind)&&w.every(x=>[d.title,d.text,kindOf(d)].join(' ').toLowerCase().includes(x))).sort(byWork);
  if(s.sort==='old')l.reverse();if(s.sort==='edit')l.sort((a,b)=>String(b.updatedAt).localeCompare(String(a.updatedAt)));
  return `${s.q.trim()||s.kind?`<p class="pt-count" aria-live="polite">${s.q.trim()?`'${esc(s.q.trim())}' 검색 결과`:esc(s.kind)} ${l.length}개</p>`:''}${l.length?`<div class="pt-docs">${l.map(d=>docRow(d,s.q)).join('')}</div>`:'<p class="pday-none">찾는 문서가 없습니다.</p>'}`}
 function viewDocs(){const {p,docs}=cur,s=stateOf(p.id);if(!docs.length){s.q='';s.kind='';return `<section class="pj-sec">${startStrip(p)}</section>`}
  const n=new Map();docs.forEach(d=>n.set(kindOf(d),(n.get(kindOf(d))||0)+1));if(s.kind&&!n.has(s.kind))s.kind='';
  const ord=(D()?.BASE||[]).map(t=>t.name),at=k=>{const i=ord.indexOf(k);return i<0?99:i},ks=[...n].sort((a,b)=>b[1]-a[1]||at(a[0])-at(b[0]));
  return `<section class="pj-sec"><div class="pt-bar"><input type="search" id="pjDocQ" placeholder="이 프로젝트 문서에서 검색" aria-label="이 프로젝트 문서에서 검색" value="${esc(s.q)}" autocomplete="off"><select id="pjDocSort" aria-label="문서 순서">${[['new','작업일 최신순'],['old','작업일 오래된순'],['edit','최근 수정순']].map(([k,t])=>`<option value="${k}" ${s.sort===k?'selected':''}>${t}</option>`).join('')}</select><button type="button" class="btn" data-pdoc-new="${esc(p.id)}">＋ 문서</button></div>
   <div class="plan-chips pt-chips">${[['','전체',docs.length],...ks.map(([k,c])=>[k,k,c])].map(([k,t,c])=>`<button type="button" data-pt="kind" data-v="${esc(k)}" class="${s.kind===k?'on':''}" aria-pressed="${s.kind===k}">${esc(t)} <i>${c}</i></button>`).join('')}</div><div id="pjDocList">${docList()}</div></section>`}
 /* ── 할 일 · 단계 ── */
 const stages=p=>Array.isArray(p.stages)?p.stages:[];
 const srcLabel=t=>{const d=t.srcDoc&&cur.docs.find(x=>x.id===t.srcDoc);return d?`${docIcon(d)} ${md(workDay(d))} ${d.tplName==='개발 일지'?'일지':'문서'}에서`:''};
 const stName=t=>stages(cur.p).find(x=>x.id===t.stage)?.name||'';
 const row=(t,mode)=>P().taskRow(t,{proj:mode==='home'?stName(t):srcLabel(t)});
 function viewTasks(){const {p,tasks}=cur,s=stateOf(p.id),st=stages(p);if(!st.some(x=>x.id===s.stage))s.stage='';
  const bar=`<div class="pt-bar"><input id="projQuick" class="ptask-quick" placeholder="＋ 할 일 빠르게 추가 (Enter)" aria-label="할 일 빠르게 추가" autocomplete="off">${st.length?`<select id="pjStageSel" aria-label="추가할 단계"><option value="">단계 없음</option>${st.map(x=>`<option value="${esc(x.id)}" ${s.stage===x.id?'selected':''}>${esc(x.name)}</option>`).join('')}</select>`:''}<button type="button" class="btn" data-task-new="" data-project="${esc(p.id)}">＋ 할 일</button><button type="button" class="btn" data-pt="stage-new">＋ 단계</button></div>`;
  if(!st.length)return bar+(tasks.length?`<div class="panel ptask-list">${P().sortTasks([...tasks]).map(t=>row(t)).join('')}</div>`:'<p class="pday-none">아직 할 일이 없습니다. 할 일이 많아지면 ＋ 단계로 묶을 수 있습니다.</p>');
  const none=tasks.filter(t=>!st.some(x=>x.id===t.stage)),G=[...st.map((x,i)=>({...x,no:i+1,l:tasks.filter(t=>t.stage===x.id)})),...(none.length?[{id:'',name:'단계 없음',l:none}]:[])];
  return bar+G.map(g=>{const n=g.l.filter(t=>t.done).length,done=g.l.length>0&&n===g.l.length,fold=s.fold[g.id]??done;
   return `<section class="pt-stage"><div class="pt-sh"><button type="button" data-pt="fold" data-v="${esc(g.id)}" aria-expanded="${!fold}"><i class="${done?'ok':g.id?'':'no'}">${done?'✓':g.no||'–'}</i><b>${esc(g.name)}</b><span>${g.l.length?`${n}/${g.l.length} 완료`:'할 일 없음'}</span><u aria-hidden="true">${fold?'▾':'▴'}</u></button>${g.id?`<button type="button" class="pt-ed" data-pt="stage-edit" data-v="${esc(g.id)}" aria-label="${esc(g.name)} 단계 편집">편집</button>`:''}</div>${fold||!g.l.length?'':`<div class="panel ptask-list">${P().sortTasks([...g.l]).map(t=>row(t)).join('')}</div>`}</section>`}).join('')}
 /* ── 작업 기록 ── */
 function events(){const {p,tasks,docs}=cur,E=[],add=(at,day,k,i,t,x,a='')=>{if(day)E.push({at:at||'',day,k,i,t,x,a})};
  tasks.forEach(t=>{if(t.done&&t.doneAt)add(t.doneAt,dayOf(t.doneAt),'task','✓','할 일 완료',t.title,`data-task-open="${esc(t.id)}"`)});
  const g=new Map();tasks.forEach(t=>{if(t.prevId||!t.createdAt)return;const k=[dayOf(t.createdAt),t.srcDoc||'',t.srcDoc?'':t.stage||''].join('|');g.set(k,[...(g.get(k)||[]),t])});
  g.forEach(l=>{const t=l[0],at=l.map(x=>x.createdAt).sort().pop(),d=t.srcDoc&&docs.find(x=>x.id===t.srcDoc);add(at,dayOf(at),'task','＋',l.length>1?`할 일 ${l.length}개 추가`:'할 일 추가',d?`${md(workDay(d))} ${kindOf(d)}에서 보냄`:l.length>1?(stName(t)?stName(t)+' 단계':l.map(x=>x.title).join(', ')):t.title,l.length>1?'data-pt="tab" data-v="task"':`data-task-open="${esc(t.id)}"`)});
  docs.forEach(d=>{const w=workDay(d),same=dayOf(d.createdAt)===w,o=`data-pdoc-open="${esc(d.id)}"`;add(same?d.createdAt:'',w,'doc',docIcon(d),`${kindOf(d)} 작성`,d.title,o);
   (d.edits||[]).forEach(at=>{if(dayOf(at)!==w)add(at,dayOf(at),'doc','✎','문서 수정',d.title,o)})});
  const rg=new Map();(p.res||[]).forEach(r=>{const k=dayOf(r.at);if(k)rg.set(k,[...(rg.get(k)||[]),r])});
  rg.forEach((l,k)=>add(l.map(r=>r.at).sort().pop(),k,'res','🔗','자료 추가',l.length>1?`${l[0].name} 외 ${l.length-1}개`:l[0].name,'data-pt="tab" data-v="res"'));
  const fg=new Map();(p.files||[]).forEach(f=>{const k=dayOf(f.at);if(k)fg.set(k,[...(fg.get(k)||[]),f])});
  fg.forEach((l,k)=>add(l.map(f=>f.at).sort().pop(),k,'res','📎','파일 첨부',l.length>1?`${l[0].name} 외 ${l.length-1}개`:l[0].name,'data-pt="tab" data-v="res"'));
  const S={todo:'진행 전',doing:'진행 중',hold:'보류',done:'완료'};(p.stlog||[]).forEach(x=>add(x.at,dayOf(x.at),'st','⇄','상태 변경',`${S[x.a]||''} → ${S[x.b]||''}`));
  if(p.createdAt)add(p.createdAt,dayOf(p.createdAt),'st','★','프로젝트 만듦',p.title);
  return E.sort((a,b)=>b.day.localeCompare(a.day)||String(b.at).localeCompare(String(a.at)))}
 const evRow=e=>{const tag=e.a?'button type="button"':'div';return `<${tag} class="pt-e" ${e.a}><i class="k-${e.k}${e.i==='✓'?' ok':''}">${esc(e.i)}</i><span><b>${esc(e.t)}</b>${esc(e.x||'제목 없음')}</span>${e.at?`<time>${hm(e.at)}</time>`:''}</${e.a?'button':'div'}>`};
 const days=l=>[...new Set(l.map(e=>e.day))].map(d=>`<div class="pt-day"><div class="pt-dayh"><b>${md(d)}</b><span>${wd(d)}요일</span></div><div class="panel pt-ev">${l.filter(e=>e.day===d).map(evRow).join('')}</div></div>`).join('');
 function viewLog(){const s=stateOf(cur.p.id),all=events(),now=ds().slice(0,7);if(!all.length)return '<p class="pday-none">아직 작업 기록이 없습니다. 할 일을 끝내거나 문서를 쓰면 여기에 자동으로 모입니다.</p>';
  const last=all[0].day.slice(0,7),first=all[all.length-1].day.slice(0,7),max=last>now?last:now;if(!s.month||s.month>max||s.month<first)s.month=all.some(e=>e.day.startsWith(now))?now:last;
  const l=all.filter(e=>e.day.startsWith(s.month)),c=k=>l.filter(e=>e.k===k).length,m=Number(s.month.slice(5)),v=s.log?l.filter(e=>e.k===s.log):l;
  return `<div class="pt-mon"><button type="button" data-pt="mon" data-v="-1" ${s.month<=first?'disabled':''} aria-label="이전 달">‹</button><b>${s.month.slice(0,4)}년 ${m}월</b><button type="button" data-pt="mon" data-v="1" ${s.month>=max?'disabled':''} aria-label="다음 달">›</button></div>
   <div class="pt-sum"><div class="panel"><b>${new Set(l.map(e=>e.day)).size}일</b><span>${m}월 작업한 날</span></div><div class="panel"><b>${l.filter(e=>e.i==='✓').length}개</b><span>완료한 할 일</span></div><div class="panel"><b>${l.filter(e=>e.k==='doc'&&e.i!=='✎').length}개</b><span>작성한 문서</span></div></div>
   <div class="plan-chips pt-chips">${[['','전체',l.length],['task','할 일',c('task')],['doc','문서',c('doc')],['res','자료',c('res')],['st','상태',c('st')]].map(([k,t,n])=>`<button type="button" data-pt="logk" data-v="${k}" class="${s.log===k?'on':''}" aria-pressed="${s.log===k}">${t} <i>${n}</i></button>`).join('')}</div>${v.length?days(v):'<p class="pday-none">이 달에는 기록이 없습니다.</p>'}`}
 /* ── 자료 ── */
 const okUrl=s=>{s=norm(s);if(!s)return '';if(!/^[a-z][a-z\d+.-]*:/i.test(s)||/^[\w.-]+:\d/.test(s))s='https://'+s;try{const u=new URL(s);return /^https?:$/.test(u.protocol)&&/\.|^localhost$/.test(u.hostname)?u.href:''}catch{return ''}};
 const showUrl=u=>{let s=String(u).replace(/^https?:\/\/(www\.)?/,'').replace(/\/$/,'');try{s=decodeURIComponent(s)}catch{}return s};
 function viewRes(){const {p,linkName}=cur,res=p.res||[],ls=p.links||[];
  return `<section class="pday-sec" data-pf-box="project" data-p="${esc(p.id)}"></section><section class="pday-sec"><div class="pday-h"><h4>링크 <span>${res.length}</span></h4><button type="button" class="btn" data-pt="res-new">＋ 링크</button></div>${res.length?`<div class="pt-links">${res.map(r=>{const u=okUrl(r.url);return `<div class="pt-link">${u?`<a href="${esc(u)}" target="_blank" rel="noopener noreferrer">`:'<a>'}<i aria-hidden="true">${esc(r.icon||'🔗')}</i><span><b>${esc(r.name)}</b><em>${esc(showUrl(r.url))}</em>${r.memo?`<small>${esc(r.memo)}</small>`:''}</span></a><button type="button" data-pt="res-edit" data-v="${esc(r.id)}" aria-label="${esc(r.name)} 편집">편집</button></div>`}).join('')}</div>`:'<p class="pday-none">저장소, 사이트, 참고 글처럼 자주 여는 주소를 모아 둘 수 있습니다.</p>'}</section>
   <section class="pday-sec"><div class="pday-h"><h4>메모 · 스크랩 <span>${ls.length}</span></h4><button type="button" class="btn" data-pt="link">＋ 연결</button></div>${ls.length?`<div class="pt-links">${ls.map((l,i)=>{const n=linkName(l),[k,...r]=n.split(' · '),gone=!r.length;return `<div class="pt-link"><button type="button" ${gone?'disabled':l.kind==='post'?`data-area-post="${esc(l.id)}"`:`data-memo-open="${esc(l.id)}"`}><i aria-hidden="true">${l.kind==='post'?'📌':'📝'}</i><span><b>${esc(gone?n:r.join(' · ')||'제목 없음')}</b><em>${gone?'원본이 없습니다':esc(k)}</em></span></button><button type="button" data-pt="unlink" data-v="${esc(l.id)}" aria-label="연결 해제">해제</button></div>`}).join('')}</div>`:'<p class="pday-none">연결한 메모나 스크랩이 없습니다.</p>'}</section>`}
 /* ── 개요 ── */
 function viewHome(){const {p,tasks,docs}=cur,today=ds(),open=P().sortTasks(tasks.filter(t=>!t.done)),now=open.filter(t=>t.date&&t.date<=today).slice(0,8);
  open.forEach(t=>{if(now.length<3&&!now.includes(t))now.push(t)});const ev=events(),sec=(t,n,b,h,c='')=>`<section class="pday-sec ${c}"><div class="pday-h"><h4>${t}${n!==''?` <span>${n}</span>`:''}</h4>${b}</div>${h}</section>`,more=k=>`<button type="button" class="btn" data-pt="tab" data-v="${k}">전체 보기</button>`;
  return sec('지금 볼 것',now.length,open.length>now.length?more('task'):'',now.length?`<div class="panel ptask-list">${now.map(t=>row(t,'home')).join('')}</div>`:`<p class="pday-none">${tasks.length?'남은 할 일이 없습니다.':'아직 할 일이 없습니다. 할 일 탭에서 추가하세요.'}</p>`)
   +sec('최근 문서',docs.length,docs.length?more('doc'):'',docs.length?`<div class="pt-docs">${[...docs].sort(byWork).slice(0,2).map(d=>docRow(d)).join('')}</div>`:startStrip(p),'pj-sec')
   +sec('최근 작업','',ev.length?more('log'):'',ev.length?days(ev.filter(e=>e.day===(ev.find(x=>x.day<=today)||ev[0]).day)):'<p class="pday-none">할 일을 끝내거나 문서를 쓰면 자동으로 모입니다.</p>')
   +sec('설명','','',p.desc?`<div class="panel wdesc">${esc(p.desc).replace(/\n/g,'<br>')}</div>`:'<p class="pday-none">설명이 없습니다. 편집에서 적을 수 있습니다.</p>')}
 /* ── 그리기 ── */
 const V={home:viewHome,task:viewTasks,doc:viewDocs,log:viewLog,res:viewRes};
 function draw(){const {p,el,tasks,docs}=cur,s=stateOf(p.id),n={task:tasks.filter(t=>!t.done).length,doc:docs.length,res:(p.res||[]).length+(p.links||[]).length+(p.files||[]).length};
  el.innerHTML=`<div class="pt-tabs" role="tablist" aria-label="프로젝트 화면">${TABS.map(([k,t])=>`<button type="button" role="tab" id="pt-${k}" data-pt="tab" data-v="${k}" class="${s.tab===k?'on':''}" aria-selected="${s.tab===k}" aria-controls="ptBody">${t}${n[k]?` <i>${n[k]}</i>`:''}</button>`).join('')}</div><div id="ptBody" role="tabpanel" aria-labelledby="pt-${s.tab}">${V[s.tab]()}</div>`;
  window.archiveFiles?.paint();
  const q=el.querySelector('#pjDocQ');q?.addEventListener('input',()=>{s.q=q.value;el.querySelector('#pjDocList').innerHTML=docList()});
  el.querySelector('#pjDocSort')?.addEventListener('change',e=>{s.sort=e.target.value;el.querySelector('#pjDocList').innerHTML=docList()});
  el.querySelector('#pjStageSel')?.addEventListener('change',e=>{s.stage=e.target.value});
  const k=el.querySelector('#projQuick');k?.addEventListener('keydown',async e=>{if(e.key!=='Enter'||e.isComposing||e.keyCode===229)return;const t=k.value.trim();if(!t)return;k.value='';
   await R().put({id:uid(),type:'task',title:t,date:'',priority:2,repeat:'',done:false,links:[],projectId:p.id,...(s.stage?{stage:s.stage}:{})});delete s.fold[s.stage];toast('할 일을 추가했습니다.');refresh()})}
 function mount(el,p,tasks,linkName){cur={el,p,tasks,linkName,docs:(D()?.list()||[]).filter(d=>d.projectId===p.id)};draw()}
 /* ── 작은 창 ── */
 function pop(name,html,on,after){const back=document.activeElement,w=document.createElement('div');w.className='pj-sheet pt-pop plan-sheet';w.tabIndex=-1;w.setAttribute('role','dialog');w.setAttribute('aria-modal','true');w.setAttribute('aria-label',name);
  const close=()=>{w.remove();if(!document.querySelector('.memo-sheet,.pj-sheet'))document.body.classList.remove('memo-open');if(back?.isConnected)back.focus({preventScroll:true})};
  const draw=()=>{w.innerHTML=`<div class="memo-panel plan-panel"><div class="memo-top"><button type="button" class="memo-x" data-pp="close" aria-label="닫기">✕</button><span class="memo-kind">${name}</span></div>${html()}</div>`;after?.(w)};
  w.addEventListener('click',e=>{const b=e.target.closest('[data-pp]');if(!b)return;if(b.dataset.pp==='close')return close();on(b.dataset.pp,b,{w,draw,close})});
  w.addEventListener('keydown',e=>{if(e.isComposing||e.keyCode===229)return;if(e.key==='Escape'){e.stopPropagation();close()}else if(e.key==='Enter'&&e.target.matches('input[data-f]')){e.preventDefault();w.querySelector('[data-pp="save"]')?.click()}});
  document.body.append(w);document.body.classList.add('memo-open');draw();(w.querySelector('input[data-f]')||w).focus({preventScroll:true});return {w,close,draw}}
 const val=(w,k)=>w.querySelector(`[data-f="${k}"]`)?.value||'';
 function stagePop(pid,x){const st=stages(cur.p),i=st.findIndex(y=>y.id===x?.id);
  pop(x?'단계 편집':'단계 추가',()=>`<div class="plan-field"><label for="ptF1">단계 이름</label><input id="ptF1" data-f="name" maxlength="40" value="${esc(x?.name||'')}" placeholder="예: 화면 만들기" autocomplete="off"></div>${x?`<div class="plan-field"><label>순서</label><div class="plan-chips"><button type="button" data-pp="up" ${i<=0?'disabled':''}>↑ 위로</button><button type="button" data-pp="down" ${i>=st.length-1?'disabled':''}>↓ 아래로</button><button type="button" class="pt-bad" data-pp="del">단계 삭제</button></div></div>`:'<p class="pt-tip">할 일을 큰 작업별로 묶습니다. 할 일의 편집 창에서 단계를 고를 수 있습니다.</p>'}<button type="button" class="btn primary" data-pp="save">${x?'저장':'추가'}</button>`,
   async(k,b,{w,close})=>{const name=norm(val(w,'name'));
    if(k==='save'){if(!name){toast('단계 이름을 적어 주세요.');w.querySelector('input').focus();return}
     await edit(pid,p=>{const l=stages(p);p.stages=x?l.map(y=>y.id===x.id?{...y,name}:y):[...l,{id:uid(),name}]});close();toast(x?'저장했습니다.':'단계를 추가했습니다.');refresh();return}
    if(k==='up'||k==='down'){await edit(pid,p=>{const l=[...stages(p)],a=l.findIndex(y=>y.id===x.id),c=a+(k==='up'?-1:1);if(a<0||c<0||c>=l.length)return false;[l[a],l[c]]=[l[c],l[a]];p.stages=l});close();refresh();return}
    if(k==='del'){if(!confirm(`'${x.name}' 단계를 삭제할까요?\n안에 있던 할 일은 지워지지 않고 '단계 없음'으로 옮겨집니다.`))return;
     await edit(pid,p=>{p.stages=stages(p).filter(y=>y.id!==x.id)});for(const t of (await R().all('task')).filter(t=>t.projectId===pid&&t.stage===x.id)){delete t.stage;await R().put(t)}close();toast('단계를 삭제했습니다.');refresh()}})}
 const ICONS=['🔗','💻','🌐','🔌','📖','🎨','📁'];
 function resPop(pid,r){let icon=r?.icon||'🔗',f={url:r?.url||'',name:r?.name||'',memo:r?.memo||''};
  pop(r?'링크 편집':'링크 추가',()=>`<div class="plan-field"><label for="ptF1">주소</label><input id="ptF1" data-f="url" type="url" inputmode="url" maxlength="2000" value="${esc(f.url)}" placeholder="https://" autocomplete="off" autocapitalize="off" spellcheck="false"></div><div class="plan-field"><label for="ptF2">이름 <small>(비우면 주소로 표시)</small></label><input id="ptF2" data-f="name" maxlength="60" value="${esc(f.name)}" autocomplete="off"></div><div class="plan-field"><label for="ptF3">메모 <small>(선택)</small></label><input id="ptF3" data-f="memo" maxlength="100" value="${esc(f.memo)}" autocomplete="off"></div><div class="plan-field"><label>아이콘</label><div class="plan-chips">${ICONS.map(i=>`<button type="button" data-pp="icon" data-v="${i}" class="${icon===i?'on':''}" aria-pressed="${icon===i}">${i}</button>`).join('')}</div></div><p class="pt-tip">비밀번호나 API 키는 적지 마세요.</p><div class="pt-act">${r?'<button type="button" class="btn pt-bad" data-pp="del">삭제</button>':''}<button type="button" class="btn primary" data-pp="save">${r?'저장':'추가'}</button></div>`,
   async(k,b,{w,close})=>{f={url:val(w,'url'),name:norm(val(w,'name')),memo:norm(val(w,'memo'))};
    if(k==='icon'){icon=b.dataset.v;w.querySelectorAll('[data-pp="icon"]').forEach(x=>{const o=x.dataset.v===icon;x.classList.toggle('on',o);x.setAttribute('aria-pressed',o)});return}
    if(k==='del'){if(!confirm(`'${r.name}' 링크를 삭제할까요? 되돌릴 수 없습니다.`))return;await edit(pid,p=>{p.res=(p.res||[]).filter(x=>x.id!==r.id)});close();toast('링크를 삭제했습니다.');refresh();return}
    if(k==='save'){const url=okUrl(f.url);if(!url){toast('주소를 확인해 주세요. 예: https://github.com');w.querySelector('input').focus();return}
     const n={id:r?.id||uid(),url,name:f.name||showUrl(url).split('/')[0],memo:f.memo,icon,at:r?.at||new Date().toISOString()};await edit(pid,p=>{const l=p.res||[];p.res=l.some(x=>x.id===n.id)?l.map(x=>x.id===n.id?n:x):[...l,n]});close();toast(r?'저장했습니다.':'링크를 추가했습니다.');refresh()}})}
 function linkPop(pid){pop('메모 · 스크랩 연결',()=>`<input type="search" class="plan-linkq" data-w-q="1" placeholder="연결할 메모·스크랩 검색" aria-label="연결할 메모·스크랩 검색" autocomplete="off"><div class="plan-linkres"></div>`,()=>{},w=>{window.archiveWork.linkSearch(w,()=>cur.p.links);
   w.querySelector('.plan-linkres').addEventListener('click',async e=>{const b=e.target.closest('[data-w="link"]');if(!b)return;const l={kind:b.dataset.kind,id:b.dataset.v};b.remove();await edit(pid,p=>{if((p.links||[]).some(x=>x.id===l.id))return false;p.links=[...(p.links||[]),l]});toast('연결했습니다.');refresh()})});document.querySelector('.pt-pop .plan-linkq')?.focus()}
 /* ── 일지의 체크 항목 → 할 일 (projdoc.js가 부름) ── */
 const sentSet=(d,tasks)=>new Set(tasks.filter(t=>t.projectId===d.projectId).flatMap(t=>[norm(t.title),...(t.srcDoc===d.id&&t.srcText?[t.srcText]:[])]));
 async function send(d,items,done){const p=(await R().all('project')).find(x=>x.id===d.projectId);if(!p){toast('프로젝트를 찾지 못했습니다.');return}
  const pick=new Set(items),add=n=>{const x=new Date();x.setDate(x.getDate()+n);return ds(x)};let stage='',date='',busy=false;const st=stages(p);
  pop('할 일로 보내기',()=>`<p class="pt-tip">보낼 항목을 고르세요. 문서의 내용은 그대로 남습니다.</p><div class="pt-pl">${items.map((t,i)=>`<button type="button" role="checkbox" aria-checked="${pick.has(t)}" data-pp="it" data-v="${i}"><i aria-hidden="true">${pick.has(t)?'✓':''}</i><span>${esc(t)}</span></button>`).join('')}</div>
    ${st.length?`<div class="plan-field"><label>단계</label><div class="plan-chips">${[{id:'',name:'단계 없음'},...st].map(x=>`<button type="button" data-pp="st" data-v="${esc(x.id)}" class="${stage===x.id?'on':''}">${esc(x.name)}</button>`).join('')}</div></div>`:''}
    <div class="plan-field"><label>날짜</label><div class="plan-chips">${[['','날짜 없음'],[add(0),'오늘'],[add(1),'내일']].map(([k,n])=>`<button type="button" data-pp="date" data-v="${k}" class="${date===k?'on':''}">${n}</button>`).join('')}<input type="date" data-d value="${esc(date)}" aria-label="날짜 고르기"></div></div>
    <button type="button" class="btn primary" data-pp="save" ${pick.size?'':'disabled'}>${pick.size}개 추가</button>`,
   async(k,b,{w,draw,close})=>{const y=w.querySelector('.memo-panel').scrollTop,re=()=>{draw();w.querySelector('.memo-panel').scrollTop=y};
    if(k==='it'){const t=items[+b.dataset.v];pick.has(t)?pick.delete(t):pick.add(t);re();return}if(k==='st'){stage=b.dataset.v;re();return}if(k==='date'){date=b.dataset.v;re();return}
    if(k==='save'&&!busy){busy=true;let n=0;try{for(const t of items.filter(t=>pick.has(t))){await R().put({id:uid(),type:'task',title:t.slice(0,140),date,priority:2,repeat:'',done:false,links:[],projectId:p.id,srcDoc:d.id,srcText:t,...(stage?{stage}:{})});n++}toast(`할 일 ${n}개를 추가했습니다.`)}catch(e){toast(`${n?n+'개만 추가했습니다. ':'추가하지 못했습니다. '}${e?.message||''}`)}close();done?.();refresh()}},
   w=>w.querySelector('[data-d]').addEventListener('change',e=>{date=e.target.value;w.querySelectorAll('[data-pp="date"]').forEach(x=>x.classList.toggle('on',x.dataset.v===date))}))}
 /* ── 누르기 ── */
 document.addEventListener('click',async e=>{const b=e.target.closest?.('[data-pt]');if(!b||!cur||!cur.el.contains(b))return;e.preventDefault();const p=cur.p,s=stateOf(p.id),k=b.dataset.pt,v=b.dataset.v;
  if(k==='tab'){s.tab=v;draw();window.scrapFontApply?.();const t=cur.el.querySelector('.pt-tabs');if(t.getBoundingClientRect().top<0)t.scrollIntoView({block:'start'});cur.el.querySelector('#pt-'+v)?.focus({preventScroll:true});return}
  if(k==='kind'){s.kind=v;draw();return}if(k==='logk'){s.log=v;draw();return}
  if(k==='mon'){const d=parse(s.month+'-01');d.setMonth(d.getMonth()+Number(v));s.month=ds(d).slice(0,7);draw();return}
  if(k==='fold'){s.fold[v]=b.getAttribute('aria-expanded')==='true';draw();return}
  if(k==='stage-new')return stagePop(p.id);if(k==='stage-edit'){const x=stages(p).find(y=>y.id===v);if(x)stagePop(p.id,x);return}
  if(k==='res-new')return resPop(p.id);if(k==='res-edit'){const r=(p.res||[]).find(x=>x.id===v);if(r)resPop(p.id,r);return}
  if(k==='link')return linkPop(p.id);if(k==='unlink'){await edit(p.id,x=>{x.links=(x.links||[]).filter(l=>l.id!==v)});toast('연결을 해제했습니다.');refresh()}});
 document.addEventListener('keydown',e=>{const b=e.target.closest?.('.pt-tabs [role="tab"]');if(!b||!/^Arrow(Left|Right)$/.test(e.key))return;e.preventDefault();const l=[...b.parentElement.children],n=l[(l.indexOf(b)+(e.key==='ArrowRight'?1:-1)+l.length)%l.length];n.click()});
 window.archiveProjTabs={setFiles:(id,f)=>{if(cur?.p.id===id)cur.p.files=f},mount,setTab,send,sentSet,norm,workDay,md,wd,ds};
})();
