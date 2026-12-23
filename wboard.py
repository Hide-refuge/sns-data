# 화이트보드(Memories › Board) 적용 스크립트 — 저장소 맨 위 폴더에서: python3 wboard.py
# 고치는 파일: records.js, trash.js, lock.js, areas.js, index.html / 새 파일: board.js, board.css
import hashlib, os, sys
md = lambda b: hashlib.md5(b).hexdigest()
BEFORE = {'records.js': 'd8a0c46cf822204d597b2c1a3a9573c9', 'trash.js': '376d4a0abadc8f66208748d7d01b2d94', 'lock.js': '396c4a25695a26dd261eab0e65ad7674', 'areas.js': 'd7da6b7871753592eae85633d8b89798', 'index.html': 'df840b5e8c38a7457b99e2c1a96655ac'}
AFTER = {'records.js': '223639f6ae65d5e0bd3a4c140604bd3d', 'trash.js': '0815d9859d5bd63d671dc1a1c4fbdd12', 'lock.js': 'da322a55b0c4132f90312c6379f1c4af', 'areas.js': 'a4641d1c3a835a1790e1914d38326688', 'index.html': 'ac22ad005beef9207c5455674f6b03f5', 'board.js': '7fd3cec88e6692ff5f65275868bb6f61', 'board.css': '7afb5136e3c73054073e4169880547b2'}
EDITS = [('records.js', "'bnote','kitem']", "'bnote','kitem','board']"), ('trash.js', "kitem:'지식 보관함'}", "kitem:'지식 보관함',board:'화이트보드'}"), ('lock.js', "'rboard','person'", "'rboard','board','person'"), ('lock.js', '[data-rboard-open],[data-wcat-open]', '[data-rboard-open],[data-wboard-open],[data-wcat-open]'), ('areas.js', '  schedule:\'<rect x="3" y="5"', '  board:\'<rect x="3" y="4" width="18" height="13" rx="2"/><path d="M8 21l4-4 4 4M7.5 9h4M7.5 12.5h7"/>\',\n  schedule:\'<rect x="3" y="5"'), ('areas.js', "ko:'메모 · 일기 · 브레인스토밍',sub:[['memo','Memo'],['diary','Diary'],['idea','Brainstorm']]", "ko:'메모 · 일기 · 브레인스토밍 · 보드',sub:[['memo','Memo'],['diary','Diary'],['idea','Brainstorm'],['board','Board']]"), ('areas.js', "  schedule:['예정된 할 일이", "  board:['아직 보드가 없습니다','카드와 화살표를 자유롭게 놓으며 생각을 정리하는 판입니다.'],\n  schedule:['예정된 할 일이"), ('areas.js', "rboard:['story','relations'],", "rboard:['story','relations'],board:['records','board'],"), ('areas.js', 'word|char|rboard|person|', 'word|char|rboard|board|person|'), ('areas.js', 'rboard:()=>window.archiveRel?.viewBoardPage,', 'rboard:()=>window.archiveRel?.viewBoardPage,board:()=>window.archiveBoard?.viewBoard,'), ('areas.js', "bnote:'독서 노트',kitem:'지식 보관함'};", "bnote:'독서 노트',kitem:'지식 보관함',board:'Board'};"), ('areas.js', 'const recRow=r=>{const at=', 'const recRow=r=>{const at=r.type===\'board\'?`data-wboard-open="${esc(r.id)}"`:'), ('areas.js', '<div class="muted">메모 · 일기 · 브레인스토밍<span id="areaRecCount">', '<div class="muted">메모 · 일기 · 브레인스토밍 · 보드<span id="areaRecCount">'), ('areas.js', "  if(window.archiveMemo){window.archiveMemo.open(null,sub==='idea'", "  if(window.archiveBoard&&st.area==='records'&&sub==='board'){window.archiveBoard.newBoard();return}\n  if(window.archiveMemo){window.archiveMemo.open(null,sub==='idea'"), ('areas.js', "(st.area==='records'&&(['memo','idea'].includes(st.sub.records)", "(st.area==='records'&&((st.sub.records==='board'&&window.archiveBoard)||['memo','idea'].includes(st.sub.records)"), ('index.html', '<script src="./records.js?v=know-20261223"></script>', '<script src="./records.js?v=board-20261223"></script>'), ('index.html', '<script src="./trash.js?v=know-20261223"></script>', '<script src="./trash.js?v=board-20261223"></script>'), ('index.html', '<script src="./lock.js?v=lock-20261220"></script>', '<link rel="stylesheet" href="./board.css?v=board-20261223"><script src="./board.js?v=board-20261223"></script><script src="./lock.js?v=board-20261223"></script>'), ('index.html', '<script src="./areas.js?v=loans-20261223"></script>', '<script src="./areas.js?v=board-20261223"></script>')]
NEW = {'board.js': r'''/* board-20261223: Memories › Board (화이트보드)
   - 메모 카드 · 글상자 · 도형 · 화살표를 자유롭게 놓고 옮기는 판 (여러 개 만들 수 있음)
   - 기존 메모 · 아이디어 · 캐릭터 · 스크랩을 카드로 불러옴: 내용은 복사하지 않고 원본을 그대로 보여 줌
   - 한 손가락: 옮기기 / 두 손가락: 확대 · 화면 이동 / 되돌리기 50번
   - 저장: 기록 저장소의 type 'board' {title, items[], lines[]} · 고칠 때마다 자동 저장
   - Memories 안에 있어 잠금이 그대로 적용됨 */
(()=>{
 if(window.SCRAP_GUEST_MODE||window.archiveBoard)return;
 const R=()=>window.archiveRecords;
 const esc=s=>String(s??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
 const uid=()=>crypto.randomUUID?.()||Date.now()+'-'+Math.random().toString(36).slice(2);
 const clamp=(n,a,b)=>Math.max(a,Math.min(b,n));
 function toast(t){let el=document.getElementById('planToast');if(!el){el=document.createElement('div');el.id='planToast';el.className='plan-toast';el.setAttribute('aria-live','polite');document.body.append(el)}
  el.textContent=t;el.classList.add('show');clearTimeout(el._t);el._t=setTimeout(()=>el.classList.remove('show'),2600)}
 /* ── 정해진 값 ── */
 const PAL=[['yellow','노랑','#FFF1B8','#A8660F'],['blue','파랑','#DCE7FF','#1E50E6'],['mint','민트','#CFEFE6','#0B6E5A'],['peach','살구','#FFDCCB','#B93C0A'],['lilac','보라','#E6DBFF','#6235C4'],['gray','회색','#E4E9F2','#4A5878'],['white','흰색','#FFFFFF','#16244A']];
 const pal=k=>PAL.find(p=>p[0]===k)||PAL[5];
 const SHAPES=[['rect','네모'],['round','둥근 네모'],['circle','원'],['diamond','마름모']];
 const SIZE={s:13,m:16,l:24};
 const DIRS=[['end','한쪽 →'],['both','양쪽 ↔'],['none','선만 —']];
 const REF={memo:'메모',idea:'아이디어',character:'캐릭터',post:'스크랩'};
 const MIN=.25,MAX=2.5;
 const S=(p,s=20)=>`<svg width="${s}" height="${s}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">${p}</svg>`;
 const IC={note:'<path d="M5 4h14v10l-5 6H5z"/><path d="M14 20v-6h5"/>',text:'<path d="M5 6V4h14v2M12 4v16M9 20h6"/>',shape:'<rect x="3.5" y="3.5" width="10" height="10" rx="1.5"/><circle cx="15.5" cy="15.5" r="5"/>',arrow:'<path d="M5 19L19 5M10 5h9v9"/>',import:'<path d="M12 3v11M8 10l4 4 4-4M4 16v3a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2v-3"/>',
  edit:'<path d="M4 20l1-4L16 5l3 3L8 19z"/>',color:'<circle cx="12" cy="12" r="8.5"/><path d="M12 3.5v17M12 8h7M12 12h8.500M12 16h7"/>',size:'<path d="M3 19l5-13 5 13M4.800 14.500h6.400M15 19l3-8 3 8M16 16.500h4"/>',copy:'<rect x="8" y="8" width="12" height="12" rx="2"/><path d="M16 8V5a1 1 0 0 0-1-1H5a1 1 0 0 0-1 1v10a1 1 0 0 0 1 1h3"/>',front:'<rect x="4" y="4" width="11" height="11" rx="1.500" fill="currentColor"/><path d="M18 9h2v11H9v-2"/>',back:'<rect x="9" y="9" width="11" height="11" rx="1.500"/><path d="M6 15H4V4h11v2"/>',del:'<path d="M5 7h14M10 7V4h4v3M7 7l1 13h8l1-13M10.500 11v5M13.500 11v5"/>',open:'<path d="M14 4h6v6M20 4l-9 9M18 14v5a1 1 0 0 1-1 1H5a1 1 0 0 1-1-1V7a1 1 0 0 1 1-1h5"/>',x:'<path d="M6 6l12 12M18 6L6 18"/>',undo:'<path d="M8 5L4 9l4 4"/><path d="M4 9h10a6 6 0 0 1 0 12h-3"/>',redo:'<path d="M16 5l4 4-4 4"/><path d="M20 9H10a6 6 0 0 0 0 12h3"/>',backto:'<path d="M15 5l-7 7 7 7"/>',more:'<circle cx="5.500" cy="12" r=".8"/><circle cx="12" cy="12" r=".8"/><circle cx="18.500" cy="12" r=".8"/>',dash:'<path d="M3 12h4M10 12h4M17 12h4"/>'};
 /* ── 데이터 ── */
 let C={boards:[],recs:new Map()};
 const allPosts=()=>{try{return Array.isArray(posts)?posts:[]}catch{return []}};
 async function load(){const all=await R().all();C={boards:all.filter(r=>r.type==='board').sort((a,b)=>String(b.updatedAt).localeCompare(String(a.updatedAt))),recs:new Map(all.filter(r=>REF[r.type]).map(r=>[r.id,r]))};return C}
 const one=s=>String(s||'').replace(/\s+/g,' ').trim();
 /* 불러온 카드 → 원본의 지금 내용. 원본이 없으면 null */
 function source(i){if(i.rt==='post'){const p=allPosts().find(x=>x.id===i.rid&&!x.trashedAt);if(!p)return null;let pf='';try{pf=platforms[p.platform]?.name||''}catch{}return {title:p.title||'제목 없는 스크랩',sub:one(p.summary),kind:pf||'스크랩'}}
  const r=C.recs.get(i.rid);if(!r)return null;
  if(r.type==='character')return {title:r.name||'이름 없음',sub:one([r.role,r.intro||r.quote].filter(Boolean).join(' · ')),kind:'캐릭터',av:/^data:image\//.test(r.cover||'')?r.cover:''};
  return {title:r.title||one(r.text).slice(0,40)||'제목 없음',sub:one(r.text),kind:REF[r.type],icon:r.icon||''}}
 const cleanItems=l=>(Array.isArray(l)?l:[]).filter(i=>i&&i.id&&['note','text','shape','ref'].includes(i.k)).map(i=>({...i,x:Number(i.x)||0,y:Number(i.y)||0,w:clamp(Number(i.w)||180,40,1200),h:clamp(Number(i.h)||40,24,1200)}));
 const cleanLines=(l,items)=>{const ids=new Set(items.map(i=>i.id));return (Array.isArray(l)?l:[]).filter(x=>x&&x.id&&ids.has(x.a)&&ids.has(x.b)&&x.a!==x.b)};

 /* ── 목록 화면 ── */
 function thumb(b){const l=cleanItems(b.items);if(!l.length)return '<span class="wb-th none">빈 판</span>';
  const x0=Math.min(...l.map(i=>i.x)),y0=Math.min(...l.map(i=>i.y)),x1=Math.max(...l.map(i=>i.x+i.w)),y1=Math.max(...l.map(i=>i.y+i.h)),p=30,at=id=>{const i=l.find(q=>q.id===id);return [i.x+i.w/2,i.y+i.h/2]};
  return `<span class="wb-th"><svg viewBox="${x0-p} ${y0-p} ${x1-x0+p*2} ${y1-y0+p*2}" preserveAspectRatio="xMidYMid meet" aria-hidden="true">${cleanLines(b.lines,l).map(n=>{const [a,c]=at(n.a),[d,e]=at(n.b);return `<line x1="${a}" y1="${c}" x2="${d}" y2="${e}" stroke="${pal(n.c)[3]}" stroke-width="4"/>`}).join('')}${l.map(i=>{const c=pal(i.c);
   if(i.k==='text')return `<rect x="${i.x}" y="${i.y+i.h/2-6}" width="${i.w*.8}" height="12" rx="6" fill="${c[3]}" opacity=".45"/>`;
   if(i.k==='shape'&&i.s==='circle')return `<ellipse cx="${i.x+i.w/2}" cy="${i.y+i.h/2}" rx="${i.w/2}" ry="${i.h/2}" fill="${c[2]}" stroke="${c[3]}" stroke-width="3"/>`;
   if(i.k==='shape'&&i.s==='diamond')return `<path d="M${i.x+i.w/2} ${i.y}L${i.x+i.w} ${i.y+i.h/2}L${i.x+i.w/2} ${i.y+i.h}L${i.x} ${i.y+i.h/2}z" fill="${c[2]}" stroke="${c[3]}" stroke-width="3"/>`;
   return `<rect x="${i.x}" y="${i.y}" width="${i.w}" height="${i.h}" rx="${i.k==='shape'&&i.s==='rect'?2:12}" fill="${i.k==='ref'?'#fff':c[2]}" stroke="${i.k==='ref'?'#9DB4EE':c[3]}" stroke-width="${i.k==='note'?1:3}"/>`}).join('')}</svg></span>`}
 const when=s=>{const d=new Date(s);return isNaN(d)?'':`${d.getMonth()+1}. ${d.getDate()}.`};
 async function viewList(v){await flush();await load();
  v.insertAdjacentHTML('beforeend',`<div class="wtools"><span class="pdiary-sum">보드 ${C.boards.length}개</span><button type="button" class="btn primary" data-wb-new>＋ 새 보드</button></div>${C.boards.length?`<div class="wb-list">${C.boards.map(b=>`<button type="button" class="panel wb-card" data-wboard-open="${esc(b.id)}">${thumb(b)}<b>${esc(b.title||'이름 없는 보드')}</b><small>카드 ${(b.items||[]).length}개 · ${when(b.updatedAt)}</small></button>`).join('')}</div>`:`<div class="panel area-empty">${S('<rect x="3" y="4" width="18" height="13" rx="2"/><path d="M8 21l4-4 4 4M7.500 9h4M7.500 12.500h7"/>',34)}<b>아직 보드가 없습니다</b><p>카드와 화살표를 자유롭게 놓으며 줄거리, 아이디어, 기획 흐름을 정리하는 판입니다.</p></div>`}`)}

 /* ── 작은 창 ── (memo-sheet: 잠기면 함께 가려짐) */
 function sheet(label,html,cls=''){const w=document.createElement('div');w.className='memo-sheet wb-sheet '+cls;w.tabIndex=-1;w.setAttribute('role','dialog');w.setAttribute('aria-modal','true');w.setAttribute('aria-label',label);
  w.innerHTML=`<div class="wb-dlg">${html}</div>`;document.body.append(w);document.body.classList.add('memo-open');
  const close=()=>{w.remove();if(!document.querySelector('.memo-sheet'))document.body.classList.remove('memo-open')};
  w.addEventListener('click',e=>{if(e.target===w||e.target.closest('[data-x]'))close()});w.addEventListener('keydown',e=>{if(e.key==='Escape'){e.stopPropagation();close()}});return {w,close}}
 function askName(title,val,ok){const {w,close}=sheet(title,`<b class="wb-dt">${esc(title)}</b><input data-n maxlength="60" autocomplete="off" placeholder="예: 1막 줄거리" value="${esc(val)}" aria-label="보드 이름"><div class="wb-da"><button type="button" class="btn" data-x>취소</button><button type="button" class="btn primary" data-ok>확인</button></div>`,'small');
  const i=w.querySelector('input'),go=()=>{const n=i.value.trim();if(!n){toast('이름을 적어 주세요.');i.focus();return}close();ok(n)};
  w.querySelector('[data-ok]').addEventListener('click',go);i.addEventListener('keydown',e=>{if(e.key==='Enter'&&!e.isComposing){e.preventDefault();go()}});i.focus();i.select()}
 const openBoard=id=>{ret='';window.archiveArea.item=id;window.archiveShow?.('board')};
 function newBoard(){askName('새 보드','',async n=>{try{const r=await R().put({id:'wb-'+uid(),type:'board',title:n,text:'',items:[],lines:[]});openBoard(r.id)}catch(e){toast('만들지 못했습니다. '+(e?.message||''))}})}

 /* ── 판 화면 ── */
 let V=null,token=0;
 const it=id=>V.rec.items.find(i=>i.id===id),ln=id=>V.rec.lines.find(l=>l.id===id);
 const snap=()=>JSON.stringify([V.rec.items,V.rec.lines]);
 const alive=()=>V&&V.root&&V.root.isConnected;
 /* 자동 저장 */
 function touch(){V.dirty=true;status('저장 중…');clearTimeout(V.timer);V.timer=setTimeout(()=>flush(),900)}
 const status=t=>{const s=V?.root?.querySelector('[data-st]');if(s)s.textContent=t};
 let chain=Promise.resolve();
 function flush(){const X=V;if(!X)return chain;clearTimeout(X.timer);if(!X.dirty)return chain;X.dirty=false;
  const r=X.rec;r.text=[...r.items.filter(i=>i.k!=='ref').map(i=>i.t),...r.lines.map(l=>l.t)].filter(Boolean).join(' · ').slice(0,5000);
  r.items.forEach(i=>{const e=X===V&&X.root?.isConnected&&X.el(i.id);if(e)i.h=Math.max(24,Math.round(i.k==='text'||i.k==='ref'?e.offsetHeight:i.h))});
  const copy=JSON.parse(JSON.stringify(r));
  chain=chain.then(()=>R().put(copy)).then(s=>{X.rec.createdAt=s.createdAt;X.rec.updatedAt=s.updatedAt;if(X===V&&!X.dirty)status('저장됨')}).catch(e=>{X.dirty=true;if(X===V)status('저장 안 됨');toast('저장하지 못했습니다. '+(e?.message||'잠시 후 다시 시도해 주세요.'))});return chain}
 function act(fn){const b=snap();fn();if(snap()===b)return false;commit(b);return true}
 function commit(b){V.undo.push(b);if(V.undo.length>50)V.undo.shift();V.redo=[];touch();draw()}
 function step(from,to){if(!from.length)return;to.push(snap());[V.rec.items,V.rec.lines]=JSON.parse(from.pop());if(V.sel&&!(V.sel.k==='i'?it(V.sel.id):ln(V.sel.id)))V.sel=null;V.pop='';touch();draw()}

 async function viewBoard(v,id){const my=++token;closeEdit();await flush();await load();if(my!==token)return;
  const r=C.boards.find(b=>b.id===id);
  if(!r){V=null;window.archiveCrumb?.([['records','Memories'],['records/board','Board']]);v.innerHTML='<div class="panel area-empty"><b>보드를 찾을 수 없습니다</b><p>지웠거나 다른 기기에서 아직 동기화되지 않았습니다.</p><button type="button" class="btn" data-area="records/board">보드 목록으로</button></div>';return}
  const rec=JSON.parse(JSON.stringify(r));rec.items=cleanItems(rec.items);rec.lines=cleanLines(rec.lines,rec.items);
  const keep=V&&V.id===id?V:null,same=keep&&keep.rec.updatedAt===rec.updatedAt;
  V={id,rec,z:keep?.z||1,x:keep?.x||0,y:keep?.y||0,sel:keep?.sel||null,mode:'',from:'',pop:'',undo:same?keep.undo:[],redo:same?keep.redo:[],dirty:false,timer:0,root:null};
  if(V.sel&&!(V.sel.k==='i'?it(V.sel.id):ln(V.sel.id)))V.sel=null;
  window.archiveCrumb?.([['records','Memories'],['records/board','Board'],['board',rec.title||'보드']]);
  v.innerHTML=`<div class="wb-full" data-wb><header class="wb-top"><button type="button" class="wb-ib" data-wbk="back" aria-label="보드 목록으로">${S(IC.backto,22)}</button><button type="button" class="wb-title" data-wbk="rename" aria-label="보드 이름 바꾸기"><b>${esc(rec.title||'이름 없는 보드')}</b><small data-st aria-live="polite">저장됨</small></button><button type="button" class="wb-ib" data-wbk="undo" aria-label="되돌리기">${S(IC.undo,22)}</button><button type="button" class="wb-ib" data-wbk="redo" aria-label="다시 하기">${S(IC.redo,22)}</button><button type="button" class="wb-ib" data-wbk="more" aria-label="보드 메뉴">${S(IC.more,22)}</button></header>
   <div class="wb-stage" data-stage><div class="wb-world"><svg class="wb-svg" width="1" height="1" aria-hidden="true"></svg><div class="wb-items"></div></div><p class="wb-hint" data-hint></p></div>
   <div class="wb-zoom"><button type="button" data-wbk="out" aria-label="축소">−</button><button type="button" data-wbk="fit" aria-label="전체 맞춤"><span data-z>100%</span></button><button type="button" data-wbk="in" aria-label="확대">＋</button></div>
   <div class="wb-pop" data-pop hidden></div><footer class="wb-bar" data-bar role="toolbar" aria-label="보드 도구"></footer></div>`;
  V.root=v.querySelector('[data-wb]');V.stage=V.root.querySelector('[data-stage]');V.world=V.root.querySelector('.wb-world');V.el=i=>V.root.querySelector(`[data-i="${CSS.escape(i)}"]`);
  bind(V.stage);draw();if(!keep)fit()}

 /* 그리기 */
 const bodyOf=i=>{const c=pal(i.c);
  if(i.k==='ref'){const s=source(i);return `<span class="wb-rk">${esc(s?.kind||REF[i.rt]||'기록')}</span><span class="wb-rb">${s?.av?`<img src="${esc(s.av)}" alt="" draggable="false">`:i.rt==='character'?`<i>${esc((s?.title||i.t||'?').trim().slice(0,1))}</i>`:''}<b>${s?.icon?esc(s.icon)+' ':''}${esc(s?.title||i.t||'기록')}</b></span>${s?(s.sub?`<small>${esc(s.sub.slice(0,120))}</small>`:''):'<small class="gone">원본이 삭제되었습니다</small>'}`}
  return `${i.k==='shape'?`<svg class="wb-shp" viewBox="0 0 100 100" preserveAspectRatio="none" aria-hidden="true">${{circle:'<ellipse cx="50" cy="50" rx="49" ry="49"/>',diamond:'<path d="M50 1L99 50L50 99L1 50z"/>'}[i.s]||''}</svg>`:''}<span class="wb-t">${esc(i.t)||(i.k==='shape'?'':`<em>${i.k==='text'?'글을 적어 주세요':'내용을 적어 주세요'}</em>`)}</span>`};
 function itemHtml(i){const c=pal(i.c),on=V.sel?.k==='i'&&V.sel.id===i.id;
  return `<div class="wb-it k-${i.k}${i.k==='shape'?' s-'+(SHAPES.some(s=>s[0]===i.s)?i.s:'rect'):''}${on?' on':''}${V.from===i.id?' from':''}" data-i="${esc(i.id)}" tabindex="0" role="button" aria-pressed="${on}" aria-label="${esc((i.k==='ref'?(source(i)?.title||i.t):i.t)||'빈 카드')}" style="left:${i.x}px;top:${i.y}px;width:${i.w}px;min-height:${i.k==='text'||i.k==='ref'?0:i.h}px;--bg:${c[2]};--fg:${c[3]};--fs:${SIZE[i.f]||SIZE.m}px">${bodyOf(i)}${on?'<span class="wb-rz" data-rz aria-hidden="true"></span>':''}</div>`}
 function draw(){if(!alive())return;
  V.world.querySelector('.wb-items').innerHTML=V.rec.items.map(itemHtml).join('')+V.rec.lines.filter(l=>l.t).map(l=>`<div class="wb-lb" data-l="${esc(l.id)}" style="--fg:${pal(l.c)[3]}">${esc(l.t)}</div>`).join('');
  lines();move();bar();
  V.root.querySelector('[data-wbk="undo"]').disabled=!V.undo.length;V.root.querySelector('[data-wbk="redo"]').disabled=!V.redo.length;
  const h=V.root.querySelector('[data-hint]'),t=V.rec.items.length?'':'아래 버튼으로 카드를 놓아 보세요\n두 손가락으로 벌리면 확대됩니다';h.textContent=t;h.hidden=!t;V.root.classList.toggle('linking',V.mode==='link')}
 const box=i=>{const e=V.el(i.id);return {x:i.x,y:i.y,w:i.w,h:e?e.offsetHeight:i.h}};
 /* 두 카드의 가운데를 잇는 선이 카드 테두리와 만나는 점 */
 function edge(a,dx,dy,s){const hw=a.w/2+5,hh=a.h/2+5,ax=Math.abs(dx)||1e-6,ay=Math.abs(dy)||1e-6;
  const t=s==='circle'?1/Math.hypot(ax/hw,ay/hh):s==='diamond'?1/(ax/hw+ay/hh):Math.min(hw/ax,hh/ay);return [a.x+a.w/2+dx*t,a.y+a.h/2+dy*t]}
 function geo(l){const A=it(l.a),B=it(l.b),a=box(A),b=box(B),dx=b.x+b.w/2-a.x-a.w/2,dy=b.y+b.h/2-a.y-a.h/2;const sh=i=>i.k==='shape'?i.s:'';
  const p=edge(a,dx,dy,sh(A)),q=edge(b,-dx,-dy,sh(B));if((q[0]-p[0])*dx+(q[1]-p[1])*dy<=0)return null;return {p,q,an:Math.atan2(q[1]-p[1],q[0]-p[0])}}
 function lines(){const seen={};V.root.querySelector('.wb-svg').innerHTML=V.rec.lines.map(l=>{const g=geo(l),lb=V.root.querySelector(`.wb-lb[data-l="${CSS.escape(l.id)}"]`);if(lb)lb.hidden=!g;if(!g)return '';
   /* 같은 두 카드 사이의 선이 여러 개면 나란히 벌림 */
   const k=[l.a,l.b].sort().join('|'),n=seen[k]=(seen[k]||0)+1,o=(n>1?(n%2?-1:1)*Math.floor(n/2)*16:0)*(l.a<l.b?1:-1),ox=-Math.sin(g.an)*o,oy=Math.cos(g.an)*o;
   const p=[g.p[0]+ox,g.p[1]+oy],q=[g.q[0]+ox,g.q[1]+oy],c=pal(l.c)[3],L=13;
   const head=(x,y,an)=>`<path d="M${x} ${y}L${x-L*Math.cos(an-.45)} ${y-L*Math.sin(an-.45)}L${x-L*Math.cos(an+.45)} ${y-L*Math.sin(an+.45)}z" fill="${c}"/>`;
   if(lb){lb.style.left=(p[0]+q[0])/2+'px';lb.style.top=(p[1]+q[1])/2+'px'}
   const d=`M${p[0]} ${p[1]}L${q[0]} ${q[1]}`,on=V.sel?.k==='l'&&V.sel.id===l.id,e=l.d!=='none',s=l.d==='both',t=(x,y,an,h)=>h?`${x-9*Math.cos(an)} ${y-9*Math.sin(an)}`:`${x} ${y}`;
   return `<g data-l="${esc(l.id)}">${on?`<path d="${d}" stroke="#8FB0FF" stroke-width="10" stroke-linecap="round" opacity=".6"/>`:''}<path d="M${t(p[0],p[1],g.an+Math.PI,s)}L${t(q[0],q[1],g.an,e)}" stroke="${c}" stroke-width="2.500" ${l.dash?'stroke-dasharray="8 7"':''}/>${e?head(q[0],q[1],g.an):''}${s?head(p[0],p[1],g.an+Math.PI):''}<path class="wb-hit" d="${d}"/></g>`}).join('')}
 function move(){V.world.style.transform=`translate(${V.x}px,${V.y}px) scale(${V.z})`;V.world.style.setProperty('--iz',1/V.z);V.stage.style.backgroundSize=`${28*V.z}px ${28*V.z}px`;V.stage.style.backgroundPosition=`${V.x}px ${V.y}px`;V.root.querySelector('[data-z]').textContent=Math.round(V.z*100)+'%'}
 function zoomAt(z,cx,cy){z=clamp(z,MIN,MAX);V.x=cx-(cx-V.x)*z/V.z;V.y=cy-(cy-V.y)*z/V.z;V.z=z;move()}
 function fit(){const r=V.stage.getBoundingClientRect(),l=V.rec.items;if(!l.length){V.z=1;V.x=r.width/2;V.y=r.height/2;move();return}
  const b=l.map(box),x0=Math.min(...b.map(i=>i.x)),y0=Math.min(...b.map(i=>i.y)),x1=Math.max(...b.map(i=>i.x+i.w)),y1=Math.max(...b.map(i=>i.y+i.h)),p=28;
  V.z=clamp(Math.min((r.width-p*2)/(x1-x0),(r.height-p*2-40)/(y1-y0),1.2),MIN,MAX);V.x=r.width/2-(x0+x1)/2*V.z;V.y=(r.height-40)/2-(y0+y1)/2*V.z;move()}

 /* 아래 도구 막대 */
 const B=(k,ic,n,cls='')=>`<button type="button" data-wbk="${k}" class="${cls}">${S(IC[ic],22)}<span>${n}</span></button>`;
 function bar(){const el=V.root.querySelector('[data-bar]'),s=V.sel;let h='';
  if(V.mode==='link')h=`<p>${V.from?'이어질 카드를 누르세요':'시작할 카드를 누르세요'}</p>`+B('cancel','x','그만두기');
  else if(s?.k==='i'){const i=it(s.id),src=i.k==='ref'?source(i):null;h=(i.k==='ref'?(src?`<button type="button" class="pri" data-wbk="origin" ${i.rt==='post'?`data-area-post="${esc(i.rid)}"`:i.rt==='character'?`data-char-open="${esc(i.rid)}"`:`data-memo-open="${esc(i.rid)}"`}>${S(IC.open,22)}<span>원본 열기</span></button>`:''):B('edit','edit','글 적기','pri')+B('pop-color','color','색')+(i.k==='shape'?B('pop-shape','shape','모양'):'')+B('pop-size','size','글자'))+B('link','arrow','화살표')+B('del','del',i.k==='ref'?'빼기':'삭제','bad')+B('dup','copy','복제')+B('front','front','앞으로')+B('back1','back','뒤로')+B('none','x','닫기')}
  else if(s?.k==='l'){const l=ln(s.id);h=B('edit','edit','글 적기','pri')+B('pop-dir','arrow','방향')+B('dash','dash',l.dash?'실선':'점선')+B('pop-color','color','색')+B('del','del','삭제','bad')+B('none','x','닫기')}
  else h=B('add-note','note','카드')+B('add-text','text','글상자')+B('pop-add','shape','도형')+B('link','arrow','화살표')+B('import','import','불러오기');
  el.className='wb-bar'+(s||V.mode?' ctx':'');el.innerHTML=h;
  const p=V.root.querySelector('[data-pop]'),cur=s?(s.k==='i'?it(s.id):ln(s.id)):null;
  const opt=(l,k,c)=>l.map(([v,n])=>`<button type="button" data-set="${k}" data-v="${v}" class="${c===v?'on':''}" aria-pressed="${c===v}">${n}</button>`).join('');
  p.innerHTML=V.pop==='color'&&cur?PAL.map(c=>`<button type="button" class="sw ${(cur.c||'gray')===c[0]?'on':''}" data-set="c" data-v="${c[0]}" aria-label="${c[1]}" aria-pressed="${cur.c===c[0]}" style="background:${s.k==='l'||cur.k==='text'?c[3]:c[2]}"></button>`).join(''):V.pop==='shape'&&cur?opt(SHAPES,'s',cur.s):V.pop==='size'&&cur?opt([['s','작게'],['m','보통'],['l','크게']],'f',cur.f||'m'):V.pop==='dir'&&cur?opt(DIRS,'d',cur.d||'end'):V.pop==='add'?SHAPES.map(([v,n])=>`<button type="button" data-addshape="${v}">${n}</button>`).join(''):'';
  p.hidden=!p.innerHTML}

 /* 놓기 */
 function center(w,h){const r=V.stage.getBoundingClientRect();let x=Math.round((r.width/2-V.x)/V.z-w/2),y=Math.round((r.height*.42-V.y)/V.z-h/2);
  while(V.rec.items.some(i=>Math.abs(i.x-x)<12&&Math.abs(i.y-y)<12)){x+=26;y+=26}return {x,y}}
 function add(o,at){const i={id:uid(),t:'',c:'yellow',f:'m',w:190,h:110,...o};Object.assign(i,at?{x:Math.round(at[0]-i.w/2),y:Math.round(at[1]-i.h/2)}:center(i.w,i.h));const b=snap();V.rec.items.push(i);V.sel={k:'i',id:i.id};V.pop='';commit(b);return i}
 const addNote=at=>{const i=add({k:'note'},at);edit(true);return i};

 /* 글 적는 칸: 휴대폰 자판에 가리지 않게 화면 위쪽에 띄움 */
 let ed=null;
 function edit(fresh){closeEdit();const s=V.sel;if(!s)return;const o=s.k==='i'?it(s.id):ln(s.id);if(!o||o.k==='ref')return;
  const before=snap(),w=document.createElement('div');w.className='wb-edit';const name=s.k==='l'?'화살표에 적을 말':o.k==='text'?'글상자':o.k==='shape'?'도형 안의 글':'카드 내용';
  w.innerHTML=`<div><b>${name}</b><button type="button" class="btn primary" data-done>완료</button></div><textarea maxlength="${s.k==='l'?60:2000}" rows="${s.k==='l'?1:4}" aria-label="${name}" placeholder="여기에 적어 주세요">${esc(o.t||'')}</textarea>`;
  V.root.append(w);const t=w.querySelector('textarea');
  /* 고치는 카드가 글 적는 칸에 가리면 그 아래로 내려 보임 */
  const tg=s.k==='i'?V.el(o.id):V.root.querySelector(`.wb-svg [data-l="${CSS.escape(o.id)}"]`);if(tg){const a=tg.getBoundingClientRect(),b=w.getBoundingClientRect();if(a.top<b.bottom+12&&a.bottom>b.top&&a.left<b.right&&a.right>b.left){V.y+=b.bottom+14-a.top;move()}}ed={w,before,o,fresh};
  t.addEventListener('input',()=>{o.t=s.k==='l'?t.value.replace(/\n/g,' '):t.value;if(s.k==='l'){draw()}else{const e=V.el(o.id)?.querySelector('.wb-t');if(e)e.textContent=o.t;lines()}V.dirty=true;clearTimeout(V.timer);V.timer=setTimeout(()=>flush(),1200)});
  t.addEventListener('keydown',e=>{e.stopPropagation();if(e.key==='Escape'||(e.key==='Enter'&&(s.k==='l'||e.ctrlKey||e.metaKey)&&!e.isComposing)){e.preventDefault();closeEdit()}});
  w.querySelector('[data-done]').addEventListener('click',()=>closeEdit());t.focus();t.setSelectionRange(t.value.length,t.value.length)}
 function closeEdit(){if(!ed)return;const {w,before,o,fresh}=ed;ed=null;w.remove();if(!alive())return;o.t=String(o.t||'').trimEnd();
  if(fresh&&o.k==='text'&&!o.t){V.rec.items=V.rec.items.filter(i=>i!==o);V.sel=null;V.undo.pop();touch();draw();return}
  if(snap()!==before)commit(before);else draw()}

 function link(id){if(!V.from){V.from=id;draw();return}if(V.from===id){toast('다른 카드를 눌러 주세요.');return}
  const a=V.from;V.from='';V.mode='';if(V.rec.lines.some(l=>l.a===a&&l.b===id)){V.sel={k:'l',id:V.rec.lines.find(l=>l.a===a&&l.b===id).id};toast('이미 이어져 있습니다.');draw();return}
  const b=snap(),l={id:uid(),a,b:id,t:'',d:'end',dash:false,c:'gray'};V.rec.lines.push(l);V.sel={k:'l',id:l.id};commit(b)}
 function remove(){const s=V.sel;if(!s)return;V.sel=null;V.pop='';act(()=>{if(s.k==='l')V.rec.lines=V.rec.lines.filter(l=>l.id!==s.id);else{V.rec.items=V.rec.items.filter(i=>i.id!==s.id);V.rec.lines=V.rec.lines.filter(l=>l.a!==s.id&&l.b!==s.id)}});toast('지웠습니다. 위쪽 되돌리기로 살릴 수 있습니다.')}

 /* ── 손가락 · 마우스 조작 ── */
 function bind(st){const pts=new Map();let g=null,lastTap={t:0,x:0,y:0};
  const pos=e=>{const r=st.getBoundingClientRect();return [e.clientX-r.left,e.clientY-r.top]};
  const world=p=>[(p[0]-V.x)/V.z,(p[1]-V.y)/V.z];
  const stop=()=>{if(g?.before&&g.moved)commit(g.before);g=null};
  st.addEventListener('pointerdown',e=>{if(e.button>0&&e.button!==1)return;if(ed)closeEdit();const p=pos(e);
   /* 요소가 다시 그려져도 손가락을 놓치지 않게 판이 직접 받음 */
   const h=e.target.closest('[data-rz]'),i=e.target.closest('[data-i]'),l=e.target.closest('[data-l]');
   try{st.setPointerCapture(e.pointerId)}catch{}pts.set(e.pointerId,p);
   if(pts.size===2){stop();const [a,b]=[...pts.values()];g={k:'pinch',d:Math.hypot(a[0]-b[0],a[1]-b[1])||1,z:V.z,m:[(a[0]+b[0])/2,(a[1]+b[1])/2],x:V.x,y:V.y};return}
   if(pts.size>2)return;
   const o=i&&e.button!==1?it(i.dataset.i):null;
   g=h&&V.sel?.k==='i'?{k:'size',o:it(V.sel.id),s:p,w:it(V.sel.id).w,h:V.el(V.sel.id).offsetHeight,before:snap()}:o?{k:'item',o,s:p,x:o.x,y:o.y,before:snap(),off:V.mode==='link'}:{k:'pan',s:p,x:V.x,y:V.y,l:l?.dataset.l||''};g.touch=e.pointerType!=='mouse'});
  st.addEventListener('pointermove',e=>{if(!pts.has(e.pointerId)||!g)return;const p=pos(e);pts.set(e.pointerId,p);
   if(g.k==='pinch'){if(pts.size<2)return;const [a,b]=[...pts.values()],d=Math.hypot(a[0]-b[0],a[1]-b[1]),m=[(a[0]+b[0])/2,(a[1]+b[1])/2],z=clamp(g.z*d/g.d,MIN,MAX);V.z=z;V.x=m[0]-(g.m[0]-g.x)*z/g.z;V.y=m[1]-(g.m[1]-g.y)*z/g.z;move();return}
   const dx=p[0]-g.s[0],dy=p[1]-g.s[1];if(!g.moved&&Math.hypot(dx,dy)<(g.touch?7:4))return;g.moved=true;
   if(g.k==='pan'){V.x=g.x+dx;V.y=g.y+dy;move();return}if(g.off)return;const el=V.el(g.o.id);if(!el)return;
   if(g.k==='item'){g.o.x=Math.round(g.x+dx/V.z);g.o.y=Math.round(g.y+dy/V.z);el.style.left=g.o.x+'px';el.style.top=g.o.y+'px';el.classList.add('drag')}
   else{g.o.w=clamp(Math.round(g.w+dx/V.z),g.o.k==='text'?60:70,1200);el.style.width=g.o.w+'px';if(g.o.k==='note'||g.o.k==='shape'){g.o.h=clamp(Math.round(g.h+dy/V.z),44,1200);el.style.minHeight=g.o.h+'px'}}
   lines()});
  const up=e=>{if(!pts.has(e.pointerId))return;pts.delete(e.pointerId);const c=g;if(!c)return;
   if(c.k==='pinch'){g=pts.size===1?{k:'pan',s:[...pts.values()][0],x:V.x,y:V.y,moved:true}:null;return}
   if(c.moved||e.type==='pointercancel'){if(c.k==='item'&&!c.off)V.sel={k:'i',id:c.o.id};stop();if(c.k!=='pan')draw();return}
   g=null;V.pop='';if(c.k==='size')return;
   if(c.k==='item'){if(V.mode==='link'){link(c.o.id);return}const on=V.sel?.k==='i'&&V.sel.id===c.o.id;V.sel={k:'i',id:c.o.id};draw();if(on&&c.o.k!=='ref')edit();return}
   if(V.mode==='link')return;
   if(c.l){const on=V.sel?.k==='l'&&V.sel.id===c.l;V.sel={k:'l',id:c.l};draw();if(on)edit();return}
   const now=Date.now(),p=c.s;if(now-lastTap.t<350&&Math.hypot(p[0]-lastTap.x,p[1]-lastTap.y)<24){lastTap.t=0;addNote(world(p));return}
   lastTap={t:now,x:p[0],y:p[1]};if(V.sel){V.sel=null}draw()};
  st.addEventListener('pointerup',up);st.addEventListener('pointercancel',up);
  st.addEventListener('wheel',e=>{e.preventDefault();if(e.ctrlKey||e.metaKey){const p=pos(e);zoomAt(V.z*Math.exp(-e.deltaY*.01),p[0],p[1])}else{V.x-=e.deltaX;V.y-=e.deltaY;move()}},{passive:false});
  /* 아이폰 Safari가 화면 전체를 확대하지 않게 */
  st.addEventListener('gesturestart',e=>e.preventDefault());st.addEventListener('contextmenu',e=>{if(e.target.closest('[data-i]'))e.preventDefault()})}

 /* ── 기존 기록 불러오기 ── */
 async function importSheet(){await load();let tab='memo',q='';const pick=new Map();
  const src=()=>tab==='post'?allPosts().filter(p=>!p.trashedAt).sort((a,b)=>String(b.createdAt||'').localeCompare(String(a.createdAt||''))).map(p=>({id:p.id,rt:'post'})):[...C.recs.values()].filter(r=>r.type===tab).sort((a,b)=>String(b.updatedAt).localeCompare(String(a.updatedAt))).map(r=>({id:r.id,rt:tab}));
  const {w,close}=sheet('기존 기록 불러오기',`<div class="wb-dh"><b class="wb-dt">기존 기록 불러오기</b><button type="button" class="wb-ib" data-x aria-label="닫기">${S(IC.x)}</button></div><div class="wb-tabs" role="tablist">${Object.entries(REF).map(([k,n])=>`<button type="button" role="tab" data-t="${k}">${n}</button>`).join('')}</div><input data-q type="search" autocomplete="off" placeholder="제목 · 내용 검색" aria-label="불러올 기록 검색"><div class="wb-pl" data-pl></div><div class="wb-da"><span data-n></span><button type="button" class="btn primary" data-go disabled>판에 놓기</button></div>`,'imp');
  const paint=()=>{w.querySelectorAll('[data-t]').forEach(b=>{b.classList.toggle('on',b.dataset.t===tab);b.setAttribute('aria-selected',b.dataset.t===tab)});const f=q.toLocaleLowerCase().trim();
   const l=src().map(x=>({...x,s:source({rt:x.rt,rid:x.id})})).filter(x=>x.s&&(!f||(x.s.title+' '+x.s.sub).toLocaleLowerCase().includes(f)));
   w.querySelector('[data-pl]').innerHTML=l.slice(0,100).map(x=>{const on=pick.has(x.id);return `<button type="button" data-p="${esc(x.id)}" class="${on?'on':''}" aria-pressed="${on}"><i>${on?'✓':''}</i><span><b>${esc(x.s.title)}</b><small>${esc([x.rt==='post'?x.s.kind:'',x.s.sub.slice(0,60)].filter(Boolean).join(' · '))||'&nbsp;'}</small></span>${V.rec.items.some(i=>i.k==='ref'&&i.rid===x.id)?'<em>판에 있음</em>':''}</button>`}).join('')+(l.length>100?`<p>최근 100개만 보입니다. 검색으로 찾아 주세요. (전체 ${l.length}개)</p>`:'')||`<p>${f?'찾는 기록이 없습니다.':`아직 ${REF[tab]}${tab==='memo'||tab==='idea'?'가':tab==='character'?'가':'이'} 없습니다.`}</p>`;
   w.querySelector('[data-n]').textContent=pick.size?`${pick.size}개 선택`:'';w.querySelector('[data-go]').disabled=!pick.size};
  paint();w.querySelector('[data-q]').addEventListener('input',e=>{q=e.target.value;paint()});
  w.addEventListener('click',e=>{const t=e.target.closest('[data-t],[data-p],[data-go]');if(!t)return;
   if(t.dataset.t){tab=t.dataset.t;w.querySelector('[data-pl]').scrollTop=0;paint();return}
   if(t.dataset.p){const y=w.querySelector('[data-pl]').scrollTop;pick.has(t.dataset.p)?pick.delete(t.dataset.p):pick.set(t.dataset.p,tab);paint();w.querySelector('[data-pl]').scrollTop=y;return}
   close();if(!alive())return;const b=snap(),n=pick.size,cols=Math.min(n,Math.max(1,Math.ceil(Math.sqrt(n)))),W=210,H=130;
   /* 이미 놓인 카드가 있으면 그 아래에 바둑판처럼 */
   const boxes=V.rec.items.map(box),base=boxes.length?{x:Math.min(...boxes.map(i=>i.x)),y:Math.max(...boxes.map(i=>i.y+i.h))+40}:{x:-cols*(W+24)/2,y:-60};let k=0,last='';
   for(const [rid,rt] of pick){const s=source({rt,rid});last=uid();V.rec.items.push({id:last,k:'ref',rt,rid,t:(s?.title||'').slice(0,80),c:'white',f:'m',x:Math.round(base.x+(k%cols)*(W+24)),y:Math.round(base.y+Math.floor(k/cols)*(H+20)),w:W,h:96});k++}
   V.sel=n===1?{k:'i',id:last}:null;commit(b);fit();toast(`${n}개를 판에 놓았습니다.`)})}

 function menu(){const {w,close}=sheet('보드 메뉴',`<b class="wb-dt">${esc(V.rec.title)}</b><div class="wb-menu"><button type="button" data-m="ren">이름 바꾸기</button><button type="button" data-m="dup">보드 복제</button><button type="button" data-m="del" class="bad">보드 삭제</button></div><div class="wb-da"><button type="button" class="btn" data-x>닫기</button></div>`,'small');
  w.addEventListener('click',async e=>{const m=e.target.closest('[data-m]')?.dataset.m;if(!m)return;close();if(m==='ren'){rename();return}
   await flush();
   if(m==='dup'){const c=JSON.parse(JSON.stringify(V.rec));delete c.createdAt;delete c.updatedAt;try{const r=await R().put({...c,id:'wb-'+uid(),title:(c.title+' 사본').slice(0,60)});toast('보드를 복제했습니다.');openBoard(r.id)}catch(x){toast('복제하지 못했습니다. '+(x?.message||''))}return}
   if(!confirm(`보드 '${V.rec.title}'을(를) 삭제할까요?\n기록 휴지통에서 30일 안에 복구할 수 있습니다. 불러온 원본 기록은 지워지지 않습니다.`))return;
   try{await R().put({...V.rec,deletedAt:new Date().toISOString()});V=null;toast('보드를 휴지통으로 옮겼습니다.');window.archiveShow?.('records','board')}catch(x){toast('삭제하지 못했습니다. '+(x?.message||''))}})}
 const rename=()=>askName('보드 이름 바꾸기',V.rec.title||'',n=>{if(!alive())return;V.rec.title=n;V.root.querySelector('.wb-title b').textContent=n;touch()});

 /* ── 원본을 보러 갔다가 판으로 돌아오기 ── */
 let ret='';
 function backPill(){let p=document.getElementById('wbBack');const a=window.archiveArea?.area,show=ret&&a!=='board'&&!(window.archiveLock&&!window.archiveLock.isUnlocked()&&a!=='scrap');
  if(!show){p?.remove();if(ret&&(a==='home'))ret='';return}
  if(!p){p=document.createElement('div');p.id='wbBack';p.innerHTML=`<button type="button" data-wbret>${S(IC.backto,18)} 보드로 돌아가기</button><button type="button" data-wbretx aria-label="닫기">${S(IC.x,16)}</button>`;document.body.append(p)}}
 /* ── 누르기 ── */
 document.addEventListener('click',e=>{const t=e.target;if(!t.closest)return;let x;
  if((x=t.closest('[data-wboard-open]'))){e.preventDefault();openBoard(x.dataset.wboardOpen);return}
  if(t.closest('[data-wb-new]')){newBoard();return}
  if(t.closest('[data-wbret]')){const id=ret;openBoard(id);return}
  if(t.closest('[data-wbretx]')){ret='';backPill();return}
  if(!alive()||!V.root.contains(t))return;
  if((x=t.closest('[data-addshape]'))){const s=x.dataset.addshape;add({k:'shape',s,c:'blue',w:s==='circle'||s==='diamond'?150:180,h:s==='circle'||s==='diamond'?130:90});return}
  if((x=t.closest('[data-set]'))){const o=V.sel?.k==='i'?it(V.sel.id):V.sel?ln(V.sel.id):null;if(o)act(()=>{o[x.dataset.set]=x.dataset.v});return}
  if(!(x=t.closest('[data-wbk]')))return;const k=x.dataset.wbk;if(ed&&k!=='undo')closeEdit();
  const r=V.stage.getBoundingClientRect();
  if(k.startsWith('pop-')){const n=k.slice(4);V.pop=V.pop===n?'':n;bar();return}
  if(k!=='in'&&k!=='out'&&k!=='fit')V.pop='';
  if(k==='back'){flush();window.archiveShow?.('records','board')}
  else if(k==='rename')rename();else if(k==='more')menu();
  else if(k==='undo'){closeEdit();step(V.undo,V.redo)}else if(k==='redo')step(V.redo,V.undo);
  else if(k==='in')zoomAt(V.z*1.25,r.width/2,r.height/2);else if(k==='out')zoomAt(V.z/1.25,r.width/2,r.height/2);else if(k==='fit')fit();
  else if(k==='add-note')addNote();else if(k==='add-text'){add({k:'text',c:'white',w:220,h:40});edit(true)}
  else if(k==='import')importSheet();
  else if(k==='link'){if(V.rec.items.length<2){toast('화살표는 카드가 두 개 이상일 때 이을 수 있습니다.');return}V.from=V.sel?.k==='i'?V.sel.id:'';V.sel=null;V.mode='link';draw()}
  else if(k==='cancel'){V.mode='';V.from='';draw()}else if(k==='none'){V.sel=null;draw()}
  else if(k==='edit')edit();else if(k==='del')remove();
  else if(k==='dash')act(()=>{const l=ln(V.sel.id);l.dash=!l.dash});
  else if(k==='dup'){const o=it(V.sel.id),n={...o,id:uid(),x:o.x+26,y:o.y+26},b=snap();V.rec.items.push(n);V.sel={k:'i',id:n.id};commit(b)}
  else if(k==='front'||k==='back1'){const o=it(V.sel.id);act(()=>{const l=V.rec.items.filter(i=>i!==o);V.rec.items=k==='front'?[...l,o]:[o,...l]})}});
 /* 원본 열기: 다른 화면으로 넘어가기 전에 먼저 저장하고 돌아올 판을 기억 */
 addEventListener('click',e=>{if(!alive()||!e.target.closest?.('[data-wbk="origin"]')||V.sel?.k!=='i')return;const i=it(V.sel.id);flush();if(i&&(i.rt==='character'||i.rt==='post'))ret=V.id},true);
 /* 컴퓨터 자판 */
 document.addEventListener('keydown',e=>{if(!alive()||ed||document.querySelector('.memo-sheet,.lock-modal,.lb-sheet')||document.getElementById('view')?.classList.contains('lock-page')||/^(INPUT|TEXTAREA|SELECT)$/.test(e.target.tagName))return;
  const z=(e.ctrlKey||e.metaKey)&&e.key.toLowerCase()==='z',i=V.sel?.k==='i'?it(V.sel.id):null;
  if(z){e.preventDefault();e.shiftKey?step(V.redo,V.undo):step(V.undo,V.redo);return}
  if((e.ctrlKey||e.metaKey)&&e.key.toLowerCase()==='y'){e.preventDefault();step(V.redo,V.undo);return}
  const f=document.activeElement?.closest?.('.wb-it');
  if((e.key==='Enter'||e.key===' ')&&f&&V.root.contains(f)){e.preventDefault();const id=f.dataset.i;if(V.mode==='link'){link(id);return}if(i?.id===id){edit();return}V.sel={k:'i',id};draw();V.el(id)?.focus();return}
  if(e.key==='Escape'){if(V.sel||V.mode||V.pop){V.sel=null;V.mode='';V.from='';V.pop='';draw()}return}
  if((e.key==='Delete'||e.key==='Backspace')&&V.sel){e.preventDefault();remove();return}
  const d={ArrowLeft:[-1,0],ArrowRight:[1,0],ArrowUp:[0,-1],ArrowDown:[0,1]}[e.key];if(d&&i){e.preventDefault();const n=e.shiftKey?20:4;act(()=>{i.x+=d[0]*n;i.y+=d[1]*n})}});
 /* 화면을 끄거나 다른 앱으로 갈 때 바로 저장 */
 document.addEventListener('visibilitychange',()=>{if(document.visibilityState==='hidden'){if(ed)closeEdit();flush()}});
 addEventListener('pagehide',()=>flush());
 addEventListener('resize',()=>{if(alive())move()});
 const watch=()=>{const v=document.getElementById('view');if(v)new MutationObserver(()=>{backPill();if(V&&V.root&&!V.root.isConnected&&V.dirty)flush()}).observe(v,{childList:true,attributes:true,attributeFilter:['class']})};
 if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',watch);else watch();
 window.archiveViews=Object.assign(window.archiveViews||{},{board:viewList});
 window.archiveBoard={viewBoard,newBoard,open:openBoard,flush};
})();
''', 'board.css': r'''/* board-20261223: Memories › Board (화이트보드) */
.wb-list{display:grid;grid-template-columns:repeat(auto-fill,minmax(230px,1fr));gap:14px;margin-bottom:24px}
.wb-card{display:flex;flex-direction:column;gap:4px;padding:10px 10px 14px!important;border:0;text-align:left;font:inherit;cursor:pointer;min-width:0}
.wb-card b{margin:8px 6px 0;font-size:16px;color:#16244A;overflow-wrap:anywhere}
.wb-card small{margin:0 6px;font-size:12.5px;color:#4A5878}
.wb-th{display:flex;align-items:center;justify-content:center;height:150px;border-radius:14px;background:#F4F7FE;border:1px solid #E1E8F8;font-size:13px;color:#5B6B90;overflow:hidden}
.wb-th svg{width:100%;height:100%}
/* 판: 화면을 가득 채움 */
.wb-full{position:fixed;inset:0;z-index:40;display:flex;flex-direction:column;background:#F4F7FE;color:#16244A;overflow:hidden;-webkit-user-select:none;user-select:none}
#view.lock-page>.wb-full{position:absolute;z-index:0;border-radius:26px}
body:has(#view:not(.lock-page)>.wb-full){overflow:hidden}
.wb-top{flex:0 0 auto;display:flex;align-items:center;gap:4px;padding:calc(6px + env(safe-area-inset-top)) max(8px,env(safe-area-inset-right)) 6px max(8px,env(safe-area-inset-left));background:#fff;border-bottom:1px solid #DFE6F5;z-index:3}
.wb-ib{flex:0 0 auto;width:44px;height:44px;display:inline-flex;align-items:center;justify-content:center;border:0;border-radius:13px;background:none;color:#1E50E6;cursor:pointer}
.wb-ib:disabled{color:#A9B5CF;cursor:default}
.wb-title{flex:1;min-width:0;min-height:44px;padding:0 6px;border:0;background:none;text-align:left;font:inherit;cursor:pointer}
.wb-title b{display:block;font-size:16.5px;line-height:1.3;color:#16244A;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.wb-title small{font-size:12px;color:#5B6B90}
.wb-stage{position:relative;flex:1;min-height:0;overflow:hidden;touch-action:none;cursor:grab;background-image:radial-gradient(#CBD6EE 1.2px,transparent 1.3px);background-size:28px 28px}
.wb-stage:active{cursor:grabbing}
.wb-world{position:absolute;left:0;top:0;width:0;height:0;transform-origin:0 0}
.wb-svg{position:absolute;left:0;top:0;overflow:visible;fill:none}
.wb-hit{stroke:transparent;stroke-width:calc(26px*var(--iz,1));pointer-events:stroke;cursor:pointer}
.wb-it{position:absolute;box-sizing:border-box;display:flex;flex-direction:column;cursor:grab;font-size:var(--fs);line-height:1.45;color:#16244A;-webkit-touch-callout:none}
.wb-it:focus{outline:none}
.wb-it.on,.wb-it:focus-visible{outline:calc(2.5px*var(--iz,1)) solid #1E50E6;outline-offset:calc(3px*var(--iz,1))}
.wb-it.from{outline:calc(3px*var(--iz,1)) dashed #FF5C1F;outline-offset:calc(3px*var(--iz,1))}
.linking .wb-it{cursor:pointer}
.wb-it.drag{opacity:.92;z-index:2}
.wb-t{white-space:pre-wrap;overflow-wrap:anywhere;word-break:keep-all}
.wb-t em{font-style:normal;color:#5B6B90;opacity:.85}
.wb-it.k-note{padding:12px 14px;border-radius:4px 14px 14px 14px;background:var(--bg);box-shadow:0 6px 16px rgba(22,36,74,.13)}
.wb-it.k-text{padding:4px 6px;color:var(--fg);font-weight:600}
.wb-it.k-shape{padding:12px 14px;align-items:center;justify-content:center;text-align:center;font-weight:600}
.wb-it.s-rect,.wb-it.s-round{background:var(--bg);border:2px solid var(--fg);border-radius:3px}
.wb-it.s-round{border-radius:22px}
.wb-it.s-circle{padding:18% 14%}.wb-it.s-diamond{padding:20% 22%}
.wb-it.s-circle.on{border-radius:50%}
.wb-shp{position:absolute;inset:0;width:100%;height:100%;overflow:visible}
.wb-shp *{fill:var(--bg);stroke:var(--fg);stroke-width:2;vector-effect:non-scaling-stroke}
.wb-it.k-shape .wb-t{position:relative;max-width:100%}
.wb-it.k-ref{gap:5px;padding:11px 13px;border-radius:14px;background:#fff;border:1px solid #C6D4F5;border-left:5px solid #1E50E6;box-shadow:0 6px 16px rgba(22,36,74,.1);font-size:14.5px}
.wb-rk{align-self:flex-start;font-size:11.5px;font-weight:700;color:#1E50E6;background:#E7EEFF;border-radius:999px;padding:1px 9px}
.wb-rb{display:flex;align-items:center;gap:8px;min-width:0}
.wb-rb b{min-width:0;font-size:15px;line-height:1.35;overflow-wrap:anywhere;word-break:keep-all;display:-webkit-box;-webkit-line-clamp:3;-webkit-box-orient:vertical;overflow:hidden}
.wb-rb img,.wb-rb i{flex:0 0 34px;width:34px;height:34px;border-radius:50%;object-fit:cover}
.wb-rb i{display:flex;align-items:center;justify-content:center;font-style:normal;font-weight:700;color:#fff;background:#4F7BFF}
.wb-it.k-ref small{font-size:12.5px;line-height:1.45;color:#4A5878;display:-webkit-box;-webkit-line-clamp:2;-webkit-box-orient:vertical;overflow:hidden;overflow-wrap:anywhere}
.wb-it.k-ref small.gone{color:#B93C0A}
.wb-rz{position:absolute;right:0;bottom:0;width:44px;height:44px;transform:translate(50%,50%) scale(var(--iz,1));cursor:nwse-resize;touch-action:none}
.wb-rz::after{content:'';position:absolute;inset:13px;border-radius:50%;background:#fff;border:3px solid #1E50E6;box-shadow:0 2px 6px rgba(22,36,74,.25)}
.wb-lb{position:absolute;transform:translate(-50%,-50%);max-width:190px;padding:3px 10px;border-radius:999px;background:#fff;border:1px solid var(--fg);color:var(--fg);font-size:13px;font-weight:600;line-height:1.35;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;cursor:pointer}
.wb-hint{position:absolute;left:50%;top:40%;transform:translate(-50%,-50%);margin:0;width:max-content;max-width:86%;text-align:center;white-space:pre-line;font-size:15px;line-height:1.7;color:#4A5878;pointer-events:none}
.wb-zoom{position:absolute;right:max(12px,env(safe-area-inset-right));bottom:calc(86px + env(safe-area-inset-bottom));display:flex;border-radius:14px;background:#fff;border:1px solid #DFE6F5;box-shadow:0 6px 18px rgba(22,36,74,.1);z-index:2}
.wb-zoom button{min-width:44px;height:44px;border:0;background:none;font:inherit;font-size:18px;color:#1E50E6;cursor:pointer}
.wb-zoom span{font-size:13px;font-weight:600}
/* 아래 도구 */
.wb-bar{flex:0 0 auto;display:flex;justify-content:center;gap:2px;padding:6px max(6px,env(safe-area-inset-right)) calc(6px + env(safe-area-inset-bottom)) max(6px,env(safe-area-inset-left));background:#fff;border-top:1px solid #DFE6F5;overflow-x:auto;scrollbar-width:none;z-index:3}
.wb-bar::-webkit-scrollbar{display:none}
.wb-bar.ctx{justify-content:safe center}
.wb-bar button{flex:0 0 auto;min-width:64px;min-height:58px;display:inline-flex;flex-direction:column;align-items:center;justify-content:center;gap:4px;padding:0 6px;border:0;border-radius:14px;background:none;font:inherit;font-size:12.5px;font-weight:600;color:#33426A;cursor:pointer;white-space:nowrap}
.wb-bar button.pri{color:#1E50E6}.wb-bar button.bad{color:#B3261E}
.wb-bar p{align-self:center;margin:0 12px;font-size:14px;color:#33426A}
@media(hover:hover){.wb-bar button:hover,.wb-ib:not(:disabled):hover,.wb-zoom button:hover{background:#EEF3FF}}
.wb-pop{position:absolute;left:50%;transform:translateX(-50%);bottom:calc(80px + env(safe-area-inset-bottom));display:flex;gap:6px;max-width:calc(100vw - 20px);box-sizing:border-box;overflow-x:auto;padding:8px;border-radius:18px;background:#fff;border:1px solid #DFE6F5;box-shadow:0 10px 28px rgba(22,36,74,.18);z-index:4}
.wb-pop[hidden]{display:none}
.wb-pop button{flex:0 0 auto;min-width:44px;height:44px;padding:0 14px;border-radius:12px;border:1px solid #DFE6F5;background:#fff;font:inherit;font-size:14px;font-weight:600;color:#33426A;cursor:pointer;white-space:nowrap}
.wb-pop button.on{border-color:#1E50E6;background:#EEF3FF;color:#1E50E6}
.wb-pop .sw{width:40px;min-width:40px;height:40px;padding:0;border-radius:50%;border:1px solid #B9C6E4}
.wb-pop .sw.on{outline:3px solid #1E50E6;outline-offset:1px}
.wb-edit{position:absolute;left:50%;transform:translateX(-50%);top:calc(64px + env(safe-area-inset-top));width:min(560px,calc(100% - 20px));box-sizing:border-box;padding:12px;border-radius:20px;background:#fff;border:1px solid #C9D7F5;box-shadow:0 16px 40px rgba(22,36,74,.24);z-index:5}
.wb-edit>div{display:flex;align-items:center;justify-content:space-between;margin-bottom:8px;font-size:15px}
.wb-edit .btn{min-height:42px}
.wb-edit textarea{display:block;width:100%;box-sizing:border-box;padding:10px 12px;border-radius:12px;border:1px solid #C9D7F5;background:#F8FBFF;font:inherit;font-size:16px;line-height:1.5;color:#16244A;resize:none;-webkit-user-select:text;user-select:text}
/* 작은 창 */
.wb-dlg{box-sizing:border-box;width:min(560px,calc(100vw - 32px));max-height:min(86dvh,760px);display:flex;flex-direction:column;gap:12px;padding:18px;border-radius:24px;background:#F8FBFF;border:1px solid #fff;box-shadow:0 24px 60px rgba(22,36,74,.25)}
.wb-sheet:focus{outline:none}
.wb-sheet.small .wb-dlg{width:min(400px,calc(100vw - 32px))}
.wb-dt{font-size:18px;color:#16244A;overflow-wrap:anywhere}
.wb-dh{display:flex;align-items:center;justify-content:space-between}
.wb-dlg input{width:100%;box-sizing:border-box;min-height:46px;padding:0 14px;border-radius:13px;border:1px solid #C9D7F5;background:#fff;font:inherit;font-size:16px;color:#16244A;-webkit-appearance:none;appearance:none}
.wb-da{display:flex;align-items:center;justify-content:flex-end;gap:10px;font-size:14px;color:#33426A}
.wb-da .btn{min-height:46px}.wb-da .btn:disabled{opacity:.5}
.wb-menu{display:flex;flex-direction:column;gap:6px}
.wb-menu button{min-height:50px;padding:0 16px;border-radius:14px;border:1px solid #DFE6F5;background:#fff;text-align:left;font:inherit;font-size:15.5px;color:#16244A;cursor:pointer}
.wb-menu .bad{color:#B3261E}
.wb-tabs{display:flex;gap:4px;padding:4px;border-radius:14px;background:#E6ECF8}
.wb-tabs button{flex:1;min-height:42px;border:0;border-radius:11px;background:none;font:inherit;font-size:14.5px;font-weight:600;color:#4A5878;cursor:pointer}
.wb-tabs button.on{background:#fff;color:#1E50E6}
.wb-pl{flex:1 1 auto;height:360px;min-height:120px;overflow-y:auto;overscroll-behavior:contain;border-radius:14px;background:#fff;border:1px solid #DFE6F5}
.wb-pl button{display:flex;align-items:center;gap:12px;width:100%;box-sizing:border-box;min-height:58px;padding:8px 14px;border:0;border-bottom:1px solid #E8EDF9;background:none;text-align:left;font:inherit;cursor:pointer}
.wb-pl button.on{background:#EEF3FF}
.wb-pl i{flex:0 0 24px;height:24px;border-radius:7px;border:2px solid #B9C6E4;box-sizing:border-box;display:flex;align-items:center;justify-content:center;font-style:normal;font-size:14px;font-weight:700;color:#fff}
.wb-pl .on i{background:#1E50E6;border-color:#1E50E6}
.wb-pl span{flex:1;min-width:0}
.wb-pl b,.wb-pl small{display:block;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.wb-pl b{font-size:15px;color:#16244A}.wb-pl small{margin-top:2px;font-size:12.5px;color:#4A5878}
.wb-pl em{flex:0 0 auto;font-style:normal;font-size:12px;font-weight:600;color:#B93C0A}
.wb-pl p{margin:0;padding:22px 16px;text-align:center;font-size:14px;color:#4A5878}
/* 원본을 보러 갔을 때 돌아오는 버튼 */
#wbBack{position:fixed;left:50%;transform:translateX(-50%);bottom:calc(98px + env(safe-area-inset-bottom));z-index:39;display:flex;align-items:center;border-radius:999px;background:#16244A;box-shadow:0 10px 26px rgba(22,36,74,.32)}
#wbBack button{display:inline-flex;align-items:center;gap:6px;min-height:46px;padding:0 8px 0 18px;border:0;background:none;color:#fff;font:inherit;font-size:14.5px;font-weight:600;cursor:pointer;white-space:nowrap}
#wbBack button+button{padding:0 16px 0 10px}
@media(max-width:699px){.wb-bar.ctx button{min-width:60px}}
@media(min-width:700px){#wbBack{bottom:28px}.wb-bar button{min-width:76px}}
/* 판이 열려 있는 동안 이동 막대는 숨김 (잠기면 다시 보임) */
body.area-on:has(#view:not(.lock-page)>.wb-full) .area-tabbar{display:none!important}
body:has(#view:not(.lock-page)>.wb-full) :is(.area-side,.area-fab,.nav-fabs,#wbBack){display:none!important}
body:has(#view:not(.lock-page)>.wb-full) .plan-toast{top:calc(70px + env(safe-area-inset-top));bottom:auto}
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
print('완료 - 화이트보드(Memories › Board)')
