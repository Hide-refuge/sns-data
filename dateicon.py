# 웹사이트 개선 · 날짜 직접 입력 + 인물 아이콘 이미지 (icon-20261220)
# 1) 날짜 칸: 처음 누르면 지금처럼 달력, 달력이 뜬 뒤 날짜 칸을 한 번 더 누르면 숫자로 직접 입력 (20261225 → 2026-12-25)
#    적용: 일기 날짜 · 할 일 날짜 · 프로젝트 기간 · 목표 기간 (앱 안의 모든 날짜 칸)
# 2) 인물 아이콘: 인물 등록 · 수정 창에서 아이콘 이미지 등록(가운데 정사각형으로 잘라 작게 저장)
#    표시: People 목록 카드 · 인물 페이지 제목 옆 · 관계도의 참고 인물 · 키워드 페이지 (이미지가 없으면 지금처럼 첫 글자)
# ※ 새 파일: datein.js / 바뀌는 파일: people.js · people.css · rel.js · rel.css · kw.js · kw.css · index.html
#    게스트 화면(guest-app.html) 수정 없음 · 기존 기록 그대로
# 사용: 사이트 폴더에서 python3 dateicon.py  (여러 번 실행해도 결과 같음)
# 되돌리기: 만들어진 .bak 파일로 index.html 복원, 나머지 파일은 이전 버전으로, datein.js 삭제
import pathlib, shutil, sys, datetime, hashlib

MARK = 'icon-20261220'
idx, guest = pathlib.Path('index.html'), pathlib.Path('guest-app.html')
for f in (idx, guest, pathlib.Path('people.js'), pathlib.Path('rel.js'), pathlib.Path('kw.js'), pathlib.Path('plan.js')):
    if not f.exists(): sys.exit(f'{f}을(를) 찾지 못했습니다. 사이트 폴더(sns-data)에서 실행해 주세요. 중단합니다.')
s = idx.read_text(encoding='utf-8')
g_md5 = hashlib.md5(guest.read_bytes()).hexdigest()
stamp = datetime.datetime.now().strftime('%Y%m%d-%H%M%S')
changed = []
if 'kw.js?v=kw-20261220' not in s and f'kw.js?v={MARK}' not in s:
    sys.exit('index.html에 4단계 키워드 모아보기(kw) 적용 내용이 없습니다. main 최신 내용에서 브랜치를 만들었는지 확인해 주세요. 중단합니다.')

