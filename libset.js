/* stats-20261223: Library 6단계 — 독서 설정
   - 여러 기기에 함께 적용(lib-settings): 목표 · 반납 알림 · Custom 항목 · 분류 / 이 기기에만: 기본 보기 · 기본 작성 방식
   - 내보내기: JSON(보관용 원본) · Markdown(읽기용) · PDF(인쇄 창) */
(()=>{
 const B=window.archiveBooks?.api;if(window.SCRAP_GUEST_MODE||!B||window.archiveLibSet)return;
 const {esc,uid,ds,short,num,norm,toast,put,sheet,refresh,C,cats,CATS,COLS,stName,ownName,pct,askName,addCat,newCol}=B;
 const VIEW=[['grid','그리드'],['list','리스트'],['shelf','책장'],['table','테이블'],['cal','캘린더']],MODE=[['quick','Quick'],['basic','Basic'],['detail','Detail'],['custom','Custom']];
 const ls={get:(k,d)=>{try{return localStorage.getItem(k)||d}catch{return d}},set:(k,v)=>{try{localStorage.setItem(k,v)}catch{}}};
 const tags=()=>{const m=new Map();for(const b of C().books)for(const t of b.tags||[])m.set(t,(m.get(t)||0)+1);return [...m].sort((a,b)=>b[1]-a[1]||a[0].localeCompare(b[0],'ko'))};
 let S=null;
 async function open(){if(S)return;await window.archiveBooks.load();if(S)return;const s=sheet('독서 설정');S=s;const w=s.w;let page='main',d=null,base='',busy=false;
  const FS=window.archiveNotes?.fields||[];const init=()=>{const g=window.archiveDash?.goal()||{y:24,m:3},a=C().set?.loanAlert;d={y:g.y,m:g.m,al:Number.isInteger(a)?a:3,view:ls.get('archive-shelf-view','grid'),mode:ls.get('archive-note-mode','basic'),f:[...(window.archiveNotes?.custom()||[])]};base=JSON.stringify(d)};init();
  const keep=()=>w.querySelectorAll('[data-v0]').forEach(i=>d[i.dataset.v0]=i.dataset.v0==='al'?+i.value:i.value);
  const dirty=()=>{keep();return JSON.stringify({...d,y:+d.y,m:+d.m})!==base};
  const close=()=>{s.close();S=null},safe=()=>{if(page==='main'&&dirty()&&!confirm('저장하지 않은 설정이 있습니다. 닫을까요?'))return;close()};
  const sel=(k,l)=>`<select data-v0="${k}" id="ls-${k}">${l.map(([v,n])=>`<option value="${v}"${String(d[k])===String(v)?' selected':''}>${n}</option>`).join('')}</select>`,row=(k,n,c)=>`<div class="ls-r"><label for="ls-${k}">${n}</label>${c}</div>`,inp=k=>`<span><input id="ls-${k}" data-v0="${k}" inputmode="numeric" maxlength="3" autocomplete="off" value="${esc(d[k])}"> 권</span>`;
  const main=()=>`<div class="lb-stop"><button type="button" class="memo-x" data-g="close" aria-label="닫기">✕</button><b>독서 설정</b><span></span></div>
   <section class="ls"><h4>분류 관리</h4><div class="plan-chips"><button type="button" data-g="pg" data-v="cat">카테고리 ${cats().length} ›</button><button type="button" data-g="pg" data-v="col">컬렉션 ${COLS.length+C().cols.length} ›</button><button type="button" data-g="pg" data-v="tag">키워드 ${tags().length} ›</button></div></section>
   <section class="ls"><h4>기록과 화면</h4>${row('mode','기본 작성 방식 <small>이 기기</small>',sel('mode',MODE))}${row('view','서재 기본 보기 <small>이 기기</small>',sel('view',VIEW))}<div class="ls-c"><span>Custom에서 적을 항목</span><div class="plan-chips">${FS.map(([k,n])=>`<button type="button" data-g="f" data-v="${k}" class="${d.f.includes(k)?'on':''}" aria-pressed="${d.f.includes(k)}">${n}</button>`).join('')}</div></div></section>
   <section class="ls"><h4>목표와 알림</h4>${row('y','연간 목표',inp('y'))}${row('m','월간 목표',inp('m'))}${row('al','대출 반납 알림',sel('al',[[0,'당일부터'],[1,'1일 전부터'],[3,'3일 전부터'],[5,'5일 전부터'],[7,'7일 전부터']]))}<p class="kh">알림은 독서 홈과 대출 관리 화면에 색으로 표시됩니다.</p></section>
   <section class="ls"><h4>공개 범위</h4><div class="plan-chips"><button type="button" class="on" aria-pressed="true">나만 보기</button></div><p class="kh">Library 기록은 게스트 화면에 나오지 않습니다. 링크 공유와 게스트 공개는 아직 만들지 않았습니다.</p></section>
   <section class="ls"><h4>데이터 내보내기</h4><div class="plan-chips"><button type="button" data-g="ex" data-v="json">⬇ JSON</button><button type="button" data-g="ex" data-v="md">⬇ Markdown</button><button type="button" data-g="ex" data-v="pdf">⬇ PDF</button></div><p class="kh">JSON은 사진까지 담은 보관용, Markdown과 PDF는 읽기용입니다. 되돌리기(복원)에는 오른쪽 위 메뉴의 전체 백업을 써 주세요.</p></section>
   <div class="lb-sfoot"><button type="button" class="btn" data-g="close">닫기</button><button type="button" class="btn primary" data-g="save">저장</button></div>`;
  const T={cat:'카테고리',col:'컬렉션',tag:'키워드'};
  const list=()=>{const n=(k,v)=>k==='cat'?C().books.filter(b=>b.cat===v).length:C().books.filter(b=>(b.cols||[]).includes(v)).length;
   const l=page==='cat'?cats().map(c=>({id:c,n:c,c:n('cat',c),fix:!!CATS[c]})):page==='col'?[...COLS.map(c=>({id:c.id,n:`${c.emoji} ${c.name}`,c:n('col',c.id),fix:true})),...C().cols.map(c=>({id:c.id,n:`${c.emoji||'📁'} ${c.name}`,c:n('col',c.id)}))]:tags().map(([t,c])=>({id:t,n:'#'+t,c}));
   return `<div class="lb-stop"><button type="button" class="memo-x" data-g="pg" data-v="main" aria-label="설정으로 돌아가기">‹</button><b>${T[page]} 관리</b><span></span></div>${page==='tag'?'<p class="kh">이름을 이미 있는 키워드로 바꾸면 하나로 합쳐집니다.</p>':''}<div class="ls-l">${l.map(x=>`<div><b>${esc(x.n)}</b><small>${x.c}권</small>${x.fix?'<em>기본</em>':`<button type="button" data-g="ren" data-v="${esc(x.id)}">이름 바꾸기</button><button type="button" data-g="del" data-v="${esc(x.id)}">삭제</button>`}</div>`).join('')||'<p class="none">아직 키워드가 없습니다.</p>'}</div>
    <div class="lb-sfoot">${page==='tag'?'':`<button type="button" class="btn primary" data-g="new">＋ 새 ${T[page]}</button>`}<button type="button" class="btn" data-g="pg" data-v="main">설정으로</button></div>`};
  const draw=(top)=>{const y=top?0:w.querySelector('.lb-spanel')?.scrollTop||0;w.innerHTML=`<div class="lb-spanel">${page==='main'?main():list()}</div>`;w.querySelector('.lb-spanel').scrollTop=y;w.focus({preventScroll:true})};draw();
  const books=async(f,g)=>{let ok=true;for(const b of C().books.filter(f)){const n=JSON.parse(JSON.stringify(b));g(n);if(!await put(n))ok=false}return ok};
  async function rename(id){const col=C().cols.find(c=>c.id===id),old=page==='col'?col?.name:id;if(!old)return;const n=await askName(`${T[page]} 이름 바꾸기`,'',old);if(!n||n===old)return;
   if(page==='tag'){const v=n.replace(/^#+/,'').replace(/,/g,' ').trim();if(!v)return;await books(b=>(b.tags||[]).includes(old),b=>b.tags=[...new Set(b.tags.map(t=>t===old?v:t))]);return}
   if(page==='cat'?cats().includes(n):[...COLS,...C().cols].some(c=>c.name===n)){toast(`같은 이름의 ${T[page]}가 있습니다.`.replace('컬렉션가','컬렉션이'));return}
   if(page==='col'){await put({...col,name:n,title:n});return}if(await B.setting({cats:C().set.cats.map(c=>c===old?n:c)}))await books(b=>b.cat===old,b=>b.cat=n)}
  async function remove(id){const col=C().cols.find(c=>c.id===id),nm=page==='col'?col?.name:id;if(!confirm(`${T[page]} '${nm}'을(를) 삭제할까요?\n책은 그대로 남고 이 ${T[page]}만 빠집니다.`))return;
   if(page==='tag')await books(b=>(b.tags||[]).includes(id),b=>b.tags=b.tags.filter(t=>t!==id));else if(page==='col')await put({...col,deletedAt:new Date().toISOString()});else if(await B.setting({cats:C().set.cats.filter(c=>c!==id)}))await books(b=>b.cat===id,b=>b.cat='')}
  w.addEventListener('keydown',e=>{if(e.key==='Escape'){e.stopPropagation();if(page==='main')safe();else{page='main';draw(true)}}});
  w.addEventListener('click',async e=>{const t=e.target.closest('[data-g]');if(!t||busy)return;const k=t.dataset.g,v=t.dataset.v;busy=true;try{
   if(k==='close')safe();else if(k==='pg'){if(page==='main')keep();page=v;draw(true)}
   else if(k==='f'){keep();d.f=d.f.includes(v)?d.f.filter(x=>x!==v):FS.map(x=>x[0]).filter(x=>x===v||d.f.includes(x));draw();w.querySelector(`[data-g=f][data-v="${v}"]`)?.focus({preventScroll:true})}
   else if(['ren','del','new'].includes(k)){if(k==='ren')await rename(v);else if(k==='del')await remove(v);else if(page==='cat'){const n=await askName('새 카테고리','예: 여행');if(n)await addCat(n)}else await newCol();await window.archiveBooks.load();draw();refresh()}
   else if(k==='ex')await exportAs(v);
   else if(k==='save'){keep();if(!/^\d+$/.test(String(d.y).trim())||!/^\d+$/.test(String(d.m).trim())){toast('목표 권수를 숫자로 적어 주세요.');w.querySelector('#ls-y').focus();return}
    if(!await B.setting({goalY:num(d.y),goalM:num(d.m),loanAlert:d.al,noteFields:d.f}))return;ls.set('archive-shelf-view',d.view);ls.set('archive-note-mode',d.mode);window.archiveBooks.setView(d.view);close();toast('설정을 저장했습니다.');refresh()}}finally{busy=false}})}
 /* ── 내보내기 ── */
 function download(name,text,type){const u=URL.createObjectURL(new Blob([text],{type})),a=document.createElement('a');a.href=u;a.download=name;document.body.append(a);a.click();a.remove();setTimeout(()=>URL.revokeObjectURL(u),30000)}
 /* 책 한 권을 [종류, 글] 줄로 풀기 → Markdown과 인쇄 화면이 함께 씀 */
 function outline(){const N=window.archiveNotes,K=window.archiveKnow,o=[],KN={summary:'요약',think:'생각',ask:'질문',idea:'아이디어',act:'실천'},AF={review:'독후감',learned:'배운 점',apply:'적용할 내용',ask:'추가 질문'};
  const st=['read','again','done','want','hold','stop'];
  for(const b of [...C().books].sort((x,y)=>st.indexOf(x.status)-st.indexOf(y.status)||x.title.localeCompare(y.title,'ko'))){o.push(['h2',b.title]);
   for(const [k,v] of [['저자',b.author],['번역자',b.translator],['출판사',b.publisher],['ISBN',b.isbn],['상태',stName(b.status)+(b.pages&&b.status!=='want'?` · ${pct(b)}% (${b.status==='done'?b.pages:b.page||0} / ${b.pages}쪽)`:'')],['보유',ownName(b.own)],['카테고리',b.cat],['키워드',(b.tags||[]).join(', ')],['기간',[b.start,b.end].some(Boolean)?`${b.start||'?'} ~ ${b.end||''}`:''],['평점',b.ev?.rating?`${b.ev.rating} / 5`:'']])if(v)o.push(['li',`${k}: ${v}`]);
   for(const [k,n] of Object.entries(AF))if(b.after?.[k])o.push(['h3',n],['p',b.after[k]]);
   const l=N.ofBook(b.id);if(l.length)o.push(['h3',`독서 노트 ${l.length}개`]);for(const n of [...l].reverse()){o.push(['h4',[n.date,n.to&&(n.from&&n.from<n.to?`p.${n.from}–${n.to}`:`p.${n.to}`),n.min&&N.dur(n.min),n.chapter].filter(Boolean).join(' · ')]);for(const [k,t] of Object.entries(KN))if(n.body?.[k])o.push(['p',`${t}: ${n.body[k]}`]);for(const q of n.quotes||[])o.push(['q',q.text+(q.page?` (p.${q.page})`:'')+(q.memo?`\n— ${q.memo}`:'')]);for(const u of n.urls||[])o.push(['li',u])}
   const m=C().items.filter(i=>i.bookId===b.id&&i.kind!=='concept');if(m.length){o.push(['h3','따로 모은 기록']);for(const i of m)o.push([i.kind==='quote'?'q':'p',(KN[i.kind]?KN[i.kind]+': ':'')+i.text+(i.page?` (p.${i.page})`:'')+(i.memo?`\n— ${i.memo}`:'')])}}
  const ids=new Set(C().books.map(b=>b.id)),rest=C().items.filter(i=>i.kind!=='concept'&&!ids.has(i.bookId)),orph=C().notes.filter(n=>!ids.has(n.bookId));if(rest.length||orph.length){o.push(['h2','책과 이어지지 않은 기록']);for(const i of rest)o.push([i.kind==='quote'?'q':'p',i.text+(i.memo?`\n— ${i.memo}`:'')]);for(const n of orph)o.push(['p',`${n.date} · ${n.bookTitle||'삭제된 책'}: ${N.plain(n)}`])}
  const c=K?.items('concept')||[];if(c.length){o.push(['h2','개념 사전']);for(const i of c){const x=K.view(i);o.push(['li',`${x.term}: ${x.meaning||'뜻 미입력'}${i.example?` / 활용: ${i.example}`:''}`])}}return o}
 async function exportAs(k){await window.archiveBooks.load();if(!C().books.length&&!C().items.length){toast('내보낼 기록이 없습니다.');return}const day=ds();
  if(k==='json'){const recs=(await window.archiveRecords.all()).filter(r=>['book','bcol','bnote','kitem'].includes(r.type)||r.id==='lib-settings');download(`library-${day}.json`,JSON.stringify({format:'library-export',version:1,exportedAt:new Date().toISOString(),records:recs},null,1),'application/json');toast('JSON 파일을 만들었습니다.');return}
  const o=outline(),title=`Library · ${day}`;
  if(k==='md'){const e=s=>String(s).replace(/([\\`*_\[\]<>#])/g,'\\$1'),br=s=>e(s).replace(/\n/g,'  \n');download(`library-${day}.md`,`# ${title}\n\n`+o.map(([t,s])=>({h2:`\n## ${e(s)}\n`,h3:`\n### ${e(s)}\n`,h4:`\n#### ${e(s)}\n`,li:`- ${e(s).replace(/\n/g,' ')}`,p:`\n${br(s)}\n`,q:`\n${e(s).split('\n').map(x=>'> '+x).join('\n')}\n`})[t]).join('\n')+'\n','text/markdown;charset=utf-8');toast('Markdown 파일을 만들었습니다.');return}
  document.getElementById('lbPrint')?.remove();const p=document.createElement('div');p.id='lbPrint';p.innerHTML=`<h1>${esc(title)}</h1>`+o.map(([t,s])=>{const g={li:'p',q:'blockquote'}[t]||t;return `<${g}${t==='li'?' class="li"':''}>${esc(s).replace(/\n/g,'<br>')}</${g}>`}).join('');document.body.append(p);const old=document.title;document.title=`library-${day}`;
  const done=()=>{document.title=old;p.remove();removeEventListener('afterprint',done)};addEventListener('afterprint',done);toast("인쇄 창에서 'PDF로 저장'을 골라 주세요.");setTimeout(()=>window.print(),120)}
 window.archiveLibSet={open};
})();
