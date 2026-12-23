# Library 2단계(나의 서재) 적용 스크립트 — 저장소 맨 위 폴더에서: python3 libshelf.py
# 고치는 파일: records.js, trash.js, areas.js, library.js, index.html / 새 파일: books.js, books.css
import hashlib, os, sys
md = lambda b: hashlib.md5(b).hexdigest()
BEFORE = {'records.js': '06ee8428f4751aea6bbb4403e05b483f', 'trash.js': '7f1ecb1656061b1db32c837eb1494385', 'areas.js': 'f67bca1652e4d917aa6d78f54c5bda0f', 'library.js': 'd14de5acd4c7bcf27df8e82411185c02', 'index.html': 'c5416ff06e5729a6c1c44d700a48b99d'}
AFTER = {'records.js': 'ae8c77f00a4286e4a76e8ed7c441eb81', 'trash.js': '5590b38dacae7338b3212c5a72a2db59', 'areas.js': '4a3ac9631d784d71e256c06f7a9867f2', 'library.js': '041dce8af1c81a92b2b3f72ee62c151b', 'index.html': 'cdc6f71c228015bd52d5fa1b9547132a', 'books.js': 'a19afea17045f9f06cd2d47b3f538468', 'books.css': 'ee34f1f01599e154b3ff6d389cdfd9cf'}
EDITS = [('records.js', "'mfolder','setting'];", "'mfolder','setting','book','bcol'];"), ('trash.js', "pcat:'인물 하위 분류'}", "pcat:'인물 하위 분류',book:'도서',bcol:'도서 컬렉션'}"), ('areas.js', "tlc:['story','people']};let", "tlc:['story','people'],book:['library','shelf']};let"), ('areas.js', '(proj|goalv|wcat|word|char|rboard|person|kw|tlc)\\/', '(proj|goalv|wcat|word|char|rboard|person|kw|tlc|book)\\/'), ('areas.js', "r.type!=='setting'&&!(", "r.type!=='setting'&&r.type!=='bcol'&&!("), ('areas.js', "relation:'Relations',person:'People'}", "relation:'Relations',person:'People',book:'도서'}"), ('areas.js', "const at=r.type==='person'?", 'const at=r.type===\'book\'?`data-book-open="${esc(r.id)}"`:r.type===\'person\'?'), ('areas.js', 'else L.viewLibrary(v,sub);', 'else L.viewLibrary(v,sub)?.catch?.(err=>v.innerHTML=`<div class="warning">서재를 불러오지 못했습니다. ${esc(err.message)}</div>`);'), ('areas.js', 'tlc:()=>window.archiveTlc?.view}', 'tlc:()=>window.archiveTlc?.view,book:()=>window.archiveBooks?.viewBook}'), ('areas.js', "const inA=st.area==='scrap'||st.area==='library',cur=PAGE[st.area]?PAGE[st.area][0]:inA?'archive':st.area,sub=PAGE[st.area]?PAGE[st.area][1]:inA?st.area:st.sub[cur];", "const ar=PAGE[st.area]?PAGE[st.area][0]:st.area,inA=ar==='scrap'||ar==='library',cur=inA?'archive':ar,sub=inA?ar:PAGE[st.area]?PAGE[st.area][1]:st.sub[cur];"), ('areas.js', "fab.addEventListener('click',e=>{", "fab.addEventListener('click',e=>{if(st.area==='archive'||st.area==='library'){window.archiveBooks?.bookSheet();return}"), ('areas.js', 'const syncFab=()=>{fab.hidden=!(window.archiveMemo&&', "const syncFab=()=>{const lib=st.area==='archive'||st.area==='library';fab.setAttribute('aria-label',lib?'도서 추가':'빠른 기록');fab.hidden=lib?!window.archiveBooks:!(window.archiveMemo&&"), ('library.js', '<div class="muted">도서 아카이브 · 준비 중</div>', '<div class="muted" id="lbCount">도서 아카이브</div>'), ('library.js', "  v.querySelectorAll('.lb-blk-body.scroll').forEach(", "  window.archiveBooks?.count().then(n=>{const c=document.getElementById('lbCount');if(c)c.textContent=n.all?`도서 ${n.all}권 · 읽는 중 ${n.read} · 완독 ${n.done}`:'도서 아카이브 · 첫 책을 등록해 보세요'}).catch(()=>{});\n  v.querySelectorAll('.lb-blk-body.scroll').forEach("), ('library.js', "  v.innerHTML=head('Library','도서 아카이브 · 읽는 책과 기록을 한곳에')+`\n", "  const top=head('Library','도서 아카이브 · 읽는 책과 기록을 한곳에')+`\n"), ('library.js', '<span>설정</span></button></div>\n  <div class="panel area-empty">', '<span>설정</span></button></div>`;\n  if(T[0]===\'shelf\'&&window.archiveBooks)return window.archiveBooks.viewShelf(v,top);\n  v.innerHTML=top+`<div class="panel area-empty">'), ('library.js', "단계에서 열립니다</span></div>`;\n  const seg=v.querySelector('.area-seg'),on", "단계에서 열립니다</span></div>`;centerTab(v)}\n function centerTab(v){const seg=v.querySelector('.area-seg'),on"), ('library.js', 'viewArchive(v)},viewLibrary};', 'viewArchive(v)},viewLibrary,centerTab};'), ('index.html', '<script src="./records.js?v=lock-20261220">', '<script src="./records.js?v=books-20261223">'), ('index.html', '<script src="./trash.js?v=trash-20261220">', '<script src="./trash.js?v=books-20261223">'), ('index.html', '<script src="./library.js?v=library-20261223"></script><script src="./areas.js?v=library-20261223"></script>', '<script src="./library.js?v=books-20261223"></script><link rel="stylesheet" href="./books.css?v=books-20261223"><script src="./books.js?v=books-20261223"></script><script src="./areas.js?v=books-20261223"></script>')]
NEW = {'books.js': r'''/* books-20261223: Library 2단계 — 나의 서재 · 도서 상세
   - 도서(type 'book') · 컬렉션(type 'bcol') · 사용자 카테고리(type 'setting', id 'lib-settings')는 기존 기록과 같은 저장소에 저장
   - 독서 노트(3단계) · 지식 보관함(4단계) · 대출 관리(5단계) · 책 정보 자동 채우기(7단계)가 이 기록에 이어 붙음 */
(()=>{
 if(window.SCRAP_GUEST_MODE||window.archiveBooks)return;
 const R=()=>window.archiveRecords,A=()=>window.archiveArea;
 const esc=s=>String(s??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
 const uid=()=>crypto.randomUUID?.()||Date.now()+'-'+Math.random().toString(36).slice(2);
 const pad=n=>String(n).padStart(2,'0');
 const ds=(d=new Date())=>`${d.getFullYear()}-${pad(d.getMonth()+1)}-${pad(d.getDate())}`;
 const parse=s=>{const [y,m,d]=String(s||'').split('-').map(Number);return new Date(y,(m||1)-1,d||1)};
 const addDays=(s,n)=>{const d=parse(s);d.setDate(d.getDate()+n);return ds(d)};
 const diff=(a,b)=>Math.round((parse(a)-parse(b))/864e5);
 const short=s=>{if(!s)return '';const d=parse(s),y=d.getFullYear();return `${y===new Date().getFullYear()?'':y+'. '}${d.getMonth()+1}. ${d.getDate()}.`};
 const full=s=>{if(!s)return '';const d=parse(s);return `${d.getFullYear()}. ${d.getMonth()+1}. ${d.getDate()}.`};
 const num=v=>{const n=Math.floor(Number(String(v??'').replace(/[^\d.]/g,'')));return Number.isFinite(n)&&n>0?n:0};
 const norm=s=>String(s||'').toLocaleLowerCase().replace(/\s+/g,' ').trim();
 function toast(t){let el=document.getElementById('planToast');if(!el){el=document.createElement('div');el.id='planToast';el.className='plan-toast';el.setAttribute('aria-live','polite');document.body.append(el)}
  el.textContent=t;el.classList.add('show');clearTimeout(el._t);el._t=setTimeout(()=>el.classList.remove('show'),2600)}
 /* ── 정해진 값 ── */
 const ST=[['read','읽는 중'],['want','읽고 싶은 책'],['done','완독'],['stop','중단'],['hold','보류'],['again','재독 중']];
 const stName=k=>ST.find(x=>x[0]===k)?.[1]||'읽고 싶은 책';
 const OWN=[['paper','종이책'],['ebook','전자책'],['loan','도서관 대출'],['sub','구독 서비스']];
 const ownName=k=>OWN.find(x=>x[0]===k)?.[1]||'';
 const CATS={'IT·개발':['바이브 코딩','웹 개발','AI','데이터베이스'],'게임':['게임 기획','시스템 설계','시나리오','게임 디자인'],'디자인':['UI·UX','그래픽','브랜딩','색채'],'창작':['세계관','글쓰기','스토리텔링','콘텐츠'],'비즈니스':['창업','마케팅','펀딩'],'심리':[],'생활':[],'인문':[],'문학':[],'언어':[]};
 const COLS=[{id:'lib-col-rec',name:'추천 도서',emoji:'⭐'},{id:'lib-col-keep',name:'평생 소장',emoji:'📌'},{id:'lib-col-fav',name:'즐겨찾기',emoji:'💙'}];
 const PAL=[['#3A6FF0','#1A3FA8'],['#7C4DDB','#3E1F8F'],['#F08A3A','#B4501A'],['#1F9E78','#0E5E46'],['#E24C7A','#9C1E48'],['#2C3E66','#141E36'],['#0EA5B7','#06626D'],['#B4572E','#6E2E12'],['#4B5563','#1F2937'],['#8B9A3B','#4E5A17']];
 const VIEWS=[['grid','그리드'],['list','리스트'],['shelf','책장'],['table','테이블'],['cal','캘린더']];
 const SID='lib-settings';
 /* ── 데이터 ── */
 let C={books:[],cols:[],projects:[],set:null},saving=Promise.resolve();
 async function load(){await saving.catch(()=>{});const all=await R().all();
  C={books:all.filter(r=>r.type==='book'),cols:all.filter(r=>r.type==='bcol').sort((a,b)=>String(a.createdAt).localeCompare(String(b.createdAt))),projects:all.filter(r=>r.type==='project'),set:all.find(r=>r.type==='setting'&&r.id===SID)||null};return C}
 const cats=()=>[...Object.keys(CATS),...(C.set?.cats||[]).filter(c=>!CATS[c])];
 const allCols=()=>[...COLS,...C.cols];
 const book=id=>C.books.find(b=>b.id===id);
 const isReading=b=>b.status==='read'||b.status==='again';
 const pct=b=>b.status==='done'?100:b.pages&&b.page?Math.min(100,Math.round(b.page/b.pages*100)):0;
 /* 전체 검색(홈)에서 찾는 글자도 함께 저장 */
 async function put(rec){if(rec.type==='book')rec.text=[rec.author,rec.subtitle,rec.publisher,rec.cat].filter(Boolean).join(' · ');
  const job=R().put(rec);saving=job.catch(()=>{});
  try{return await job}catch(e){toast('저장하지 못했습니다. '+(e?.message||'잠시 후 다시 시도해 주세요.'));return null}}
 const refresh=()=>window.archiveRefresh?.();
 const colorOf=b=>PAL[Number.isInteger(b.color)&&PAL[b.color]?b.color:[...String(b.id)].reduce((a,c)=>(a*31+c.charCodeAt(0))>>>0,7)%PAL.length];
 const okImg=s=>/^data:image\/(jpeg|png|webp|gif);base64,/.test(String(s||''));
 const okUrl=s=>/^https?:\/\/\S+$/i.test(String(s||''));
 const cover=(b,cls='')=>okImg(b.cover)?`<span class="lb-cover img ${cls}"><img src="${b.cover}" alt="" loading="lazy"></span>`:`<span class="lb-cover ${cls}" style="background:linear-gradient(160deg,${colorOf(b).join(',')})" aria-hidden="true"><i>${esc(b.title)}</i><em>${esc(b.author||'')}</em></span>`;
 const bar=n=>`<span class="lb-bar" role="progressbar" aria-label="진행률" aria-valuenow="${n}" aria-valuemin="0" aria-valuemax="100"><span style="width:${n}%"></span></span>`;
 const stars=n=>n?`<span class="lb-stars" role="img" aria-label="평점 5점 중 ${n}점">${'★'.repeat(n)}<s>${'★'.repeat(5-n)}</s></span>`:'';
 const loanTag=b=>{if(b.own!=='loan'||b.loan?.back)return '';if(!b.loan?.due)return '<span class="lb-badge lib">대출</span>';const n=diff(b.loan.due,ds());return `<span class="lb-badge lib">${n<0?`연체 ${-n}일`:n===0?'오늘 반납':`대출 D-${n}`}</span>`};
 const stTag=b=>`<span class="lb-badge ${esc(b.status)}">${stName(b.status)}${isReading(b)&&b.pages?` ${pct(b)}%`:''}</span>`;
 /* 상태가 바뀔 때 날짜 · 쪽수 정리 (직접 적은 값은 그대로 둠) */
 function applyStatus(b,old){if(b.status===old)return;const t=ds();
  if(b.status==='read'&&!b.start)b.start=t;
  if(b.status==='again'){if(old==='done'){b.reads=[...(b.reads||[]),{start:b.start||'',end:b.end||''}];b.reread=(b.reread||0)+1;b.start=t;b.end='';b.page=0}else if(!b.start)b.start=t}
  if(b.status==='done'){if(!b.end)b.end=t;if(b.pages)b.page=b.pages}}
 /* ── 나의 서재 ── */
 const VK='archive-shelf-view';
 const ui={q:'',st:'',cat:'',own:'',col:'',view:(()=>{try{return localStorage.getItem(VK)==='list'?'list':'grid'}catch{return 'grid'}})(),tab:'over',id:'',lq:''};
 let seq=0;
 const here=(area,sub)=>A()?.area===area&&(!sub||A().sub.library===sub);
 const inCol=(b,id)=>id==='lib-proj'?(b.links||[]).some(l=>l.kind==='project'&&C.projects.some(p=>p.id===l.id)):(b.cols||[]).includes(id);
 function filtered(){const q=norm(ui.q);return C.books.filter(b=>(!ui.st||b.status===ui.st)&&(!ui.cat||b.cat===ui.cat)&&(!ui.own||b.own===ui.own)&&(!ui.col||inCol(b,ui.col))
   &&(!q||norm([b.title,b.subtitle,b.author,b.translator,b.publisher,b.isbn,b.cat,(b.tags||[]).join(' '),...Object.values(b.after||{})].join(' ')).includes(q)))
  .sort((a,b)=>(isReading(b)-isReading(a))||String(b.updatedAt).localeCompare(String(a.updatedAt)))}
 const card=b=>`<button type="button" class="lb-book" data-book-open="${esc(b.id)}">${cover(b,'md')}<b>${esc(b.title)}</b><small>${esc(b.author||'저자 미입력')}</small><span class="lb-badges">${stTag(b)}${loanTag(b)}</span>${isReading(b)&&b.pages?bar(pct(b)):stars(b.ev?.rating||0)}</button>`;
 const row=b=>`<button type="button" class="lb-lrow" data-book-open="${esc(b.id)}">${cover(b,'xs')}<span class="t"><b>${esc(b.title)}</b><small>${esc([b.author,b.cat,ownName(b.own)].filter(Boolean).join(' · ')||'정보 미입력')}</small></span><span class="lb-badges">${stTag(b)}${loanTag(b)}</span><span class="p">${isReading(b)&&b.pages?bar(pct(b)):stars(b.ev?.rating||0)}</span></button>`;
 function drawList(){const box=document.getElementById('lbList');if(!box)return;const l=filtered(),any=ui.q||ui.st||ui.cat||ui.own||ui.col;
  box.innerHTML=!C.books.length?`<div class="panel area-empty"><b>아직 등록한 책이 없습니다</b><p>＋ 도서로 첫 책을 등록해 보세요. 제목만 적어도 저장됩니다.</p></div>`
   :!l.length?`<div class="panel area-empty"><b>조건에 맞는 책이 없습니다</b><p>검색어나 고른 조건을 바꿔 보세요.</p><button type="button" class="btn" data-lbk="reset">조건 모두 지우기</button></div>`
   :`${any?`<p class="lb-found">${l.length}권 찾음 <button type="button" data-lbk="reset">조건 모두 지우기</button></p>`:''}${ui.view==='list'?`<div class="panel lb-lrows">${l.map(row).join('')}</div>`:`<div class="lb-books">${l.map(card).join('')}</div>`}`}
 async function viewShelf(v,headHtml){const my=++seq;await load();if(my!==seq||!here('library','shelf'))return;
  if(ui.cat&&!cats().includes(ui.cat))ui.cat='';if(ui.col&&ui.col!=='lib-proj'&&!allCols().some(c=>c.id===ui.col))ui.col='';
  const had=document.activeElement?.id==='lbQ',pos=had?document.activeElement.selectionStart:0,sl=[...v.querySelectorAll('[data-sl]')].map(x=>x.scrollLeft);
  const n=k=>C.books.filter(b=>b.status===k).length;
  const chip=(k,v2,name,cnt)=>`<button type="button" class="lb-chip${ui[k]===v2?' on':''}" data-lbf="${k}" data-v="${esc(v2)}" aria-pressed="${ui[k]===v2}">${esc(name)}${cnt==null?'':`<small>${cnt}</small>`}</button>`;
  const projN=C.books.filter(b=>inCol(b,'lib-proj')).length;
  const colBtn=(id,e,name,c)=>`<button type="button" class="${ui.col===id?'on':''}" data-lbf="col" data-v="${esc(id)}" aria-pressed="${ui.col===id}"><b>${esc(e)} ${esc(name)}</b>${c}권</button>`;
  const mineCat=ui.cat&&!CATS[ui.cat],mineCol=C.cols.find(c=>c.id===ui.col);
  const own=(k,name)=>`<div class="lb-manage"><span>${k==='cat'?'카테고리':'컬렉션'} '${esc(name)}'</span><button type="button" data-lbk="ren-${k}">이름 바꾸기</button><button type="button" data-lbk="del-${k}">삭제</button></div>`;
  v.innerHTML=headHtml+`<div class="lb-toolbar"><input id="lbQ" class="lb-search" type="search" autocomplete="off" placeholder="제목 · 저자 · 키워드 검색" aria-label="서재 검색" value="${esc(ui.q)}"><button type="button" class="lb-add" data-lbk="add">＋ 도서</button></div>
   <div class="lb-filter">
    <div class="lb-frow" data-sl role="group" aria-label="독서 상태"><em>독서 상태</em>${chip('st','','전체',C.books.length)}${ST.map(([k,nm])=>chip('st',k,nm,n(k))).join('')}</div>
    <div class="lb-frow" data-sl role="group" aria-label="카테고리"><em>카테고리</em>${cats().map(c=>chip('cat',c,c)).join('')}<button type="button" class="lb-chip" data-lbk="new-cat">＋ 사용자 지정</button></div>
    <div class="lb-frow" data-sl role="group" aria-label="보유 형태"><em>보유 형태</em>${OWN.map(([k,nm])=>chip('own',k,nm)).join('')}<span class="lb-views" role="group" aria-label="보기 방식">${VIEWS.map(([k,nm],i)=>`<button type="button" data-lbv="${k}" class="${ui.view===k?'on':''}${i>1?' off':''}"${i>1?' aria-disabled="true"':` aria-pressed="${ui.view===k}"`}>${nm}</button>`).join('')}</span></div>
   </div>
   <div class="lb-coll" data-sl>${colBtn('lib-proj','📁','프로젝트별',projN)}${allCols().map(c=>colBtn(c.id,c.emoji||'📁',c.name,C.books.filter(b=>inCol(b,c.id)).length)).join('')}<button type="button" data-lbk="new-col"><b>＋ 새 컬렉션</b>사용자 지정 폴더</button></div>
   ${mineCat?own('cat',ui.cat):''}${mineCol?own('col',mineCol.name):''}<div id="lbList"></div>`;
  drawList();window.archiveLib?.centerTab?.(v);v.querySelectorAll('[data-sl]').forEach((x,i)=>x.scrollLeft=sl[i]||0);
  const q=v.querySelector('#lbQ');q.addEventListener('input',()=>{ui.q=q.value;drawList()});if(had){q.focus({preventScroll:true});try{q.setSelectionRange(pos,pos)}catch{}}}
 /* ── 도서 상세 ── */
 const EV=[['level','난이도'],['grasp','이해도'],['useful','실용성'],['value','소장 가치']];
 const AF=[['review','독후감','책을 덮고 난 뒤의 생각을 자유롭게 적어 보세요'],['learned','배운 점','새로 알게 된 것'],['apply','적용할 내용','일이나 작업에 써 볼 것'],['ask','추가 질문','더 알아보고 싶은 것']];
 const wait=(t,d,n)=>`<div class="lb-wait"><b>${t}</b><p>${d}</p><span class="area-stage">${n}단계에서 열립니다</span></div>`;
 /* 지금 속도로 읽었을 때 다 읽는 날 */
 function forecast(b){if(!isReading(b)||!b.start||!b.page||!b.pages||b.page>=b.pages)return '';const days=diff(ds(),b.start)+1;if(days<1)return '';const left=Math.ceil((b.pages-b.page)/(b.page/days));return left>730?'':addDays(ds(),left)}
 function linkList(b){const out=[];for(const l of b.links||[]){
   if(l.kind==='book'){const x=book(l.id);if(x)out.push({...l,name:x.title,at:`data-book-open="${esc(l.id)}"`,from:b.id})}
   if(l.kind==='post'){const x=posts.find(p=>p.id===l.id);if(x)out.push({...l,name:x.title||'제목 없음',at:`data-area-post="${esc(l.id)}"`,from:b.id})}
   if(l.kind==='project'){const x=C.projects.find(p=>p.id===l.id);if(x)out.push({...l,name:x.title||'제목 없음',at:`data-proj-open="${esc(l.id)}"`,from:b.id})}}
  for(const o of C.books)if(o.id!==b.id&&(o.links||[]).some(l=>l.kind==='book'&&l.id===b.id)&&!out.some(l=>l.kind==='book'&&l.id===o.id))out.push({kind:'book',id:o.id,name:o.title,at:`data-book-open="${esc(o.id)}"`,from:o.id,target:b.id});
  return out}
 const LK=[['book','관련 도서'],['post','관련 스크랩'],['project','관련 프로젝트']];
 function linksHtml(b,edit){const l=linkList(b);return `<div class="lb-link">${LK.map(([k,n])=>{const x=l.filter(i=>i.kind===k);return `<div><em>${n}</em><span class="lb-tags">${x.map(i=>`<span class="lb-tag"><button type="button" ${i.at}>${esc(i.name)}</button>${edit?`<button type="button" class="x" data-lbk="unlink" data-kind="${k}" data-from="${esc(i.from)}" data-v="${esc(i.target||i.id)}" aria-label="${esc(i.name)} 연결 해제">×</button>`:''}</span>`).join('')||'<span class="none">없음</span>'}</span></div>`}).join('')}
   <div><em>연관 키워드</em><span class="lb-tags">${(b.tags||[]).map(t=>`<span class="lb-tag"><button type="button" data-lbtag="${esc(t)}">#${esc(t)}</button></span>`).join('')||'<span class="none">없음</span>'}</span></div>
   <div><em>개념 사전</em><span class="none">Story 단어장 연결 · 4단계에서 열립니다</span></div></div>`}
 function evalHtml(b){const e=b.ev||{},sel=(k,o)=>`<select data-lbev="${k}" aria-label="${k==='grade'?'추천 등급':k==='again'?'재독 의향':'중요도'}"><option value="">미정</option>${o.map(x=>`<option${e[k]===x?' selected':''}>${x}</option>`).join('')}</select>`;
  return `<div class="lb-eval"><div><span>종합 평점</span><span class="lb-starin" role="group" aria-label="종합 평점">${[1,2,3,4,5].map(i=>`<button type="button" class="${i<=(e.rating||0)?'on':''}" data-lbrate="rating" data-v="${i}" aria-label="${i}점">★</button>`).join('')}</span></div>
   <div><span>추천 등급</span>${sel('grade',['S','A','B','C','D'])}</div>
   ${EV.map(([k,n])=>`<div><span>${n}</span><span class="lb-dots" role="group" aria-label="${n}">${[1,2,3,4,5].map(i=>`<button type="button" class="${i<=(e[k]||0)?'on':''}" data-lbrate="${k}" data-v="${i}" aria-label="${n} ${i}"><i></i></button>`).join('')}</span></div>`).join('')}
   <div><span>재독 의향</span>${sel('again',['있음','없음'])}</div><div><span>중요도</span>${sel('weight',['높음','보통','낮음'])}</div></div>`}
 async function viewBook(v,id){const my=++seq;await load();if(my!==seq||!here('book')||A().item!==id)return;
  /* 글을 적는 중에 동기화 등으로 다시 그려지면 적던 글이 사라지므로 건너뜀 */
  const ae=document.activeElement;if(ui.id===id&&ae?.matches?.('#view [data-lbaf]')&&v.querySelector(`[data-lbid="${CSS.escape(id)}"]`))return;
  const b=book(id),base=[['archive','Archive'],['library/home','Library'],['library/shelf','나의 서재']];
  if(!b){window.archiveCrumb?.([...base,['','찾을 수 없음']]);v.innerHTML='<div class="panel area-empty"><b>책을 찾지 못했습니다</b><p>삭제되었거나 다른 기기에서 아직 동기화되지 않았습니다.</p><button type="button" class="btn" data-area="library/shelf">나의 서재로</button></div>';return}
  if(ui.id!==id){ui.id=id;ui.tab='over';ui.lq=''}
  window.archiveCrumb?.([...base,['',b.title]]);
  const p=pct(b),fc=forecast(b),last=(b.reads||[]).at(-1);
  const meta=[['저자',b.author],['번역자',b.translator],['출판사',b.publisher],['출간일',full(b.pubDate)],['ISBN',b.isbn],['전체',b.pages?b.pages+'쪽':''],['키워드',(b.tags||[]).join(' · ')],['독서 목적',b.purpose],['이전 완독',full(last?.end)]].filter(x=>x[1]);
  const dates=[b.start&&`시작 ${short(b.start)}`,b.end?`완독 ${short(b.end)}`:fc&&`예상 완독 ${short(fc)}`].filter(Boolean).join(' · ');
  const T=[['over','개요'],['notes','독서 노트'],['after','독후 활동'],['links','연결 정보']];
  const H=(t,s)=>`<div class="lb-h2"><b>${t}</b><span>${s}</span></div>`;
  const noteWait=wait('독서 노트가 들어올 자리입니다','읽은 날짜 · 쪽수 · 요약 · 문장을 회차별로 남기고, 저장하면 진행률이 함께 바뀝니다.',3);
  const loan=b.own==='loan'&&(b.loan?.lib||b.loan?.due)?`<div class="lb-loan">${loanTag(b)}<span>${esc([b.loan.lib,b.loan.from&&`대출 ${short(b.loan.from)}`,b.loan.due&&`반납 예정 ${short(b.loan.due)}`].filter(Boolean).join(' · '))}</span></div>`:'';
  v.innerHTML=`<div class="panel lb-detail" data-lbid="${esc(id)}"><div class="lb-hero">${cover(b,'lg')}<div>
    <div class="lb-badges"><span class="lb-badge ${esc(b.status)}">${stName(b.status)}</span>${b.cat?`<span class="lb-badge">${esc(b.cat)}</span>`:''}${b.own?`<span class="lb-badge">${ownName(b.own)}</span>`:''}${allCols().filter(c=>(b.cols||[]).includes(c.id)).map(c=>`<span class="lb-badge">${esc(c.emoji||'📁')} ${esc(c.name)}</span>`).join('')}</div>
    <h2>${esc(b.title)}</h2>${b.subtitle?`<div class="sub">${esc(b.subtitle)}</div>`:''}
    <div class="lb-meta">${meta.map(([k,x])=>`<div><span>${k}</span><p>${esc(x)}</p></div>`).join('')}${okUrl(b.url)?`<div><span>관련 링크</span><p><a href="${esc(b.url)}" target="_blank" rel="noopener noreferrer">열기 ↗</a></p></div>`:''}</div>${loan}
    ${b.pages?`${bar(p)}<div class="lb-pct"><span>${p}% · ${b.status==='done'?b.pages:b.page||0} / ${b.pages}p</span><span>${esc(dates)}</span></div>`:`<div class="lb-pct"><span>전체 쪽수를 적으면 진행률이 표시됩니다</span><span>${esc(dates)}</span></div>`}
    <div class="lb-stat"><div><small>누적 독서 시간</small><b>0분</b></div><div><small>독서 횟수</small><b>0회</b></div><div><small>수집한 문장</small><b>0개</b></div><div><small>재독</small><b>${b.reread||0}회</b></div></div>
    <div class="lb-act">${b.pages&&b.status!=='done'?`<form data-lbpage><label for="lbPage">현재 쪽</label><input id="lbPage" type="text" inputmode="numeric" maxlength="5" autocomplete="off" value="${b.page||''}" placeholder="0"><span>/ ${b.pages}</span><button type="submit" class="pri">저장</button></form>`:''}<button type="button" data-lbk="edit">편집</button></div>
   </div></div>
   <div class="lb-sec" role="tablist">${T.map(([k,n])=>`<button type="button" role="tab" aria-selected="${ui.tab===k}" class="${ui.tab===k?'on':''}" data-lbtab="${k}">${n}</button>`).join('')}</div>
   ${ui.tab==='over'?`<div class="lb-grid2"><div>${H('독서 노트','회차별 · 최근 순')}${noteWait}</div><div class="lb-side"><div>${H('개인 평가','눌러서 바로 저장 · 같은 값을 다시 누르면 지움')}${evalHtml(b)}</div><div>${H('연결 정보','다른 영역과 연결')}${linksHtml(b,false)}</div></div></div>`:''}
   ${ui.tab==='notes'?noteWait:''}
   ${ui.tab==='after'?`<div class="lb-after">${AF.map(([k,n,ph])=>`<label><b>${n}</b><textarea data-lbaf="${k}" rows="${k==='review'?7:4}" placeholder="${ph}">${esc(b.after?.[k]||'')}</textarea></label>`).join('')}<div class="lb-after-f"><span>적는 칸을 벗어나면 자동으로 저장됩니다</span><button type="button" class="btn primary" data-lbk="after">저장</button></div></div>`:''}
   ${ui.tab==='links'?`${linksHtml(b,true)}<div class="lb-linkadd"><label for="lbLinkQ">연결 추가</label><input id="lbLinkQ" class="lb-search" type="search" autocomplete="off" placeholder="서재의 책 · 스크랩 · Work 프로젝트 이름 검색" value="${esc(ui.lq)}"><div id="lbLinkR"></div></div>`:''}</div>`;
  const q=v.querySelector('#lbLinkQ');if(q){const draw=()=>{ui.lq=q.value;linkResults(b)};q.addEventListener('input',draw);draw();if(ui.lqFocus){ui.lqFocus=false;q.focus({preventScroll:true})}}
  v.querySelectorAll('[data-lbaf]').forEach(t=>t.addEventListener('change',()=>saveAfter(id,false)))}
 function linkResults(b){const box=document.getElementById('lbLinkR');if(!box)return;const q=norm(ui.lq);if(!q){box.innerHTML='';return}
  const have=new Set(linkList(b).map(l=>l.kind+l.id)),hit=(k,x,t)=>!have.has(k+x.id)&&norm(t).includes(q);
  const l=[...C.books.filter(x=>x.id!==b.id&&hit('book',x,x.title+' '+x.author)).slice(0,5).map(x=>['book','도서',x]),...posts.filter(x=>hit('post',x,x.title)).slice(0,5).map(x=>['post','스크랩',x]),...C.projects.filter(x=>hit('project',x,x.title)).slice(0,5).map(x=>['project','프로젝트',x])];
  box.innerHTML=l.map(([k,n,x])=>`<button type="button" data-lbk="link" data-kind="${k}" data-v="${esc(x.id)}"><span class="lb-badge">${n}</span>${esc(x.title||'제목 없음')}</button>`).join('')||'<p class="none">찾는 항목이 없습니다.</p>'}
 async function saveAfter(id,say){const b=book(id);if(!b)return;const a={...(b.after||{})};document.querySelectorAll('#view [data-lbaf]').forEach(t=>{a[t.dataset.lbaf]=t.value});b.after=a;if(await put(b)&&say)toast('저장했습니다.')}
 /* ── 창 (Library는 잠금 대상이 아니므로 잠금과 연결된 memo-sheet를 쓰지 않음) ── */
 let open=null;
 function sheet(label,cls=''){const back=document.activeElement,w=document.createElement('div');w.className='lb-sheet '+cls;w.tabIndex=-1;w.setAttribute('role','dialog');w.setAttribute('aria-modal','true');w.setAttribute('aria-label',label);document.body.append(w);w.focus({preventScroll:true});document.body.classList.add('memo-open');
  const s={w,close(){w.remove();if(open===s)open=null;if(!document.querySelector('.lb-sheet,.memo-sheet'))document.body.classList.remove('memo-open');if(back?.isConnected)back.focus({preventScroll:true})}};return s}
 /* 이름 하나 묻는 작은 창 */
 function askName(title,hint,val=''){return new Promise(ok=>{const s=sheet(title,'small');let done=false;const end=v=>{if(done)return;done=true;s.close();ok(v)};
  s.w.innerHTML=`<form class="lb-spanel"><div class="lb-h2"><b>${esc(title)}</b></div><input class="lb-search" maxlength="30" autocomplete="off" value="${esc(val)}" placeholder="${esc(hint)}" aria-label="${esc(title)}"><div class="lb-sfoot"><button type="button" class="btn" data-x>취소</button><button type="submit" class="btn primary">저장</button></div></form>`;
  const i=s.w.querySelector('input');setTimeout(()=>i.focus(),40);s.w.addEventListener('click',e=>{if(e.target===s.w||e.target.closest('[data-x]'))end(null)});
  s.w.addEventListener('keydown',e=>{if(e.key==='Escape'){e.stopPropagation();end(null)}});
  s.w.querySelector('form').addEventListener('submit',e=>{e.preventDefault();const v=i.value.replace(/\s+/g,' ').trim();if(!v){i.focus();return}end(v)})})}
 async function addCat(name){if(cats().includes(name)){toast('이미 있는 카테고리입니다.');return true}
  const r=await put({...(C.set||{}),id:SID,type:'setting',key:'library',title:'',cats:[...(C.set?.cats||[]),name]});if(r)C.set=r;return !!r}
 async function newCol(){const v=await askName('새 컬렉션','예: 🎮 게임 기획 참고');if(!v)return null;const m=/^(\p{Extended_Pictographic}\uFE0F?)\s*(.+)$/u.exec(v),name=m?m[2]:v;
  if(allCols().some(c=>c.name===name)){toast('같은 이름의 컬렉션이 있습니다.');return null}
  const r=await put({id:uid(),type:'bcol',title:name,name,emoji:m?m[1]:'📁'});if(r)C.cols.push(r);return r}
 function shrink(file){return new Promise((ok,no)=>{const img=new Image(),url=URL.createObjectURL(file);img.onload=()=>{const k=Math.min(1,480/Math.max(img.width,img.height)),c=document.createElement('canvas');c.width=Math.max(1,Math.round(img.width*k));c.height=Math.max(1,Math.round(img.height*k));const x=c.getContext('2d');x.fillStyle='#fff';x.fillRect(0,0,c.width,c.height);x.drawImage(img,0,0,c.width,c.height);URL.revokeObjectURL(url);ok(c.toDataURL('image/jpeg',.82))};img.onerror=()=>{URL.revokeObjectURL(url);no(Error('이미지를 읽지 못했습니다.'))};img.src=url})}
 async function bookSheet(id){if(open)return;await load();if(open)return;const src=id?book(id):null;if(id&&!src)return;const isNew=!src;
  const b=src?JSON.parse(JSON.stringify(src)):{id:uid(),type:'book',title:'',author:'',status:'want',own:'paper',cat:ui.cat||'',tags:[],cols:ui.col&&ui.col!=='lib-proj'?[ui.col]:[],links:[],pages:0,page:0};
  const old=isNew?'':src.status;let more=false;
  const s=sheet(isNew?'도서 추가':'도서 편집');open=s;const w=s.w;
  const F=(k,label,o='')=>`<div class="plan-field"><label for="lbF-${k}">${label}</label><input id="lbF-${k}" data-f="${k}" autocomplete="off" value="${esc(k==='tags'?(b.tags||[]).join(', '):k==='pages'||k==='page'||k==='reread'?(b[k]||''):b[k]||'')}" ${o}></div>`;
  const L=(k,label,o='')=>`<div class="plan-field"><label for="lbL-${k}">${label}</label><input id="lbL-${k}" data-l="${k}" autocomplete="off" value="${esc(b.loan?.[k]||'')}" ${o}></div>`;
  const chips=(k,list,cur)=>`<div class="plan-chips">${list.map(([v,n])=>`<button type="button" data-s="${k}" data-v="${esc(v)}" class="${(Array.isArray(cur)?cur.includes(v):cur===v)?'on':''}" aria-pressed="${Array.isArray(cur)?cur.includes(v):cur===v}">${esc(n)}</button>`).join('')}`;
  const keep=()=>{w.querySelectorAll('[data-f]').forEach(i=>{const k=i.dataset.f;b[k]=k==='tags'?[...new Set(i.value.split(/[,#\n]/).map(x=>x.trim()).filter(Boolean))]:['pages','page','reread'].includes(k)?num(i.value):i.value.trim()});
   const l=w.querySelectorAll('[data-l]');if(l.length){b.loan={...(b.loan||{})};l.forEach(i=>b.loan[i.dataset.l]=i.value.trim())}more=!!w.querySelector('details')?.open};
  const draw=()=>{const ae=document.activeElement,fk=w.contains(ae)&&ae.dataset.s?`[data-s="${ae.dataset.s}"]${ae.dataset.v!=null?`[data-v="${CSS.escape(ae.dataset.v)}"]`:''}`:'',y=w.querySelector('.lb-spanel')?.scrollTop||0,sub=(CATS[b.cat]||[]).filter(t=>!(b.tags||[]).includes(t));
   w.innerHTML=`<div class="lb-spanel"><div class="lb-stop"><button type="button" class="memo-x" data-s="close" aria-label="닫기">✕</button><b>${isNew?'도서 추가':'도서 편집'}</b>${isNew?'<span></span>':'<button type="button" class="memo-ic danger" data-s="del" aria-label="도서 삭제">🗑</button>'}</div>
   ${F('title','제목 <small>(필수)</small>','maxlength="200" placeholder="책 제목"')}
   <div class="lb-two">${F('author','저자','maxlength="120"')}${F('pages','전체 쪽수','inputmode="numeric" maxlength="5" placeholder="예: 300"')}</div>
   <div class="plan-field"><label>독서 상태</label>${chips('status',ST,b.status)}</div></div>
   ${isReading(b)||b.status==='hold'||b.status==='stop'?`<div class="lb-two">${F('page','현재 쪽','inputmode="numeric" maxlength="5" placeholder="0"')}${F('start','시작일','type="date"')}</div>`:b.status==='done'?`<div class="lb-two">${F('start','시작일','type="date"')}${F('end','완독일','type="date"')}</div>`:''}
   <div class="plan-field"><label>보유 형태</label>${chips('own',OWN,b.own)}</div></div>
   ${b.own==='loan'?`<div class="lb-loanbox">${L('lib','도서관','maxlength="60" placeholder="예: 강남도서관"')}<div class="lb-two">${L('from','대출일','type="date"')}${L('due','반납 예정일','type="date"')}</div></div>`:''}
   <div class="plan-field"><label>카테고리</label>${chips('cat',cats().map(c=>[c,c]),b.cat)}<button type="button" data-s="newcat">＋ 사용자 지정</button></div></div>
   ${F('tags','키워드 <small>(쉼표로 구분)</small>','maxlength="300" placeholder="예: AI, 프로토타입"')}
   ${sub.length?`<div class="plan-chips lb-sub">${sub.map(t=>`<button type="button" data-s="tag" data-v="${esc(t)}">＋ ${esc(t)}</button>`).join('')}</div>`:''}
   <details ${more?'open':''}><summary>표지 · 출판 정보 · 컬렉션 더 적기</summary>
    <div class="lb-coverin">${cover({...b,title:b.title||'제목'},'pv')}<div><div class="lb-pal" role="group" aria-label="표지 색">${PAL.map((c,i)=>`<button type="button" data-s="color" data-v="${i}" class="${colorOf(b)===c?'on':''}" style="background:${c[0]}" aria-label="표지 색 ${i+1}"></button>`).join('')}</div>
     <div class="plan-chips"><label class="btn lb-file">사진 고르기<input type="file" accept="image/*" data-cover></label>${b.cover?'<button type="button" data-s="nocover">사진 빼기</button>':''}</div></div></div>
    ${F('subtitle','부제','maxlength="200"')}
    <div class="lb-two">${F('translator','번역자','maxlength="80"')}${F('publisher','출판사','maxlength="80"')}</div>
    <div class="lb-two">${F('pubDate','출간일','type="date"')}${F('isbn','ISBN','maxlength="20" inputmode="numeric"')}</div>
    <div class="lb-two">${F('purpose','독서 목적','maxlength="200" placeholder="왜 읽는지"')}${F('reread','재독 횟수','inputmode="numeric" maxlength="3" placeholder="0"')}</div>
    ${F('url','관련 링크','type="url" maxlength="500" placeholder="https://"')}
    <div class="plan-field"><label>컬렉션</label>${chips('col',allCols().map(c=>[c.id,`${c.emoji||'📁'} ${c.name}`]),b.cols||[])}<button type="button" data-s="newcol">＋ 새 컬렉션</button></div></div>
   </details>
   <div class="lb-sfoot"><button type="button" class="btn primary" data-s="save">${isNew?'서재에 추가':'저장'}</button></div></div>`;
   w.querySelector('.lb-spanel').scrollTop=y;((fk&&w.querySelector(fk))||w).focus({preventScroll:true})};
  draw();if(isNew&&matchMedia('(hover:hover)').matches)setTimeout(()=>w.querySelector('[data-f="title"]')?.focus(),40);
  /* 처음 비교 기준: 화면에 그려진 값으로 맞춤 */
  keep();const base=JSON.stringify(b);const dirty=()=>{keep();return JSON.stringify(b)!==base};
  const closeSafe=()=>{if(dirty()&&!confirm('저장하지 않은 내용이 있습니다. 닫을까요?'))return;s.close()};
  w.addEventListener('keydown',e=>{if(e.key==='Escape'){e.stopPropagation();closeSafe()}else if(e.key==='Enter'&&e.target.matches('input:not([type=file])')&&!e.isComposing)e.preventDefault()});
  w.addEventListener('change',async e=>{if(!e.target.matches('[data-cover]'))return;const f=e.target.files?.[0];if(!f)return;keep();try{b.cover=await shrink(f)}catch(x){toast(x.message)}draw()});
  let busy=false;
  w.addEventListener('click',async e=>{const t=e.target.closest('[data-s]');if(!t)return;const k=t.dataset.s,v=t.dataset.v;
   if(k==='close'){closeSafe();return}keep();
   if(k==='status'){b.status=v;if(v==='read'&&!b.start)b.start=ds();if(v==='done'&&!b.end)b.end=ds();draw();return}
   if(k==='own'){b.own=v;if(v==='loan'&&!b.loan?.from){b.loan={...(b.loan||{}),from:ds(),due:b.loan?.due||addDays(ds(),14)}}draw();return}
   if(k==='cat'){b.cat=b.cat===v?'':v;draw();return}
   if(k==='tag'){b.tags=[...(b.tags||[]),v];draw();return}
   if(k==='color'){b.color=Number(v);delete b.cover;draw();return}
   if(k==='nocover'){delete b.cover;draw();return}
   if(k==='col'){b.cols=(b.cols||[]).includes(v)?b.cols.filter(x=>x!==v):[...(b.cols||[]),v];draw();return}
   if(k==='newcat'){const n=await askName('새 카테고리','예: 여행');if(n&&await addCat(n)){b.cat=n;draw()}return}
   if(k==='newcol'){const c=await newCol();if(c){b.cols=[...(b.cols||[]),c.id];draw()}return}
   if(k==='del'){if(!confirm(`'${src.title}'을(를) 삭제할까요?\n기록 휴지통에서 30일 안에 복구할 수 있습니다.`))return;if(!await put({...src,deletedAt:new Date().toISOString()}))return;s.close();toast('책을 휴지통으로 옮겼습니다.');window.archiveShow?.('library','shelf');return}
   if(k==='save'){if(busy)return;const bad=(f,m)=>{const d=w.querySelector('details'),i=w.querySelector(`[data-f="${f}"],[data-l="${f}"]`);if(d?.contains(i))d.open=true;i?.focus();toast(m)};
    if(!b.title){bad('title','책 제목을 적어 주세요.');return}
    if(b.url&&!okUrl(b.url)){bad('url','링크는 https:// 로 시작해야 합니다.');return}
    if(b.start&&b.end&&b.end<b.start&&b.status==='done'){bad('end','완독일이 시작일보다 빠릅니다.');return}
    if(b.own==='loan'&&b.loan?.from&&b.loan?.due&&b.loan.due<b.loan.from){bad('due','반납 예정일이 대출일보다 빠릅니다.');return}
    if(b.pages&&b.page>b.pages){bad('page','현재 쪽이 전체 쪽수보다 큽니다.');return}
    if(isNew&&C.books.some(x=>norm(x.title)===norm(b.title)&&norm(x.author)===norm(b.author))&&!confirm('같은 제목과 저자의 책이 이미 서재에 있습니다. 그래도 추가할까요?'))return;
    if(!isNew&&old==='done'&&b.status==='again'){const n=b.reread||0;applyStatus(b,old);if(n!==(src.reread||0))b.reread=n}else applyStatus(b,old);
    if(b.status!=='done'&&!isNew&&old==='done'&&b.status!=='again')b.end='';
    busy=true;const r=await put(b);busy=false;if(!r)return;s.close();toast(isNew?'서재에 추가했습니다.':'저장했습니다.');
    if(isNew&&!here('library','shelf')&&!here('book'))window.archiveShow?.('library','shelf');else refresh()}});}
 function openBook(id){const a=A();if(!a)return;a.item=id;window.archiveShow?.('book')}
 /* ── 누르기 ── */
 document.addEventListener('click',async e=>{const t=e.target;if(!t.closest||t.closest('.lb-sheet'))return;let x;
  if((x=t.closest('[data-book-open]'))){e.preventDefault();openBook(x.dataset.bookOpen);return}
  if((x=t.closest('[data-lbf]'))){const k=x.dataset.lbf,v=x.dataset.v;ui[k]=ui[k]===v?'':v;refresh();return}
  if((x=t.closest('[data-lbv]'))){if(x.getAttribute('aria-disabled')){toast('책장 · 테이블 · 캘린더 보기는 6단계에서 열립니다.');return}ui.view=x.dataset.lbv;try{localStorage.setItem(VK,ui.view)}catch{}refresh();return}
  if((x=t.closest('[data-lbtag]'))){Object.assign(ui,{q:x.dataset.lbtag,st:'',cat:'',own:'',col:''});window.archiveShow?.('library','shelf');return}
  if((x=t.closest('[data-lbtab]'))){ui.tab=x.dataset.lbtab;refresh();return}
  if((x=t.closest('[data-lbrate]'))){const b=book(ui.id);if(!b)return;const k=x.dataset.lbrate,v=Number(x.dataset.v);b.ev={...(b.ev||{})};b.ev[k]=b.ev[k]===v?0:v;if(await put(b))refresh();return}
  if(!(x=t.closest('[data-lbk]')))return;const k=x.dataset.lbk,b=book(ui.id);
  if(k==='add'){bookSheet();return}
  if(k==='edit'){if(b)bookSheet(b.id);return}
  if(k==='reset'){Object.assign(ui,{q:'',st:'',cat:'',own:'',col:''});refresh();return}
  if(k==='after'){if(b)saveAfter(b.id,true);return}
  if(k==='new-cat'){const n=await askName('새 카테고리','예: 여행');if(n&&await addCat(n))refresh();return}
  if(k==='new-col'){if(await newCol())refresh();return}
  if(k==='ren-cat'){const o=ui.cat,n=await askName('카테고리 이름 바꾸기','',o);if(!n||n===o)return;if(cats().includes(n)){toast('이미 있는 카테고리입니다.');return}
   const r=await put({...C.set,cats:C.set.cats.map(c=>c===o?n:c)});if(!r)return;C.set=r;for(const y of C.books.filter(y=>y.cat===o)){y.cat=n;await put(y)}ui.cat=n;refresh();return}
  if(k==='del-cat'){const o=ui.cat,l=C.books.filter(y=>y.cat===o);if(!confirm(`카테고리 '${o}'을(를) 삭제할까요?${l.length?`\n책 ${l.length}권은 그대로 남고 카테고리만 비워집니다.`:''}`))return;
   const r=await put({...C.set,cats:C.set.cats.filter(c=>c!==o)});if(!r)return;C.set=r;for(const y of l){y.cat='';await put(y)}ui.cat='';refresh();return}
  if(k==='ren-col'){const c=C.cols.find(y=>y.id===ui.col);if(!c)return;const n=await askName('컬렉션 이름 바꾸기','',c.name);if(!n||n===c.name)return;if(allCols().some(y=>y.name===n)){toast('같은 이름의 컬렉션이 있습니다.');return}if(await put({...c,name:n,title:n}))refresh();return}
  if(k==='del-col'){const c=C.cols.find(y=>y.id===ui.col);if(!c||!confirm(`컬렉션 '${c.name}'을(를) 삭제할까요?\n안에 있던 책은 서재에 그대로 남습니다.`))return;if(await put({...c,deletedAt:new Date().toISOString()})){ui.col='';refresh()}return}
  if(k==='link'&&b){b.links=[...(b.links||[]),{kind:x.dataset.kind,id:x.dataset.v}];ui.lq='';ui.lqFocus=true;if(await put(b)){toast('연결했습니다.');refresh()}return}
  if(k==='unlink'){const o=book(x.dataset.from);if(!o)return;o.links=(o.links||[]).filter(l=>!(l.kind===x.dataset.kind&&l.id===x.dataset.v));if(await put(o))refresh()}});
 document.addEventListener('change',async e=>{const s=e.target.closest?.('[data-lbev]');if(!s)return;const b=book(ui.id);if(!b)return;b.ev={...(b.ev||{}),[s.dataset.lbev]:s.value};await put(b)});
 document.addEventListener('submit',async e=>{const f=e.target.closest?.('[data-lbpage]');if(!f)return;e.preventDefault();const b=book(ui.id);if(!b)return;const raw=f.querySelector('input').value.trim(),n=num(raw);
  if(!/^\d+$/.test(raw)){toast('쪽수를 숫자로 적어 주세요.');return}if(n>b.pages){toast(`전체 ${b.pages}쪽보다 큽니다.`);return}
  const old=b.status;b.page=n;if(n>=b.pages&&confirm('마지막 쪽까지 읽으셨습니다. 상태를 완독으로 바꿀까요?'))b.status='done';else if(n&&['want','hold','stop'].includes(old))b.status='read';
  applyStatus(b,old);f.querySelector('input').blur();if(await put(b)){toast(b.status==='done'?'완독으로 바꿨습니다.':`${n}쪽까지 저장했습니다.`);refresh()}});
 window.archiveBooks={viewShelf,viewBook,bookSheet:()=>bookSheet(),load,count:async()=>{await load();return {all:C.books.length,read:C.books.filter(isReading).length,done:C.books.filter(b=>b.status==='done').length}}};
})();
''', 'books.css': r'''/* books-20261223: 나의 서재 · 도서 상세 */
.lb-toolbar{display:flex;gap:10px;align-items:center;margin-bottom:12px}
.lb-search{flex:1;min-width:0;width:100%;box-sizing:border-box;min-height:50px;border-radius:16px;border:1px solid #E1E7F5;background:rgba(255,255,255,.85);padding:0 16px;color:#16244A;font:inherit;font-size:16px}
.lb-search::placeholder{color:#7A869F}
.lb-add{min-height:50px;padding:0 20px;border-radius:16px;border:0;background:linear-gradient(180deg,#4A8BFA,#2360E8);color:#fff;font:inherit;font-size:15px;font-weight:700;white-space:nowrap;box-shadow:0 8px 20px rgba(47,107,240,.28)}
.lb-filter{display:flex;flex-direction:column;gap:10px;margin-bottom:14px}
.lb-frow{display:flex;align-items:center;gap:8px;flex-wrap:wrap}
.lb-frow>em{flex:0 0 auto;font-style:normal;font-size:12.5px;font-weight:700;color:#5B6B90;min-width:64px}
.lb-chip{flex:0 0 auto;min-height:36px;font:inherit;font-size:13px;font-weight:600;color:#3A4A70;background:#fff;border:1px solid #DFE6F5;border-radius:999px;padding:0 13px;white-space:nowrap}
.lb-chip small{margin-left:4px;color:#5B6B90!important;font-size:12px}
.lb-chip.on{background:#1E50E6;border-color:#1E50E6;color:#fff}
html body .lb-chip.on small{color:#DCE7FF!important}
.lb-views{flex:0 0 auto;display:inline-flex;gap:2px;padding:3px;border-radius:12px;background:#EEF2FB;margin-left:auto}
.lb-views button{border:0;background:none;font:inherit;font-size:12.5px;font-weight:600;color:#4A5A80;min-height:32px;padding:0 10px;border-radius:9px;white-space:nowrap}
.lb-views button.on{background:#fff;color:#1E50E6;box-shadow:0 1px 6px rgba(30,80,230,.12)}
.lb-views button.off{color:#8A97B8}
.lb-coll{display:flex;gap:10px;overflow-x:auto;margin-bottom:14px;padding-bottom:2px;scrollbar-width:none}
.lb-coll::-webkit-scrollbar,.lb-frow::-webkit-scrollbar,.lb-sec::-webkit-scrollbar{display:none}
.lb-coll button{flex:0 0 auto;max-width:220px;text-align:left;padding:10px 14px;border-radius:14px;background:#fff;border:1px solid #E6ECFA;font:inherit;font-size:13px;color:#3A4A70}
.lb-coll button b{display:block;overflow:hidden;text-overflow:ellipsis;white-space:nowrap;color:#16244A;font-size:13.5px}
.lb-coll button.on{border-color:#1E50E6;background:#EEF3FF}
.lb-manage,.lb-found{display:flex;align-items:center;gap:10px;margin:0 0 12px;font-size:13px;color:#5B6B90}
.lb-manage button,.lb-found button{border:0;background:none;padding:8px 2px;font:inherit;font-size:13px;font-weight:600;color:#1E50E6}
.lb-books{display:grid;grid-template-columns:repeat(auto-fill,minmax(118px,1fr));gap:18px 14px;margin-bottom:22px}
.lb-book{display:flex;flex-direction:column;align-items:stretch;gap:6px;min-width:0;border:0;padding:0;background:none;text-align:left;font:inherit}
.lb-book>b{font-size:13.5px;line-height:1.35;color:#16244A;word-break:keep-all;overflow-wrap:anywhere;display:-webkit-box;-webkit-line-clamp:3;-webkit-box-orient:vertical;overflow:hidden}
.lb-book>small{font-size:12px;color:#5B6B90;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
/* 표지 */
.lb-cover{position:relative;flex:0 0 auto;box-sizing:border-box;border-radius:6px 8px 8px 6px;aspect-ratio:3/4.3;display:flex;flex-direction:column;justify-content:space-between;padding:8px 7px 7px 10px;color:#fff;overflow:hidden;box-shadow:0 6px 14px rgba(22,36,74,.18),inset 3px 0 0 rgba(0,0,0,.14)}
.lb-cover::after{content:'';position:absolute;left:4px;top:0;bottom:0;width:1px;background:rgba(255,255,255,.35)}
.lb-cover.img{padding:0;background:#E6ECFA}
.lb-cover.img::after{display:none}
.lb-cover img{width:100%;height:100%;object-fit:cover;display:block}
.lb-cover i{font-style:normal;font-weight:700;font-size:13px;line-height:1.3;word-break:keep-all;overflow-wrap:anywhere;display:-webkit-box;-webkit-line-clamp:5;-webkit-box-orient:vertical;overflow:hidden}
.lb-cover em{font-style:normal;font-size:10.5px;opacity:.9;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.lb-cover.lg{width:150px;padding:14px 12px 12px 16px}.lb-cover.lg i{font-size:17px}.lb-cover.lg em{font-size:11.5px}
.lb-cover.lg.img{padding:0}
.lb-cover.xs{width:36px;padding:4px}.lb-cover.xs i,.lb-cover.xs em{display:none}.lb-cover.xs.img{padding:0}
.lb-cover.pv{width:92px}.lb-cover.pv i{font-size:11px}
.lb-bar{display:block;height:7px;border-radius:99px;background:#DFE7F8;overflow:hidden}
.lb-bar>span{display:block;height:100%;border-radius:99px;background:linear-gradient(90deg,#3A87FE,#1E50E6)}
.lb-badges{display:flex;gap:4px;flex-wrap:wrap}
.lb-badge.read,.lb-badge.again{background:#E7EEFF;color:#1E50E6}.lb-badge.done{background:#E8F5EE;color:#1E7A4C}.lb-badge.want{background:#FFF6E0;color:#8A5410}.lb-badge.lib{background:#FFF1E6;color:#B93C0A}.lb-badge.stop,.lb-badge.hold{background:#F0F1F4;color:#565E6B}
.lb-stars{color:#E8960C;font-size:13px;letter-spacing:1px}.lb-stars s{text-decoration:none;color:#D9DEE9}
/* 리스트 */
.lb-lrows{padding:6px 14px!important;margin-bottom:22px}
.lb-lrow{display:flex;align-items:center;gap:12px;width:100%;padding:10px 0;border:0;border-bottom:1px solid #E6ECFA;background:none;text-align:left;font:inherit}
.lb-lrow:last-child{border-bottom:0}
.lb-lrow .t{flex:1;min-width:0}
.lb-lrow .t b,.lb-lrow .t small{display:block;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.lb-lrow .t b{font-size:14.5px;color:#16244A}.lb-lrow .t small{font-size:12.5px;margin-top:2px}
.lb-lrow .p{flex:0 0 90px}
/* 도서 상세 */
.lb-detail{padding:22px!important;margin-bottom:22px}
.lb-hero{display:grid;grid-template-columns:150px minmax(0,1fr);gap:24px;align-items:start}
.lb-hero h2{margin:6px 0 4px;font-size:26px;line-height:1.3;letter-spacing:-.3px;word-break:keep-all;overflow-wrap:anywhere}
.lb-hero .sub{font-size:14.5px;color:#5B6B90}
.lb-meta{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:6px 18px;font-size:13.5px;color:#293142;margin:12px 0}
.lb-meta>div{display:flex;gap:8px}.lb-meta span{flex:0 0 58px;color:#5B6B90}.lb-meta p{margin:0;min-width:0;overflow-wrap:anywhere}.lb-meta a{color:#1E50E6}
.lb-loan{display:flex;align-items:center;gap:8px;flex-wrap:wrap;margin:0 0 12px;font-size:13px;color:#5B6B90}
.lb-pct{display:flex;justify-content:space-between;gap:10px;flex-wrap:wrap;font-size:12.5px;color:#5B6B90;margin-top:6px}
.lb-stat{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:10px;margin-top:14px}
.lb-stat>div{padding:10px 12px;border-radius:12px;background:#F6F8FE;border:1px solid #E6ECFA}
.lb-stat small{display:block;font-size:12px}.lb-stat b{font-size:16px;color:#16244A}
.lb-act{display:flex;gap:8px;flex-wrap:wrap;align-items:center;margin-top:12px}
.lb-act form{display:flex;align-items:center;gap:8px;font-size:13.5px;color:#5B6B90}
.lb-act input{width:68px;min-height:42px;box-sizing:border-box;border-radius:12px;border:1px solid #D6E0F8;background:#fff;text-align:center;font:inherit;font-size:16px;color:#16244A}
.lb-act button{min-height:42px;font:inherit;font-size:13.5px;font-weight:700;border-radius:12px;padding:0 16px;border:1px solid #D6E0F8;background:#fff;color:#1E50E6}
.lb-act button.pri{background:#1E50E6;border-color:#1E50E6;color:#fff}
.lb-sec{display:flex;gap:6px;margin:18px 0 16px;border-bottom:1px solid #E6ECFA;overflow-x:auto;scrollbar-width:none}
.lb-sec button{flex:0 0 auto;border:0;background:none;font:inherit;font-size:14.5px;font-weight:700;color:#5B6B90;min-height:44px;padding:0 12px;border-bottom:2px solid transparent;white-space:nowrap}
.lb-sec button.on{color:#1E50E6;border-color:#1E50E6}
.lb-grid2{display:grid;grid-template-columns:minmax(0,1.3fr) minmax(0,1fr);gap:22px}
.lb-side{display:flex;flex-direction:column;gap:22px;min-width:0}
.lb-h2{display:flex;align-items:baseline;justify-content:space-between;gap:10px;margin:0 0 10px}
.lb-h2 b{font-size:16px;color:#16244A;white-space:nowrap}.lb-h2 span{font-size:12px;color:#5B6B90;text-align:right}
.lb-wait{display:flex;flex-direction:column;align-items:center;gap:6px;text-align:center;padding:28px 18px;border:1.5px dashed #C8D5F2;border-radius:16px;background:rgba(255,255,255,.5)}
.lb-wait b{color:#16244A;font-size:15px}.lb-wait p{margin:0;max-width:340px;font-size:13.5px;line-height:1.55;color:#5B6B90;word-break:keep-all}
.lb-eval{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:4px 14px}
.lb-eval>div{display:flex;align-items:center;gap:8px;min-height:40px;font-size:13px}
.lb-eval>div>span:first-child{flex:0 0 56px;color:#5B6B90;white-space:nowrap}
.lb-starin,.lb-dots{display:flex}
.lb-starin button{border:0;background:none;padding:0;width:22px;min-height:36px;font-size:18px;color:#D3DAE8}.lb-starin button.on{color:#E8960C}
.lb-dots button{border:0;background:none;padding:0 2px;width:22px;min-height:36px;display:flex;align-items:center}
.lb-dots i{width:100%;height:7px;border-radius:4px;background:#DDE4F2}.lb-dots button.on i{background:#3A87FE}
.lb-eval select{min-height:36px;max-width:100%;border-radius:10px;border:1px solid #D9E3F4;background:#fff;padding:0 8px;font:inherit;font-size:14px;color:#16244A}
.lb-link{display:flex;flex-direction:column;gap:8px}
.lb-link>div{display:flex;align-items:center;gap:10px;padding:8px 12px;border-radius:12px;background:#F6F8FE;font-size:13px;min-height:28px}
.lb-link em{flex:0 0 72px;font-style:normal;font-size:12px;font-weight:700;color:#5B6B90}
.none{color:#5B6B90;font-size:13px}
.lb-tags{display:flex;gap:6px;flex-wrap:wrap;min-width:0}
.lb-tag{display:inline-flex;align-items:center;max-width:100%;background:#E7EEFF;border-radius:999px}
.lb-tag button{border:0;background:none;min-height:30px;padding:0 10px;font:inherit;font-size:12.5px;color:#1E50E6;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.lb-tag button.x{flex:0 0 auto;padding:0 10px 0 2px;font-size:15px;color:#5B6B90}
.lb-linkadd{margin-top:16px}.lb-linkadd>label{display:block;font-size:13px;font-weight:700;color:#16244A;margin-bottom:6px}
#lbLinkR{display:flex;flex-direction:column;margin-top:6px}
#lbLinkR button{display:flex;align-items:center;gap:8px;min-height:44px;border:0;border-bottom:1px solid #E6ECFA;background:none;text-align:left;font:inherit;font-size:14px;color:#16244A}
.lb-after{display:flex;flex-direction:column;gap:14px}
.lb-after label b{display:block;font-size:14.5px;color:#16244A;margin-bottom:6px}
.lb-after textarea{width:100%;box-sizing:border-box;border-radius:14px;border:1px solid #D9E3F4;background:#fff;padding:12px 14px;font:inherit;font-size:16px;line-height:1.6;color:#16244A;resize:vertical}
.lb-after-f{display:flex;align-items:center;justify-content:space-between;gap:10px;font-size:12.5px;color:#5B6B90}
/* 입력 창 */
.lb-sheet{position:fixed;inset:0;z-index:60;background:rgba(22,36,74,.28);display:flex;align-items:center;justify-content:center;-webkit-backdrop-filter:blur(6px);backdrop-filter:blur(6px)}
.lb-sheet:focus{outline:none}
.lb-sheet.small{z-index:70;padding:16px}
.lb-spanel{box-sizing:border-box;width:min(640px,calc(100vw - 40px));max-height:min(88vh,860px);overflow-y:auto;overscroll-behavior:contain;display:flex;flex-direction:column;gap:14px;padding:16px 20px 0;border-radius:26px;background:#F8FBFF;border:1px solid #fff;box-shadow:0 24px 60px rgba(22,36,74,.25)}
.lb-sheet.small .lb-spanel{width:min(400px,100%);padding-top:20px}
.lb-stop{display:flex;align-items:center;justify-content:space-between;gap:8px}.lb-stop b{font-size:17px;color:#16244A}.lb-stop span{width:44px}
.lb-spanel .plan-field>input{width:100%;box-sizing:border-box;min-height:46px;border-radius:12px;border:1px solid #D9E3F4;background:#fff;padding:0 12px;font:inherit;font-size:16px;color:#16244A;-webkit-appearance:none;appearance:none}
.lb-spanel .plan-field{min-width:0}
.lb-spanel .plan-field label small{font-weight:400}
.lb-two{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:12px}
.lb-sub{margin-top:-6px}.lb-sub button{border-style:dashed!important;color:#1E50E6!important}
.lb-loanbox{display:flex;flex-direction:column;gap:12px;padding:14px;border-radius:16px;background:#FFF8F2;border:1px solid #F6DFCC}
.lb-spanel details{display:block;flex:0 0 auto;border-top:1px solid #E1E7F5}
.lb-spanel summary{cursor:pointer;padding:14px 0;font-size:14px;font-weight:700;color:#1E50E6}
.lb-spanel details>*:not(summary){margin-bottom:14px}
.lb-coverin{display:grid;grid-template-columns:92px 1fr;gap:16px;align-items:center}
.lb-pal{display:flex;flex-wrap:wrap;gap:6px;margin-bottom:10px}
.lb-pal button{width:36px;height:36px;border-radius:10px;border:3px solid #F8FBFF;padding:0}.lb-pal button.on{box-shadow:0 0 0 2px #1E50E6}
.lb-file{position:relative;overflow:hidden;display:inline-flex;align-items:center;min-height:40px}
.lb-file input{position:absolute;inset:0;opacity:0;cursor:pointer}
.lb-sfoot{position:sticky;bottom:0;z-index:2;display:flex;justify-content:flex-end;gap:8px;margin:0 -20px;padding:12px 20px 14px;background:#F8FBFF}
.lb-sfoot .btn{min-height:46px;min-width:110px}
@media (max-width:699px){
 .lb-frow{flex-wrap:nowrap;overflow-x:auto;scrollbar-width:none;margin-right:-13px;padding-right:13px}
 .lb-frow>em{min-width:0;margin-right:2px}
 .lb-views{margin-left:4px}
 .lb-books{grid-template-columns:repeat(3,minmax(0,1fr));gap:16px 12px}
 .lb-lrow{flex-wrap:wrap}.lb-lrow .t{flex:1 1 60%}.lb-lrow .p{flex:1 1 60px}.lb-lrow .lb-badges{margin-left:48px}
 .lb-detail{padding:18px 16px!important}
 .lb-hero{grid-template-columns:1fr;gap:14px}.lb-hero h2{font-size:21px}.lb-cover.lg{width:120px}
 .lb-meta{grid-template-columns:1fr}
 .lb-stat{grid-template-columns:repeat(2,minmax(0,1fr))}
 .lb-grid2{grid-template-columns:minmax(0,1fr)}
 .lb-eval{grid-template-columns:1fr}.lb-eval>div>span:first-child{flex-basis:72px}
 .lb-starin button,.lb-dots button{width:34px;min-height:40px}.lb-starin button{font-size:22px}
 .lb-sheet:not(.small) .lb-spanel{width:100vw;height:100%;max-height:none;border-radius:0;padding:calc(12px + env(safe-area-inset-top)) 16px 0}
 .lb-sheet:not(.small) .lb-sfoot{margin:auto -16px 0;padding:12px 16px calc(12px + env(safe-area-inset-bottom))}
 .lb-sfoot .btn.primary{flex:1}
}
@media (min-width:700px) and (max-width:1100px){.lb-grid2{grid-template-columns:minmax(0,1fr)}}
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
print('완료 - Library 2단계(나의 서재)')
