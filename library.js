/* library-20261223: Archive 첫 화면 · Library(도서 아카이브) 1단계 골격
   - Archive 첫 화면: Scrap · Library 카드, 최근 기록 블록(간략 보기 · 끌어서 순서 변경)
   - Library: 탭 6개와 설정 버튼의 빈 틀 (내용은 단계별로 채움)
   - 이 단계에서는 기록 데이터를 새로 만들거나 고치지 않음. 화면 상태(순서 · 간략 보기)만 이 기기에 저장 */
(()=>{
 if(window.SCRAP_GUEST_MODE||window.archiveLib)return;
 const esc=s=>String(s??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
 const IC={
  dictionary:'<path d="M6 3h12a1 1 0 0 1 1 1v16a1 1 0 0 1-1 1H6a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2z"/><path d="M4 18a2 2 0 0 1 2-1h13M9 13l2.7-7 2.7 7M10 10.8h3.5"/>',
  scrap:'<path d="M7 3h10a1 1 0 0 1 1 1v17l-6-4-6 4V4a1 1 0 0 1 1-1z"/>',
  library:'<path d="M5 4h3v16H5zM10 4h3v16h-3z"/><path d="M15.4 5.3l2.9-.8 3.5 14.6-2.9.8z"/>',
  gear:'<circle cx="12" cy="12" r="3"/><path d="M19.4 15a1.7 1.7 0 0 0 .3 1.8l.1.1a2 2 0 1 1-2.8 2.8l-.1-.1a1.7 1.7 0 0 0-1.8-.3 1.7 1.7 0 0 0-1 1.5V21a2 2 0 1 1-4 0v-.1a1.7 1.7 0 0 0-1.1-1.5 1.7 1.7 0 0 0-1.8.3l-.1.1a2 2 0 1 1-2.8-2.8l.1-.1a1.7 1.7 0 0 0 .3-1.8 1.7 1.7 0 0 0-1.5-1H3a2 2 0 1 1 0-4h.1a1.7 1.7 0 0 0 1.5-1.1 1.7 1.7 0 0 0-.3-1.8l-.1-.1a2 2 0 1 1 2.8-2.8l.1.1a1.7 1.7 0 0 0 1.8.3H9a1.7 1.7 0 0 0 1-1.5V3a2 2 0 1 1 4 0v.1a1.7 1.7 0 0 0 1 1.5 1.7 1.7 0 0 0 1.8-.3l.1-.1a2 2 0 1 1 2.8 2.8l-.1.1a1.7 1.7 0 0 0-.3 1.8V9a1.7 1.7 0 0 0 1.5 1H21a2 2 0 1 1 0 4h-.1a1.7 1.7 0 0 0-1.5 1z"/>',
  home:'<path d="M4 11l8-7 8 7v9h-5v-6H9v6H4z"/>',
  shelf:'<path d="M4 20h16M6 20V6h3v14M11 20V4h3v16M16.5 20l-1.5-12 3-.4 1.5 12"/>',
  notes:'<path d="M5 4h10l4 4v12H5z"/><path d="M15 4v4h4M8 12h8M8 16h5"/>',
  knowledge:'<path d="M9 18h6M10 21h4M12 3a6 6 0 0 0-4 10.5c.8.8 1 1.5 1 2.5h6c0-1 .2-1.7 1-2.5A6 6 0 0 0 12 3z"/>',
  loans:'<rect x="3" y="5" width="18" height="16" rx="2"/><path d="M3 10h18M8 3v4M16 3v4M9 15l2 2 4-4"/>',
  stats:'<path d="M4 20V10M10 20V4M16 20v-7M22 20H2"/>'};
 const icon=(n,s=22)=>`<svg width="${s}" height="${s}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">${IC[n]||''}</svg>`;
 /* [주소 이름, 탭 이름, 빈 화면 제목, 설명, 열리는 단계] */
 const TABS=[
  ['home','독서 홈','독서 홈을 준비하고 있습니다','지금 읽는 책 · 독서 목표 · 대출 알림 · 오늘의 문장을 한눈에 보는 화면입니다.',5],
  ['shelf','나의 서재','아직 등록한 책이 없습니다','책을 등록하고 상태 · 카테고리 · 컬렉션으로 나누어 보는 서재입니다.',2],
  ['notes','독서 노트','아직 독서 노트가 없습니다','읽은 날짜 · 쪽수 · 요약 · 문장 · 생각을 회차별로 남기는 곳입니다.',3],
  ['knowledge','지식 보관함','아직 모은 지식이 없습니다','책에서 모은 문장 · 개념 · 아이디어 · 질문 · 실천 항목을 보관합니다.',4],
  ['loans','대출 관리','아직 대출 기록이 없습니다','대출 희망 · 예약 · 대출 중 · 반납 완료를 단계별로 관리합니다.',5],
  ['stats','독서 통계','아직 통계가 없습니다','월별 완독 · 분야별 비율 · 독서 잔디 · 연간 결산을 보여 줍니다.',6]];
 /* ── 화면 상태(이 기기에만 저장) ── */
 const KEY='archive-blocks-v1';
 const ui={order:[],compact:false};
 try{const s=JSON.parse(localStorage.getItem(KEY)||'{}');if(Array.isArray(s.order))ui.order=s.order.filter(x=>typeof x==='string');ui.compact=s.compact===true}catch{}
 const save=()=>{try{localStorage.setItem(KEY,JSON.stringify(ui))}catch{}};
 /* ── 최근 기록 블록: 아카이브가 늘면 이 목록에 한 줄 추가 → 저장된 순서 맨 아래에 자동으로 붙음 ── */
 const fmt=s=>{const d=new Date(s);return isNaN(d)?'':`${d.getMonth()+1}. ${d.getDate()}.`};
 const plat=k=>k==='naverblog'?'블로그':k==='twitter'?'X':k==='instagram'?'인스타그램':platforms[k]?.name||'';
 const recentPosts=()=>[...posts].sort((a,b)=>String(b.createdAt||'').localeCompare(String(a.createdAt||''))).slice(0,10);
 const BLOCKS=[
  {id:'reading',cls:'read',name:'최근 독서 기록',cnt:'Library · 최근 2개',body:()=>window.archiveNotes?.cached()||'<p class="lb-blk-empty">아직 독서 기록이 없습니다. 독서 노트에 기록하면 최근 2개가 여기에 나옵니다.</p>'},
  {id:'scrap',cls:'scrap',name:'최근 스크랩',cnt:'Scrap · 최근 10개',scroll:true,body:()=>recentPosts().map(p=>`<button type="button" class="lb-row" data-area-post="${esc(p.id)}"><span class="lb-badge">${esc(plat(p.platform))}</span><span class="t">${esc(p.title||'제목 없음')}</span><span class="m">${fmt(p.createdAt)}</span></button>`).join('')||'<p class="lb-blk-empty">아직 스크랩이 없습니다.</p>'}];
 const ordered=()=>{const known=ui.order.map(id=>BLOCKS.find(b=>b.id===id)).filter((b,i,a)=>b&&a.indexOf(b)===i);return [...known,...BLOCKS.filter(b=>!known.includes(b))]};
 const blockHtml=b=>`<section class="lb-blk ${b.cls}" data-blk="${b.id}" aria-label="${b.name}"><header><button type="button" class="lb-grip" aria-label="${b.name} 순서 변경 (끌거나 위 · 아래 화살표 키)">⋮⋮</button><b>${b.name}</b><span class="lb-cnt">${b.cnt}</span><button type="button" class="lb-chev" data-lb-compact aria-label="${ui.compact?'펼쳐 보기':'간략 보기'}">${ui.compact?'▸':'▾'}</button></header>${b.scroll?'<div class="lb-sbar" aria-hidden="true"><i></i></div>':''}<div class="lb-blk-body${b.scroll?' scroll':''}"${b.scroll?` tabindex="0" role="group" aria-label="${b.name} 목록"`:''}>${b.body()}</div></section>`;
 const head=(t,d)=>`<div class="section-head"><div><h2>${t}</h2><h3>${d}</h3></div></div>`;
 function viewArchive(v){
  const keep=v.querySelector('.lb-blk-body.scroll')?.scrollTop||0;
  v.innerHTML=head('Archive','스크랩 · 도서 아카이브 · 사전')+`
  <div class="area-cards">
   <button type="button" class="panel area-card" data-area="scrap">${icon('scrap',26)}<div><strong>Scrap</strong><div class="muted">플랫폼 ${Object.keys(platforms).length}개 · 폴더 ${folders.length}개 · 스크랩 ${posts.length}개</div></div><span class="muted">열기 →</span></button>
   <button type="button" class="panel area-card" data-area="library/home">${icon('library',26)}<div><strong>Library</strong><div class="muted" id="lbCount">도서 아카이브</div></div><span class="muted">열기 →</span></button>
   <button type="button" class="panel area-card" data-area="dictionary">${icon('dictionary',26)}<div><strong>Dictionary</strong><div class="muted">사전 · 한국어 · 중국어 · 일본어 · 영어</div></div><span class="muted">열기 →</span></button>
   <div class="panel area-card lb-new"><b>＋ 새 아카이브</b><span>영화 · 전시 · 강의 등 — 추후 추가</span></div>
  </div>
  <div class="lb-blk-head"><div><b>최근 기록</b><span>블록 왼쪽 ⋮⋮ 를 끌어서 순서 변경</span></div><button type="button" class="lb-compact${ui.compact?' on':''}" data-lb-compact aria-pressed="${ui.compact}">${ui.compact?'펼쳐 보기':'간략 보기'}</button></div>
  <div class="lb-blks${ui.compact?' compact':''}">${ordered().map(blockHtml).join('')}<section class="lb-blk fut"><header><b>새 아카이브 블록</b><span class="lb-cnt">아카이브가 추가되면 이 아래로 자동 생성</span></header></section></div>`;
  window.archiveNotes?.recent().then(()=>{const b=v.querySelector('[data-blk="reading"] .lb-blk-body');if(b)b.innerHTML=BLOCKS[0].body()}).catch(()=>{});
  window.archiveBooks?.count().then(n=>{const c=document.getElementById('lbCount');if(c)c.textContent=n.all?`도서 ${n.all}권 · 읽는 중 ${n.read} · 완독 ${n.done}`:'도서 아카이브 · 첫 책을 등록해 보세요'}).catch(()=>{});
  v.querySelectorAll('.lb-blk-body.scroll').forEach(b=>{b.scrollTop=keep;scrollbar(b)});
 }
 /* 휴대폰은 기본 스크롤 막대가 숨겨지므로 항상 보이는 막대를 직접 그림 */
 function scrollbar(body){const bar=body.parentNode.querySelector('.lb-sbar'),th=bar.firstElementChild;
  const sync=()=>{const over=body.scrollHeight-body.clientHeight;bar.hidden=over<2;if(bar.hidden)return;const H=bar.clientHeight,h=Math.max(28,H*body.clientHeight/body.scrollHeight);th.style.height=h+'px';th.style.transform=`translateY(${(H-h)*body.scrollTop/over}px)`};
  body.addEventListener('scroll',sync,{passive:true});new ResizeObserver(sync).observe(body);sync();
  bar.addEventListener('pointerdown',e=>{e.preventDefault();bar.setPointerCapture(e.pointerId);const y0=e.clientY,s0=body.scrollTop,k=(body.scrollHeight-body.clientHeight)/Math.max(1,bar.clientHeight-th.offsetHeight);
   const mv=x=>{body.scrollTop=s0+(x.clientY-y0)*k},up=()=>{bar.removeEventListener('pointermove',mv);bar.removeEventListener('pointerup',up);bar.removeEventListener('pointercancel',up)};
   bar.addEventListener('pointermove',mv);bar.addEventListener('pointerup',up);bar.addEventListener('pointercancel',up)})}
 /* ── 끌어서 순서 변경: 마우스는 바로, 손가락은 길게 누른 뒤 ── */
 let drag=null,press=null;
 const cancelPress=()=>{if(press){clearTimeout(press.t);press=null}};
 const saveOrder=box=>{ui.order=[...box.querySelectorAll('.lb-blk[data-blk]')].map(b=>b.dataset.blk);save()};
 /* 끄는 카드는 손가락보다 조금 아래(54px)에 그려 '여기에 놓기' 칸이 가려지지 않게 함 */
 function begin(blk,x,y,id){const box=blk.parentNode,r=blk.getBoundingClientRect(),br=box.getBoundingClientRect();
  const drop=document.createElement('div');drop.className='lb-drop';drop.textContent='여기에 놓기';if(ui.compact)drop.style.width=r.width+'px';
  box.style.minHeight=br.height+'px';blk.before(drop);
  blk.style.width=r.width+'px';blk.style.height=r.height+'px';blk.classList.add('lift');box.classList.add('dragging');
  drag={blk,box,drop,dx:x-r.left,dy:y-r.top-54,x,y,id};move();tick()}
 function move(){const {blk,box,drop,dx,dy,x,y}=drag,br=box.getBoundingClientRect();
  blk.style.left=x-dx-br.left+'px';blk.style.top=y-dy-br.top+'px';
  const others=[...box.querySelectorAll('.lb-blk[data-blk]')].filter(b=>b!==blk);
  const next=others.find(b=>{const r=b.getBoundingClientRect();return ui.compact?(y<r.top||(y<=r.bottom&&x<r.left+r.width/2)):y<r.top+r.height/2});
  const ref=next||box.querySelector('.lb-blk.fut');if(drop.nextElementSibling!==ref&&!(drop.nextElementSibling===blk&&blk.nextElementSibling===ref))ref.before(drop)}
 function tick(){if(!drag)return;const m=70,b=innerHeight-m-(matchMedia('(max-width:699px)').matches?70:0),d=drag.y<m?-8:drag.y>b?8:0;if(d){scrollBy(0,d);move()}requestAnimationFrame(tick)}
 function end(ok){cancelPress();if(!drag)return;const {blk,box,drop}=drag;drag=null;
  if(ok)drop.replaceWith(blk);else drop.remove();
  blk.classList.remove('lift');blk.removeAttribute('style');box.classList.remove('dragging');box.style.minHeight='';
  if(ok&&box.isConnected)saveOrder(box);if(!box.isConnected||pending){pending=false;window.archiveRefresh?.()}}
 let pending=false;
 document.addEventListener('pointerdown',e=>{const g=e.target.closest?.('.lb-grip');if(!g||drag||(e.pointerType==='mouse'&&e.button!==0))return;const blk=g.closest('.lb-blk');
  if(e.pointerType==='touch'){cancelPress();const {clientX:x,clientY:y,pointerId:id}=e;press={x,y,id,t:setTimeout(()=>{press=null;navigator.vibrate?.(12);if(blk.isConnected)begin(blk,x,y,id)},350)}}
  else{e.preventDefault();g.focus({preventScroll:true});begin(blk,e.clientX,e.clientY,e.pointerId)}});
 addEventListener('pointermove',e=>{if(press&&e.pointerId===press.id&&Math.hypot(e.clientX-press.x,e.clientY-press.y)>8)cancelPress();if(drag&&e.pointerId===drag.id){drag.x=e.clientX;drag.y=e.clientY;move()}});
 addEventListener('pointerup',e=>{if(press&&e.pointerId===press.id)cancelPress();if(drag&&e.pointerId===drag.id)end(true)});
 addEventListener('pointercancel',e=>{if(press&&e.pointerId===press.id)cancelPress();if(drag&&e.pointerId===drag.id)end(false)});
 document.addEventListener('touchmove',e=>{if(drag&&e.cancelable)e.preventDefault()},{passive:false});
 document.addEventListener('contextmenu',e=>{if(e.target.closest?.('.lb-grip'))e.preventDefault()});
 document.addEventListener('keydown',e=>{
  if(e.key==='Escape'){if(drag)end(false);else closeSettings();return}
  const g=e.target.closest?.('.lb-grip');if(!g||drag)return;const up=e.key==='ArrowUp'||e.key==='ArrowLeft',dn=e.key==='ArrowDown'||e.key==='ArrowRight';if(!up&&!dn)return;
  e.preventDefault();const blk=g.closest('.lb-blk'),o=up?blk.previousElementSibling:blk.nextElementSibling;if(!o?.dataset.blk)return;up?o.before(blk):o.after(blk);saveOrder(blk.parentNode);g.focus()});
 /* ── Library ── */
 function viewLibrary(v,tab){const T=TABS.find(t=>t[0]===tab)||TABS[0];
  const top=head('Library','도서 아카이브 · 읽는 책과 기록을 한곳에')+`
  <div class="lb-tabs"><div class="area-seg" role="tablist">${TABS.map(t=>`<button type="button" role="tab" data-area="library/${t[0]}" class="${t===T?'on':''}" aria-selected="${t===T}">${icon(t[0],17)}${t[1]}</button>`).join('')}</div><button type="button" class="lb-gear" data-lb-settings aria-label="독서 설정" title="독서 설정">${icon('gear',18)}<span>설정</span></button></div>`;
  if(T[0]==='stats'&&window.archiveStats)return window.archiveStats.viewStats(v,top);
  if(T[0]==='home'&&window.archiveDash)return window.archiveDash.viewDash(v,top);
  if(T[0]==='loans'&&window.archiveLoans)return window.archiveLoans.viewLoans(v,top);
  if(T[0]==='knowledge'&&window.archiveKnow)return window.archiveKnow.viewKnow(v,top);
  if(T[0]==='notes'&&window.archiveNotes)return window.archiveNotes.viewNotes(v,top);
  if(T[0]==='shelf'&&window.archiveBooks)return window.archiveBooks.viewShelf(v,top);
  v.innerHTML=top+`<div class="panel area-empty">${icon(T[0],34)}<b>${T[2]}</b><p>${T[3]}</p><span class="area-stage">${T[4]}단계에서 열립니다</span></div>`;centerTab(v)}
 function centerTab(v){const seg=v.querySelector('.area-seg'),on=seg.querySelector('.on');seg.scrollLeft=on.offsetLeft-seg.offsetLeft-(seg.clientWidth-on.offsetWidth)/2}
 let sheet=null,back=null;
 function closeSettings(){if(!sheet)return;sheet.remove();sheet=null;if(back?.isConnected)back.focus();back=null}
 function openSettings(from){closeSettings();back=from;sheet=document.createElement('div');sheet.className='lb-modal-bg';
  sheet.innerHTML=`<div class="lb-modal" role="dialog" aria-modal="true" aria-labelledby="lbSetT"><div class="lb-h"><b id="lbSetT">독서 설정</b><span>Library 전체에 적용</span></div>
   ${[['분류 관리','카테고리 · 컬렉션 · 키워드'],['기록과 화면','기록 템플릿 · 기본 보기 방식'],['목표와 알림','연간 · 월간 목표 · 대출 반납 알림'],['공개 범위','나만 보기 · 공유 범위'],['데이터 내보내기','JSON · Markdown · PDF']].map(([a,b])=>`<div class="lb-set"><em>${a}</em><span>${b}</span></div>`).join('')}
   <div class="lb-set-f"><span class="area-stage">6단계에서 열립니다</span><button type="button" class="btn" data-lb-close>닫기</button></div></div>`;
  document.body.append(sheet);sheet.querySelector('[data-lb-close]').focus()}
 document.addEventListener('click',e=>{const t=e.target;if(!t.closest)return;
  if(t.closest('[data-lb-compact]')){ui.compact=!ui.compact;save();viewArchive(document.getElementById('view'));document.querySelector('.lb-compact')?.focus({preventScroll:true});queueMicrotask(()=>window.scrapFontApply?.());return}
  const g=t.closest('[data-lb-settings]');if(g){if(window.archiveLibSet)window.archiveLibSet.open();else openSettings(g);return}
  if(sheet&&(t===sheet||t.closest('[data-lb-close]')))closeSettings()});
 window.archiveLib={tabs:TABS.map(t=>[t[0],t[1]]),
  viewArchive:v=>{if(drag&&drag.box.isConnected){pending=true;return}viewArchive(v)},viewLibrary,centerTab};
})();
