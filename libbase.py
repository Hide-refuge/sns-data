# Library 1단계(골격) 적용 스크립트 — 저장소 맨 위 폴더에서: python3 libbase.py
# 고치는 파일: areas.js, index.html / 새 파일: library.js, library.css
import hashlib, os, sys
md = lambda b: hashlib.md5(b).hexdigest()
BEFORE = {'areas.js': '65fe5e0f521db7bb3b6e5dfa24416221', 'index.html': '6acfb08b52c64195cbbfeee15ce853a1'}
AFTER = {'areas.js': 'f67bca1652e4d917aa6d78f54c5bda0f', 'index.html': 'c5416ff06e5729a6c1c44d700a48b99d', 'library.js': 'd14de5acd4c7bcf27df8e82411185c02', 'library.css': 'e5dfcaab791d8484967a35b94a34c353'}
EDITS = [('areas.js', '  records:\'<path d="M5 4h10l4 4v12H5z"/>', '  archive:\'<rect x="3" y="4" width="18" height="5" rx="1.2"/><path d="M5 9v10a1 1 0 0 0 1 1h12a1 1 0 0 0 1-1V9M10 13h4"/>\',\n  records:\'<path d="M5 4h10l4 4v12H5z"/>'), ('areas.js', "  records:{name:'Memories',ko:", "  archive:{name:'Archive',ko:'스크랩 · 도서 아카이브',sub:[['scrap','Scrap'],['library','Library']]}, /* library-20261223 */\n  library:{name:'Library',ko:'도서 아카이브',sub:window.archiveLib?.tabs||[['home','독서 홈']]},\n  records:{name:'Memories',ko:"), ('areas.js', "sub:{records:'memo',work:'schedule',story:'words'}", "sub:{records:'memo',work:'schedule',story:'words',library:'home'}"), ('areas.js', ":st.area==='home'?'#/':'#/@'+", ":st.area==='home'?'#/':st.area==='archive'?'#/@archive':'#/@'+"), ('areas.js', '(records|work|scrap|story)(?:', '(records|work|scrap|story|archive|library)(?:'), ('areas.js', 'const home=c.querySelector(\'[data-nav="home"]\');\n   if(home){home.textContent=\'Home\';', 'const home=c.querySelector(\'[data-nav="home"]\');\n   if(home){home.textContent=\'Home\';const s0=document.createElement(\'span\');s0.textContent=\'›\';const ar=document.createElement(\'button\');ar.type=\'button\';ar.dataset.area=\'archive\';ar.textContent=\'Archive\';'), ('areas.js', 'if(route.platform)home.after(sep,b);', 'if(route.platform)home.after(s0,ar,sep,b);'), ('areas.js', 'home.after(sep,s2)}}}', 'home.after(s0,ar,sep,s2)}}}'), ('areas.js', 'Work · Memories · Story · Scrap으로 이동합니다.', 'Work · Memories · Story · Archive로 이동합니다.'), ('areas.js', 'data-area="scrap">${icon(\'scrap\',26)}<div><strong>Scrap</strong><div class="muted">플랫폼 4개 · 폴더 ${nF}개 · 스크랩 ${nP}개</div>', 'data-area="archive">${icon(\'archive\',26)}<div><strong>Archive</strong><div class="muted">Scrap · Library · 폴더 ${nF}개 · 스크랩 ${nP}개</div>'), ('areas.js', "  if(st.area==='home')drawHome(v);else", '  if(st.area===\'archive\'||st.area===\'library\'){const L=window.archiveLib,sub=st.sub.library;\n   crumb(st.area===\'archive\'?[[\'archive\',\'Archive\']]:[[\'archive\',\'Archive\'],[\'library/home\',\'Library\'],[\'library/\'+sub,AREAS.library.sub.find(x=>x[0]===sub)[1]]]);\n   if(!L)v.innerHTML=\'<div class="warning">화면을 불러오지 못했습니다. 새로고침해 주세요.</div>\';else if(st.area===\'archive\')L.viewArchive(v);else L.viewLibrary(v,sub);\n   queueMicrotask(()=>window.scrapFontApply?.());return}\n  if(st.area===\'home\')drawHome(v);else'), ('areas.js', " tab.innerHTML=['work','records','story','scrap'].map", " tab.innerHTML=['work','records','story','archive'].map"), ('areas.js', "  ['work','records','story','scrap'].map(k=>`<div", "  ['work','records','story','archive'].map(k=>`<div"), ('areas.js', 'data-area="${k}/${s}" data-areasub="${k}/${s}">', 'data-area="${k===\'archive\'?(s===\'library\'?\'library/home\':s):k+\'/\'+s}" data-areasub="${k}/${s}">'), ('areas.js', "const cur=PAGE[st.area]?PAGE[st.area][0]:st.area,sub=PAGE[st.area]?PAGE[st.area][1]:cur==='scrap'?route.platform:st.sub[cur];", "const inA=st.area==='scrap'||st.area==='library',cur=PAGE[st.area]?PAGE[st.area][0]:inA?'archive':st.area,sub=PAGE[st.area]?PAGE[st.area][1]:inA?st.area:st.sub[cur];"), ('index.html', '<script src="./areas.js?v=lock-20261220"></script>', '<link rel="stylesheet" href="./library.css?v=library-20261223"><script src="./library.js?v=library-20261223"></script><script src="./areas.js?v=library-20261223"></script>')]
NEW = {'library.js': r'''/* library-20261223: Archive 첫 화면 · Library(도서 아카이브) 1단계 골격
   - Archive 첫 화면: Scrap · Library 카드, 최근 기록 블록(간략 보기 · 끌어서 순서 변경)
   - Library: 탭 6개와 설정 버튼의 빈 틀 (내용은 단계별로 채움)
   - 이 단계에서는 기록 데이터를 새로 만들거나 고치지 않음. 화면 상태(순서 · 간략 보기)만 이 기기에 저장 */
(()=>{
 if(window.SCRAP_GUEST_MODE||window.archiveLib)return;
 const esc=s=>String(s??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
 const IC={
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
  {id:'reading',cls:'read',name:'최근 독서 기록',cnt:'Library · 최근 2개',body:()=>'<p class="lb-blk-empty">아직 독서 기록이 없습니다. 독서 노트가 열리면 최근 2개가 여기에 나옵니다.</p>'},
  {id:'scrap',cls:'scrap',name:'최근 스크랩',cnt:'Scrap · 최근 10개',scroll:true,body:()=>recentPosts().map(p=>`<button type="button" class="lb-row" data-area-post="${esc(p.id)}"><span class="lb-badge">${esc(plat(p.platform))}</span><span class="t">${esc(p.title||'제목 없음')}</span><span class="m">${fmt(p.createdAt)}</span></button>`).join('')||'<p class="lb-blk-empty">아직 스크랩이 없습니다.</p>'}];
 const ordered=()=>{const known=ui.order.map(id=>BLOCKS.find(b=>b.id===id)).filter((b,i,a)=>b&&a.indexOf(b)===i);return [...known,...BLOCKS.filter(b=>!known.includes(b))]};
 const blockHtml=b=>`<section class="lb-blk ${b.cls}" data-blk="${b.id}" aria-label="${b.name}"><header><button type="button" class="lb-grip" aria-label="${b.name} 순서 변경 (끌거나 위 · 아래 화살표 키)">⋮⋮</button><b>${b.name}</b><span class="lb-cnt">${b.cnt}</span><button type="button" class="lb-chev" data-lb-compact aria-label="${ui.compact?'펼쳐 보기':'간략 보기'}">${ui.compact?'▸':'▾'}</button></header>${b.scroll?'<div class="lb-sbar" aria-hidden="true"><i></i></div>':''}<div class="lb-blk-body${b.scroll?' scroll':''}"${b.scroll?` tabindex="0" role="group" aria-label="${b.name} 목록"`:''}>${b.body()}</div></section>`;
 const head=(t,d)=>`<div class="section-head"><div><h2>${t}</h2><h3>${d}</h3></div></div>`;
 function viewArchive(v){
  const keep=v.querySelector('.lb-blk-body.scroll')?.scrollTop||0;
  v.innerHTML=head('Archive','스크랩 · 도서 아카이브 — 앞으로 아카이브 종류가 늘어나면 여기에 추가됩니다')+`
  <div class="area-cards">
   <button type="button" class="panel area-card" data-area="scrap">${icon('scrap',26)}<div><strong>Scrap</strong><div class="muted">플랫폼 ${Object.keys(platforms).length}개 · 폴더 ${folders.length}개 · 스크랩 ${posts.length}개</div></div><span class="muted">열기 →</span></button>
   <button type="button" class="panel area-card" data-area="library/home">${icon('library',26)}<div><strong>Library</strong><div class="muted">도서 아카이브 · 준비 중</div></div><span class="muted">열기 →</span></button>
   <div class="panel area-card lb-new"><b>＋ 새 아카이브</b><span>영화 · 전시 · 강의 등 — 추후 추가</span></div>
  </div>
  <div class="lb-blk-head"><div><b>최근 기록</b><span>블록 왼쪽 ⋮⋮ 를 끌어서 순서 변경</span></div><button type="button" class="lb-compact${ui.compact?' on':''}" data-lb-compact aria-pressed="${ui.compact}">${ui.compact?'펼쳐 보기':'간략 보기'}</button></div>
  <div class="lb-blks${ui.compact?' compact':''}">${ordered().map(blockHtml).join('')}<section class="lb-blk fut"><header><b>새 아카이브 블록</b><span class="lb-cnt">아카이브가 추가되면 이 아래로 자동 생성</span></header></section></div>`;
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
  v.innerHTML=head('Library','도서 아카이브 · 읽는 책과 기록을 한곳에')+`
  <div class="lb-tabs"><div class="area-seg" role="tablist">${TABS.map(t=>`<button type="button" role="tab" data-area="library/${t[0]}" class="${t===T?'on':''}" aria-selected="${t===T}">${icon(t[0],17)}${t[1]}</button>`).join('')}</div><button type="button" class="lb-gear" data-lb-settings aria-label="독서 설정" title="독서 설정">${icon('gear',18)}<span>설정</span></button></div>
  <div class="panel area-empty">${icon(T[0],34)}<b>${T[2]}</b><p>${T[3]}</p><span class="area-stage">${T[4]}단계에서 열립니다</span></div>`;
  const seg=v.querySelector('.area-seg'),on=seg.querySelector('.on');seg.scrollLeft=on.offsetLeft-seg.offsetLeft-(seg.clientWidth-on.offsetWidth)/2}
 let sheet=null,back=null;
 function closeSettings(){if(!sheet)return;sheet.remove();sheet=null;if(back?.isConnected)back.focus();back=null}
 function openSettings(from){closeSettings();back=from;sheet=document.createElement('div');sheet.className='lb-modal-bg';
  sheet.innerHTML=`<div class="lb-modal" role="dialog" aria-modal="true" aria-labelledby="lbSetT"><div class="lb-h"><b id="lbSetT">독서 설정</b><span>Library 전체에 적용</span></div>
   ${[['분류 관리','카테고리 · 컬렉션 · 키워드'],['기록과 화면','기록 템플릿 · 기본 보기 방식'],['목표와 알림','연간 · 월간 목표 · 대출 반납 알림'],['공개 범위','나만 보기 · 공유 범위'],['데이터 내보내기','JSON · Markdown · PDF']].map(([a,b])=>`<div class="lb-set"><em>${a}</em><span>${b}</span></div>`).join('')}
   <div class="lb-set-f"><span class="area-stage">6단계에서 열립니다</span><button type="button" class="btn" data-lb-close>닫기</button></div></div>`;
  document.body.append(sheet);sheet.querySelector('[data-lb-close]').focus()}
 document.addEventListener('click',e=>{const t=e.target;if(!t.closest)return;
  if(t.closest('[data-lb-compact]')){ui.compact=!ui.compact;save();viewArchive(document.getElementById('view'));document.querySelector('.lb-compact')?.focus({preventScroll:true});queueMicrotask(()=>window.scrapFontApply?.());return}
  const g=t.closest('[data-lb-settings]');if(g){openSettings(g);return}
  if(sheet&&(t===sheet||t.closest('[data-lb-close]')))closeSettings()});
 window.archiveLib={tabs:TABS.map(t=>[t[0],t[1]]),
  viewArchive:v=>{if(drag&&drag.box.isConnected){pending=true;return}viewArchive(v)},viewLibrary};
})();
''', 'library.css': r'''/* library-20261223: Archive 첫 화면 · Library 골격 */
/* 새 아카이브 자리 */
.area-card.lb-new{display:flex;flex-direction:column;align-items:center;justify-content:center;gap:6px;border:1.5px dashed #C8D5F2!important;cursor:default;box-shadow:none!important}
.lb-new b{color:#5B6B90}
.lb-new span{font-size:12.5px;color:#5B6B90}
/* 최근 기록 블록 */
.lb-blk-head{display:flex;align-items:center;justify-content:space-between;gap:10px;margin:6px 0 10px}
.lb-blk-head b{font-size:17px;color:#16244A;margin-right:8px}
.lb-blk-head span{font-size:12.5px;color:#5B6B90}
.lb-compact{min-height:40px;font:inherit;font-size:13px;font-weight:700;color:#1E50E6;background:#fff;border:1px solid #D6E0F8;border-radius:999px;padding:8px 14px;white-space:nowrap}
.lb-compact.on{background:#1E50E6;color:#fff;border-color:#1E50E6}
.lb-blks{position:relative;display:flex;flex-direction:column;gap:12px;margin-bottom:22px}
.lb-blk{position:relative;box-sizing:border-box;display:flex;flex-direction:column;background:rgba(255,255,255,.85);border:1px solid #e5e8f0;border-radius:18px;padding:12px 18px 10px;box-shadow:0 6px 24px #25315a08;overflow:hidden}
.lb-blk header{display:flex;align-items:center;gap:8px;min-height:34px}
.lb-blk header b{font-size:15.5px;color:#16244A;white-space:nowrap}
.lb-grip,.lb-chev{border:0;background:none;font:inherit;display:inline-flex;align-items:center;justify-content:center;min-width:34px;min-height:34px;padding:0;border-radius:10px}
.lb-grip{margin-left:-10px;color:#8A97B8;font-size:16px;letter-spacing:-3px;cursor:grab;touch-action:pan-y;user-select:none;-webkit-user-select:none;-webkit-touch-callout:none}
.lb-chev{margin:0 -8px 0 auto;color:#7A869F;font-size:13px}
.lb-cnt{font-size:12px;color:#5B6B90;white-space:nowrap}
.lb-blk-body{flex:1;min-height:0}
.lb-blk.read{height:150px}
.lb-blk.scrap{height:300px}
.lb-blk-body.scroll{overflow-y:auto;overscroll-behavior:contain;scrollbar-width:none;padding-right:18px}
.lb-blk-body.scroll::-webkit-scrollbar{display:none}
.lb-sbar{position:absolute;right:8px;top:52px;bottom:12px;width:7px;border-radius:99px;background:#EEF2FB;touch-action:none;cursor:pointer}
.lb-sbar::before{content:'';position:absolute;inset:0 -7px}
.lb-sbar[hidden]{display:none}
.lb-sbar i{position:absolute;left:0;right:0;top:0;border-radius:99px;background:#9DB7F2}
.lb-row{display:flex;align-items:center;gap:10px;width:100%;min-height:41px;padding:8px 2px;border:0;border-bottom:1px solid #EEF1F8;background:none;text-align:left;font:inherit;font-size:13.5px;color:#293142}
.lb-row:last-child{border-bottom:0}
.lb-row:hover .t{color:#1E50E6}
.lb-row .t{flex:1;min-width:0;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.lb-row .m{font-size:12px;color:#5B6B90;white-space:nowrap}
.lb-badge{font-size:11px;font-weight:700;padding:2px 7px;border-radius:999px;background:#EEF2FB;color:#5B6B90;white-space:nowrap}
.lb-blk-empty{margin:10px 2px;font-size:13.5px;line-height:1.6;color:#5B6B90}
.lb-blk.fut{border:1.5px dashed #C8D5F2;background:rgba(255,255,255,.45);box-shadow:none}
.lb-blk.fut b{color:#5B6B90}
/* 끄는 중 */
.lb-blks.dragging{user-select:none;-webkit-user-select:none;cursor:grabbing}
.lb-blk.lift{position:absolute;z-index:4;background:#fff;transform:rotate(-.6deg);box-shadow:0 18px 40px rgba(30,80,230,.22);border-color:#8EB0F7;pointer-events:none}
.lb-blks.dragging .lb-blk:not(.lift){opacity:.55}
.lb-drop{position:relative;z-index:5;box-sizing:border-box;height:46px;border:2px dashed #8EB0F7;border-radius:16px;background:#E9F0FF;color:#1E50E6;font-size:13px;font-weight:700;display:flex;align-items:center;justify-content:center;white-space:nowrap;overflow:hidden}
/* 간략 보기: 글자 길이에 맞춘 버튼 모양 */
.lb-blks.compact{flex-direction:row;flex-wrap:wrap;align-items:center;gap:10px}
.lb-blks.compact .lb-blk{flex:0 0 auto;max-width:100%;height:auto;padding:0 16px;border-radius:16px;min-height:48px;justify-content:center}
.lb-blks.compact .lb-blk-body,.lb-blks.compact .lb-sbar{display:none}
.lb-blks.compact .lb-chev{margin-left:0}
/* Library 탭 · 설정 */
.lb-tabs{display:flex;gap:8px;align-items:stretch;margin:0 0 16px}
.lb-tabs .area-seg{flex:1;min-width:0;margin:0}
.lb-gear{flex:0 0 auto;min-width:52px;border-radius:16px;border:1px solid rgba(255,255,255,.85);background:rgba(255,255,255,.6);color:#5B6B90;font:inherit;font-size:14px;font-weight:600;display:inline-flex;align-items:center;justify-content:center;gap:6px;padding:0 14px;box-shadow:0 4px 16px rgba(30,80,230,.06)}
.lb-modal-bg{position:fixed;inset:0;background:rgba(22,36,74,.3);z-index:50;display:flex;align-items:center;justify-content:center;padding:16px}
.lb-modal{box-sizing:border-box;width:min(560px,100%);max-height:92vh;overflow:auto;background:#F8FAFF;border-radius:24px;padding:22px;box-shadow:0 20px 50px rgba(22,36,74,.25)}
.lb-h{display:flex;align-items:baseline;justify-content:space-between;gap:8px;margin:0 0 14px}
.lb-h b{font-size:19px;color:#16244A}
.lb-h span,.lb-set span{font-size:13px;color:#5B6B90}
.lb-set{padding:12px 0;border-top:1px solid #E6ECFA}
.lb-set em{font-style:normal;display:block;font-size:14px;font-weight:700;color:#16244A;margin-bottom:4px}
.lb-set-f{display:flex;align-items:center;justify-content:space-between;margin-top:10px}
.lb-set-f .area-stage{margin:0}
@media (max-width:699px){
 .area-card.lb-new{flex-direction:row;justify-content:flex-start;flex-wrap:wrap}
 .lb-blk-head span{display:none}
 .lb-blk{padding:12px 14px 10px}
 .lb-blks:not(.compact) .lb-blk[data-blk] .lb-cnt{display:none}
 .lb-blks.compact .lb-blk{padding:0 12px}
 .lb-blk.fut .lb-cnt{overflow:hidden;text-overflow:ellipsis}
 .lb-cnt{font-size:11.5px}
 .lb-gear{min-width:48px;padding:0}.lb-gear span{display:none}
}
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
print('완료 - Library 1단계(골격)')
