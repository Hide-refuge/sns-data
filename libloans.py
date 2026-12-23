# Library 5단계(대출 관리 · 독서 홈) 적용 스크립트 — 저장소 맨 위 폴더에서: python3 libloans.py
# 고치는 파일: areas.js, library.js, books.js, books.css, notes.js, index.html / 새 파일: loans.js, dash.js, loans.css
import hashlib, os, sys
md = lambda b: hashlib.md5(b).hexdigest()
BEFORE = {'areas.js': '83760afe604a8e1f69c30f33a021d653', 'library.js': '14da873ce8e013525008760ccabd3186', 'notes.js': '6f63634a51af35b5d7152f352b16f3c8', 'books.js': '92f519e64644760c3ab9ada26f2e3953', 'books.css': 'ee34f1f01599e154b3ff6d389cdfd9cf', 'index.html': 'a6343bb9191304f77102f8e02c1e1823'}
AFTER = {'areas.js': 'd7da6b7871753592eae85633d8b89798', 'library.js': 'adbdefd58fcbf880eb9faf40bbfba248', 'notes.js': '227e01c079c372f3f2160c1836b1a5ad', 'books.js': '0d8cef5ed9f90b5f6d3b7e04aeb97c41', 'books.css': 'ac38c0cf47350def7cabbc8b8e3a0e15', 'index.html': '2f63d57c4a0c4622ac56a79003f5c129', 'loans.js': 'd38de62a92f20eabd74cf56a5b38d8bc', 'dash.js': '312d5a445a057ac962865dbdd88f3c5c', 'loans.css': 'ddab8d0e9bfc05e119f500c69b9ee04b'}
EDITS = [('areas.js', 'const K=window.archiveKnow;if(K&&', "if(st.area==='library'&&st.sub.library==='loans'&&window.archiveLoans){window.archiveLoans.add();return}const K=window.archiveKnow;if(K&&"), ('library.js', "  if(T[0]==='knowledge'&&window.archiveKnow)", "  if(T[0]==='home'&&window.archiveDash)return window.archiveDash.viewDash(v,top);\n  if(T[0]==='loans'&&window.archiveLoans)return window.archiveLoans.viewLoans(v,top);\n  if(T[0]==='knowledge'&&window.archiveKnow)"), ('notes.js', 'window.archiveNotes={plain,', 'window.archiveNotes={plain,sheet:noteSheet,'), ('books.js', 'api:{linkList,', 'api:{linkList,cover,bar,pct,isReading,addDays,diff,ownName,'), ('books.js', "const loanTag=b=>{if(b.own!=='loan'||b.loan?.back)return '';", 'const loanTag=b=>{const s=b.own!==\'loan\'?\'\':b.loan?.stage||\'out\';if(!s||s===\'want\'||s===\'back\')return \'\';if(s===\'hold\')return \'<span class="lb-badge lib">예약</span>\';'), ('books.js', 'const loan=b.own===\'loan\'&&(b.loan?.lib||b.loan?.due)?`<div class="lb-loan">${loanTag(b)}<span>${esc([b.loan.lib,b.loan.from&&`대출 ${short(b.loan.from)}`,b.loan.due&&`반납 예정 ${short(b.loan.due)}`].filter(Boolean).join(\' · \'))}</span></div>`:\'\';', 'const ln=b.loan||{},loan=b.own===\'loan\'?`<div class="lb-loan">${loanTag(b)||`<span class="lb-badge">${window.archiveLoans?.stageName(b)||\'대출\'}</span>`}<span>${esc([ln.lib,ln.call,ln.room,ln.holdDate&&`예약 ${short(ln.holdDate)}`,ln.from&&`대출 ${short(ln.from)}`,ln.back?`반납 ${short(ln.back)}`:ln.due&&`반납 예정 ${short(ln.due)}`].filter(Boolean).join(\' · \'))}</span><button type="button" data-ln="edit" data-id="${esc(id)}">대출 정보</button></div>`:\'\';'), ('books.js', '`<div class="lb-loanbox">${L(\'lib\',\'도서관\',\'maxlength="60" placeholder="예: 강남도서관"\')}<div class="lb-two">${L(\'from\',\'대출일\',\'type="date"\')}${L(\'due\',\'반납 예정일\',\'type="date"\')}</div></div>`', '`<div class="lb-loanbox">${window.archiveLoans?`<div class="plan-field ln-stg"><label>대출 단계</label>${chips(\'lstage\',window.archiveLoans.STG,b.loan?.stage||\'out\')}</div></div>`:\'\'}${L(\'lib\',\'도서관\',\'maxlength="60" placeholder="예: 강남도서관"\')}${(b.loan?.stage||\'out\')===\'out\'?`<div class="lb-two">${L(\'from\',\'대출일\',\'type="date"\')}${L(\'due\',\'반납 예정일\',\'type="date"\')}</div>`:\'\'}</div>`'), ('books.js', "if(v==='loan'&&!b.loan?.from){b.loan={...(b.loan||{}),from:ds(),due:b.loan?.due||addDays(ds(),14)}}draw();return}", "if(v==='loan'&&!b.loan?.stage&&!b.loan?.from){b.loan={...(b.loan||{}),stage:'out',from:ds(),due:b.loan?.due||addDays(ds(),14)}}draw();return}\n   if(k==='lstage'){const m=window.archiveLoans.shift(b,v);if(m)toast(m);draw();return}"), ('books.css', '.lb-loan{display:flex;', '.lb-loan button{border:0;background:none;min-height:32px;padding:0;font:inherit;font-size:13px;font-weight:600;color:#1E50E6}\n.lb-loan{display:flex;'), ('index.html', 'href="./books.css?v=books-20261223"', 'href="./books.css?v=loans-20261223"'), ('index.html', '<script src="./library.js?v=know-20261223"></script>', '<script src="./library.js?v=loans-20261223"></script>'), ('index.html', '<script src="./books.js?v=know-20261223"></script>', '<script src="./books.js?v=loans-20261223"></script>'), ('index.html', '<script src="./notes.js?v=know-20261223"></script>', '<script src="./notes.js?v=loans-20261223"></script>'), ('index.html', '<script src="./areas.js?v=know-20261223"></script>', '<link rel="stylesheet" href="./loans.css?v=loans-20261223"><script src="./loans.js?v=loans-20261223"></script><script src="./dash.js?v=loans-20261223"></script><script src="./areas.js?v=loans-20261223"></script>')]
NEW = {'loans.js': r'''/* loans-20261223: Library 5단계 — 대출 관리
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
 const stageF=(d,s)=>`${F(d,'lib','도서관','maxlength="60" list="lnLibs" placeholder="예: 강남도서관"')}${libs()}
  ${s==='back'?'':`<div class="lb-two">${F(d,'call','청구기호','maxlength="60" placeholder="예: 325.04 윤83ㅊ"')}${F(d,'room','자료실 위치','maxlength="60" placeholder="예: 종합자료실 2층"')}</div>`}
  ${s==='want'?`${F(d,'url','도서 검색 링크','type="url" maxlength="500" placeholder="https://"')}${F(d,'prio','우선순위 <small>(1이 가장 먼저)</small>',N)}`:''}
  ${s==='hold'?`<div class="lb-two">${F(d,'holdDate','예약일','type="date"')}${F(d,'holdEnd','예약 만료일','type="date"')}</div>${F(d,'holdNo','예약 순번',N)}`:''}
  ${s==='out'?`<div class="lb-two">${F(d,'from','대출일','type="date"')}${F(d,'due','반납 예정일','type="date"')}</div>${F(d,'ext','연장 횟수',N)}`:''}${s==='back'?F(d,'back','반납일','type="date"'):''}`;
 const NUM=['prio','holdNo','ext'];
 function check(d,s,bad){if(d.url&&s==='want'&&!okUrl(d.url)){bad('url','링크는 https:// 로 시작해야 합니다.');return false}
  if(s==='out'&&d.from&&d.due&&d.due<d.from){bad('due','반납 예정일이 대출일보다 빠릅니다.');return false}
  if(s==='hold'&&d.holdDate&&d.holdEnd&&d.holdEnd<d.holdDate){bad('holdEnd','예약 만료일이 예약일보다 빠릅니다.');return false}return true}
 /* 공용 창 틀 */
 function modal(title,html,act,small){const s=sheet(title,small?'small':'');openS=s;const w=s.w,d={get(){const o={};w.querySelectorAll('[data-i]').forEach(i=>o[i.dataset.i]=NUM.includes(i.dataset.i)?num(i.value):i.value.trim());return o}};let base='',busy=false;
  const close=()=>{s.close();openS=null},safe=()=>{if(JSON.stringify(d.get())!==base&&!confirm('저장하지 않은 내용이 있습니다. 닫을까요?'))return;close()},bad=(k,m)=>{w.querySelector(`[data-i="${k}"]`)?.focus();toast(m)};
  const draw=h=>{w.innerHTML=`<div class="lb-spanel ${small?'':'bn-sheet'}"><div class="lb-stop"><button type="button" class="memo-x" data-g="close" aria-label="닫기">✕</button><b>${title}</b><span></span></div>${h}</div>`};draw(html);base=JSON.stringify(d.get());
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
 async function add(st='want'){if(openS)return;await window.archiveBooks.load();if(openS)return;let pick=null,s=st;const nm=()=>STG.find(x=>x[0]===s)[1];
  const init=()=>{const b={own:'',loan:{}};shift(b,s);return b.loan};
  const html=o=>`<div class="plan-field"><label>단계</label><div class="plan-chips">${STG.slice(0,3).map(([k,n])=>`<button type="button" data-g="st" data-v="${k}" class="${s===k?'on':''}" aria-pressed="${s===k}">${n}</button>`).join('')}</div></div>
   ${pick?`<p class="ln-bk"><b>${esc(pick.title)}</b><button type="button" class="btn" data-g="unpick">다른 책</button></p>`:`<div class="lb-two">${F(o,'title','책 제목 <small>(필수)</small>','maxlength="200"')}${F(o,'author','저자','maxlength="120"')}</div><div id="lnHits"></div>`}${stageF({...init(),...o},s)}<div class="lb-sfoot"><button type="button" class="btn primary" data-g="save">추가</button></div>`;
  const m=modal('대출 도서 추가',html({}),async(k,x)=>{const o=x.d.get();
   if(k==='st'){s=x.t.dataset.v;const keep={title:o.title,author:o.author,lib:o.lib,call:o.call,room:o.room};x.draw(html(keep));hits();return}
   if(k==='pick'){pick=C().books.find(b=>b.id===x.t.dataset.v);x.draw(html({...(pick.loan||{}),lib:o.lib||pick.loan?.lib,from:o.from,due:o.due}));return}
   if(k==='unpick'){pick=null;x.draw(html(o));return}
   if(!pick&&!o.title){x.bad('title','책 제목을 적어 주세요.');return}if(!check(o,s,x.bad))return;
   if(!pick&&C().books.some(b=>norm(b.title)===norm(o.title)&&norm(b.author)===norm(o.author))&&!confirm('같은 제목과 저자의 책이 이미 서재에 있습니다. 그래도 새로 추가할까요?\n(서재의 책을 쓰려면 취소한 뒤 아래 목록에서 고르세요)'))return;
   const {title,author,...L}=o,b=pick?JSON.parse(JSON.stringify(pick)):{id:uid(),type:'book',title,author,status:'want',cat:'',tags:[],cols:[],links:[],pages:0,page:0};shift(b,s);b.own='loan';b.loan={...b.loan,...L,stage:s};
   if(await put(b)){x.close();toast(`${nm()}에 추가했습니다.`);ui.go=s;refresh()}});
  function hits(){const t=m.w.querySelector('#ln-title'),box=m.w.querySelector('#lnHits');if(!t||!box)return;const q=norm(t.value);const l=q?C().books.filter(b=>(!stage(b)||stage(b)==='back')&&norm(b.title+' '+b.author).includes(q)).slice(0,4):[];
   box.innerHTML=l.length?`<div class="kw"><em>나의 서재에 있는 책 — 누르면 그 책을 옮깁니다</em>${l.map(b=>`<button type="button" data-g="pick" data-v="${esc(b.id)}"><b>${esc(b.title)}</b> ${esc(b.author||'')}</button>`).join('')}</div>`:''}
  m.w.addEventListener('input',e=>{if(e.target.id==='ln-title')hits()});if(matchMedia('(hover:hover)').matches)setTimeout(()=>m.w.querySelector('#ln-title')?.focus(),40)}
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
''', 'dash.js': r'''/* dash-20261223: Library 5단계 — 독서 홈
   - 지금 읽는 책 · 독서 목표 · 대출 알림 · 오늘의 문장 · 최근 활동 · 독서 캘린더 · 빠른 메뉴
   - 새로 저장하는 값은 목표 권수뿐(lib-settings의 goalY · goalM). 나머지는 도서 · 독서 노트 · 지식 보관함에서 계산 */
(()=>{
 const B=window.archiveBooks?.api;if(window.SCRAP_GUEST_MODE||!B||window.archiveDash)return;
 const {esc,ds,short,num,toast,sheet,cover,colorOf,bar,pct,isReading,addDays,diff,ownName,refresh,C}=B;const A=()=>window.archiveArea;
 const goal=()=>{const s=C().set||{};return {y:Number.isInteger(s.goalY)?s.goalY:24,m:Number.isInteger(s.goalM)?s.goalM:3}};
 /* 완독 목록: 지금 완독 + 재독 전 완독 기록 */
 const finishes=()=>C().books.flatMap(b=>[...(b.reads||[]).filter(r=>r.end).map(r=>({b,end:r.end})),...(b.status==='done'&&b.end?[{b,end:b.end}]:[])]);
 /* 날짜별 읽은 양 */
 function days(){const m=new Map();for(const n of C().notes){const d=m.get(n.date)||{min:0,pg:0,n:0};d.min+=n.min||0;d.pg+=n.to&&n.from&&n.to>n.from?n.to-n.from:0;d.n++;m.set(n.date,d)}return m}
 const level=d=>{if(!d)return 0;const v=Math.max(d.min,d.pg);return v>=60?4:v>=40?3:v>=20?2:1};
 function streak(m){let t=ds();if(!m.has(t))t=addDays(t,-1);let n=0;while(m.has(t)){n++;t=addDays(t,-1)}return n}
 const quote=()=>{const all=window.archiveKnow?.items('quote')||[];if(!all.length)return null;const fav=all.filter(q=>q.fav),l=(fav.length?fav:all).sort((a,b)=>a.key<b.key?-1:1);return l[Math.abs(diff(ds(),'2026-01-01'))%l.length]};
 /* 이번 달 목표까지: 읽는 중인 책의 남은 쪽수로 계산 */
 function advice(left,days){if(left<=0)return '이번 달 목표를 달성했습니다 🎉';const l=C().books.filter(b=>isReading(b)&&b.pages).map(b=>b.pages-(b.page||0)).filter(x=>x>0).sort((a,b)=>a-b);
  const d=days===1?'오늘이 마지막 날':`남은 ${days}일`;if(l.length<left)return `${d} · ${left}권 더 읽으면 달성`;return `${d} · 하루 ${Math.ceil(l.slice(0,left).reduce((a,b)=>a+b,0)/days)}쪽이면 달성`}
 const H=(t,s)=>`<div class="lb-h2"><b>${t}</b>${s}</div>`;
 const go=(a,n)=>`<button type="button" class="dh-go" data-area="library/${a}">${n} →</button>`;
 function activity(){const N=window.archiveNotes,o=[];const add=(b,t,d,at)=>o.push({b,t,d,at});
  for(const n of C().notes){const b=C().books.find(x=>x.id===n.bookId);if(b)add(b,['독서 기록',n.to?(n.from&&n.from<n.to?`p.${n.from} – ${n.to}`:`p.${n.to}`):n.chapter,n.min&&N.dur(n.min),n.quotes?.length&&`문장 ${n.quotes.length}개`].filter(Boolean).join(' · '),n.date,n.createdAt)}
  for(const i of C().items)if(i.kind==='quote'){const b=C().books.find(x=>x.id===i.bookId);if(b)add(b,'문장 수집',i.date||'',i.createdAt)}
  for(const f of finishes())add(f.b,`완독${f.b.after?.review?' · 독후감':''}`,f.end,f.b.updatedAt);
  return o.sort((a,b)=>String(b.d).localeCompare(String(a.d))||String(b.at||'').localeCompare(String(a.at||''))).slice(0,6)}
 const when=d=>{const n=diff(ds(),d);return n===0?'오늘':n===1?'어제':short(d)};
 let seq=0;
 async function viewDash(v,top){const my=++seq;await window.archiveBooks.load();if(my!==seq||A()?.area!=='library'||A().sub.library!=='home')return;
  const L=window.archiveLoans,t=ds(),now=new Date(),y=t.slice(0,4),ym=t.slice(0,7),g=goal(),f=finishes(),fy=f.filter(x=>x.end.startsWith(y)).length,fm=f.filter(x=>x.end.startsWith(ym)).length,left=new Date(now.getFullYear(),now.getMonth()+1,0).getDate()-now.getDate()+1;
  const rd=C().books.filter(isReading).sort((a,b)=>pct(b)-pct(a)||String(b.updatedAt).localeCompare(String(a.updatedAt))),q=quote(),qb=q&&C().books.find(b=>b.id===q.bookId),m=days(),yp=g.y?Math.min(100,Math.round(fy/g.y*100)):0;
  const out=L?L.list('out').sort((a,b)=>L.dday(a).n-L.dday(b).n):[],hold=L?L.list('hold'):[],al=[...out.map(b=>({b,c:L.dday(b).c,t:L.dday(b).t,m:b.loan?.due?short(b.loan.due):''})),...hold.map(b=>({b,c:'blue',t:b.loan.holdNo?`예약 ${b.loan.holdNo}번`:'예약',m:b.loan.lib||''}))],act=activity();
  const sx=v.querySelector('.dh-read')?.scrollLeft||0;let grass='';for(let i=62;i>=0;i--){const d=addDays(t,-i),x=m.get(d),lv=level(x);grass+=`<i class="${lv?'l'+lv:''}" title="${short(d)}${x?` · ${[x.min&&window.archiveNotes.dur(x.min),x.pg&&x.pg+'쪽'].filter(Boolean).join(' · ')||'기록 '+x.n+'개'}`:''}"></i>`}
  const mon=[...m.keys()].filter(d=>d.startsWith(ym)).length;
  v.innerHTML=top+`<section class="panel dh">${H(`지금 읽는 책 <em>${rd.length}</em>`,rd.length?'<span>진행률 순 · 표지를 누르면 도서 상세</span>':'')}${rd.length?`<div class="dh-read">${rd.map(b=>`<div class="dh-b"><button type="button" class="ln-cv" data-book-open="${esc(b.id)}" aria-label="${esc(b.title)} 상세 열기">${cover(b,'dh')}</button><div><button type="button" class="ln-t" data-book-open="${esc(b.id)}">${esc(b.title)}</button><small>${esc([b.author,ownName(b.own)].filter(Boolean).join(' · '))}</small>${b.pages?`${bar(pct(b))}<div class="lb-pct"><span>${pct(b)}%</span><span>${b.page||0} / ${b.pages}p</span></div>`:''}<button type="button" class="dh-rec" data-bn="new" data-v="${esc(b.id)}">＋ 오늘 기록</button></div></div>`).join('')}</div>`:`<div class="dh-none"><p>${C().books.length?"읽는 중인 책이 없습니다. 서재에서 책을 골라 첫 기록을 남기면 여기에 나옵니다.":'첫 책을 등록하면 여기에서 진행률을 볼 수 있습니다.'}</p>${C().books.length?go('shelf','나의 서재'):'<button type="button" class="btn primary" data-lbk="add">＋ 도서 추가</button>'}</div>`}</section>
  <div class="dh-3"><section class="panel dh">${H('독서 목표',`<button type="button" class="dh-go" data-dh="goal">목표 바꾸기</button>`)}<div class="dh-goal"><div class="dh-ring" style="--p:${yp}%" role="img" aria-label="올해 ${fy}권 완독, 목표 ${g.y}권"><div><b>${fy}</b><small>/ ${g.y||'–'}권</small></div></div><div><p>${y}년 달성률 <b>${g.y?yp+'%':'목표 없음'}</b></p><p>${now.getMonth()+1}월 <b>${fm}${g.m?` / ${g.m}`:''}권</b></p>${g.m?`${bar(Math.min(100,Math.round(fm/g.m*100)))}<small>${advice(g.m-fm,left)}</small>`:''}</div></div></section>
   <section class="panel dh">${H('대출 알림',go('loans','대출 관리'))}${al.length?al.slice(0,4).map(a=>`<button type="button" class="lb-row" data-book-open="${esc(a.b.id)}"><span class="lb-dday ${a.c}">${a.t}</span><span class="t">${esc(a.b.title)}</span><span class="m">${esc(a.m)}</span></button>`).join('')+(al.length>4?`<p class="kh">외 ${al.length-4}권</p>`:''):'<p class="none">빌리거나 예약한 책이 없습니다.</p>'}</section>
   <section class="panel dh">${H('오늘의 문장',go('knowledge','지식 보관함'))}${q?`<button type="button" class="dh-q" ${qb?`data-book-open="${esc(qb.id)}"`:'data-area="library/knowledge"'}><span>“${esc(q.text)}”</span><small>${esc([qb?.title||q.bookTitle||'직접 추가',q.page&&'p.'+q.page].filter(Boolean).join(' · '))}</small></button>`:'<p class="none">독서 노트에 문장을 적으면 매일 하나씩 보여 줍니다.</p>'}</section></div>
  <div class="dh-2"><section class="panel dh">${H('최근 활동','<span>독서 기록 · 문장 · 완독</span>')}${act.map(a=>`<button type="button" class="lb-row" data-book-open="${esc(a.b.id)}"><span class="lb-dot" style="background:${colorOf(a.b)[0]}"></span><span class="t"><b>${esc(a.b.title)}</b> · ${esc(a.t)}</span><span class="m">${when(a.d)}</span></button>`).join('')||'<p class="none">아직 활동이 없습니다.</p>'}</section>
   <div class="dh-s"><section class="panel dh">${H('독서 캘린더','<span>최근 9주</span>')}<div class="lb-grass" role="img" aria-label="최근 63일 가운데 ${[...m.keys()].filter(d=>diff(t,d)>=0&&diff(t,d)<63).length}일 읽음">${grass}</div><p class="kh">연속 독서 <b>${streak(m)}일</b> · 이번 달 ${mon}일 읽음</p></section>
    <section class="panel dh">${H('빠른 메뉴','')}<div class="dh-quick"><button type="button" data-lbk="add">＋ 도서 추가</button><button type="button" data-dh="note">＋ 독서 기록</button><button type="button" data-kn="new" data-kind="quote" data-v="">＋ 문장 수집</button></div></section></div></div>`;
  window.archiveLib?.centerTab?.(v);const r=v.querySelector('.dh-read');if(r)r.scrollLeft=sx}
 function goalSheet(){const g=goal(),s=sheet('독서 목표','small'),w=s.w,I=(k,l,v)=>`<div class="plan-field"><label for="dh-${k}">${l}</label><input id="dh-${k}" inputmode="numeric" maxlength="3" autocomplete="off" value="${v}"></div>`;
  w.innerHTML=`<form class="lb-spanel"><div class="lb-h2"><b>독서 목표</b></div><div class="lb-two">${I('y','1년에 (권)',g.y)}${I('m','한 달에 (권)',g.m)}</div><p class="kh">0으로 두면 목표를 표시하지 않습니다.</p><div class="lb-sfoot"><button type="button" class="btn" data-x>취소</button><button type="submit" class="btn primary">저장</button></div></form>`;
  w.addEventListener('click',e=>{if(e.target===w||e.target.closest('[data-x]'))s.close()});w.addEventListener('keydown',e=>{if(e.key==='Escape'){e.stopPropagation();s.close()}});
  w.querySelector('form').addEventListener('submit',async e=>{e.preventDefault();const y=w.querySelector('#dh-y').value.trim(),m=w.querySelector('#dh-m').value.trim();if(!/^\d+$/.test(y)||!/^\d+$/.test(m)){toast('권수를 숫자로 적어 주세요.');return}if(await B.setting({goalY:num(y),goalM:num(m)})){s.close();toast('목표를 저장했습니다.');refresh()}})}
 document.addEventListener('click',e=>{const t=e.target.closest?.('[data-dh]');if(!t)return;if(t.dataset.dh==='goal')goalSheet();else window.archiveNotes?.sheet({})});
 window.archiveDash={viewDash,finishes,days,level,streak,goal};
})();
''', 'loans.css': r'''/* loans-20261223: 대출 관리 · 독서 홈 */
.lb-dday{display:inline-block;font-size:12px;font-weight:700;padding:3px 9px;border-radius:999px;background:#FFF1E6;color:#B93C0A;white-space:nowrap}
.lb-dday.ok{background:#E8F5EE;color:#1E7A4C}.lb-dday.blue{background:#E7EEFF;color:#1E50E6}
.ln-stat{margin:0 0 14px}.ln-stat .hot{color:#B93C0A}
.ln-undo{display:flex;align-items:center;gap:6px 12px;flex-wrap:wrap;margin:0 0 12px;padding:8px 14px;border-radius:14px;background:#EEF3FF;border:1px solid #D6E0F8;font-size:13.5px;color:#16244A}
.ln-undo span{flex:1;min-width:180px}.ln-undo button{border:0;background:none;min-height:36px;padding:0 4px;font:inherit;font-size:13.5px;font-weight:700;color:#1E50E6}
.ln-cols{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:12px;align-items:stretch}
.ln-col{box-sizing:border-box;min-width:0;display:flex;flex-direction:column;gap:10px;padding:12px;border-radius:18px;background:rgba(255,255,255,.55);border:1px solid #E6ECFA}
.ln-col.over{border-color:#1E50E6;background:#E9F0FF;box-shadow:0 0 0 2px rgba(30,80,230,.14)}
.ln-h{display:flex;justify-content:space-between;align-items:center;padding:2px 4px}.ln-h b{font-size:15px;color:#16244A}.ln-h span{font-size:12px;font-weight:700;color:#5B6B90;background:#EEF2FB;border-radius:999px;padding:2px 9px}
.ln-none{margin:4px;font-size:13px;line-height:1.5;color:#5B6B90}
.ln-add{min-height:42px;border-radius:12px;border:1.5px dashed #C8D5F2;background:none;font:inherit;font-size:13px;font-weight:600;color:#1E50E6}
.ln-c{position:relative;box-sizing:border-box;display:grid;grid-template-columns:20px 44px minmax(0,1fr);gap:8px;padding:10px;border-radius:14px;background:#fff;border:1px solid #E6ECFA}
.ln-grip{align-self:stretch;max-height:64px;margin:0 -6px 0 -8px;border:0;background:none;padding:0;font:inherit;font-size:15px;letter-spacing:-3px;color:#8A97B8;cursor:grab;touch-action:pan-x pan-y;user-select:none;-webkit-user-select:none;-webkit-touch-callout:none}
.ln-cv{align-self:start}
.ln-cv,.ln-t{border:0;background:none;padding:0;font:inherit;text-align:left}
.lb-cover.ln{width:44px;padding:5px 3px 4px 7px}.lb-cover.ln i{font-size:8px;-webkit-line-clamp:4}.lb-cover.ln em{display:none}.lb-cover.ln.img{padding:0}
.ln-i{min-width:0}.ln-t{display:block;font-size:13.5px;font-weight:700;line-height:1.35;color:#16244A;word-break:keep-all;overflow-wrap:anywhere}
.ln-i small{display:block;margin-top:2px;font-size:12px;line-height:1.45;overflow-wrap:anywhere}.ln-i a{display:inline-block;margin-top:2px;font-size:12px;line-height:24px;color:#1E50E6}.ln-i .lb-dday{margin-top:6px}
.ln-a{grid-column:1/-1;display:flex;gap:6px;padding-top:8px;border-top:1px dashed #E0E7F6}
.ln-a button{flex:1 1 auto;min-height:36px;border-radius:10px;border:1px solid #D6E0F8;background:#fff;padding:0 6px;font:inherit;font-size:12.5px;font-weight:700;color:#1E50E6;white-space:nowrap}
.ln-a button.pri{background:#1E50E6;border-color:#1E50E6;color:#fff}.ln-a button.ed{flex:0 0 auto;border-color:transparent;padding:0 4px;font-weight:600}
.ln-from{opacity:.4}.ln-cols.dragging{user-select:none;-webkit-user-select:none}
.ln-ghost{position:fixed;left:0;top:0;z-index:75;pointer-events:none;box-shadow:0 18px 40px rgba(30,80,230,.25);border-color:#8EB0F7}
.ln-help{margin:12px 2px 22px;font-size:12.5px;line-height:1.6;color:#5B6B90}
.ln-bk{display:flex;align-items:center;justify-content:space-between;gap:10px;margin:0;font-size:15px;color:#16244A}
.ln-stg{margin:0 0 4px}
@media (min-width:700px) and (max-width:1179px){.ln-cols{grid-template-columns:repeat(2,minmax(0,1fr))}}
@media (max-width:699px){.ln-cols{display:flex;align-items:flex-start;overflow-x:auto;scrollbar-width:none;margin:0 -13px;padding:2px 13px}.ln-cols::-webkit-scrollbar{display:none}.ln-col{flex:0 0 82%}.ln-grip{color:#5B6B90}}
/* 독서 홈 */
.dh{padding:18px!important;min-width:0;box-sizing:border-box}.dh .lb-h2 em{font-style:normal;color:#1E50E6}
.dh-go{border:0;background:none;min-height:32px;margin:-6px 0;padding:0;font:inherit;font-size:12.5px;font-weight:600;color:#1E50E6;white-space:nowrap}
.dh-read{display:grid;grid-template-columns:repeat(auto-fill,minmax(205px,1fr));gap:12px}
.dh-b{box-sizing:border-box;display:grid;grid-template-columns:64px minmax(0,1fr);gap:12px;align-items:start;padding:12px;border-radius:14px;background:#F6F8FE;border:1px solid #E6ECFA}
.lb-cover.dh{width:64px;min-width:0;padding:7px 5px 5px 9px!important}.lb-cover.dh i{font-size:10px}.lb-cover.dh em{font-size:9px}.lb-cover.dh.img{padding:0!important}
.dh-b small{display:block;margin:2px 0 8px;font-size:12px}
.dh-rec{margin-top:8px;min-height:36px;border-radius:999px;border:1px solid #D6E0F8;background:#fff;padding:0 13px;font:inherit;font-size:12.5px;font-weight:600;color:#1E50E6}
.dh-none{display:flex;align-items:center;justify-content:space-between;gap:12px;flex-wrap:wrap}.dh-none p{margin:0;font-size:14px;line-height:1.6;color:#5B6B90}
.dh-3{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:14px;margin:14px 0}
.dh-2{display:grid;grid-template-columns:minmax(0,1.6fr) minmax(0,1fr);gap:14px;margin-bottom:22px}.dh-s{display:flex;flex-direction:column;gap:14px;min-width:0}
.dh-goal{display:grid;grid-template-columns:106px minmax(0,1fr);gap:16px;align-items:center}
.dh-goal p{margin:0 0 8px;font-size:13.5px;color:#3A4A70}.dh-goal p b{color:#16244A}.dh-goal small{display:block;margin-top:8px;font-size:12px;line-height:1.5;word-break:keep-all}
.dh-ring{width:106px;height:106px;border-radius:50%;display:grid;place-items:center;background:conic-gradient(#1E50E6 0 var(--p),#DFE7F8 var(--p) 100%)}
.dh-ring>div{width:82px;height:82px;border-radius:50%;background:#fff;display:flex;flex-direction:column;align-items:center;justify-content:center}.dh-ring b{font-size:23px;line-height:1.1;color:#16244A}.dh-ring small{margin:2px 0 0;font-size:12px}
.dh-q{display:block;width:100%;box-sizing:border-box;padding:16px;border-radius:16px;background:linear-gradient(135deg,#EEF3FF,#F8F4FF);border:1px solid #E1E8FA;font:inherit;text-align:left}
.dh-q span{display:-webkit-box;-webkit-line-clamp:6;-webkit-box-orient:vertical;overflow:hidden;font-size:15px;line-height:1.6;color:#1E2A4A;word-break:keep-all;overflow-wrap:anywhere}.dh-q small{display:block;margin-top:8px;font-size:12px}
.lb-grass{display:grid;grid-template-columns:repeat(21,1fr);gap:4px}.lb-grass i{aspect-ratio:1;border-radius:3px;background:#E3EAF7}
.lb-grass .l1{background:#C0D2FA}.lb-grass .l2{background:#8EB0F7}.lb-grass .l3{background:#4F80F0}.lb-grass .l4{background:#1E50E6}
.dh .kh b{color:#1E50E6}
.dh-quick{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:10px}.dh-quick button{min-height:54px;border-radius:14px;border:1px dashed #BFD0F6;background:#F7FAFF;padding:0 4px;font:inherit;font-size:13.5px;font-weight:700;color:#1E50E6}
@media (max-width:1179px){.dh-3,.dh-2{grid-template-columns:minmax(0,1fr)}}
@media (max-width:699px){.dh-read{display:flex;overflow-x:auto;scrollbar-width:none;margin:0 -18px;padding:0 18px}.dh-read::-webkit-scrollbar{display:none}.dh-b{flex:0 0 84%}.dh-b:only-child{flex-basis:100%}}
'''}

