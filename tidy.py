# 웹사이트 개선 · People 다듬기 (tidy-20261220)
# 1) 같은 제목 블록을 붙여 넣을 때 '바꾸기 / 따로 추가' 선택 (인물 페이지 · 편집 창) — 따로 추가는 '제목 2'로 새 블록
# 2) 블록 순서 바꾸기(↑ ↓) · 모두 펼치기 / 모두 접기
# 3) People 목록 정렬 — 이름순 · 최근 수정순 · 분야별 묶음 (고른 정렬 기억)
# 4) 기본 정보 표 속 소제목 줄('이름' 등)이 앞 항목 내용에 붙지 않게 건너뜀
# ※ 바뀌는 파일: people.js · people.css · index.html / 게스트 화면(guest-app.html) 수정 없음 · 기존 기록 그대로
# 사용: 사이트 폴더에서 python3 tidy.py  (여러 번 실행해도 결과 같음)
# 되돌리기: 만들어진 .bak 파일로 index.html 복원, people.js · people.css는 이전 버전으로
import pathlib, shutil, sys, datetime, hashlib

MARK = 'tidy-20261220'
idx, guest = pathlib.Path('index.html'), pathlib.Path('guest-app.html')
for f in (idx, guest, pathlib.Path('areas.js'), pathlib.Path('records.js'), pathlib.Path('chars.js'), pathlib.Path('story.js')):
    if not f.exists(): sys.exit(f'{f}을(를) 찾지 못했습니다. 사이트 폴더(sns-data)에서 실행해 주세요. 중단합니다.')
s = idx.read_text(encoding='utf-8')
g_md5 = hashlib.md5(guest.read_bytes()).hexdigest()
stamp = datetime.datetime.now().strftime('%Y%m%d-%H%M%S')
changed = []
if 'people.js?v=ph-20261220' not in s and 'people.js?v=tidy-20261220' not in s:
    sys.exit('index.html에 표 붙여넣기 안내 문구(phtext) 적용 내용이 없습니다. main 최신 내용에서 브랜치를 만들었는지 확인해 주세요. 중단합니다.')

