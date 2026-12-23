/* notes-20261223: Library 3단계 — 독서 노트
   - 기록(type 'bnote') 작성 Quick · Basic · Detail · Custom, 전체 · 도서별 · 날짜별 · 챕터별 · 재독 보기
   - 저장하면 책의 현재 쪽 · 상태를 함께 갱신 (이미 완독한 책에 덧붙이는 기록은 진행률을 바꾸지 않음)
   - 문장은 quotes[{id,text,page}]로 저장 → 4단계 지식 보관함이 이 값을 읽음 */
(()=>{
 const B=window.archiveBooks?.api;if(window.SCRAP_GUEST_MODE||!B||window.archiveNotes)return;
 const {esc,uid,ds,short,num,norm,toast,put,sheet,shrink,colorOf,applyStatus,okImg,okUrl,refresh,C}=B;
 const A=()=>window.archiveArea;
 const KIND=[['summary','요약','무엇에 대한 내용이었나요?'],['quote','문장',''],['think','생각','읽으면서 든 생각'],['ask','질문','궁금해진 것'],['idea','아이디어','떠오른 아이디어'],['act','실천','해 볼 일']];
 const MODES=[['quick','Quick','쪽수와 한 줄 요약만 빠르게'],['basic','Basic','기본 항목, 내용은 골라서'],['detail','Detail','모든 항목을 펼쳐서'],['custom','Custom','적을 항목을 직접 고르기']];
 const FIELD=[['date','날짜'],['min','시간'],['pages','쪽수'],['chapter','챕터'],...KIND.map(k=>[k[0],k[1]]),['attach','첨부']];
 const ALL=FIELD.map(f=>f[0]);
 const MF={quick:['min','to','summary'],basic:ALL,detail:ALL};
 const CUSTOM0=['date','pages','summary','quote'];
 const custom=()=>{const t=C().set?.noteFields;return Array.isArray(t)?t.filter(x=>ALL.includes(x)):CUSTOM0};
 /* '1시간 20분' · '1:20' · '80' → 분 */
 function mins(s){s=String(s||'').trim();if(!s)return 0;let m;if((m=/^(\d+)\s*:\s*(\d{1,2})$/.exec(s)))return +m[1]*60+ +m[2];
  const h=/(\d+(?:\.\d+)?)\s*시간/.exec(s),n=/(\d+)\s*분/.exec(s);if(h||n)return Math.round((h?+h[1]*60:0)+(n?+n[1]:0));return /^\d+$/.test(s)?+s:NaN}
 const dur=n=>!n?'0분':n<60?`${n}분`:`${Math.floor(n/60)}시간${n%60?` ${n%60}분`:''}`;
 const range=n=>n.to?(n.from&&n.from<n.to?`p.${n.from} – ${n.to}`:`p.${n.to}`):n.from?`p.${n.from}부터`:'';
 /* 읽은 쪽수: 시작 쪽이 없으면 저장 전 쪽수부터 */
 const pagesOf=n=>{const s=n.from||n.prev||0;return n.to>s?n.to-s:0};
 const book=id=>C().books.find(b=>b.id===id);
 const has=(n,k)=>k==='quote'?!!n.quotes?.length:!!n.body?.[k];
 const byNew=(a,b)=>String(b.date).localeCompare(String(a.date))||String(b.createdAt||'').localeCompare(String(a.createdAt||''));
 const notes=()=>[...C().notes].sort(byNew);
 const ofBook=id=>notes().filter(n=>n.bookId===id);
 /* 회차: 같은 책에서 날짜 순서 */
 function rounds(){const m=new Map(),c={};for(const n of notes().reverse()){c[n.bookId]=(c[n.bookId]||0)+1;m.set(n.id,c[n.bookId])}return m}
 const stat=id=>{const l=ofBook(id);return {count:l.length,min:l.reduce((a,n)=>a+(n.min||0),0),quotes:l.reduce((a,n)=>a+(n.quotes?.length||0),0)}};
 const plain=n=>[n.chapter,...Object.values(n.body||{}),...(n.quotes||[]).map(q=>q.text),...(n.tags||[])].filter(Boolean).join(' ');
 const nl=s=>esc(s).replace(/\n/g,'<br>');
 /* ── 기록 카드 ── */
 function card(n,rd,inBook){const b=book(n.bookId),ks=KIND.filter(k=>has(n,k[0])),tx=ks.filter(k=>k[0]!=='quote'),main=tx[0],rest=tx.slice(1);
  const extra=rest.length||n.images?.length||n.urls?.length||n.tags?.length;
  const tags=ks.map(k=>`<span class="lb-tag2">${k[1]}</span>`).join('');
  return `<article class="lb-note"><div class="d"><b>${short(n.date)}</b><span>${rd.get(n.id)}회차${n.reread?` · 재독 ${n.reread}`:''}</span>${range(n)?`<span>${range(n)}</span>`:''}${n.min?`<span>${dur(n.min)}</span>`:''}</div>
   <div class="c"><div class="h">${inBook?'':b?`<button type="button" class="bt" data-book-open="${esc(b.id)}"><i style="background:${colorOf(b)[0]}"></i><b>${esc(b.title)}</b></button>`:`<span class="bt"><i></i><b>${esc(n.bookTitle||'책')} <small>(삭제된 책)</small></b></span>`}<span class="lb-badge">${MODES.find(m=>m[0]===n.mode)?.[1]||'Basic'}</span><button type="button" class="ed" data-bn="edit" data-v="${esc(n.id)}" aria-label="${short(n.date)} 기록 편집">편집</button></div>
   ${n.chapter||main?`<p>${n.chapter?`<b>${esc(n.chapter)}</b>`:''}${n.chapter&&main?' — ':''}${main?nl(n.body[main[0]]):''}</p>`:''}
   ${(n.quotes||[]).map(q=>`<blockquote>${nl(q.text)}${q.page?` <small>p.${q.page}</small>`:''}</blockquote>`).join('')}
   ${extra?`<details><summary>${tags}<span class="mo">더 보기</span></summary>${rest.map(k=>`<div class="ex"><em>${k[1]}</em><p>${nl(n.body[k[0]])}</p></div>`).join('')}
    ${n.images?.length?`<div class="im">${n.images.filter(okImg).map((s,i)=>`<button type="button" data-bn="img" data-v="${esc(n.id)}" data-i="${i}" aria-label="첨부 사진 ${i+1} 크게 보기"><img src="${s}" alt="" loading="lazy"></button>`).join('')}</div>`:''}
    ${(n.urls||[]).filter(okUrl).map(u=>`<a href="${esc(u)}" target="_blank" rel="noopener noreferrer">${esc(u)} ↗</a>`).join('')}
    ${n.tags?.length?`<div class="tg">${n.tags.map(t=>`#${esc(t)}`).join(' ')}</div>`:''}</details>`:tags?`<div class="ts">${tags}</div>`:''}</div></article>`}
 const cards=(l,inBook)=>{const rd=rounds();return `<div class="lb-tl">${l.map(n=>card(n,rd,inBook)).join('')}</div>`};
 /* ── 작성 칸 (컴퓨터: 오른쪽 고정 칸 / 그 밖: 창) ── */
 const MK='archive-note-mode';
 const lastMode=()=>{try{const m=localStorage.getItem(MK);return MODES.some(x=>x[0]===m)?m:'basic'}catch{return 'basic'}};
 const ORD={read:0,again:0,want:1,hold:2,stop:3,done:4};
 const sorted=()=>[...C().books].sort((a,b)=>(ORD[a.status]??5)-(ORD[b.status]??5)||String(b.updatedAt).localeCompare(String(a.updatedAt)));
 const startOf=b=>b&&b.status!=='done'&&b.page?b.page:0;
 function blank(bookId){const b=book(bookId)||sorted()[0];return {isNew:true,id:uid(),bookId:b?.id||'',date:ds(),min:'',from:startOf(b)||'',to:'',chapter:'',mode:lastMode(),body:{},quotes:[],images:[],urls:[],tags:'',tab:'summary',fields:custom()}}
 const fromNote=n=>({...JSON.parse(JSON.stringify(n)),isNew:false,min:n.min?dur(n.min):'',from:n.from||'',to:n.to||'',tags:(n.tags||[]).join(', '),body:{...(n.body||{})},quotes:(n.quotes||[]).map(q=>({...q,page:q.page||''})),images:[...(n.images||[])],urls:[...(n.urls||[])],tab:KIND.find(k=>has(n,k[0]))?.[0]||'summary',fields:custom()});
 const filled=d=>!!(d.to||d.min||d.chapter||Object.values(d.body).some(x=>x?.trim())||d.quotes.some(q=>q.text.trim())||d.images.length||d.urls.some(u=>u.trim())||d.tags);
 /* 저장했을 때 책이 어떻게 바뀌는지 (안내 글과 실제 저장이 같은 계산을 씀) */
 function effect(d){const b=book(d.bookId);if(!b)return null;const to=num(d.to),old=d.isNew?null:C().notes.find(n=>n.id===d.id);
  if(b.status==='done'||(old&&(old.reread||0)!==(b.reread||0)))return {b,page:b.page||0,same:true};
  let page=b.page||0;if(old&&old.bookId===b.id&&old.to&&old.to===page)page=Math.max(old.prev||0,...ofBook(b.id).filter(n=>n.id!==old.id&&(n.reread||0)===(b.reread||0)).map(n=>n.to||0));
  return {b,page:Math.max(page,to)}}
 const pc=(p,b)=>b.pages?Math.min(100,Math.round(p/b.pages*100)):0;
 function hint(d){const e=effect(d);if(!e)return '도서를 고르면 저장했을 때 바뀌는 내용이 여기에 나옵니다.';const o=[],b=e.b;
  if(e.same)o.push('진행률은 바뀌지 않음');else if(!b.pages)o.push('전체 쪽수가 없는 책이라 진행률은 계산되지 않음');else if(e.page!==(b.page||0))o.push(`진행률 ${pc(b.page||0,b)}% → ${pc(e.page,b)}%`);else o.push(`진행률 ${pc(e.page,b)}% 유지`);
  if(!e.same&&['want','hold','stop'].includes(b.status))o.push("상태를 '읽는 중'으로 변경");const q=d.quotes.filter(x=>x.text.trim()).length;if(q)o.push(`문장 ${q}개 수집`);const m=mins(d.min);if(m)o.push(`독서 시간 ${dur(m)} 누적`);return '저장하면 · '+o.join(' · ')}
 let fseq=0;
 function form(root,d,opt){const id='bn'+(++fseq);
  const on=k=>{const f=d.mode==='custom'?d.fields:MF[d.mode];if(f.includes(k))return true;   // 고른 방식에 없는 칸이라도 이미 적은 내용이 있으면 보여 줌
   return k==='date'?!d.isNew||d.date!==ds():k==='min'?!!d.min:k==='pages'?false:k==='chapter'?!!d.chapter:k==='attach'?!!(d.images.length||d.urls.length||d.tags):k==='quote'?d.quotes.length>0:k==='to'?!!d.to:!!d.body[k]};
  const inp=(k,l,o='')=>`<div class="plan-field"><label for="${id}${k}">${l}</label><input id="${id}${k}" data-n="${k}" autocomplete="off" value="${esc(d[k])}" ${o}></div>`;
  const P='inputmode="numeric" maxlength="5"';
  const quotes=()=>`<div class="bn-q">${d.quotes.map((q,i)=>`<div><textarea data-q="${i}" rows="2" placeholder="마음에 남은 문장" aria-label="문장 ${i+1}">${esc(q.text)}</textarea><div><label>쪽 <input data-qp="${i}" ${P} autocomplete="off" value="${esc(q.page)}" aria-label="문장 ${i+1} 쪽수"></label><button type="button" data-f="qdel" data-v="${i}">빼기</button></div></div>`).join('')}<button type="button" class="lb-chip" data-f="qadd">＋ 문장 추가</button></div>`;
  const box=k=>k[0]==='quote'?quotes():`<textarea data-b="${k[0]}" rows="${d.mode==='quick'?2:3}" placeholder="${k[2]}" aria-label="${k[1]}">${esc(d.body[k[0]]||'')}</textarea>`;
  function draw(){const ks=KIND.filter(k=>on(k[0])),tabs=d.mode==='basic',l=sorted(),rd=l.filter(b=>ORD[b.status]===0),ot=l.filter(b=>ORD[b.status]!==0),op=b=>`<option value="${esc(b.id)}"${b.id===d.bookId?' selected':''}>${esc(b.title)}</option>`;
   const gone=!d.isNew&&!book(d.bookId);
   root.innerHTML=`<div class="plan-chips bn-mode" role="group" aria-label="작성 방식">${MODES.map(m=>`<button type="button" data-f="mode" data-v="${m[0]}" class="${d.mode===m[0]?'on':''}" aria-pressed="${d.mode===m[0]}">${m[1]}</button>`).join('')}</div><p class="bn-d">${MODES.find(m=>m[0]===d.mode)[2]}</p>
   ${d.mode==='custom'?`<div class="plan-chips bn-cf" role="group" aria-label="적을 항목">${FIELD.map(([k,n])=>`<button type="button" data-f="field" data-v="${k}" class="${d.fields.includes(k)?'on':''}" aria-pressed="${d.fields.includes(k)}">${n}</button>`).join('')}</div>`:''}
   <div class="plan-field"><label for="${id}book">도서</label><select id="${id}book" data-n="bookId">${gone?`<option value="${esc(d.bookId)}" selected>${esc(d.bookTitle||'')} (삭제된 책)</option>`:''}${rd.length?`<optgroup label="읽는 중">${rd.map(op).join('')}</optgroup>`:''}${ot.length?`<optgroup label="그 밖의 책">${ot.map(op).join('')}</optgroup>`:''}</select></div>
   ${on('date')||on('min')?`<div class="lb-two">${on('date')?inp('date','날짜','type="date"'):''}${on('min')?inp('min','독서 시간','placeholder="예: 40분" maxlength="12"'):''}${d.mode==='quick'&&!on('pages')&&!on('date')?inp('to','어디까지 읽었나요 (쪽)',P):''}</div>`:''}
   ${on('pages')?`<div class="lb-two">${inp('from','시작 쪽',P)}${inp('to','종료 쪽',P)}</div>`:d.mode==='quick'&&on('date')?inp('to','어디까지 읽었나요 (쪽)',P):''}
   ${on('chapter')?inp('chapter','챕터','maxlength="120" placeholder="예: 챕터 6 · 배포와 유지보수"'):''}
   ${tabs?`<div class="plan-field"><label>내용</label><div class="plan-chips" role="group" aria-label="내용 종류">${KIND.map(k=>`<button type="button" data-f="tab" data-v="${k[0]}" class="${d.tab===k[0]?'on':''}${(k[0]==='quote'?d.quotes.some(q=>q.text.trim()):d.body[k[0]]?.trim())?' has':''}" aria-pressed="${d.tab===k[0]}">${k[1]}</button>`).join('')}</div>${box(KIND.find(k=>k[0]===d.tab))}</div>`:ks.map(k=>`<div class="plan-field"><label>${k[1]}</label>${box(k)}</div>`).join('')}
   ${on('attach')?`<div class="plan-field"><label>첨부</label>${d.images.length?`<div class="im">${d.images.map((s,i)=>`<span><img src="${s}" alt="첨부 사진 ${i+1}"><button type="button" data-f="idel" data-v="${i}" aria-label="사진 ${i+1} 빼기">×</button></span>`).join('')}</div>`:''}${d.urls.map((u,i)=>`<div class="bn-u"><input type="url" data-u="${i}" value="${esc(u)}" placeholder="https://" autocomplete="off" aria-label="링크 ${i+1}"><button type="button" data-f="udel" data-v="${i}" aria-label="링크 ${i+1} 빼기">×</button></div>`).join('')}${d.tags||d.tagOn?`<input class="bn-t" data-n="tags" value="${esc(d.tags)}" maxlength="300" placeholder="키워드 (쉼표로 구분)" aria-label="키워드" autocomplete="off">`:''}
     <div class="plan-chips"><label class="lb-chip lb-file">＋ 이미지<input type="file" accept="image/*" multiple data-img></label><button type="button" data-f="uadd">＋ URL</button>${d.tags||d.tagOn?'':'<button type="button" data-f="tadd">＋ 키워드</button>'}</div></div>`:''}
   <p class="bn-hint" aria-live="polite">${esc(hint(d))}</p>
   <div class="bn-foot">${d.isNew?'':'<button type="button" class="btn danger" data-f="del">삭제</button>'}<button type="button" class="lb-add" data-f="save">${d.isNew?'기록 저장':'고친 내용 저장'}</button></div>`}
  const sync=()=>{const h=root.querySelector('.bn-hint');if(h)h.textContent=hint(d)};
  root.oninput=e=>{const t=e.target,x=t.dataset;if(x.n&&x.n!=='bookId'){d[x.n]=t.value;if(x.n==='from')d.fromSet=true}else if(x.b)d.body[x.b]=t.value;else if(x.q)d.quotes[x.q].text=t.value;else if(x.qp)d.quotes[x.qp].page=t.value;else if(x.u)d.urls[x.u]=t.value;sync()};
  root.onchange=async e=>{const t=e.target;if(t.dataset.n==='bookId'){d.bookId=t.value;if(d.isNew&&!d.fromSet)d.from=startOf(book(d.bookId))||'';draw();root.querySelector('[data-n=bookId]').focus();return}
   if(t.matches('[data-img]')){const fs=[...t.files].slice(0,4-d.images.length);if(t.files.length>fs.length)toast('사진은 기록 하나에 4장까지 붙일 수 있습니다.');for(const f of fs){try{d.images.push(await shrink(f,1000))}catch(x){toast(x.message)}}draw()}};
  root.onclick=async e=>{const t=e.target.closest('[data-f]');if(!t)return;const k=t.dataset.f,v=t.dataset.v,foc=s=>root.querySelector(s)?.focus({preventScroll:true});
   if(k==='mode'){d.mode=v;if(d.isNew)try{localStorage.setItem(MK,v)}catch{}draw();foc(`[data-f=mode][data-v=${v}]`)}
   else if(k==='field'){d.fields=d.fields.includes(v)?d.fields.filter(x=>x!==v):ALL.filter(x=>x===v||d.fields.includes(x));d.fieldsSet=true;draw();foc(`[data-f=field][data-v=${v}]`)}
   else if(k==='tab'){d.tab=v;if(v==='quote'&&!d.quotes.length)d.quotes.push({id:uid(),text:'',page:''});draw();foc(v==='quote'?'[data-q]':'[data-b]')}
   else if(k==='qadd'){d.quotes.push({id:uid(),text:'',page:''});draw();foc(`[data-q="${d.quotes.length-1}"]`)}
   else if(k==='qdel'){d.quotes.splice(+v,1);draw()}else if(k==='idel'){d.images.splice(+v,1);draw()}else if(k==='udel'){d.urls.splice(+v,1);draw()}
   else if(k==='uadd'){d.urls.push('');draw();foc(`[data-u="${d.urls.length-1}"]`)}else if(k==='tadd'){d.tagOn=true;draw();foc('.bn-t')}
   else if(k==='del'){if(await del(d.id))opt.done?.()}
   else if(k==='save'){if(root.dataset.busy)return;root.dataset.busy='1';try{if(await save(d,(s,m)=>{toast(m);foc(s)}))opt.done?.()}finally{delete root.dataset.busy}}};
  draw();return {draw}}
 async function save(d,bad){const b=book(d.bookId),old=d.isNew?null:C().notes.find(n=>n.id===d.id);
  if(!b&&d.isNew){bad('[data-n=bookId]','도서를 골라 주세요.');return false}
  const from=num(d.from),to=num(d.to),m=mins(d.min);
  if(!filled(d)){bad('[data-n=to],[data-b]','쪽수 · 시간 · 내용 중 하나는 적어 주세요.');return false}
  if(!d.date){bad('[data-n=date]','날짜를 골라 주세요.');return false}
  if(Number.isNaN(m)||m>1440){bad('[data-n=min]',"독서 시간은 '40분' 또는 '1시간 20분'처럼 적어 주세요.");return false}
  if(to&&from&&to<from){if(d.isNew&&!d.fromSet)d.from='';else{bad('[data-n=to]','종료 쪽이 시작 쪽보다 작습니다.');return false}}
  if(b?.pages&&Math.max(to,num(d.from))>b.pages){bad('[data-n=to]',`전체 ${b.pages}쪽보다 큽니다.`);return false}
  const urls=d.urls.map(u=>u.trim()).filter(Boolean);if(urls.some(u=>!okUrl(u))){bad('[data-u]','링크는 https:// 로 시작해야 합니다.');return false}
  const body={};for(const k of KIND)if(k[0]!=='quote'&&d.body[k[0]]?.trim())body[k[0]]=d.body[k[0]].trim();
  const e=effect(d);
  const n={...(old||{}),id:d.id,type:'bnote',bookId:d.bookId,bookTitle:b?.title||d.bookTitle||'',date:d.date,min:m||0,from:num(d.from),to,chapter:d.chapter.trim(),mode:d.mode,body,
   quotes:d.quotes.filter(q=>q.text.trim()).map(q=>({...q,text:q.text.trim(),page:num(q.page)})),images:d.images,urls,tags:[...new Set(d.tags.split(/[,#\n]/).map(x=>x.trim()).filter(Boolean))],reread:old?old.reread||0:b.reread||0,prev:old?old.prev||0:b.page||0};
  n.title=n.chapter||n.bookTitle;n.text=plain(n);
  if(!await put(n))return false;
  if(d.fieldsSet)await B.setting({noteFields:d.fields});
  let msg=d.isNew?'기록을 저장했습니다.':'고친 내용을 저장했습니다.';
  if(b&&e&&!e.same){const nb={...b},st=b.status;nb.page=e.page;
   if(b.pages&&to>=b.pages&&confirm('마지막 쪽까지 읽으셨습니다. 상태를 완독으로 바꿀까요?'))nb.status='done';else if(d.isNew&&['want','hold','stop'].includes(st))nb.status='read';
   if(nb.status!==st&&!nb.start)nb.start=d.date;if(nb.status==='done'&&!nb.end)nb.end=nb.start&&d.date<nb.start?nb.start:d.date;
   if(nb.start&&d.isNew&&d.date<nb.start&&nb.status!=='done')nb.start=d.date;
   applyStatus(nb,st);
   if(nb.page!==b.page||nb.status!==st||nb.start!==b.start){if(!await put(nb)){toast('기록은 저장했지만 진행률을 바꾸지 못했습니다.');return true}if(nb.status==='done'&&st!=='done')msg='기록을 저장하고 완독으로 바꿨습니다.';else if(nb.page!==b.page&&b.pages)msg=`기록을 저장했습니다. 진행률 ${pc(nb.page,b)}%`}}
  toast(msg);return true}
 async function del(id,ask=true){const n=C().notes.find(x=>x.id===id);if(!n||ask&&!confirm('이 독서 기록을 삭제할까요?\n기록 휴지통에서 30일 안에 복구할 수 있습니다.'+(n.quotes?.length||n.body?.idea||n.body?.ask||n.body?.act?'\n이 기록에 적은 문장 · 아이디어 · 질문 · 실천도 지식 보관함에서 함께 빠집니다.':'')))return false;
  const e=effect({...fromNote(n),to:0});if(!await put({...n,deletedAt:new Date().toISOString()}))return false;
  if(e&&!e.same&&e.page!==(e.b.page||0))await put({...e.b,page:e.page});if(ask)toast('기록을 휴지통으로 옮겼습니다.');return true}
 let openS=null;
 async function noteSheet(opt={}){if(openS)return;await window.archiveBooks.load();if(openS)return;const n=opt.id?C().notes.find(x=>x.id===opt.id):null;if(opt.id&&!n)return;
  if(!n&&!C().books.length){toast('먼저 서재에 책을 추가해 주세요.');window.archiveBooks.bookSheet();return}
  const d=n?fromNote(n):blank(opt.bookId),s=sheet(n?'독서 기록 편집':'새 기록 작성');openS=s;
  const pick=()=>JSON.stringify([d.bookId,d.date,d.min,d.from,d.to,d.chapter,d.body,d.quotes.map(q=>[q.text,q.page]),d.images.length,d.urls,d.tags]),base=pick();
  const close=()=>{s.close();openS=null},safe=()=>{if(pick()!==base&&!confirm('저장하지 않은 내용이 있습니다. 닫을까요?'))return;close()};
  s.w.innerHTML=`<div class="lb-spanel bn-sheet"><div class="lb-stop"><button type="button" class="memo-x" data-x aria-label="닫기">✕</button><b>${n?'독서 기록 편집':'새 기록 작성'}</b><span></span></div><div class="bn-form"></div></div>`;
  s.w.querySelector('[data-x]').onclick=safe;s.w.addEventListener('keydown',e=>{if(e.key==='Escape'){e.stopPropagation();safe()}});
  form(s.w.querySelector('.bn-form'),d,{done:()=>{close();refresh()}})}
 /* ── 독서 노트 화면 ── */
 const WIDE='(min-width:1180px)';
 const ui={q:'',view:'all',kind:'',more:40};let seq=0,D=null,panel=null;
 const VIEWS=[['all','전체'],['book','도서별'],['date','날짜별'],['chap','챕터별'],['again','재독 기록']];
 function filtered(){const q=norm(ui.q);return notes().filter(n=>(ui.view!=='again'||n.reread>0)&&(!ui.kind||has(n,ui.kind))&&(!q||norm(plain(n)+' '+(book(n.bookId)?.title||n.bookTitle||'')).includes(q)))}
 function drawList(){const box=document.getElementById('bnList');if(!box)return;const l=filtered(),any=ui.q||ui.kind;
  if(!C().notes.length){box.innerHTML=`<div class="panel area-empty"><b>아직 독서 노트가 없습니다</b><p>${C().books.length?'＋ 새 기록으로 오늘 읽은 쪽수나 마음에 남은 문장을 적어 보세요.':'먼저 나의 서재에 책을 추가하면 기록을 남길 수 있습니다.'}</p>${C().books.length?'':'<button type="button" class="btn" data-area="library/shelf">나의 서재로</button>'}</div>`;return}
  if(!l.length){box.innerHTML=`<div class="panel area-empty"><b>${ui.view==='again'&&!any?'재독 기록이 없습니다':'조건에 맞는 기록이 없습니다'}</b><p>${ui.view==='again'&&!any?"책 상태를 '재독 중'으로 바꾼 뒤 남긴 기록이 여기에 모입니다.":'검색어나 고른 조건을 바꿔 보세요.'}</p></div>`;return}
  const g=l.slice(0,ui.more),key=n=>ui.view==='book'?n.bookId:ui.view==='date'?n.date:ui.view==='chap'?n.bookId+'\n'+(n.chapter||''):'';
  const title=n=>{const b=book(n.bookId)?.title||(n.bookTitle||'책')+' (삭제된 책)';return ui.view==='date'?(n.date===ds()?'오늘 · ':'')+short(n.date):ui.view==='chap'?`${b} › ${n.chapter||'챕터 미입력'}`:b};
  const m=new Map();for(const n of g){const k=key(n);if(!m.has(k))m.set(k,[]);m.get(k).push(n)}
  box.innerHTML=(any?`<p class="lb-found">기록 ${l.length}개 찾음 <button type="button" data-bn="reset">조건 모두 지우기</button></p>`:'')+[...m.values()].map(x=>(['all','again'].includes(ui.view)?'':`<h4 class="bn-g">${esc(title(x[0]))} <span>${l.filter(n=>key(n)===key(x[0])).length}</span></h4>`)+cards(x,ui.view==='book')).join('')+(l.length>g.length?`<button type="button" class="btn bn-more" data-bn="more">${l.length-g.length}개 더 보기</button>`:'')}
 function drawTools(){const t=document.getElementById('bnTools');if(!t)return;const sl=[...t.children].map(x=>x.scrollLeft);
  t.innerHTML=`<div class="lb-frow" role="group" aria-label="보기"><em>보기</em>${VIEWS.map(([k,n])=>`<button type="button" class="lb-chip${ui.view===k?' on':''}" data-bn="view" data-v="${k}" aria-pressed="${ui.view===k}">${n}${k==='all'?`<small>${C().notes.length}</small>`:''}</button>`).join('')}</div>
   <div class="lb-frow" role="group" aria-label="내용"><em>내용</em>${KIND.map(k=>`<button type="button" class="lb-chip${ui.kind===k[0]?' on':''}" data-bn="kind" data-v="${k[0]}" aria-pressed="${ui.kind===k[0]}">${k[1]}</button>`).join('')}</div>`;[...t.children].forEach((x,i)=>x.scrollLeft=sl[i]||0)}
 function drawPanel(){const p=document.getElementById('bnPanel');if(!p)return;if(!C().books.length){p.hidden=true;D=null;return}p.hidden=false;
  if(!D||(!filled(D)&&!p.contains(document.activeElement))||!book(D.bookId))D=!D?blank():{...blank(book(D.bookId)?D.bookId:''),mode:D.mode};else if(panel===p&&p.dataset.on)return;   // 적던 내용은 다시 그려도 그대로
  panel=p;p.dataset.on='1';form(p.querySelector('.bn-form'),D,{done:()=>{D=panel=null;refresh()}})}
 async function viewNotes(v,top){const my=++seq;await window.archiveBooks.load();if(my!==seq||A()?.area!=='library'||A().sub.library!=='notes')return;
  if(!document.getElementById('bnList')){v.innerHTML=top+`<div class="lb-toolbar"><input id="bnQ" class="lb-search" type="search" autocomplete="off" placeholder="기록 · 문장 · 생각 검색" aria-label="독서 노트 검색" value="${esc(ui.q)}"><button type="button" class="lb-add" data-bn="new">＋ 새 기록</button></div><div id="bnTools" class="lb-filter"></div>
    <div class="bn-grid"><div id="bnList"></div><aside id="bnPanel" class="panel" aria-label="새 기록 작성"><div class="lb-h2"><b>새 기록 작성</b><span>모드 선택</span></div><div class="bn-form"></div></aside></div>`;
   window.archiveLib?.centerTab?.(v);const q=v.querySelector('#bnQ');q.addEventListener('input',()=>{ui.q=q.value;ui.more=40;drawList()})}
  drawTools();drawList();drawPanel()}
 function add(bookId){if(!bookId&&matchMedia(WIDE).matches&&document.getElementById('bnPanel')&&!document.getElementById('bnPanel').hidden){const p=document.getElementById('bnPanel');p.scrollIntoView({block:'nearest',behavior:'smooth'});p.querySelector('[data-n=to],[data-b]')?.focus({preventScroll:true});return}noteSheet({bookId})}
 document.addEventListener('click',async e=>{const t=e.target.closest?.('[data-bn]');if(!t)return;const k=t.dataset.bn,v=t.dataset.v;
  if(k==='new')add(v||'');else if(k==='edit')noteSheet({id:v});else if(k==='view'){ui.view=v;ui.more=40;drawTools();drawList()}else if(k==='kind'){ui.kind=ui.kind===v?'':v;ui.more=40;drawTools();drawList()}
  else if(k==='reset'){ui.q=ui.kind='';const q=document.getElementById('bnQ');if(q)q.value='';drawTools();drawList()}else if(k==='more'){ui.more+=40;drawList()}
  else if(k==='go'){if(!book(v))await window.archiveBooks.load();if(book(v))window.archiveBooks.openBook(v,'notes');else window.archiveShow?.('library','notes')}
  else if(k==='img'){const s=C().notes.find(n=>n.id===v)?.images?.filter(okImg)[+t.dataset.i];if(!s)return;const w=sheet('첨부 사진','bn-view');w.w.innerHTML=`<img src="${s}" alt="첨부 사진"><button type="button" class="memo-x" aria-label="닫기">✕</button>`;w.w.onclick=()=>w.close();w.w.onkeydown=x=>{if(x.key==='Escape')w.close()}}});
 /* Archive 첫 화면 '최근 독서 기록' */
 let rows='';
 async function recent(){await window.archiveBooks.load();rows=notes().slice(0,2).map(n=>{const b=book(n.bookId),q=n.quotes?.length,info=[range(n),n.min&&dur(n.min),!n.to&&q&&`문장 ${q}개`].filter(Boolean).join(' · ')||n.chapter||'독서 기록';
  return `<button type="button" class="lb-row" data-bn="go" data-v="${esc(n.bookId)}"><span class="lb-dot" style="background:${b?colorOf(b)[0]:'#9AA6BF'}"></span><span class="t"><b>${esc(b?.title||n.bookTitle||'책')}</b> · ${esc(info)}</span><span class="m">${short(n.date)}</span></button>`}).join('');return rows}
 window.archiveNotes={remove:async id=>{await window.archiveBooks.load();return del(id,false)},fields:FIELD,custom,pagesOf,plain,sheet:noteSheet,viewNotes,add,cards,ofBook,stat,dur,recent,cached:()=>rows};
})();
