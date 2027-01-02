/* projdoc-20261226: Work › Project — 프로젝트 문서와 작성 템플릿
   - 프로젝트 페이지의 '문서' 칸: ＋ 문서 → 템플릿 고르기 또는 빈 문서, 적는 대로 자동 저장
   - 예산표: 항목 · 금액을 적으면 합계와 목표 금액과의 차이를 자동 계산
   - 저장: 기록 종류 'pdoc' {projectId, title, html, text, tplName, icon, budget:{rows:[{n,a}],goal}}, 내 템플릿은 setting 'project-templates'
   - 템플릿 도구는 diarytpl.js의 archiveTplKit을 함께 씀 */
(()=>{
 const kit=window.archiveTplKit;if(window.SCRAP_GUEST_MODE||!kit||window.archiveProjDoc)return;
 const R=()=>window.archiveRecords,M=()=>window.archiveMemo,{T,toast}=kit;
 const esc=s=>String(s??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
 const uid=()=>crypto.randomUUID?.()||Date.now()+'-'+Math.random().toString(36).slice(2);
 const G=['기획','제작','텀블벅','점검 · 마무리'];
 const BASE=[
  {id:'p-plan',g:G[0],emoji:'🧭',name:'프로젝트 기획서',desc:'무엇을 왜 만드는지 한 장으로 정리',items:[T('한 줄 소개','누구를 위한 무엇인지 한 문장으로'),T('만드는 이유','어떤 불편이나 바람에서 시작했나요?'),T('사용할 사람','누가, 언제, 어디서 쓰나요?'),T('핵심 기능','없으면 안 되는 것부터','num',3),T('목표와 기준','무엇이 되면 성공인가요?'),T('일정과 단계','단계마다 끝낼 날짜','check',3),T('걱정되는 점','비용, 시간, 기술 등')]},
  {id:'p-spec',g:G[0],emoji:'🧩',name:'기능 정의서',desc:'기능 하나를 만들기 전에 정할 것',items:[T('기능 이름과 목적','이 기능이 해결하는 일'),T('사용 순서','누르는 순서대로','num',4),T('꼭 필요한 기능','첫 버전에 넣을 것','check',3),T('나중에 할 기능','이번에는 넣지 않을 것','check',2),T('저장할 정보','제목, 날짜, 사진 등'),T('예외 상황','빈칸, 인터넷 끊김, 잘못된 입력'),T('완료 기준','이렇게 되면 끝난 것','check',3)]},
  {id:'p-log',g:G[1],emoji:'🛠️',name:'개발 일지',desc:'하루 작업을 짧게 남기기',items:[T('오늘 목표','끝내고 싶은 일 한 가지'),T('한 일','고친 화면, 파일, 기능','num',3),T('막힌 점과 해결','무엇이 문제였고 어떻게 풀었나요?'),T('확인한 결과','어느 기기에서 어떻게 봤나요?'),T('다음에 할 일','이어서 시작할 곳','check',3)]},
  {id:'p-ai',g:G[1],emoji:'🤖',name:'AI 작업 요청서',desc:'AI에게 일을 맡기기 전에 채우는 양식',items:[T('원하는 결과','완성되면 어떻게 보이고 작동하나요?'),T('지금 상태','현재 화면이나 문제를 있는 그대로'),T('조건','기기, 디자인, 사용할 도구','num',3),T('바꾸면 안 되는 것','그대로 두어야 할 기능과 파일','num',2),T('확인 방법','무엇을 보면 잘 된 것인지','check',2),T('결과 메모','받은 답과 다시 요청할 점')]},
  {id:'p-dec',g:G[1],emoji:'⚖️',name:'결정 기록',desc:'왜 그렇게 정했는지 남기기',items:[T('정해야 할 것','질문 한 문장으로'),T('선택지','각각의 장점과 단점','num',3),T('결정','고른 것과 정한 날짜'),T('이유','가장 크게 본 기준'),T('다시 볼 때','어떤 일이 생기면 바꿀 것인지')]},
  {id:'p-bug',g:G[1],emoji:'🐞',name:'오류 기록',desc:'같은 문제를 다시 겪지 않게',items:[T('증상','화면에 보인 그대로, 오류 문구 포함'),T('일어난 상황','기기, 브라우저, 직전에 한 일'),T('다시 일으키는 순서','누른 순서대로','num',3),T('원인','확인된 것과 짐작을 나누어 적기'),T('해결 방법','고친 내용과 파일'),T('확인','다시 해 봤을 때의 결과','check',2)]},
  {id:'p-tb',g:G[2],emoji:'🎁',name:'텀블벅 프로젝트 계획',desc:'펀딩 페이지에 올릴 글의 초안',budget:1,items:[T('프로젝트 소개','무엇을 만드나요? 왜 의미가 있나요?'),T('시작한 배경','이 일을 시작하게 된 이야기'),T('지금 준비된 정도','구상, 시제품, 제작 완료 중 어디인지'),T('선물 설명','금액마다 받는 것과 전달 방법','num',3),T('일정','제작부터 전달까지 날짜와 함께','num',5),T('창작자 소개','지금까지 해 온 일'),T('예상되는 어려움','늦어질 수 있는 이유와 대처 방법'),T('올리기 전 확인','공식 안내의 필수 항목과 비교','check',3)]},
  {id:'p-bud',g:G[2],emoji:'🧮',name:'예산표',desc:'금액을 적으면 합계가 자동 계산',budget:1,items:[T('예산 기준','견적을 받은 곳과 날짜, 수량'),T('부족한 비용 마련 방법','모금 외에 쓸 돈이 있다면'),T('메모','바뀔 수 있는 금액')]},
  {id:'p-rel',g:G[3],emoji:'🚀',name:'출시 점검표',desc:'공개하기 직전에 확인할 것',items:[T('기능','처음부터 끝까지 직접 해 보기','check',3),T('화면','휴대폰, 태블릿, 컴퓨터에서 보기','check',3),T('안전','비밀번호, 키, 개인정보가 드러나지 않는지','check',3),T('글과 이미지','오타, 저작권, 출처','check',2),T('백업과 되돌리기','문제가 생기면 돌아갈 방법','check',2),T('알릴 곳','공개 소식을 전할 채널','check',2)]},
  {id:'p-retro',g:G[3],emoji:'🔁',name:'회고',desc:'프로젝트를 마치고 돌아보기',items:[T('결과 요약','처음 목표와 비교하면'),T('계속할 것','잘 된 점과 이유'),T('아쉬운 것','막히거나 불편했던 점'),T('다음에 시도할 것','구체적인 행동으로','check',3),T('기억할 숫자','기간, 비용, 반응'),T('고마운 사람','도움 받은 일')]}];
 const COST=['인건비','제작 · 발주비','디자인 의뢰비','배송비','수수료'];
 let docs=[],pid='';
 const T2=()=>window.archiveProjTabs; /* projtabs-20261231: 작업일 · 종류 · 할 일로 보내기 */
 /* 저장할 글 다듬기: 줄로 감싸지 않은 첫 글은 줄(div)로, 줄 안에 들어간 목록은 밖으로 — 앞뒤 글이 붙지 않게 */
 function tidy(h){const x=document.createElement('div');x.innerHTML=M().clean(h);
  x.querySelectorAll('ul,ol').forEach(l=>{const p=l.parentElement;if(p!==x&&p.tagName==='DIV'&&p.parentElement===x){const after=[...p.childNodes].slice([...p.childNodes].indexOf(l)+1).filter(n=>n.textContent.trim()||n.nodeType===1&&n.tagName!=='BR');p.after(l);if(after.length){const d=document.createElement('div');d.append(...after);l.after(d)}if(!p.textContent.trim()&&!p.querySelector('img'))p.remove()}});
  let box=null;for(const n of [...x.childNodes]){if(n.nodeType===1&&/^(DIV|P|UL|OL|H3)$/.test(n.tagName)){box=null;continue}if(n.nodeType===1&&n.tagName==='BR'){n.remove();box=null;continue}if(!box){if(!n.textContent.trim()&&n.nodeType===3){n.remove();continue}box=document.createElement('div');n.before(box)}box.append(n)}
  return x.innerHTML}
 async function load(){docs=(await R().all('pdoc')).sort((a,b)=>String(b.updatedAt).localeCompare(String(a.updatedAt)));return docs}
 const day=s=>{const d=new Date(s);return isNaN(d)?'':`${d.getMonth()+1}. ${d.getDate()}.`};
 const won=n=>Number(n||0).toLocaleString('ko-KR'),num=s=>Math.min(999999999999,Number(String(s||'').replace(/[^\d]/g,''))||0);
 const sum=b=>(b?.rows||[]).reduce((a,r)=>a+(r.a||0),0);
 const budText=b=>b?['예산표',...b.rows.filter(r=>r.n||r.a).map(r=>`${r.n||'항목'}: ${won(r.a)}원`),`합계: ${won(sum(b))}원`,...(b.goal?[`목표 금액: ${won(b.goal)}원`]:[])].join('\n'):'';
 /* 프로젝트를 지울 때 문서도 함께 휴지통으로 */
 async function dropWith(id,at){for(const d of (await R().all('pdoc')).filter(d=>d.projectId===id))await R().put({...d,deletedAt:at||new Date().toISOString(),withProject:true})}
 /* ── 문서 창 ── */
 let cur=null;
 function open(rec,projectId){cur?.close(true);const isNew=!rec,w=document.createElement('div');let d=rec?JSON.parse(JSON.stringify(rec)):{id:uid(),type:'pdoc',projectId,title:'',html:'',text:'',tplName:'',icon:'',workDate:T2().ds()};if(!d.workDate)d.workDate=T2().workDay(d);const made=d.createdAt?T2().ds(new Date(d.createdAt)):T2().ds();
  let saved=!isNew,dirty=false,timer=0,autoTitle='',tplText='',budBase='',gone=false,chain=Promise.resolve();
  w.className='pj-sheet';w.tabIndex=-1;w.setAttribute('role','dialog');w.setAttribute('aria-modal','true');w.setAttribute('aria-label','프로젝트 문서');
  w.innerHTML=`<div class="memo-panel"><div class="memo-top"><button type="button" class="memo-x" data-pj="close" aria-label="닫기">✕</button><span class="memo-kind">프로젝트 문서</span><span class="memo-state" aria-live="polite">${isNew?'새 문서':'저장됨'}</span><button type="button" class="memo-ic danger" data-pj="del" aria-label="문서 삭제">🗑</button></div>
   <input class="memo-title" placeholder="문서 제목" maxlength="120" value="${esc(d.title)}" aria-label="문서 제목">
   <div class="pj-meta"><label>작업일<input type="date" data-pjm="date" value="${esc(d.workDate)}"></label><label>종류<select data-pjm="kind"></select></label>${isNew?'':`<span>마지막 수정 ${day(d.updatedAt)}</span>`}</div>
   <div class="memo-tb" role="toolbar" aria-label="서식"><button type="button" class="dt-btn" data-pj="tpl">📋 템플릿</button><button type="button" data-pj="bold" title="굵게" aria-label="굵게"><b>B</b></button><button type="button" data-pj="ul" title="목록" aria-label="목록">•≡</button><button type="button" data-pj="chk" title="체크리스트" aria-label="체크리스트">☑</button><button type="button" data-pj="img" title="사진" aria-label="사진 넣기">🖼</button><button type="button" class="dt-btn" data-pj="bud">🧮 예산표</button><button type="button" class="dt-btn" data-pj="copy">글 복사</button><input type="file" accept="image/*" hidden></div>
   <div class="pj-scroll"><div class="memo-body" contenteditable="true" spellcheck="false" role="textbox" aria-multiline="true" aria-label="문서 내용" data-placeholder="여기에 적거나 템플릿을 골라 시작하세요.">${M().clean(d.html)}</div><div class="pj-send" aria-live="polite" hidden></div><div class="pj-bud" hidden></div></div><div class="pf-doc" data-pf-box="doc" data-p="${esc(d.projectId)}" data-d="${esc(d.id)}"></div></div>`;
  document.body.append(w);document.body.classList.add('memo-open');
  const q=s=>w.querySelector(s),body=q('.memo-body'),title=q('.memo-title'),state=t=>{q('.memo-state').textContent=t};
  const flash=t=>toast(t);
  const bodyText=()=>M().textOf(tidy(body.innerHTML));
  /* 종류 고르기 */
  const drawKind=()=>{const s=q('[data-pjm="kind"]'),l=BASE.map(t=>[t.name,t.emoji]);if(d.tplName&&!l.some(x=>x[0]===d.tplName))l.push([d.tplName,d.icon||'📋']);s.innerHTML=`<option value="">📄 기타 문서</option>`+l.map(([n,e])=>`<option value="${esc(n)}" data-e="${esc(e)}" ${n===d.tplName?'selected':''}>${esc(e)} ${esc(n)}</option>`).join('')};
  /* 아직 끝내지 않은 체크 항목: 체크리스트의 줄, 또는 붙여 넣은 '☐ ' 줄 */
  const checks=()=>{const out=[],N=T2().norm;body.querySelectorAll('ul.mchk>li').forEach(li=>{const c=li.cloneNode(true);c.querySelectorAll('ul,ol').forEach(x=>x.remove());const t=N(c.textContent);if(t&&li.dataset.done!=='1')out.push([t,li])});
   const c=body.cloneNode(true);c.querySelectorAll('ul.mchk').forEach(x=>x.remove());M().textOf(c.innerHTML).split('\n').forEach(s=>{const m=/^\s*[☐□]\s*(.+)$/.exec(s);if(m)out.push([N(m[1]),null])});
   return out};
  let tasks=[],composing=false;
  const drawSend=()=>{const o=q('.pj-send'),l=checks(),have=T2().sentSet(d,tasks),left=[...new Set(l.map(x=>x[0]))].filter(t=>!have.has(t));
   body.querySelectorAll('[data-in]').forEach(e=>{if(!l.some(x=>x[1]===e&&have.has(x[0])))e.removeAttribute('data-in')});l.forEach(([t,e])=>{if(e&&have.has(t)&&!e.dataset.in)e.dataset.in='1'});
   o.hidden=!l.length;o.classList.toggle('done',!left.length);const h=!l.length?'':left.length?`<span>체크 항목 ${left.length}개가 아직 할 일에 없습니다</span><button type="button" data-pj="send">할 일로 보내기</button>`:'<span>✓ 체크 항목이 모두 할 일에 있습니다</span><button type="button" data-pj="gotask">할 일 보기</button>';if(o._h!==h){o.innerHTML=h;o._h=h}return left};
  const loadTasks=async()=>{tasks=await R().all('task');if(w.isConnected)drawSend()};
  /* 템플릿만 넣고 아무것도 적지 않은 새 문서는 저장하지 않음 */
  const written=()=>{const t=title.value.trim();return !!(t&&t!==autoTitle)||bodyText()!==tplText||!!body.querySelector('img')||JSON.stringify(d.budget||null)!==(budBase||'null')};
  function save(){clearTimeout(timer);if(gone||!dirty||(!saved&&!written()))return chain;dirty=false;
   /* 만든 날 뒤에 고치면 하루 한 번, 마지막 시각만 남김 (최근 60일치) */
   if(saved){const now=new Date().toISOString(),t=T2().ds();if(t!==made)d.edits=[...(d.edits||[]).filter(x=>T2().ds(new Date(x))!==t),now].slice(-60)}
   const html=tidy(body.innerHTML),t=title.value.trim(),text=[M().textOf(html),budText(d.budget)].filter(Boolean).join('\n');d={...d,title:t||(M().textOf(html).split('\n').find(x=>x.trim())||'제목 없는 문서').slice(0,60),html,text,tags:M().hashTags(M().textOf(html))};
   const n={...d};chain=chain.then(()=>R().put(n)).then(r=>{d.createdAt=r.createdAt;saved=true;if(!dirty)state('저장됨')}).catch(e=>{dirty=true;state('저장 실패');flash('저장하지 못했습니다. '+(e?.message||''))});return chain}
  const changed=()=>{dirty=true;state('저장 중…');clearTimeout(timer);timer=setTimeout(()=>{if(!composing)drawSend();if(!saved&&!written()){state('새 문서');return}save()},600)};
  async function close(quiet){if(gone)return;await save();if(dirty&&(saved||written())&&!confirm('마지막에 적은 내용을 저장하지 못했습니다. 그래도 닫을까요?'))return;gone=true;w.remove();if(cur===api)cur=null;if(!document.querySelector('.memo-sheet,.pj-sheet'))document.body.classList.remove('memo-open');if(!quiet)window.archiveRefresh?.()}
  /* 예산표 */
  const budSum=()=>{const s=sum(d.budget),g=d.budget.goal||0;q('[data-pjs]').textContent=won(s)+'원';const x=q('[data-pjd]');x.textContent=!g?'목표 금액을 적으면 차이를 계산합니다.':g===s?'목표 금액과 합계가 같습니다.':g>s?`목표 금액이 ${won(g-s)}원 더 많습니다.`:`${won(s-g)}원은 다른 방법으로 마련해야 합니다.`;x.classList.toggle('bad',!!g&&g<s)};
  function drawBud(focus){const o=q('.pj-bud'),b=d.budget;o.hidden=!b;if(!b){o.innerHTML='';return}
   o.innerHTML=`<div class="pj-bh"><b>예산표</b><button type="button" data-pj="budx">표 빼기</button></div>${b.rows.map((r,i)=>`<div class="pj-br"><input data-bn="${i}" maxlength="40" value="${esc(r.n)}" placeholder="항목" aria-label="${i+1}번째 항목" autocomplete="off"><input data-ba="${i}" inputmode="numeric" maxlength="16" value="${r.a?won(r.a):''}" placeholder="0" aria-label="${i+1}번째 금액" autocomplete="off"><span>원</span><button type="button" data-pj="brm" data-i="${i}" aria-label="${i+1}번째 항목 빼기">✕</button></div>`).join('')}
    <button type="button" class="dt-add" data-pj="badd" ${b.rows.length>=40?'disabled':''}>＋ 항목 추가</button>
    <div class="pj-bt"><span>합계</span><b data-pjs></b></div><div class="pj-bt goal"><label for="pjGoal">목표 금액</label><span><input id="pjGoal" inputmode="numeric" maxlength="16" value="${b.goal?won(b.goal):''}" placeholder="0" autocomplete="off">원</span></div><p data-pjd></p>`;budSum();if(focus)q(focus)?.focus()}
  const addBud=()=>{if(d.budget)return;d.budget={rows:COST.map(n=>({n,a:0})),goal:0};drawBud()};
  const image=f=>{if(!f)return;if(f.size>15*1024*1024){flash('사진은 15MB 이하만 넣을 수 있습니다.');return}const img=new Image(),url=URL.createObjectURL(f);img.onerror=()=>{URL.revokeObjectURL(url);flash('이미지를 읽지 못했습니다.')};img.onload=()=>{const k=Math.min(1,1280/Math.max(img.width,img.height)),c=document.createElement('canvas');c.width=Math.max(1,Math.round(img.width*k));c.height=Math.max(1,Math.round(img.height*k));const x=c.getContext('2d');x.fillStyle='#fff';x.fillRect(0,0,c.width,c.height);x.drawImage(img,0,0,c.width,c.height);URL.revokeObjectURL(url);body.focus();document.execCommand('insertHTML',false,`<div><img src="${c.toDataURL('image/jpeg',.82)}" alt="첨부 사진"></div><div><br></div>`);changed()};img.src=url};
  w.addEventListener('mousedown',e=>{if(e.target.closest('.memo-tb button'))e.preventDefault()});
  w.addEventListener('click',async e=>{const b=e.target.closest('[data-pj]');
   if(!b){const li=e.target.closest('ul.mchk>li');if(li&&body.contains(li)&&e.offsetX<26){li.dataset.done=li.dataset.done==='1'?'0':'1';changed()}return}const k=b.dataset.pj;
   if(k==='close')return close();
   if(k==='tpl')return tpl.open(w);
   if(k==='bold'){body.focus();document.execCommand('bold');changed();return}
   if(k==='ul'||k==='chk'){body.focus();document.execCommand('insertUnorderedList');if(k==='chk'){const n=getSelection().anchorNode,ul=(n?.nodeType===1?n:n?.parentElement)?.closest('ul');if(ul){ul.className='mchk';ul.querySelectorAll('li').forEach(li=>li.dataset.done=li.dataset.done||'0')}}changed();return}
   if(k==='send'){const left=drawSend();if(!left.length)return;if(!saved)dirty=true;await save();if(dirty||!saved){flash('문서를 먼저 저장하지 못했습니다. 잠시 후 다시 눌러 주세요.');return}T2().send(d,left,()=>loadTasks());return}
   if(k==='gotask'){T2().setTab(d.projectId,'task');const a=window.archiveArea,same=a?.area==='proj'&&a.item===d.projectId;await close(same?false:true);if(!same&&!gone)return;if(!same&&a){a.item=d.projectId;window.archiveShow?.('proj')}return}
   if(k==='img'){q('input[type=file]').click();return}
   if(k==='bud'){if(!d.budget){addBud();changed()}q('.pj-bud').scrollIntoView({block:'center'});q('[data-ba="0"]')?.focus({preventScroll:true});return}
   if(k==='budx'){if(sum(d.budget)&&!confirm('예산표를 뺄까요? 적은 금액이 지워집니다.'))return;delete d.budget;drawBud();changed();return}
   if(k==='badd'){d.budget.rows.push({n:'',a:0});drawBud(`[data-bn="${d.budget.rows.length-1}"]`);changed();return}
   if(k==='brm'){d.budget.rows.splice(+b.dataset.i,1);drawBud();changed();return}
   if(k==='copy'){const t=[title.value.trim(),plain(),budText(d.budget)].filter(Boolean).join('\n\n');try{await navigator.clipboard.writeText(t);flash('글을 복사했습니다.')}catch{flash('복사하지 못했습니다. 본문을 길게 눌러 복사해 주세요.')}return}
   if(k==='del'){if(saved){if(!confirm(`'${title.value.trim()||'제목 없는 문서'}' 문서를 삭제할까요?\n기록 휴지통에서 30일 안에 복구할 수 있습니다.`))return;clearTimeout(timer);dirty=true;await save();await R().put({...d,deletedAt:new Date().toISOString()});toast('문서를 휴지통으로 옮겼습니다.')}else if(written()&&!confirm('적은 내용을 버리고 닫을까요?'))return;clearTimeout(timer);dirty=false;saved=true;return close()}});
  /* 복사용 글: 체크 · 번호 표시를 살리고, 비어 있는 줄은 뺌 */
  const plain=()=>{const x=document.createElement('div');x.innerHTML=tidy(body.innerHTML);const out=[];for(const n of x.childNodes){if(n.nodeType===3){if(n.textContent.trim())out.push(n.textContent.trim());continue}if(n.tagName==='H3')out.push('\n['+n.textContent.trim()+']');else if(/^[OU]L$/.test(n.tagName))[...n.children].forEach((li,i)=>{const t=li.textContent.trim();if(t)out.push((n.className==='mchk'?(li.dataset.done==='1'?'☑ ':'☐ '):n.tagName==='OL'?`${i+1}. `:'- ')+t)});else{const t=M().textOf(n.outerHTML||'');if(t)out.push(t)}}return out.join('\n').trim()};
  body.addEventListener('compositionstart',()=>{composing=true});body.addEventListener('compositionend',()=>{composing=false;changed()});
  body.addEventListener('input',changed);title.addEventListener('input',changed);
  title.addEventListener('keydown',e=>{if(e.key==='Enter'&&!e.isComposing){e.preventDefault();body.focus()}});
  w.addEventListener('change',e=>{const m=e.target.dataset?.pjm;if(m==='date'){if(!e.target.value)e.target.value=T2().ds();d.workDate=e.target.value;changed();return}if(m==='kind'){d.tplName=e.target.value;d.icon=e.target.selectedOptions[0].dataset.e||'';changed();return}
   if(e.target.type==='file'){image(e.target.files[0]);e.target.value=''}});
  w.addEventListener('input',e=>{const t=e.target;if(t.dataset.bn!=null){d.budget.rows[+t.dataset.bn].n=t.value.trim();changed()}else if(t.dataset.ba!=null){d.budget.rows[+t.dataset.ba].a=num(t.value);budSum();changed()}else if(t.id==='pjGoal'){d.budget.goal=num(t.value);budSum();changed()}});
  w.addEventListener('focusout',e=>{const t=e.target;if(t.dataset?.ba!=null||t.id==='pjGoal'){const n=num(t.value);t.value=n?won(n):''}});
  w.addEventListener('keydown',e=>{if(e.key==='Escape'&&!e.isComposing){e.stopPropagation();close();return}if(e.key==='Enter'&&!e.isComposing&&e.target.closest('.pj-bud')&&e.target.matches('input')){e.preventDefault();const l=[...w.querySelectorAll('.pj-bud input')];l[l.indexOf(e.target)+1]?.focus()}});
  /* projfiles-20270102: 파일을 붙이기 전에 문서를 먼저 저장(새 문서는 파일 이름을 제목으로) */
  const ensureSaved=async name=>{if(!saved){if(!title.value.trim())title.value=String(name).replace(/\.[^.]+$/,'').slice(0,120);tplText='\u0000';dirty=true}await save();return saved&&!dirty};
  const api={w,close,save,id:d.id,ensureSaved};cur=api;window.archiveFiles?.paint();drawBud();drawKind();loadTasks().catch(()=>{});
  tpl.onOpen({sheet:w,body,isNew,changed:()=>{if(saved)changed()},untouched:()=>!!tplText&&bodyText()===tplText&&!body.querySelector('img'),
   setName:(t,was)=>{if(was){const now=title.value.trim();if(!now||now===autoTitle)title.value=autoTitle=t.name;d.tplName=t.name;d.icon=t.emoji||'📋';drawKind();setTimeout(drawSend);tplText=bodyText()}
    if(t.budget&&!d.budget){addBud();if(!saved)budBase=JSON.stringify(d.budget)}else if(was&&!t.budget&&d.budget&&JSON.stringify(d.budget)===budBase){delete d.budget;budBase='';drawBud()}}});
  if(isNew)setTimeout(()=>{if(w.isConnected&&!w.contains(document.activeElement))title.focus()},50);else w.focus({preventScroll:true});return w}
 document.addEventListener('visibilitychange',()=>{if(document.visibilityState==='hidden')cur?.save()});addEventListener('pagehide',()=>cur?.save());
 const tpl=kit.make({SID:'project-templates',KEY:'project',BASE,label:'문서 템플릿',doc:'문서',tip:'고르면 제목과 안내 글이 채워진 새 문서로 시작합니다.',ex:'예: 회의록',exT:'제목 (예: 논의한 내용)',cls:'pj-sheet',noDef:true,groups:G,blank:'📄 빈 문서로 시작',opener:'[data-pdoc-new]',onOpener:b=>{pid=b.dataset.pdocNew},start:()=>open(null,pid)});
 document.addEventListener('click',async e=>{let b;if(!e.target.closest)return;
  if((b=e.target.closest('[data-pdoc-open]'))){e.preventDefault();const r=(await R().all('pdoc')).find(x=>x.id===b.dataset.pdocOpen);if(r)open(r);return}
  if((b=e.target.closest('[data-pdoc-tpl]'))){e.preventDefault();pid=b.dataset.p;const t=BASE.find(x=>x.id===b.dataset.pdocTpl),w=open(null,pid);tpl.put(w,t,false)}});
 window.archiveProjDoc={load,list:()=>docs,open,dropWith,BASE,ensureSaved:async(id,name)=>cur?.id===id?cur.ensureSaved(name):(await R().all('pdoc')).some(x=>x.id===id)};
})();
