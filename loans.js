/* loans-20261226: Library 5단계 — 대출 관리 (추가 창에서 나의 서재에 저장한 책 가져오기 · 도서관 정보 붙여넣기)
   - 단계: 대출 희망(want) → 예약(hold) → 대출 중(out) → 반납 완료(back). 도서 기록의 loan 칸에 저장(새 기록 종류 없음)
   - 옮기기: ⋮⋮ 끌기(휴대폰은 길게 누른 뒤) · 카드 안 버튼 · ⋮⋮에서 ← → 키. 옮긴 뒤 잠시 '되돌리기' 표시
   - loan: stage lib call room url prio / holdDate holdNo holdEnd / from due ext / back / hist[{lib,from,due,back,ext}] */
(()=>{
 const B=window.archiveBooks?.api;if(window.SCRAP_GUEST_MODE||!B||window.archiveLoans)return;
 const {esc,uid,ds,short,num,norm,toast,put,sheet,cover,addDays,diff,okUrl,refresh,C}=B;const A=()=>window.archiveArea;
 const STG=[['want','대출 희망'],['hold','예약'],['out','대출 중'],['back','반납 완료']];
 const DAYS=14,EXT=7;
 const alertDays=()=>{const n=C().set?.loanAlert;return Number.isInteger(n)?n:3};
 const stage=b=>b.own!=='loan'?'':STG.some(s=>s[0]===b.loan?.stage)?b.loan.stage:'out';
 const list=k=>C().books.filter(b=>stage(b)===k);
 const last=l=>(l?.hist||[]).at(-1);
 /* 단계 옮기기: 날짜 · 이력 정리. 옮길 수 없으면 이유를 돌려줌 */
 function shift(b,to){const from=stage(b);if(from===to)return '';const t=ds(),L={...(b.loan||{})},drop=(...k)=>k.forEach(x=>delete L[x]);
  if(to==='back'){if(from!=='out')return '대출 중인 책만 반납할 수 있습니다.';L.back=t;L.hist=[...(L.hist||[]),{lib:L.lib||'',from:L.from||'',due:L.due||'',back:t,ext:L.ext||0}]}
  else if(to==='out'){const h=last(L);if(from==='back'&&h&&h.back===t){L.hist=L.hist.slice(0,-1);L.from=h.from;L.due=h.due;L.ext=h.ext}else{L.from=t;L.due=addDays(t,DAYS);L.ext=0}drop('back','holdDate','holdNo','holdEnd')}
  else{drop('from','due','ext','back');if(to==='hold')L.holdDate=t;else drop('holdDate','holdNo','holdEnd')}
  L.stage=to;b.loan=L;b.own='loan';return ''}
 const dday=b=>{if(!b.loan?.due)return {t:'반납일 미정',c:'blue',n:1e6};const n=diff(b.loan.due,ds());return {n,t:n<0?`연체 ${-n}일`:n===0?'오늘 반납':`D-${n}`,c:n<=alertDays()?'':'ok'}};
 const near=()=>list('out').filter(b=>b.loan?.due&&dday(b).n<=alertDays());
 const total=()=>{const y=String(new Date().getFullYear());return C().books.reduce((a,b)=>a+(b.loan?.hist||[]).filter(h=>String(h.from||h.back).startsWith(y)).length+(stage(b)==='out'&&String(b.loan?.from||'').startsWith(y)?1:0),0)};
 const times=b=>(b.loan?.hist||[]).length+(stage(b)==='out'?1:0);
 const SORT={want:(a,b)=>(a.loan.prio||99)-(b.loan.prio||99)||String(b.updatedAt).localeCompare(String(a.updatedAt)),hold:(a,b)=>String(a.loan.holdDate||'').localeCompare(String(b.loan.holdDate||'')),out:(a,b)=>dday(a).n-dday(b).n,back:(a,b)=>String(b.loan.back||'').localeCompare(String(a.loan.back||''))};
 /* ── 카드 ── */
 function card(b){const s=stage(b),l=b.loan||{},J=(...x)=>x.filter(Boolean).join(' · '),lines=[],bt=[];let bg='';
  if(s==='want'){lines.push(J(l.lib,l.call),l.room);if(l.prio)bg=`<span class="lb-dday blue">우선순위 ${l.prio}</span>`;bt.push(['hold','예약함 →'],['out','대출함'])}
  if(s==='hold'){lines.push(J(l.lib,l.call),J(l.holdDate&&`예약일 ${short(l.holdDate)}`,l.holdEnd&&`만료 ${short(l.holdEnd)}`));const over=l.holdEnd&&l.holdEnd<ds();bg=over?'<span class="lb-dday">예약 만료</span>':l.holdNo?`<span class="lb-dday blue">예약 ${l.holdNo}번</span>`:'';bt.push(['out','대출함 →'],['want','예약 취소'])}
  if(s==='out'){const d=dday(b);lines.push(l.lib,J(l.from&&`대출 ${short(l.from)}`,l.due&&`반납 ${short(l.due)}`),`연장 ${l.ext||0}회`);bg=`<span class="lb-dday ${d.c}">${d.t}</span>`;bt.push(['back','반납함 →'],['ext','연장'])}
  if(s==='back'){lines.push(l.lib,J(l.back&&`반납 ${short(l.back)}`,times(b)&&`대출 ${times(b)}회`));bt.push(['want','다시 대출 희망'])}
  return `<article class="ln-c" data-id="${esc(b.id)}"><button type="button" class="ln-grip" aria-label="${esc(b.title)} 단계 옮기기 (끌거나 ← → 키)">⋮⋮</button><button type="button" class="ln-cv" data-book-open="${esc(b.id)}" aria-label="${esc(b.title)} 상세 열기">${cover(b,'ln')}</button>
   <div class="ln-i"><button type="button" class="ln-t" data-book-open="${esc(b.id)}">${esc(b.title)}</button>${lines.filter(Boolean).map(x=>`<small>${esc(x)}</small>`).join('')}${s==='want'&&okUrl(l.url)?`<a href="${esc(l.url)}" target="_blank" rel="noopener noreferrer">도서 검색 링크 ↗</a>`:''}${bg}</div>
   <div class="ln-a">${bt.map(([k,n],i)=>`<button type="button" class="${i?'':'pri'}" data-ln="${k==='ext'?'ext':'mv'}" data-id="${esc(b.id)}" data-v="${k}">${n}</button>`).join('')}<button type="button" class="ed" data-ln="edit" data-id="${esc(b.id)}" aria-label="${esc(b.title)} 대출 정보 편집">편집</button></div></article>`}
 const ui={more:10,undo:null};let seq=0,wait=false;
 async function viewLoans(v,top){const my=++seq;await window.archiveBooks.load();if(my!==seq||A()?.area!=='library'||A().sub.library!=='loans')return;if(drag){wait=true;return}
  const old=v.querySelector('.ln-cols'),x=old?old.scrollLeft:0,u=ui.undo&&Date.now()<ui.undo.until?ui.undo:null,n=near().length;
  v.innerHTML=top+`<div class="lb-stat ln-stat"><div><small>대출 중</small><b>${list('out').length}권</b></div><div><small>반납 임박 (${alertDays()}일 이내)</small><b class="${n?'hot':''}">${n}권</b></div><div><small>예약</small><b>${list('hold').length}권</b></div><div><small>올해 대출</small><b>${total()}권</b></div></div>
   ${u?`<div class="ln-undo" role="status"><span>${esc(u.msg)}</span>${u.edit?`<button type="button" data-ln="edit" data-id="${esc(u.id)}">날짜 고치기</button>`:''}<button type="button" data-ln="undo">되돌리기</button></div>`:''}
   <div class="ln-cols">${STG.map(([k,nm])=>{const l=list(k).sort(SORT[k]),show=k==='back'?l.slice(0,ui.more):l;return `<section class="ln-col" data-st="${k}" aria-label="${nm}"><div class="ln-h"><b>${nm}</b><span>${l.length}</span></div>${show.map(card).join('')||`<p class="ln-none">${({want:'빌리고 싶은 책을 적어 두세요.',hold:'예약한 책이 없습니다.',out:'빌린 책이 없습니다.',back:'반납한 책이 여기에 쌓입니다.'})[k]}</p>`}${l.length>show.length?`<button type="button" class="ln-add" data-ln="more">${l.length-show.length}권 더 보기</button>`:''}${k==='back'?'':`<button type="button" class="ln-add" data-ln="add" data-v="${k}">＋ ${({want:'희망 도서',hold:'예약 도서',out:'빌린 책'})[k]} 추가</button>`}</section>`}).join('')}</div>
   <p class="ln-help">⋮⋮ 를 끌거나 카드 안 버튼으로 단계를 옮깁니다. 나의 서재에서 보유 형태를 '도서관 대출'로 고른 책은 여기에 자동으로 들어옵니다.</p>`;
  window.archiveLib?.centerTab?.(v);const c=v.querySelector('.ln-cols');c.scrollLeft=x;if(ui.go){const s=c.querySelector(`[data-st="${ui.go}"]`);ui.go='';if(c.scrollWidth>c.clientWidth)c.scrollTo({left:s.offsetLeft-c.offsetLeft,behavior:'smooth'})}}
 async function mv(id,to){await window.archiveBooks.load();const src=C().books.find(b=>b.id===id);if(!src)return;const b=JSON.parse(JSON.stringify(src)),err=shift(b,to);if(err){toast(err);refresh();return}
  if(stage(src)===to)return;if(!await put(b))return;ui.go=to;ui.undo={id,own:src.own,loan:src.loan,until:Date.now()+10000,edit:to==='out'||to==='hold',msg:`'${b.title}' → ${STG.find(s=>s[0]===to)[1]}${to==='out'?` · 반납 ${short(b.loan.due)}`:''}`};
  clearTimeout(ui.t);ui.t=setTimeout(()=>{ui.undo=null;document.querySelector('.ln-undo')?.remove()},10000);refresh()}
 /* ── 창 ── */
 let openS=null;
 const F=(d,k,l,o='')=>`<div class="plan-field"><label for="ln-${k}">${l}</label><input id="ln-${k}" data-i="${k}" autocomplete="off" value="${esc(d[k]||'')}" ${o}></div>`;
 const libs=()=>`<datalist id="lnLibs">${[...new Set(C().books.map(b=>b.loan?.lib).filter(Boolean))].map(x=>`<option value="${esc(x)}">`).join('')}</datalist>`;
 const N='inputmode="numeric" maxlength="3"';
 const stageF=(d,s)=>`${s==='back'?'':window.archiveLoanPaste?.html()||''}${F(d,'lib','도서관','maxlength="60" list="lnLibs" placeholder="예: 강남도서관"')}${libs()}
  ${s==='back'?'':`<div class="lb-two">${F(d,'call','청구기호','maxlength="60" placeholder="예: 325.04 윤83ㅊ"')}${F(d,'room','자료실 위치','maxlength="60" placeholder="예: 종합자료실 2층"')}</div>`}
  ${s==='want'?`${F(d,'url','도서 검색 링크','type="url" maxlength="500" placeholder="https://"')}${F(d,'prio','우선순위 <small>(1이 가장 먼저)</small>',N)}`:''}
  ${s==='hold'?`<div class="lb-two">${F(d,'holdDate','예약일','type="date"')}${F(d,'holdEnd','예약 만료일','type="date"')}</div>${F(d,'holdNo','예약 순번',N)}`:''}
  ${s==='out'?`<div class="lb-two">${F(d,'from','대출일','type="date"')}${F(d,'due','반납 예정일','type="date"')}</div>${F(d,'ext','연장 횟수',N)}`:''}${s==='back'?F(d,'back','반납일','type="date"'):''}`;
 const NUM=['prio','holdNo','ext'];
 function check(d,s,bad){if(d.url&&s==='want'&&!okUrl(d.url)){bad('url','링크는 https:// 로 시작해야 합니다.');return false}
  if(s==='out'&&d.from&&d.due&&d.due<d.from){bad('due','반납 예정일이 대출일보다 빠릅니다.');return false}
  if(s==='hold'&&d.holdDate&&d.holdEnd&&d.holdEnd<d.holdDate){bad('holdEnd','예약 만료일이 예약일보다 빠릅니다.');return false}return true}
 /* 공용 창 틀 */
 function modal(title,html,act,small){const s=sheet(title,small?'small':'');openS=s;const w=s.w,d={get(){const o={};w.querySelectorAll('[data-i]').forEach(i=>o[i.dataset.i]=NUM.includes(i.dataset.i)?num(i.value):i.value.trim());return o}};let base='',busy=false,ps=null;
  const close=()=>{s.close();openS=null},safe=()=>{if(JSON.stringify(d.get())!==base&&!confirm('저장하지 않은 내용이 있습니다. 닫을까요?'))return;close()},bad=(k,m)=>{w.querySelector(`[data-i="${k}"]`)?.focus();toast(m)};
  const draw=h=>{w.innerHTML=`<div class="lb-spanel ${small?'':'bn-sheet'}"><div class="lb-stop"><button type="button" class="memo-x" data-g="close" aria-label="닫기">✕</button><b>${title}</b><span></span></div>${h}</div>`;ps?.again()};draw(html);base=JSON.stringify(d.get());ps=window.archiveLoanPaste?.bind(w,{esc,keep:title==='대출 정보'});
  w.addEventListener('keydown',e=>{if(e.key==='Escape'){e.stopPropagation();safe()}else if(e.key==='Enter'&&e.target.matches('input')&&!e.isComposing)e.preventDefault()});
  w.addEventListener('click',async e=>{const t=e.target.closest('[data-g]');if(!t||busy)return;if(t.dataset.g==='close'){safe();return}busy=true;try{await act(t.dataset.g,{w,d,close,bad,t,draw})}finally{busy=false}});return {w,d}}
 async function edit(id){if(openS)return;await window.archiveBooks.load();if(openS)return;const src=C().books.find(b=>b.id===id);if(!src)return;const s=stage(src);if(!s)return;
  modal('대출 정보',`<p class="ln-bk"><b>${esc(src.title)}</b><span class="lb-badge">${STG.find(x=>x[0]===s)[1]}</span></p>${stageF(src.loan||{},s)}<div class="lb-sfoot"><button type="button" class="btn danger" data-g="out">대출 관리에서 빼기</button><button type="button" class="btn primary" data-g="save">저장</button></div>`,async(k,{d,close,bad})=>{
   if(k==='out'){if(!confirm(`'${src.title}'을(를) 대출 관리에서 뺄까요?\n책은 나의 서재에 그대로 남고, 보유 형태만 비워집니다.`))return;if(await put({...src,own:'',loan:{...(src.loan||{}),stage:''}})){close();toast('대출 관리에서 뺐습니다.');refresh()}return}
   const o=d.get();if(!check(o,s,bad))return;const L={...(src.loan||{}),...o,stage:s};
   if(s==='back'&&L.hist?.length&&o.back){L.hist=L.hist.map((h,i)=>i===L.hist.length-1?{...h,lib:o.lib||h.lib,back:o.back}:h)}
   if(await put({...src,loan:L})){close();toast('저장했습니다.');refresh()}})}
 async function ext(id){if(openS)return;await window.archiveBooks.load();const src=C().books.find(b=>b.id===id);if(!src||openS)return;const cur=src.loan?.due||ds();
  modal('반납일 연장',`<p class="ln-bk"><b>${esc(src.title)}</b></p>${F({due:addDays(cur,EXT)},'due',`새 반납 예정일 <small>(지금 ${short(cur)}, ${EXT}일 뒤로 맞춰 두었습니다)</small>`,'type="date"')}<div class="lb-sfoot"><button type="button" class="btn primary" data-g="save">연장하기</button></div>`,async(k,{d,close,bad})=>{
   const v=d.get().due;if(!v||v<=cur){bad('due','지금 반납일보다 뒤 날짜를 골라 주세요.');return}if(await put({...src,loan:{...(src.loan||{}),stage:'out',due:v,ext:(src.loan?.ext||0)+1}})){close();toast(`${short(v)}까지 연장했습니다.`);refresh()}},true)}
 async function add(st='want'){if(openS)return;await window.archiveBooks.load();if(openS)return;let pick=null,s=st,pq='';
  /* 나의 서재에서 가져오기: 저장한 책을 바로 보여 줌. 이미 대출 희망 · 예약 · 대출 중인 책은 아래쪽에 단계 표시만 */
  const MAX=30,busyS=b=>{const g=stage(b);return g&&g!=='back'?STG.find(x=>x[0]===g)[1]:''};
  const info=b=>[b.publisher,(b.pubDate||'').slice(0,4),b.pages?b.pages+'쪽':''].filter(Boolean).join(' · ');
  const rows=()=>{const q=norm(pq),l=C().books.filter(b=>!q||norm([b.title,b.subtitle,b.author,b.publisher,b.isbn].filter(Boolean).join(' ')).includes(q)).sort((a,b)=>!!busyS(a)-!!busyS(b)||String(b.updatedAt||'').localeCompare(String(a.updatedAt||'')));
   if(!l.length)return `<p class="bq-msg" role="status">'${esc(pq.trim())}'에 맞는 책이 나의 서재에 없습니다. 아래에 직접 적어 주세요.</p>`;
   return `<div class="bq-list ln-take">${l.slice(0,MAX).map(b=>{const g=busyS(b);return `<button type="button" class="bq-row" data-g="take" data-v="${esc(b.id)}" ${g?'disabled':''}>${cover(b,'xs')}<span class="t"><b>${esc(b.title)}</b><small>${esc(b.author||'저자 정보 없음')}</small>${info(b)?`<small>${esc(info(b))}</small>`:''}</span>${g?`<span class="lb-badge">${g}</span>`:''}</button>`}).join('')}</div>${l.length>MAX?`<p class="bq-src">${l.length}권 중 ${MAX}권을 보여 줍니다. 제목이나 저자로 찾아 보세요.</p>`:''}`};
  const shelf=()=>C().books.length?`<div class="bq-box"><label for="lnPq">나의 서재에서 가져오기 <small>(${C().books.length}권)</small></label><div class="bq-in"><input id="lnPq" type="search" autocomplete="off" maxlength="60" placeholder="제목, 저자, ISBN으로 찾기" value="${esc(pq)}"></div><div id="lnShelf">${rows()}</div></div>`:'';
  const link=(b,o,x)=>{if(!b)return;pick=b;const L=b.loan||{},v={lib:o.lib||L.lib,call:o.call||L.call,room:o.room||L.room,url:o.url||L.url,prio:o.prio||L.prio};
   for(const k of ['from','due','holdDate','holdEnd','holdNo'])if(o[k])v[k]=o[k];x.draw(html(v));m.w.querySelector('.lb-spanel').scrollTop=0;m.w.querySelector('[data-g="unpick"]')?.focus({preventScroll:true})};
  const nm=()=>STG.find(x=>x[0]===s)[1];
  const init=()=>{const b={own:'',loan:{}};shift(b,s);return b.loan};
  const html=o=>`<div class="plan-field"><label>단계</label><div class="plan-chips">${STG.slice(0,3).map(([k,n])=>`<button type="button" data-g="st" data-v="${k}" class="${s===k?'on':''}" aria-pressed="${s===k}">${n}</button>`).join('')}</div></div>
   ${pick?`<div class="ln-pk">${cover(pick,'xs')}<span class="t"><b>${esc(pick.title)}</b>${[pick.author,info(pick),pick.isbn&&'ISBN '+pick.isbn].filter(Boolean).map(t=>`<small>${esc(t)}</small>`).join('')}</span><button type="button" class="btn" data-g="unpick">다른 책</button></div>`:`${shelf()}<div class="lb-two">${F(o,'title',`${C().books.length?'직접 적기 — ':''}책 제목 <small>(필수)</small>`,'maxlength="200"')}${F(o,'author','저자','maxlength="120"')}</div><div id="lnHits"></div>`}${stageF({...init(),...o},s)}<div class="lb-sfoot"><button type="button" class="btn primary" data-g="save">추가</button></div>`;
  const m=modal('대출 도서 추가',html({}),async(k,x)=>{const o=x.d.get();
   if(k==='st'){s=x.t.dataset.v;const keep={title:o.title,author:o.author,lib:o.lib,call:o.call,room:o.room};x.draw(html(keep));hits();return}
   if(k==='pick'||k==='take'){link(C().books.find(b=>b.id===x.t.dataset.v),o,x);return}
   if(k==='unpick'){pick=null;x.draw(html(o));return}
   if(!pick&&!o.title){x.bad('title','책 제목을 적어 주세요.');return}if(!check(o,s,x.bad))return;
   if(!pick&&C().books.some(b=>norm(b.title)===norm(o.title)&&norm(b.author)===norm(o.author))&&!confirm('같은 제목과 저자의 책이 이미 서재에 있습니다. 그래도 새로 추가할까요?\n(서재의 책을 쓰려면 취소한 뒤 아래 목록에서 고르세요)'))return;
   const {title,author,...L}=o,b=pick?JSON.parse(JSON.stringify(pick)):{id:uid(),type:'book',title,author,status:'want',cat:'',tags:[],cols:[],links:[],pages:0,page:0};shift(b,s);b.own='loan';b.loan={...b.loan,...L,stage:s};
   if(await put(b)){x.close();toast(`${nm()}에 추가했습니다.`);ui.go=s;refresh()}});
  function hits(){const t=m.w.querySelector('#ln-title'),box=m.w.querySelector('#lnHits');if(!t||!box)return;const q=norm(t.value);const l=q?C().books.filter(b=>(!stage(b)||stage(b)==='back')&&norm(b.title+' '+b.author).includes(q)).slice(0,4):[];
   box.innerHTML=l.length?`<div class="kw"><em>나의 서재에 있는 책 — 누르면 그 책을 옮깁니다</em>${l.map(b=>`<button type="button" data-g="pick" data-v="${esc(b.id)}"><b>${esc(b.title)}</b> ${esc(b.author||'')}</button>`).join('')}</div>`:''}
  m.w.addEventListener('input',e=>{if(e.target.id==='ln-title')hits();else if(e.target.id==='lnPq'){pq=e.target.value;m.w.querySelector('#lnShelf').innerHTML=rows()}});if(matchMedia('(hover:hover)').matches)setTimeout(()=>(m.w.querySelector('#lnPq')||m.w.querySelector('#ln-title'))?.focus(),40)}
 /* ── 끌어서 옮기기 ── */
 let drag=null,press=null;const unpress=()=>{if(press){clearTimeout(press.t);press=null}};
 function begin(c,x,y,id){const r=c.getBoundingClientRect(),g=c.cloneNode(true);g.classList.add('ln-ghost');g.style.width=r.width+'px';document.body.append(g);c.classList.add('ln-from');c.closest('.ln-cols').classList.add('dragging');drag={c,g,id,x,y,dx:x-r.left,dy:y-r.top,to:null};move();tick()}
 function move(){const d=drag;d.g.style.transform=`translate(${d.x-d.dx}px,${d.y-d.dy}px) rotate(-1deg)`;let col=null,best=1e9;
  /* 태블릿은 2×2 배치라 위아래도 구분: 가로로 겹치는 칸 가운데 세로로 가장 가까운 칸 */
  document.querySelectorAll('.ln-col').forEach(k=>{const r=k.getBoundingClientRect();if(d.x<r.left-6||d.x>r.right+6)return;const v=Math.max(r.top-d.y,d.y-r.bottom,0);if(v<best){best=v;col=k}});
  if(col!==d.to){d.to?.classList.remove('over');d.to=col;if(col&&col!==d.c.closest('.ln-col'))col.classList.add('over')}}
 function tick(){if(!drag)return;const box=document.querySelector('.ln-cols');if(box){const r=box.getBoundingClientRect(),v=drag.x<r.left+44?-9:drag.x>r.right-44?9:0;if(v&&box.scrollWidth>box.clientWidth){box.scrollLeft+=v;move()}}const e=drag.y<70?-8:drag.y>innerHeight-110?8:0;if(e)scrollBy(0,e);requestAnimationFrame(tick)}
 function end(ok){unpress();if(!drag)return;const {c,g,to}=drag,from=c.closest('.ln-col');drag=null;g.remove();c.classList.remove('ln-from');document.querySelectorAll('.ln-col.over').forEach(x=>x.classList.remove('over'));document.querySelector('.ln-cols')?.classList.remove('dragging');
  if(ok&&to&&from&&to!==from)mv(c.dataset.id,to.dataset.st);else if(wait)refresh();wait=false}
 document.addEventListener('pointerdown',e=>{const g=e.target.closest?.('.ln-grip');if(!g||drag||(e.pointerType==='mouse'&&e.button!==0))return;const c=g.closest('.ln-c'),{clientX:x,clientY:y,pointerId:id}=e;
  if(e.pointerType==='touch'){unpress();press={x,y,id,t:setTimeout(()=>{press=null;navigator.vibrate?.(12);if(c.isConnected)begin(c,x,y,id)},350)}}else{e.preventDefault();g.focus({preventScroll:true});begin(c,x,y,id)}});
 addEventListener('pointermove',e=>{if(press&&e.pointerId===press.id&&Math.hypot(e.clientX-press.x,e.clientY-press.y)>8)unpress();if(drag&&e.pointerId===drag.id){drag.x=e.clientX;drag.y=e.clientY;move()}});
 addEventListener('pointerup',e=>{if(press&&e.pointerId===press.id)unpress();if(drag&&e.pointerId===drag.id)end(true)});
 addEventListener('pointercancel',e=>{if(press&&e.pointerId===press.id)unpress();if(drag&&e.pointerId===drag.id)end(false)});
 document.addEventListener('touchmove',e=>{if(drag&&e.cancelable)e.preventDefault()},{passive:false});
 document.addEventListener('contextmenu',e=>{if(e.target.closest?.('.ln-grip'))e.preventDefault()});
 document.addEventListener('keydown',e=>{if(e.key==='Escape'&&drag){end(false);return}const g=e.target.closest?.('.ln-grip');if(!g||drag||!['ArrowLeft','ArrowRight'].includes(e.key))return;e.preventDefault();const c=g.closest('.ln-c'),i=STG.findIndex(s=>s[0]===c.closest('.ln-col').dataset.st)+(e.key==='ArrowRight'?1:-1);if(STG[i])mv(c.dataset.id,STG[i][0])});
 document.addEventListener('click',async e=>{const t=e.target.closest?.('[data-ln]');if(!t||t.closest('.ln-ghost'))return;const k=t.dataset.ln,id=t.dataset.id;
  if(k==='mv')mv(id,t.dataset.v);else if(k==='ext')ext(id);else if(k==='edit')edit(id);else if(k==='add')add(t.dataset.v||'want');else if(k==='more'){ui.more+=20;refresh()}
  else if(k==='undo'&&ui.undo){const u=ui.undo;ui.undo=null;clearTimeout(ui.t);await window.archiveBooks.load();const b=C().books.find(x=>x.id===u.id);if(b&&await put({...b,own:u.own,loan:u.loan})){toast('되돌렸습니다.');refresh()}}});
 window.archiveLoans={viewLoans,stage,shift,list,dday,near,STG,add:()=>add('want'),stageName:b=>STG.find(s=>s[0]===stage(b))?.[1]||''};
})();