FILES = {
 'people.js': r'''/* people-20261219: Story 영역 4단계 — People(실존 인물 참고 카드)
   - 분야 6개(역사 · 예술·연예 · 스포츠 · 과학·기술 · 기업·경제 · 기타) + 분야마다 하위 분류를 직접 만들기
   - 문서 링크 저장(나무위키 · 위키백과) · 나무위키 문서 내용 붙여넣기 → 목차마다 블록으로 정리(blocks-20261219)
     · 한 번에 전체를 붙여도, 목차 하나씩 붙여도 됨 · 같은 제목 블록은 새 내용으로 바뀜 · '[편집]'·각주 번호는 뺌
     · 내용이 30자(공백 제외)를 넘으면 '[인물명 블록 제목]' 토글로 접어 둠 · 맨 위 프로필 표는 기본 정보로
   - 다듬기(tidy-20261220): 같은 제목 블록 붙일 때 '바꾸기 / 따로 추가' · 블록 순서 바꾸기 · 모두 펼치기/접기 · 목록 정렬(이름 · 최근 수정 · 분야별) · 표 속 소제목 줄 건너뛰기
   - 기본 정보 표 붙여넣기(info-20261219): '항목(탭)내용' 줄 → 왼쪽은 항목, 오른쪽은 내용 칸 · 각주 번호 제외 · 같은 항목은 새 내용으로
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
 const KINDS=['성격','말투','일화','참고 포인트','키워드','기타']; /* kw-20261219: 키워드(해시태그) — 기타 앞 */
 const KW='키워드';
 const kwList=t=>[...new Set(String(t||'').split(/[\s,，、#]+/).map(x=>x.trim().slice(0,20)).filter(Boolean))];
 const kwText=t=>kwList(t).map(x=>'#'+x).join(' ');
 const fmtNote=(kind,t)=>kind===KW?kwText(t):String(t||'').trim();
 const kwOf=p=>[...new Set([...(p.tags||[]),...(p.notes||[]).filter(n=>n.kind===KW).flatMap(n=>kwList(n.text))])];
 const notePH=k=>k===KW?'키워드를 쉼표나 띄어쓰기로 구분 (예: 리더, 고독)':'생각날 때마다 바로 적기 (성격 · 말투 · 일화 · 참고 포인트)';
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
 const textOf=p=>[p.alias,p.desc,p.summary,(p.info||[]).map(i=>i.k+' '+i.v).join(' '),(p.timeline||[]).map(t=>t.when+' '+t.text).join(' '),(p.notes||[]).map(n=>n.kind+' '+n.text).join(' '),(p.blocks||[]).map(b=>b.title+' '+b.text).join(' '),(p.tags||[]).join(' '),subName(p.sub),fieldName(p.field)].filter(Boolean).join(' ');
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
 /* 목차 블록 정리 */
 const FOOT=/\[(?:\d+|[A-Za-z]|주\s*\d+|각주\s*\d+)\]/g;
 const HRE=/^(\d+(?:\.\d+)*)\.\s*(.{1,40}?)\s*(\[\s*편집\s*\])?\s*$/;
 const normT=t=>String(t||'').replace(/\s+/g,'');
 function parseDoc(text,fallback){
  const raw=String(text||'').replace(/\r/g,'').split('\n').map(l=>l.replace(/\u00a0/g,' ').replace(FOOT,'').replace(/[ \t]+$/,'').trim());
  const hasEdit=raw.some(l=>/\[\s*편집\s*\]/.test(l));
  const heads=[];
  raw.forEach((l,i)=>{const m=HRE.exec(l);if(!m)return;const title=m[2].trim();if(!title||(/[.!?。]$/.test(title)&&!m[3]))return;
   if(hasEdit&&!m[3]){let nx='';for(let j=i+1;j<raw.length;j++)if(raw[j]){nx=raw[j];break}if(!/^\[\s*편집\s*\]$/.test(nx))return}
   heads.push({i,no:m[1],title})});
  const body=(a,b)=>{const paras=[];let cur=[];for(let x=a;x<b;x++){const l=raw[x].replace(/\[\s*편집\s*\]/g,'').trim();if(!l){if(cur.length){paras.push(cur.join('\n'));cur=[]}continue}if(PNOISE.test(l))continue;cur.push(l)}if(cur.length)paras.push(cur.join('\n'));return paras.join('\n\n')};
  const out={name:'',alias:'',info:[],blocks:[]};
  const pre=heads.length?raw.slice(0,heads[0].i).join('\n'):raw.join('\n');
  const pp=parsePerson(pre);if(tabLines(pre)>=2){pp.info=parseInfo(pre)}
  if(heads.length){out.name=pp.name;out.alias=pp.alias;out.info=pp.info;
   heads.forEach((h,k)=>{const t=body(h.i+1,k+1<heads.length?heads[k+1].i:raw.length);if(t)out.blocks.push({no:h.no,title:h.title,text:t})})}
  else if(pp.info.length>=2){out.name=pp.name;out.alias=pp.alias;out.info=pp.info}
  else{const t=body(0,raw.length);if(t)out.blocks.push({no:'',title:String(fallback||'').trim()||'메모',text:t})}
  return out}
 /* 기본 정보 표: '항목<탭>내용' (탭이 없으면 '항목: 내용' · '항목  내용'(공백 2칸 이상) · 알려진 항목 이름) */
 const tabLines=t=>(String(t||'').match(/^[^\t\n]{1,24}\t+\S/mg)||[]).length;
 const IHEADS=new Set(['이름','정보','기본 정보','인물 정보','신상 정보','신상정보','기타 정보','가족 관계','가족 정보','학력 정보','경력 정보','신체 정보','활동 정보','방송 정보','소속 정보','개인 정보','프로필']);
 function parseInfo(text){
  const lines=String(text||'').replace(/\r/g,'').split('\n').map(l=>l.replace(/\u00a0/g,' ').replace(FOOT,'').replace(/[ \t]+$/,''));
  const tab=tabLines(text)>0,out=[];let last=null;
  for(const l0 of lines){const l=l0.trim();if(!l||PNOISE.test(l)||/^\[\s*편집\s*\]$/.test(l))continue;if((HEAD.test(l)||IHEADS.has(l.replace(/\s+/g,' ')))&&!/\t/.test(l0)){last=null;continue}
   let m=tab?/^([^\t]{1,24}?)\s*\t+\s*(.+)$/.exec(l0.replace(/^\s+/,'')):(/^([^:：]{1,20}?)\s*[:：]\s*(.+)$/.exec(l)||/^(\S(?:.{0,18}?\S)?)\s{2,}(\S.*)$/.exec(l));
   if(m){const k=m[1].trim(),v=m[2].replace(/\s*\t+\s*/g,' · ').trim();if(!k||!v)continue;const ex=out.find(x=>x.k===k);if(ex){ex.v=v;last=ex}else{last={k,v};out.push(last)}continue}
   if(last&&l.length<=60&&!/(다|요)\.$/.test(l))last.v+=' · '+l}
  if(out.length)return out;
  return parsePerson(text).info}
 const mergeInfo=(old,add)=>{const res=(old||[]).map(i=>({...i}));add.forEach(n=>{const ex=res.find(i=>i.k===n.k);if(ex)ex.v=n.v;else res.push({...n})});return res};
 const infoDl=p=>`<dl class="ppl-dl">${(p.info||[]).map(i=>`<div class="wdl"><dt>${esc(i.k)}</dt><dd>${esc(i.v)}</dd></div>`).join('')}</dl>`;
 const uniqTitle=(res,t)=>{let k=2;while(res.some(b=>normT(b.title)===normT(`${t} ${k}`)))k++;return `${t} ${k}`};
 const mergeBlocks=(old,add,modes={})=>{const res=(old||[]).map(b=>({...b}));add.forEach(n=>{const ex=res.find(b=>normT(b.title)===normT(n.title));
  if(ex&&modes[normT(n.title)]==='add')res.push({id:uid(),...n,no:'',title:uniqTitle(res,n.title)});else if(ex){ex.text=n.text;if(n.no)ex.no=n.no}else res.push({id:uid(),...n})});return res};
 const conflictsOf=(old,add)=>add.filter(n=>(old||[]).some(b=>normT(b.title)===normT(n.title)));
 const noKey=no=>String(no||'').split('.').map(x=>String(x).padStart(4,'0')).join('.');
 const hasOrd=b=>Number.isFinite(b?.ord);
 const sortBlocks=l=>[...(l||[])].map((b,i)=>({b,i})).sort((x,y)=>{const ox=hasOrd(x.b),oy=hasOrd(y.b);if(ox||oy)return ox&&oy?x.b.ord-y.b.ord||x.i-y.i:ox?-1:1;return (x.b.no?0:1)-(y.b.no?0:1)||noKey(x.b.no).localeCompare(noKey(y.b.no))||x.i-y.i}).map(x=>x.b);
 const longText=t=>String(t||'').replace(/\s/g,'').length>30;
 const paras=t=>String(t||'').split(/\n{2,}/).map(x=>`<p>${esc(x).replace(/\n/g,'<br>')}</p>`).join('');
 const blockHtml=(p,b,del,i=0,n=1)=>`<div class="panel ppl-blk" data-blkid="${esc(b.id)}"><div class="ppl-blk-h"><h5>${esc(b.title)}</h5>${del?`<span class="ppl-blk-a">${n>1?`<button type="button" data-pblk-mv="${esc(b.id)}" data-dir="-1" ${i===0?'disabled':''} aria-label="위로">↑</button><button type="button" data-pblk-mv="${esc(b.id)}" data-dir="1" ${i===n-1?'disabled':''} aria-label="아래로">↓</button>`:''}<button type="button" class="cwc-x" data-pblk-del="${esc(b.id)}" aria-label="블록 삭제">×</button></span>`:''}</div>
   ${longText(b.text)?`<details class="ppl-tg"><summary>[${esc(p.name)} ${esc(b.title)}]</summary><div class="ppl-blk-x">${paras(b.text)}</div></details>`:`<div class="ppl-blk-x">${paras(b.text)}</div>`}</div>`;
 /* ── 위키백과 요약(공개 API · 브라우저에서 바로) ── */
 async function wikiSummary(title){
  const u='https://ko.wikipedia.org/w/api.php?action=query&format=json&origin=*&redirects=1&prop=extracts%7Cdescription&exintro=1&explaintext=1&titles='+encodeURIComponent(title);
  const r=await fetch(u);if(!r.ok)throw Error('HTTP '+r.status);const j=await r.json();const pg=Object.values(j?.query?.pages||{})[0];
  if(!pg||pg.missing!==undefined||!pg.extract)return null;
  return {title:pg.title,text:String(pg.extract).replace(/\s+\n/g,'\n').trim(),desc:pg.description||''}}
 /* ── 목록 ── */
 const ui={q:'',field:'',sub:'',sort:(()=>{try{return localStorage.getItem('ppl-sort')||'name'}catch{return 'name'}})()};
 const SORTS=[['name','이름순'],['recent','최근 수정순'],['field','분야별']];
 const match=(p,q)=>{if(ui.field&&p.field!==ui.field)return false;if(ui.sub&&p.sub!==ui.sub)return false;if(!q)return true;const hay=[p.name,textOf(p)].join(' ').toLowerCase();return q.toLowerCase().split(/\s+/).every(t=>hay.includes(t))};
 const card=p=>{const nN=(p.notes||[]).length,nC=(p.chars||[]).filter(id=>cache.chars.some(c=>c.id===id)).length;
  return `<button type="button" class="panel ppl-card" data-person-open="${esc(p.id)}">${initial(p)}<span class="ppl-cb"><b>${esc(p.name||'이름 없음')}${p.alias?` <em>${esc(p.alias)}</em>`:''}</b><span>${[fieldName(p.field),subName(p.sub),roleOf(p),years(p)].filter(Boolean).map(esc).join(' · ')||'분야 미정'}</span><em>${[(p.blocks||[]).length?`블록 ${p.blocks.length}`:'',`메모 ${nN}`,nC?`참고 캐릭터 ${nC}`:'',...(p.refs||[]).map(r=>REFN[r.k]||'링크')].filter(Boolean).join(' · ')}</em></span></button>`};
 async function viewPeople(v){await load();
  v.insertAdjacentHTML('beforeend',`<div class="memo-tools"><input id="pplQ" type="search" placeholder="이름 · 직업 · 메모 검색" value="${esc(ui.q)}" autocomplete="off"><button type="button" class="btn primary" data-person-new>＋ 인물</button></div><div id="pplBody"></div>`);
  const body=v.querySelector('#pplBody');
  const draw=()=>{const byName=(a,b)=>String(a.name).localeCompare(String(b.name),'ko');const ps=cache.people.filter(p=>match(p,ui.q.trim())).sort(ui.sort==='recent'?(a,b)=>String(b.updatedAt||'').localeCompare(String(a.updatedAt||''))||byName(a,b):byName);
   const listHtml=()=>{if(ui.sort!=='field'||ui.field)return ps.map(card).join('');return [...FIELDS,['','분야 미정']].map(([k,n])=>{const g=ps.filter(p=>(p.field||'')===k);return g.length?`<div class="ppl-group"><h5 class="ppl-group-h">${esc(n)} <span>${g.length}</span></h5>${g.map(card).join('')}</div>`:''}).join('')};
   const cnt=f=>cache.people.filter(p=>p.field===f).length;
   const subs=ui.field?subsOf(ui.field):[];
   body.innerHTML=`<div class="plan-chips ppl-fields"><button type="button" data-pf="" class="${ui.field?'':'on'}">전체 ${cache.people.length}</button>${FIELDS.map(([k,n])=>`<button type="button" data-pf="${k}" class="${ui.field===k?'on':''}">${esc(n)}${cnt(k)?` ${cnt(k)}`:''}</button>`).join('')}</div>
    ${ui.field?`<div class="ppl-subs"><span class="ppl-subs-l">${esc(fieldName(ui.field))} 하위 분류</span><div class="plan-chips"><button type="button" data-ps="" class="${ui.sub?'':'on'}">전체</button>${subs.map(c=>`<button type="button" data-ps="${esc(c.id)}" class="${ui.sub===c.id?'on':''}">${esc(c.name)} ${cache.people.filter(p=>p.sub===c.id).length}</button>`).join('')}<button type="button" class="ppl-subadd" data-pcat-new="${esc(ui.field)}">＋ 하위 분류</button></div>
     ${ui.sub?`<div class="ppl-suba"><button type="button" class="btn" data-pcat-rename="${esc(ui.sub)}">✎ 이름 바꾸기</button><button type="button" class="btn wdel" data-pcat-del="${esc(ui.sub)}">🗑 하위 분류 삭제</button></div>`:''}</div>`:''}
    <div class="ppl-listh"><h4 class="memo-h">인물 <span>${ps.length}</span></h4><div class="ppl-sort" role="group" aria-label="정렬">${SORTS.map(([k,n])=>`<button type="button" data-psort="${k}" class="${ui.sort===k?'on':''}">${esc(n)}</button>`).join('')}</div></div>${ps.length?listHtml():`<div class="panel area-empty"><b>${cache.people.length?'조건에 맞는 인물이 없습니다':'아직 등록한 인물이 없습니다'}</b><p>＋ 인물로 나무위키 · 위키백과 링크를 붙이고, 문서 내용을 붙여 넣으면 기본 정보와 연표가 정리됩니다.</p></div>`}`};
  draw();const inp=v.querySelector('#pplQ');inp.addEventListener('input',()=>{ui.q=inp.value;draw()})}
 /* ── 인물 페이지 ── */
 let noteKind='성격',accOpen=false,pending=null;
 function drawConf(){const box=document.getElementById('pblkPaste');if(!box||!pending)return;const pp=cache.people.find(x=>x.id===pending.pid);const cf=conflictsOf(pp?.blocks,pending.r.blocks);
  box.innerHTML=`<div class="panel ppl-bpaste ppl-conf"><b>같은 제목 블록이 이미 있습니다 — 블록마다 고르세요</b>${cf.map(n=>{const k=normT(n.title),add=pending.modes[k]==='add';return `<div class="ppl-conf-r"><span>▤ ${esc(n.title)}</span><span class="ppl-seg"><button type="button" data-pconf-m="replace" data-k="${esc(k)}" class="${add?'':'on'}">바꾸기</button><button type="button" data-pconf-m="add" data-k="${esc(k)}" class="${add?'on':''}">따로 추가</button></span></div>`}).join('')}
   <p class="ppl-cap">'바꾸기'는 기존 블록 내용을 새 내용으로 바꾸고, '따로 추가'는 '제목 2'처럼 새 블록으로 넣습니다.${pending.r.blocks.length>cf.length?` 겹치지 않는 블록 ${pending.r.blocks.length-cf.length}개는 그대로 추가됩니다.`:''}</p>
   <div class="wpaste-a"><button type="button" class="btn primary" data-pconf-ok>넣기</button><button type="button" class="btn" data-pconf-back>다시 붙여넣기</button></div></div>`}
 async function viewPersonPage(v,id){await load();const p=cache.people.find(x=>x.id===id);
  if(!p){window.archiveCrumb?.([['story','Story'],['story/people','People'],['','찾을 수 없음']]);v.innerHTML='<div class="panel area-empty"><b>인물을 찾지 못했습니다</b><p>삭제되었거나 다른 기기에서 아직 동기화되지 않았습니다.</p><button type="button" class="btn" data-area="story/people">People로</button></div>';return}
  window.archiveCrumb?.([['story','Story'],['story/people','People'],['',p.name||'인물']]);
  const tl=[...(p.timeline||[])].sort((a,b)=>String(a.when).localeCompare(String(b.when),'ko',{numeric:true}));
  const notes=[...(p.notes||[])].sort((a,b)=>String(a.at).localeCompare(String(b.at)));
  const chars=(p.chars||[]).map(id=>cache.chars.find(c=>c.id===id)).filter(Boolean);
  const auto=p.refs?.length?'<span class="ppl-auto">링크 정리</span>':'';
  v.innerHTML=`<div class="wpage-h"><div>${p.field?`<span class="wst big">${esc([fieldName(p.field),subName(p.sub)].filter(Boolean).join(' · '))}</span>`:''}<h2 class="wterm">${esc(p.name)}${p.alias?` <small>${esc(p.alias)}</small>`:''}</h2>${p.desc?`<h3>${esc(p.desc)}</h3>`:''}
   <div class="ppl-src">${(p.refs||[]).map(r=>`<a class="ppl-chip ${r.k}" href="${esc(r.url)}" target="_blank" rel="noopener noreferrer">🔗 ${esc(REFN[r.k]||'링크')}${r.d?' · '+esc(r.d)+' 확인':''} ↗</a>`).join('')}${kwOf(p).map(t=>`<span class="ppl-tag">#${esc(t)}</span>`).join('')}</div></div>
   <div class="wpage-btns"><button type="button" class="btn" data-person-edit="${esc(p.id)}">편집</button><button type="button" class="btn wdel" data-person-del="${esc(p.id)}">삭제</button></div></div>
   <div class="ppl-grid"><div>
   ${p.summary?`<section class="pday-sec"><div class="pday-h"><h4>개요 ${auto}</h4></div><div class="panel ppl-sum">${esc(p.summary).replace(/\n/g,'<br>')}</div></section>`:''}
   <section class="pday-sec"><div class="pday-h"><h4>문서 블록 <span>${(p.blocks||[]).length}</span></h4><span class="ppl-hbtns">${(p.blocks||[]).some(b=>longText(b.text))?'<button type="button" class="btn" data-pblk-all>모두 펼치기</button>':''}<button type="button" class="btn" data-pblk-open="${esc(p.id)}">📋 목차 붙여넣기</button></span></div>
    <div id="pblkPaste"></div>
    ${sortBlocks(p.blocks).map((b,i,a)=>blockHtml(p,b,true,i,a.length)).join('')||'<p class="pday-none">나무위키 문서를 목차째 붙여 넣으면 목차마다 블록이 생깁니다. 목차 하나씩 붙여도 됩니다.</p>'}</section>
   <section class="pday-sec"><div class="pday-h"><h4>기본 정보 <span>${(p.info||[]).length}</span></h4><button type="button" class="btn" data-pinfo-open="${esc(p.id)}">📋 표 붙여넣기</button></div>
    <div id="pinfoPaste"></div>
    ${(p.info||[]).length?`<button type="button" class="panel ppl-ithumb-b" data-pinfo-zoom aria-label="기본 정보 크게 보기"><span class="ppl-ithumb"><span class="ppl-ithumb-in">${infoDl(p)}</span></span><span class="ppl-ithumb-t"><b>기본 정보 ${p.info.length}개</b><span>${esc(p.info.slice(0,2).map(i=>i.k+' '+i.v).join(' · '))}</span><em>눌러서 크게 보기</em></span></button>`:''}
    <div class="panel ppl-info ${(p.info||[]).length?'has':''}">${(p.info||[]).length?infoDl(p):'<p class="pday-none">나무위키 프로필 표를 \'📋 표 붙여넣기\'로 붙이면 왼쪽은 항목, 오른쪽은 내용으로 들어갑니다.</p>'}</div></section>
   <section class="pday-sec"><div class="pday-h"><h4>주요 연표 <span>${tl.length}</span></h4></div>
    <div class="panel ppl-tl">${tl.map(t=>`<div class="ppl-tr"><b>${esc(t.when||'—')}</b><span>${esc(t.text)}</span><button type="button" class="cwc-x" data-ptl-del="${esc(t.id)}" aria-label="삭제">×</button></div>`).join('')||'<p class="pday-none">연도와 사건을 순서대로 적어 보세요.</p>'}
    <div class="ctl-add"><input id="ptlWhen" class="wline" placeholder="연도 (예: 1592)" maxlength="20"><input id="ptlText" class="wline" placeholder="사건 · 내용 (Enter)" maxlength="200"><button type="button" class="btn" data-ptl-add="${esc(p.id)}">추가</button></div></div></section>
   </div><div>
   <section class="pday-sec"><div class="pday-h"><h4>내가 추가한 내용 <span>${notes.length}</span></h4></div>
    ${notes.map(n=>`<div class="ppl-note ${n.kind===KW?'kw':''}"><span class="ppl-mine">${esc(n.kind||'기타')}</span>${n.kind===KW?kwList(n.text).map(x=>`<span class="ppl-tag">#${esc(x)}</span>`).join(' '):esc(n.text).replace(/\n/g,'<br>')}<small>${esc(String(n.at||'').slice(5,10))} 추가</small><span class="ppl-note-a"><button type="button" data-pnote-edit="${esc(n.id)}" aria-label="고치기">✎</button><button type="button" data-pnote-del="${esc(n.id)}" aria-label="삭제">🗑</button></span></div>`).join('')}
    <div class="panel ppl-noteadd"><div class="plan-chips">${KINDS.map(k=>`<button type="button" data-pnk="${esc(k)}" class="${noteKind===k?'on':''}">${esc(k)}</button>`).join('')}</div><textarea id="pnoteIn" class="wta" rows="2" placeholder="${esc(notePH(noteKind))}"></textarea><button type="button" class="btn primary" data-pnote-add="${esc(p.id)}">추가</button></div></section>
   <section class="pday-sec ppl-catsec"><details class="panel ppl-acc" ${accOpen?'open':''}><summary><b>분류</b><span class="ppl-acc-v">${p.field?esc([fieldName(p.field),subName(p.sub)].filter(Boolean).join(' › ')):'선택 안 함'}</span></summary>
    <div class="ppl-acc-b"><div class="ppl-acc-l">분야</div><div class="plan-chips">${FIELDS.map(([k,n])=>`<button type="button" data-pfield-set="${k}" class="${p.field===k?'on':''}">${esc(n)}</button>`).join('')}</div>
    ${p.field?`<div class="ppl-acc-l">${esc(fieldName(p.field))} 하위 분류${subsOf(p.field).length?'':' <small>(아직 없음)</small>'}</div><div class="plan-chips">${subsOf(p.field).length?`<button type="button" data-psub-set="" class="${p.sub?'':'on'}">선택 안 함</button>`:''}${subsOf(p.field).map(c=>`<button type="button" data-psub-set="${esc(c.id)}" class="${p.sub===c.id?'on':''}">${esc(c.name)}</button>`).join('')}<button type="button" class="ppl-subadd" data-psub-new="${esc(p.field)}">＋ 새 하위 분류</button></div>`:'<p class="ppl-cap">분야를 고르면 하위 분류가 나타납니다.</p>'}
    </div></details></section>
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
  let pasteOpen=false,ipasteOpen=false,parsed=null,pick=new Set(),pmode={},base=null,noteText='',noteK='성격',wikiBusy=false,ptitle='';
  const wrap=document.createElement('div');wrap.className='memo-sheet plan-sheet ppl-sheet';wrap.setAttribute('role','dialog');wrap.setAttribute('aria-modal','true');document.body.append(wrap);document.body.classList.add('memo-open');
  const close=()=>{wrap.remove();document.body.classList.remove('memo-open')};
  const q=s=>wrap.querySelector(`[data-x="${s}"]`);
  const keep=()=>{if(!q('name'))return;const v=s=>q(s)?.value??'';p.name=v('name').trim();p.alias=v('alias').trim();url=v('url').trim();p.summary=v('summary');p.desc=v('desc').trim();p.tags=list(v('tags'));noteText=v('note');if(q('ptitle'))ptitle=v('ptitle');
   p.info=[...wrap.querySelectorAll('[data-info]')].map(r=>({k:r.querySelector('[data-ik]').value.trim(),v:r.querySelector('[data-iv]').value.trim()})).filter(i=>i.k||i.v);
   {const rows=[...wrap.querySelectorAll('[data-blk]')],had=rows.some(r=>r.dataset.ord!=='');p.blocks=rows.map(r=>({id:r.dataset.blk,no:r.dataset.no||'',title:r.querySelector('[data-bt]').value.trim(),text:r.querySelector('[data-bx]').value.replace(/\s+$/,'')})).filter(b=>b.title||b.text).map((b,i)=>({...b,title:b.title||'메모',...(had?{ord:i}:{})}))}
   p.timeline=[...wrap.querySelectorAll('[data-tlr]')].map(r=>({id:r.dataset.tlr,when:r.querySelector('[data-tw]').value.trim(),text:r.querySelector('[data-tt]').value.trim()})).filter(t=>t.when||t.text)};
  const applyParsed=()=>{if(!parsed||!base)return;p.info=base.info.map(i=>({...i}));
   parsed.info.forEach(i=>{if(!pick.has('i:'+i.k))return;const ex=p.info.find(x=>x.k===i.k);if(ex)ex.v=i.v;else p.info.push({...i})});
   p.blocks=mergeBlocks(base.blocks,parsed.blocks.filter(b=>pick.has('b:'+b.title)),pmode)};
  const parsedHtml=()=>{if(!parsed)return '';const items=[...parsed.blocks.map(b=>['b:'+b.title,'▤ '+b.title]),...parsed.info.map(i=>['i:'+i.k,i.k])];
   return `<div class="wparsed"><b>✨ 문서 내용으로 정리했습니다</b><span>${items.length?`목차 블록 ${parsed.blocks.length}개${parsed.info.length?` · 기본 정보 ${parsed.info.length}개`:''} — 넣을 항목을 고르세요 (누르면 빠짐)`:'정리할 내용을 찾지 못했습니다.'}</span>${items.length?`<div class="ppl-chk">${items.map(([k,n])=>`<button type="button" data-x="pick" data-v="${esc(k)}" class="${pick.has(k)?'on':''}">${esc(n)}</button>`).join('')}</div>`:''}${confHtml()}</div>`};
  const confHtml=()=>{const cf=conflictsOf(base?.blocks,parsed.blocks).filter(b=>pick.has('b:'+b.title));if(!cf.length)return '';
   return `<div class="ppl-conf"><b>같은 제목 블록이 이미 있습니다</b>${cf.map(b=>{const k=normT(b.title),add=pmode[k]==='add';return `<div class="ppl-conf-r"><span>▤ ${esc(b.title)}</span><span class="ppl-seg"><button type="button" data-x="pmode" data-v="${esc(k)}" data-m="replace" class="${add?'':'on'}">바꾸기</button><button type="button" data-x="pmode" data-v="${esc(k)}" data-m="add" class="${add?'on':''}">따로 추가</button></span></div>`}).join('')}</div>`};
  const ch=(x,opts,cur,multi)=>`<div class="plan-chips">${opts.map(([k,n])=>{const on=multi?(cur||[]).includes(k):String(cur??'')===String(k);return `<button type="button" data-x="${x}" data-v="${esc(k)}" class="${on?'on':''}">${esc(n)}</button>`}).join('')}</div>`;
  const draw=()=>{const nameT=(p.name||'').trim();const namu=refKind(url)==='namu'?url:nameT?namuUrl(nameT):'';
   wrap.innerHTML=`<div class="memo-panel plan-panel">
   <div class="memo-top"><button type="button" class="memo-x" data-x="close" aria-label="닫기">✕</button><span class="memo-kind">실존 인물</span><span class="memo-state"></span>${isNew?'':'<button type="button" class="memo-ic danger wdel-top" data-x="del" aria-label="인물 삭제">🗑 삭제</button>'}</div>
   <div class="wsec-1"><div class="wsec-h"><b>1 · 링크로 가져오기</b><span>나무위키 · 위키백과 주소</span></div>
    <input class="memo-title" data-x="name" placeholder="이름" maxlength="60" value="${esc(p.name)}" autocomplete="off">
    <div class="wgrid2"><div class="plan-field"><label>한자 · 영문</label><input class="wline" data-x="alias" value="${esc(p.alias)}" placeholder="예: 李舜臣"></div><div class="plan-field"><label>한 줄 소개</label><input class="wline" data-x="desc" value="${esc(p.desc)}" placeholder="예: 조선 중기의 무신"></div></div>
    <div class="plan-field"><label>문서 링크</label><input class="wline" data-x="url" type="url" inputmode="url" value="${esc(url)}" placeholder="https://namu.wiki/w/…  또는  https://ko.wikipedia.org/wiki/…"></div>
    <div class="ppl-src">${namu?`<a class="ppl-chip b" data-x="namu" href="${esc(namu)}" target="_blank" rel="noopener noreferrer">나무위키에서 열기 ↗</a>`:'<span class="ppl-chip b off">이름을 적으면 나무위키를 열 수 있습니다</span>'}<button type="button" class="ppl-chip b" data-x="wiki" ${wikiBusy?'disabled':''}>${wikiBusy?'가져오는 중…':'위키백과 요약 가져오기'}</button></div>
    <p class="ppl-cap">나무위키는 링크만 저장됩니다. 문서 내용을 아래에 붙여 넣으면 목차마다 블록으로 정리됩니다. 전체를 한 번에 붙여도, 목차 하나씩 붙여도 됩니다.</p>
    <div class="wpaste">${pasteOpen?`<textarea class="wta" data-x-paste rows="5" placeholder="나무위키 문서를 목차째 복사해 붙여 넣으세요. (예: 1. 개요 [편집] …)"></textarea><input class="wline" data-x="ptitle" value="${esc(ptitle)}" placeholder="목차 번호 · 제목 없이 내용만 붙일 때: 블록 제목"><div class="wpaste-a"><button type="button" class="btn primary" data-x="pasteapply">정리해서 채우기</button><button type="button" class="btn" data-x="pasteclose">닫기</button></div>`:`<button type="button" class="wpaste-btn" data-x="pasteopen">📋 문서 내용 붙여넣기 → 자동 정리</button>`}</div>
    ${parsedHtml()}
    <div class="plan-field"><label>분야</label>${ch('field',FIELDS,p.field)}</div>
    ${p.field?`<div class="plan-field"><label>${esc(fieldName(p.field))} 하위 분류 <small>(선택)</small></label><div class="plan-chips">${subsOf(p.field).map(c=>`<button type="button" data-x="sub" data-v="${esc(c.id)}" class="${p.sub===c.id?'on':''}">${esc(c.name)}</button>`).join('')}<button type="button" class="ppl-subadd" data-x="subnew">＋ 새 하위 분류</button></div></div>`:''}
    <div class="plan-field"><label>개요</label><textarea class="wta" data-x="summary" rows="3" placeholder="문서 개요 · 위키백과 요약이 여기에 들어갑니다">${esc(p.summary)}</textarea></div>
    <div class="plan-field"><label>문서 블록 <small>(목차마다 · 30자가 넘으면 페이지에서 토글로 접힘)</small></label><div class="ppl-rows">${sortBlocks(p.blocks).map(b=>`<div class="ppl-brow" data-blk="${esc(b.id||uid())}" data-no="${esc(b.no||'')}" data-ord="${hasOrd(b)?b.ord:''}"><div class="ppl-brow-h">${b.no?`<span class="ppl-bno">${esc(b.no)}</span>`:''}<input class="wline" data-bt value="${esc(b.title)}" placeholder="블록 제목" maxlength="40"><button type="button" class="cwc-x" data-x="blkdel" aria-label="블록 삭제">×</button></div><textarea class="wta" data-bx rows="3" placeholder="내용">${esc(b.text)}</textarea></div>`).join('')}<button type="button" class="ppl-subadd" data-x="blkadd">＋ 블록</button></div></div>
    <div class="plan-field"><label>기본 정보 <small>(표를 붙이면 왼쪽 → 항목, 오른쪽 → 내용)</small></label><div class="ppl-rows">
     ${ipasteOpen?`<div class="ppl-ipaste"><textarea class="wta" data-x-ipaste rows="4" placeholder="나무위키 프로필 표를 그대로 복사"></textarea><div class="wpaste-a"><button type="button" class="btn primary" data-x="ipasteapply">항목으로 넣기</button><button type="button" class="btn" data-x="ipasteclose">닫기</button></div></div>`:`<button type="button" class="wpaste-btn" data-x="ipasteopen">📋 표 붙여넣기 → 항목 자동 입력</button>`}${(p.info||[]).map(i=>`<div class="ppl-row" data-info><input class="wline" data-ik value="${esc(i.k)}" placeholder="항목" maxlength="20"><input class="wline" data-iv value="${esc(i.v)}" placeholder="내용" maxlength="300"><button type="button" class="cwc-x" data-x="rowdel" aria-label="항목 삭제">×</button></div>`).join('')}<button type="button" class="ppl-subadd" data-x="infoadd">＋ 항목</button></div></div>
    <div class="plan-field"><label>주요 연표</label><div class="ppl-rows">${(p.timeline||[]).map(t=>`<div class="ppl-row tl" data-tlr="${esc(t.id||uid())}"><input class="wline" data-tw value="${esc(t.when)}" placeholder="연도" maxlength="20"><input class="wline" data-tt value="${esc(t.text)}" placeholder="사건" maxlength="200"><button type="button" class="cwc-x" data-x="rowdel" aria-label="연표 삭제">×</button></div>`).join('')}<button type="button" class="ppl-subadd" data-x="tladd">＋ 연표</button></div></div>
   </div>
   <div class="wsec-1 ppl-mine-sec"><div class="wsec-h"><b>2 · 내가 추가할 내용</b><span>성격 · 말투 · 일화 · 참고 포인트</span></div>
    ${ch('nk',KINDS.map(k=>[k,k]),noteK)}
    <textarea class="wta" data-x="note" rows="2" placeholder="${noteK===KW?esc(notePH(KW)):isNew?'생각나는 내용을 적으면 등록할 때 함께 저장됩니다':'새로 적을 내용 (이미 적은 내용은 인물 페이지에서 고칩니다)'}">${esc(noteText)}</textarea>
    ${(p.notes||[]).length?`<p class="memo-tag-hint">이미 적은 내용 ${p.notes.length}개</p>`:''}
    <div class="plan-field"><label>참고할 캐릭터 연결</label>${cache.chars.length?ch('char',cache.chars.map(c=>[c.id,c.name||'이름 없음']),p.chars,true):'<p class="pday-none">Characters에서 캐릭터를 만들면 여기서 연결할 수 있습니다.</p>'}</div>
    <div class="plan-field"><label>태그 <small>(쉼표로 구분)</small></label><input class="wline" data-x="tags" value="${esc((p.tags||[]).join(', '))}" placeholder="예: 리더, 고독"></div>
   </div>
   <div class="plan-actions"><button type="button" class="btn primary" data-x="save">${isNew?'등록':'저장'}</button></div></div>`};
  const redraw=()=>{const y=wrap.querySelector('.memo-panel')?.scrollTop||0;draw();const pn=wrap.querySelector('.memo-panel');if(pn)pn.scrollTop=y};
  draw();setTimeout(()=>q('name')?.focus(),40);
  const applyPaste=t=>{const r=parseDoc(t,ptitle);if(!r.info.length&&!r.blocks.length){toast('붙여 넣은 내용을 알아보지 못했습니다.');return false}
   if(r.name&&!p.name.trim())p.name=r.name;if(r.alias&&!p.alias)p.alias=r.alias;
   base={info:(p.info||[]).map(i=>({...i})),blocks:(p.blocks||[]).map(b=>({...b}))};parsed=r;pmode={};
   pick=new Set([...r.blocks.map(b=>'b:'+b.title),...r.info.map(i=>'i:'+i.k)]);applyParsed();
   if(!url&&p.name)url=namuUrl(p.name);pasteOpen=false;ptitle='';return true};
  wrap.addEventListener('paste',e=>{if(!e.target.matches('[data-x-paste]'))return;setTimeout(()=>{const t=e.target.value;if(!t.trim())return;keep();const r=parseDoc(t,ptitle);
   if(r.blocks.length===1&&!r.blocks[0].no&&!ptitle.trim()){toast('목차 제목이 없는 내용입니다. 블록 제목을 적고 \'정리해서 채우기\'를 눌러 주세요.');q('ptitle')?.focus();return}
   if(applyPaste(t)){redraw();toast('목차마다 블록으로 정리했습니다. 확인 후 등록해 주세요.')}},0)});
  const applyInfo=t=>{const r=parseInfo(t);if(!r.length){toast('항목을 알아보지 못했습니다. \'항목(탭)내용\' 형식인지 확인해 주세요.');return false}p.info=mergeInfo(p.info,r);ipasteOpen=false;toast(`기본 정보 ${r.length}개를 넣었습니다.`);return true};
  wrap.addEventListener('paste',e=>{if(!e.target.matches('[data-x-ipaste]'))return;setTimeout(()=>{const t=e.target.value;if(!t.trim())return;keep();if(applyInfo(t))redraw()},0)});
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
   if(k==='pasteapply'){const t=wrap.querySelector('[data-x-paste]')?.value||'';if(!t.trim()){toast('문서 내용을 붙여 넣어 주세요.');return}if(applyPaste(t)){redraw();toast('목차마다 블록으로 정리했습니다. 확인 후 등록해 주세요.')}return}
   if(k==='pick'){pick.has(v)?pick.delete(v):pick.add(v);applyParsed();redraw();return}
   if(k==='pmode'){pmode[v]=b.dataset.m;applyParsed();redraw();return}
   if(k==='infoadd'){p.info=[...(p.info||[]),{k:'',v:''}];redraw();wrap.querySelector('[data-info]:last-of-type [data-ik]')?.focus();return}
   if(k==='ipasteopen'){ipasteOpen=true;redraw();setTimeout(()=>wrap.querySelector('[data-x-ipaste]')?.focus(),30);return}
   if(k==='ipasteclose'){ipasteOpen=false;redraw();return}
   if(k==='ipasteapply'){const t=wrap.querySelector('[data-x-ipaste]')?.value||'';if(!t.trim()){toast('표 내용을 붙여 넣어 주세요.');return}if(applyInfo(t))redraw();return}
   if(k==='blkadd'){p.blocks=[...(p.blocks||[]),{id:uid(),no:'',title:'',text:''}];redraw();const r=[...wrap.querySelectorAll('[data-blk]')].find(x=>!x.querySelector('[data-bt]').value);r?.querySelector('[data-bt]')?.focus();return}
   if(k==='blkdel'){const r=b.closest('[data-blk]');if(r&&(r.querySelector('[data-bx]').value.trim())&&!confirm('이 블록을 삭제할까요?'))return;r?.remove();keep();redraw();return}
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
    if(fmtNote(noteK,noteText))p.notes=[...(p.notes||[]),{id:uid(),kind:noteK,text:fmtNote(noteK,noteText),at:new Date().toISOString()}];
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
  if((b=t.closest('[data-pnk]'))){stop();noteKind=b.dataset.pnk;document.querySelectorAll('[data-pnk]').forEach(x=>x.classList.toggle('on',x.dataset.pnk===noteKind));const ta=document.getElementById('pnoteIn');if(ta)ta.placeholder=notePH(noteKind);return}
  if((b=t.closest('[data-pnote-add]'))){stop();const inp=document.getElementById('pnoteIn');const text=(inp?.value||'').trim();if(!text){toast('적을 내용을 입력해 주세요.');inp?.focus();return}
   const nt=fmtNote(noteKind,text);if(!nt){toast('키워드를 적어 주세요.');inp?.focus();return}mutate(b.dataset.pnoteAdd,p=>{p.notes=[...(p.notes||[]),{id:uid(),kind:noteKind,text:nt,at:new Date().toISOString()}]},noteKind===KW?`키워드 ${kwList(nt).length}개를 넣었습니다.`:'내가 추가한 내용에 적었습니다.');return}
  if((b=t.closest('[data-pnote-edit]'))){stop();const nid=b.dataset.pnoteEdit;load().then(()=>{const p=cache.people.find(x=>x.id===curId()),n=p?.notes?.find(x=>x.id===nid);if(!n)return;const v=prompt(`${n.kind} 고치기`,n.text);if(v==null||!fmtNote(n.kind,v))return;mutate(p.id,pp=>{pp.notes.find(x=>x.id===nid).text=fmtNote(n.kind,v)},'고쳤습니다.')});return}
  if((b=t.closest('[data-pnote-del]'))){stop();const nid=b.dataset.pnoteDel;if(!confirm('이 내용을 삭제할까요?'))return;mutate(curId(),p=>{p.notes=(p.notes||[]).filter(x=>x.id!==nid)},'삭제했습니다.');return}
  if((b=t.closest('[data-ptl-add]'))){stop();const w=document.getElementById('ptlWhen'),x=document.getElementById('ptlText');const when=(w?.value||'').trim(),text=(x?.value||'').trim();if(!text){toast('사건 · 내용을 적어 주세요.');x?.focus();return}
   mutate(b.dataset.ptlAdd,p=>{p.timeline=[...(p.timeline||[]),{id:uid(),when,text}]},'연표에 추가했습니다.');return}
  if((b=t.closest('[data-ptl-del]'))){stop();const tid=b.dataset.ptlDel;mutate(curId(),p=>{p.timeline=(p.timeline||[]).filter(x=>x.id!==tid)});return}
  if((b=t.closest('[data-pblk-open]'))){stop();const box=document.getElementById('pblkPaste');if(!box)return;if(box.innerHTML){box.innerHTML='';return}
   box.innerHTML=`<div class="panel ppl-bpaste"><textarea id="pblkIn" class="wta" rows="4" placeholder="나무위키에서 목차 하나(또는 여러 개)를 복사해 붙여 넣으세요. 예: 2. 방송 정보 [편집] …"></textarea><input id="pblkTitle" class="wline" placeholder="목차 번호 · 제목 없이 내용만 붙일 때: 블록 제목"><div class="wpaste-a"><button type="button" class="btn primary" data-pblk-add="${esc(b.dataset.pblkOpen)}">블록으로 넣기</button><button type="button" class="btn" data-pblk-close>닫기</button></div></div>`;setTimeout(()=>document.getElementById('pblkIn')?.focus(),30);return}
  if((b=t.closest('[data-pconf-m]'))){stop();if(!pending)return;pending.modes[b.dataset.k]=b.dataset.pconfM;drawConf();return}
  if((b=t.closest('[data-pconf-ok]'))){stop();if(!pending)return;const {pid,r,modes}=pending;pending=null;const nAdd=Object.values(modes).filter(x=>x==='add').length;
   mutate(pid,p=>{p.blocks=mergeBlocks(p.blocks,r.blocks,modes);r.info.forEach(i=>{const ex=(p.info=p.info||[]).find(x=>x.k===i.k);if(ex)ex.v=i.v;else p.info.push({...i})});if(r.alias&&!p.alias)p.alias=r.alias},`블록 ${r.blocks.length}개를 넣었습니다${nAdd?` (따로 추가 ${nAdd}개)`:''}.`);return}
  if((b=t.closest('[data-pconf-back]'))){stop();pending=null;const box=document.getElementById('pblkPaste');if(box)box.innerHTML='';document.querySelector('[data-pblk-open]')?.click();return}
  if((b=t.closest('[data-pblk-mv]'))){stop();const bid=b.dataset.pblkMv,dir=Number(b.dataset.dir);mutate(curId(),p=>{const l=sortBlocks(p.blocks);const i=l.findIndex(x=>x.id===bid),j=i+dir;if(i<0||j<0||j>=l.length)return false;[l[i],l[j]]=[l[j],l[i]];p.blocks=l.map((x,k)=>({...x,ord:k}))});return}
  if((b=t.closest('[data-pblk-all]'))){stop();const ds=[...document.querySelectorAll('#view .ppl-tg')];const open=ds.some(d=>!d.open);ds.forEach(d=>d.open=open);b.textContent=open?'모두 접기':'모두 펼치기';return}
  if((b=t.closest('[data-psort]'))){stop();ui.sort=b.dataset.psort;try{localStorage.setItem('ppl-sort',ui.sort)}catch{}refresh();return}
  if((b=t.closest('[data-pblk-close]'))){stop();const box=document.getElementById('pblkPaste');if(box)box.innerHTML='';return}
  if((b=t.closest('[data-pblk-add]'))){stop();const text=document.getElementById('pblkIn')?.value||'',title=document.getElementById('pblkTitle')?.value||'';if(!text.trim()){toast('붙여 넣을 내용을 입력해 주세요.');return}
   const r=parseDoc(text,title);if(r.blocks.length===1&&!r.blocks[0].no&&!title.trim()){toast('목차 제목이 없는 내용입니다. 블록 제목을 적어 주세요.');document.getElementById('pblkTitle')?.focus();return}
   if(!r.blocks.length&&!r.info.length){toast('붙여 넣은 내용을 알아보지 못했습니다.');return}
   const pp=cache.people.find(x=>x.id===b.dataset.pblkAdd),cf=conflictsOf(pp?.blocks,r.blocks);
   if(cf.length){pending={pid:b.dataset.pblkAdd,r,modes:{}};drawConf();return}
   mutate(b.dataset.pblkAdd,p=>{p.blocks=mergeBlocks(p.blocks,r.blocks);r.info.forEach(i=>{const ex=(p.info=p.info||[]).find(x=>x.k===i.k);if(ex)ex.v=i.v;else p.info.push({...i})});if(r.alias&&!p.alias)p.alias=r.alias},`블록 ${r.blocks.length}개${r.info.length?` · 기본 정보 ${r.info.length}개`:''}를 넣었습니다.`);return}
  if(t.closest('.ppl-acc>summary')){accOpen=!t.closest('.ppl-acc').open;return}
  if((b=t.closest('[data-pfield-set]'))){stop();const f=b.dataset.pfieldSet;accOpen=true;mutate(curId(),p=>{if(p.field===f)return false;p.field=f;if(!cache.cats.some(c=>c.id===p.sub&&c.field===f))p.sub=''},`분야를 '${fieldName(f)}'(으)로 바꿨습니다.`);return}
  if((b=t.closest('[data-psub-set]'))){stop();const sid=b.dataset.psubSet;accOpen=true;mutate(curId(),p=>{if(p.sub===sid)return false;p.sub=sid},sid?`하위 분류를 '${subName(sid)}'(으)로 정했습니다.`:'하위 분류를 비웠습니다.');return}
  if((b=t.closest('[data-psub-new]'))){stop();const f=b.dataset.psubNew;const n=prompt(`'${fieldName(f)}' 아래에 만들 하위 분류 이름`);if(!n||!n.trim())return;accOpen=true;
   load().then(async()=>{const c={id:uid(),type:'pcat',field:f,name:n.trim().slice(0,30),order:subsOf(f).length,title:n.trim()};await R().put(c);await mutate(curId(),p=>{p.sub=c.id},`하위 분류 '${c.name}'을(를) 만들고 정했습니다.`)});return}
  if((b=t.closest('[data-pinfo-zoom]'))){stop();const src=document.querySelector('#view .ppl-info');if(!src)return;
   const z=document.createElement('div');z.className='ppl-zoom';z.setAttribute('role','dialog');z.setAttribute('aria-modal','true');z.setAttribute('aria-label','기본 정보');
   z.innerHTML=`<div class="ppl-zoom-p panel"><div class="ppl-zoom-h"><b>기본 정보</b><button type="button" class="memo-x" data-pzoom-x aria-label="닫기">✕</button></div><div class="ppl-zoom-b">${src.innerHTML}</div></div>`;
   const shut=()=>{z.remove();document.removeEventListener('keydown',esck)};const esck=ev=>{if(ev.key==='Escape')shut()};
   z.addEventListener('click',ev=>{if(ev.target===z||ev.target.closest('[data-pzoom-x]')){ev.preventDefault();ev.stopPropagation();shut()}});document.addEventListener('keydown',esck);document.body.append(z);z.querySelector('[data-pzoom-x]')?.focus();return}
  if((b=t.closest('[data-pinfo-open]'))){stop();const box=document.getElementById('pinfoPaste');if(!box)return;if(box.innerHTML){box.innerHTML='';return}
   box.innerHTML=`<div class="panel ppl-bpaste"><textarea id="pinfoIn" class="wta" rows="4" placeholder="나무위키 프로필 표를 그대로 복사"></textarea><div class="wpaste-a"><button type="button" class="btn primary" data-pinfo-add="${esc(b.dataset.pinfoOpen)}">항목으로 넣기</button><button type="button" class="btn" data-pinfo-close>닫기</button></div></div>`;setTimeout(()=>document.getElementById('pinfoIn')?.focus(),30);return}
  if((b=t.closest('[data-pinfo-close]'))){stop();const box=document.getElementById('pinfoPaste');if(box)box.innerHTML='';return}
  if((b=t.closest('[data-pinfo-add]'))){stop();const text=document.getElementById('pinfoIn')?.value||'';if(!text.trim()){toast('표 내용을 붙여 넣어 주세요.');return}const r=parseInfo(text);if(!r.length){toast('항목을 알아보지 못했습니다. \'항목(탭)내용\' 형식인지 확인해 주세요.');return}
   mutate(b.dataset.pinfoAdd,p=>{p.info=mergeInfo(p.info,r)},`기본 정보 ${r.length}개를 넣었습니다.`);return}
  if((b=t.closest('[data-pblk-del]'))){stop();const bid=b.dataset.pblkDel;if(!confirm('이 블록을 삭제할까요?'))return;mutate(curId(),p=>{p.blocks=(p.blocks||[]).filter(x=>x.id!==bid)},'블록을 삭제했습니다.');return}
  if((b=t.closest('[data-pchar-un]'))){stop();const cid=b.dataset.pcharUn;mutate(curId(),p=>{p.chars=(p.chars||[]).filter(x=>x!==cid)},'연결을 풀었습니다.');return}
  if((b=t.closest('[data-pchar-pick]'))){stop();load().then(()=>{const box=document.getElementById('pcharPick');const p=cache.people.find(x=>x.id===b.dataset.pcharPick);if(!box||!p)return;
   box.innerHTML=cache.chars.length?`<div class="panel ppl-pick"><div class="plan-chips">${cache.chars.map(c=>`<button type="button" data-pchar-tog="${esc(c.id)}" class="${(p.chars||[]).includes(c.id)?'on':''}">${esc(c.name||'이름 없음')}</button>`).join('')}</div></div>`:'<p class="pday-none">Characters에서 캐릭터를 먼저 만들어 주세요.</p>'});return}
  if((b=t.closest('[data-pchar-tog]'))){stop();const cid=b.dataset.pcharTog;mutate(curId(),p=>{p.chars=(p.chars||[]).includes(cid)?p.chars.filter(x=>x!==cid):[...(p.chars||[]),cid]},'참고한 캐릭터를 바꿨습니다.');return}
 });
 window.archiveViews=Object.assign(window.archiveViews||{},{people:viewPeople});
 window.archivePeople={load,personSheet,viewPersonPage,parsePerson,parseDoc,parseInfo,charRefs,people:()=>cache.people};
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
/* blocks-20261219: 목차 블록 */
.ppl-blk{padding:14px 16px!important;margin:0 0 10px}
.ppl-blk-h{display:flex;align-items:flex-start;gap:8px}
.ppl-blk-h h5{flex:1;margin:0 0 6px;font-size:17px;font-weight:700;color:#16244A;line-height:1.4}
.ppl-blk-x{font-size:14px;line-height:1.75;color:#16244A}
.ppl-blk-x p{margin:0 0 10px}.ppl-blk-x p:last-child{margin:0}
.ppl-tg{border-radius:12px;background:rgba(238,243,255,.6);border:1px solid #DCE6FA}
.ppl-tg summary{list-style:none;cursor:pointer;display:flex;align-items:center;gap:8px;min-height:42px;padding:0 12px;font-size:13.5px;font-weight:600;color:#1E50E6}
.ppl-tg summary::-webkit-details-marker{display:none}
.ppl-tg summary::after{content:'펼치기';margin-left:auto;font-size:12px;font-weight:500;color:#8A97B8}
.ppl-tg[open] summary::after{content:'접기'}
.ppl-tg .ppl-blk-x{padding:4px 14px 14px}
.ppl-bpaste{display:flex;flex-direction:column;gap:8px;padding:12px!important;margin:0 0 10px}
.ppl-brow{display:flex;flex-direction:column;gap:6px;padding:10px;border-radius:14px;background:rgba(255,255,255,.7);border:1px solid #E3EAF6}
.ppl-brow-h{display:flex;gap:6px;align-items:center}.ppl-brow-h .wline{flex:1;min-width:0;font-weight:700}
.ppl-bno{flex:0 0 auto;font-size:12px;font-weight:700;color:#1E50E6;background:#EEF3FF;border-radius:8px;padding:3px 8px}
.ppl-ipaste{display:flex;flex-direction:column;gap:8px}
.ppl-info{padding:6px 16px!important}
.ppl-info .wdl:last-child{border-bottom:0}
/* info-20261219: 휴대폰에서는 기본 정보를 스크랩 이미지처럼 작은 미리보기로 · 누르면 크게 */
.ppl-ithumb-b{display:none}
@media (max-width:699px){
 .ppl-info.has{display:none}
 .ppl-ithumb-b{display:flex;gap:12px;align-items:center;width:100%;text-align:left;padding:10px 12px!important;margin:0;border:0;font:inherit;color:inherit;cursor:zoom-in}
 .ppl-ithumb{flex:0 0 64px;width:64px;height:64px;border-radius:10px;overflow:hidden;background:#fff;border:1px solid rgba(217,222,235,.9);position:relative}
 .ppl-ithumb-in{position:absolute;left:0;top:0;width:320px;transform:scale(.2);transform-origin:0 0;padding:8px 14px;pointer-events:none}
 .ppl-ithumb-t{display:flex;flex-direction:column;gap:2px;min-width:0}
 .ppl-ithumb-t b{font-size:14.5px;color:#16244A}
 .ppl-ithumb-t span{font-size:12px;color:#5B6B90;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
 .ppl-ithumb-t em{font-style:normal;font-size:11.5px;color:#1E50E6;font-weight:600}
}
.ppl-zoom{position:fixed;inset:0;z-index:60;display:flex;align-items:center;justify-content:center;padding:16px;background:rgba(18,28,58,.45);-webkit-backdrop-filter:blur(6px);backdrop-filter:blur(6px)}
.ppl-zoom-p{width:min(560px,100%);max-height:calc(100vh - 32px);display:flex;flex-direction:column;padding:0!important;overflow:hidden;background:rgba(250,252,255,.97)!important}
.ppl-zoom-h{display:flex;align-items:center;justify-content:space-between;gap:8px;padding:10px 12px 6px 18px}
.ppl-zoom-h b{font-size:17px;color:#16244A}
.ppl-zoom-b{overflow:auto;padding:0 16px 14px;-webkit-overflow-scrolling:touch}
.ppl-note.kw .ppl-tag{margin:2px 2px 2px 0}
/* cat-20261219: 인물 페이지 분류 아코디언 */
.ppl-acc{padding:0!important;overflow:hidden}
.ppl-acc>summary{list-style:none;cursor:pointer;display:flex;align-items:center;gap:10px;min-height:52px;padding:0 16px}
.ppl-acc>summary b{font-size:15px;color:#16244A}
.ppl-acc-v{margin-left:auto;font-size:13px;font-weight:600;color:#1E50E6;background:#EEF3FF;border-radius:999px;padding:4px 10px}
.ppl-acc>summary::after{content:'펼치기';font-size:12px;color:#8A97B8}
.ppl-acc[open]>summary::after{content:'접기'}
.ppl-acc-b{display:flex;flex-direction:column;gap:8px;padding:0 16px 16px}
.ppl-acc-l{font-size:12px;font-weight:700;color:#5B6B90;margin-top:4px}
.ppl-acc .plan-chips button{min-height:36px;padding:0 12px;font-size:13px}
/* tidy-20261220 */
.ppl-hbtns{display:flex;gap:6px;flex-wrap:wrap;justify-content:flex-end}
.ppl-blk-a{display:flex;align-items:center;gap:2px}
.ppl-blk-a button[data-pblk-mv]{border:0;background:rgba(238,243,255,.9);color:#1E50E6;min-width:30px;min-height:30px;border-radius:9px;font:inherit;font-size:14px;cursor:pointer}
.ppl-blk-a button[data-pblk-mv]:disabled{opacity:.3;cursor:default}
.ppl-conf{display:flex;flex-direction:column;gap:8px;margin-top:8px;padding:10px 12px;border-radius:12px;background:#FFF8EC;border:1px solid #F5DDB3}
.ppl-bpaste.ppl-conf{margin:0 0 10px}
.ppl-conf>b{font-size:13px;color:#8A5200}
.ppl-conf-r{display:flex;align-items:center;justify-content:space-between;gap:8px;flex-wrap:wrap;font-size:13.5px;color:#16244A}
.ppl-seg{display:inline-flex;border-radius:999px;background:#fff;border:1px solid #E7D3AE;padding:2px}
.ppl-seg button{border:0;background:none;font:inherit;font-size:12.5px;min-height:30px;padding:0 12px;border-radius:999px;color:#8A5200;cursor:pointer}
.ppl-seg button.on{background:#F2A93B;color:#fff;font-weight:700}
.ppl-listh{display:flex;align-items:center;justify-content:space-between;gap:8px;flex-wrap:wrap}
.ppl-listh .memo-h{margin-bottom:8px}
.ppl-sort{display:inline-flex;gap:2px;padding:3px;border-radius:999px;background:rgba(255,255,255,.7);border:1px solid #E3EAF6;margin-bottom:8px}
.ppl-sort button{border:0;background:none;font:inherit;font-size:12.5px;min-height:32px;padding:0 11px;border-radius:999px;color:#5B6B90;cursor:pointer}
.ppl-sort button.on{background:#1E50E6;color:#fff;font-weight:600}
.ppl-group-h{margin:12px 2px 8px;font-size:14px;font-weight:700;color:#16244A}.ppl-group-h span{color:#8A97B8;font-weight:600}
''',
}
for name, body in FILES.items():
    p = pathlib.Path(name)
    if not p.exists() or p.read_text(encoding='utf-8') != body:
        p.write_text(body, encoding='utf-8'); changed.append(name)

s0 = s
REPL = [
 ('<link rel="stylesheet" href="./people.css?v=ph-20261220"><script src="./people.js?v=ph-20261220"></script>', f'<link rel="stylesheet" href="./people.css?v={MARK}"><script src="./people.js?v={MARK}"></script>'),
]
for old, new in REPL:
    if new in s: continue
    assert s.count(old) == 1, f'index.html에서 연결 위치를 찾지 못했습니다: {old} — 중단합니다.'
    s = s.replace(old, new)
if s != s0:
    shutil.copy(idx, f'index.html.before-tidy-{stamp}.bak')
    idx.write_text(s, encoding='utf-8'); changed.append('index.html')

assert hashlib.md5(guest.read_bytes()).hexdigest() == g_md5, '게스트 화면 파일이 바뀌었습니다. 중단합니다.'
print('변경된 파일:', ', '.join(changed) if changed else '없음 (이미 적용됨)')
print('게스트 화면(guest-app.html): 변경 없음')
