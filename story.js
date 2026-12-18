/* story-20261218: Story 영역 1단계 — Words(단어 저장소)
   - 「HIDE / WRITING DICTIONARY」 안내서 기준: 8메뉴 · 40분류(31 장르는 공통 필터), 한 단어 = 여러 분류
   - 등록: 1차(표제어·뜻·분류·예문·출처) · 2차(표현 비교) · 3차(다시 찾기 태그) · 관리 정보
     PC는 전체 항목 한 화면, 휴대폰·태블릿은 1차만 기본(펼친 묶음 기억)
   - 검색: 다른 조건끼리는 모두 충족(AND), 같은 조건 안에서는 하나라도(OR)
   - 기본 분류는 코드에 들어 있고, 이름 변경·숨김·추가한 분류만 기록(wcat)으로 저장 */
(()=>{
 if(window.SCRAP_GUEST_MODE)return;
 const R=()=>window.archiveRecords;
 const esc=s=>String(s??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
 const uid=()=>crypto.randomUUID?.()||Date.now()+'-'+Math.random().toString(36).slice(2);
 const SUP='⁰¹²³⁴⁵⁶⁷⁸⁹';const sup=n=>n?String(n).split('').map(d=>SUP[d]||d).join(''):'';
 const list=s=>String(s||'').split(/[,，、\n]/).map(x=>x.trim()).filter(Boolean);
 /* ── 안내서 분류 ── */
 const CATS={'01':['감정·정서','기쁨, 안도, 그리움, 수치심, 분노, 질투, 상실, 애증'],'02':['심리·내면','욕망, 결핍, 충동, 망설임, 자기합리화, 기억, 결심'],'03':['성격·기질','신중함, 대담함, 완벽주의, 집요함, 관대함, 모순'],'04':['외모·신체','얼굴형, 눈매, 피부, 골격, 체형, 자세, 흉터, 노화'],
  '05':['표정·시선','눈맞춤, 응시, 곁눈질, 회피, 입매, 안색, 미소'],'06':['행동·동작','이동, 자세, 접촉, 조작, 반복, 멈춤, 무의식적 반응'],'07':['언어·화법','음색, 억양, 말버릇, 높임말, 반문, 회유, 침묵'],'08':['인간관계','가족, 동료, 경쟁, 계약, 의존, 신뢰, 배신, 화해'],
  '09':['감각·지각','시각, 청각, 후각, 미각, 촉각, 온도, 압력, 균형'],'10':['분위기·이미지','몽환, 청량, 평온, 장엄, 애상, 음산함, 긴박감'],'11':['색채·빛','색상, 명도, 채도, 투명도, 광원, 반사, 굴절, 그림자'],'12':['소리·음향','자연음, 발소리, 마찰음, 파열음, 울림, 잔향, 정적'],
  '13':['자연·환경','대기, 구름, 강수, 바람, 지형, 수계, 동식물, 재해'],'14':['시간·계절','동틀 녘, 한낮, 황혼, 심야, 계절, 경과, 반복, 정지'],'15':['공간·장소','도시, 골목, 광장, 주거지, 역, 지하, 폐허, 경계'],'16':['건축·구조','외벽, 기둥, 지붕, 창, 문턱, 복도, 계단, 안뜰'],
  '17':['사물·소재','유리, 목재, 금속, 종이, 직물, 무게, 마모, 부식'],'18':['의복·장신구','일상복, 예복, 제복, 장갑, 신발, 장신구, 옷감, 착용감'],'19':['생활·문화','식사, 직업, 여가, 교육, 교통, 예절, 축제, 장례'],'20':['사회·조직','정치, 계급, 법률, 화폐, 군대, 길드, 조직, 금기'],
  '21':['사건·상황','발견, 약속, 분실, 실종, 추적, 폭로, 재회, 귀환'],'22':['갈등·긴장','내적 갈등, 이해 충돌, 딜레마, 대치, 압박, 해소'],'23':['전투·생존','위험 감지, 방어, 회피, 추격, 조난, 탈진, 구조'],'24':['생명·죽음','탄생, 성장, 노화, 질병, 회복, 사별, 애도, 재생'],
  '25':['가치·철학','자유, 정의, 책임, 희생, 용서, 진실, 윤리, 선택'],'26':['추상적 개념','존재, 경계, 순환, 인과, 가능성, 단절, 균형, 역설'],'27':['상징·모티프','천체, 식물, 동물, 거울, 열쇠, 유리, 매듭, 나선'],'28':['판타지·초자연','마법, 정령, 종족, 유물, 저주, 계약, 차원, 영혼'],
  '29':['과학·미래','우주, 행성, 에너지, 인공지능, 로봇, 가상현실, 데이터'],'30':['신화·종교','창세, 신격, 신전, 의식, 제물, 예언, 금기, 사후세계'],'32':['문체·수사법','간결체, 만연체, 직유, 은유, 반복, 대조, 도치, 시점'],
  '33':['의성어·의태어','발소리, 마찰, 충돌, 낙하, 흔들림, 반짝임, 반복'],'34':['순우리말·고어','고유어, 옛말, 방언, 시대어, 비교용 한자어, 관용구'],'35':['유의어·반의어','비슷한 뜻, 반대 뜻, 강도 차이, 말투, 결합 표현'],'36':['서사·플롯','발단, 전환점, 복선, 회수, 반전, 절정, 결말, 여운'],
  '37':['명칭·작명','인명, 별칭, 지명, 국가명, 단체명, 유물명, 작품명'],'38':['창작 조어','합성어, 변형어, 가상 언어, 고유명사, 설정어'],'39':['문장·표현 수집','첫 문장, 대사, 독백, 풍경, 전환, 비유, 마지막 문장'],'40':['영감·키워드','연상, 조합, 가정, 역발상, 질문, 이미지, 인물, 사건']};
 const MENUS=[['wm-1','인물','👤',['01','02','03','04','05','06','07','08']],['wm-2','묘사','🎨',['09','10','11','12']],['wm-3','배경','🏞️',['13','14','15','16','17','18','19','20']],['wm-4','사건','⚡',['21','22','23','24','36']],
  ['wm-5','세계관','🌌',['25','26','27','28','29','30']],['wm-6','어휘','📚',['34','35']],['wm-7','표현','✒️',['32','33','39']],['wm-8','창작','💡',['37','38','40']]];
 const BUILTIN=[];MENUS.forEach(([id,name,icon,nos],mi)=>{BUILTIN.push({id,name,icon,parentId:'',order:mi,hint:nos.map(n=>CATS[n][0]).join(' · '),builtin:true});
  nos.forEach((n,i)=>BUILTIN.push({id:'wc-'+n,name:CATS[n][0],no:n,parentId:id,order:i,hint:CATS[n][1],builtin:true}))});
 /* 태그 묶음 */
 const POS=['명사','동사','형용사','부사','의성어·의태어','관용구','기타'];
 const G={genre:['장르',['일상','로맨스','판타지','사극','추리','공포','SF','모험']],mood:['분위기',['몽환적','청량','평온','장엄','애상','음산함','긴박감']],feel:['어감',['맑음','묵직함','부드러움','날카로움','따뜻함','서늘함']],
  dir:['감정 방향',['긍정','부정','양가','중립']],style:['문체',['간결체','만연체','서정','긴박','구어체','문어체']]};
 const SRC=[['own','직접 작성'],['book','책'],['web','웹'],['dict','사전']];
 const SRC_PH={own:'메모 (선택)',book:'저자 · 제목 · 쪽수',web:'문서명 · 주소 · 확인일',dict:'사전 이름 · 확인일'};
 /* ── 데이터 ── */
 let cache={words:[],cats:[],recs:[]};
 async function load(){const all=await R().all();const ov=all.filter(r=>r.type==='wcat');const map=new Map(BUILTIN.map(c=>[c.id,{...c}]));
  ov.forEach(o=>{map.set(o.id,{...(map.get(o.id)||{}),...o})});
  cache={words:all.filter(r=>r.type==='word'),cats:[...map.values()].filter(c=>!c.hidden).sort((a,b)=>(a.order??99)-(b.order??99)||String(a.name).localeCompare(String(b.name))),recs:all.filter(r=>['memo','idea','diary'].includes(r.type))};return cache}
 const cat=id=>cache.cats.find(c=>c.id===id);
 const menus=()=>cache.cats.filter(c=>!c.parentId);
 const kids=id=>cache.cats.filter(c=>c.parentId===id);
 const inCat=(w,c)=>{const ids=w.cats||[];if(ids.includes(c.id))return true;return !c.parentId&&ids.some(x=>cat(x)?.parentId===c.id)};
 const catLabel=c=>c?(c.no?c.no+' ':'')+c.name:'';
 const usage=w=>{const t=String(w.term||'').trim();if(!t)return 0;let n=0;for(const r of cache.recs){const s=String(r.text||'');let i=s.indexOf(t);while(i>-1){n++;i=s.indexOf(t,i+t.length)}}return n};
 function toast(t){let el=document.getElementById('planToast');if(!el){el=document.createElement('div');el.id='planToast';el.className='plan-toast';el.setAttribute('aria-live','polite');document.body.append(el)}
  el.textContent=t;el.classList.add('show');clearTimeout(el._t);el._t=setTimeout(()=>el.classList.remove('show'),2600)}
 const refresh=()=>window.archiveRefresh?.();
 /* ── 검색 · 조건 ── */
 const ui={q:'',f:{genre:new Set(),mood:new Set(),feel:new Set(),dir:new Set(),style:new Set(),pos:new Set(),lvl:new Set(),fav:new Set()},open:false};
 const FG=[['genre','장르 (공통)'],['mood','분위기'],['feel','어감'],['dir','감정 방향'],['lvl','감정 강도'],['pos','품사'],['style','문체'],['fav','표시']];
 const fCount=()=>Object.values(ui.f).reduce((a,s)=>a+s.size,0);
 const fval=(w,g)=>g==='pos'?[w.pos]:g==='lvl'?[String(w.intensity||'')]:g==='fav'?[w.fav?'즐겨찾기':'',w.importance===3?'중요':'']:(w[g]||[]);
 function match(w,q){if(q){const hay=[w.term,w.meaning,w.example,w.cexample,w.sub,w.alias,(w.syn||[]).join(' '),(w.ant||[]).join(' '),(w.rel||[]).join(' '),(w.assoc||[]).join(' '),(w.situ||[]).join(' ')].join(' ').toLowerCase();if(!q.toLowerCase().split(/\s+/).every(t=>hay.includes(t)))return false}
  for(const [g,s] of Object.entries(ui.f)){if(!s.size)continue;const v=fval(w,g);if(![...s].some(x=>v.includes(x)))return false}return true}
 const sortW=l=>l.sort((a,b)=>String(a.term).localeCompare(String(b.term),'ko')||(a.sense||0)-(b.sense||0));
 function filterPanel(){const opts=g=>g==='pos'?POS:g==='lvl'?['1','2','3','4','5']:g==='fav'?['즐겨찾기','중요']:[...new Set([...(G[g]?.[1]||[]),...cache.words.flatMap(w=>w[g]||[])])];
  return `<details class="wfilters panel" ${ui.open?'open':''}><summary>조건으로 찾기 ${fCount()?`<b>${fCount()}</b>`:''}<span class="wf-rule">다른 조건은 모두 충족 · 같은 조건은 하나라도</span></summary>
   ${FG.map(([g,n])=>`<div class="wf-g"><span>${n}</span><div class="plan-chips">${opts(g).map(o=>`<button type="button" data-wf="${g}" data-v="${esc(o)}" class="${ui.f[g].has(o)?'on':''}">${g==='lvl'?'강도 '+o:esc(o)}</button>`).join('')}</div></div>`).join('')}
   ${fCount()?'<button type="button" class="btn" data-wf-clear>조건 지우기</button>':''}</details>`}
 const lvlDots=n=>n?`<span class="wlvl" aria-label="감정 강도 ${n}">${'●'.repeat(n)}${'○'.repeat(5-n)}</span>`:'';
 const wordRow=w=>`<button type="button" class="area-row wrow" data-word-open="${esc(w.id)}"><span class="area-row-t">${w.fav?'★ ':''}<b>${esc(w.term)}${sup(w.sense)}</b>${w.pos?` <em>${esc(w.pos)}</em>`:''} ${lvlDots(w.intensity)}</span><span class="area-row-m">${esc(w.meaning||'뜻 미입력')}</span><span class="wrow-c">${(w.cats||[]).map(id=>cat(id)).filter(Boolean).slice(0,3).map(c=>esc(c.name)).join(' · ')}</span></button>`;
 const catCard=c=>{const n=cache.words.filter(w=>inCat(w,c)).length;return `<button type="button" class="panel wfolder" data-wcat-open="${esc(c.id)}"><span class="wfolder-i">${c.icon?esc(c.icon):c.no?`<em>${esc(c.no)}</em>`:'📁'}</span><strong>${esc(c.name)}</strong><small>${c.parentId?'':`분류 ${kids(c.id).length}개 · `}단어 ${n}개</small>${c.hint?`<span class="wfolder-h">${esc(c.hint)}</span>`:''}</button>`};
 /* ── Words 첫 화면 ── */
 async function viewWords(v){await load();const q=ui.q.trim();
  v.insertAdjacentHTML('beforeend',`<div class="memo-tools"><input id="wordQ" type="search" placeholder="단어 · 뜻 · 예문 · 유의어 검색" value="${esc(ui.q)}" autocomplete="off"><button type="button" class="btn primary" data-word-new="">＋ 단어</button></div>${filterPanel()}<div id="wordBody"></div>`);
  const body=v.querySelector('#wordBody');
  const draw=()=>{const q=ui.q.trim();if(q||fCount()){const l=sortW(cache.words.filter(w=>match(w,q)));body.innerHTML=`<h4 class="memo-h">찾은 단어 <span>${l.length}</span></h4>${l.length?`<div class="area-list panel">${l.slice(0,200).map(wordRow).join('')}</div>`:'<p class="pday-none">조건에 맞는 단어가 없습니다. 조건을 하나씩 풀어 보세요.</p>'}`;return}
   const recent=[...cache.words].sort((a,b)=>String(b.createdAt).localeCompare(String(a.createdAt))).slice(0,6),fav=cache.words.filter(w=>w.fav).slice(0,8);
   body.innerHTML=`<h4 class="memo-h">분류 <span>${menus().length}</span></h4><div class="wfolders">${menus().map(catCard).join('')}</div>
    ${fav.length?`<h4 class="memo-h">즐겨찾기 <span>${fav.length}</span></h4><div class="area-list panel">${fav.map(wordRow).join('')}</div>`:''}
    <h4 class="memo-h">최근 등록 <span>${cache.words.length}</span></h4>${recent.length?`<div class="area-list panel">${recent.map(wordRow).join('')}</div>`:'<div class="panel area-empty"><b>아직 등록한 단어가 없습니다</b><p>＋ 단어로 표제어 · 뜻 · 분류 · 예문부터 적어 보세요. 한 단어를 여러 분류에 연결할 수 있습니다.</p></div>'}`};
  draw();const inp=v.querySelector('#wordQ');inp.addEventListener('input',()=>{ui.q=inp.value;draw()})}
 /* ── 분류 페이지 ── */
 async function viewCatPage(v,id){await load();const c=cat(id);
  if(!c){window.archiveCrumb?.([['story','Story'],['story/words','Words'],['','찾을 수 없음']]);v.innerHTML='<div class="panel area-empty"><b>분류를 찾지 못했습니다</b><button type="button" class="btn" data-area="story/words">Words로</button></div>';return}
  const parent=c.parentId?cat(c.parentId):null;
  window.archiveCrumb?.([['story','Story'],['story/words','Words'],...(parent?[['wcat:'+parent.id,parent.name]]:[]),['',c.name]]);
  const ws=sortW(cache.words.filter(w=>inCat(w,c)&&match(w,ui.q.trim())));
  v.innerHTML=`<div class="wpage-h"><div><span class="wst big">${c.parentId?`분류 ${esc(c.no||'')}`:'메뉴'}</span><h2>${c.icon?esc(c.icon)+' ':''}${esc(c.name)}</h2><h3>${esc(c.hint||'')}</h3></div><button type="button" class="btn" data-wcat-edit="${esc(c.id)}">편집</button></div>
   ${c.parentId?'':`<div class="wfolders">${kids(c.id).map(catCard).join('')}<button type="button" class="wfolder wfolder-add" data-wcat-new="${esc(c.id)}">＋ 분류 추가</button></div>`}
   <div class="memo-tools"><input id="wordQ" type="search" placeholder="이 분류에서 검색" value="${esc(ui.q)}" autocomplete="off"><button type="button" class="btn primary" data-word-new="${c.parentId?esc(c.id):''}">＋ 단어</button></div>
   <h4 class="memo-h">단어 <span>${ws.length}</span></h4>${ws.length?`<div class="area-list panel">${ws.map(wordRow).join('')}</div>`:`<p class="pday-none">${ui.q?'찾는 단어가 없습니다.':'아직 이 분류에 연결한 단어가 없습니다.'}</p>`}`;
  const inp=v.querySelector('#wordQ');inp.addEventListener('change',()=>{ui.q=inp.value;refresh()});inp.addEventListener('keydown',e=>{if(e.key==='Enter'){ui.q=inp.value;refresh()}})}
 /* ── 단어 페이지 ── */
 async function viewWordPage(v,id){await load();await window.archiveChars?.load?.().catch(()=>{});const w=cache.words.find(x=>x.id===id);
  if(!w){window.archiveCrumb?.([['story','Story'],['story/words','Words'],['','찾을 수 없음']]);v.innerHTML='<div class="panel area-empty"><b>단어를 찾지 못했습니다</b><p>삭제되었거나 다른 기기에서 아직 동기화되지 않았습니다.</p><button type="button" class="btn" data-area="story/words">Words로</button></div>';return}
  window.archiveCrumb?.([['story','Story'],['story/words','Words'],['',w.term+sup(w.sense)]]);
  const chips=(l,link)=>l&&l.length?`<div class="wtags">${l.map(t=>{const hit=link&&cache.words.find(x=>x.term===t);return hit?`<button type="button" class="memo-tag" data-word-open="${esc(hit.id)}">${esc(t)}</button>`:`<span class="memo-tag plain">${esc(t)}</span>`}).join('')}</div>`:'';
  const row=(k,val)=>val?`<div class="wdl"><dt>${k}</dt><dd>${val}</dd></div>`:'';
  const src=SRC.find(s=>s[0]===(w.srcType||'own'))?.[1]||'';const used=usage(w);
  const tags=Object.entries(G).map(([g,[n]])=>row(n,chips(w[g])) ).join('');
  v.innerHTML=`<div class="wpage-h"><div>${w.pos?`<span class="wst big">${esc(w.pos)}</span>`:''}<h2 class="wterm">${w.fav?'<span class="wfav">★</span>':''}${esc(w.term)}<sup>${sup(w.sense)}</sup>${w.origin?` <small>${esc(w.origin)}</small>`:''}</h2><h3>${esc(w.meaning||'뜻 미입력')}${w.pron?` · [${esc(w.pron)}]`:''}</h3></div><button type="button" class="btn" data-word-edit="${esc(w.id)}">편집</button></div>
   <div class="wtags wcats">${(w.cats||[]).map(cat).filter(Boolean).map(c=>`<button type="button" class="memo-tag" data-wcat-open="${esc(c.id)}">${esc(catLabel(c))}</button>`).join('')||'<span class="memo-tag-hint">연결한 분류 없음</span>'}</div>
   ${w.example?`<blockquote class="panel wquote">${esc(w.example).replace(/\n/g,'<br>')}<cite>${esc(src)}${w.srcText?' · '+esc(w.srcText):''}</cite></blockquote>`:''}
   <section class="pday-sec"><div class="pday-h"><h4>표현 비교</h4></div><dl class="panel wdlist">${row('소분류',esc(w.sub||''))+row('유의어',chips(w.syn,1))+row('반의어',chips(w.ant,1))+row('관련 단어',chips(w.rel,1))+row('뉘앙스',esc(w.nuance||''))+row('대체 표현',esc(w.alt||''))+row('사용 시 주의점',esc(w.caution||''))+row('창작 예문',esc(w.cexample||'').replace(/\n/g,'<br>'))||'<p class="pday-none">아직 적지 않았습니다.</p>'}</dl></section>
   <section class="pday-sec"><div class="pday-h"><h4>다시 찾기 태그</h4></div><dl class="panel wdlist">${row('감정 강도',w.intensity?lvlDots(w.intensity)+` ${w.intensity}`:'')+tags+row('시대',[w.eraWork?'배경 '+esc(w.eraWork):'',w.eraWord?'단어 '+esc(w.eraWord):''].filter(Boolean).join(' · '))+row('활용 상황',chips(w.situ))+row('연상 키워드',chips(w.assoc))||'<p class="pday-none">아직 적지 않았습니다.</p>'}</dl></section>
   <section class="pday-sec"><div class="pday-h"><h4>관리 정보</h4></div><dl class="panel wdlist">${row('사용 빈도',`메모·일기에서 ${used}회`)+row('쓰는 캐릭터',(window.archiveChars?.byWord?.(w.id)||[]).map(c=>`<button type="button" class="memo-tag" data-char-open="${esc(c.id)}">${esc(c.name)}</button>`).join(' '))+row('사용 작품 · 장면',esc(w.works||'').replace(/\n/g,'<br>'))+row('중요도',['','낮음','보통','높음'][w.importance||0]||'')+row('검토 상태',w.status==='done'?'확인 완료':'미검토')+row('개인 메모',esc(w.memo||'').replace(/\n/g,'<br>'))+row('등록 · 수정',`${String(w.createdAt||'').slice(0,10)} · ${String(w.updatedAt||'').slice(0,10)}`)}</dl></section>`}
 /* ── 등록 · 편집 창 ── */
 async function wordSheet(w,pre={}){await load();const isNew=!w;
  w=w?JSON.parse(JSON.stringify(w)):{id:uid(),type:'word',term:pre.term||'',sense:0,meaning:'',cats:pre.cat?[pre.cat]:[],example:'',srcType:'own',srcText:'',syn:[],ant:[],rel:[],genre:[],mood:[],feel:[],dir:[],style:[],situ:[],assoc:[],intensity:0,importance:2,fav:false,status:'todo'};
  /* PC(1024px 이상): 전체 항목 한 화면(B안) · 휴대폰·태블릿: 1차만 기본, 직전에 펼친 묶음은 기억(A안) */
  const ALL=window.__wordSheetAll??matchMedia('(min-width:1024px)').matches;
  const remembered=(()=>{try{return JSON.parse(localStorage.getItem('archive-word-sections')||'[]')}catch{return []}})();
  const openSec=new Set(ALL?['s2','s3','s4']:remembered.filter(x=>['s2','s3','s4'].includes(x)));let pickOpen=isNew&&!w.cats.length;
  const saveOpen=()=>{if(ALL)return;try{localStorage.setItem('archive-word-sections',JSON.stringify([...openSec]))}catch{}};
  const wrap=document.createElement('div');wrap.className='memo-sheet plan-sheet word-sheet '+(ALL?'mode-all':'mode-fold');wrap.setAttribute('role','dialog');wrap.setAttribute('aria-modal','true');document.body.append(wrap);document.body.classList.add('memo-open');
  const close=()=>{wrap.remove();document.body.classList.remove('memo-open')};
  const q=s=>wrap.querySelector(`[data-x="${s}"]`);
  const keep=()=>{const v=s=>q(s)?.value??'';if(!q('term'))return;w.term=v('term').trim();w.meaning=v('meaning');w.example=v('example');w.srcText=v('srcText');
   if(q('sub')){w.sub=v('sub');w.origin=v('origin');w.pron=v('pron');w.syn=list(v('syn'));w.ant=list(v('ant'));w.rel=list(v('rel'));w.nuance=v('nuance');w.alt=v('alt');w.caution=v('caution');w.cexample=v('cexample')}
   if(q('eraWork')){w.eraWork=v('eraWork');w.eraWord=v('eraWord');w.situ=list(v('situ'));w.assoc=list(v('assoc'))}
   if(q('works')){w.works=v('works');w.memo=v('memo')}};
  const ch=(x,opts,cur,multi)=>`<div class="plan-chips">${opts.map(o=>{const [k,n]=Array.isArray(o)?o:[o,o];const on=multi?(cur||[]).includes(k):String(cur??'')===String(k);return `<button type="button" data-x="${x}" data-v="${esc(k)}" class="${on?'on':''}">${esc(n)}</button>`}).join('')}</div>`;
  const tagCh=g=>{const opts=[...new Set([...G[g][1],...cache.words.flatMap(x=>x[g]||[]),...(w[g]||[])])];return `${ch('tag-'+g,opts,w[g],true)}<input class="wtag-add" data-x-add="${g}" placeholder="+ 직접 추가 (Enter)">`};
  const sec=(id,title,sub,body)=>`<details class="wsec" data-sec="${id}" ${openSec.has(id)?'open':''}><summary><b>${title}</b><span>${sub}</span></summary><div class="wsec-b">${body}</div></details>`;
  const dupes=()=>cache.words.filter(x=>x.id!==w.id&&x.term&&x.term===w.term.trim());
  const dupeHtml=()=>{const d=w.term?dupes():[];return d.length?`<div class="wdupe"><b>같은 표제어가 이미 있습니다</b>${d.map(x=>`<button type="button" class="memo-tag" data-word-open="${esc(x.id)}" data-x="gotodupe">${esc(x.term)}${sup(x.sense||1)} · ${esc((x.meaning||'뜻 미입력').slice(0,24))}</button>`).join('')}<span>뜻이 다르면 그대로 저장하세요. 번호(${esc(w.term)}${sup((Math.max(0,...d.map(x=>x.sense||1)))+1)})가 붙어 따로 저장됩니다.</span></div>`:''};
  const draw=()=>{const sel=w.cats.map(cat).filter(Boolean),hints=[...new Set(sel.flatMap(c=>list(c.hint||'')))].slice(0,16);
   wrap.innerHTML=`<div class="memo-panel plan-panel">
   <div class="memo-top"><button type="button" class="memo-x" data-x="close" aria-label="닫기">✕</button><span class="memo-kind">단어</span><span class="memo-state"></span>${isNew?'':'<button type="button" class="memo-ic danger" data-x="del" aria-label="삭제">🗑</button>'}</div>
   <div class="wsec-1"><div class="wsec-h"><b>1차 · 수집할 때</b><span>표제어 · 뜻 · 분류 · 예문 · 출처</span></div>
    <input class="memo-title" data-x="term" placeholder="표제어 (기본형)" maxlength="60" value="${esc(w.term)}" autocomplete="off">
    <input class="wline" data-x="meaning" placeholder="뜻 요약 · 이 문맥에서의 뜻" maxlength="200" value="${esc(w.meaning)}">
    <div class="wdupe-slot">${dupeHtml()}</div>
    <div class="plan-field"><label>분류 <small>(여러 개 선택 가능)</small></label><div class="plan-links">${sel.map(c=>`<span class="memo-tag">${esc(catLabel(c))}<button type="button" data-x="uncat" data-v="${esc(c.id)}" aria-label="분류 해제">×</button></span>`).join('')||'<span class="memo-tag-hint">아래에서 분류를 골라 주세요.</span>'}<button type="button" class="wpick-btn" data-x="pick">${pickOpen?'접기 ▲':'분류 고르기 ▼'}</button></div>
     ${pickOpen?`<div class="wpick">${menus().map(m=>`<div class="wpick-m"><span>${esc(m.icon||'')} ${esc(m.name)}</span>${ch('cat',kids(m.id).map(c=>[c.id,catLabel(c)]),w.cats,true)}</div>`).join('')}</div>`:''}</div>
    <div class="plan-field"><label>예문</label><textarea class="wta" data-x="example" rows="2" placeholder="예문 (원문 인용은 따옴표로)">${esc(w.example)}</textarea>
     <div class="wsrc">${ch('src',SRC,w.srcType||'own')}<input class="wline" data-x="srcText" placeholder="${esc(SRC_PH[w.srcType||'own'])}" value="${esc(w.srcText||'')}"></div></div></div>
   ${sec('s2','2차 · 표현을 비교할 때','소분류 · 품사 · 유의어 · 뉘앙스',`
    <div class="plan-field"><label>소분류</label><input class="wline" data-x="sub" value="${esc(w.sub||'')}" placeholder="예: 그리움">${hints.length?`<div class="plan-chips wsugg">${hints.map(h=>`<button type="button" data-x="subpick" data-v="${esc(h)}">${esc(h)}</button>`).join('')}</div>`:''}</div>
    <div class="plan-field"><label>품사 <small>(확인한 값만)</small></label>${ch('pos',POS,w.pos)}</div>
    <div class="wgrid2"><div class="plan-field"><label>한자 · 원어</label><input class="wline" data-x="origin" value="${esc(w.origin||'')}"></div><div class="plan-field"><label>발음</label><input class="wline" data-x="pron" value="${esc(w.pron||'')}"></div></div>
    <div class="plan-field"><label>유의어 <small>(쉼표로 구분)</small></label><input class="wline" data-x="syn" value="${esc((w.syn||[]).join(', '))}"></div>
    <div class="plan-field"><label>반의어</label><div class="wrowin"><input class="wline" data-x="ant" value="${esc((w.ant||[]).join(', '))}"><button type="button" class="btn" data-x="antnone">해당 없음</button></div></div>
    <div class="plan-field"><label>관련 단어 <small>(함께 떠오르는 말)</small></label><input class="wline" data-x="rel" value="${esc((w.rel||[]).join(', '))}" placeholder="예: 유리, 파편"></div>
    <div class="plan-field"><label>뉘앙스</label><textarea class="wta" data-x="nuance" rows="2" placeholder="바꾸면 달라지는 점">${esc(w.nuance||'')}</textarea></div>
    <div class="wgrid2"><div class="plan-field"><label>대체 표현</label><input class="wline" data-x="alt" value="${esc(w.alt||'')}"></div><div class="plan-field"><label>사용 시 주의점</label><input class="wline" data-x="caution" value="${esc(w.caution||'')}"></div></div>
    <div class="plan-field"><label>창작 예문</label><textarea class="wta" data-x="cexample" rows="2">${esc(w.cexample||'')}</textarea></div>`)}
   ${sec('s3','3차 · 다시 찾을 때','감정 강도 · 분위기 · 장르 · 연상',`
    <div class="plan-field"><label>감정 강도 <small>1 본인만 아는 동요 · 3 행동의 변화 · 5 일상을 멈춤</small></label>${ch('lvl',[[0,'없음'],[1,'1'],[2,'2'],[3,'3'],[4,'4'],[5,'5']],w.intensity||0)}</div>
    <div class="plan-field"><label>감정 방향</label>${ch('dir1',G.dir[1],(w.dir||[])[0]||'')}</div>
    ${['feel','mood','genre','style'].map(g=>`<div class="plan-field"><label>${G[g][0]}</label>${tagCh(g)}</div>`).join('')}
    <div class="wgrid2"><div class="plan-field"><label>시대 · 작품 배경</label><input class="wline" data-x="eraWork" value="${esc(w.eraWork||'')}"></div><div class="plan-field"><label>시대 · 단어가 쓰인 때</label><input class="wline" data-x="eraWord" value="${esc(w.eraWord||'')}"></div></div>
    <div class="plan-field"><label>활용 상황 <small>(쉼표로 구분)</small></label><input class="wline" data-x="situ" value="${esc((w.situ||[]).join(', '))}" placeholder="예: 기다림, 이별"></div>
    <div class="plan-field"><label>연상 키워드</label><input class="wline" data-x="assoc" value="${esc((w.assoc||[]).join(', '))}"></div>`)}
   ${sec('s4','관리 정보','즐겨찾기 · 중요도 · 사용 작품 · 메모',`
    <div class="plan-chips"><button type="button" data-x="fav" class="${w.fav?'on':''}">★ 즐겨찾기</button></div>
    <div class="plan-field"><label>중요도</label>${ch('imp',[[1,'낮음'],[2,'보통'],[3,'높음']],w.importance||2)}</div>
    <div class="plan-field"><label>검토 상태</label>${ch('status',[['todo','미검토'],['done','확인 완료']],w.status||'todo')}</div>
    <div class="plan-field"><label>사용 작품 · 장면</label><textarea class="wta" data-x="works" rows="2" placeholder="작품명 · 장면 번호">${esc(w.works||'')}</textarea></div>
    <div class="plan-field"><label>개인 메모</label><textarea class="wta" data-x="memo" rows="2">${esc(w.memo||'')}</textarea></div>
    ${isNew?'':`<p class="memo-tag-hint">사용 빈도: 메모·일기에서 ${usage(w)}회 · 등록 ${String(w.createdAt||'').slice(0,10)}</p>`}`)}
   <div class="plan-actions"><button type="button" class="btn primary" data-x="save">${isNew?'등록':'저장'}</button></div></div>`;
   wrap.querySelectorAll('details.wsec').forEach(d=>d.addEventListener('toggle',()=>{d.open?openSec.add(d.dataset.sec):openSec.delete(d.dataset.sec);saveOpen()}))};
  draw();setTimeout(()=>q('term')?.focus(),40);
  const redraw=()=>{const y=wrap.querySelector('.memo-panel')?.scrollTop||0;draw();const p=wrap.querySelector('.memo-panel');if(p)p.scrollTop=y};
  wrap.addEventListener('focusout',e=>{if(e.target.matches('[data-x="term"]')){w.term=e.target.value.trim();const slot=wrap.querySelector('.wdupe-slot');if(slot)slot.innerHTML=dupeHtml()}});
  wrap.addEventListener('keydown',e=>{if(e.key==='Escape')close();const a=e.target.closest('[data-x-add]');if(a&&e.key==='Enter'&&!e.isComposing){e.preventDefault();const g=a.dataset.xAdd,t=a.value.trim();keep();if(t&&!(w[g]||[]).includes(t))w[g]=[...(w[g]||[]),t];redraw()}});
  wrap.addEventListener('click',async e=>{const b=e.target.closest('[data-x]');if(!b)return;const k=b.dataset.x,v=b.dataset.v;
   if(k==='close')return close();if(k==='gotodupe'){close();return}
   keep();
   if(k==='pick'){pickOpen=!pickOpen;redraw();return}
   if(k==='cat'){w.cats=w.cats.includes(v)?w.cats.filter(x=>x!==v):[...w.cats,v];redraw();return}
   if(k==='uncat'){w.cats=w.cats.filter(x=>x!==v);redraw();return}
   if(k==='src'){w.srcType=v;redraw();return}
   if(k==='subpick'){w.sub=v;redraw();return}
   if(k==='pos'){w.pos=w.pos===v?'':v;redraw();return}
   if(k==='antnone'){w.ant=['해당 없음'];redraw();return}
   if(k==='lvl'){w.intensity=Number(v);redraw();return}
   if(k==='dir1'){w.dir=(w.dir||[])[0]===v?[]:[v];redraw();return}
   if(k.startsWith('tag-')){const g=k.slice(4);w[g]=(w[g]||[]).includes(v)?w[g].filter(x=>x!==v):[...(w[g]||[]),v];redraw();return}
   if(k==='fav'){w.fav=!w.fav;redraw();return}
   if(k==='imp'){w.importance=Number(v);redraw();return}
   if(k==='status'){w.status=v;redraw();return}
   if(k==='del'){if(!confirm(`'${w.term}' 단어를 삭제할까요?`))return;w.deletedAt=new Date().toISOString();await R().put(w);close();toast('단어를 삭제했습니다.');if(window.archiveArea?.area==='word')window.archiveShow?.('story','words');else refresh();return}
   if(k==='save'){if(!w.term){q('term').focus();toast('표제어를 적어 주세요.');return}
    const d=dupes();if(d.length&&!w.sense){for(const x of d)if(!x.sense){x.sense=1;await R().put(x)}w.sense=Math.max(...d.map(x=>x.sense||1))+1}
    w.title=w.term+sup(w.sense);w.text=[w.meaning,w.example,w.cexample].filter(Boolean).join(' ');await R().put(w);close();toast(isNew?`'${w.term}' 등록했습니다.`:'저장했습니다.');
    if(isNew&&!pre.stay)openPage('word',w.id);else refresh()}});
 }
 /* ── 분류 편집 ── */
 async function catSheet(c,parentId){await load();const isNew=!c;const base=c?{...c}:{id:'wc-'+uid(),name:'',icon:'',hint:'',parentId:parentId||'',order:99};
  const wrap=document.createElement('div');wrap.className='memo-sheet plan-sheet';wrap.setAttribute('role','dialog');document.body.append(wrap);document.body.classList.add('memo-open');
  const close=()=>{wrap.remove();document.body.classList.remove('memo-open')};
  wrap.innerHTML=`<div class="memo-panel plan-panel"><div class="memo-top"><button type="button" class="memo-x" data-c="close" aria-label="닫기">✕</button><span class="memo-kind">${base.parentId?'분류':'메뉴'}</span><span class="memo-state"></span>${isNew?'':'<button type="button" class="memo-ic danger" data-c="hide" aria-label="숨기기">🗑</button>'}</div>
   <input class="memo-title" data-c-in="name" value="${esc(base.name)}" placeholder="분류 이름" maxlength="40">
   <div class="wgrid2"><div class="plan-field"><label>아이콘 (이모지, 선택)</label><input class="wline" data-c-in="icon" value="${esc(base.icon||'')}" maxlength="4"></div>${base.parentId?`<div class="plan-field"><label>번호 (선택)</label><input class="wline" data-c-in="no" value="${esc(base.no||'')}" maxlength="4"></div>`:''}</div>
   <div class="plan-field"><label>대표어 · 설명</label><textarea class="wta" data-c-in="hint" rows="2" placeholder="쉼표로 구분하면 소분류 추천에 쓰입니다">${esc(base.hint||'')}</textarea></div>
   ${base.builtin?'<p class="memo-tag-hint">안내서 기본 분류입니다. 이름을 바꾸거나 숨겨도 연결된 단어는 지워지지 않습니다.</p>':''}
   <div class="plan-actions"><button type="button" class="btn primary" data-c="save">${isNew?'추가':'저장'}</button></div></div>`;
  setTimeout(()=>wrap.querySelector('[data-c-in="name"]')?.focus(),40);
  wrap.addEventListener('click',async e=>{const b=e.target.closest('[data-c]');if(!b)return;const k=b.dataset.c;if(k==='close')return close();
   const g=n=>wrap.querySelector(`[data-c-in="${n}"]`)?.value??'';
   const rec={id:base.id,type:'wcat',name:g('name').trim(),icon:g('icon').trim(),hint:g('hint').trim(),parentId:base.parentId,order:base.order};if(base.parentId)rec.no=g('no').trim();
   if(k==='hide'){const n=cache.words.filter(w=>inCat(w,base)).length;if(!confirm(`'${base.name}'을(를) 숨길까요? 연결된 단어 ${n}개는 지워지지 않습니다.`))return;
    if(!base.parentId&&kids(base.id).length){toast('안의 분류를 먼저 옮기거나 숨겨 주세요.');return}await R().put({...rec,name:base.name,hidden:true});close();toast('숨겼습니다.');window.archiveShow?.('story','words');return}
   if(k==='save'){if(!rec.name){toast('이름을 적어 주세요.');return}await R().put(rec);close();toast(isNew?'분류를 추가했습니다.':'저장했습니다.');refresh()}});
 }
 /* ── 클릭 ── */
 function openPage(area,id){const st=window.archiveArea;if(!st)return;st.item=id;if(area==='wcat')ui.q='';window.archiveShow?.(area)}
 document.addEventListener('click',e=>{const t=e.target;let b;const stop=()=>{e.preventDefault();e.stopImmediatePropagation()};
  if((b=t.closest('#crumb [data-area^="wcat:"]'))){stop();openPage('wcat',b.dataset.area.slice(5));return}
  if((b=t.closest('.word-sheet [data-word-open]'))){return}
  if((b=t.closest('[data-word-open]'))){stop();openPage('word',b.dataset.wordOpen);return}
  if((b=t.closest('[data-wcat-open]'))){stop();openPage('wcat',b.dataset.wcatOpen);return}
  if((b=t.closest('[data-word-new]'))){stop();wordSheet(null,{cat:b.dataset.wordNew||''});return}
  if((b=t.closest('[data-word-edit]'))){stop();load().then(()=>{const w=cache.words.find(x=>x.id===b.dataset.wordEdit);if(w)wordSheet(w)});return}
  if((b=t.closest('[data-wcat-edit]'))){stop();load().then(()=>{const c=cat(b.dataset.wcatEdit);if(c)catSheet(c)});return}
  if((b=t.closest('[data-wcat-new]'))){stop();catSheet(null,b.dataset.wcatNew);return}
  if((b=t.closest('[data-wf]'))){stop();const s=ui.f[b.dataset.wf];s.has(b.dataset.v)?s.delete(b.dataset.v):s.add(b.dataset.v);ui.open=true;refresh();return}
  if((b=t.closest('[data-wf-clear]'))){stop();Object.values(ui.f).forEach(s=>s.clear());refresh();return}
 },true);
 document.addEventListener('toggle',e=>{if(e.target.matches?.('details.wfilters'))ui.open=e.target.open},true);
 /* 단어 편집 창 안의 '같은 표제어' 버튼: 창을 닫고 그 단어로 이동 */
 document.addEventListener('click',e=>{const b=e.target.closest('.word-sheet [data-word-open]');if(!b)return;e.preventDefault();e.stopImmediatePropagation();const id=b.dataset.wordOpen;b.closest('.word-sheet')?.remove();document.body.classList.remove('memo-open');openPage('word',id)},true);
 window.archiveViews=Object.assign(window.archiveViews||{},{words:viewWords});
 window.archiveStory={load,wordSheet,catSheet,viewCatPage,viewWordPage,ui,MENUS,CATS};
})();