FILES = {
 'datein.js': r'''/* datein-20261220: 날짜 칸 직접 입력
   - 날짜 칸을 처음 누르면 지금처럼 달력이 뜹니다 (컴퓨터에서는 달력 열기)
   - 달력이 떠 있을 때(또는 방금 누른 뒤) 날짜 칸을 한 번 더 누르면 글자 입력으로 바뀝니다
   - 숫자만 적어도 됩니다: 20261225 → 2026-12-25, 1225 → 올해 12-25, 2026.12.25 / 2026/12/25 / 26.12.25 도 알아봅니다
   - 칸을 벗어나거나 Enter를 누르면 날짜로 확정되고, 원래 날짜 칸으로 돌아갑니다
   - 앱 안의 모든 날짜 칸(일기 · 할 일 · 프로젝트 · 목표)에 적용, 게스트 화면은 해당 없음 */
(()=>{
 if(window.SCRAP_GUEST_MODE||window.archiveDateIn)return;
 const st=new WeakMap();           // 날짜 칸별 상태 {tap: 마지막으로 누른 시각, prev: 입력 전 값}
 const AGAIN=10000;                // 이 시간 안에 다시 누르면 '한 번 더 누름'
 const HINT='date-type-hint';
 const pad=n=>String(n).padStart(2,'0');
 const valid=(y,m,d)=>{const t=new Date(y,m-1,d);return y>=1000&&y<=9999&&t.getFullYear()===y&&t.getMonth()===m-1&&t.getDate()===d};
 /* 적은 글자 → 'YYYY-MM-DD' (알아볼 수 없으면 null, 비우면 '') */
 function parse(s){s=String(s||'').trim();if(!s)return '';
  const now=new Date().getFullYear();let y,m,d,g;
  if((g=s.match(/^(\d{4})\D+(\d{1,2})\D+(\d{1,2})\D*$/)))[y,m,d]=[+g[1],+g[2],+g[3]];
  else if((g=s.match(/^(\d{2})\D+(\d{1,2})\D+(\d{1,2})\D*$/)))[y,m,d]=[2000+ +g[1],+g[2],+g[3]];
  else if((g=s.match(/^(\d{1,2})\D+(\d{1,2})\D*$/)))[y,m,d]=[now,+g[1],+g[2]];
  else if(/^\d{8}$/.test(s))[y,m,d]=[+s.slice(0,4),+s.slice(4,6),+s.slice(6)];
  else if(/^\d{6}$/.test(s))[y,m,d]=[2000+ +s.slice(0,2),+s.slice(2,4),+s.slice(4)];
  else if(/^\d{4}$/.test(s))[y,m,d]=[now,+s.slice(0,2),+s.slice(2)];
  else return null;
  return valid(y,m,d)?`${y}-${pad(m)}-${pad(d)}`:null}
 /* 숫자만 적을 때 자동으로 '-' 넣기 (2026-12-25 모양) */
 const shape=v=>{if(/[^\d-]/.test(v))return v;const n=v.replace(/-/g,'').slice(0,8);return n.length>6?`${n.slice(0,4)}-${n.slice(4,6)}-${n.slice(6)}`:n.length>4?`${n.slice(0,4)}-${n.slice(4)}`:n};
 let tEl,tT;
 function toast(t){if(!tEl){tEl=document.createElement('div');tEl.className='plan-toast';tEl.setAttribute('role','status');document.body.appendChild(tEl)}
  tEl.textContent=t;tEl.classList.add('show');clearTimeout(tT);tT=setTimeout(()=>tEl.classList.remove('show'),2200)}
 const isDate=el=>el instanceof HTMLInputElement&&el.type==='date'&&!el.disabled&&!el.readOnly;
 const typing=el=>el instanceof HTMLInputElement&&el.dataset.dtTyping==='1';
 function toText(el){const s=st.get(el)||{};s.prev=el.value;st.set(el,s);
  el.dataset.dtTyping='1';el.classList.add('dt-typing');el.type='text';el.setAttribute('inputmode','numeric');el.setAttribute('enterkeyhint','done');
  el.placeholder='예: 20261225';el.autocomplete='off';el.value=s.prev}
 function toDate(el,v){el.type='date';delete el.dataset.dtTyping;el.classList.remove('dt-typing');el.removeAttribute('inputmode');el.removeAttribute('enterkeyhint');el.removeAttribute('placeholder');
  el.value=v;const s=st.get(el);if(s)s.tap=0}
 function commit(el){if(!typing(el))return;const s=st.get(el)||{},prev=s.prev||'',raw=el.value,v=parse(raw);
  if(v===null){toDate(el,prev);toast('날짜를 알아보지 못했습니다. 예: 20261225');return}
  toDate(el,v);if(v!==prev){el.dispatchEvent(new Event('input',{bubbles:true}));el.dispatchEvent(new Event('change',{bubbles:true}))}}
 /* 누를 때: 처음이면 달력, 한 번 더면 글자 입력 */
 document.addEventListener('pointerdown',e=>{
  const a=document.activeElement;
  if(typing(a)&&e.target!==a){const t=e.target;commit(a);   // 다른 곳을 누르면 먼저 확정
   if(t instanceof Element&&!t.isConnected)lost=true}      // 확정하면서 화면이 다시 그려져 누른 버튼이 바뀐 경우
  const el=e.target;if(!isDate(el))return;
  const s=st.get(el)||{tap:0};const again=document.activeElement===el||Date.now()-s.tap<AGAIN;
  if(again&&s.tap){e.preventDefault();toText(el);s.tap=0;st.set(el,s);el.focus();try{el.setSelectionRange(0,el.value.length)}catch(_){}return}
  s.tap=Date.now();st.set(el,s);
  if(e.pointerType==='mouse'&&typeof el.showPicker==='function'){try{el.showPicker()}catch(_){}}
  try{if(!localStorage.getItem(HINT)){localStorage.setItem(HINT,'1');setTimeout(()=>toast('날짜 칸을 한 번 더 누르면 직접 적을 수 있습니다'),400)}}catch(_){}
 },true);
 /* 다시 그려진 화면에서 같은 자리의 버튼을 대신 눌러 줌 (저장 버튼 한 번에 저장) */
 let lost=false;
 document.addEventListener('pointerup',e=>{if(!lost)return;lost=false;const b=document.elementFromPoint(e.clientX,e.clientY)?.closest('button,a,label,[role="button"]');if(!b)return;
  let got=false;const h=ev=>{if(b.contains(ev.target))got=true};document.addEventListener('click',h,true);   // 브라우저가 이미 눌렀으면 두 번 누르지 않음
  setTimeout(()=>{document.removeEventListener('click',h,true);if(!got&&b.isConnected)b.click()},60)},true);
 /* 글자 입력으로 바꾼 뒤 키보드가 확실히 뜨도록 */
 document.addEventListener('click',e=>{if(typing(e.target)&&document.activeElement!==e.target)e.target.focus()},true);
 document.addEventListener('input',e=>{const el=e.target;if(!typing(el)||!e.isTrusted)return;const v=shape(el.value);if(v!==el.value){el.value=v;try{el.setSelectionRange(v.length,v.length)}catch(_){}}},true);
 document.addEventListener('keydown',e=>{const el=e.target;if(!typing(el))return;
  if(e.key==='Enter'){e.preventDefault();e.stopPropagation();commit(el);el.blur()}
  else if(e.key==='Escape'){e.preventDefault();e.stopPropagation();const s=st.get(el)||{};toDate(el,s.prev||'');el.blur()}},true);
 document.addEventListener('focusout',e=>{if(typing(e.target))commit(e.target)},true);
 /* 달력에서 날짜를 고르면 '한 번 더 누름' 기다림을 끝냄 */
 document.addEventListener('change',e=>{if(isDate(e.target)&&e.isTrusted){const s=st.get(e.target);if(s)s.tap=0}},true);
 const css=document.createElement('style');css.id='datein-20261220-css';
 css.textContent='input.dt-typing{flex:1 1 140px;min-width:0;cursor:text;outline:2px solid #1E50E6;outline-offset:1px;letter-spacing:.02em;font-variant-numeric:tabular-nums}';
 document.head.appendChild(css);
 window.archiveDateIn={parse,shape};
})();
''',
 'people.js': r'''/* people-20261219: Story 영역 4단계 — People(실존 인물 참고 카드)
   - 분야 6개(역사 · 예술·연예 · 스포츠 · 과학·기술 · 기업·경제 · 기타) + 분야마다 하위 분류를 직접 만들기
   - 문서 링크 저장(나무위키 · 위키백과) · 나무위키 문서 내용 붙여넣기 → 목차마다 블록으로 정리(blocks-20261219)
     · 한 번에 전체를 붙여도, 목차 하나씩 붙여도 됨 · 같은 제목 블록은 새 내용으로 바뀜 · '[편집]'·각주 번호는 뺌
     · 내용이 30자(공백 제외)를 넘으면 '[인물명 블록 제목]' 토글로 접어 둠 · 맨 위 프로필 표는 기본 정보로
   - 아이콘(icon-20261220): 인물 아이콘 이미지 등록 → 목록 · 인물 페이지 · 관계도 · 키워드 페이지의 첫 글자 자리에 표시
   - 연결(link-20261220): 캐릭터 페이지 '＋ 참고 인물' · '이 인물로 캐릭터 만들기'(메모를 종류별로 나눠 새 캐릭터 초안) · 관계도 점선 표시는 rel.js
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
 const initial=(p,cls='')=>p.icon?`<img class="ppl-ini ppl-img ${cls}" src="${esc(p.icon)}" alt="">`:`<span class="ppl-ini ${cls}">${esc((p.name||'?').trim().slice(0,1))}</span>`;
 /* 아이콘 이미지: 가운데를 정사각형으로 잘라 256px JPEG로 줄여 저장 */
 function squareIcon(file,size=256){return new Promise((ok,no)=>{if(!/^image\//.test(file?.type||''))return no(Error('이미지 파일만 올릴 수 있습니다.'));const img=new Image(),url=URL.createObjectURL(file);
  img.onload=()=>{const s=Math.min(img.width,img.height),cv=document.createElement('canvas');cv.width=cv.height=size;const cx=cv.getContext('2d');cx.fillStyle='#fff';cx.fillRect(0,0,size,size);cx.drawImage(img,(img.width-s)/2,(img.height-s)/2,s,s,0,0,size,size);URL.revokeObjectURL(url);ok(cv.toDataURL('image/jpeg',.85))};
  img.onerror=()=>{URL.revokeObjectURL(url);no(Error('이미지를 읽지 못했습니다.'))};img.src=url})}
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
  v.innerHTML=`<div class="wpage-h"><div>${p.field?`<span class="wst big">${esc([fieldName(p.field),subName(p.sub)].filter(Boolean).join(' · '))}</span>`:''}<div class="ppl-hd">${initial(p,'big')}<h2 class="wterm">${esc(p.name)}${p.alias?` <small>${esc(p.alias)}</small>`:''}</h2></div>${p.desc?`<h3>${esc(p.desc)}</h3>`:''}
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
   <section class="pday-sec"><div class="pday-h"><h4>참고한 캐릭터 <span>${chars.length}</span></h4><span class="ppl-hbtns"><button type="button" class="btn" data-pdraft="${esc(p.id)}">✨ 이 인물로 캐릭터 만들기</button><button type="button" class="btn" data-pchar-pick="${esc(p.id)}">＋ 캐릭터 연결</button></span></div>
    ${chars.map(c=>`<span class="ppl-cl"><button type="button" class="panel ppl-card" data-char-open="${esc(c.id)}"><span class="ppl-ini">${esc((c.name||'?').slice(0,1))}</span><span class="ppl-cb"><b>${esc(c.name)}</b><span>${esc(c.intro||c.role||'')}</span></span></button><button type="button" class="cwc-x" data-pchar-un="${esc(c.id)}" aria-label="연결 해제">×</button></span>`).join('')||'<p class="pday-none">이 인물을 참고한 캐릭터를 연결하면 캐릭터 페이지에도 \'참고 인물\'로 보입니다.</p>'}
    <div id="pcharPick"></div></section>
   </div></div>`;
  const tin=v.querySelector('#ptlText');tin?.addEventListener('keydown',e=>{if(e.key==='Enter'&&!e.isComposing){e.preventDefault();v.querySelector('[data-ptl-add]')?.click()}})}
 /* 캐릭터 페이지에 '참고 인물' 붙이기 */
 function charRefs(v,cid){if(!v.querySelector('.chead'))return;const ps=cache.people.filter(p=>(p.chars||[]).includes(cid));
  const html=`<section class="pday-sec ppl-charref"><div class="pday-h"><h4>참고 인물 <span>${ps.length}</span></h4><button type="button" class="btn" data-pref-pick="${esc(cid)}">＋ 참고 인물</button></div>
   <div class="ppl-refs">${ps.map(p=>`<span class="ppl-refc"><button type="button" class="memo-tag" data-person-open="${esc(p.id)}">👤 ${esc(p.name)}${roleOf(p)?' · '+esc(roleOf(p)):''}</button><button type="button" class="cwc-x" data-pref-un="${esc(p.id)}" data-cid="${esc(cid)}" aria-label="연결 해제">×</button></span>`).join('')||'<p class="pday-none">이 캐릭터를 만들 때 참고한 실존 인물을 연결해 보세요.</p>'}</div><div id="prefPick"></div></section>`;
  v.querySelector('.chead').insertAdjacentHTML('afterend',html)}
 const refsOf=cid=>cache.people.filter(p=>(p.chars||[]).includes(cid)).map(p=>p.id);
 async function setCharRefs(cid,pids){await load();const want=new Set(pids||[]);for(const p of cache.people){const has=(p.chars||[]).includes(cid);if(has===want.has(p.id))continue;p.chars=has?p.chars.filter(x=>x!==cid):[...(p.chars||[]),cid];await save(p)}}
 const drawPick=(cid,q='')=>{const box=document.getElementById('prefPick');if(!box)return;const t=q.trim().toLowerCase();const l=cache.people.filter(p=>!t||[p.name,p.alias,textOf(p)].join(' ').toLowerCase().includes(t)).sort((a,b)=>String(a.name).localeCompare(String(b.name),'ko'));
  const list=box.querySelector('.ppl-pick-l');const html=l.map(p=>`<button type="button" data-pref-tog="${esc(p.id)}" data-cid="${esc(cid)}" class="${(p.chars||[]).includes(cid)?'on':''}">👤 ${esc(p.name)}${roleOf(p)?` <small>${esc(roleOf(p))}</small>`:''}</button>`).join('')||'<p class="pday-none">맞는 인물이 없습니다.</p>';
  if(list){list.innerHTML=html;return}
  box.innerHTML=cache.people.length?`<div class="panel ppl-pick"><input id="prefQ" class="wline" type="search" placeholder="인물 이름 · 직업 검색" autocomplete="off"><div class="plan-chips ppl-pick-l">${html}</div></div>`:'<p class="pday-none">People에서 실존 인물을 먼저 등록해 주세요.</p>';
  box.querySelector('#prefQ')?.addEventListener('input',e=>drawPick(cid,e.target.value))};
 /* 이 인물로 캐릭터 만들기: 고른 메모를 종류별로 나눠 새 캐릭터 초안 */
 function draftSheet(p){const notes=[...(p.notes||[])].sort((a,b)=>String(a.at).localeCompare(String(b.at)));const pick=new Set(notes.map(n=>n.id));
  const DEST={'성격':'성격 칸','말투':'말투 칸','키워드':'키워드 칸','일화':'기타 참고','참고 포인트':'기타 참고','기타':'기타 참고'};
  const wrap=document.createElement('div');wrap.className='memo-sheet plan-sheet ppl-sheet ppl-draft';wrap.setAttribute('role','dialog');wrap.setAttribute('aria-modal','true');document.body.append(wrap);document.body.classList.add('memo-open');
  const close=()=>{wrap.remove();document.body.classList.remove('memo-open')};
  const draw=()=>{wrap.innerHTML=`<div class="memo-panel plan-panel"><div class="memo-top"><button type="button" class="memo-x" data-d="close" aria-label="닫기">✕</button><span class="memo-kind">캐릭터 초안 만들기</span><span class="memo-state"></span></div>
   <p class="ppl-cap">'${esc(p.name)}'의 메모 중 가져올 것을 고르세요. 다음 단계에서 캐릭터 이름을 적고 만들면, 이 인물과 자동으로 연결됩니다.</p>
   <div class="ppl-draft-l">${notes.map(n=>`<button type="button" class="ppl-dn ${pick.has(n.id)?'on':''}" data-d="tog" data-v="${esc(n.id)}"><span class="ppl-dchk" aria-hidden="true">${pick.has(n.id)?'✓':''}</span><span class="ppl-dn-b"><span><span class="ppl-mine">${esc(n.kind||'기타')}</span><em>→ ${esc(DEST[n.kind]||'기타 참고')}</em></span><span class="ppl-dn-t">${esc(n.text)}</span></span></button>`).join('')||'<p class="pday-none">내가 추가한 내용이 없습니다. 빈 캐릭터 카드로 만들고 인물과 연결합니다.</p>'}</div>
   ${notes.length?`<div class="ppl-draft-a"><button type="button" class="btn" data-d="all">${pick.size===notes.length?'모두 빼기':'모두 고르기'}</button></div>`:''}
   ${(p.refs||[]).length?'<p class="ppl-cap">문서 링크(나무위키 · 위키백과)는 캐릭터의 링크 칸에 함께 넣습니다.</p>':''}
   <div class="plan-actions"><button type="button" class="btn primary" data-d="next">다음: 캐릭터 카드 만들기</button></div></div>`};
  draw();
  wrap.addEventListener('click',e=>{const b=e.target.closest('[data-d]');if(!b)return;e.preventDefault();const k=b.dataset.d;
   if(k==='close'){close();return}
   if(k==='tog'){pick.has(b.dataset.v)?pick.delete(b.dataset.v):pick.add(b.dataset.v);draw();return}
   if(k==='all'){if(pick.size===notes.length)pick.clear();else notes.forEach(n=>pick.add(n.id));draw();return}
   if(k==='next'){const sel=notes.filter(n=>pick.has(n.id));const by=kind=>sel.filter(n=>n.kind===kind).map(n=>n.text);
    const secMemos={'성격':by('성격').join('\n'),'말투':by('말투').join('\n'),'키워드':[...new Set(by(KW).flatMap(kwList))].map(x=>'#'+x).join(' ')};
    const pre={secMemos,notes:sel.filter(n=>!['성격','말투',KW].includes(n.kind)).map(n=>`[${p.name} · ${n.kind||'기타'}] ${n.text}`),links:(p.refs||[]).map(r=>({label:`${p.name} · ${REFN[r.k]||'링크'}`,url:r.url})),prefs:[p.id]};
    close();window.archiveChars?.charSheet(null,pre);return}})}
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
    <div class="ppl-iconrow">${initial(p,'mid')}<div class="ppl-iconb"><label class="btn ppl-file">아이콘 이미지<input type="file" accept="image/*" data-x-icon hidden></label>${p.icon?'<button type="button" class="btn" data-x="unicon">지우기</button>':''}<span class="ppl-cap">목록 · 관계도의 첫 글자 자리에 보입니다</span></div></div>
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
  wrap.addEventListener('change',async e=>{if(!e.target.matches('[data-x-icon]'))return;const f=e.target.files?.[0];if(!f)return;keep();try{p.icon=await squareIcon(f);redraw();toast('아이콘 이미지를 넣었습니다. 저장하면 반영됩니다.')}catch(err){toast(err.message)}});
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
   if(k==='unicon'){p.icon='';redraw();return}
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
  if((b=t.closest('[data-pdraft]'))){stop();load().then(()=>{const p=cache.people.find(x=>x.id===b.dataset.pdraft);if(p)draftSheet(p)});return}
  if((b=t.closest('[data-pref-pick]'))){stop();const box=document.getElementById('prefPick');if(box&&box.innerHTML){box.innerHTML='';return}load().then(()=>{drawPick(b.dataset.prefPick);document.getElementById('prefQ')?.focus()});return}
  if((b=t.closest('[data-pref-tog]'))){stop();const pid=b.dataset.prefTog,cid=b.dataset.cid;load().then(async()=>{const p=cache.people.find(x=>x.id===pid);if(!p)return;const has=(p.chars||[]).includes(cid);p.chars=has?p.chars.filter(x=>x!==cid):[...(p.chars||[]),cid];await save(p);toast(has?`'${p.name}' 연결을 풀었습니다.`:`'${p.name}'을(를) 참고 인물로 연결했습니다.`);refresh()});return}
  if((b=t.closest('[data-pref-un]'))){stop();const pid=b.dataset.prefUn,cid=b.dataset.cid;load().then(async()=>{const p=cache.people.find(x=>x.id===pid);if(!p)return;p.chars=(p.chars||[]).filter(x=>x!==cid);await save(p);toast('연결을 풀었습니다.');refresh()});return}
  if((b=t.closest('[data-pchar-un]'))){stop();const cid=b.dataset.pcharUn;mutate(curId(),p=>{p.chars=(p.chars||[]).filter(x=>x!==cid)},'연결을 풀었습니다.');return}
  if((b=t.closest('[data-pchar-pick]'))){stop();load().then(()=>{const box=document.getElementById('pcharPick');const p=cache.people.find(x=>x.id===b.dataset.pcharPick);if(!box||!p)return;
   box.innerHTML=cache.chars.length?`<div class="panel ppl-pick"><div class="plan-chips">${cache.chars.map(c=>`<button type="button" data-pchar-tog="${esc(c.id)}" class="${(p.chars||[]).includes(c.id)?'on':''}">${esc(c.name||'이름 없음')}</button>`).join('')}</div></div>`:'<p class="pday-none">Characters에서 캐릭터를 먼저 만들어 주세요.</p>'});return}
  if((b=t.closest('[data-pchar-tog]'))){stop();const cid=b.dataset.pcharTog;mutate(curId(),p=>{p.chars=(p.chars||[]).includes(cid)?p.chars.filter(x=>x!==cid):[...(p.chars||[]),cid]},'참고한 캐릭터를 바꿨습니다.');return}
 });
 window.archiveViews=Object.assign(window.archiveViews||{},{people:viewPeople});
 window.archivePeople={load,personSheet,viewPersonPage,parsePerson,parseDoc,parseInfo,charRefs,refsOf,setCharRefs,draftSheet,people:()=>cache.people};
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
/* link-20261220 */
.ppl-refc{display:inline-flex;align-items:center;gap:2px}
.ppl-pick-l small{color:#8A97B8;font-size:11.5px;margin-left:2px}
.ppl-pick{display:flex;flex-direction:column;gap:8px}
.ppl-draft-l{display:flex;flex-direction:column;gap:8px}
.ppl-dn{display:flex;gap:10px;align-items:flex-start;width:100%;text-align:left;padding:12px 14px;border-radius:14px;background:#fff;border:1px solid #E3EAF6;font:inherit;color:#16244A;cursor:pointer}
.ppl-dn.on{border-color:#12A38A;background:#F3FBF8}
.ppl-dchk{flex:0 0 22px;height:22px;border-radius:7px;border:1.5px solid #BFD2E8;display:flex;align-items:center;justify-content:center;font-weight:800;color:#fff;font-size:13px}
.ppl-dn.on .ppl-dchk{background:#12A38A;border-color:#12A38A}
.ppl-dn-b{display:flex;flex-direction:column;gap:4px;min-width:0}
.ppl-dn-b em{font-style:normal;font-size:11.5px;color:#8A97B8;margin-left:2px}
.ppl-dn-t{font-size:14px;line-height:1.55;overflow-wrap:anywhere}
.ppl-draft-a{display:flex;justify-content:flex-end}
/* icon-20261220: 인물 아이콘 이미지 */
img.ppl-ini{object-fit:cover;padding:0;display:block}
.ppl-ini.mid{flex:0 0 64px;width:64px;height:64px;border-radius:18px;font-size:24px}
.ppl-ini.big{flex:0 0 56px;width:56px;height:56px;border-radius:16px;font-size:22px}
.ppl-hd{display:flex;align-items:center;gap:12px;margin:4px 0 2px}.ppl-hd h2{margin:0}
.ppl-iconrow{display:flex;align-items:center;gap:12px}
.ppl-iconb{display:flex;flex-wrap:wrap;gap:6px;align-items:center}.ppl-iconb .ppl-cap{flex-basis:100%;margin:0}
.ppl-file{cursor:pointer}
''',
 'rel.js': r'''/* rel-20261219: Story 영역 3단계 — Relations(인물 관계도 배치판)
   - 배치판: Characters의 작품 키워드마다 자동으로 생기고, 직접 만들 수도 있음
   - 인물 카드를 끌어 배치 · 연결 모드에서 두 인물을 차례로 눌러 연결선 만들기 · 배치판 위 메모
   - 연결선: 관계 유형 · 방향 · 사건 일지(시점 · 사건 · 감정 키워드 · 강도 1~5) · 자유 메모
   - 감정선: 사건 일지의 강도를 시점 순 그래프 + 키워드로 표시
   - Diary · Memo에서 두 인물이 함께 나오는 기록의 감정 단어(Words 감정·정서 · 심리·내면)를 후보로 제시, 골라서 추가
   - 연결선은 인물 사이에 하나로 저장되어 어느 배치판에서나 같은 관계로 보임
   - link-20261220: People의 참고 인물을 연결된 캐릭터가 있는 배치판에 점선 테두리로 자동 표시 · 캐릭터와 '참고' 점선 · 끌어서 옮기기 · 배치판에서 숨기기 */
(()=>{
 if(window.SCRAP_GUEST_MODE)return;
 const R=()=>window.archiveRecords;
 const esc=s=>String(s??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
 const uid=()=>crypto.randomUUID?.()||Date.now()+'-'+Math.random().toString(36).slice(2);
 const hash=s=>{let h=2166136261;for(const c of String(s))h=Math.imul(h^c.charCodeAt(0),16777619)>>>0;return h.toString(36)};
 const TYPES=[['가족','#12A38A'],['연인','#E2557A'],['친구','#4F7BFF'],['동료','#3A9BD9'],['경쟁','#E8A33A'],['적대','#D63C3C'],['스승·제자','#9B5DE5'],['기타','#8A97B8']];
 const tColor=t=>(TYPES.find(x=>x[0]===t)||[0,'#7C8DB5'])[1];
 const DIRS=[['ab','→ 한쪽'],['ba','← 반대쪽'],['both','↔ 양쪽'],['none','— 없음']];
 const W=1200,H=820,NW=96;
 const COLORS=['#4F7BFF','#FF7A45','#12A38A','#9B5DE5','#E8A33A','#E2557A','#3A9BD9'];
 const colorOf=s=>{let h=0;for(const c of String(s||''))h=(h*31+c.charCodeAt(0))>>>0;return COLORS[h%COLORS.length]};
 const pav=p=>p.icon?`<img class="rav rpav" src="${esc(p.icon)}" alt="">`:`<span class="rav rpav">${esc((p.name||'?').trim().slice(0,1))}</span>`;
 const avatar=c=>c.cover?`<img class="rav" src="${esc(c.cover)}" alt="">`:`<span class="rav" style="background:${colorOf(c.name)}">${esc((c.name||'?').trim().slice(0,1))}</span>`;
 const cmpWhen=(a,b)=>String(a.when||'').localeCompare(String(b.when||''),'ko',{numeric:true})||String(a.at||'').localeCompare(String(b.at||''));
 /* ── 데이터 ── */
 let cache={chars:[],boards:[],links:[],recs:[],emo:[]};
 async function load(){const all=await R().all();const chars=all.filter(r=>r.type==='character');const rel=all.filter(r=>r.type==='relation');
  const saved=rel.filter(r=>r.kind==='board'),works=[...new Set(chars.flatMap(c=>c.works||[]))];
  const boards=[...saved];works.forEach(w=>{const id='rbw-'+hash(w);if(!boards.some(b=>b.id===id))boards.push({id,type:'relation',kind:'board',name:w,work:w,nodes:[],notes:[],hidden:[],virtual:true})});
  const words=all.filter(r=>r.type==='word');
  const emo=words.filter(w=>(w.cats||[]).some(id=>id==='wc-01'||id==='wc-02')||w.intensity);
  cache={chars,boards:boards.sort((a,b)=>String(a.name).localeCompare(String(b.name),'ko')),links:rel.filter(r=>r.kind==='link'),recs:all.filter(r=>r.type==='memo'||r.type==='diary'),emo,words,people:all.filter(r=>r.type==='person')};return cache}
 const ch=id=>cache.chars.find(c=>c.id===id);
 const linkOf=(a,b)=>cache.links.find(l=>(l.a===a&&l.b===b)||(l.a===b&&l.b===a));
 /* 배치판 인물: 저장된 위치 + 작품 키워드 인물 자동 추가 */
 function boardNodes(b){const nodes=(b.nodes||[]).filter(n=>ch(n.cid));const hid=new Set(b.hidden||[]);
  if(b.work)cache.chars.filter(c=>(c.works||[]).includes(b.work)&&!hid.has(c.id)&&!nodes.some(n=>n.cid===c.id)).forEach(c=>nodes.push({cid:c.id,auto:true}));
  const free=nodes.filter(n=>n.x==null),k=free.length;free.forEach((n,i)=>{const t=(i/Math.max(1,k))*Math.PI*2-Math.PI/2,r=Math.min(W,H)*0.32;n.x=Math.round(W/2+r*Math.cos(t)-NW/2);n.y=Math.round(H/2+r*Math.sin(t)-NW/2)});
  return nodes}
 /* 참고 인물(People): 배치판 캐릭터와 연결된 인물만 · 숨긴 인물 제외 · 위치는 저장값, 없으면 첫 연결 캐릭터 오른쪽 위 */
 function boardPeople(b,nodes){const ids=new Set(nodes.map(n=>n.cid)),hid=new Set(b.phide||[]),saved=b.pnodes||[];const used={};
  return (cache.people||[]).filter(p=>!hid.has(p.id)&&(p.chars||[]).some(c=>ids.has(c))).sort((a,b)=>String(a.name).localeCompare(String(b.name),'ko')).map(p=>{const cs=(p.chars||[]).filter(c=>ids.has(c));const sv=saved.find(x=>x.pid===p.id);
   if(sv)return {pid:p.id,p,cs,x:sv.x,y:sv.y};const n=nodes.find(x=>x.cid===cs[0]);const k=used[cs[0]]=(used[cs[0]]||0)+1;
   return {pid:p.id,p,cs,x:Math.max(0,Math.min(W-NW,n.x+NW+44+(k-1)*16)),y:Math.max(0,Math.min(H-NW-24,n.y-70+(k-1)*100))}})}
 function toast(t){let el=document.getElementById('planToast');if(!el){el=document.createElement('div');el.id='planToast';el.className='plan-toast';el.setAttribute('aria-live','polite');document.body.append(el)}
  el.textContent=t;el.classList.add('show');clearTimeout(el._t);el._t=setTimeout(()=>el.classList.remove('show'),2600)}
 const refresh=()=>window.archiveRefresh?.();
 async function saveBoard(b,nodes){const rec={id:b.id,type:'relation',kind:'board',name:b.name,work:b.work||'',nodes:(nodes||b.nodes||[]).map(n=>({cid:n.cid,x:Math.round(n.x),y:Math.round(n.y)})),notes:b.notes||[],hidden:b.hidden||[],pnodes:(b.pnodes||[]).map(n=>({pid:n.pid,x:Math.round(n.x),y:Math.round(n.y)})),phide:b.phide||[],title:b.name,text:(b.notes||[]).map(n=>n.text).join(' ')};
  if(b.createdAt)rec.createdAt=b.createdAt;await R().put(rec);Object.assign(b,rec,{virtual:false});return b}
 async function saveLink(l){l.type='relation';l.kind='link';l.text=[l.memo,(l.events||[]).map(e=>e.text+' '+(e.kw||[]).join(' ')).join(' ')].filter(Boolean).join(' ');await R().put(l);return l}
 /* 감정선 그래프 */
 function graph(events,w=320,h=110,mini){const ev=[...(events||[])].filter(e=>e.lvl).sort(cmpWhen);if(!ev.length)return mini?'':'<p class="pday-none">사건 일지에 감정 강도를 적으면 감정선이 그려집니다.</p>';
  const px=36,py=mini?6:18,iw=w-px*2,ih=h-py*2,x=i=>px+(ev.length===1?iw/2:iw*i/(ev.length-1)),y=v=>py+ih*(1-(v-1)/4);
  const d=ev.map((e,i)=>`${i?'L':'M'}${x(i).toFixed(1)},${y(e.lvl).toFixed(1)}`).join(' ');
  return `<svg class="rgraph ${mini?'mini':''}" viewBox="0 0 ${w} ${h}" role="img" aria-label="감정선: ${esc(ev.map(e=>(e.when||'')+' '+(e.kw||[]).join('·')+' '+e.lvl).join(', '))}">
   ${mini?'':[1,3,5].map(v=>`<line x1="${px}" x2="${w-px}" y1="${y(v)}" y2="${y(v)}" class="rg-grid"/><text x="${px-8}" y="${y(v)+4}" class="rg-ax" text-anchor="end">${v}</text>`).join('')}
   <path d="${d}" class="rg-line"/>${ev.map((e,i)=>`<circle cx="${x(i)}" cy="${y(e.lvl)}" r="${mini?2.6:4.5}" class="rg-dot"/>${mini?'':`<text x="${x(i)}" y="${y(e.lvl)-10}" text-anchor="middle" class="rg-kw">${esc((e.kw||[])[0]||'')}</text><text x="${x(i)}" y="${h-2}" text-anchor="middle" class="rg-ax">${esc(String(e.when||'').slice(0,6))}</text>`}`).join('')}</svg>`}
 /* ── 배치판 목록 ── */
 async function viewRelations(v){await load();
  v.insertAdjacentHTML('beforeend',`<div class="wtools"><span class="pdiary-sum">배치판 ${cache.boards.length}개 · 관계 ${cache.links.length}개</span><button type="button" class="btn primary" data-rboard-new>＋ 배치판</button></div>`);
  if(!cache.boards.length){v.insertAdjacentHTML('beforeend',`<div class="panel area-empty"><b>아직 배치판이 없습니다</b><p>Characters에서 작품 키워드를 붙이면 작품마다 배치판이 자동으로 생깁니다. ＋ 배치판으로 직접 만들 수도 있습니다.</p></div>`);return}
  v.insertAdjacentHTML('beforeend',`<div class="rboards">${cache.boards.map(b=>{const ns=boardNodes(b),ids=new Set(ns.map(n=>n.cid)),ls=cache.links.filter(l=>ids.has(l.a)&&ids.has(l.b));
   return `<button type="button" class="panel rbcard" data-rboard-open="${esc(b.id)}"><span class="rbcard-t">${b.work?'📖 ':''}<b>${esc(b.name)}</b>${b.virtual?'<em>자동</em>':''}</span><span class="rbcard-av">${ns.slice(0,6).map(n=>avatar(ch(n.cid))).join('')}${ns.length>6?`<i>+${ns.length-6}</i>`:''}</span><span class="rbcard-m">인물 ${ns.length}명 · 관계 ${ls.length}개</span></button>`}).join('')}</div>`)}
 /* ── 배치판 페이지 ── */
 const view={zoom:0,linking:null,mode:'move'};
 async function viewBoardPage(v,id){await load();const b=cache.boards.find(x=>x.id===id);
  if(!b){window.archiveCrumb?.([['story','Story'],['story/relations','Relations'],['','찾을 수 없음']]);v.innerHTML='<div class="panel area-empty"><b>배치판을 찾지 못했습니다</b><p>작품 키워드가 바뀌었거나 삭제되었습니다.</p><button type="button" class="btn" data-area="story/relations">Relations로</button></div>';return}
  window.archiveCrumb?.([['story','Story'],['story/relations','Relations'],['',b.name]]);
  const nodes=boardNodes(b),ids=new Set(nodes.map(n=>n.cid)),links=cache.links.filter(l=>ids.has(l.a)&&ids.has(l.b)),ppl=boardPeople(b,nodes);
  const z0=view.zoom||fitZoom(v),inv=invOf(z0);
  const pos=id=>{const n=nodes.find(x=>x.cid===id);return {x:n.x+NW/2,y:n.y+32}};
  v.innerHTML=`<div class="wpage-h"><div><span class="wst big">${b.work?'작품 배치판':'배치판'}${b.virtual?' · 자동':''}</span><h2>${b.work?'📖 ':''}${esc(b.name)}</h2><h3>인물 ${nodes.length}명 · 관계 ${links.length}개</h3></div>${b.virtual?'':`<button type="button" class="btn" data-rboard-edit="${esc(b.id)}">편집</button>`}</div>
   <div class="rtools"><div class="wtoggle" role="group" aria-label="배치판 도구"><button type="button" data-rmode="move" class="${view.mode==='move'?'on':''}">✋ 옮기기</button><button type="button" data-rmode="link" class="${view.mode==='link'?'on':''}">🔗 연결</button></div>
    <button type="button" class="btn" data-rnode-add="${esc(b.id)}">＋ 인물</button><button type="button" class="btn" data-rnote-add="${esc(b.id)}">＋ 메모</button>${(b.phide||[]).length?`<button type="button" class="btn" data-rpunhide="${esc(b.id)}">숨긴 참고 인물 ${b.phide.length}명 다시 보기</button>`:''}
    <span class="rzoom"><button type="button" data-rzoom="-1" aria-label="축소">−</button><button type="button" data-rzoom="0" aria-label="화면에 맞추기">맞춤</button><button type="button" data-rzoom="1" aria-label="확대">＋</button></span></div>
   ${view.mode==='link'?`<p class="rhint">${view.linking?`<b>${esc(ch(view.linking)?.name||'')}</b>와(과) 연결할 인물을 누르세요.`:'연결할 두 인물을 차례로 누르세요. 이미 있는 연결선을 누르면 관계를 고칠 수 있습니다.'}</p>`:''}
   <div class="rwrap" id="rWrap"><div class="rstage" id="rStage" style="width:${W}px;height:${H}px">
    <svg class="rlines" width="${W}" height="${H}" viewBox="0 0 ${W} ${H}"><defs>${TYPES.concat([['x','#7C8DB5']]).map(([t,c],i)=>`<marker id="rm${i}" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" fill="${c}"/></marker>`).join('')}</defs>
     ${ppl.flatMap(pn=>pn.cs.map(cid=>{const p={x:pn.x+NW/2,y:pn.y+32},q=pos(cid);return `<line x1="${p.x}" y1="${p.y}" x2="${q.x}" y2="${q.y}" class="rl-ref"/>`})).join('')}
     ${links.map(l=>{const p=pos(l.a),q=pos(l.b),dx=q.x-p.x,dy=q.y-p.y,len=Math.hypot(dx,dy)||1,ux=dx/len,uy=dy/len,o=NW/2+4;const oo=(36)*inv;const x1=p.x+ux*oo,y1=p.y+uy*oo,x2=q.x-ux*oo,y2=q.y-uy*oo;
      const mi=Math.max(0,TYPES.findIndex(t=>t[0]===l.rtype));const mk=TYPES.some(t=>t[0]===l.rtype)?mi:TYPES.length;const c=tColor(l.rtype);
      return `<g class="rline" data-rlink="${esc(l.id)}"><line x1="${x1}" y1="${y1}" x2="${x2}" y2="${y2}" class="rl-hit"/><line x1="${x1}" y1="${y1}" x2="${x2}" y2="${y2}" stroke="${c}" class="rl" ${['ab','both'].includes(l.dir)?`marker-end="url(#rm${mk})"`:''} ${['ba','both'].includes(l.dir)?`marker-start="url(#rm${mk})"`:''}/></g>`}).join('')}</svg>
    ${links.map(l=>{const p=pos(l.a),q=pos(l.b);const last=[...(l.events||[])].sort(cmpWhen).pop();return `<button type="button" class="rlabel" data-rlink="${esc(l.id)}" style="left:${(p.x+q.x)/2}px;top:${(p.y+q.y)/2}px;--c:${tColor(l.rtype)}">${esc(l.rtype||'관계')}${last&&(last.kw||[])[0]?` · ${esc(last.kw[0])}`:''}${(l.events||[]).length?`<i>${l.events.length}</i>`:''}</button>`}).join('')}
    ${(b.notes||[]).map(n=>`<div class="rnote" data-rnote="${esc(n.id)}" style="left:${n.x}px;top:${n.y}px"><p>${esc(n.text).replace(/\n/g,'<br>')}</p></div>`).join('')}
    ${nodes.map(n=>{const c=ch(n.cid);return `<div class="rnode ${view.linking===c.id?'sel':''}" data-rnode="${esc(c.id)}" style="left:${n.x}px;top:${n.y}px">${avatar(c)}<b>${esc(c.name)}</b>${c.role?`<em>${esc(c.role)}</em>`:''}</div>`}).join('')}
    ${ppl.map(pn=>`<div class="rpnode" data-rperson="${esc(pn.pid)}" style="left:${pn.x}px;top:${pn.y}px">${pav(pn.p)}<b>${esc(pn.p.name)}</b><em>참고 인물</em></div>`).join('')}
   </div></div>
   <section class="pday-sec"><div class="pday-h"><h4>관계 · 감정선 <span>${links.length}</span></h4></div>
    ${links.length?`<div class="rlist">${links.map(l=>{const A=ch(l.a),B=ch(l.b),arrow={ab:'→',ba:'←',both:'↔',none:'—'}[l.dir||'none'];const ev=[...(l.events||[])].sort(cmpWhen);
     return `<button type="button" class="panel rlcard" data-rlink="${esc(l.id)}"><span class="rlcard-t"><b>${esc(A?.name)}</b> <i>${arrow}</i> <b>${esc(B?.name)}</b><em style="--c:${tColor(l.rtype)}">${esc(l.rtype||'관계 미정')}</em></span>${graph(l.events,280,42,true)}<span class="rlcard-m">${ev.length?ev.map(e=>(e.kw||[])[0]).filter(Boolean).slice(-4).join(' → ')||`사건 ${ev.length}개`:'사건 일지 없음'}</span></button>`}).join('')}</div>`:'<p class="pday-none">연결 모드에서 두 인물을 차례로 누르면 연결선이 생깁니다.</p>'}</section>`;
  b._ppl=ppl;setupStage(v,b,nodes)}
 /* 화면에 맞춘 배율 — 휴대폰은 너무 작아지지 않게 0.5 이상(좌우로 밀어서 보기), 인물·라벨은 배율의 역수만큼 키워 읽기 쉽게 */
 function fitZoom(wrap){const w=(wrap.clientWidth||360)-4;return Math.min(1,Math.max(w<700?.5:.35,w/W))}
 const invOf=z=>Math.min(1.7,Math.max(1,1/z));
 function setupStage(v,b,nodes){const wrap=v.querySelector('#rWrap'),stage=v.querySelector('#rStage');if(!wrap||!stage)return;
  const apply=()=>{const z=view.zoom||fitZoom(wrap);stage.style.transform=`scale(${z})`;stage.style.setProperty('--inv',invOf(z));wrap.style.height=Math.round(H*z+4)+'px';stage.dataset.z=z;
   if(view.centered!==b.id+'|'+z){view.centered=b.id+'|'+z;wrap.scrollLeft=Math.max(0,(W*z-wrap.clientWidth)/2)}};apply();
  let drag=null;
  const z=()=>Number(stage.dataset.z)||1;
  stage.addEventListener('pointerdown',e=>{const el=e.target.closest('.rnode,.rnote,.rpnode');if(!el||(view.mode!=='move'&&!el.dataset.rperson))return;e.preventDefault();el.setPointerCapture(e.pointerId);
   drag={el,id:el.dataset.rnode||el.dataset.rnote||el.dataset.rperson,note:!!el.dataset.rnote,person:!!el.dataset.rperson,sx:e.clientX,sy:e.clientY,ox:parseFloat(el.style.left),oy:parseFloat(el.style.top),moved:false}});
  stage.addEventListener('pointermove',e=>{if(!drag)return;const dx=(e.clientX-drag.sx)/z(),dy=(e.clientY-drag.sy)/z();if(Math.abs(dx)+Math.abs(dy)>3)drag.moved=true;
   const x=Math.max(0,Math.min(W-(drag.note?150:NW),drag.ox+dx)),y=Math.max(0,Math.min(H-(drag.note?60:NW+24),drag.oy+dy));drag.el.style.left=x+'px';drag.el.style.top=y+'px'});
  const end=async()=>{if(!drag)return;const d=drag;drag=null;if(!d.moved){d.el.dispatchEvent(new CustomEvent('rtap',{bubbles:true}));return}
   const x=parseFloat(d.el.style.left),y=parseFloat(d.el.style.top);
   if(d.person){b.pnodes=[...(b.pnodes||[]).filter(n=>n.pid!==d.id),{pid:d.id,x,y}];await saveBoard(b,nodes)}
   else if(d.note){const n=(b.notes||[]).find(n=>n.id===d.id);if(n){n.x=Math.round(x);n.y=Math.round(y)}await saveBoard(b,nodes)}
   else{const n=nodes.find(n=>n.cid===d.id);if(n){n.x=x;n.y=y}await saveBoard(b,nodes)}refresh()};
  stage.addEventListener('pointerup',end);stage.addEventListener('pointercancel',()=>{drag=null});
  stage.addEventListener('rtap',e=>{const n=e.target.closest('.rnode,.rnote,.rpnode');if(n?.dataset.rperson)openPerson(n.dataset.rperson,b,nodes);else if(n?.dataset.rnode)openChar(n.dataset.rnode,b);else if(n?.dataset.rnote)noteSheet(b,n.dataset.rnote,nodes)});
  wrap.addEventListener('click',async e=>{if(view.mode!=='link')return;const n=e.target.closest('.rnode');if(!n)return;e.preventDefault();e.stopPropagation();const id=n.dataset.rnode;
   if(!view.linking){view.linking=id;refresh();return}if(view.linking===id){view.linking=null;refresh();return}
   const a=view.linking;view.linking=null;let l=linkOf(a,id);if(!l){l=await saveLink({id:uid(),a,b:id,rtype:'',dir:'both',memo:'',events:[]});cache.links.push(l)}refresh();linkSheet(l.id)})}
 function openPerson(pid,b,nodes){const p=(cache.people||[]).find(x=>x.id===pid);if(!p)return;const ids=new Set(nodes.map(n=>n.cid));const cs=(p.chars||[]).map(ch).filter(c=>c&&ids.has(c.id));
  const wrap=document.createElement('div');wrap.className='memo-sheet plan-sheet';wrap.setAttribute('role','dialog');document.body.append(wrap);document.body.classList.add('memo-open');
  const close=()=>{wrap.remove();document.body.classList.remove('memo-open')};
  wrap.innerHTML=`<div class="memo-panel plan-panel"><div class="memo-top"><button type="button" class="memo-x" data-o="close" aria-label="닫기">✕</button><span class="memo-kind">참고 인물</span><span class="memo-state"></span></div>
   <div class="ropen">${pav(p)}<div><b>${esc(p.name)}</b>${p.alias?` <em>${esc(p.alias)}</em>`:''}<p>${esc(p.desc||'')}</p></div></div>
   <h4 class="memo-h">이 배치판에서 참고한 캐릭터 <span>${cs.length}</span></h4>${cs.map(c=>`<div class="area-row"><span class="area-row-t">${esc(c.name)}</span><span class="area-row-m">${esc(c.role||'')}</span></div>`).join('')}
   <div class="plan-actions ropen-a"><button type="button" class="btn" data-o="hide">배치판에서 숨기기</button><button type="button" class="btn primary" data-o="page">인물 페이지</button></div></div>`;
  wrap.addEventListener('click',async e=>{const x=e.target.closest('[data-o]');if(!x)return;const k=x.dataset.o;if(k==='close')return close();
   if(k==='page'){close();const st=window.archiveArea;st.item=pid;window.archiveShow?.('person');return}
   if(k==='hide'){b.phide=[...new Set([...(b.phide||[]),pid])];b.pnodes=(b.pnodes||[]).filter(n=>n.pid!==pid);await saveBoard(b,nodes);close();toast('배치판에서 숨겼습니다. 인물과 연결은 그대로입니다.');refresh()}})}
 function openChar(cid,b){const c=ch(cid);if(!c)return;
  const wrap=document.createElement('div');wrap.className='memo-sheet plan-sheet';wrap.setAttribute('role','dialog');document.body.append(wrap);document.body.classList.add('memo-open');
  const close=()=>{wrap.remove();document.body.classList.remove('memo-open')};const ls=cache.links.filter(l=>l.a===cid||l.b===cid);
  wrap.innerHTML=`<div class="memo-panel plan-panel"><div class="memo-top"><button type="button" class="memo-x" data-o="close" aria-label="닫기">✕</button><span class="memo-kind">${esc(c.name)}</span><span class="memo-state"></span></div>
   <div class="ropen">${avatar(c)}<div><b>${esc(c.name)}</b>${c.role?` <em>${esc(c.role)}</em>`:''}<p>${esc(c.intro||'')}</p></div></div>
   <h4 class="memo-h">관계 <span>${ls.length}</span></h4>${ls.map(l=>{const o=ch(l.a===cid?l.b:l.a);return `<button type="button" class="area-row" data-o="link" data-v="${esc(l.id)}"><span class="area-row-t">${esc(o?.name||'')} · ${esc(l.rtype||'관계 미정')}</span><span class="area-row-m">사건 ${(l.events||[]).length}개</span></button>`}).join('')||'<p class="pday-none">아직 연결선이 없습니다.</p>'}
   <div class="plan-actions ropen-a"><button type="button" class="btn" data-o="hide">배치판에서 빼기</button><button type="button" class="btn primary" data-o="page">캐릭터 페이지</button></div></div>`;
  wrap.addEventListener('click',async e=>{const x=e.target.closest('[data-o]');if(!x)return;const k=x.dataset.o;if(k==='close')return close();
   if(k==='link'){close();linkSheet(x.dataset.v);return}
   if(k==='page'){close();const st=window.archiveArea;st.item=cid;window.archiveShow?.('char');return}
   if(k==='hide'){const nodes=boardNodes(b).filter(n=>n.cid!==cid);if(b.work)b.hidden=[...new Set([...(b.hidden||[]),cid])];await saveBoard(b,nodes);close();toast('배치판에서 뺐습니다. 캐릭터와 관계는 그대로입니다.');refresh()}})}
 /* ── 연결선 편집 ── */
 function candidates(l){const A=ch(l.a),B=ch(l.b);if(!A||!B)return [];const nm=c=>[c.name,c.alias].filter(Boolean);
  const has=(t,c)=>nm(c).some(n=>n&&t.includes(n));const used=new Set((l.events||[]).map(e=>e.src).filter(Boolean));const out=[];
  for(const r of cache.recs){const t=String(r.text||'');if(!has(t,A)||!has(t,B))continue;
   for(const w of cache.emo){if(!w.term||!t.includes(w.term))continue;const key=r.id+'|'+w.id;if(used.has(key))continue;const i=t.indexOf(w.term);
    out.push({key,rid:r.id,kind:r.type==='diary'?'일기':'메모',title:r.title||(r.date?r.date+' 일기':'제목 없음'),date:r.date||String(r.updatedAt||'').slice(0,10),term:w.term,lvl:w.intensity||3,snip:t.slice(Math.max(0,i-24),i+w.term.length+24)})}}
  return out.slice(0,20)}
 async function linkSheet(id){await load();const l=JSON.parse(JSON.stringify(cache.links.find(x=>x.id===id)||{}));if(!l.id)return;const A=ch(l.a),B=ch(l.b);
  let fm={when:'',text:'',kw:[],lvl:3,src:''};
  const wrap=document.createElement('div');wrap.className='memo-sheet plan-sheet rlink-sheet';wrap.setAttribute('role','dialog');wrap.setAttribute('aria-modal','true');document.body.append(wrap);document.body.classList.add('memo-open');
  const close=()=>{wrap.remove();document.body.classList.remove('memo-open')};
  const kwOpts=()=>[...new Set([...cache.emo.map(w=>w.term),...cache.links.flatMap(x=>(x.events||[]).flatMap(e=>e.kw||[])),...fm.kw])].slice(0,40);
  const keep=()=>{const q=s=>wrap.querySelector(`[data-l-in="${s}"]`);if(q('memo'))l.memo=q('memo').value;if(q('when')){fm.when=q('when').value;fm.text=q('text').value}const r=q('rtypeIn');if(r&&r.value.trim())l.rtype=r.value.trim()};
  const draw=()=>{const ev=[...(l.events||[])].sort(cmpWhen),cands=candidates(l);
   wrap.innerHTML=`<div class="memo-panel plan-panel"><div class="memo-top"><button type="button" class="memo-x" data-l="close" aria-label="닫기">✕</button><span class="memo-kind">${esc(A?.name)} · ${esc(B?.name)}</span><span class="memo-state"></span><button type="button" class="memo-ic danger" data-l="del" aria-label="연결선 삭제">🗑</button></div>
    <div class="plan-field"><label>관계 유형</label><div class="plan-chips">${TYPES.map(([t,c])=>`<button type="button" data-l="rtype" data-v="${esc(t)}" class="${l.rtype===t?'on':''}" style="--c:${c}">${esc(t)}</button>`).join('')}${l.rtype&&!TYPES.some(t=>t[0]===l.rtype)?`<button type="button" class="on" data-l="rtype" data-v="${esc(l.rtype)}">${esc(l.rtype)}</button>`:''}</div><input class="wtag-add" data-l-in="rtypeIn" placeholder="+ 직접 입력 (Enter)"></div>
    <div class="plan-field"><label>방향 <small>${esc(A?.name)} → ${esc(B?.name)} 기준</small></label><div class="plan-chips">${DIRS.map(([k,n])=>`<button type="button" data-l="dir" data-v="${k}" class="${(l.dir||'none')===k?'on':''}">${n}</button>`).join('')}</div></div>
    <div class="plan-field"><label>감정선</label><div class="panel rgraph-box">${graph(l.events,340,130)}</div></div>
    <div class="plan-field"><label>사건 일지 <small>시점 순</small></label>
     <div class="rev">${ev.map(e=>`<div class="rev-r"><span class="ctl-w">${esc(e.when||'—')}</span><div><p>${esc(e.text)}</p><span class="rev-k">${(e.kw||[]).map(k=>`<i>${esc(k)}</i>`).join('')}${e.lvl?`<b>강도 ${e.lvl}</b>`:''}${e.src?'<em>기록에서 가져옴</em>':''}</span></div><button type="button" class="cwc-x" data-l="evdel" data-v="${esc(e.id)}" aria-label="삭제">×</button></div>`).join('')||'<p class="pday-none">아직 사건이 없습니다.</p>'}</div>
     <div class="rev-add"><div class="ctl-add"><input class="wline" data-l-in="when" placeholder="시점 (예: 1부, 7살)" value="${esc(fm.when)}" maxlength="30"><input class="wline" data-l-in="text" placeholder="사건 · 상황" value="${esc(fm.text)}" maxlength="300"></div>
      <div class="plan-chips rkw">${kwOpts().map(k=>`<button type="button" data-l="kw" data-v="${esc(k)}" class="${fm.kw.includes(k)?'on':''}">${esc(k)}</button>`).join('')}<input class="wtag-add" data-l-in="kwIn" placeholder="+ 감정 키워드 (Enter)"></div>
      <div class="plan-chips"><span class="rlvl-l">감정 강도</span>${[1,2,3,4,5].map(n=>`<button type="button" data-l="lvl" data-v="${n}" class="${fm.lvl===n?'on':''}">${n}</button>`).join('')}<button type="button" class="btn primary" data-l="evadd">사건 추가</button></div></div></div>
    ${cands.length?`<div class="plan-field"><label>Diary · Memo에서 찾은 감정 키워드 후보 <small>두 인물이 함께 나오는 기록 · 눌러서 일지에 추가</small></label><div class="rcands">${cands.map(c=>`<button type="button" class="rcand" data-l="cand" data-v="${esc(c.key)}"><b>${esc(c.term)}</b><span>${esc(c.kind)} · ${esc(c.title)} · ${esc(c.date)}</span><em>…${esc(c.snip)}…</em></button>`).join('')}</div></div>`:''}
    <div class="plan-field"><label>자유 메모</label><textarea class="wta" data-l-in="memo" rows="3">${esc(l.memo||'')}</textarea></div>
    <div class="plan-actions"><button type="button" class="btn primary" data-l="save">저장</button></div></div>`};
  draw();
  const redraw=()=>{const y=wrap.querySelector('.memo-panel')?.scrollTop||0;draw();const p=wrap.querySelector('.memo-panel');if(p)p.scrollTop=y};
  wrap.addEventListener('keydown',e=>{if(e.key==='Escape')close();if(e.key!=='Enter'||e.isComposing)return;
   if(e.target.matches('[data-l-in="kwIn"]')){e.preventDefault();keep();const t=e.target.value.trim();if(t&&!fm.kw.includes(t))fm.kw.push(t);redraw()}
   if(e.target.matches('[data-l-in="rtypeIn"]')){e.preventDefault();keep();redraw()}
   if(e.target.matches('[data-l-in="text"]')){e.preventDefault();wrap.querySelector('[data-l="evadd"]').click()}});
  wrap.addEventListener('click',async e=>{const b=e.target.closest('[data-l]');if(!b)return;const k=b.dataset.l,v=b.dataset.v;if(k==='close')return close();keep();
   if(k==='rtype'){l.rtype=l.rtype===v?'':v;redraw();return}
   if(k==='dir'){l.dir=v;redraw();return}
   if(k==='kw'){fm.kw=fm.kw.includes(v)?fm.kw.filter(x=>x!==v):[...fm.kw,v];redraw();return}
   if(k==='lvl'){fm.lvl=Number(v);redraw();return}
   if(k==='evadd'){if(!fm.text.trim()&&!fm.kw.length){wrap.querySelector('[data-l-in="text"]').focus();toast('사건이나 감정 키워드를 적어 주세요.');return}
    l.events=[...(l.events||[]),{id:uid(),when:fm.when.trim(),text:fm.text.trim(),kw:fm.kw,lvl:fm.lvl,src:fm.src,at:new Date().toISOString()}];fm={when:fm.when,text:'',kw:[],lvl:3,src:''};await saveLink(l);redraw();toast('사건 일지에 추가했습니다.');return}
   if(k==='evdel'){l.events=(l.events||[]).filter(x=>x.id!==v);await saveLink(l);redraw();return}
   if(k==='cand'){const c=candidates(l).find(x=>x.key===v);if(!c)return;fm={when:c.date||'',text:`${c.kind} '${c.title}'에서: …${c.snip}…`,kw:[c.term],lvl:c.lvl,src:c.key};redraw();wrap.querySelector('[data-l-in="text"]')?.focus();toast('사건 칸에 채웠습니다. 확인 후 사건 추가를 눌러 주세요.');return}
   if(k==='del'){if(!confirm('이 연결선을 삭제할까요? 사건 일지도 함께 지워집니다.'))return;l.deletedAt=new Date().toISOString();await R().put(l);close();toast('연결선을 삭제했습니다.');refresh();return}
   if(k==='save'){await saveLink(l);close();toast('저장했습니다.');refresh()}});
 }
 /* ── 인물 추가 · 메모 · 배치판 편집 ── */
 async function addNodes(bid){await load();const b=cache.boards.find(x=>x.id===bid);if(!b)return;const nodes=boardNodes(b),have=new Set(nodes.map(n=>n.cid));const pick=new Set();
  const wrap=document.createElement('div');wrap.className='memo-sheet plan-sheet';wrap.setAttribute('role','dialog');document.body.append(wrap);document.body.classList.add('memo-open');
  const close=()=>{wrap.remove();document.body.classList.remove('memo-open')};const rest=cache.chars.filter(c=>!have.has(c.id)).sort((a,b)=>String(a.name).localeCompare(String(b.name),'ko'));
  wrap.innerHTML=`<div class="memo-panel plan-panel"><div class="memo-top"><button type="button" class="memo-x" data-n="close" aria-label="닫기">✕</button><span class="memo-kind">인물 놓기 · ${esc(b.name)}</span><span class="memo-state"></span></div>
   <div class="cpicks">${rest.map(c=>`<button type="button" class="cpick rpick" data-n="c" data-v="${esc(c.id)}">${avatar(c)}<b>${esc(c.name)}</b><span>${esc([c.role,(c.works||[]).join(', ')].filter(Boolean).join(' · '))}</span></button>`).join('')||'<p class="pday-none">놓을 수 있는 캐릭터가 모두 배치판에 있습니다. Characters에서 새 캐릭터를 만들어 주세요.</p>'}</div>
   <div class="plan-actions"><button type="button" class="btn primary" data-n="done">놓기</button></div></div>`;
  wrap.addEventListener('click',async e=>{const x=e.target.closest('[data-n]');if(!x)return;const k=x.dataset.n;if(k==='close')return close();
   if(k==='c'){const v=x.dataset.v;pick.has(v)?pick.delete(v):pick.add(v);x.classList.toggle('on');return}
   if(k==='done'){if(!pick.size)return close();let i=0;for(const cid of pick){nodes.push({cid,x:40+(i%6)*130,y:H-NW-50-Math.floor(i/6)*130});i++}b.hidden=(b.hidden||[]).filter(h=>!pick.has(h));await saveBoard(b,nodes);close();toast(`인물 ${pick.size}명을 놓았습니다.`);refresh()}})}
 async function noteSheet(b,nid,nodes){const n=nid?(b.notes||[]).find(x=>x.id===nid):null;
  const wrap=document.createElement('div');wrap.className='memo-sheet plan-sheet';wrap.setAttribute('role','dialog');document.body.append(wrap);document.body.classList.add('memo-open');
  const close=()=>{wrap.remove();document.body.classList.remove('memo-open')};
  wrap.innerHTML=`<div class="memo-panel plan-panel"><div class="memo-top"><button type="button" class="memo-x" data-m="close" aria-label="닫기">✕</button><span class="memo-kind">배치판 메모</span><span class="memo-state"></span>${n?'<button type="button" class="memo-ic danger" data-m="del" aria-label="메모 삭제">🗑</button>':''}</div>
   <textarea class="wta" data-m-in rows="5" placeholder="필요한 곳에 붙여 둘 메모">${esc(n?.text||'')}</textarea><div class="plan-actions"><button type="button" class="btn primary" data-m="save">${n?'저장':'붙이기'}</button></div></div>`;
  setTimeout(()=>wrap.querySelector('[data-m-in]')?.focus(),40);
  wrap.addEventListener('click',async e=>{const x=e.target.closest('[data-m]');if(!x)return;const k=x.dataset.m;if(k==='close')return close();const t=wrap.querySelector('[data-m-in]').value.trim();
   if(k==='del'){b.notes=(b.notes||[]).filter(y=>y.id!==nid);await saveBoard(b,nodes||boardNodes(b));close();refresh();return}
   if(k==='save'){if(!t)return close();if(n)n.text=t;else b.notes=[...(b.notes||[]),{id:uid(),text:t,x:W/2-75,y:24+((b.notes||[]).length%5)*70}];await saveBoard(b,nodes||boardNodes(b));close();refresh()}})}
 async function boardSheet(b){await load();const isNew=!b;b=b?{...b}:{id:'rb-'+uid(),name:'',work:'',nodes:[],notes:[],hidden:[]};const works=[...new Set(cache.chars.flatMap(c=>c.works||[]))];
  const wrap=document.createElement('div');wrap.className='memo-sheet plan-sheet';wrap.setAttribute('role','dialog');document.body.append(wrap);document.body.classList.add('memo-open');
  const close=()=>{wrap.remove();document.body.classList.remove('memo-open')};
  wrap.innerHTML=`<div class="memo-panel plan-panel"><div class="memo-top"><button type="button" class="memo-x" data-b="close" aria-label="닫기">✕</button><span class="memo-kind">배치판</span><span class="memo-state"></span>${isNew?'':'<button type="button" class="memo-ic danger" data-b="del" aria-label="배치판 삭제">🗑</button>'}</div>
   <input class="memo-title" data-b-in="name" value="${esc(b.name)}" placeholder="배치판 이름 (예: 1부 관계, 가문 관계도)" maxlength="40">
   <div class="plan-field"><label>작품 키워드 <small>(고르면 그 작품 인물이 자동으로 놓입니다)</small></label><div class="plan-chips"><button type="button" data-b="work" data-v="" class="${!b.work?'on':''}">선택 안 함</button>${works.map(w=>`<button type="button" data-b="work" data-v="${esc(w)}" class="${b.work===w?'on':''}">📖 ${esc(w)}</button>`).join('')}</div></div>
   <div class="plan-actions"><button type="button" class="btn primary" data-b="save">${isNew?'만들기':'저장'}</button></div></div>`;
  setTimeout(()=>wrap.querySelector('[data-b-in]')?.focus(),40);
  wrap.addEventListener('click',async e=>{const x=e.target.closest('[data-b]');if(!x)return;const k=x.dataset.b;if(k==='close')return close();b.name=wrap.querySelector('[data-b-in]').value.trim();
   if(k==='work'){b.work=x.dataset.v;wrap.querySelectorAll('[data-b="work"]').forEach(y=>y.classList.toggle('on',y===x));return}
   if(k==='del'){if(!confirm(`'${b.name}' 배치판을 삭제할까요? 캐릭터와 연결선은 그대로 남습니다.`))return;await R().put({...b,type:'relation',kind:'board',deletedAt:new Date().toISOString()});close();window.archiveShow?.('story','relations');return}
   if(k==='save'){if(!b.name){toast('이름을 적어 주세요.');return}await saveBoard(b,b.nodes);close();toast(isNew?'배치판을 만들었습니다.':'저장했습니다.');if(isNew){window.archiveArea.item=b.id;window.archiveShow?.('rboard')}else refresh()}})}
 /* ── 클릭 ── */
 document.addEventListener('click',e=>{const t=e.target;let b;const stop=()=>{e.preventDefault();e.stopImmediatePropagation()};
  if((b=t.closest('[data-rboard-open]'))){stop();view.linking=null;view.zoom=0;window.archiveArea.item=b.dataset.rboardOpen;window.archiveShow?.('rboard');return}
  if((b=t.closest('[data-rboard-new]'))){stop();boardSheet(null);return}
  if((b=t.closest('[data-rboard-edit]'))){stop();load().then(()=>{const x=cache.boards.find(y=>y.id===b.dataset.rboardEdit);if(x)boardSheet(x)});return}
  if((b=t.closest('[data-rmode]'))){stop();view.mode=b.dataset.rmode;view.linking=null;refresh();return}
  if((b=t.closest('[data-rzoom]'))){stop();const wrap=document.getElementById('rWrap');const cur=view.zoom||fitZoom(wrap);const d=Number(b.dataset.rzoom);view.zoom=d===0?0:Math.max(.35,Math.min(1.6,+(cur+d*.15).toFixed(2)));refresh();return}
  if((b=t.closest('[data-rnode-add]'))){stop();addNodes(b.dataset.rnodeAdd);return}
  if((b=t.closest('[data-rpunhide]'))){stop();load().then(async()=>{const x=cache.boards.find(y=>y.id===b.dataset.rpunhide);if(!x)return;x.phide=[];await saveBoard(x,boardNodes(x));toast('숨긴 참고 인물을 다시 보이게 했습니다.');refresh()});return}
  if((b=t.closest('[data-rnote-add]'))){stop();load().then(()=>{const x=cache.boards.find(y=>y.id===b.dataset.rnoteAdd);if(x)noteSheet(x,null)});return}
  if((b=t.closest('[data-rlink]'))){if(b.closest('.memo-sheet'))return;stop();linkSheet(b.dataset.rlink);return}
 },true);
 window.archiveViews=Object.assign(window.archiveViews||{},{relations:viewRelations});
 window.archiveRel={load,viewBoardPage,boardSheet,addNodes,graph};
})();
''',
 'rel.css': r'''/* rel-20261219: Story · Relations (인물 관계도 배치판) */
.rav{flex:0 0 auto;width:52px;height:52px;border-radius:16px;object-fit:cover;display:inline-flex;align-items:center;justify-content:center;color:#fff;font-size:20px;font-weight:700;box-shadow:0 3px 10px rgba(22,36,74,.14)}
/* 목록 */
.rboards{display:grid;grid-template-columns:repeat(auto-fill,minmax(260px,1fr));gap:12px}
@media (max-width:699px){.rboards{grid-template-columns:1fr}}
.rbcard{display:flex;flex-direction:column;align-items:flex-start;gap:10px;text-align:left;font:inherit;cursor:pointer;padding:16px!important;color:#16244A}
.rbcard-t{display:flex;align-items:center;gap:6px;font-size:16px}
.rbcard-t em{font-style:normal;font-size:11px;font-weight:700;color:#0E7A6C;background:#DDF3EF;border-radius:999px;padding:1px 8px}
.rbcard-av{display:flex;align-items:center}
.rbcard-av .rav{width:38px;height:38px;border-radius:50%;font-size:15px;border:2px solid #fff;margin-right:-8px}
.rbcard-av i{font-style:normal;font-size:12px;color:#5B6B90;margin-left:14px}
.rbcard-m{font-size:12.5px;color:#5B6B90}
/* 도구 */
.rtools{display:flex;align-items:center;gap:8px;flex-wrap:wrap;margin:0 0 10px}
.rtools>.btn{min-height:42px}
.rzoom{margin-left:auto;display:flex;gap:3px;padding:3px;border-radius:14px;background:#E6ECF8}
.rzoom button{min-width:40px;min-height:38px;border:0;border-radius:11px;background:transparent;font:inherit;font-size:14px;color:#1E50E6;cursor:pointer;padding:0 8px}
.rzoom button:hover{background:#fff}
@media (max-width:699px){.rzoom{margin-left:0}}
.rhint{margin:0 0 10px;padding:10px 14px;border-radius:12px;background:#FFF4E5;color:#8A5300;font-size:13.5px}
/* 배치판 */
.rwrap{position:relative;overflow:auto;border-radius:22px;border:1px solid rgba(255,255,255,.9);background:
 radial-gradient(circle,rgba(30,80,230,.13) 1px,transparent 1.3px) 0 0/24px 24px,rgba(255,255,255,.55);box-shadow:inset 0 1px 0 #fff,0 8px 24px rgba(30,80,230,.06);margin-bottom:16px;-webkit-overflow-scrolling:touch}
.rstage{position:relative;transform-origin:0 0}
.rlines{position:absolute;left:0;top:0;overflow:visible}
.rl{stroke-width:3;stroke-linecap:round}
.rl-hit{stroke:transparent;stroke-width:22;cursor:pointer}
.rline:hover .rl{stroke-width:4.5}
.rnode{position:absolute;width:96px;transform:scale(var(--inv,1));transform-origin:50% 32px;display:flex;flex-direction:column;align-items:center;gap:4px;cursor:grab;touch-action:none;user-select:none;-webkit-user-select:none;text-align:center;z-index:2}
.rnode .rav{width:64px;height:64px;border-radius:50%;font-size:24px;border:3px solid #fff}
.rnode b{font-size:14px;color:#16244A;background:rgba(255,255,255,.92);border-radius:999px;padding:2px 10px;box-shadow:0 2px 6px rgba(22,36,74,.1);max-width:120px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.rnode em{font-style:normal;font-size:10.5px;font-weight:700;color:#1E50E6}
.rnode:active{cursor:grabbing}
.rnode.sel .rav{box-shadow:0 0 0 4px #FF5C1F}
.rlabel{position:absolute;transform:translate(-50%,-50%) scale(var(--inv,1));z-index:3;border:2px solid var(--c);background:#fff;color:#16244A;border-radius:999px;font:inherit;font-size:12.5px;font-weight:700;padding:3px 10px;cursor:pointer;white-space:nowrap;display:inline-flex;align-items:center;gap:4px;box-shadow:0 2px 8px rgba(22,36,74,.12)}
.rlabel i{font-style:normal;font-size:10.5px;color:#fff;background:var(--c);border-radius:999px;padding:0 6px}
.rnote{position:absolute;width:150px;min-height:50px;padding:8px 10px;border-radius:10px;background:#FFF6C8;border:1px solid #F0DE8A;box-shadow:0 4px 10px rgba(120,90,0,.12);font-size:12.5px;line-height:1.45;color:#4D3E00;cursor:grab;touch-action:none;user-select:none;z-index:1;transform:rotate(-1.2deg) scale(var(--inv,1));transform-origin:0 0}
.rnote p{margin:0}
/* 관계 목록 */
.rlist{display:grid;grid-template-columns:repeat(auto-fill,minmax(300px,1fr));gap:10px}
@media (max-width:699px){.rlist{grid-template-columns:1fr}}
.rlcard{display:flex;flex-direction:column;align-items:stretch;gap:6px;text-align:left;font:inherit;cursor:pointer;padding:12px 14px!important;color:#16244A}
.rlcard-t{display:flex;align-items:center;gap:6px;flex-wrap:wrap;font-size:15px}
.rlcard-t i{font-style:normal;color:#5B6B90}
.rlcard-t em{font-style:normal;margin-left:auto;font-size:11.5px;font-weight:700;color:#fff;background:var(--c);border-radius:999px;padding:2px 9px}
.rlcard-m{font-size:12.5px;color:#5B6B90}
/* 감정선 */
.rgraph{width:100%;height:auto;display:block}
.rgraph.mini{height:42px}
.rg-grid{stroke:rgba(30,80,230,.12);stroke-dasharray:3 4}
.rg-ax{font-size:10px;fill:#8A97B8}
.rg-line{fill:none;stroke:#FF5C1F;stroke-width:2.5;stroke-linejoin:round;stroke-linecap:round}
.rg-dot{fill:#fff;stroke:#FF5C1F;stroke-width:2.2}
.rg-kw{font-size:11px;font-weight:700;fill:#16244A}
.rgraph-box{padding:8px 10px!important}
/* 연결선 편집 */
.rlink-sheet .plan-chips button[style*="--c"].on{background:var(--c);border-color:var(--c)}
.rev{display:flex;flex-direction:column;gap:2px;margin-bottom:8px}
.rev-r{display:grid;grid-template-columns:80px 1fr auto;gap:10px;align-items:start;padding:8px 0;border-bottom:1px solid rgba(30,80,230,.07)}
.rev-r p{margin:0 0 4px;font-size:14px;line-height:1.5;color:#16244A}
.rev-k{display:flex;flex-wrap:wrap;gap:4px;align-items:center}
.rev-k i{font-style:normal;font-size:11.5px;color:#D2470F;background:#FFE9E0;border-radius:999px;padding:1px 8px}
.rev-k b{font-size:11.5px;color:#5B6B90}
.rev-k em{font-style:normal;font-size:11px;color:#0E7A6C}
.rev-add{display:flex;flex-direction:column;gap:8px;padding:10px;border-radius:14px;background:rgba(230,236,248,.55)}
.rev-add .ctl-add{margin-top:0}
.rlvl-l{font-size:12.5px;color:#5B6B90;font-weight:600;margin-right:2px}
.rev-add .btn{margin-left:auto;min-height:40px}
.rkw button{min-height:34px;padding:0 11px;font-size:13px}
.rcands{display:flex;flex-direction:column;gap:6px}
.rcand{display:grid;grid-template-columns:auto 1fr;column-gap:10px;text-align:left;font:inherit;border:1px dashed #F0B49B;border-radius:12px;background:#FFF8F4;padding:8px 12px;cursor:pointer}
.rcand b{grid-row:1/3;align-self:center;font-size:15px;color:#D2470F}
.rcand span{font-size:12px;color:#5B6B90}
.rcand em{font-style:normal;font-size:12.5px;color:#16244A;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
/* 인물 창 */
.ropen{display:flex;gap:12px;align-items:center}
.ropen b{font-size:17px;color:#16244A}.ropen em{font-style:normal;font-size:12px;color:#1E50E6}
.ropen p{margin:4px 0 0;font-size:13.5px;color:#5B6B90}
.ropen-a{gap:8px}
.rpick{grid-template-columns:auto auto 1fr!important;align-items:center}
.rpick .rav{width:36px;height:36px;border-radius:50%;font-size:14px;grid-row:1/3}
.rpick b{grid-row:1/3}
/* link-20261220: 참고 인물(People) */
.rpnode{position:absolute;width:96px;transform:scale(var(--inv,1));transform-origin:50% 32px;display:flex;flex-direction:column;align-items:center;gap:4px;cursor:grab;touch-action:none;user-select:none;-webkit-user-select:none;text-align:center;z-index:2}
.rpav{display:flex;align-items:center;justify-content:center;width:56px;height:56px;border-radius:50%;font-size:21px;font-weight:700;color:#1E50E6;background:linear-gradient(135deg,#EEF3FF,#F5EEFF);border:2.5px dashed #8EA6E8}
.rpnode b{font-size:13px;color:#3A4A6E;background:rgba(255,255,255,.9);border-radius:999px;padding:2px 10px;border:1px dashed #B5C4EA;max-width:120px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.rpnode em{font-style:normal;font-size:10px;font-weight:700;color:#7C8DB5}
.rl-ref{stroke:#9AABD6;stroke-width:2;stroke-dasharray:6 6;fill:none}
.ropen .rpav{flex:0 0 56px}
/* icon-20261220 */
img.rpav{object-fit:cover;padding:0;background:#fff}
''',
 'kw.js': r'''/* kw-20261220: 4단계 키워드 모아보기
   - 모으는 곳: 인물(키워드 메모 · 태그) · 캐릭터(키워드 칸 · 칸 메모의 #태그) · 단어(다시 찾기 태그) · 메모 · 브레인스토밍(#태그)
   - 키워드 페이지(#/@kw/키워드): 종류별 묶음 · 종류 거르기 · 함께 쓰인 키워드
   - 키워드 목록(#/@kw/*): 많이 쓴 순 · 가나다순 · 최근 순, 많이 쓴 키워드일수록 크게
   - 여는 곳: 화면 어디서든 #태그 누르기 · 홈 검색창에 #로 시작해 검색 · 홈 맨 아래 '키워드 모아보기' 줄 */
(()=>{
 if(window.SCRAP_GUEST_MODE)return;
 const R=()=>window.archiveRecords;
 const esc=s=>String(s??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
 const norm=t=>String(t||'').replace(/^#+/,'').trim();
 const key=t=>norm(t).toLowerCase();
 const kwList=t=>[...new Set(String(t||'').split(/[\s,，、#]+/).map(x=>x.trim()).filter(Boolean))];
 const hashIn=t=>[...String(t||'').matchAll(/#([^\s#,，、.!?()[\]{}<>"'`]{1,30})/g)].map(m=>m[1]);
 const WORDTAG=['genre','mood','feel','dir','style','situ','assoc'];
 const GROUPS=[['person','인물'],['character','캐릭터'],['word','단어'],['memo','메모']];
 /* ── 모으기 ── */
 let idx=null;
 async function collect(){const all=await R().all();const map=new Map();
  const add=(t,r,g,via)=>{const k=key(t);if(!k)return;let e=map.get(k);if(!e){e={k,label:norm(t),items:new Map(),last:''};map.set(k,e)}
   if(!e.items.has(r.id))e.items.set(r.id,{r,g,via});const u=String(r.updatedAt||'');if(u>e.last)e.last=u};
  for(const r of all){
   if(r.type==='person'){(r.tags||[]).forEach(t=>add(t,r,'person','태그'));(r.notes||[]).filter(n=>n.kind==='키워드').forEach(n=>kwList(n.text).forEach(t=>add(t,r,'person','키워드')))}
   else if(r.type==='character'){(r.secs||[]).forEach(s=>{const ws=s.title==='키워드'?kwList(s.memo):hashIn(s.memo);ws.forEach(t=>add(t,r,'character',s.title==='키워드'?'키워드 칸':s.title+' 칸'))})}
   else if(r.type==='word'){WORDTAG.forEach(f=>(r[f]||[]).forEach(t=>add(t,r,'word','다시 찾기 태그')))}
   else if(r.type==='memo'||r.type==='idea'){(r.tags||[]).forEach(t=>add(t,r,'memo',r.type==='idea'?'브레인스토밍':'메모'))}}
  idx=map;return map}
 const titleOf=r=>r.type==='word'?r.term:r.type==='person'||r.type==='character'?r.name:(r.title||String(r.text||'').slice(0,40)||'제목 없음');
 const subOf=(r,via)=>{if(r.type==='word')return r.meaning||'';if(r.type==='person')return [r.desc,via].filter(Boolean).join(' · ');if(r.type==='character')return [r.role,via].filter(Boolean).join(' · ');return String(r.text||'').replace(/\s+/g,' ').slice(0,60)};
 const openAttr=r=>r.type==='person'?`data-person-open="${esc(r.id)}"`:r.type==='character'?`data-char-open="${esc(r.id)}"`:r.type==='word'?`data-word-open="${esc(r.id)}"`:`data-memo-open="${esc(r.id)}"`;
 const ini=r=>esc(String(titleOf(r)||'?').trim().slice(0,1));
 const icOf=x=>{const img=x.r.type==='person'?x.r.icon:x.r.type==='character'?x.r.cover:'';return img?`<img class="kw-ic ${x.g} kw-img" src="${esc(img)}" alt="">`:`<span class="kw-ic ${x.g}">${ini(x.r)}</span>`};
 const badge=(r,via)=>r.type==='person'?'인물':r.type==='character'?'캐릭터':r.type==='word'?'단어':via==='브레인스토밍'?'브레인스토밍':'메모';
 /* ── 이동 ── */
 function openKw(t){const st=window.archiveArea;if(!st)return;st.item=t==='*'?'*':norm(t);window.archiveShow?.('kw')}
 /* ── 화면 ── */
 const ui={filter:'',sort:(()=>{try{return localStorage.getItem('kw-sort')||'count'}catch{return 'count'}})(),q:''};
 async function view(v,item){await collect();if(item==='*'||!item){listPage(v);return}
  if(ui.last!==key(item)){ui.filter='';ui.last=key(item)}
  const e=idx.get(key(item));window.archiveCrumb?.([['kw','키워드 모아보기'],['','#'+norm(item)]]);
  if(!e){v.innerHTML=`<div class="wpage-h"><div><span class="wst big">키워드</span><h2 class="wterm">#${esc(norm(item))}</h2><h3>이 키워드가 붙은 기록이 없습니다.</h3></div></div><button type="button" class="btn" data-kw-open="*">키워드 모아보기</button>`;return}
  const items=[...e.items.values()];const cnt=g=>items.filter(x=>x.g===g).length;if(ui.filter&&!cnt(ui.filter))ui.filter='';
  const rel=new Map();items.forEach(x=>{for(const [k2,e2] of idx){if(k2!==e.k&&e2.items.has(x.r.id))rel.set(k2,(rel.get(k2)||0)+1)}});
  const relTop=[...rel.entries()].sort((a,b)=>b[1]-a[1]).slice(0,10);
  const row=x=>`<button type="button" class="panel kw-row" ${openAttr(x.r)}>${icOf(x)}<span class="kw-row-b"><b>${esc(titleOf(x.r))}</b><span>${esc(subOf(x.r,x.via))}</span></span><em>${esc(badge(x.r,x.via))}</em></button>`;
  v.innerHTML=`<div class="wpage-h"><div><span class="wst big">키워드</span><h2 class="wterm">#${esc(e.label)}</h2><h3>기록 ${items.length}개 · ${GROUPS.filter(([g])=>cnt(g)).map(([g,n])=>`${n} ${cnt(g)}`).join(' · ')}</h3></div></div>
   <div class="plan-chips kw-f"><button type="button" data-kwf="" class="${ui.filter?'':'on'}">전체 ${items.length}</button>${GROUPS.filter(([g])=>cnt(g)).map(([g,n])=>`<button type="button" data-kwf="${g}" class="${ui.filter===g?'on':''}">${n} ${cnt(g)}</button>`).join('')}</div>
   ${GROUPS.filter(([g])=>cnt(g)&&(!ui.filter||ui.filter===g)).map(([g,n])=>`<h4 class="memo-h">${n} <span>${cnt(g)}</span></h4>${items.filter(x=>x.g===g).sort((a,b)=>String(b.r.updatedAt||'').localeCompare(String(a.r.updatedAt||''))).map(row).join('')}`).join('')}
   ${relTop.length?`<div class="kw-rel"><span>함께 쓰인 키워드</span>${relTop.map(([k2,n])=>`<button type="button" class="kw-tag" data-kw-open="${esc(idx.get(k2).label)}">#${esc(idx.get(k2).label)} <i>${n}</i></button>`).join('')}</div>`:''}`}
 function listPage(v){window.archiveCrumb?.([['','키워드 모아보기']]);const all=[...idx.values()];const total=new Set(all.flatMap(e=>[...e.items.keys()])).size;
  const draw=()=>{const q=key(ui.q);const l=all.filter(e=>!q||e.k.includes(q)).sort(ui.sort==='name'?(a,b)=>a.label.localeCompare(b.label,'ko'):ui.sort==='recent'?(a,b)=>b.last.localeCompare(a.last)||b.items.size-a.items.size:(a,b)=>b.items.size-a.items.size||a.label.localeCompare(b.label,'ko'));
   const sizes=[...all].map(e=>e.items.size).sort((a,b)=>b-a),t1=sizes[Math.floor(sizes.length*.15)]||99,t2=sizes[Math.floor(sizes.length*.4)]||99;
   const by=e=>GROUPS.map(([g,n])=>{const c=[...e.items.values()].filter(x=>x.g===g).length;return c?`${n} ${c}`:''}).filter(Boolean).join(' · ');
   body.innerHTML=l.length?`<div class="panel kw-cloud">${l.map(e=>{const n=e.items.size;return `<button type="button" class="kw-tag ${n>=t1&&n>1?'l':n>=t2&&n>1?'m':''}" data-kw-open="${esc(e.label)}">#${esc(e.label)} <i>${n}</i></button>`}).join('')}</div>
    <div class="kw-list">${l.map(e=>`<button type="button" class="panel kw-li" data-kw-open="${esc(e.label)}"><b>#${esc(e.label)}</b><span>${esc(by(e))}</span><em>${e.items.size}</em></button>`).join('')}</div>`
    :`<div class="panel area-empty"><b>${all.length?'맞는 키워드가 없습니다':'아직 키워드가 없습니다'}</b><p>인물의 키워드 메모 · 단어의 다시 찾기 태그 · 메모의 #태그 · 캐릭터의 키워드 칸이 여기에 모입니다.</p></div>`};
  v.innerHTML=`<div class="wpage-h"><div><span class="wst big">키워드</span><h2 class="wterm">키워드 모아보기</h2><h3>키워드 ${all.length}개 · 기록 ${total}개</h3></div></div>
   <div class="memo-tools"><input id="kwQ" type="search" placeholder="키워드 검색" value="${esc(ui.q)}" autocomplete="off"></div>
   <div class="ppl-sort kw-sort" role="group" aria-label="정렬">${[['count','많이 쓴 순'],['name','가나다순'],['recent','최근 순']].map(([k,n])=>`<button type="button" data-kwsort="${k}" class="${ui.sort===k?'on':''}">${n}</button>`).join('')}</div><div id="kwBody"></div>`;
  const body=v.querySelector('#kwBody');draw();v.querySelector('#kwQ').addEventListener('input',e=>{ui.q=e.target.value;draw()})}
 /* ── 홈 줄 · 검색 추천 ── */
 async function addHomeRow(){const body=document.getElementById('areaHomeBody');if(!body||!body.querySelector('.area-cards')||body.querySelector('.kw-homerow'))return;
  const html=`<button type="button" class="panel kw-homerow" data-kw-open="*"><span class="kw-hic" aria-hidden="true">🏷</span><b>키워드 모아보기</b><span class="muted" data-kw-n>…</span><span class="muted">열기 →</span></button>`;
  const tr=body.querySelector('.rtrash-row');if(tr)tr.insertAdjacentHTML('beforebegin',html);else body.insertAdjacentHTML('beforeend',html);
  try{await collect();const n=document.querySelector('.kw-homerow [data-kw-n]');if(n)n.textContent=idx.size?`${idx.size}개`:'아직 없음'}catch{}}
 let sugSeq=0;
 async function suggest(inp){const s=inp.closest('.area-search');if(!s)return;let box=s.nextElementSibling?.classList.contains('kw-drop')?s.nextElementSibling:null;const v=inp.value.trim();
  if(!v.startsWith('#')){box?.remove();return}const seq=++sugSeq;await collect();if(seq!==sugSeq)return;const q=key(v);
  const l=[...idx.values()].filter(e=>!q||e.k.includes(q)).sort((a,b)=>(b.k.startsWith(q)?1:0)-(a.k.startsWith(q)?1:0)||b.items.size-a.items.size).slice(0,6);
  if(!box){box=document.createElement('div');box.className='panel kw-drop';s.after(box)}
  box.innerHTML=l.length?l.map((e,i)=>`<button type="button" class="${i?'':'on'}" data-kw-open="${esc(e.label)}"><span class="kw-tag">#${esc(e.label)}</span><i>기록 ${e.items.size}개</i></button>`).join('')+'<p>Enter를 누르면 첫 키워드로 · 일반 검색 결과는 아래</p>':'<p>맞는 키워드가 없습니다. 일반 검색 결과는 아래에 나옵니다.</p>'}
 /* 캐릭터 칸 메모의 #태그를 누를 수 있게 */
 function linkify(root){root.querySelectorAll('.csec-memo:not([data-kwl])').forEach(p=>{p.dataset.kwl='1';p.innerHTML=p.innerHTML.replace(/(^|[\s>])#([^\s#<,，、.!?()]{1,30})/g,(m,a,t)=>`${a}<button type="button" class="kw-inl" data-kw-open="${esc(t)}">#${esc(t)}</button>`)})}
 /* ── 누르기 ── */
 document.addEventListener('click',e=>{const t=e.target;let b;
  if((b=t.closest('#crumb [data-area="kw"]'))){e.preventDefault();e.stopImmediatePropagation();openKw('*');return}
  if((b=t.closest('[data-kw-open]'))){e.preventDefault();e.stopImmediatePropagation();const s=document.querySelector('.kw-drop');s?.remove();openKw(b.dataset.kwOpen);return}
  if(t.closest('.memo-sheet,.plan-sheet'))return;
  if((b=t.closest('.ppl-tag,.memo-card-m em,.wdlist .memo-tag.plain'))){const txt=norm(b.textContent);if(!txt)return;e.preventDefault();e.stopImmediatePropagation();openKw(txt);return}
  if((b=t.closest('[data-kwf]'))){e.preventDefault();ui.filter=b.dataset.kwf;window.archiveRefresh?.();return}
  if((b=t.closest('[data-kwsort]'))){e.preventDefault();ui.sort=b.dataset.kwsort;try{localStorage.setItem('kw-sort',ui.sort)}catch{}window.archiveRefresh?.();return}
 },true);
 document.addEventListener('input',e=>{if(e.target.id==='areaSearch')suggest(e.target)});
 document.addEventListener('keydown',e=>{if(e.target.id==='areaSearch'&&e.key==='Enter'&&!e.isComposing){const f=document.querySelector('.kw-drop [data-kw-open]');if(f&&e.target.value.trim().startsWith('#')){e.preventDefault();f.click()}}},true);
 const start=()=>{addHomeRow();const v=document.getElementById('view');if(v)new MutationObserver(()=>{addHomeRow();linkify(v)}).observe(v,{childList:true,subtree:true})};
 if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',start);else start();
 window.archiveKw={view,collect,open:openKw};
})();
''',
 'kw.css': r'''/* kw-20261220: 키워드 모아보기 */
.kw-f{margin:2px 0 10px}
.kw-row{display:flex;align-items:center;gap:12px;width:100%;padding:12px 14px!important;margin:0 0 8px;border:0;font:inherit;color:inherit;text-align:left;cursor:pointer}
.kw-row-b{display:flex;flex-direction:column;gap:2px;min-width:0}
.kw-row-b b{font-size:15px;color:#16244A}.kw-row-b span{font-size:12.5px;color:#5B6B90;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.kw-row em{margin-left:auto;flex:0 0 auto;font-style:normal;font-size:11px;font-weight:700;color:#5B6B90;background:#EEF2F8;border-radius:6px;padding:1px 7px}
.kw-ic{flex:0 0 40px;height:40px;border-radius:12px;display:flex;align-items:center;justify-content:center;font-weight:700;color:#1E50E6;background:linear-gradient(135deg,#DCE7FF,#F0E6FF)}
.kw-ic.character{background:#12A38A;color:#fff}.kw-ic.word{background:#FFF1E6;color:#C25A12}.kw-ic.memo{background:#EEF2F8;color:#5B6B90}
.kw-rel{display:flex;flex-wrap:wrap;gap:6px;align-items:center;margin:14px 0 4px}.kw-rel>span{font-size:12px;color:#8A97B8;font-weight:700;margin-right:2px}
.kw-tag{display:inline-flex;align-items:center;gap:4px;padding:5px 12px;border-radius:999px;background:#EEF3FF;color:#1E50E6;font:inherit;font-size:13px;font-weight:600;border:0;cursor:pointer}
.kw-tag i{font-style:normal;font-size:11px;color:#8A97B8;font-weight:600}
.kw-cloud{display:flex;flex-wrap:wrap;gap:8px;padding:14px!important;margin:0 0 12px}
.kw-cloud .kw-tag.l{font-size:17px;padding:7px 15px}.kw-cloud .kw-tag.m{font-size:15px;padding:6px 13px}
.kw-sort{margin:0 0 10px}
.kw-list{display:flex;flex-direction:column;gap:8px}
.kw-li{display:flex;align-items:center;gap:10px;width:100%;padding:12px 14px!important;border:0;font:inherit;color:inherit;text-align:left;cursor:pointer}
.kw-li b{font-size:15px;color:#1E50E6}.kw-li span{font-size:12.5px;color:#5B6B90}.kw-li em{margin-left:auto;font-style:normal;font-size:12px;font-weight:700;color:#8A97B8}
.kw-homerow{display:flex;align-items:center;gap:10px;width:100%;margin:14px 0 4px;padding:14px 16px!important;border:0;font:inherit;color:inherit;text-align:left;cursor:pointer}
.kw-homerow b{font-size:15px;color:#16244A}.kw-homerow [data-kw-n]{margin-left:auto}.kw-hic{font-size:18px}
.kw-homerow+.rtrash-row{margin-top:8px}
.kw-drop{margin:-4px 0 12px;padding:8px!important;display:flex;flex-direction:column;gap:2px;border:1.5px solid #C9D8FB!important}
.kw-drop button{display:flex;align-items:center;gap:8px;padding:8px 10px;border-radius:10px;border:0;background:none;font:inherit;cursor:pointer;text-align:left}
.kw-drop button.on{background:#EEF3FF}.kw-drop button i{margin-left:auto;font-style:normal;font-size:12px;color:#8A97B8}
.kw-drop p{margin:4px 10px 2px;font-size:12px;color:#8A97B8}
.ppl-tag,.memo-card-m em,.wdlist .memo-tag.plain{cursor:pointer}
.kw-inl{border:0;background:#EEF3FF;color:#1E50E6;font:inherit;font-weight:600;border-radius:999px;padding:0 8px;cursor:pointer}
/* icon-20261220 */
img.kw-ic{object-fit:cover;width:40px;padding:0}
''',
}
for name, body in FILES.items():
    p = pathlib.Path(name)
    if not p.exists() or p.read_text(encoding='utf-8') != body:
        p.write_text(body, encoding='utf-8'); changed.append(name)

