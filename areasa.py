# 웹사이트 개선 1차 · A단계 뼈대 (areas-20261218)
# 1) 영역 구조: 하단 탭 3개(Scrap · Memories · Work) · 태블릿 아이콘 레일 · 컴퓨터 사이드바 · 홈 대시보드
# 2) Memories · Work 영역 첫 화면 틀 (기능은 B~D단계에서 채움), 통합 검색
# 3) 새 기록 저장소(records.js): 스크랩 저장소와 분리된 별도 저장소 — 기존 스크랩 자료는 건드리지 않음
# 4) 백업 내보내기·불러오기에 새 기록 포함 (예전 백업 파일도 그대로 불러올 수 있음)
# ※ 게스트 화면(guest-app.html)은 수정하지 않고 그대로 둠 (이번부터 다시 만들지 않음)
# 사용: 사이트 폴더에서 python3 areasa.py  (여러 번 실행해도 결과 같음)
# 되돌리기: 만들어진 .bak 파일로 복원하고 areas.js · areas.css · records.js 삭제
import pathlib, shutil, sys, datetime, hashlib

MARK = 'areas-20261218'
idx, guest = pathlib.Path('index.html'), pathlib.Path('guest-app.html')
if not idx.exists() or not guest.exists():
    sys.exit('index.html / guest-app.html을 찾지 못했습니다. 사이트 폴더(sns-data)에서 실행해 주세요. 중단합니다.')
s = idx.read_text(encoding='utf-8')
g_md5 = hashlib.md5(guest.read_bytes()).hexdigest()
stamp = datetime.datetime.now().strftime('%Y%m%d-%H%M%S')
changed = []
if 'id="emojinav-20261126"' not in s:
    sys.exit('index.html에 이전 수정(emojinav)이 없습니다. main 최신 내용에서 브랜치를 만들었는지 확인해 주세요. 중단합니다.')