def stop(msg):
    print('중단:', msg); print('아무 파일도 바꾸지 않았습니다.'); sys.exit(1)

if not all(os.path.exists(f) for f in BEFORE): stop('저장소 맨 위 폴더에서 실행해 주세요.')
now = {f: open(f, 'rb').read() for f in BEFORE}
if all(os.path.exists(f) and md(open(f, 'rb').read()) == h for f, h in AFTER.items()):
    print('이미 적용되어 있습니다.'); sys.exit(0)
for f, h in BEFORE.items():
    if md(now[f]) != h: stop(f + ' 내용이 예상과 다릅니다. main 최신본인지 확인해 주세요.')
for f in NEW:
    if os.path.exists(f): stop(f + ' 파일이 이미 있습니다.')
out = {f: b.decode('utf-8') for f, b in now.items()}
for f, old, new in EDITS:
    if out[f].count(old) != 1: stop(f + ' 에서 바꿀 곳을 찾지 못했습니다.')
    out[f] = out[f].replace(old, new)
out.update(NEW)
out = {f: s.encode('utf-8') for f, s in out.items()}
for f, h in AFTER.items():
    if md(out[f]) != h: stop(f + ' 결과가 테스트본과 다릅니다.')
for f, b in out.items():
    with open(f, 'wb') as w: w.write(b)
    print('적용:', f, md(b))
print('완료 - Library 5단계(대출 관리 · 독서 홈)')