s0 = s
REPL = [
 ('<link rel="stylesheet" href="./rel.css?v=link-20261220">', f'<link rel="stylesheet" href="./rel.css?v={MARK}">'),
 ('<script src="./rel.js?v=link-20261220"></script>', f'<script src="./rel.js?v={MARK}"></script>'),
 ('<link rel="stylesheet" href="./people.css?v=link-20261220">', f'<link rel="stylesheet" href="./people.css?v={MARK}">'),
 ('<script src="./people.js?v=link-20261220"></script>', f'<script src="./people.js?v={MARK}"></script>'),
 ('<link rel="stylesheet" href="./kw.css?v=kw-20261220">', f'<link rel="stylesheet" href="./kw.css?v={MARK}">'),
 ('<script src="./kw.js?v=kw-20261220"></script>', f'<script src="./kw.js?v={MARK}"></script><script src="./datein.js?v={MARK}"></script>'),
]
for old, new in REPL:
    if new in s: continue
    assert s.count(old) == 1, f'index.html에서 연결 위치를 찾지 못했습니다: {old} — 중단합니다.'
    s = s.replace(old, new)
if s != s0:
    shutil.copy(idx, f'index.html.before-icon-{stamp}.bak')
    idx.write_text(s, encoding='utf-8'); changed.append('index.html')

assert hashlib.md5(guest.read_bytes()).hexdigest() == g_md5, '게스트 화면 파일이 바뀌었습니다. 중단합니다.'
print('변경된 파일:', ', '.join(changed) if changed else '없음 (이미 적용됨)')
print('게스트 화면(guest-app.html): 변경 없음')