FILES = {
 'areas.js': r'''/* areas-20261218: 영역 구조(홈 · 스크랩 · 기록 · 업무) — A단계 뼈대
   - 하단 탭(휴대폰) · 아이콘 레일(태블릿) · 사이드바(컴퓨터)
   - 홈 대시보드, 기록·업무 영역 첫 화면 틀
   - 스크랩 화면은 기존 코드를 그대로 사용 */
(()=>{
 if(window.SCRAP_GUEST_MODE)return; /* 게스트 화면에서는 작동하지 않음 */
 const PHONE='(max-width:699px)',SIDE='(min-width:1024px)';
 const esc=s=>String(s??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
 const IC={
  home:'<path d="M4 11l8-7 8 7v9h-5v-6H9v6H4z"/>',
  scrap:'<path d="M7 3h10a1 1 0 0 1 1 1v17l-6-4-6 4V4a1 1 0 0 1 1-1z"/>',
  records:'<path d="M5 4h10l4 4v12H5z"/><path d="M15 4v4h4M8 12h8M8 16h5"/>',
  work:'<rect x="3" y="7" width="18" height="13" rx="2"/><path d="M9 7V5h6v2M3 12h18"/>',
  memo:'<path d="M5 4h14v16H5z"/><path d="M8 9h8M8 13h8M8 17h5"/>',
  diary:'<path d="M6 3h11a2 2 0 0 1 2 2v16H8a2 2 0 0 1-2-2z"/><path d="M6 17a2 2 0 0 1 2-2h11"/>',
  idea:'<path d="M9 18h6M10 21h4M12 3a6 6 0 0 0-4 10.5c.8.8 1 1.5 1 2.5h6c0-1 .2-1.7 1-2.5A6 6 0 0 0 12 3z"/>',
  schedule:'<rect x="3" y="5" width="18" height="16" rx="2"/><path d="M3 10h18M8 3v4M16 3v4"/>',
  project:'<path d="M3 7a2 2 0 0 1 2-2h4l2 2h8a2 2 0 0 1 2 2v8a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2z"/>',
  goal:'<circle cx="12" cy="12" r="8"/><circle cx="12" cy="12" r="4"/><circle cx="12" cy="12" r=".6"/>'};
 const icon=(n,s=22)=>`<svg width="${s}" height="${s}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">${IC[n]||''}</svg>`;
 const AREAS={
  scrap:{name:'Scrap',ko:'스크랩',sub:Object.entries(platforms).map(([k,v])=>[k,k==='naverblog'?'블로그':k==='twitter'?'X':v.name])},
  records:{name:'Memories',ko:'메모 · 일기 · 브레인스토밍',sub:[['memo','Memo'],['diary','Diary'],['idea','Brainstorm']],stage:{memo:'B',diary:'C',idea:'B'}},
  work:{name:'Work',ko:'일정 · 프로젝트 · 목표',sub:[['schedule','Schedule'],['project','Project'],['goal','Goal']],stage:{schedule:'C',project:'D',goal:'D'}}};
 const DESC={memo:['아직 메모가 없습니다','빠르게 적고, 고정하고, 색으로 구분하는 메모장입니다.'],
  diary:['아직 일기가 없습니다','날짜별 한 편, 사진과 오늘의 기분을 함께 남기는 일기장입니다.'],
  idea:['아직 아이디어가 없습니다','떠오른 생각을 카드로 적고 묶음별로 정리하는 보드입니다.'],
  schedule:['예정된 할 일이 없습니다','마감일과 중요도로 할 일을 관리하고 달력에서 한눈에 봅니다.'],
  project:['진행 중인 프로젝트가 없습니다','상태·기간과 관련 메모·스크랩을 한 페이지에 모읍니다.'],
  goal:['설정한 목표가 없습니다','목표 → 세부 결과 → 할 일로 나누고 진행률을 확인합니다.']};
 const st={area:'home',sub:{records:'memo',work:'schedule'},q:''};
 window.archiveArea=st;
 /* ── 주소(#/@home, #/@records/memo, #/@work/schedule, #/@scrap) ── */
 const hashOf=()=>st.area==='scrap'?(route.platform?'#/'+encodeURIComponent(route.platform)+(route.folder?'/'+encodeURIComponent(route.folder):''):'#/@scrap'):st.area==='home'?'#/':'#/@'+st.area+'/'+st.sub[st.area];
 const setHash=()=>{try{history.replaceState({navkit:1,p:route.platform,f:route.folder,navDepth:0,area:st.area},'',hashOf())}catch{}};
 (()=>{const h=location.hash||'';const m=/^#\/@(records|work|scrap)(?:\/([a-z]+))?/.exec(h);
  if(m){st.area=m[1];if(m[2]&&AREAS[m[1]].sub.some(x=>x[0]===m[2]))st.sub[m[1]]=m[2]}
  else if(/^#\/[^@]/.test(h))st.area='scrap';else st.area='home'})();
 /* ── 기존 화면 그리기·이동 감싸기 ── */
 const origRender=render;
 render=function(){if(st.area!=='scrap'){drawArea();return}origRender.apply(this,arguments);decorateScrap()};
 const prevGo=go;
 go=function(p=null,f=null){st.area='scrap';const r=prevGo(p,f);if(!p&&!f)render();setHash();syncNav();return r};
 window.go=go;
 const show=(area,sub)=>{st.area=area;if(sub)st.sub[area]=sub;if(area==='scrap'){go(null,null);return}
  route.platform=null;route.folder=null;st.q='';render();setHash();syncNav();scrollTo({top:0})};
 window.archiveShow=show;
 /* 경로의 「홈」·사이트 제목 → 홈 대시보드 */
 document.addEventListener('click',e=>{
  const h=e.target.closest('#crumb [data-nav="home"],#archiveTitle,#archiveEyebrow');
  if(h){e.preventDefault();e.stopPropagation();show('home');return}
  const a=e.target.closest('[data-area]');if(a){e.preventDefault();e.stopPropagation();const [ar,sb]=a.dataset.area.split('/');
   if(ar==='scrap'&&sb){go(sb,null);return}show(ar,sb);return}
  const p=e.target.closest('[data-area-post]');if(p){e.preventDefault();e.stopPropagation();const x=posts.find(y=>y.id===p.dataset.areaPost);if(x)go(x.platform,x.folderId)}
 },true);
 /* ── 스크랩 화면 꾸미기: 경로에 「스크랩」 추가, 플랫폼 탭 ── */
 function decorateScrap(){const c=$('crumb');if(c&&!c.querySelector('.area-crumb-scrap')){const home=c.querySelector('[data-nav="home"]');
   if(home){home.textContent='Home';const sep=document.createElement('span');sep.textContent='›';const b=document.createElement('button');b.type='button';b.dataset.area='scrap';b.className='area-crumb-scrap';b.textContent='Scrap';
    if(route.platform)home.after(sep,b);else{const s2=document.createElement('strong');s2.className='area-crumb-scrap';s2.textContent='Scrap';home.after(sep,s2)}}}
  const v=$('view');if(!v||!route.platform||v.querySelector('.area-seg'))return;
  const seg=document.createElement('div');seg.className='area-seg area-seg-scrap';seg.setAttribute('role','tablist');
  seg.innerHTML=AREAS.scrap.sub.map(([k,n])=>`<button type="button" role="tab" data-area="scrap/${k}" class="${k===route.platform?'on':''}" aria-selected="${k===route.platform}">${esc(n)}</button>`).join('');
  v.prepend(seg)}
 /* ── 홈 · 기록 · 업무 화면 ── */
 function crumb(parts){const c=$('crumb');if(!c)return;
  c.innerHTML=`<button data-nav="home">Home</button>`+parts.map((p,i)=>`<span>›</span>${i===parts.length-1?`<strong>${esc(p[1])}</strong>`:`<button type="button" data-area="${p[0]}">${esc(p[1])}</button>`}`).join('')}
 const fmt=s=>{const d=new Date(s);return isNaN(d)?'':`${d.getMonth()+1}. ${d.getDate()}.`};
 const recent=n=>[...posts].sort((a,b)=>String(b.createdAt||'').localeCompare(String(a.createdAt||''))).slice(0,n);
 const postRow=p=>{const f=folders.find(x=>x.id===p.folderId);return `<button type="button" class="area-row" data-area-post="${esc(p.id)}"><span class="area-row-t">${esc(p.title||'제목 없음')}</span><span class="area-row-m">${esc(platforms[p.platform]?.name||'')}${f?' · '+esc(f.name):''} · ${fmt(p.createdAt)}</span></button>`};
 function drawHome(v){crumb([]);$('crumb').innerHTML='<strong>Home</strong>';
  const nF=folders.length,nP=posts.length;
  v.innerHTML=`<div class="area-search"><input id="areaSearch" type="search" autocomplete="off" placeholder="전체 기록 검색 · 스크랩 · 메모 · 일기 · 할 일" value="${esc(st.q)}" aria-label="전체 기록 검색"></div>
  <div id="areaHomeBody"></div>`;
  const body=$('areaHomeBody');
  const draw=()=>{const q=st.q.trim().toLocaleLowerCase();
   if(q){const list=posts.filter(p=>[p.title,p.summary,(p.keywords||[]).join(' '),folders.find(f=>f.id===p.folderId)?.name||''].join(' ').toLocaleLowerCase().includes(q));
    body.innerHTML=`<div class="section-head"><div><h2>검색 결과</h2><h3>스크랩 ${list.length}개 · 메모·일기·할 일은 각 기능이 열리면 함께 검색됩니다.</h3></div></div><div class="area-list panel">${list.slice(0,30).map(postRow).join('')||'<p class="area-empty-t">찾는 기록이 없습니다.</p>'}</div>`;return}
   body.innerHTML=`<div class="section-head"><div><h2>오늘</h2><h3>${new Date().getMonth()+1}월 ${new Date().getDate()}일 · 할 일과 기록을 한눈에</h3></div></div>
   <div class="area-today">
    <button type="button" class="panel area-tile" data-area="work/schedule">${icon('schedule')}<b>오늘 할 일</b><span>0개 · 일정 기능 준비 중</span></button>
    <button type="button" class="panel area-tile" data-area="records/diary">${icon('diary')}<b>오늘 일기</b><span>아직 없음 · 일기 기능 준비 중</span></button>
   </div>
   <div class="section-head"><div><h2>영역</h2><h3>Scrap · Memories · Work로 이동합니다.</h3></div></div>
   <div class="area-cards">
    <button type="button" class="panel area-card" data-area="scrap">${icon('scrap',26)}<div><strong>Scrap</strong><div class="muted">플랫폼 4개 · 폴더 ${nF}개 · 스크랩 ${nP}개</div></div><span class="muted">열기 →</span></button>
    <button type="button" class="panel area-card" data-area="records">${icon('records',26)}<div><strong>Memories</strong><div class="muted">메모 · 일기 · 브레인스토밍</div></div><span class="muted">열기 →</span></button>
    <button type="button" class="panel area-card" data-area="work">${icon('work',26)}<div><strong>Work</strong><div class="muted">일정 · 프로젝트 · 목표</div></div><span class="muted">열기 →</span></button>
   </div>
   <div class="section-head"><div><h2>최근 스크랩</h2><h3>마지막으로 저장한 스크랩입니다.</h3></div></div>
   <div class="area-list panel">${recent(4).map(postRow).join('')||'<p class="area-empty-t">아직 스크랩이 없습니다.</p>'}</div>`};
  draw();const inp=$('areaSearch');inp.addEventListener('input',()=>{st.q=inp.value;draw()})}
 function calendar(){const t=new Date(),y=t.getFullYear(),m=t.getMonth(),first=new Date(y,m,1).getDay(),days=new Date(y,m+1,0).getDate();
  let cells='';for(let i=0;i<first;i++)cells+='<i></i>';for(let d=1;d<=days;d++)cells+=`<i class="${d===t.getDate()?'today':''}">${d}</i>`;
  return `<div class="panel area-cal"><div class="area-cal-h"><b>${y}년 ${m+1}월</b></div><div class="area-cal-g">${'일월화수목금토'.split('').map(x=>`<em>${x}</em>`).join('')}${cells}</div></div>`}
 function drawSection(v,area){const A=AREAS[area],sub=st.sub[area],name=A.sub.find(x=>x[0]===sub)[1];crumb([[area,A.name],[area+'/'+sub,name]]);
  const [t,d]=DESC[sub];
  v.innerHTML=`<div class="section-head"><div><h2>${A.name}</h2><h3>${A.ko}</h3></div></div>
  <div class="area-seg" role="tablist">${A.sub.map(([k,n])=>`<button type="button" role="tab" data-area="${area}/${k}" class="${k===sub?'on':''}" aria-selected="${k===sub}">${icon(k,17)}${esc(n)}</button>`).join('')}</div>
  ${sub==='schedule'?calendar():''}
  <div class="panel area-empty">${icon(sub,34)}<b>${t}</b><p>${d}</p><span class="area-stage">${A.stage[sub]}단계에서 열립니다</span></div>`}
 function drawArea(){const v=$('view');if(!v)return;v.classList.remove('home-search-idle');
  if(st.area==='home')drawHome(v);else drawSection(v,st.area);queueMicrotask(()=>window.scrapFontApply?.())}
 /* ── 이동 막대: 하단 탭 · 레일 · 사이드바 ── */
 const tab=document.createElement('nav');tab.className='nav-tabbar area-tabbar';tab.setAttribute('aria-label','영역 이동');
 tab.innerHTML=['scrap','records','work'].map(k=>`<button type="button" data-area="${k}" data-areatab="${k}"><b>${icon(k)}</b><span>${AREAS[k].name}</span></button>`).join('');
 const side=document.createElement('nav');side.className='area-side';side.setAttribute('aria-label','영역 이동');
 side.innerHTML=`<button type="button" class="area-side-home" data-area="home" data-areatab="home">${icon('home',20)}<span>Home</span></button>`+
  ['scrap','records','work'].map(k=>`<div class="area-side-g"><button type="button" class="area-side-a" data-area="${k}" data-areatab="${k}">${icon(k,20)}<span>${AREAS[k].name}</span></button>
  <div class="area-side-sub">${AREAS[k].sub.map(([s,n])=>`<button type="button" data-area="${k}/${s}" data-areasub="${k}/${s}">${esc(n)}</button>`).join('')}</div></div>`).join('');
 function syncNav(){const cur=st.area,sub=cur==='scrap'?route.platform:st.sub[cur];
  document.querySelectorAll('[data-areatab]').forEach(b=>{const on=b.dataset.areatab===cur;b.classList.toggle('on',on);b.setAttribute('aria-current',on?'page':'false')});
  document.querySelectorAll('[data-areasub]').forEach(b=>b.classList.toggle('on',b.dataset.areasub===cur+'/'+sub));
  const sideMode=matchMedia(SIDE).matches?'side':matchMedia(PHONE).matches?'':'rail';
  document.body.classList.toggle('area-mode-side',sideMode==='side');document.body.classList.toggle('area-mode-rail',sideMode==='rail');
  document.body.classList.toggle('area-on',true)}
 const start=()=>{document.body.append(tab,side);syncNav();
  new MutationObserver(()=>{if(st.area==='scrap')decorateScrap();syncNav()}).observe($('view'),{childList:true});
  addEventListener('resize',syncNav);if(st.area!=='scrap')render()};
 if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',start);else start();
})();
''',
 'areas.css': r'''/* areas-20261218: 영역 구조 디자인 (리퀴드 글래스에 맞춤) */
/* 휴대폰: 기존 플랫폼 탭바 대신 영역 탭 3개 */
body.area-on .nav-tabbar:not(.area-tabbar){display:none!important}
.area-tabbar{display:none}
@media (max-width:699px){body.area-on .area-tabbar{display:grid!important;grid-template-columns:repeat(3,1fr)!important}}
.area-tabbar button b svg{display:block;margin:0 auto}
/* 공통 글래스 */
.area-seg,.area-side,.area-search input,.area-row,.area-cal{-webkit-backdrop-filter:blur(16px) saturate(170%);backdrop-filter:blur(16px) saturate(170%)}
/* 영역 안 탭 */
.area-seg{display:flex;gap:4px;padding:4px;margin:0 0 16px;border-radius:16px;background:rgba(255,255,255,.5);border:1px solid rgba(255,255,255,.85);box-shadow:inset 0 1px 0 rgba(255,255,255,.9),0 4px 16px rgba(30,80,230,.06);overflow-x:auto;scrollbar-width:none}
.area-seg::-webkit-scrollbar{display:none}
.area-seg button{flex:1 0 auto;min-height:44px;display:inline-flex;align-items:center;justify-content:center;gap:6px;padding:0 14px;border:0;border-radius:12px;background:transparent;color:#5B6B90;font:inherit;font-size:15px;font-weight:600;cursor:pointer;white-space:nowrap}
.area-seg button.on{background:#fff;color:#1E50E6;box-shadow:0 2px 10px rgba(30,80,230,.12)}
.area-seg-scrap{margin-top:2px}
/* 홈 검색 */
.area-search{margin:0 0 18px}
.area-search input{width:100%;min-height:50px;padding:0 18px;border-radius:16px;border:1px solid rgba(255,255,255,.9);background:rgba(255,255,255,.62);color:#16244A;font:inherit;font-size:16px;box-shadow:inset 0 1px 0 #fff,0 4px 16px rgba(30,80,230,.06)}
.area-search input::placeholder{color:#8A97B8}
/* 오늘 타일 · 영역 카드 */
.area-today{display:grid;grid-template-columns:1fr 1fr;gap:14px;margin-bottom:22px}
.area-tile{display:flex;flex-direction:column;align-items:flex-start;gap:6px;text-align:left;cursor:pointer;font:inherit;color:#1E50E6;min-height:44px}
.area-tile b{font-size:17px;color:#16244A}
.area-tile span{font-size:13px;color:#5B6B90}
.area-tile svg{color:#3A87FE}
.area-cards{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:14px;margin-bottom:22px}
.area-card{display:grid;grid-template-columns:auto 1fr;grid-template-rows:auto auto;gap:6px 12px;align-items:center;text-align:left;cursor:pointer;font:inherit;color:#1E50E6}
.area-card svg{color:#3A87FE;grid-row:1}
.area-card strong{font-size:18px;color:#1E50E6}
.area-card>span{grid-column:1/-1;font-size:13px}
/* 목록 */
.area-list{padding:6px!important;display:flex;flex-direction:column;gap:4px;margin-bottom:22px}
.area-row{display:flex;flex-direction:column;align-items:flex-start;gap:3px;width:100%;min-height:52px;padding:10px 14px;border:0;border-radius:14px;background:rgba(255,255,255,.55);text-align:left;font:inherit;cursor:pointer}
.area-row:hover{background:#fff}
.area-row-t{font-size:15px;font-weight:600;color:#16244A}
.area-row-m{font-size:12.5px;color:#5B6B90}
.area-empty-t{margin:10px 14px;color:#5B6B90}
/* 빈 상태 */
.area-empty{display:flex;flex-direction:column;align-items:center;text-align:center;gap:8px;padding:38px 20px!important;color:#3A87FE}
.area-empty b{font-size:18px;color:#16244A}
.area-empty p{margin:0;font-size:14px;color:#5B6B90;max-width:360px}
.area-stage{margin-top:6px;font-size:12.5px;font-weight:600;color:#FF5C1F;background:#FFE9DF;border-radius:999px;padding:4px 12px}
/* 달력 */
.area-cal{margin-bottom:14px;padding:16px!important}
.area-cal-h{margin-bottom:10px;color:#16244A}
.area-cal-g{display:grid;grid-template-columns:repeat(7,1fr);gap:4px;text-align:center}
.area-cal-g em{font-style:normal;font-size:12px;color:#8A97B8;padding:4px 0}
.area-cal-g i{font-style:normal;font-size:14px;color:#16244A;padding:8px 0;border-radius:10px}
.area-cal-g i.today{background:#1E50E6;color:#fff;font-weight:700}
/* 태블릿: 아이콘 레일 · 컴퓨터: 사이드바 */
.area-side{display:none}
body.area-mode-rail .area-side,body.area-mode-side .area-side{display:flex;flex-direction:column;gap:6px;position:fixed;left:14px;top:14px;bottom:14px;z-index:9;padding:12px 8px;border-radius:24px;background:rgba(246,250,255,.82);border:1px solid rgba(255,255,255,.9);box-shadow:inset 0 1px 0 #fff,0 10px 30px rgba(30,80,230,.10);overflow-y:auto}
.area-side button{border:0;background:transparent;font:inherit;cursor:pointer;color:#5B6B90}
.area-side-home,.area-side-a{display:flex;align-items:center;gap:10px;min-height:48px;border-radius:14px;padding:0 12px;font-size:15px;font-weight:600}
.area-side-home.on,.area-side-a.on{background:#fff;color:#1E50E6;box-shadow:0 2px 10px rgba(30,80,230,.12)}
.area-side-sub{display:flex;flex-direction:column;gap:2px;padding:2px 0 8px 42px}
.area-side-sub button{text-align:left;min-height:36px;padding:0 10px;border-radius:10px;font-size:14px}
.area-side-sub button.on{color:#1E50E6;font-weight:600;background:rgba(227,236,255,.9)}
body.area-mode-side .area-side{width:232px}
body.area-mode-side .app{margin-left:262px!important;max-width:1180px!important}
body.area-mode-rail .area-side{width:84px;align-items:stretch}
body.area-mode-rail .area-side-home,body.area-mode-rail .area-side-a{flex-direction:column;justify-content:center;gap:3px;padding:8px 2px;font-size:12px;min-height:60px}
body.area-mode-rail .area-side-sub{display:none}
body.area-mode-rail .app{margin-left:100px!important}
/* 휴대폰 */
@media (max-width:699px){
 .area-today{gap:10px}.area-cards{grid-template-columns:1fr;gap:10px}
 .area-card{grid-template-columns:auto 1fr auto;grid-template-rows:auto}.area-card>span{grid-column:auto}
 .area-tile b{font-size:16px}.area-seg button{font-size:14px;padding:0 10px}
}
/* 태블릿 레일: 내용 폭이 줄어든 만큼 스크랩 카드를 한 줄 배치로 */
body.area-mode-rail #view .note{grid-template-columns:minmax(0,1fr)!important}
body.area-mode-rail #view .note-actions{flex-wrap:wrap;justify-content:flex-start}
.area-side-home,.area-side-a{width:100%}
''',
 'records.js': r'''/* areas-20261218: 새 기록 저장소 (메모·일기·아이디어·할 일·프로젝트·목표)
   - 스크랩 저장소(personal-scrap-hub-v1)와 완전히 분리된 별도 저장소
   - 게스트 게시(스크랩만)에는 포함되지 않음 */
(()=>{
 if(window.SCRAP_GUEST_MODE)return;
 const NAME='personal-archive-records-v1',STORE='records',TYPES=['memo','diary','idea','task','project','goal'];
 let dbp=null;
 const open=()=>dbp||(dbp=new Promise((ok,no)=>{const r=indexedDB.open(NAME,1);
  r.onupgradeneeded=()=>{const d=r.result;if(!d.objectStoreNames.contains(STORE)){const s=d.createObjectStore(STORE,{keyPath:'id'});s.createIndex('type','type');s.createIndex('date','date')}};
  r.onsuccess=()=>ok(r.result);r.onerror=()=>{dbp=null;no(r.error)}}));
 const tx=async(mode,fn)=>{const d=await open();return new Promise((ok,no)=>{const t=d.transaction(STORE,mode),q=fn(t.objectStore(STORE));t.oncomplete=()=>ok(q?.result);t.onerror=()=>no(t.error)})};
 const valid=r=>r&&typeof r.id==='string'&&r.id&&TYPES.includes(r.type);
 window.archiveRecords={
  types:TYPES,
  all:async type=>{const list=await tx('readonly',s=>s.getAll());return (list||[]).filter(r=>!r.deletedAt&&(!type||r.type===type))},
  allRaw:async()=>(await tx('readonly',s=>s.getAll()))||[],
  put:async rec=>{if(!valid(rec))throw Error('기록 형식이 올바르지 않습니다.');const now=new Date().toISOString();const r={...rec,createdAt:rec.createdAt||now,updatedAt:now};await tx('readwrite',s=>s.put(r));return r},
  remove:async id=>tx('readwrite',s=>s.delete(id)),
  count:async type=>(await window.archiveRecords.all(type)).length,
  importMany:async list=>{const ok=(list||[]).filter(valid);if(ok.length)await tx('readwrite',s=>{let q;ok.forEach(r=>q=s.put(r));return q});return ok.length}
 };
})();
''',
}
for name, body in FILES.items():
    p = pathlib.Path(name)
    if not p.exists() or p.read_text(encoding='utf-8') != body:
        p.write_text(body, encoding='utf-8'); changed.append(name)

