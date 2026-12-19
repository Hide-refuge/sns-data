# 웹사이트 개선 · Story 4단계 People (실존 인물 참고 카드) (people-20261219)
# 1) Story에 People 탭 추가 (Words · Characters · Relations · People)
# 2) 분야 6개(역사 · 예술·연예 · 스포츠 · 과학·기술 · 기업·경제 · 기타) + 분야마다 하위 분류를 직접 만들고 이름 바꾸기 · 삭제
# 3) 문서 링크 저장(나무위키 · 위키백과) · 나무위키 문서 내용 붙여넣기 → 기본 정보 · 개요 · 연표 자동 정리 (넣을 항목 고르기)
# 4) 위키백과 요약 자동 가져오기 (위키백과 공개 API · 키 필요 없음)
# 5) 내가 추가할 내용(성격 · 말투 · 일화 · 참고 포인트 · 기타) · 참고한 캐릭터 연결 → 캐릭터 페이지에 '참고 인물'로 표시
# 6) 홈 전체 검색에 인물 포함 · 휴대폰 Story 탭 줄 한 줄 정리 · 키가 낮은 PC 화면 사이드바 간격 조정
# ※ 새 파일: people.js · people.css / 바뀌는 파일: areas.js · records.js · index.html
# ※ 게스트 화면(guest-app.html) 수정 없음 · 기존 기록 형식 변경 없음 (인물 · 하위 분류 기록 종류만 추가)
# 사용: 사이트 폴더에서 python3 people.py  (여러 번 실행해도 결과 같음)
# 되돌리기: 만들어진 .bak 파일로 index.html 복원, areas.js · records.js는 이전 버전으로, people.js · people.css 삭제
import pathlib, shutil, sys, datetime, hashlib

MARK = 'people-20261219'
idx, guest = pathlib.Path('index.html'), pathlib.Path('guest-app.html')
for f in (idx, guest, pathlib.Path('areas.js'), pathlib.Path('records.js'), pathlib.Path('chars.js'), pathlib.Path('story.js')):
    if not f.exists(): sys.exit(f'{f}을(를) 찾지 못했습니다. 사이트 폴더(sns-data)에서 실행해 주세요. 중단합니다.')
s = idx.read_text(encoding='utf-8')
g_md5 = hashlib.md5(guest.read_bytes()).hexdigest()
stamp = datetime.datetime.now().strftime('%Y%m%d-%H%M%S')
changed = []
if 'story.js?v=worddel-20261219' not in s:
    sys.exit('index.html에 단어 삭제(worddel) 적용 내용이 없습니다. main 최신 내용에서 브랜치를 만들었는지 확인해 주세요. 중단합니다.')

