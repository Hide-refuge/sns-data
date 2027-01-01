/* codenote-20270101 · codeday: Learn › Coding — 여러 프로젝트에서 다시 꺼내 쓰는 지식(개념 · 오류 · 프롬프트). 코드는 다음 차례
   - 학습 탭의 '오늘의 지식'은 codeday.js(여기서는 자리만 내어 줌)
   - 기록 종류 'cnote' {kind 분류, tpl 템플릿, title, f{칸:내용}, st 상태, group 프롬프트 갈래, hits 겪은 횟수, uses 복사 횟수, links[연결한 기록 id], text 검색용}
   - 모양은 아래 TPL 한 곳에서 정함. 칸 종류: l 한 줄 · t 여러 줄 · n 차례(줄마다 번호) · g 표 · u 링크
   - 프롬프트의 {빈칸}은 쓸 때 채워서 복사. 채운 값은 저장하지 않음
   - 쓰던 글은 이 기기에 잠시 보관(localStorage archive-code-draft)했다가 저장하거나 지우면 없앰
   - Work 프로젝트 문서의 '오류 기록'은 읽기만 해서 오류 탭에 함께 보여 줌 · 비밀번호 없이 열림 */
(()=>{
 if(window.SCRAP_GUEST_MODE||window.archiveCode)return;
 const R=()=>window.archiveRecords,esc=s=>String(s??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
 const uid=()=>'cn-'+(crypto.randomUUID?.()||Date.now()+'-'+Math.random().toString(36).slice(2));
 function toast(t){let el=document.getElementById('planToast');if(!el){el=document.createElement('div');el.id='planToast';el.className='plan-toast';el.setAttribute('aria-live','polite');document.body.append(el)}
  el.textContent=t;el.classList.add('show');clearTimeout(el._t);el._t=setTimeout(()=>el.classList.remove('show'),3200)}
 const KIND={con:['📘','개념','모르는 용어를 비유로 쉽게 정리'],code:['✂️','코드','다시 쓸 코드와 설명 보관'],err:['🐞','오류','겪은 문제와 해결 방법'],pro:['💬','프롬프트','AI에게 부탁할 때 쓰는 문장'],stu:['🎓','학습','매일 한 가지씩 기초 지식']},LIVE=['con','err','pro'];
 const ST={con:[['new','처음 봄','n'],['mid','헷갈림','s'],['ok','이해함','y']],err:[['open','해결 중','n'],['done','해결함','y']]},GROUP=['기능 요청','오류 수정','설명','디자인','기타'];
 const FIX=`{어느 화면}에서 {증상} 문제가 있습니다. {언제 일어나는지} 일어납니다.
원인을 먼저 확인해서 쉬운 말로 알려 주고, 고친 뒤 확인한 것과 확인하지 못한 것을 나누어 적어 주세요.
{바꾸면 안 되는 것}은 그대로 두세요.`,NEW=`{어느 화면}에 {원하는 기능}을 추가해 주세요.
쓰는 사람과 상황: {누가 언제 쓰는지}
완성되면 {원하는 결과}처럼 작동해야 합니다.
{하지 말 것}은 하지 마세요. 만들기 전에 예시 화면을 먼저 보여 주세요.`,EXP=`아래 코드를 프로그래밍을 모르는 사람도 이해할 수 있게 설명해 주세요.
무엇을 하는 코드인지 한 문장으로 먼저 말하고, 나누어 차례대로 풀어 주세요. 어려운 말에는 일상적인 비유를 붙여 주세요.
특히 궁금한 부분: {궁금한 부분}

{코드}`;
 const FIRST={con:'모르는 용어를 내 말과 비유로 적어 두는 곳입니다.',err:'겪은 문제와 해결 방법을 적어 두면 다음에 바로 찾을 수 있습니다.',pro:'AI에게 자주 부탁하는 문장을 모아 두고 빈칸만 채워 씁니다.',code:'다시 쓸 코드를 설명과 함께 모으는 곳입니다.',stu:'강의 노트와 단계별 계획을 모으는 곳입니다.'};
 const TPL={
  'con-card':['con','📘','개념 카드','한 줄 뜻 · 비유 · 언제 쓰나 · 예시',[['one','한 줄 뜻','어려운 말 없이 한 문장으로','t'],['meta','비유','일상에서 닮은 것 (예: 식당의 주문 창구)','t'],['when','언제 쓰나','이것이 필요한 상황','t'],['ex','예시 · 내 사이트에서는','실제로 본 곳이나 쓴 곳','t'],['ask','아직 궁금한 것','나중에 찾아볼 질문','t'],['own','내 말로','이해한 대로 한 문장','t']]],
  'con-cmp':['con','⚖️','비교 정리','둘 이상의 기술을 표로 비교',[['one','무엇을 고르려고 비교하나','예: 사진을 어디에 저장할지','t'],['rows','비교표','','g',['이름','좋은 점','아쉬운 점','이럴 때 고름']],['pick','내가 고른 것과 이유','','t']]],
  'con-tool':['con','🧰','도구 소개','무엇을 하는 도구 · 비용 · 시작 방법',[['one','무엇을 하는 도구인가','한 문장으로','t'],['cost','비용','무료 범위와 유료로 바뀌는 조건','t'],['start','시작 방법','한 줄에 하나씩 차례대로','n'],['use','나는 어디에 쓰나','','t'],['url','주소','https://','u']]],
  'err-card':['err','🐞','오류 해결 카드','증상 · 원인 · 해결 · 다시 막는 법',[['sym','증상','화면에 보인 그대로','t'],['msg','오류 문구','화면에 나온 글을 그대로 붙여 넣기','t'],['when','일어난 상황','무엇을 하다가, 어느 기기에서','t'],['tried','해 본 것','','t'],['cause','원인','알게 되면 적기','t'],['fix','해결','한 줄에 하나씩 차례대로','n'],['prev','다음에 막으려면','한 줄로 적기','t']]],
  'err-find':['err','🧭','원인 찾기 순서','확인한 것과 결과를 차례대로',[['sym','증상','화면에 보인 그대로','t'],['rows','확인한 것','','g',['확인한 것','결과','알게 된 점']],['cause','찾은 원인','','t'],['fix','해결','한 줄에 하나씩 차례대로','n']]],
  'pro-new':['pro','✨','새 기능 요청','원하는 결과 · 조건 · 하지 말 것',null,NEW,'기능 요청'],
  'pro-fix':['pro','🛠️','오류 수정 요청','증상 · 상황 · 바꾸면 안 되는 것',null,FIX,'오류 수정'],
  'pro-exp':['pro','💬','코드 설명 요청','내 수준에 맞춘 설명 부탁',null,EXP,'설명']};
 const PRO=[['body','문장','쓸 때마다 바뀌는 부분은 {어느 화면}처럼 중괄호로 묶어 주세요','t'],['when','언제 쓰나','','t'],['res','써 본 결과','다음에 고칠 점','t']];
 const fields=t=>TPL[t]?.[4]||(TPL[t]?.[0]==='pro'?PRO:TPL['con-card'][4]),MAIN={con:'con-card',err:'err-card',pro:'pro-new'},tplOf=k=>Object.entries(TPL).filter(([,t])=>!k||t[0]===k);
 /* ── 자료 ── */
 let all=[],notes=[],docs=[],projs=[];
 const D=()=>window.archiveDay;
 async function load(){all=await R().all();try{D()?.load(all)}catch{}notes=all.filter(r=>r.type==='cnote'&&LIVE.includes(r.kind)).sort((a,b)=>String(b.updatedAt).localeCompare(String(a.updatedAt)));projs=all.filter(r=>r.type==='project');docs=all.filter(r=>r.type==='pdoc'&&r.tplName==='오류 기록').sort((a,b)=>String(b.updatedAt).localeCompare(String(a.updatedAt)))}
 const flat=v=>Array.isArray(v)?v.flat().join(' '):String(v||''),of=k=>notes.filter(n=>n.kind===k),get=id=>notes.find(n=>n.id===id);
 async function put(r){r.text=Object.values(r.f||{}).map(flat).filter(Boolean).join(' ').replace(/\s+/g,' ').trim();return R().put(r)}
 /* 화면에 보이는 것은 오래됐을 수 있으므로 저장 직전 최신 기록에 바뀐 칸만 얹음 */
 async function patch(id,o){const r=(await R().all('cnote')).find(x=>x.id===id);if(!r)throw Error('이미 지워진 기록입니다.');const n=await put({...r,...(typeof o==='function'?o(r):o)});await load();return n}
 const ago=s=>{const d=new Date(s),n=new Date(),k=Math.round((new Date(n.getFullYear(),n.getMonth(),n.getDate())-new Date(d.getFullYear(),d.getMonth(),d.getDate()))/864e5);return isNaN(d)?'':k<=0?'오늘':k===1?'어제':`${d.getMonth()+1}. ${d.getDate()}.`};
 const stOf=n=>ST[n.kind]?.find(s=>s[0]===n.st),tag=n=>{const s=stOf(n);return s?`<em class="cd-t ${s[2]}">${s[1]}</em>`:n.kind==='pro'?`<em class="cd-t g">${n.uses?n.uses+'번 사용':esc(n.group||'기타')}</em>`:''};
 const one=n=>{const f=n.f||{};return flat(f.one||f.sym||f.when||f.body||f.cause||'').replace(/\s+/g,' ').slice(0,80)};
 const ui={tab:'home',q:{},f:{},sel:{},slot:{}},WIDE=()=>matchMedia('(min-width:1024px)').matches;
 /* ── 글 복사 ── */
 async function copy(t){try{await navigator.clipboard.writeText(t);return true}catch{const a=document.createElement('textarea');a.value=t;a.style.cssText='position:fixed;left:0;top:0;opacity:0';const host=document.querySelector('.cd-m')||document.body;host.append(a);a.select();let ok=false;try{ok=document.execCommand('copy')}catch{}a.remove();return ok}}
 const SLOT=/\{([^{}\n]{1,30})\}/g,slots=t=>[...new Set([...String(t||'').matchAll(SLOT)].map(m=>m[1].trim()).filter(Boolean))];
 const filled=(n,mark)=>{const v=ui.slot[n.id]||{},t=String(n.f?.body||'');if(!mark)return t.replace(SLOT,(m,k)=>v[k.trim()]?.trim()||m);
  let out='',i=0;for(const m of t.matchAll(SLOT)){const x=v[m[1].trim()]?.trim();out+=esc(t.slice(i,m.index))+`<span class="cd-slot${x?' ok':''}">${esc(x||m[1].trim())}</span>`;i=m.index+m[0].length}return out+esc(t.slice(i))};
 /* ── 화면 ── */
 const row=(n,on)=>`<button type="button" class="cd-r${on?' on':''}" data-cd="open" data-v="${esc(n.id)}" ${on?'aria-current="true"':''}><span class="i" aria-hidden="true">${TPL[n.tpl]?.[1]||KIND[n.kind][0]}</span><span class="c"><b>${esc(n.title)}</b><small>${esc(one(n)||TPL[n.tpl]?.[2]||'')}</small></span>${tag(n)}<u>${ago(n.updatedAt)}</u></button>`;
 const tplCards=k=>`<div class="cd-tg">${tplOf(k).map(([id,t])=>`<button type="button" class="cd-tp" data-cd="new" data-v="${id}"><b>${t[1]} ${t[2]}</b><small>${t[3]}</small></button>`).join('')}</div>`;
 const S=(t,h)=>`<div class="cd-s"><h5>${t}</h5>${h}</div>`,lines=v=>String(v||'').split('\n').map(x=>x.replace(/^\s*\d+[.)]\s*/,'').trim()).filter(Boolean);
 function val(f,v){const t=f[3];if(t==='g'){const L=(Array.isArray(v)?v:[]).filter(r=>r.some(x=>String(x||'').trim()));return L.length?`<div class="cd-tb"><table><thead><tr>${f[4].map(h=>`<th>${h}</th>`).join('')}</tr></thead><tbody>${L.map(r=>`<tr>${f[4].map((_,i)=>`<td>${esc(r[i])}</td>`).join('')}</tr>`).join('')}</tbody></table></div>`:''}
  if(!String(v||'').trim())return '';if(t==='n')return `<div class="cd-ln">${lines(v).map((x,i)=>`<b>${i+1}</b><span>${esc(x)}</span>`).join('')}</div>`;
  if(t==='u')return /^https?:\/\/\S+$/i.test(v.trim())?`<p><a href="${esc(v.trim())}" target="_blank" rel="noopener noreferrer">${esc(v.trim())} ↗</a></p>`:`<p>${esc(v)}</p>`;return `<p>${esc(v)}</p>`}
 const linkChip=id=>{const n=get(id),p=projs.find(x=>x.id===id);return n?`<button type="button" data-cd="open" data-v="${esc(id)}">${TPL[n.tpl]?.[1]||''} ${esc(n.title)}</button>`:p?`<button type="button" data-proj-open="${esc(id)}">📁 ${esc(p.title||'프로젝트')}</button>`:''};
 function detail(n){const f=n.f||{},L=[...new Set([...(n.links||[]),...notes.filter(x=>(x.links||[]).includes(n.id)).map(x=>x.id)])].map(linkChip).filter(Boolean),pro=n.kind==='pro';
  const head=`<div class="cd-ph"><h3>${esc(n.title)}</h3>${pro?`<em class="cd-t g">${esc(n.group||'기타')}</em><em class="cd-t g" id="cdUses">${n.uses||0}번 사용</em>`:tag(n)}${n.hits>1?`<em class="cd-t g">${n.hits}번 겪음</em>`:''}</div>`;
  let body='';if(pro){const s=slots(f.body),v=ui.slot[n.id]||{};body=(s.length?S('빈칸 채우기',`<div class="cd-2">${s.map((k,i)=>`<div class="cd-f"><label for="cdS${i}">${esc(k)}</label><textarea id="cdS${i}" rows="1" data-slot="${esc(k)}" maxlength="5000">${esc(v[k]||'')}</textarea></div>`).join('')}</div>`):'')+S(s.length?'완성된 문장':'문장',`<div class="cd-pr" id="cdPre">${filled(n,1)}</div>`)+`<div class="cd-act l"><button type="button" class="btn primary" data-cd="copy" data-v="${esc(n.id)}">${s.length?'채워서 복사':'복사'}</button></div>`+PRO.slice(1).map(x=>{const h=val(x,f[x[0]]);return h?S(x[1],h):''}).join('')}
  else body=fields(n.tpl).map(x=>{const h=val(x,f[x[0]]);return h?S(x[1],h):''}).join('')||'<p class="cd-none">아직 적은 내용이 없습니다. 편집을 눌러 채워 주세요.</p>';
  const st=ST[n.kind]?S(n.kind==='con'?'이해 정도':'상태',`<div class="plan-chips">${ST[n.kind].map(s=>`<button type="button" data-cd="st" data-i="${esc(n.id)}" data-v="${s[0]}" class="${n.st===s[0]?'on':''}" aria-pressed="${n.st===s[0]}">${s[1]}</button>`).join('')}</div>`):'';
  return `<article class="panel cd-p" id="cdDet" tabindex="-1">${head}${body}${st}${L.length?S('연결',`<div class="plan-chips">${L.join('')}</div>`):''}<div class="cd-act">${n.kind==='err'?`<button type="button" class="btn" data-cd="ask" data-v="${esc(n.id)}">AI 수정 요청 문장</button><button type="button" class="btn" data-cd="hit" data-v="${esc(n.id)}">또 겪음 +1</button>`:''}<button type="button" class="btn" data-cd="edit" data-v="${esc(n.id)}">편집</button><button type="button" class="btn danger" data-cd="del" data-v="${esc(n.id)}">삭제</button></div></article>`}
 const shown=k=>{const q=(ui.q[k]||'').trim().toLocaleLowerCase(),f=ui.f[k]||'';return of(k).filter(n=>(!f||(k==='pro'?(n.group||'기타')===f:n.st===f))&&(!q||(n.title+' '+(n.text||'')).toLocaleLowerCase().includes(q)))};
 function listHtml(k){const L=shown(k),q=(ui.q[k]||'').trim().toLocaleLowerCase(),D=k==='err'&&!ui.f.err?docs.filter(d=>!q||((d.title||'')+' '+(d.text||'')).toLocaleLowerCase().includes(q)):[],sel=ui.sel[k];
  return `${L.length?`<div class="cd-l">${L.map(n=>row(n,n.id===sel)).join('')}</div>`:`<p class="cd-none">${q||ui.f[k]?'조건에 맞는 기록이 없습니다.':''}</p>`}${D.length?`<h4 class="memo-h">Work 프로젝트의 오류 기록 <span>${D.length}</span></h4><div class="cd-l">${D.slice(0,30).map(d=>`<button type="button" class="cd-r" data-pdoc-open="${esc(d.id)}"><span class="i" aria-hidden="true">📁</span><span class="c"><b>${esc(d.title||'제목 없음')}</b><small>${esc([projs.find(p=>p.id===d.projectId)?.title,String(d.text||'').replace(/\s+/g,' ').slice(0,50)].filter(Boolean).join(' · '))}</small></span><u>${ago(d.updatedAt)}</u></button>`).join('')}</div>`:''}`}
 function kindHtml(k){const A=of(k),F=k==='pro'?GROUP.map(g=>[g,g,A.filter(n=>(n.group||'기타')===g).length]).filter(x=>x[2]):ST[k].map(s=>[s[0],s[1],A.filter(n=>n.st===s[0]).length]);
  if(ui.f[k]&&!F.some(x=>x[0]===ui.f[k]&&x[2]))ui.f[k]='';if(ui.sel[k]&&!get(ui.sel[k]))ui.sel[k]='';if(!ui.sel[k]&&A.length&&WIDE())ui.sel[k]=shown(k)[0]?.id||'';
  const n=get(ui.sel[k]),bar=`<div class="pt-bar cd-bar"><input id="cdQ" type="search" autocomplete="off" placeholder="${k==='err'?'증상 · 오류 문구 · 해결 검색':k==='pro'?'제목 · 내용 검색':'개념 · 비유 · 예시 검색'}" aria-label="${KIND[k][1]} 검색" value="${esc(ui.q[k]||'')}"><button type="button" class="btn" data-cd="tpl" data-v="${k}">템플릿</button><button type="button" class="btn primary" data-cd="new" data-v="${MAIN[k]}">＋ ${KIND[k][1]}</button></div>`;
  if(!A.length&&!(k==='err'&&docs.length))return `<div class="panel cd-p"><div class="cd-ph"><h3>첫 ${KIND[k][1]} 적기</h3></div><p class="cd-none">${FIRST[k]} 아래에서 모양을 골라 시작해 보세요.</p>${tplCards(k)}</div>`;
  return `${bar}<div class="plan-chips pt-chips">${[['','전체',A.length],...F].map(([v,t,c])=>`<button type="button" data-cd="f" data-v="${esc(v)}" class="${(ui.f[k]||'')===v?'on':''}" aria-pressed="${(ui.f[k]||'')===v}">${t} ${c}</button>`).join('')}</div><div class="cd-main${k==='con'&&n?' two':''}">${n?detail(n):''}<div id="cdList">${listHtml(k)}</div></div>`}
 function homeHtml(){const again=[...of('err').filter(n=>n.st==='open'),...of('con').filter(n=>n.st==='mid'),...of('con').filter(n=>n.st==='new')].slice(0,6),top=[...of('pro')].filter(n=>n.uses).sort((a,b)=>b.uses-a.uses).slice(0,2);
  const sub=k=>{const A=of(k);return k==='stu'&&D()?D().summary():!LIVE.includes(k)?'다음 업데이트':A.length?`${A.length}개${k==='err'&&A.some(n=>n.st==='open')?` · 해결 중 ${A.filter(n=>n.st==='open').length}`:k==='con'&&A.some(n=>n.st==='mid')?` · 헷갈림 ${A.filter(n=>n.st==='mid').length}`:''}`:'아직 없음'};
  const due=D()?.dueRows()||[];return `${D()?.homeCard()||''}<div class="cd-5">${Object.entries(KIND).map(([k,t])=>`<button type="button" class="panel cd-k" data-cd="tab" data-v="${k}"><span class="i" aria-hidden="true">${t[0]}</span><strong>${t[1]}</strong><small>${sub(k)}</small><p>${t[2]}</p></button>`).join('')}</div>
   ${again.length+due.length?`<h4 class="memo-h">다시 볼 것 <span>${again.length+due.length}</span></h4><div class="cd-l">${due.join('')}${again.map(n=>row(n)).join('')}</div>`:''}${top.length?`<h4 class="memo-h">자주 쓰는 프롬프트</h4><div class="cd-l">${top.map(n=>row(n)).join('')}</div>`:''}
   ${notes.length?'':`<h4 class="memo-h">템플릿으로 시작하기</h4>${tplCards()}`}`}
 const TAB=[['home','모아 보기'],...Object.entries(KIND).map(([k,t])=>[k,t[1]])];
 const draftBar=()=>{const d=readDraft();return d&&!document.querySelector('.cd-m')?`<div class="panel cd-draft"><span>쓰던 글이 남아 있습니다: <b>${esc(d.d.title||TPL[d.d.tpl]?.[2]||'제목 없음')}</b></span><span><button type="button" class="btn" data-cd="ddel">지우기</button><button type="button" class="btn primary" data-cd="dgo">이어 쓰기</button></span></div>`:''};
 function paint(){const b=document.getElementById('cdBox');if(!b)return;const k=ui.tab;
  b.innerHTML=`<div class="pt-tabs" role="tablist" aria-label="Coding 분류">${TAB.map(([v,t])=>`<button type="button" role="tab" data-cd="tab" data-v="${v}" class="${v===k?'on':''}" aria-selected="${v===k}">${t}</button>`).join('')}</div>${draftBar()}<div role="tabpanel">${k==='home'?homeHtml():LIVE.includes(k)?kindHtml(k):k==='stu'&&D()?D().html():`<div class="panel area-empty"><b>${k==='code'?'코드는':'학습은'} 다음 업데이트에서 열립니다</b><p>${FIRST[k]}</p></div>`}</div>`;queueMicrotask(()=>window.scrapFontApply?.());grow(b);D()?.after()}
 const grow=b=>b.querySelectorAll('textarea[data-slot],.cd-mp textarea').forEach(fit),fit=t=>{t.style.height='auto';t.style.height=Math.min(360,t.scrollHeight+2)+'px'};
 async function view(v){await load();v.insertAdjacentHTML('beforeend','<div id="cdBox"></div>');paint()}
 const sel=(n,scroll)=>{ui.tab=n.kind;ui.sel[n.kind]=n.id;paint();if(scroll){const d=document.getElementById('cdDet');d?.focus({preventScroll:true});const r=d?.getBoundingClientRect();if(r&&(r.top<70||r.top>innerHeight*.6))scrollTo({top:r.top+scrollY-90})}};
 /* ── 창 ── */
 const DK='archive-code-draft';const readDraft=()=>{try{const d=JSON.parse(localStorage.getItem(DK)||'null');return d?.d&&TPL[d.d.tpl]?d:null}catch{return null}},setDraft=d=>{try{d?localStorage.setItem(DK,JSON.stringify({d})):localStorage.removeItem(DK)}catch{}};
 function modal(label,cls=''){const el=document.createElement('div');el.className='cd-m '+cls;el.tabIndex=-1;el.setAttribute('role','dialog');el.setAttribute('aria-modal','true');el.setAttribute('aria-label',label);const back=document.activeElement;document.body.append(el);document.body.classList.add('cd-open');el._can=()=>true;
  const key=e=>{if(!el.isConnected)return;if(e.key==='Escape'&&!e.isComposing){e.stopPropagation();el._close()}if(e.key==='Tab'){const f=[...el.querySelectorAll('button:not(:disabled),input,textarea,select')];if(!f.length)return;const a=document.activeElement;if(e.shiftKey&&(a===f[0]||a===el)){e.preventDefault();f.at(-1).focus()}else if(!e.shiftKey&&a===f.at(-1)){e.preventDefault();f[0].focus()}}};
  el._close=force=>{if(!force&&!el._can())return;document.removeEventListener('keydown',key,true);el.remove();document.body.classList.remove('cd-open');if(back?.isConnected)back.focus({preventScroll:true})};document.addEventListener('keydown',key,true);el.addEventListener('click',e=>{if(e.target.closest('[data-cm="close"]'))el._close()});return el}
 const top=t=>`<div class="cd-mh"><b>${t}</b><button type="button" data-cm="close" aria-label="닫기">✕</button></div>`;
 function pickTpl(k){const el=modal('템플릿 고르기');let cur=k||'';const draw=()=>{el.innerHTML=`<div class="cd-mp">${top('템플릿 고르기')}<div class="plan-chips">${[['','전체 '+tplOf().length],...LIVE.map(x=>[x,KIND[x][1]])].map(([v,t])=>`<button type="button" data-cm="k" data-v="${v}" class="${cur===v?'on':''}" aria-pressed="${cur===v}">${t}</button>`).join('')}</div>${LIVE.filter(x=>!cur||x===cur).map(x=>`<div class="cd-h">${KIND[x][1]}</div>${tplCards(x)}`).join('')}</div>`};draw();el.focus();
  el.addEventListener('click',e=>{const b=e.target.closest('[data-cm="k"],[data-cd="new"]');if(!b)return;e.stopPropagation();if(b.dataset.cm){cur=b.dataset.v;draw();el.querySelector(`[data-cm="k"][data-v="${cur}"]`).focus();return}el._close(true);act('new',b.dataset.v,b)})}
 const blank=id=>{const t=TPL[id],r={id:uid(),type:'cnote',kind:t[0],tpl:id,title:'',f:{},links:[]};if(ST[t[0]])r.st=ST[t[0]][0][0];if(t[0]==='pro'){r.f.body=t[5];r.group=t[6];r.title=t[2];r.uses=0}if(t[0]==='err')r.hits=1;return r};
 function edit(rec,fromDraft){const d=JSON.parse(JSON.stringify(rec)),F=fields(d.tpl),t=TPL[d.tpl],isNew=!get(d.id);let busy=false,timer=0,touched=!!fromDraft;d.links=d.links||[];F.forEach(x=>{if(x[3]==='g'&&!d.f[x[0]]?.length)d.f[x[0]]=[x[4].map(()=>''),x[4].map(()=>'')]});
  const el=modal(`${t[2]} ${isNew?'쓰기':'편집'}`,'cd-ed');el._can=()=>!busy&&(!touched||confirm('저장하지 않은 내용이 있습니다. 닫고 지울까요?'))&&(setDraft(null),setTimeout(paint),true);
  const mark=()=>{touched=true;clearTimeout(timer);timer=setTimeout(()=>{if(el.isConnected)setDraft(d)},400)};
  const fh=(x,i)=>{const [k,lb,ph,ty,cols]=x,id='cdF'+i;if(ty==='g')return `<div class="cd-f"><span class="lb">${lb}</span>${d.f[k].map((r,ri)=>`<div class="cd-gr">${cols.map((c,ci)=>`<textarea rows="1" data-g="${k}" data-r="${ri}" data-c="${ci}" placeholder="${c}" aria-label="${ri+1}번째 ${c}" maxlength="2000">${esc(r[ci])}</textarea>`).join('')}<button type="button" data-cm="rdel" data-k="${k}" data-r="${ri}" aria-label="${ri+1}번째 줄 지우기">✕</button></div>`).join('')}<button type="button" class="cd-add" data-cm="radd" data-k="${k}" data-n="${cols.length}">＋ 줄 추가</button></div>`;
   return `<div class="cd-f${k==='body'?' w':''}"><label for="${id}">${lb}</label>${ty==='u'?`<input id="${id}" type="url" inputmode="url" data-k="${k}" placeholder="${esc(ph)}" maxlength="2000" value="${esc(d.f[k])}">`:`<textarea id="${id}" rows="${k==='body'?7:2}" data-k="${k}" placeholder="${esc(ph)}" maxlength="20000">${esc(d.f[k])}</textarea>`}</div>`};
  const linkHtml=()=>{const can=[...notes.filter(n=>n.id!==d.id&&!d.links.includes(n.id))],P=projs.filter(p=>!d.links.includes(p.id)),name=id=>get(id)?`${TPL[get(id).tpl]?.[1]} ${get(id).title}`:projs.find(p=>p.id===id)?`📁 ${projs.find(p=>p.id===id).title}`:'';
   return `<span class="lb">연결 <small>(선택)</small></span><div class="plan-chips">${d.links.filter(name).map(id=>`<button type="button" class="on" data-cm="lx" data-v="${esc(id)}" aria-label="${esc(name(id))} 연결 해제">${esc(name(id))} ✕</button>`).join('')}</div>${can.length||P.length?`<select data-link aria-label="연결할 기록 고르기"><option value="">연결할 것 고르기</option>${LIVE.map(k=>{const L=can.filter(n=>n.kind===k);return L.length?`<optgroup label="${KIND[k][1]}">${L.map(n=>`<option value="${esc(n.id)}">${esc(n.title)}</option>`).join('')}</optgroup>`:''}).join('')}${P.length?`<optgroup label="프로젝트">${P.map(p=>`<option value="${esc(p.id)}">${esc(p.title||'제목 없음')}</option>`).join('')}</optgroup>`:''}</select>`:'<small class="x">연결할 기록이나 프로젝트가 아직 없습니다.</small>'}`};
  const opt=()=>{const L=d.kind==='pro'?GROUP.map(g=>[g,g]):ST[d.kind],v=d.kind==='pro'?d.group:d.st;return L.map(s=>`<button type="button" data-cm="st" data-v="${esc(s[0])}" class="${v===s[0]?'on':''}" aria-pressed="${v===s[0]}">${s[1]}</button>`).join('')};
  const draw=()=>{const y=el.querySelector('.cd-sc')?.scrollTop||0;el.innerHTML=`<div class="cd-mp">${top(`${t[1]} ${t[2]}`)}<div class="cd-sc"><div class="plan-chips cd-o">${opt()}</div><div class="cd-f"><label for="cdTitle">제목</label><input id="cdTitle" maxlength="120" autocomplete="off" placeholder="${d.kind==='con'?'예: API':d.kind==='err'?'예: 버튼이 휴대폰에서 안 눌림':'예: 새 기능 요청'}" value="${esc(d.title)}"></div><div class="cd-fs">${F.map(fh).join('')}</div><div class="cd-f cd-lk">${linkHtml()}</div></div><div class="cd-act"><button type="button" class="btn" data-cm="close">취소</button><button type="button" class="btn primary" data-cm="save">저장</button></div></div>`;el.querySelector('.cd-sc').scrollTop=y;grow(el)};
  draw();(isNew&&!fromDraft&&WIDE()?el.querySelector('#cdTitle'):el).focus();
  el.addEventListener('input',e=>{const x=e.target;if(x.id==='cdTitle')d.title=x.value;else if(x.dataset.k)d.f[x.dataset.k]=x.value;else if(x.dataset.g)d.f[x.dataset.g][+x.dataset.r][+x.dataset.c]=x.value;else return;if(x.tagName==='TEXTAREA')fit(x);mark()});
  el.addEventListener('change',e=>{if(!e.target.matches('[data-link]')||!e.target.value)return;d.links.push(e.target.value);el.querySelector('.cd-lk').innerHTML=linkHtml();mark()});
  el.addEventListener('click',async e=>{const b=e.target.closest('[data-cm]');if(!b||busy)return;const k=b.dataset.cm,v=b.dataset.v;
   if(k==='st'){if(d.kind==='pro')d.group=v;else d.st=v;el.querySelector('.cd-o').innerHTML=opt();el.querySelector(`[data-cm="st"][data-v="${CSS.escape(v)}"]`).focus();mark()}
   else if(k==='lx'){d.links=d.links.filter(x=>x!==v);el.querySelector('.cd-lk').innerHTML=linkHtml();mark()}
   else if(k==='radd'){d.f[b.dataset.k].push(Array(+b.dataset.n).fill(''));draw();mark();el.querySelector(`[data-g="${b.dataset.k}"][data-r="${d.f[b.dataset.k].length-1}"]`).focus()}
   else if(k==='rdel'){const L=d.f[b.dataset.k],r=+b.dataset.r;if(L[r].some(x=>String(x).trim())&&!confirm('이 줄을 지울까요?'))return;L.splice(r,1);if(!L.length)L.push(Array(F.find(x=>x[0]===b.dataset.k)[4].length).fill(''));draw();mark()}
   else if(k==='save'){d.title=d.title.trim();if(!d.title){toast('제목을 적어 주세요.');el.querySelector('#cdTitle').focus();return}busy=true;b.disabled=true;
    try{const f={};Object.entries(d.f).forEach(([x,y])=>{const z=Array.isArray(y)?y.filter(r=>r.some(c=>String(c||'').trim())):String(y||'').trim();if(z.length)f[x]=z});const now=(await R().all('cnote')).find(x=>x.id===d.id);
     await put({...(now||{}),id:d.id,type:'cnote',kind:d.kind,tpl:d.tpl,title:d.title,f,links:d.links,...(ST[d.kind]?{st:d.st}:{group:d.group}),...(now?{}:d.kind==='pro'?{uses:0}:d.kind==='err'?{hits:1}:{})});
     clearTimeout(timer);setDraft(null);await load();busy=false;el._close(true);ui.q[d.kind]='';ui.f[d.kind]='';const n=get(d.id);if(n)sel(n,true);toast('저장했습니다.')}
    catch(err){busy=false;b.disabled=false;setDraft(d);toast('저장하지 못했습니다. 쓰던 글은 이 기기에 남겨 두었습니다. '+(err?.message||''))}}})}
 function askSheet(n){const f=n.f||{},T=[['증상',f.sym],['오류 문구',f.msg],['일어난 상황',f.when],['해 본 것',f.tried],['확인한 것',(f.rows||[]).map(r=>'- '+r.filter(Boolean).join(' → ')).join('\n')],['짐작하는 원인',f.cause]].filter(x=>String(x[1]||'').trim());
  const txt=`'${n.title}' 문제를 고쳐 주세요.\n\n${T.map(([a,b])=>`${a}: ${String(b).includes('\n')?'\n':''}${b}`).join('\n')}\n\n원인을 먼저 확인해서 쉬운 말로 알려 주고, 고친 뒤 확인한 것과 확인하지 못한 것을 나누어 적어 주세요. 이 문제와 상관없는 기능은 그대로 두세요.`;
  const el=modal('AI 수정 요청 문장');el.innerHTML=`<div class="cd-mp">${top('🛠️ AI 수정 요청 문장')}<div class="cd-f"><label for="cdAsk">보내기 전에 고칠 수 있습니다</label><textarea id="cdAsk" rows="10">${esc(txt)}</textarea></div><div class="cd-act"><button type="button" class="btn primary" data-cm="cp">복사</button></div></div>`;grow(el);el.focus();
  el.addEventListener('click',async e=>{if(!e.target.closest('[data-cm="cp"]'))return;const ok=await copy(el.querySelector('#cdAsk').value);toast(ok?'복사했습니다. AI 대화창에 붙여 넣어 주세요.':'복사하지 못했습니다. 글을 길게 눌러 직접 복사해 주세요.');if(ok)el._close()})}
 /* ── 누르기 ── */
 async function act(k,v,b){
  if(k==='tab'){ui.tab=v;D()?.reset();paint();document.querySelector(`#cdBox .pt-tabs [data-v="${v}"]`)?.focus({preventScroll:true});return}
  if(k==='tpl')return pickTpl(v);if(k==='new'){const d=readDraft();if(d&&!confirm('쓰던 글이 남아 있습니다. 지우고 새로 쓸까요?'))return;setDraft(null);return edit(blank(v))}
  if(k==='dgo'){const d=readDraft();if(d){edit(d.d,true);paint()}return}if(k==='ddel'){if(confirm('쓰던 글을 지울까요?')){setDraft(null);paint()}return}
  if(k==='f'){ui.f[ui.tab]=v;const L=shown(ui.tab);if(!L.some(n=>n.id===ui.sel[ui.tab]))ui.sel[ui.tab]=WIDE()?L[0]?.id||'':'';paint();document.querySelector(`#cdBox [data-cd="f"][data-v="${CSS.escape(v)}"]`)?.focus({preventScroll:true});return}
  const n=get(b.dataset.i||v);if(!n)return;if(k==='open')return sel(n,true);if(k==='edit')return edit(n);if(k==='ask')return askSheet(n);
  if(k==='st'){await patch(n.id,{st:v});paint();document.querySelector(`#cdDet [data-cd="st"][data-v="${v}"]`)?.focus({preventScroll:true});return}
  if(k==='hit'){const r=await patch(n.id,x=>({hits:(x.hits||1)+1,st:'open'}));paint();toast(`${r.hits}번 겪었습니다. 「해결 중」으로 바꿨습니다.`);return}
  if(k==='del'){if(!confirm(`'${n.title}'을(를) 삭제할까요?\n휴지통에서 30일 안에 되돌릴 수 있습니다.`))return;await patch(n.id,{deletedAt:new Date().toISOString()});ui.sel[n.kind]='';paint();toast('휴지통으로 옮겼습니다.');return}
  if(k==='copy'){const left=slots(filled(n)),ok=await copy(filled(n));if(!ok){toast('복사하지 못했습니다. 완성된 문장을 길게 눌러 직접 복사해 주세요.');return}toast(left.length?`복사했습니다. 채우지 않은 빈칸이 ${left.length}개 있습니다: ${left.join(', ')}`:'복사했습니다. AI 대화창에 붙여 넣어 주세요.');const r=await patch(n.id,x=>({uses:(x.uses||0)+1}));const u=document.getElementById('cdUses');if(u)u.textContent=`${r.uses}번 사용`}}
 document.addEventListener('click',e=>{const o=e.target.closest?.('[data-cnote-open]');if(o){e.preventDefault();load().then(()=>{const n=get(o.dataset.cnoteOpen);if(!n)return;ui.tab=n.kind;ui.sel[n.kind]=n.id;ui.q[n.kind]='';ui.f[n.kind]='';window.archiveShow('learn','coding')});return}
  const b=e.target.closest?.('#cdBox [data-cd]');if(!b)return;e.preventDefault();act(b.dataset.cd,b.dataset.v,b).catch(err=>toast('저장하지 못했습니다. '+(err?.message||'')))});
 /* 찾기 · 빈칸은 입력칸을 새로 만들지 않고 결과만 다시 그림(한글 조합이 끊기지 않게) */
 document.addEventListener('input',e=>{const x=e.target;if(x.id==='cdQ'){ui.q[ui.tab]=x.value;document.getElementById('cdList').innerHTML=listHtml(ui.tab);return}
  if(x.dataset?.slot&&x.closest('#cdDet')){const n=get(ui.sel.pro);if(!n)return;(ui.slot[n.id]=ui.slot[n.id]||{})[x.dataset.slot]=x.value;document.getElementById('cdPre').innerHTML=filled(n,1);fit(x)}});
 window.archiveViews=Object.assign(window.archiveViews||{},{coding:view});window.archiveCode={load,view,ui,TPL,modal,top,put,patch,sel,paint,toast,grow,uid,notes:()=>notes};
})();