s0 = s
# ① 새 파일 연결 (</body> 바로 앞)
TAGS = (f'<!-- {MARK} --><link rel="stylesheet" href="./areas.css?v={MARK}">'
        f'<script src="./records.js?v={MARK}"></script><script src="./areas.js?v={MARK}"></script>')
if TAGS not in s:
    assert s.count('</body>') == 1, 'index.html에서 </body> 위치를 찾지 못했습니다. 중단합니다.'
    s = s.replace('</body>', TAGS + '\n</body>')

# ② 백업 내보내기: 새 기록 포함 (형식 version 1 유지 → 예전 화면에서도 스크랩 부분은 불러올 수 있음)
OLD_EXP = "const payload={version:1,exportedAt:today(),folders:savedFolders,posts:savedPosts};"
NEW_EXP = ("const savedRecords=await (window.archiveRecords?.allRaw?.()??Promise.resolve([])).catch(()=>[]);"
           "const payload={version:1,exportedAt:today(),folders:savedFolders,posts:savedPosts,records:savedRecords}; /* areas-20261218 */")
if NEW_EXP not in s:
    assert s.count(OLD_EXP) == 1, '백업 내보내기 위치를 찾지 못했습니다. 중단합니다.'
    s = s.replace(OLD_EXP, NEW_EXP)

