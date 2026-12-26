/* diarytpl-20261226: 일기 템플릿 · 프로젝트 문서 템플릿(projdoc.js)이 함께 쓰는 템플릿 도구
   - 새 일기의 빈 본문 위에 바로 고르는 줄, 서식 줄의 「📋 템플릿」, 전체 목록 창
   - 기본 제공 10개 + 내 템플릿(만들기 · 복사해서 고치기 · 삭제), 새 일기에 자동으로 넣을 기본 템플릿 1개
   - 제목(h3)과 빈칸을 넣고, 빈칸의 안내 글은 화면에만 보임(저장되는 글에는 들어가지 않음)
   - 저장: 기록 종류 'setting', id 'diary-templates' {list, def, used} — 드라이브에 함께 동기화 */
(()=>{
 if(window.SCRAP_GUEST_MODE||window.archiveDiaryTpl)return;
 const R=()=>window.archiveRecords,M=()=>window.archiveMemo;
 const esc=s=>String(s??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
 const uid=()=>'dt-'+(crypto.randomUUID?.()||Date.now()+'-'+Math.random().toString(36).slice(2));
 /* k: text 글 · num 번호 목록 · check 체크리스트 / n: 줄 수 / h: 안내 글 */
 const T=(t,h,k='text',n=1)=>({t,h,k,n});
 const DIARY=[
  {id:'b-3line',emoji:'✏️',name:'세 줄 일기',desc:'바쁜 날에도 1분이면 충분합니다',items:[T('아쉬웠던 일','오늘 마음에 걸린 일 한 줄'),T('좋았던 일','오늘 가장 좋았던 일 한 줄'),T('내일 할 일','내일 꼭 하고 싶은 일 한 줄')]},
  {id:'b-am',emoji:'🌅',name:'아침 5분',desc:'하루를 시작하는 마음 정리',items:[T('지금 고마운 것','작은 것도 괜찮습니다','num',3),T('오늘을 좋은 날로 만들 일','내가 할 수 있는 일로','num',3),T('나에게 한마디','오늘의 나를 응원하는 말')]},
  {id:'b-pm',emoji:'🌙',name:'저녁 5분',desc:'잠들기 전 하루 마무리',items:[T('오늘 좋았던 일','떠오르는 순서대로','num',3),T('다시 한다면 다르게 할 것','무엇을 바꾸면 더 나았을까요?')]},
  {id:'b-day',emoji:'📖',name:'하루 돌아보기',desc:'있었던 일과 느낌을 차분히',items:[T('오늘 한 일','어디서 무엇을 했나요?'),T('기억에 남는 순간','한 장면만 자세히'),T('느낀 점','그때 어떤 기분이었나요?'),T('내일로 넘길 일','잊지 않게 적어 두기','check',2)]},
  {id:'b-thx',emoji:'🙏',name:'감사 일기',desc:'고마운 일과 그 이유까지',items:[T('고마운 일','사람, 물건, 날씨 무엇이든','num',3),T('왜 고마웠나요?','하나만 골라 이유를 적기'),T('전하고 싶은 말','고마운 사람에게 한마디')]},
  {id:'b-emo',emoji:'💭',name:'감정 정리',desc:'마음이 복잡한 날',items:[T('무슨 일이 있었나요?','있었던 일만 그대로'),T('어떤 감정이 들었나요?','감정의 이름을 붙여 보기'),T('그때 떠오른 생각','스스로에게 했던 말'),T('다르게 본다면','친구에게 이야기해 준다면'),T('지금 나에게 필요한 것','쉬기, 산책, 대화 등')]},
  {id:'b-plan',emoji:'🗓️',name:'하루 계획',desc:'중요한 일부터 정하기',items:[T('가장 중요한 일','꼭 끝낼 일','check',3),T('시간이 나면 할 일','여유가 있을 때','check',3),T('메모','약속, 준비물 등')]},
  {id:'b-kpt',emoji:'🔁',name:'KPT 회고',desc:'일 · 공부 · 프로젝트 돌아보기',items:[T('Keep · 계속할 것','잘 되고 있는 점'),T('Problem · 아쉬운 것','막히거나 불편했던 점'),T('Try · 해 볼 것','다음에 시도할 방법','check',2)]},
  {id:'b-week',emoji:'📊',name:'주간 돌아보기',desc:'한 주를 한 번에 정리',items:[T('이번 주 잘한 일','크기와 상관없이','num',3),T('힘들었던 일','무엇이 어려웠나요?'),T('배운 점','다음에도 기억할 것'),T('다음 주에 집중할 일','많아도 세 가지만','check',3)]},
  {id:'b-photo',emoji:'📷',name:'사진 한 장',desc:'사진 한 장으로 남기는 하루',items:[T('오늘의 사진','이 줄을 누르고 위의 🖼 버튼으로 사진 넣기'),T('언제, 어디서','시간과 장소'),T('이 사진을 고른 이유','사진 밖의 이야기까지')]}];
 const KIND=[['text','글'],['num','번호 목록'],['check','체크리스트']];
 const okT=t=>t&&t.id&&t.name&&Array.isArray(t.items);
 const SH='.memo-sheet,.pj-sheet';
 function toast(t){let el=document.getElementById('planToast');if(!el){el=document.createElement('div');el.id='planToast';el.className='plan-toast';el.setAttribute('aria-live','polite');document.body.append(el)}
  el.textContent=t;el.classList.add('show');clearTimeout(el._t);el._t=setTimeout(()=>el.classList.remove('show'),2600)}
 /* cfg: SID 저장 이름 · KEY · BASE 기본 양식 · label 창 제목 · doc 부르는 말 · start(t) 창이 없을 때 새로 시작 · blank 빈 문서 단추 · noDef 자동 넣기 없음 · groups 묶음 이름 · cls 창 모양 */
 function make(cfg){const {SID,BASE}=cfg,api={};
 let set={list:[],def:'',used:[]};
 async function load(){const r=(await R().all('setting')).find(x=>x.id===SID);set={...(r||{}),list:(r?.list||[]).filter(okT),def:r?.def||'',used:r?.used||[]};return set}
 async function save(o){await load();const n={...set,...(typeof o==='function'?o(set):o),id:SID,type:'setting',key:cfg.KEY,title:''};set=await R().put(n);return set}
 const all=()=>[...set.list,...BASE],find=id=>all().find(t=>t.id===id);
 const mine=id=>set.list.some(t=>t.id===id);
 const html=t=>t.items.map(i=>{const h=` data-hint="${esc(String(i.h||'').slice(0,60))}"`,n=Math.min(10,Math.max(1,i.n||1));
  return `<h3>${esc(i.t)}</h3>`+(i.k==='num'?`<ol>${`<li${h}><br></li>`.repeat(n)}</ol>`:i.k==='check'?`<ul class="mchk">${`<li data-done="0"${h}><br></li>`.repeat(n)}</ul>`:`<div${h}><br></div>`)}).join('');
 /* ── 빈칸 안내 글: 비어 있는 줄에만 보이게 · 줄을 나누면 새 줄에는 붙이지 않음 ── */
 function hints(body){body.querySelectorAll('[data-hint]').forEach(e=>{
   const p=e.previousElementSibling,empty=!e.textContent.replace(/\u200b/g,'').trim()&&!e.querySelector('img');
   if(e.tagName==='H3'||(p?.dataset.hint&&p.dataset.hint===e.dataset.hint&&body.dataset.dtOn&&!e._dt)){e.removeAttribute('data-hint');e.classList.remove('dt-e');if(!e.className)e.removeAttribute('class');return}
   e._dt=true;e.classList.toggle('dt-e',empty)})}
 const blank=body=>!body.textContent.trim()&&!body.querySelector('img,li');
 /* ── 편집 창에 붙이기 (memo.js가 일기 창을 열 때 부름) ── */
 function onOpen(ctx){const {sheet,body,isNew}=ctx;sheet._dt=ctx;ctx.kit=api;
  hints(body);body.dataset.dtOn='1';
  body.addEventListener('input',()=>{hints(body);strip(sheet)});
  load().then(()=>{if(!sheet.isConnected)return;const d=set.def&&find(set.def);
   if(isNew&&d&&blank(body)){put(sheet,d,true);return}strip(sheet)}).catch(()=>strip(sheet))}
 function strip(sheet){const c=sheet._dt;if(!c)return;let s=sheet.querySelector('.dt-strip');if(!blank(c.body)){s?.remove();return}if(s)return;
  const top=[...new Set([...set.used.map(find),...set.list,...BASE])].filter(Boolean).slice(0,6);
  s=document.createElement('div');s.className='dt-strip';s.innerHTML=`<span>템플릿으로 시작</span><div>${top.map(t=>`<button type="button" data-dt-use="${esc(t.id)}">${esc(t.emoji||'📋')} ${esc(t.name)}</button>`).join('')}<button type="button" class="more" data-m="tpl">전체 보기</button></div>`;c.body.before(s)}
 function put(sheet,t,auto){const {body,setName,changed}=sheet._dt,was=blank(body)||sheet._dt.untouched();
  if(was)body.innerHTML='';const box=document.createElement('div');box.innerHTML=M().clean(html(t));const nodes=[...box.childNodes];nodes.forEach(n=>n.querySelectorAll?.('[data-hint]').forEach(e=>{e._dt=true}));nodes.forEach(n=>{if(n.dataset?.hint)n._dt=true});body.append(...nodes);
  hints(body);setName(t,was);sheet.querySelector('.dt-strip')?.remove();
  if(!auto){changed();const first=nodes.map(n=>n.matches?.('[data-hint]')?n:n.querySelector?.('[data-hint]')).find(Boolean);if(first){body.focus();const r=document.createRange();r.setStart(first,0);r.collapse(true);const s=getSelection();s.removeAllRanges();s.addRange(r);nodes[0].scrollIntoView?.({block:'nearest'})}
   if(!was)toast('쓰던 글 아래에 템플릿을 넣었습니다.');
   save(o=>({used:[t.id,...o.used.filter(x=>x!==t.id)].slice(0,6)})).catch(()=>{})}}
 /* ── 전체 목록 창 ── */
 let wrap=null,target=null;
 const close=()=>{wrap?.remove();wrap=null;if(!document.querySelector(SH))document.body.classList.remove('memo-open')};
 function mk(){close();wrap=document.createElement('div');wrap.className=cfg.cls+' plan-sheet dt-sheet';wrap.setAttribute('role','dialog');wrap.setAttribute('aria-modal','true');wrap.setAttribute('aria-label',cfg.label);wrap.tabIndex=-1;document.body.append(wrap);document.body.classList.add('memo-open');
  wrap.addEventListener('click',onClick);wrap.addEventListener('keydown',e=>{if(e.key==='Escape'){e.stopPropagation();form?leaveForm():close()}});wrap.focus()}
 const cardOf=t=>`<div class="dt-card ${set.def===t.id?'def':''}"><button type="button" class="dt-main" data-dt="use" data-id="${esc(t.id)}"><span class="dt-e1" aria-hidden="true">${esc(t.emoji||'📋')}</span><span class="dt-b"><b>${esc(t.name)}</b>${t.desc?`<small>${esc(t.desc)}</small>`:''}<span class="dt-i">${t.items.map(i=>`<i>${esc(i.t)}</i>`).join('')}${t.budget?'<i>🧮 자동 합계 표</i>':''}</span></span></button>
   <div class="dt-act">${cfg.noDef?'':`<button type="button" data-dt="def" data-id="${esc(t.id)}" aria-pressed="${set.def===t.id}" class="${set.def===t.id?'on':''}">${set.def===t.id?'★ 기본':'☆ 기본으로'}</button>`}${mine(t.id)?`<button type="button" data-dt="edit" data-id="${esc(t.id)}">고치기</button><button type="button" class="danger" data-dt="del" data-id="${esc(t.id)}">삭제</button>`:`<button type="button" data-dt="copy" data-id="${esc(t.id)}">복사해서 고치기</button>`}</div></div>`;
 function list(){form=null;const y=wrap.querySelector('.dt-p')?.scrollTop||0,d=set.def&&find(set.def);
  wrap.innerHTML=`<div class="memo-panel plan-panel dt-p"><div class="memo-top"><button type="button" class="memo-x" data-dt="close" aria-label="닫기">✕</button><span class="memo-kind">${cfg.label}</span><span class="memo-state"></span><button type="button" class="btn primary" data-dt="new">＋ 만들기</button></div>
   <p class="dt-tip">${target?`고르면 ${cfg.doc}에 제목과 빈칸이 들어갑니다.`:cfg.tip} ${cfg.noDef?'':d?`새 일기에 자동으로 들어가는 템플릿: <b>${esc(d.emoji||'')} ${esc(d.name)}</b>`:'「기본으로」를 누르면 새 일기에 자동으로 들어갑니다.'}</p>${cfg.blank&&!target?`<button type="button" class="dt-add" data-dt="blank">${cfg.blank}</button>`:''}
   ${set.list.length?`<h4 class="memo-h">내 템플릿 <span>${set.list.length}</span></h4><div class="dt-grid">${set.list.map(cardOf).join('')}</div>`:''}
   ${cfg.groups?cfg.groups.map(g=>{const l=BASE.filter(t=>t.g===g);return `<h4 class="memo-h">${g} <span>${l.length}</span></h4><div class="dt-grid">${l.map(cardOf).join('')}</div>`}).join(''):`<h4 class="memo-h">기본 제공 <span>${BASE.length}</span></h4><div class="dt-grid">${BASE.map(cardOf).join('')}</div>`}</div>`;wrap.querySelector('.dt-p').scrollTop=y}
 /* ── 만들기 · 고치기 ── */
 let form=null;
 const openForm=(t,isNew)=>{form={isNew,t:JSON.parse(JSON.stringify(t))};form.was=JSON.stringify(form.t);drawForm();if(isNew)wrap.querySelector('[data-df="name"]').focus()};
 function read(){const v=s=>wrap.querySelector(`[data-df="${s}"]`)?.value.trim()??'';const t=form.t;t.name=v('name');t.emoji=v('emoji');t.desc=v('desc');
  wrap.querySelectorAll('.dt-row').forEach((r,i)=>{const it=t.items[i];it.t=r.querySelector('[data-f="t"]').value.trim();it.h=r.querySelector('[data-f="h"]').value.trim();it.k=r.querySelector('[data-f="k"]').value;const n=r.querySelector('[data-f="n"]');it.n=it.k==='text'?1:Number(n?.value)||3})}
 function drawForm(){const t=form.t,y=wrap.querySelector('.dt-p')?.scrollTop||0;
  wrap.innerHTML=`<div class="memo-panel plan-panel dt-p"><div class="memo-top"><button type="button" class="memo-x" data-dt="back" aria-label="목록으로">‹</button><span class="memo-kind">${form.isNew?'템플릿 만들기':'템플릿 고치기'}</span><span class="memo-state"></span></div>
   <div class="dt-name"><div class="plan-field"><label for="dtE">아이콘</label><input id="dtE" class="wline" data-df="emoji" maxlength="8" value="${esc(t.emoji)}" autocomplete="off"></div><div class="plan-field"><label for="dtN">이름</label><input id="dtN" class="wline" data-df="name" maxlength="30" value="${esc(t.name)}" placeholder="${esc(cfg.ex)}" autocomplete="off"></div></div>
   <div class="plan-field"><label for="dtD">설명 <small>(선택)</small></label><input id="dtD" class="wline" data-df="desc" maxlength="50" value="${esc(t.desc||'')}" autocomplete="off"></div>
   <div class="plan-field"><label>질문 · 항목</label>${t.items.map((i,n)=>`<div class="dt-row"><div class="dt-r1"><input class="wline" data-f="t" maxlength="40" value="${esc(i.t)}" placeholder="${esc(cfg.exT)}" aria-label="${n+1}번째 제목" autocomplete="off"><button type="button" data-dt="up" data-i="${n}" aria-label="위로" ${n?'':'disabled'}>↑</button><button type="button" data-dt="down" data-i="${n}" aria-label="아래로" ${n<t.items.length-1?'':'disabled'}>↓</button><button type="button" data-dt="rm" data-i="${n}" aria-label="항목 빼기" ${t.items.length>1?'':'disabled'}>✕</button></div>
     <div class="dt-r2"><input class="wline" data-f="h" maxlength="60" value="${esc(i.h||'')}" placeholder="안내 글 (선택)" aria-label="${n+1}번째 안내 글" autocomplete="off"><select class="wline" data-f="k" aria-label="${n+1}번째 형식">${KIND.map(([k,l])=>`<option value="${k}" ${i.k===k?'selected':''}>${l}</option>`).join('')}</select>${i.k==='text'?'':`<select class="wline dt-n" data-f="n" aria-label="줄 수">${[1,2,3,4,5,6,7,8,9,10].map(x=>`<option ${i.n===x?'selected':''} value="${x}">${x}줄</option>`).join('')}</select>`}</div></div>`).join('')}
    <button type="button" class="dt-add" data-dt="addrow" ${t.items.length>=12?'disabled':''}>＋ 항목 추가</button></div>
   <div class="plan-actions"><button type="button" class="btn primary" data-dt="save">저장</button></div></div>`;wrap.querySelector('.dt-p').scrollTop=y}
 function leaveForm(){read();if(JSON.stringify(form.t)!==form.was&&!confirm('저장하지 않은 내용이 있습니다. 목록으로 돌아갈까요?'))return;list()}
 async function onClick(e){if(e.target===wrap&&!form){close();return}const b=e.target.closest('[data-dt]');if(!b)return;const k=b.dataset.dt,id=b.dataset.id,t=id&&find(id);
  if(k==='close')return close();
  if(k==='blank'){close();cfg.start(null);return}
  if(k==='use'){let s=target;close();if(!s?.isConnected)s=cfg.start(t);if(s?._dt)put(s,t,false);return}
  if(k==='back')return leaveForm();
  if(k==='new')return openForm({id:uid(),emoji:'📝',name:'',desc:'',items:[T('','')]},true);
  if(k==='copy')return openForm({...t,id:uid(),name:cutN(t.name+' (내 것)')},true);
  if(k==='edit')return openForm(t,false);
  if(k==='addrow'){read();form.t.items.push(T('',''));drawForm();[...wrap.querySelectorAll('[data-f="t"]')].pop().focus();return}
  if(k==='rm'||k==='up'||k==='down'){read();const i=+b.dataset.i,a=form.t.items;if(k==='rm')a.splice(i,1);else{const j=k==='up'?i-1:i+1;[a[i],a[j]]=[a[j],a[i]]}drawForm();return}
  try{
   if(k==='def'){const off=set.def===id;await save({def:off?'':id});list();toast(off?'자동으로 넣지 않습니다.':`새 일기에 자동으로 넣습니다 · ${t.name}`);return}
   if(k==='del'){if(!confirm(`'${t.name}' 템플릿을 삭제할까요?\n이미 쓴 글은 그대로 남습니다. 삭제한 템플릿은 되돌릴 수 없습니다.`))return;await save(o=>({list:o.list.filter(x=>x.id!==id),def:o.def===id?'':o.def,used:o.used.filter(x=>x!==id)}));list();toast('템플릿을 삭제했습니다.');return}
   if(k==='save'){read();const n=form.t;n.items=n.items.filter(i=>i.t);if(!n.name){drawFix(n);wrap.querySelector('[data-df="name"]').focus();toast('템플릿 이름을 적어 주세요.');return}if(!n.items.length){drawFix(n);wrap.querySelector('[data-f="t"]').focus();toast('제목을 하나 이상 적어 주세요.');return}
    await save(o=>({list:o.list.some(x=>x.id===n.id)?o.list.map(x=>x.id===n.id?n:x):[...o.list,n]}));list();toast('템플릿을 저장했습니다.')}}
  catch(err){toast('저장하지 못했습니다. '+(err?.message||''))}}
 const drawFix=n=>{if(!n.items.length)n.items=[T('','')];drawForm()};
 const cutN=s=>s.slice(0,30);
 document.addEventListener('change',e=>{if(form&&wrap?.contains(e.target)&&e.target.dataset.f==='k'){read();drawForm()}});
 document.addEventListener('click',e=>{const b=e.target.closest?.('[data-dt-use]');if(b){e.preventDefault();const s=b.closest(SH);if(s?._dt?.kit!==api)return;const t=find(b.dataset.dtUse);if(t)put(s,t,false);return}
  const o=e.target.closest?.(cfg.opener);if(o){e.preventDefault();cfg.onOpener?.(o);open(null)}});
 async function open(sheet){target=sheet||null;await load();mk();list()}
 return Object.assign(api,{onOpen,open,load,BASE,html,put,find})}
 /* 목록에 보일 한 줄: 템플릿 제목(h3)은 빼고 적은 글만 */
 const snip=d=>{const s=String(d.html||'');if(!s.includes('<h3'))return String(d.text||'');const x=new DOMParser().parseFromString(s,'text/html');x.querySelectorAll('h3,img').forEach(e=>e.remove());return M().textOf(x.body.innerHTML)};
 const diary=make({SID:'diary-templates',KEY:'diary',BASE:DIARY,label:'일기 템플릿',doc:'일기',tip:'고르면 그 템플릿으로 오늘 일기를 시작합니다.',ex:'예: 운동 일기',exT:'제목 (예: 오늘 한 운동)',cls:'memo-sheet',opener:'[data-dt-open]',
  start:()=>{M().open(null,'diary',{date:M().todayStr()});return [...document.querySelectorAll('.memo-sheet')].pop()}});
 window.archiveTplKit={make,T,toast};
 window.archiveDiaryTpl={...diary,snip};
})();