FILES = {
 'people.js': r'''/* people-20261219: Story 영역 4단계 — People(실존 인물 참고 카드)
   - 분야 6개(역사 · 예술·연예 · 스포츠 · 과학·기술 · 기업·경제 · 기타) + 분야마다 하위 분류를 직접 만들기
   - 문서 링크 저장(나무위키 · 위키백과) · 나무위키 문서 내용 붙여넣기 → 기본 정보 · 개요 · 연표 자동 정리
   - 위키백과 요약 자동 가져오기(위키백과 공개 API, 링크 또는 이름으로)
   - 내가 추가할 내용(성격 · 말투 · 일화 · 참고 포인트 · 기타) · 참고한 캐릭터 연결(캐릭터 페이지에 '참고 인물'로 표시)
   - 사진은 넣지 않고 이름 첫 글자로 표시 */
(()=>{
 if(window.SCRAP_GUEST_MODE)return;
 const R=()=>window.archiveRecords;
 const esc=s=>String(s??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
 const uid=()=>crypto.randomUUID?.()||Date.now()+'-'+Math.random().toString(36).slice(2);
 const list=s=>String(s||'').split(/[,，、\n]/).map(x=>x.replace(/^#/,'').trim()).filter(Boolean);
 const today=()=>{const d=new Date();return `${d.getFullYear()}-${String(d.getMonth()+1).padStart(2,'0')}-${String(d.getDate()).padStart(2,'0')}`};
 const FIELDS=[['hist','역사'],['art','예술 · 연예'],['sport','스포츠'],['sci','과학 · 기술'],['biz','기업 · 경제'],['etc','기타']];
 const fieldName=k=>(FIELDS.find(f=>f[0]===k)||[,''])[1];
 const KINDS=['성격','말투','일화','참고 포인트','기타'];
 const REFN={namu:'나무위키',wiki:'위키백과',web:'링크'};
 const refKind=u=>/namu\.wiki/i.test(u)?'namu':/wikipedia\.org/i.test(u)?'wiki':'web';
 const namuUrl=n=>'https://namu.wiki/w/'+String(n||'').trim().replace(/\s/g,'%20').replace(/[?#]/g,encodeURIComponent);
 const wikiTitle=(url,name)=>{const m=/wikipedia\.org\/wiki\/([^?#]+)/i.exec(url||'');return m?decodeURIComponent(m[1]).replace(/_/g,' '):String(name||'').trim()};
 function toast(t){let el=document.getElementById('planToast');if(!el){el=document.createElement('div');el.id='planToast';el.className='plan-toast';el.setAttribute('aria-live','polite');document.body.append(el)}
  el.textContent=t;el.classList.add('show');clearTimeout(el._t);el._t=setTimeout(()=>el.classList.remove('show'),2600)}
 const refresh=()=>window.archiveRefresh?.();
 /* ── 데이터 ── */
 let cache={people:[],cats:[],chars:[]};
 async function load(){const all=await R().all();cache={people:all.filter(r=>r.type==='person'),cats:all.filter(r=>r.type==='pcat').sort((a,b)=>(a.order||0)-(b.order||0)||String(a.name).localeCompare(String(b.name),'ko')),chars:all.filter(r=>r.type==='character')};return cache}
 const subsOf=f=>cache.cats.filter(c=>c.field===f);
 const subName=id=>cache.cats.find(c=>c.id===id)?.name||'';
 const infoVal=(p,re)=>(p.info||[]).find(i=>re.test(i.k))?.v||'';
 const years=p=>{const y=s=>(/(\d{3,4})년/.exec(s)||/\b(\d{4})\b/.exec(s)||[])[1]||'';const b=y(infoVal(p,/^출생/)),d=y(infoVal(p,/^사망/));return b?(d?`${b}–${d}`:`${b}–`):''};
 const roleOf=p=>infoVal(p,/^(직업|직위|포지션|소속)/).split(/[\n·,]/)[0].trim()||p.desc||'';
 const textOf=p=>[p.alias,p.desc,p.summary,(p.info||[]).map(i=>i.k+' '+i.v).join(' '),(p.timeline||[]).map(t=>t.when+' '+t.text).join(' '),(p.notes||[]).map(n=>n.kind+' '+n.text).join(' '),(p.tags||[]).join(' '),subName(p.sub),fieldName(p.field)].filter(Boolean).join(' ');
 async function save(p){p.title=p.name;p.text=textOf(p);await R().put(p);return p}
 const initial=p=>`<span class="ppl-ini">${esc((p.name||'?').trim().slice(0,1))}</span>`;
 /* ── 나무위키 문서 내용 붙여넣기 정리 ── */
 const KEYS=['본명','이름','출생','사망','국적','본관','시호','묘호','호','자','능묘','묘소','재위','전임','후임','왕조','부모','아버지','어머니','배우자','자녀','형제자매','가족','학력','종교','직업','직위','관직','소속','소속사','소속팀','데뷔','활동 기간','활동','포지션','등번호','신체','신장','체중','혈액형','MBTI','별명','병역','상훈','장르','레이블','경력','고향','거주지','성별','서명','링크','팬덤'];
 const KEYRE=new RegExp('^('+KEYS.map(k=>k.replace(/[.*+?^${}()|[\]\\]/g,'\\$&')).join('|')+')(?:\\s*[\\t:：|]\\s*|\\s+|$)(.*)$');
 const HEAD=/^\d+(?:\.\d+)*\.\s*\S/;
 const PNOISE=/^(최근 수정 시각|분류\s*:|분류$|편집$|토론$|역사$|편집 요청|ACL|더 보기|펼치기|접기|\[?\s*펼치기\s*·\s*접기\s*\]?|목차$|상위 문서|하위 문서|관련 문서|이 문서는|이 틀|자세한 내용은|주의\.|이 저작물은|본문$|각주$)/;
 function parsePerson(text){
  const lines=String(text||'').split(/\r?\n/).map(l=>l.replace(/\u00a0/g,' ').replace(/\[\s*(?:\d+|편집|[가-힣A-Za-z]\d*)\s*\]/g,'').replace(/\s+/g,' ').trim()).filter(l=>l&&!PNOISE.test(l));
  const out={name:'',alias:'',info:[],summary:'',timeline:[]};if(!lines.length)return out;
  let i=0;const first=lines[0];
  if(!KEYRE.test(first)&&!HEAD.test(first)&&first.length<=40){const m=/^([^(（]+?)\s*[(（]([^)）]+)[)）]\s*$/.exec(first);if(m){out.name=m[1].trim();out.alias=m[2].trim()}else out.name=first;i=1}
  const used=new Set();
  for(;i<lines.length;i++){const l=lines[i];if(HEAD.test(l))continue;const m=KEYRE.exec(l);if(!m||m[2].length>80)continue;
   const k=m[1];let v=m[2].trim();const parts=v?[v]:[];let j=i+1;
   while(j<lines.length&&parts.length<4){const n=lines[j];if(KEYRE.test(n)||HEAD.test(n)||n.length>70||(/^[가-힣A-Za-z]{1,6}$/.test(n)&&KEYS.includes(n)))break;if(parts.length&&n.length>45)break;parts.push(n);j++}
   if(parts.length){if(!out.info.some(x=>x.k===k))out.info.push({k,v:parts.join(' · ')});for(let x=i;x<j;x++)used.add(x);i=j-1}}
  /* 개요 */
  const oi=lines.findIndex(l=>/^1\.\s*개요$/.test(l)||l==='개요');
  if(oi>=0){const buf=[];for(let x=oi+1;x<lines.length&&!HEAD.test(lines[x]);x++){if(!KEYRE.test(lines[x]))buf.push(lines[x]);used.add(x)}out.summary=buf.join(' ').slice(0,1200)}
  else{const para=lines.find((l,x)=>!used.has(x)&&x>0&&l.length>=40&&/(다|이다|였다|이었다)\.$/.test(l));if(para)out.summary=para.slice(0,1200)}
  /* 연표: 줄 앞이 연도 */
  lines.forEach((l,x)=>{if(used.has(x)||out.timeline.length>=40)return;const m=/^(\d{3,4})년(?:\s*\d{1,2}월)?(?:\s*\d{1,2}일)?\s*[,:·\-–|]?\s*(.{2,90})$/.exec(l);if(m&&!/^(생|출생|사망)$/.test(m[2]))out.timeline.push({when:m[1],text:m[2].replace(/\.$/,'')})});
  return out}
 /* ── 위키백과 요약(공개 API · 브라우저에서 바로) ── */
 async function wikiSummary(title){
  const u='https://ko.wikipedia.org/w/api.php?action=query&format=json&origin=*&redirects=1&prop=extracts%7Cdescription&exintro=1&explaintext=1&titles='+encodeURIComponent(title);
  const r=await fetch(u);if(!r.ok)throw Error('HTTP '+r.status);const j=await r.json();const pg=Object.values(j?.query?.pages||{})[0];
  if(!pg||pg.missing!==undefined||!pg.extract)return null;
  return {title:pg.title,text:String(pg.extract).replace(/\s+\n/g,'\n').trim(),desc:pg.description||''}}
 /* ── 목록 ── */
 const ui={q:'',field:'',sub:''};
 const match=(p,q)=>{if(ui.field&&p.field!==ui.field)return false;if(ui.sub&&p.sub!==ui.sub)return false;if(!q)return true;const hay=[p.name,textOf(p)].join(' ').toLowerCase();return q.toLowerCase().split(/\s+/).every(t=>hay.includes(t))};
 const card=p=>{const nN=(p.notes||[]).length,nC=(p.chars||[]).filter(id=>cache.chars.some(c=>c.id===id)).length;
  return `<button type="button" class="panel ppl-card" data-person-open="${esc(p.id)}">${initial(p)}<span class="ppl-cb"><b>${esc(p.name||'이름 없음')}${p.alias?` <em>${esc(p.alias)}</em>`:''}</b><span>${[fieldName(p.field),subName(p.sub),roleOf(p),years(p)].filter(Boolean).map(esc).join(' · ')||'분야 미정'}</span><em>${[`메모 ${nN}`,nC?`참고 캐릭터 ${nC}`:'',...(p.refs||[]).map(r=>REFN[r.k]||'링크')].filter(Boolean).join(' · ')}</em></span></button>`};
 async function viewPeople(v){await load();
  v.insertAdjacentHTML('beforeend',`<div class="memo-tools"><input id="pplQ" type="search" placeholder="이름 · 직업 · 메모 검색" value="${esc(ui.q)}" autocomplete="off"><button type="button" class="btn primary" data-person-new>＋ 인물</button></div><div id="pplBody"></div>`);
  const body=v.querySelector('#pplBody');
  const draw=()=>{const ps=cache.people.filter(p=>match(p,ui.q.trim())).sort((a,b)=>String(a.name).localeCompare(String(b.name),'ko'));
   const cnt=f=>cache.people.filter(p=>p.field===f).length;
   const subs=ui.field?subsOf(ui.field):[];
   body.innerHTML=`<div class="plan-chips ppl-fields"><button type="button" data-pf="" class="${ui.field?'':'on'}">전체 ${cache.people.length}</button>${FIELDS.map(([k,n])=>`<button type="button" data-pf="${k}" class="${ui.field===k?'on':''}">${esc(n)}${cnt(k)?` ${cnt(k)}`:''}</button>`).join('')}</div>
    ${ui.field?`<div class="ppl-subs"><span class="ppl-subs-l">${esc(fieldName(ui.field))} 하위 분류</span><div class="plan-chips"><button type="button" data-ps="" class="${ui.sub?'':'on'}">전체</button>${subs.map(c=>`<button type="button" data-ps="${esc(c.id)}" class="${ui.sub===c.id?'on':''}">${esc(c.name)} ${cache.people.filter(p=>p.sub===c.id).length}</button>`).join('')}<button type="button" class="ppl-subadd" data-pcat-new="${esc(ui.field)}">＋ 하위 분류</button></div>
     ${ui.sub?`<div class="ppl-suba"><button type="button" class="btn" data-pcat-rename="${esc(ui.sub)}">✎ 이름 바꾸기</button><button type="button" class="btn wdel" data-pcat-del="${esc(ui.sub)}">🗑 하위 분류 삭제</button></div>`:''}</div>`:''}
    <h4 class="memo-h">인물 <span>${ps.length}</span></h4>${ps.length?ps.map(card).join(''):`<div class="panel area-empty"><b>${cache.people.length?'조건에 맞는 인물이 없습니다':'아직 등록한 인물이 없습니다'}</b><p>＋ 인물로 나무위키 · 위키백과 링크를 붙이고, 문서 내용을 붙여 넣으면 기본 정보와 연표가 정리됩니다.</p></div>`}`};
  draw();const inp=v.querySelector('#pplQ');inp.addEventListener('input',()=>{ui.q=inp.value;draw()})}
 /* ── 인물 페이지 ── */
 let noteKind='성격';
 async function viewPersonPage(v,id){await load();const p=cache.people.find(x=>x.id===id);
  if(!p){window.archiveCrumb?.([['story','Story'],['story/people','People'],['','찾을 수 없음']]);v.innerHTML='<div class="panel area-empty"><b>인물을 찾지 못했습니다</b><p>삭제되었거나 다른 기기에서 아직 동기화되지 않았습니다.</p><button type="button" class="btn" data-area="story/people">People로</button></div>';return}
  window.archiveCrumb?.([['story','Story'],['story/people','People'],['',p.name||'인물']]);
  const tl=[...(p.timeline||[])].sort((a,b)=>String(a.when).localeCompare(String(b.when),'ko',{numeric:true}));
  const notes=[...(p.notes||[])].sort((a,b)=>String(a.at).localeCompare(String(b.at)));
  const chars=(p.chars||[]).map(id=>cache.chars.find(c=>c.id===id)).filter(Boolean);
  const auto=p.refs?.length?'<span class="ppl-auto">링크 정리</span>':'';
  v.innerHTML=`<div class="wpage-h"><div>${p.field?`<span class="wst big">${esc([fieldName(p.field),subName(p.sub)].filter(Boolean).join(' · '))}</span>`:''}<h2 class="wterm">${esc(p.name)}${p.alias?` <small>${esc(p.alias)}</small>`:''}</h2>${p.desc?`<h3>${esc(p.desc)}</h3>`:''}
   <div class="ppl-src">${(p.refs||[]).map(r=>`<a class="ppl-chip ${r.k}" href="${esc(r.url)}" target="_blank" rel="noopener noreferrer">🔗 ${esc(REFN[r.k]||'링크')}${r.d?' · '+esc(r.d)+' 확인':''} ↗</a>`).join('')}${(p.tags||[]).map(t=>`<span class="ppl-tag">#${esc(t)}</span>`).join('')}</div></div>
   <div class="wpage-btns"><button type="button" class="btn" data-person-edit="${esc(p.id)}">편집</button><button type="button" class="btn wdel" data-person-del="${esc(p.id)}">삭제</button></div></div>
   <div class="ppl-grid"><div>
   ${p.summary?`<section class="pday-sec"><div class="pday-h"><h4>개요 ${auto}</h4></div><div class="panel ppl-sum">${esc(p.summary).replace(/\n/g,'<br>')}</div></section>`:''}
   <section class="pday-sec"><div class="pday-h"><h4>기본 정보 ${auto}</h4></div><div class="panel">${(p.info||[]).length?`<dl class="ppl-dl">${p.info.map(i=>`<div class="wdl"><dt>${esc(i.k)}</dt><dd>${esc(i.v)}</dd></div>`).join('')}</dl>`:'<p class="pday-none">편집에서 문서 내용을 붙여 넣거나 항목을 직접 추가해 보세요.</p>'}</div></section>
   <section class="pday-sec"><div class="pday-h"><h4>주요 연표 <span>${tl.length}</span></h4></div>
    <div class="panel ppl-tl">${tl.map(t=>`<div class="ppl-tr"><b>${esc(t.when||'—')}</b><span>${esc(t.text)}</span><button type="button" class="cwc-x" data-ptl-del="${esc(t.id)}" aria-label="삭제">×</button></div>`).join('')||'<p class="pday-none">연도와 사건을 순서대로 적어 보세요.</p>'}
    <div class="ctl-add"><input id="ptlWhen" class="wline" placeholder="연도 (예: 1592)" maxlength="20"><input id="ptlText" class="wline" placeholder="사건 · 내용 (Enter)" maxlength="200"><button type="button" class="btn" data-ptl-add="${esc(p.id)}">추가</button></div></div></section>
   </div><div>
   <section class="pday-sec"><div class="pday-h"><h4>내가 추가한 내용 <span>${notes.length}</span></h4></div>
    ${notes.map(n=>`<div class="ppl-note"><span class="ppl-mine">${esc(n.kind||'기타')}</span>${esc(n.text).replace(/\n/g,'<br>')}<small>${esc(String(n.at||'').slice(5,10))} 추가</small><span class="ppl-note-a"><button type="button" data-pnote-edit="${esc(n.id)}" aria-label="고치기">✎</button><button type="button" data-pnote-del="${esc(n.id)}" aria-label="삭제">🗑</button></span></div>`).join('')}
    <div class="panel ppl-noteadd"><div class="plan-chips">${KINDS.map(k=>`<button type="button" data-pnk="${esc(k)}" class="${noteKind===k?'on':''}">${esc(k)}</button>`).join('')}</div><textarea id="pnoteIn" class="wta" rows="2" placeholder="생각날 때마다 바로 적기 (성격 · 말투 · 일화 · 참고 포인트)"></textarea><button type="button" class="btn primary" data-pnote-add="${esc(p.id)}">추가</button></div></section>
   <section class="pday-sec"><div class="pday-h"><h4>참고한 캐릭터 <span>${chars.length}</span></h4><button type="button" class="btn" data-pchar-pick="${esc(p.id)}">＋ 캐릭터 연결</button></div>
    ${chars.map(c=>`<span class="ppl-cl"><button type="button" class="panel ppl-card" data-char-open="${esc(c.id)}"><span class="ppl-ini">${esc((c.name||'?').slice(0,1))}</span><span class="ppl-cb"><b>${esc(c.name)}</b><span>${esc(c.intro||c.role||'')}</span></span></button><button type="button" class="cwc-x" data-pchar-un="${esc(c.id)}" aria-label="연결 해제">×</button></span>`).join('')||'<p class="pday-none">이 인물을 참고한 캐릭터를 연결하면 캐릭터 페이지에도 \'참고 인물\'로 보입니다.</p>'}
    <div id="pcharPick"></div></section>
   </div></div>`;
  const tin=v.querySelector('#ptlText');tin?.addEventListener('keydown',e=>{if(e.key==='Enter'&&!e.isComposing){e.preventDefault();v.querySelector('[data-ptl-add]')?.click()}})}
 /* 캐릭터 페이지에 '참고 인물' 붙이기 */
 function charRefs(v,cid){const ps=cache.people.filter(p=>(p.chars||[]).includes(cid));if(!ps.length)return;
  const html=`<section class="pday-sec ppl-charref"><div class="pday-h"><h4>참고 인물 <span>${ps.length}</span></h4></div><div class="ppl-refs">${ps.map(p=>`<button type="button" class="memo-tag" data-person-open="${esc(p.id)}">${esc(p.name)}${roleOf(p)?' · '+esc(roleOf(p)):''}</button>`).join('')}</div></section>`;
  const head=v.querySelector('.chead');if(head)head.insertAdjacentHTML('afterend',html);else v.insertAdjacentHTML('afterbegin',html)}
 const hookChars=()=>{const C=window.archiveChars;if(!C||C.__ppl)return;const orig=C.viewCharPage;C.viewCharPage=async(v,id)=>{await orig(v,id);try{await load();charRefs(v,id)}catch{}};C.__ppl=true};
 /* ── 등록 · 편집 창 ── */
 async function personSheet(p,pre={}){await load();const isNew=!p;
  p=p?JSON.parse(JSON.stringify(p)):{id:uid(),type:'person',name:pre.name||'',alias:'',field:pre.field||'',sub:pre.sub||'',desc:'',summary:'',info:[],timeline:[],notes:[],refs:[],chars:[],tags:[]};
  let url=(p.refs||[]).find(r=>r.k!=='wiki')?.url||(p.refs||[])[0]?.url||'';
  let pasteOpen=false,parsed=null,pick=new Set(),base=null,noteText='',noteK='성격',wikiBusy=false;
  const wrap=document.createElement('div');wrap.className='memo-sheet plan-sheet ppl-sheet';wrap.setAttribute('role','dialog');wrap.setAttribute('aria-modal','true');document.body.append(wrap);document.body.classList.add('memo-open');
  const close=()=>{wrap.remove();document.body.classList.remove('memo-open')};
  const q=s=>wrap.querySelector(`[data-x="${s}"]`);
  const keep=()=>{if(!q('name'))return;const v=s=>q(s)?.value??'';p.name=v('name').trim();p.alias=v('alias').trim();url=v('url').trim();p.summary=v('summary');p.desc=v('desc').trim();p.tags=list(v('tags'));noteText=v('note');
   p.info=[...wrap.querySelectorAll('[data-info]')].map(r=>({k:r.querySelector('[data-ik]').value.trim(),v:r.querySelector('[data-iv]').value.trim()})).filter(i=>i.k||i.v);
   p.timeline=[...wrap.querySelectorAll('[data-tlr]')].map(r=>({id:r.dataset.tlr,when:r.querySelector('[data-tw]').value.trim(),text:r.querySelector('[data-tt]').value.trim()})).filter(t=>t.when||t.text)};
  const applyParsed=()=>{if(!parsed||!base)return;p.info=base.info.map(i=>({...i}));p.timeline=base.timeline.map(t=>({...t}));p.summary=base.summary;
   parsed.info.forEach(i=>{if(!pick.has('i:'+i.k))return;const ex=p.info.find(x=>x.k===i.k);if(ex)ex.v=i.v;else p.info.push({...i})});
   if(pick.has('sum')&&parsed.summary)p.summary=parsed.summary;
   if(pick.has('tl'))parsed.timeline.forEach(t=>{if(!p.timeline.some(x=>x.when===t.when&&x.text===t.text))p.timeline.push({id:uid(),...t})})};
  const parsedHtml=()=>{if(!parsed)return '';const items=[...parsed.info.map(i=>['i:'+i.k,i.k]),...(parsed.summary?[['sum','개요']]:[]),...(parsed.timeline.length?[['tl','연표 '+parsed.timeline.length]]:[])];
   return `<div class="wparsed"><b>✨ 문서 내용으로 정리했습니다</b><span>${items.length?'넣을 항목을 고르세요 (누르면 빠짐)':'정리할 항목을 찾지 못했습니다. 문서 맨 위 이름부터 프로필 표까지 복사했는지 확인해 주세요.'}</span>${items.length?`<div class="ppl-chk">${items.map(([k,n])=>`<button type="button" data-x="pick" data-v="${esc(k)}" class="${pick.has(k)?'on':''}">${esc(n)}</button>`).join('')}</div>`:''}</div>`};
  const ch=(x,opts,cur,multi)=>`<div class="plan-chips">${opts.map(([k,n])=>{const on=multi?(cur||[]).includes(k):String(cur??'')===String(k);return `<button type="button" data-x="${x}" data-v="${esc(k)}" class="${on?'on':''}">${esc(n)}</button>`}).join('')}</div>`;
  const draw=()=>{const nameT=(p.name||'').trim();const namu=refKind(url)==='namu'?url:nameT?namuUrl(nameT):'';
   wrap.innerHTML=`<div class="memo-panel plan-panel">
   <div class="memo-top"><button type="button" class="memo-x" data-x="close" aria-label="닫기">✕</button><span class="memo-kind">실존 인물</span><span class="memo-state"></span>${isNew?'':'<button type="button" class="memo-ic danger wdel-top" data-x="del" aria-label="인물 삭제">🗑 삭제</button>'}</div>
   <div class="wsec-1"><div class="wsec-h"><b>1 · 링크로 가져오기</b><span>나무위키 · 위키백과 주소</span></div>
    <input class="memo-title" data-x="name" placeholder="이름" maxlength="60" value="${esc(p.name)}" autocomplete="off">
    <div class="wgrid2"><div class="plan-field"><label>한자 · 영문</label><input class="wline" data-x="alias" value="${esc(p.alias)}" placeholder="예: 李舜臣"></div><div class="plan-field"><label>한 줄 소개</label><input class="wline" data-x="desc" value="${esc(p.desc)}" placeholder="예: 조선 중기의 무신"></div></div>
    <div class="plan-field"><label>문서 링크</label><input class="wline" data-x="url" type="url" inputmode="url" value="${esc(url)}" placeholder="https://namu.wiki/w/…  또는  https://ko.wikipedia.org/wiki/…"></div>
    <div class="ppl-src">${namu?`<a class="ppl-chip b" data-x="namu" href="${esc(namu)}" target="_blank" rel="noopener noreferrer">나무위키에서 열기 ↗</a>`:'<span class="ppl-chip b off">이름을 적으면 나무위키를 열 수 있습니다</span>'}<button type="button" class="ppl-chip b" data-x="wiki" ${wikiBusy?'disabled':''}>${wikiBusy?'가져오는 중…':'위키백과 요약 가져오기'}</button></div>
    <p class="ppl-cap">나무위키는 링크만 저장됩니다. 문서 내용은 아래에 복사해 붙여 넣으면 기본 정보 · 개요 · 연표로 정리됩니다.</p>
    <div class="wpaste">${pasteOpen?`<textarea class="wta" data-x-paste rows="5" placeholder="나무위키 문서에서 맨 위 이름부터 프로필 표 · 개요까지 복사해 붙여 넣으세요."></textarea><div class="wpaste-a"><button type="button" class="btn primary" data-x="pasteapply">정리해서 채우기</button><button type="button" class="btn" data-x="pasteclose">닫기</button></div>`:`<button type="button" class="wpaste-btn" data-x="pasteopen">📋 문서 내용 붙여넣기 → 자동 정리</button>`}</div>
    ${parsedHtml()}
    <div class="plan-field"><label>분야</label>${ch('field',FIELDS,p.field)}</div>
    ${p.field?`<div class="plan-field"><label>${esc(fieldName(p.field))} 하위 분류 <small>(선택)</small></label><div class="plan-chips">${subsOf(p.field).map(c=>`<button type="button" data-x="sub" data-v="${esc(c.id)}" class="${p.sub===c.id?'on':''}">${esc(c.name)}</button>`).join('')}<button type="button" class="ppl-subadd" data-x="subnew">＋ 새 하위 분류</button></div></div>`:''}
    <div class="plan-field"><label>개요</label><textarea class="wta" data-x="summary" rows="3" placeholder="문서 개요 · 위키백과 요약이 여기에 들어갑니다">${esc(p.summary)}</textarea></div>
    <div class="plan-field"><label>기본 정보</label><div class="ppl-rows">${(p.info||[]).map(i=>`<div class="ppl-row" data-info><input class="wline" data-ik value="${esc(i.k)}" placeholder="항목" maxlength="20"><input class="wline" data-iv value="${esc(i.v)}" placeholder="내용" maxlength="300"><button type="button" class="cwc-x" data-x="rowdel" aria-label="항목 삭제">×</button></div>`).join('')}<button type="button" class="ppl-subadd" data-x="infoadd">＋ 항목</button></div></div>
    <div class="plan-field"><label>주요 연표</label><div class="ppl-rows">${(p.timeline||[]).map(t=>`<div class="ppl-row tl" data-tlr="${esc(t.id||uid())}"><input class="wline" data-tw value="${esc(t.when)}" placeholder="연도" maxlength="20"><input class="wline" data-tt value="${esc(t.text)}" placeholder="사건" maxlength="200"><button type="button" class="cwc-x" data-x="rowdel" aria-label="연표 삭제">×</button></div>`).join('')}<button type="button" class="ppl-subadd" data-x="tladd">＋ 연표</button></div></div>
   </div>
   <div class="wsec-1 ppl-mine-sec"><div class="wsec-h"><b>2 · 내가 추가할 내용</b><span>성격 · 말투 · 일화 · 참고 포인트</span></div>
    ${ch('nk',KINDS.map(k=>[k,k]),noteK)}
    <textarea class="wta" data-x="note" rows="2" placeholder="${isNew?'생각나는 내용을 적으면 등록할 때 함께 저장됩니다':'새로 적을 내용 (이미 적은 내용은 인물 페이지에서 고칩니다)'}">${esc(noteText)}</textarea>
    ${(p.notes||[]).length?`<p class="memo-tag-hint">이미 적은 내용 ${p.notes.length}개</p>`:''}
    <div class="plan-field"><label>참고할 캐릭터 연결</label>${cache.chars.length?ch('char',cache.chars.map(c=>[c.id,c.name||'이름 없음']),p.chars,true):'<p class="pday-none">Characters에서 캐릭터를 만들면 여기서 연결할 수 있습니다.</p>'}</div>
    <div class="plan-field"><label>태그 <small>(쉼표로 구분)</small></label><input class="wline" data-x="tags" value="${esc((p.tags||[]).join(', '))}" placeholder="예: 리더, 고독"></div>
   </div>
   <div class="plan-actions"><button type="button" class="btn primary" data-x="save">${isNew?'등록':'저장'}</button></div></div>`};
  const redraw=()=>{const y=wrap.querySelector('.memo-panel')?.scrollTop||0;draw();const pn=wrap.querySelector('.memo-panel');if(pn)pn.scrollTop=y};
  draw();setTimeout(()=>q('name')?.focus(),40);
  const applyPaste=t=>{const r=parsePerson(t);if(!r.info.length&&!r.summary&&!r.timeline.length&&!r.name){toast('문서 형식을 알아보지 못했습니다.');return false}
   if(r.name&&!p.name.trim())p.name=r.name;if(r.alias&&!p.alias)p.alias=r.alias;
   base={info:(p.info||[]).map(i=>({...i})),timeline:(p.timeline||[]).map(t=>({...t})),summary:p.summary||''};parsed=r;
   pick=new Set([...r.info.map(i=>'i:'+i.k),...(r.summary?['sum']:[]),...(r.timeline.length?['tl']:[])]);applyParsed();
   if(!url&&p.name)url=namuUrl(p.name);pasteOpen=false;return true};
  wrap.addEventListener('paste',e=>{if(!e.target.matches('[data-x-paste]'))return;setTimeout(()=>{const t=e.target.value;if(t.trim()){keep();if(applyPaste(t)){redraw();toast('문서 내용으로 정리했습니다. 확인 후 등록해 주세요.')}}},0)});
  wrap.addEventListener('input',e=>{if(e.target.matches('[data-x="name"]')){const a=wrap.querySelector('[data-x="namu"]');const t=e.target.value.trim();if(a&&refKind(q('url')?.value||'')!=='namu'&&t)a.href=namuUrl(t)}});
  wrap.addEventListener('click',async e=>{const b=e.target.closest('[data-x]');if(!b||!wrap.contains(b))return;const k=b.dataset.x,v=b.dataset.v;
   if(k==='namu')return;
   e.preventDefault();
   if(k==='close'){close();return}
   keep();
   if(k==='field'){p.field=p.field===v?'':v;if(!subsOf(p.field).some(c=>c.id===p.sub))p.sub='';redraw();return}
   if(k==='sub'){p.sub=p.sub===v?'':v;redraw();return}
   if(k==='subnew'){const n=prompt(`'${fieldName(p.field)}' 아래에 만들 하위 분류 이름`);if(!n||!n.trim())return;const c={id:uid(),type:'pcat',field:p.field,name:n.trim().slice(0,30),order:subsOf(p.field).length,title:n.trim()};await R().put(c);await load();p.sub=c.id;redraw();toast('하위 분류를 만들었습니다.');return}
   if(k==='nk'){noteK=v;redraw();return}
   if(k==='char'){p.chars=(p.chars||[]).includes(v)?p.chars.filter(x=>x!==v):[...(p.chars||[]),v];redraw();return}
   if(k==='pasteopen'){pasteOpen=true;redraw();setTimeout(()=>wrap.querySelector('[data-x-paste]')?.focus(),30);return}
   if(k==='pasteclose'){pasteOpen=false;redraw();return}
   if(k==='pasteapply'){const t=wrap.querySelector('[data-x-paste]')?.value||'';if(!t.trim()){toast('문서 내용을 붙여 넣어 주세요.');return}if(applyPaste(t)){redraw();toast('문서 내용으로 정리했습니다. 확인 후 등록해 주세요.')}return}
   if(k==='pick'){pick.has(v)?pick.delete(v):pick.add(v);applyParsed();redraw();return}
   if(k==='infoadd'){p.info=[...(p.info||[]),{k:'',v:''}];redraw();wrap.querySelector('[data-info]:last-of-type [data-ik]')?.focus();return}
   if(k==='tladd'){p.timeline=[...(p.timeline||[]),{id:uid(),when:'',text:''}];redraw();return}
   if(k==='rowdel'){b.closest('.ppl-row')?.remove();keep();redraw();return}
   if(k==='wiki'){const title=wikiTitle(url,p.name);if(!title){toast('이름이나 위키백과 링크를 먼저 적어 주세요.');return}wikiBusy=true;redraw();
    try{const r=await wikiSummary(title);wikiBusy=false;if(!r){redraw();toast(`위키백과에서 '${title}' 문서를 찾지 못했습니다.`);return}
     if(/(다음과 같은 뜻|다음을 가리킨다|동음이의)/.test(r.text.slice(0,120))){redraw();toast('여러 뜻이 있는 문서입니다. 위키백과 링크를 직접 붙여 넣어 주세요.');return}
     p.summary=r.text.slice(0,1500);if(r.desc&&!p.desc)p.desc=r.desc;if(!p.name)p.name=r.title;
     const wu='https://ko.wikipedia.org/wiki/'+encodeURIComponent(r.title.replace(/ /g,'_'));p.refs=(p.refs||[]).filter(x=>x.k!=='wiki');p.refs.push({k:'wiki',url:wu,d:today()});
     redraw();toast('위키백과 요약을 개요에 넣었습니다.')}catch(err){wikiBusy=false;redraw();toast('위키백과에 연결하지 못했습니다. 잠시 후 다시 시도해 주세요.')}return}
   if(k==='del'){if(!confirm(`'${p.name}' 인물을 삭제할까요?`))return;await R().put({...p,deletedAt:new Date().toISOString()});close();toast('인물을 삭제했습니다.');if(window.archiveArea?.area==='person')window.archiveShow?.('story','people');else refresh();return}
   if(k==='save'){if(!p.name){toast('이름을 적어 주세요.');q('name')?.focus();return}
    let refs=(p.refs||[]).filter(r=>r.k==='wiki');
    if(url){const kk=refKind(url),prev=(p.refs||[]).find(r=>r.url===url);if(kk==='wiki')refs=[];refs.push({k:kk,url,d:prev?.d||today()})}
    p.refs=refs.sort((a,b)=>(a.k==='namu'?0:a.k==='wiki'?1:2)-(b.k==='namu'?0:b.k==='wiki'?1:2));
    if(noteText.trim())p.notes=[...(p.notes||[]),{id:uid(),kind:noteK,text:noteText.trim(),at:new Date().toISOString()}];
    p.timeline=(p.timeline||[]).map(t=>({id:t.id||uid(),when:t.when,text:t.text}));
    await save(p);close();toast(isNew?`'${p.name}' 등록했습니다.`:'저장했습니다.');openPage(p.id);return}
  })}
 /* ── 이동 · 페이지 안 동작 ── */
 function openPage(id){const st=window.archiveArea;if(!st)return;st.item=id;window.archiveShow?.('person')}
 const curId=()=>window.archiveArea?.item;
 async function mutate(id,fn,msg){await load();const p=cache.people.find(x=>x.id===id);if(!p)return;const r=await fn(p);if(r===false)return;await save(p);if(msg)toast(msg);refresh()}
 document.addEventListener('click',e=>{const t=e.target;let b;const stop=()=>{e.preventDefault();e.stopImmediatePropagation()};
  if(t.closest('.ppl-sheet'))return;
  if((b=t.closest('[data-person-open]'))){stop();openPage(b.dataset.personOpen);return}
  if((b=t.closest('[data-person-new]'))){stop();personSheet(null,{field:ui.field,sub:ui.sub});return}
  if((b=t.closest('[data-person-edit]'))){stop();load().then(()=>{const p=cache.people.find(x=>x.id===b.dataset.personEdit);if(p)personSheet(p)});return}
  if((b=t.closest('[data-person-del]'))){stop();load().then(async()=>{const p=cache.people.find(x=>x.id===b.dataset.personDel);if(!p||!confirm(`'${p.name}' 인물을 삭제할까요?`))return;await R().put({...p,deletedAt:new Date().toISOString()});toast('인물을 삭제했습니다.');window.archiveShow?.('story','people')});return}
  if((b=t.closest('[data-pf]'))){stop();ui.field=b.dataset.pf;ui.sub='';refresh();return}
  if((b=t.closest('[data-ps]'))){stop();ui.sub=b.dataset.ps;refresh();return}
  if((b=t.closest('[data-pcat-new]'))){stop();const f=b.dataset.pcatNew;const n=prompt(`'${fieldName(f)}' 아래에 만들 하위 분류 이름`);if(!n||!n.trim())return;load().then(async()=>{const c={id:uid(),type:'pcat',field:f,name:n.trim().slice(0,30),order:subsOf(f).length,title:n.trim()};await R().put(c);ui.sub=c.id;toast('하위 분류를 만들었습니다.');refresh()});return}
  if((b=t.closest('[data-pcat-rename]'))){stop();load().then(async()=>{const c=cache.cats.find(x=>x.id===b.dataset.pcatRename);if(!c)return;const n=prompt('하위 분류 이름 바꾸기',c.name);if(!n||!n.trim())return;await R().put({...c,name:n.trim().slice(0,30),title:n.trim()});toast('이름을 바꿨습니다.');refresh()});return}
  if((b=t.closest('[data-pcat-del]'))){stop();load().then(async()=>{const c=cache.cats.find(x=>x.id===b.dataset.pcatDel);if(!c)return;const n=cache.people.filter(p=>p.sub===c.id);if(!confirm(`'${c.name}' 하위 분류를 삭제할까요?${n.length?`\n이 분류의 인물 ${n.length}명은 지워지지 않고 '${fieldName(c.field)}'에 그대로 남습니다.`:''}`))return;
   for(const p of n){p.sub='';await save(p)}await R().put({...c,deletedAt:new Date().toISOString()});ui.sub='';toast('하위 분류를 삭제했습니다.');refresh()});return}
  if((b=t.closest('[data-pnk]'))){stop();noteKind=b.dataset.pnk;document.querySelectorAll('[data-pnk]').forEach(x=>x.classList.toggle('on',x.dataset.pnk===noteKind));return}
  if((b=t.closest('[data-pnote-add]'))){stop();const inp=document.getElementById('pnoteIn');const text=(inp?.value||'').trim();if(!text){toast('적을 내용을 입력해 주세요.');inp?.focus();return}
   mutate(b.dataset.pnoteAdd,p=>{p.notes=[...(p.notes||[]),{id:uid(),kind:noteKind,text,at:new Date().toISOString()}]},'내가 추가한 내용에 적었습니다.');return}
  if((b=t.closest('[data-pnote-edit]'))){stop();const nid=b.dataset.pnoteEdit;load().then(()=>{const p=cache.people.find(x=>x.id===curId()),n=p?.notes?.find(x=>x.id===nid);if(!n)return;const v=prompt(`${n.kind} 고치기`,n.text);if(v==null||!v.trim())return;mutate(p.id,pp=>{pp.notes.find(x=>x.id===nid).text=v.trim()},'고쳤습니다.')});return}
  if((b=t.closest('[data-pnote-del]'))){stop();const nid=b.dataset.pnoteDel;if(!confirm('이 내용을 삭제할까요?'))return;mutate(curId(),p=>{p.notes=(p.notes||[]).filter(x=>x.id!==nid)},'삭제했습니다.');return}
  if((b=t.closest('[data-ptl-add]'))){stop();const w=document.getElementById('ptlWhen'),x=document.getElementById('ptlText');const when=(w?.value||'').trim(),text=(x?.value||'').trim();if(!text){toast('사건 · 내용을 적어 주세요.');x?.focus();return}
   mutate(b.dataset.ptlAdd,p=>{p.timeline=[...(p.timeline||[]),{id:uid(),when,text}]},'연표에 추가했습니다.');return}
  if((b=t.closest('[data-ptl-del]'))){stop();const tid=b.dataset.ptlDel;mutate(curId(),p=>{p.timeline=(p.timeline||[]).filter(x=>x.id!==tid)});return}
  if((b=t.closest('[data-pchar-un]'))){stop();const cid=b.dataset.pcharUn;mutate(curId(),p=>{p.chars=(p.chars||[]).filter(x=>x!==cid)},'연결을 풀었습니다.');return}
  if((b=t.closest('[data-pchar-pick]'))){stop();load().then(()=>{const box=document.getElementById('pcharPick');const p=cache.people.find(x=>x.id===b.dataset.pcharPick);if(!box||!p)return;
   box.innerHTML=cache.chars.length?`<div class="panel ppl-pick"><div class="plan-chips">${cache.chars.map(c=>`<button type="button" data-pchar-tog="${esc(c.id)}" class="${(p.chars||[]).includes(c.id)?'on':''}">${esc(c.name||'이름 없음')}</button>`).join('')}</div></div>`:'<p class="pday-none">Characters에서 캐릭터를 먼저 만들어 주세요.</p>'});return}
  if((b=t.closest('[data-pchar-tog]'))){stop();const cid=b.dataset.pcharTog;mutate(curId(),p=>{p.chars=(p.chars||[]).includes(cid)?p.chars.filter(x=>x!==cid):[...(p.chars||[]),cid]},'참고한 캐릭터를 바꿨습니다.');return}
 });
 window.archiveViews=Object.assign(window.archiveViews||{},{people:viewPeople});
 window.archivePeople={load,personSheet,viewPersonPage,parsePerson,charRefs,people:()=>cache.people};
 hookChars();if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',hookChars);
})();
''',
 'people.css': r'''/* people-20261219: Story · People(실존 인물) */
.memo-tools #pplQ{flex:1 1 0;min-width:0;width:auto}
.ppl-fields{margin:2px 0 10px}
.ppl-subs{display:flex;flex-direction:column;gap:6px;margin:0 0 12px;padding:10px 12px;border-radius:16px;background:rgba(255,255,255,.55);border:1px solid rgba(255,255,255,.9)}
.ppl-subs-l{font-size:12px;font-weight:700;color:#5B6B90}
.ppl-subs .plan-chips button{min-height:36px;padding:0 12px;font-size:13px}
.ppl-subadd{min-height:36px;padding:0 12px;border-radius:999px;border:1px dashed #BFD2FB;background:#fff;color:#1E50E6;font:inherit;font-size:13px;cursor:pointer;align-self:flex-start}
.ppl-suba{display:flex;gap:8px;flex-wrap:wrap}.ppl-suba .btn{min-height:38px;font-size:13px}
.btn.wdel{color:#C2334D!important}
.ppl-card{display:flex;gap:12px;align-items:center;text-align:left;width:100%;padding:14px!important;margin:0 0 10px;border:0;cursor:pointer;font:inherit;color:inherit}
.ppl-ini{flex:0 0 46px;height:46px;border-radius:14px;background:linear-gradient(135deg,#DCE7FF,#F0E6FF);display:flex;align-items:center;justify-content:center;font-weight:700;color:#1E50E6;font-size:18px}
.ppl-cb{display:flex;flex-direction:column;gap:3px;min-width:0}
.ppl-cb b{font-size:16px;color:#16244A;overflow-wrap:anywhere}.ppl-cb b em{font-style:normal;font-size:12.5px;color:#8A97B8;font-weight:600}
.ppl-cb>span{font-size:12.5px;color:#5B6B90}.ppl-cb>em{font-style:normal;font-size:11.5px;color:#8A97B8}
.ppl-src{display:flex;flex-wrap:wrap;gap:6px;align-items:center}
.ppl-chip{display:inline-flex;align-items:center;gap:4px;min-height:32px;padding:0 12px;border-radius:999px;background:#E8F7F2;color:#0E7A6C;font:inherit;font-size:12.5px;border:1px solid #BFE8DE;text-decoration:none;cursor:pointer}
.ppl-chip.wiki,.ppl-chip.b{background:#EEF3FF;color:#1E50E6;border-color:#C9D8FB}
.ppl-chip.web{background:#F4F6FA;color:#5B6B90;border-color:#DCE3EE}
.ppl-chip.off{cursor:default;color:#8A97B8;background:#F4F6FA;border-color:#E3E8F0}
.ppl-chip[disabled]{opacity:.6;cursor:progress}
.ppl-tag{display:inline-block;padding:3px 10px;border-radius:999px;background:#EEF3FF;color:#1E50E6;font-size:12.5px}
.ppl-cap{margin:-4px 2px 0;font-size:12px;color:#8A97B8;line-height:1.5}
.ppl-auto{display:inline-block;margin-left:4px;font-size:11px;font-weight:700;color:#0E7A6C;background:#E3F6F0;border-radius:6px;padding:1px 6px;vertical-align:middle}
.ppl-grid{display:grid;grid-template-columns:minmax(0,1.25fr) minmax(0,1fr);gap:16px;align-items:start}
@media (max-width:899px){.ppl-grid{grid-template-columns:minmax(0,1fr);gap:0}}
.ppl-sum{padding:14px 16px!important;font-size:14px;line-height:1.7;color:#16244A}
.ppl-dl{margin:0;padding:4px 6px}
.ppl-tl{display:flex;flex-direction:column;padding:8px 12px!important}
.ppl-tr{display:grid;grid-template-columns:60px minmax(0,1fr) auto;gap:10px;align-items:center;padding:9px 2px;border-bottom:1px solid #EDF2FA;font-size:14px;color:#16244A}
.ppl-tr b{color:#1E50E6;font-weight:700}
.ppl-tl .ctl-add{margin-top:8px}
.ppl-note{position:relative;padding:12px 64px 12px 14px;border-radius:14px;background:#fff;border:1px solid #E3EAF6;font-size:14px;line-height:1.6;color:#16244A;margin:0 0 8px}
.ppl-note small{display:block;color:#8A97B8;font-size:11.5px;margin-top:4px}
.ppl-note-a{position:absolute;top:8px;right:8px;display:flex;gap:2px}
.ppl-note-a button{border:0;background:transparent;min-width:28px;min-height:28px;cursor:pointer;color:#8A97B8;font-size:13px}
.ppl-mine{display:inline-block;font-size:11px;font-weight:700;color:#B4610E;background:#FFF3E2;border-radius:6px;padding:1px 6px;margin-right:6px}
.ppl-noteadd{display:flex;flex-direction:column;gap:8px;padding:12px!important}
.ppl-noteadd .plan-chips button{min-height:34px;padding:0 11px;font-size:13px}
.ppl-noteadd .btn{align-self:flex-end}
.ppl-cl{position:relative;display:block}.ppl-cl .cwc-x{position:absolute;top:10px;right:10px}
.ppl-pick{padding:12px!important;margin-top:4px}
.ppl-refs{display:flex;flex-wrap:wrap;gap:6px}
.ppl-refs .memo-tag{border:0;cursor:pointer;font:inherit;font-size:13px;min-height:32px}
/* 등록 창 */
.ppl-sheet .plan-panel{gap:12px}
.ppl-sheet .ppl-mine-sec{margin-top:4px;padding-top:12px;border-top:1px dashed #D9E3F4}
.ppl-chk{display:flex;flex-wrap:wrap;gap:6px}
.ppl-chk button{font:inherit;font-size:12.5px;min-height:32px;padding:0 10px;border-radius:9px;background:#fff;border:1px solid #D9E3F4;color:#8A97B8;cursor:pointer;text-decoration:line-through}
.ppl-chk button.on{border-color:#12A38A;color:#16244A;text-decoration:none}
.ppl-chk button.on::before{content:'✓ ';color:#12A38A;font-weight:700}
.ppl-rows{display:flex;flex-direction:column;gap:6px}
.ppl-row{display:grid;grid-template-columns:minmax(70px,.4fr) minmax(0,1fr) auto;gap:6px;align-items:center}
.ppl-row.tl{grid-template-columns:minmax(64px,.3fr) minmax(0,1fr) auto}
.ppl-sheet .plan-chips button{min-height:36px;padding:0 12px;font-size:13px}
.ppl-sheet .plan-actions{position:sticky;bottom:-14px;margin:0 -18px -14px;padding:12px 18px 14px;background:linear-gradient(180deg,rgba(248,251,255,0),rgba(248,251,255,.96) 35%);z-index:2}
@media (max-width:699px){.ppl-sheet .plan-actions{bottom:calc(-12px - env(safe-area-inset-bottom));margin:0 -14px calc(-12px - env(safe-area-inset-bottom));padding:12px 14px calc(12px + env(safe-area-inset-bottom))}}
@media (min-width:1024px){.ppl-sheet .memo-panel{width:min(820px,calc(100vw - 60px))}}
.ppl-charref{margin-top:4px}
/* Story 탭이 4개가 되면서: 휴대폰 탭 줄은 아이콘을 빼고 한 줄에 · 키가 낮은 PC 화면은 사이드바 간격을 줄여 People까지 보이게 */
@media (max-width:699px){.area-seg:has(>button:nth-child(4)):not(.area-seg-scrap) button svg{display:none}.area-seg:has(>button:nth-child(4)):not(.area-seg-scrap) button{padding:0 8px;flex:1 1 auto}}
@media (min-width:1024px) and (max-height:900px){body.area-mode-side .area-side-home,body.area-mode-side .area-side-a{min-height:40px}body.area-mode-side .area-side-sub button{min-height:30px}body.area-mode-side .area-side-sub{padding-bottom:4px}body.area-mode-side .area-side{gap:2px}}
''',
 'areas.js': r'''/* areas-20261218: 영역 구조(홈 · 스크랩 · 기록 · 업무 · 스토리) — A단계 뼈대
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
  goal:'<circle cx="12" cy="12" r="8"/><circle cx="12" cy="12" r="4"/><circle cx="12" cy="12" r=".6"/>',
  story:'<path d="M12 6c-2-1.5-5-2-8-1.5V19c3-.5 6 0 8 1.5 2-1.5 5-2 8-1.5V4.5c-3-.5-6 0-8 1.5z"/><path d="M12 6v14.5"/>',
  words:'<path d="M4 18l4.5-12L13 18M5.7 14h5.6"/><path d="M15 10.5c.6-.6 1.4-1 2.4-1 1.6 0 2.6.9 2.6 2.4V18m0-3.5c-.8 2.3-2.2 3.6-3.7 3.6-1.2 0-2-.7-2-1.8 0-1.6 1.8-2.3 5.7-2.3"/>',
  characters:'<circle cx="12" cy="8" r="4"/><path d="M4 21c1-4.2 4-6.5 8-6.5s7 2.3 8 6.5"/>',
  relations:'<circle cx="6" cy="7" r="2.5"/><circle cx="18" cy="7" r="2.5"/><circle cx="12" cy="18" r="2.5"/><path d="M8.3 8.2l2.6 7.6M15.7 8.2l-2.6 7.6M8.5 7h7"/>',
  people:'<circle cx="9" cy="8" r="3.2"/><path d="M3.5 19c.8-3.4 3-5.2 5.5-5.2s4.7 1.8 5.5 5.2"/><path d="M15 6.2a3 3 0 1 1 1.6 5.6M17 13.9c2 .5 3.2 2.2 3.6 5.1"/>'};
 const icon=(n,s=22)=>`<svg width="${s}" height="${s}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">${IC[n]||''}</svg>`;
 const AREAS={
  scrap:{name:'Scrap',ko:'스크랩',sub:Object.entries(platforms).map(([k,v])=>[k,k==='naverblog'?'블로그':k==='twitter'?'X':v.name])},
  records:{name:'Memories',ko:'메모 · 일기 · 브레인스토밍',sub:[['memo','Memo'],['diary','Diary'],['idea','Brainstorm']],stage:{memo:'B',diary:'C',idea:'B'}},
  work:{name:'Work',ko:'일정 · 프로젝트 · 목표',sub:[['schedule','Schedule'],['project','Project'],['goal','Goal']],stage:{schedule:'C',project:'D',goal:'D'}},
  story:{name:'Story',ko:'단어 · 캐릭터 · 관계도 · 실존 인물',sub:[['words','Words'],['characters','Characters'],['relations','Relations'],['people','People']],stage:{words:'Story 1',characters:'Story 2',relations:'Story 3',people:'Story 4'}}};
 const DESC={memo:['아직 메모가 없습니다','빠르게 적고, 고정하고, 색으로 구분하는 메모장입니다.'],
  diary:['아직 일기가 없습니다','날짜별 한 편, 사진과 오늘의 기분을 함께 남기는 일기장입니다.'],
  idea:['아직 아이디어가 없습니다','떠오른 생각을 카드로 적고 묶음별로 정리하는 보드입니다.'],
  schedule:['예정된 할 일이 없습니다','마감일과 중요도로 할 일을 관리하고 달력에서 한눈에 봅니다.'],
  project:['진행 중인 프로젝트가 없습니다','상태·기간과 관련 메모·스크랩을 한 페이지에 모읍니다.'],
  goal:['설정한 목표가 없습니다','목표 → 세부 결과 → 할 일로 나누고 진행률을 확인합니다.'],
  words:['아직 단어가 없습니다','분류별로 단어·뜻·예문을 모으는 집필용 단어 저장소입니다.'],
  characters:['캐릭터 설정 카드','단어 저장소의 분류에서 카드를 가져와 이름·설정·첨부를 정리합니다.'],
  relations:['인물 관계도 배치판','인물을 배치하고 연결선에 관계·사건을 적고, 기록에서 감정선을 추적합니다.'],
  people:['실존 인물 참고 카드','나무위키 · 위키백과 링크와 문서 내용으로 정보를 정리하고, 캐릭터 참고 메모를 붙입니다.']};
 const st={area:'home',sub:{records:'memo',work:'schedule',story:'words'},q:'',day:'',item:''};
 const PAGE={proj:['work','project'],goalv:['work','goal'],wcat:['story','words'],word:['story','words'],char:['story','characters'],rboard:['story','relations'],person:['story','people']};let searchSeq=0;
 window.archiveArea=st;
 /* ── 주소(#/@home, #/@records/memo, #/@work/schedule, #/@scrap) ── */
 const hashOf=()=>st.area==='day'?'#/@day/'+st.day:PAGE[st.area]?'#/@'+st.area+'/'+encodeURIComponent(st.item):st.area==='scrap'?(route.platform?'#/'+encodeURIComponent(route.platform)+(route.folder?'/'+encodeURIComponent(route.folder):''):'#/@scrap'):st.area==='home'?'#/':'#/@'+st.area+'/'+st.sub[st.area];
 const setHash=()=>{try{history.replaceState({navkit:1,p:route.platform,f:route.folder,navDepth:0,area:st.area},'',hashOf())}catch{}};
 (()=>{const h=location.hash||'';const dm=/^#\/@day\/(\d{4}-\d{2}-\d{2})/.exec(h);if(dm){st.area='day';st.day=dm[1];return}const pm=/^#\/@(proj|goalv|wcat|word|char|rboard|person)\/([^/?#]+)/.exec(h);if(pm){st.area=pm[1];st.item=decodeURIComponent(pm[2]);return}const m=/^#\/@(records|work|scrap|story)(?:\/([a-z]+))?/.exec(h);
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
 window.archiveShow=show;window.archiveCrumb=parts=>crumb(parts);
 /* 경로의 「홈」·사이트 제목 → 홈 대시보드 */
 document.addEventListener('click',e=>{
  const h=e.target.closest('#crumb [data-nav="home"],#archiveTitle,#archiveEyebrow');
  if(h){e.preventDefault();e.stopPropagation();show('home');return}
  const a=e.target.closest('[data-area]');if(a){e.preventDefault();e.stopPropagation();const [ar,sb]=a.dataset.area.split('/');
   if(ar==='scrap'&&sb){go(sb,null);return}show(ar,sb);return}
  const dy=e.target.closest('[data-day]');if(dy&&window.archivePlan){e.preventDefault();e.stopPropagation();st.day=dy.dataset.day;show('day');return}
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
  v.innerHTML=`<div class="area-search"><input id="areaSearch" type="search" autocomplete="off" placeholder="전체 검색 · 스크랩 · 메모 · 일기 · 할 일 · 프로젝트" value="${esc(st.q)}" aria-label="전체 기록 검색"></div>
  <div id="areaHomeBody"></div>`;
  const body=$('areaHomeBody');
  const draw=()=>{const q=st.q.trim().toLocaleLowerCase();
   if(q){const list=posts.filter(p=>[p.title,p.summary,(p.keywords||[]).join(' '),folders.find(f=>f.id===p.folderId)?.name||''].join(' ').toLocaleLowerCase().includes(q));
    const seq=++searchSeq;
    const paint=recs=>{if(seq!==searchSeq)return;body.innerHTML=`<div class="section-head"><div><h2>검색 결과</h2><h3>기록 ${recs.length}개 · 스크랩 ${list.length}개</h3></div></div>${recs.length?`<div class="area-list panel">${recs.slice(0,30).map(recRow).join('')}</div>`:''}<div class="area-list panel">${list.slice(0,30).map(postRow).join('')||'<p class="area-empty-t">찾는 스크랩이 없습니다.</p>'}</div>`};
    paint([]);(window.archiveRecords?.all()||Promise.resolve([])).then(all=>paint(all.filter(r=>r.type!=='wcat'&&r.type!=='pcat'&&!(r.type==='relation'&&r.kind!=='board')&&[r.title,r.text,(r.tags||[]).join(' '),r.topic||''].join(' ').toLocaleLowerCase().includes(q)))).catch(()=>{});return}
   body.innerHTML=`<div id="areaToday">${window.archivePlan?'':`<div class="section-head"><div><h2>오늘</h2><h3>${new Date().getMonth()+1}월 ${new Date().getDate()}일 · 할 일과 기록을 한눈에</h3></div></div>
   <div class="area-today">
    <button type="button" class="panel area-tile" data-area="work/schedule">${icon('schedule')}<b>오늘 할 일</b><span>0개 · 일정 기능 준비 중</span></button>
    <button type="button" class="panel area-tile" data-area="records/diary">${icon('diary')}<b>오늘 일기</b><span>아직 없음 · 일기 기능 준비 중</span></button>
   </div>`}</div>
   <div class="section-head"><div><h2>영역</h2><h3>Scrap · Memories · Work · Story로 이동합니다.</h3></div></div>
   <div class="area-cards">
    <button type="button" class="panel area-card" data-area="scrap">${icon('scrap',26)}<div><strong>Scrap</strong><div class="muted">플랫폼 4개 · 폴더 ${nF}개 · 스크랩 ${nP}개</div></div><span class="muted">열기 →</span></button>
    <button type="button" class="panel area-card" data-area="records">${icon('records',26)}<div><strong>Memories</strong><div class="muted">메모 · 일기 · 브레인스토밍<span id="areaRecCount"></span></div></div><span class="muted">열기 →</span></button>
    <button type="button" class="panel area-card" data-area="work">${icon('work',26)}<div><strong>Work</strong><div class="muted">일정 · 프로젝트 · 목표<span id="areaWorkCount"></span></div></div><span class="muted">열기 →</span></button>
    <button type="button" class="panel area-card" data-area="story">${icon('story',26)}<div><strong>Story</strong><div class="muted">단어 · 캐릭터 · 관계도 · 인물<span id="areaStoryCount"></span></div></div><span class="muted">열기 →</span></button>
   </div>
   <div id="areaRecent"></div>
   <div class="section-head"><div><h2>최근 스크랩</h2><h3>마지막으로 저장한 스크랩입니다.</h3></div></div>
   <div class="area-list panel">${recent(4).map(postRow).join('')||'<p class="area-empty-t">아직 스크랩이 없습니다.</p>'}</div>`;
   if(window.archivePlan){const tb=$('areaToday');if(tb)window.archivePlan.viewToday(tb).catch(()=>{})}
   if(window.archiveMemo){window.archiveMemo.recent(4).then(rs=>{const box=$('areaRecent');if(box&&rs.length)box.innerHTML=`<div class="section-head"><div><h2>최근 기록</h2><h3>Memo · Brainstorm에서 마지막으로 고친 기록입니다.</h3></div></div><div class="area-list panel">${rs.map(recRow).join('')}</div>`;
    window.archiveRecords.all().then(all=>{const n=all.filter(r=>['memo','idea','diary'].includes(r.type)).length,c=$('areaRecCount');if(c&&n)c.textContent=` · 기록 ${n}개`;
     const np=all.filter(r=>r.type==='project'&&r.status!=='done').length,ng=all.filter(r=>r.type==='goal').length,w=$('areaWorkCount');if(w&&(np||ng))w.textContent=` · 진행 프로젝트 ${np} · 목표 ${ng}`;
     const nw=all.filter(r=>r.type==='word').length,nc=all.filter(r=>r.type==='character').length,npp=all.filter(r=>r.type==='person').length,sw=$('areaStoryCount');if(sw&&(nw||nc||npp))sw.textContent=[nw?` · 단어 ${nw}개`:'',nc?` · 캐릭터 ${nc}명`:'',npp?` · 인물 ${npp}명`:''].join('')})}).catch(()=>{})}};
  draw();const inp=$('areaSearch');inp.addEventListener('input',()=>{st.q=inp.value;draw()})}
 const RT={memo:'Memo',idea:'Brainstorm',diary:'Diary',task:'할 일',project:'Project',goal:'Goal',word:'Word',character:'Character',relation:'Relations',person:'People'};
 const recRow=r=>{const at=r.type==='person'?`data-person-open="${esc(r.id)}"`:r.type==='relation'?`data-rboard-open="${esc(r.id)}"`:r.type==='character'?`data-char-open="${esc(r.id)}"`:r.type==='word'?`data-word-open="${esc(r.id)}"`:r.type==='task'?`data-task-open="${esc(r.id)}"`:r.type==='project'?`data-proj-open="${esc(r.id)}"`:r.type==='goal'?`data-goal-open="${esc(r.id)}"`:`data-memo-open="${esc(r.id)}"`;
  return `<button type="button" class="area-row" ${at}><span class="area-row-t">${r.icon?esc(r.icon)+' ':''}${esc(r.title||(r.date?r.date:'제목 없음'))}</span><span class="area-row-m">${RT[r.type]||'기록'}${r.type==='idea'&&r.topic?' · '+esc(r.topic):''} · ${fmt(r.updatedAt)}</span></button>`};
 function calendar(){const t=new Date(),y=t.getFullYear(),m=t.getMonth(),first=new Date(y,m,1).getDay(),days=new Date(y,m+1,0).getDate();
  let cells='';for(let i=0;i<first;i++)cells+='<i></i>';for(let d=1;d<=days;d++)cells+=`<i class="${d===t.getDate()?'today':''}">${d}</i>`;
  return `<div class="panel area-cal"><div class="area-cal-h"><b>${y}년 ${m+1}월</b></div><div class="area-cal-g">${'일월화수목금토'.split('').map(x=>`<em>${x}</em>`).join('')}${cells}</div></div>`}
 function drawSection(v,area){const A=AREAS[area],sub=st.sub[area],name=A.sub.find(x=>x[0]===sub)[1];crumb([[area,A.name],[area+'/'+sub,name]]);
  const [t,d]=DESC[sub];
  v.innerHTML=`<div class="section-head"><div><h2>${A.name}</h2><h3>${A.ko}</h3></div></div>
  <div class="area-seg" role="tablist">${A.sub.map(([k,n])=>`<button type="button" role="tab" data-area="${area}/${k}" class="${k===sub?'on':''}" aria-selected="${k===sub}">${icon(k,17)}${esc(n)}</button>`).join('')}</div>
  `;
  if(window.archiveViews?.[sub]&&window.archiveRecords){window.archiveViews[sub](v).then(()=>queueMicrotask(()=>window.scrapFontApply?.())).catch(err=>v.insertAdjacentHTML('beforeend',`<div class="warning">기록을 불러오지 못했습니다. ${esc(err.message)}</div>`));return}
  v.insertAdjacentHTML('beforeend',`<div class="panel area-empty">${icon(sub,34)}<b>${t}</b><p>${d}</p><span class="area-stage">${A.stage[sub]}단계에서 열립니다</span></div>`)}
 function drawArea(){const v=$('view');if(!v)return;v.classList.remove('home-search-idle');
  if(st.area==='day'&&window.archivePlan){crumb([['day','Daily'],['day',window.archivePlan.longLabel(st.day)]]);window.archivePlan.viewDay(v,st.day).then(()=>queueMicrotask(()=>window.scrapFontApply?.()));return}
  const PF={proj:()=>window.archiveWork?.viewProjectPage,goalv:()=>window.archiveWork?.viewGoalPage,wcat:()=>window.archiveStory?.viewCatPage,word:()=>window.archiveStory?.viewWordPage,char:()=>window.archiveChars?.viewCharPage,rboard:()=>window.archiveRel?.viewBoardPage,person:()=>window.archivePeople?.viewPersonPage}[st.area]?.();
  if(PAGE[st.area]&&PF){const f=PF;f(v,st.item).then(()=>queueMicrotask(()=>window.scrapFontApply?.())).catch(err=>v.innerHTML=`<div class="warning">불러오지 못했습니다. ${esc(err.message)}</div>`);return}
  if(st.area==='home')drawHome(v);else drawSection(v,st.area);queueMicrotask(()=>window.scrapFontApply?.())}
 /* ── 이동 막대: 하단 탭 · 레일 · 사이드바 ── */
 const tab=document.createElement('nav');tab.className='nav-tabbar area-tabbar';tab.setAttribute('aria-label','영역 이동');
 tab.innerHTML=['scrap','records','work','story'].map(k=>`<button type="button" data-area="${k}" data-areatab="${k}"><b>${icon(k)}</b><span>${AREAS[k].name}</span></button>`).join('');
 const side=document.createElement('nav');side.className='area-side';side.setAttribute('aria-label','영역 이동');
 side.innerHTML=`<button type="button" class="area-side-home" data-area="home" data-areatab="home">${icon('home',20)}<span>Home</span></button>`+
  ['scrap','records','work','story'].map(k=>`<div class="area-side-g"><button type="button" class="area-side-a" data-area="${k}" data-areatab="${k}">${icon(k,20)}<span>${AREAS[k].name}</span></button>
  <div class="area-side-sub">${AREAS[k].sub.map(([s,n])=>`<button type="button" data-area="${k}/${s}" data-areasub="${k}/${s}">${esc(n)}</button>`).join('')}</div></div>`).join('');
 function syncNav(){const cur=PAGE[st.area]?PAGE[st.area][0]:st.area,sub=PAGE[st.area]?PAGE[st.area][1]:cur==='scrap'?route.platform:st.sub[cur];
  document.querySelectorAll('[data-areatab]').forEach(b=>{const on=b.dataset.areatab===cur;b.classList.toggle('on',on);b.setAttribute('aria-current',on?'page':'false')});
  document.querySelectorAll('[data-areasub]').forEach(b=>b.classList.toggle('on',b.dataset.areasub===cur+'/'+sub));
  const sideMode=matchMedia(SIDE).matches?'side':matchMedia(PHONE).matches?'':'rail';
  document.body.classList.toggle('area-mode-side',sideMode==='side');document.body.classList.toggle('area-mode-rail',sideMode==='rail');
  document.body.classList.toggle('area-on',true);syncFab?.()}
 const fab=document.createElement('button');fab.type='button';fab.className='area-fab';fab.setAttribute('aria-label','빠른 기록');fab.textContent='＋';
 fab.addEventListener('click',e=>{const sub=st.area==='records'?st.sub.records:st.area==='work'?st.sub.work:st.area==='story'?st.sub.story:'';
  if(window.archiveChars&&st.area==='story'&&sub==='characters'){window.archiveChars.charSheet(null);return}
  if(window.archiveRel&&st.area==='story'&&sub==='relations'){window.archiveRel.boardSheet(null);return}
  if(window.archivePeople&&st.area==='story'&&sub==='people'){window.archivePeople.personSheet(null);return}
  if(window.archiveRel&&st.area==='rboard'){window.archiveRel.addNodes(st.item);return}
  const S=window.archiveStory;if(S&&((st.area==='story'&&sub==='words')||st.area==='word')){S.wordSheet(null);return}if(S&&st.area==='wcat'){S.load().then(c=>{const k=c.cats.find(x=>x.id===st.item);S.wordSheet(null,{cat:k&&k.parentId?k.id:''})});return}const today=window.archivePlan?.ds?.();
  if(st.area==='work'&&sub==='schedule'&&window.archivePlan){window.archivePlan.taskSheet(null,today);return}
  if(st.area==='records'&&sub==='diary'&&window.archiveMemo){window.archiveMemo.open(null,'diary',{date:today});return}
  if(st.area==='day'&&window.archiveMemo){window.archiveMemo.open(null,'diary',{date:st.day});return}
  const W=window.archiveWork;if(W){if(st.area==='work'&&sub==='project'){W.projectSheet(null);return}if(st.area==='work'&&sub==='goal'){W.goalSheet(null);return}
   if(st.area==='proj'&&window.archivePlan){window.archivePlan.taskSheet(null,'',{projectId:st.item});return}if(st.area==='goalv'){W.projectSheet(null,{goalId:st.item,stay:true});return}}
  if(window.archiveMemo){window.archiveMemo.open(null,sub==='idea'?'idea':'memo')}});
 const syncFab=()=>{fab.hidden=!(window.archiveMemo&&(st.area==='home'||st.area==='day'||(st.area==='records'&&(['memo','idea'].includes(st.sub.records)||(st.sub.records==='diary'&&window.archivePlan)))||(st.area==='work'&&st.sub.work==='schedule'&&window.archivePlan)||(window.archiveWork&&(st.area==='proj'||st.area==='goalv'||(st.area==='work'&&['project','goal'].includes(st.sub.work))))||(window.archiveStory&&(st.area==='wcat'||st.area==='word'||(st.area==='story'&&st.sub.story==='words')))||(window.archiveChars&&st.area==='story'&&st.sub.story==='characters')||(window.archivePeople&&st.area==='story'&&st.sub.story==='people')||(window.archiveRel&&(st.area==='rboard'||(st.area==='story'&&st.sub.story==='relations')))))};
 window.archiveRefresh=()=>{if(st.area!=='scrap')render()};
 const start=()=>{document.body.append(tab,side,fab);syncNav();
  new MutationObserver(()=>{if(st.area==='scrap')decorateScrap();syncNav()}).observe($('view'),{childList:true});
  addEventListener('resize',syncNav);if(st.area!=='scrap')render()};
 if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',start);else start();
})();
''',
 'records.js': r'''/* areas-20261218 · memo-20261218: 새 기록 저장소 (메모·일기·아이디어·할 일·프로젝트·목표·단어)
   - 스크랩 저장소(personal-scrap-hub-v1)와 완전히 분리된 별도 저장소
   - 게스트 게시(스크랩만)에는 포함되지 않음 */
(()=>{
 if(window.SCRAP_GUEST_MODE)return;
 const NAME='personal-archive-records-v1',STORE='records',TYPES=['memo','diary','idea','task','project','goal','word','wcat','character','relation','person','pcat']; /* people-20261219: 실존 인물 · 인물 하위 분류 */ /* story-20261218: 단어·분류(+ 다음 단계 캐릭터·관계도) */
 let dbp=null;
 const open=()=>dbp||(dbp=new Promise((ok,no)=>{const r=indexedDB.open(NAME,1);
  r.onupgradeneeded=()=>{const d=r.result;if(!d.objectStoreNames.contains(STORE)){const s=d.createObjectStore(STORE,{keyPath:'id'});s.createIndex('type','type');s.createIndex('date','date')}};
  r.onsuccess=()=>ok(r.result);r.onerror=()=>{dbp=null;no(r.error)}}));
 const tx=async(mode,fn)=>{const d=await open();return new Promise((ok,no)=>{const t=d.transaction(STORE,mode),q=fn(t.objectStore(STORE));t.oncomplete=()=>ok(q?.result);t.onerror=()=>no(t.error)})};
 const valid=r=>r&&typeof r.id==='string'&&r.id&&TYPES.includes(r.type);
 /* memo-20261218: 스크랩과 같은 방식으로 저장 — Google Drive 동기화(sync.js)가 있으면 그 사본에, 없으면 이 기기 저장소에 */
 const S=()=>window.scrapSync;
 /* Drive 사본(로그인 또는 마지막 사본)이 있을 때만 그 사본에 저장 — 순수 로컬 사용자는 이 기기 저장소 사용 */
 const viaSync=async()=>{const s=S();try{return !!(s?.put&&(s.active||await s.hasOfflineCache?.()))}catch{return false}};
 const readAll=async()=>{const s=S();
  if(s?.getAll){try{return (await s.getAll('records'))||[]}catch(e){if(s.active)throw e}}
  const cached=await s?.offlineGetAll?.('records').catch?.(()=>null);
  return cached??((await tx('readonly',st=>st.getAll()))||[])};
 window.archiveRecords={
  types:TYPES,
  all:async type=>(await readAll()).filter(r=>!r.deletedAt&&(!type||r.type===type)),
  allRaw:readAll,
  put:async rec=>{if(!valid(rec))throw Error('기록 형식이 올바르지 않습니다.');const now=new Date().toISOString();const r={...rec,createdAt:rec.createdAt||now,updatedAt:now};
   if(await viaSync())await S().put('records',r);else await tx('readwrite',st=>st.put(r));return r},
  remove:async id=>{if(await viaSync())return S().del('records',id);return tx('readwrite',st=>st.delete(id))},
  count:async type=>(await window.archiveRecords.all(type)).length,
  importMany:async list=>{const ok=(list||[]).filter(valid);
   if(await viaSync()){for(const r of ok)await S().put('records',r)}else if(ok.length)await tx('readwrite',st=>{let q;ok.forEach(r=>q=st.put(r));return q});return ok.length}
 };
})();
''',
}
for name, body in FILES.items():
    p = pathlib.Path(name)
    if not p.exists() or p.read_text(encoding='utf-8') != body:
        p.write_text(body, encoding='utf-8'); changed.append(name)

s0 = s
REPL = [
 ('<script src="./areas.js?v=rel-20261219"></script>', f'<link rel="stylesheet" href="./people.css?v={MARK}"><script src="./people.js?v={MARK}"></script><script src="./areas.js?v={MARK}"></script>'),
 ('<script src="./records.js?v=story-20261218"></script>', f'<script src="./records.js?v={MARK}"></script>'),
]
for old, new in REPL:
    if new in s: continue
    assert s.count(old) == 1, f'index.html에서 연결 위치를 찾지 못했습니다: {old} — 중단합니다.'
    s = s.replace(old, new)
if s != s0:
    shutil.copy(idx, f'index.html.before-people-{stamp}.bak')
    idx.write_text(s, encoding='utf-8'); changed.append('index.html')

assert hashlib.md5(guest.read_bytes()).hexdigest() == g_md5, '게스트 화면 파일이 바뀌었습니다. 중단합니다.'
print('변경된 파일:', ', '.join(changed) if changed else '없음 (이미 적용됨)')
print('게스트 화면(guest-app.html): 변경 없음')