# ③ 백업 불러오기: 파일에 새 기록이 있으면 함께 복원
OLD_IMP1 = "if(!confirm(`폴더 ${data.folders.length}개와 스크랩 ${data.posts.length}개를 가져오시겠습니까? 같은 ID는 덮어씁니다.`))return;"
NEW_IMP1 = ("const recs=Array.isArray(data.records)?data.records:[]; /* areas-20261218 */"
            "if(!confirm(`폴더 ${data.folders.length}개와 스크랩 ${data.posts.length}개${recs.length?`, 기록 ${recs.length}개`:''}를 가져오시겠습니까? 같은 ID는 덮어씁니다.`))return;")
OLD_IMP2 = "await put('posts',p)}await refresh();alert('가져오기가 완료되었습니다.')}"
NEW_IMP2 = "await put('posts',p)}if(recs.length&&window.archiveRecords)await window.archiveRecords.importMany(recs);await refresh();alert('가져오기가 완료되었습니다.')}"
if NEW_IMP1 not in s:
    assert s.count(OLD_IMP1) == 1, '백업 불러오기 위치를 찾지 못했습니다. 중단합니다.'
    s = s.replace(OLD_IMP1, NEW_IMP1)
if NEW_IMP2 not in s:
    assert s.count(OLD_IMP2) == 1, '백업 불러오기(복원) 위치를 찾지 못했습니다. 중단합니다.'
    s = s.replace(OLD_IMP2, NEW_IMP2)

if s != s0:
    shutil.copy(idx, f'index.html.before-areas-{stamp}.bak')
    idx.write_text(s, encoding='utf-8'); changed.append('index.html')

assert hashlib.md5(guest.read_bytes()).hexdigest() == g_md5, '게스트 화면 파일이 바뀌었습니다. 중단합니다.'
print('변경된 파일:', ', '.join(changed) if changed else '없음 (이미 적용됨)')
print('게스트 화면(guest-app.html): 변경 없음')
