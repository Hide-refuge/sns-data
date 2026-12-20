# 웹사이트 개선 · 메모 · 브레인스토밍 폴더 + 중요도 별점 + 키워드 칸 (mfolder-20261220)
# 1) 폴더: 메모 / 브레인스토밍 따로 · 하위 폴더 1단계 · 이름 · 이모지 · 색(컬러판+HEX) · 순서 · 삭제(안의 기록은 '폴더 없음'으로)
#    브레인스토밍은 폴더 안에서 기존 '주제' 묶음 그대로
# 2) 새 메모 · 아이디어: 제목 아래 폴더 · 중요도(별점 5단계) · 키워드 칸 (본문 #자동 인식 · 키워드 추천도 그대로)
# 3) 목록: 폴더 줄 · 카드에 별점 · 폴더 표시 · 최근 순 / 중요도 순
# ※ 바뀌는 파일: memo.js · memo.css · records.js(폴더 기록 종류 추가) · areas.js(홈 검색에서 폴더 제외) · index.html
#    게스트 화면(guest-app.html) 수정 없음 · 기존 기록 그대로
# 사용: 사이트 폴더에서 python3 mfolder.py  (여러 번 실행해도 결과 같음)
# 되돌리기: 만들어진 .bak 파일로 index.html 복원, 나머지 파일은 이전 버전으로
import pathlib, shutil, sys, datetime, hashlib

MARK = 'mfolder-20261220'
idx, guest = pathlib.Path('index.html'), pathlib.Path('guest-app.html')
for f in (idx, guest, pathlib.Path('memo.js'), pathlib.Path('records.js'), pathlib.Path('areas.js')):
    if not f.exists(): sys.exit(f'{f}을(를) 찾지 못했습니다. 사이트 폴더(sns-data)에서 실행해 주세요. 중단합니다.')
s = idx.read_text(encoding='utf-8')
g_md5 = hashlib.md5(guest.read_bytes()).hexdigest()
stamp = datetime.datetime.now().strftime('%Y%m%d-%H%M%S')
changed = []
if 'tl.js?v=tlc-20261220' not in s:
    sys.exit('index.html에 6단계 연표 비교(tlc) 적용 내용이 없습니다. main 최신 내용에서 브랜치를 만들었는지 확인해 주세요. 중단합니다.')

FILES = {
 'memo.js': r'''/* memo-20261218: Memories › Memo · Brainstorm (B단계)
   - 간단 서식 편집기(굵게·목록·체크리스트·사진·폰트)
   - 작성한 글을 선택해 '카드 블록'으로 만들기 (이동·색·아이콘·폰트·브레인스토밍으로 보내기·해제·삭제)
   - #단어 → 키워드 자동 인식, 키워드 추천
   - Brainstorm: 주제별 카드 묶음
   - mfolder-20261220: 메모 · 브레인스토밍 폴더(따로 · 하위 폴더 1단계 · 이모지 · 색 · 이름 · 순서 · 삭제), 중요도 별점 5단계, 제목 아래 키워드 칸 */
(()=>{
 if(window.SCRAP_GUEST_MODE)return;
 const R=()=>window.archiveRecords;
 const esc=s=>String(s??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
 const uidM=()=>crypto.randomUUID?.()||Date.now()+'-'+Math.random().toString(36).slice(2);
 const COLORS=[['blue','#E3ECFF'],['sky','#E0F2FE'],['mint','#DDF3EF'],['yellow','#FFF6D6'],['peach','#FFE9DF'],['lilac','#EEE7FF'],['gray','#EEF1F6']];
 const MOODS=[['😢','아주 나쁨'],['😕','나쁨'],['😐','보통'],['🙂','좋음'],['😄','아주 좋음']];
 const WEATHER=[['sun','☀️','맑음'],['partly','⛅','구름 조금'],['cloud','☁️','흐림'],['rain','🌧️','비'],['snow','❄️','눈']];
 const todayStr=(d=new Date())=>`${d.getFullYear()}-${String(d.getMonth()+1).padStart(2,'0')}-${String(d.getDate()).padStart(2,'0')}`;
 const ICONS=['💡','📌','⭐','✅','❗','📝','🎯','📚','💬','🔖','🌱','🧩'];
 /* ── 폴더 (mfolder-20261220) ── */
 const FEMO=['📁','📂','💼','📝','💡','📚','🎯','⭐','🌱','🧩','🎨','✈️','🏠','💬','🔖','📌'];
 const HEXC=/^#[0-9a-f]{6}$/i,FDEF='#5B8DEF';
 let folders=[];
 async function loadFolders(){folders=(await R().all('mfolder')).sort((a,b)=>(a.order||0)-(b.order||0)||String(a.name).localeCompare(String(b.name),'ko'));return folders}
 const fOf=id=>folders.find(f=>f.id===id);
 const fRoots=sc=>folders.filter(f=>f.scope===sc&&!f.parent);
 const fKids=id=>folders.filter(f=>f.parent===id);
 const fColor=f=>HEXC.test(f?.color||'')?f.color:FDEF;
 const fLabel=f=>f?`${f.emoji||'📁'} ${f.name}`:'';
 const fPath=f=>{if(!f)return '';const p=f.parent&&fOf(f.parent);return p?`${fLabel(p)} › ${fLabel(f)}`:fLabel(f)};
 const inFolder=(r,id)=>id===''?true:id==='__none'?!(r.folder&&fOf(r.folder)):r.folder===id||fKids(id).some(k=>k.id===r.folder);
 const stars=n=>n>0?`<i class="memo-stars" aria-label="중요도 ${n}">${'★'.repeat(n)}<s>${'★'.repeat(5-n)}</s></i>`:'';
 const SORTK='memo-sort';let sortBy=(()=>{try{return localStorage.getItem(SORTK)||'recent'}catch{return 'recent'}})();
 const sortList=l=>sortBy==='stars'?[...l].sort((a,b)=>(b.stars||0)-(a.stars||0)||String(b.updatedAt).localeCompare(String(a.updatedAt))):l;
 /* ── 폰트 목록 (사이트에 등록된 글꼴) ── */
 let FONTS=[{id:'',name:'기본 글꼴',family:''}];const loaded=new Set();
 fetch('./guest-fonts.json',{cache:'no-cache'}).then(r=>r.ok?r.json():null).then(d=>{if(!d?.fonts)return;
  FONTS=[{id:'',name:'기본 글꼴',family:''},...d.fonts.filter(f=>f.path||f.files).map(f=>({id:f.id,name:f.name,family:f.family,files:f.files||[{path:f.path,weight:400}]}))]}).catch(()=>{});
 const fontFamily=id=>{const f=FONTS.find(x=>x.id===id);if(!f||!f.family)return '';
  if(!loaded.has(f.id)&&window.FontFace){loaded.add(f.id);(f.files||[]).forEach(x=>{try{const ff=new FontFace(f.family,`url(${encodeURI(x.path)})`,{weight:String(x.weight||400)});ff.load().then(l=>document.fonts.add(l)).catch(()=>{})}catch{}})}
  return `"${f.family}",inherit`};
 const fontOptions=sel=>FONTS.map(f=>`<option value="${esc(f.id)}" ${f.id===sel?'selected':''}>${esc(f.name)}</option>`).join('');
 /* ── 저장된 글을 안전하게 다시 표시 (허용한 태그·속성만) ── */
 const OK_TAGS=new Set(['DIV','P','BR','B','STRONG','I','EM','U','S','UL','OL','LI','IMG','SPAN','H3']);
 function clean(html){const doc=new DOMParser().parseFromString(`<div>${html||''}</div>`,'text/html');const root=doc.body.firstChild;
  const walk=n=>{[...n.childNodes].forEach(c=>{if(c.nodeType===3)return;if(c.nodeType!==1||!OK_TAGS.has(c.tagName)){if(c.nodeType===1&&!['SCRIPT','STYLE','IFRAME','OBJECT'].includes(c.tagName)){walk(c);c.replaceWith(...c.childNodes)}else c.remove();return}
   [...c.attributes].forEach(a=>{const k=a.name,v=a.value;
    const keep=(k==='class'&&/^(mblk|mblk-h|mblk-c|mchk)( |$)/.test(v))||(k==='data-color'&&COLORS.some(x=>x[0]===v))||(k==='data-icon'&&v.length<=4)||(k==='data-font'&&/^[\w-]*$/.test(v))||(k==='data-done'&&/^[01]$/.test(v))||(k==='data-sent'&&/^[\w-]+$/.test(v))||(k==='contenteditable'&&v==='false')||(k==='src'&&c.tagName==='IMG'&&/^data:image\/(png|jpeg|webp|gif);base64,/.test(v))||(k==='alt'&&c.tagName==='IMG');
    if(!keep)c.removeAttribute(k)});walk(c)})};
  walk(root);return root.innerHTML}
 const textOf=html=>{const d=document.createElement('div');d.innerHTML=html||'';d.querySelectorAll('.mblk-h').forEach(x=>x.remove());d.querySelectorAll('br').forEach(x=>x.replaceWith('\n'));d.querySelectorAll('div,p,li,h3').forEach(x=>x.append('\n'));return (d.textContent||'').replace(/[ \t]+\n/g,'\n').replace(/\n{3,}/g,'\n\n').trim()};
 /* ── 키워드: #단어 인식 · 추천 ── */
 const hashTags=text=>[...new Set((String(text).match(/(^|[\s(])#([가-힣A-Za-z0-9_]{1,30})/g)||[]).map(x=>x.replace(/^[\s(]*#/,'')))];
 const PARTICLE=/(은|는|이|가|을|를|에|의|도|로|으로|와|과|에서|에게|까지|부터|처럼|보다|하고|이다|입니다|합니다|해요|했다)$/;
 const suggest=(text,have)=>{
  const words=String(text).replace(/https?:\/\/\S+/g,' ').replace(/#[^\s]+/g,' ').match(/[가-힣A-Za-z0-9]{2,}/g)||[];
  const stop=new Set(['그리고','하지만','그래서','있는','없는','대한','관련','정보','내용','정리','위한','오늘','이번','정도','같은','this','that','with','from','the','and']);
  const cnt={};words.forEach(w=>{let k=w.length>2?w.replace(PARTICLE,''):w;k=k.toLowerCase();if(k.length<2||stop.has(k)||have.includes(k))return;cnt[k]=(cnt[k]||0)+1});
  return Object.entries(cnt).sort((a,b)=>b[1]-a[1]||b[0].length-a[0].length).slice(0,5).map(x=>x[0])};
 /* ── 목록 화면 ── */
 const fmt=s=>{const d=new Date(s);if(isNaN(d))return '';const t=new Date();return d.toDateString()===t.toDateString()?d.toLocaleTimeString('ko-KR',{hour:'2-digit',minute:'2-digit'}):`${d.getMonth()+1}. ${d.getDate()}.`};
 const snippet=r=>esc(String(r.text||'').replace(/\s+/g,' ').slice(0,90));
 const card=r=>`<button type="button" class="memo-card" data-memo-open="${esc(r.id)}" data-color="${esc(r.color||'')}">
   ${stars(r.stars||0)}<span class="memo-card-t">${r.pinned?'<i class="memo-pin" aria-label="고정">📌</i>':''}${r.icon?`<i>${esc(r.icon)}</i>`:''}${esc(r.title||'제목 없음')}</span>
   ${r.text?`<span class="memo-card-s">${snippet(r)}</span>`:''}
   <span class="memo-card-m">${showF&&r.folder&&fOf(r.folder)?`<em class="memo-cf" style="--fc:${fColor(fOf(r.folder))}">${esc(fLabel(fOf(r.folder)))}</em>`:''}${(r.tags||[]).slice(0,4).map(t=>`<em>#${esc(t)}</em>`).join('')}<b>${r.type==='idea'&&r.sourceId?'메모에서 · ':''}${fmt(r.updatedAt)}</b></span></button>`;
 let memoQ='',ideaTopic='',memoFolder='',ideaFolder='',showF=true;
 /* 폴더 줄: 전체 · 폴더(하위 포함 개수) · 폴더 없음 · ＋ 폴더 · 관리 / 고른 폴더에 하위 폴더가 있으면 둘째 줄 */
 function folderBar(sc,list,cur){const cnt=id=>list.filter(r=>inFolder(r,id)).length;const roots=fRoots(sc);
  const curF=fOf(cur),top=curF?(curF.parent||curF.id):cur;const kids=top&&fOf(top)?fKids(top):[];const none=cnt('__none');
  const chip=(id,label,n,f)=>`<button type="button" data-mf-go="${sc}:${esc(id)}" class="mf-chip ${cur===id||(!f&&false)?'on':''} ${f&&top===f.id&&cur!==id?'part':''}" ${f?`style="--fc:${fColor(f)}"`:''}>${label}${n!=null?` <span>${n}</span>`:''}</button>`;
  return `<div class="mf-bar"><div class="mf-row">${chip('','전체',null)}${roots.map(f=>chip(f.id,`${esc(f.emoji||'📁')} ${esc(f.name)}`,cnt(f.id),f)).join('')}${none&&roots.length?chip('__none','폴더 없음',none):''}<button type="button" class="mf-add" data-mf-new="${sc}">＋ 폴더</button>${roots.length?`<button type="button" class="mf-manage" data-mf-manage="${sc}" aria-label="폴더 관리">⚙ 관리</button>`:''}</div>
   ${kids.length?`<div class="mf-row mf-sub">${chip(top,`${esc(fOf(top).emoji||'📁')} ${esc(fOf(top).name)} 전체`,cnt(top),fOf(top))}${kids.map(f=>chip(f.id,`${esc(f.emoji||'📁')} ${esc(f.name)}`,cnt(f.id),f)).join('')}</div>`:''}</div>`}
 const sortBar=()=>`<div class="ppl-sort mf-sort" role="group" aria-label="정렬"><button type="button" data-mf-sort="recent" class="${sortBy==='recent'?'on':''}">최근 순</button><button type="button" data-mf-sort="stars" class="${sortBy==='stars'?'on':''}">중요도 순</button></div>`;
 async function viewMemo(v){await loadFolders();if(memoFolder&&memoFolder!=='__none'&&!fOf(memoFolder))memoFolder='';showF=!memoFolder;const list=(await R().all('memo')).sort((a,b)=>String(b.updatedAt).localeCompare(String(a.updatedAt)));
  const q=memoQ.trim().toLowerCase();const inF=list.filter(r=>inFolder(r,memoFolder));const shown=sortList(q?inF.filter(r=>[r.title,r.text,(r.tags||[]).join(' ')].join(' ').toLowerCase().includes(q)):inF);
  const pin=shown.filter(r=>r.pinned),rest=shown.filter(r=>!r.pinned);
  v.insertAdjacentHTML('beforeend',`<div class="memo-tools"><input id="memoSearch" type="search" placeholder="메모 검색 · 제목 · 내용 · #키워드" value="${esc(memoQ)}" autocomplete="off"><button type="button" class="btn primary" data-memo-new="memo">＋ 새 메모</button></div>${folderBar('memo',list,memoFolder)}${list.length?sortBar():''}
  <div id="memoListBody">${!list.length?emptyBox('memo'):!shown.length?`<p class="memo-none">${q?'찾는 메모가 없습니다.':'이 폴더에 메모가 없습니다.'}</p>`:`${pin.length?`<h4 class="memo-h">📌 고정</h4><div class="memo-grid">${pin.map(card).join('')}</div>`:''}${rest.length?`<h4 class="memo-h">${pin.length?'최근':'전체 메모'} <span>${rest.length}</span></h4><div class="memo-grid">${rest.map(card).join('')}</div>`:''}`}</div>`);
  const s=document.getElementById('memoSearch');s.addEventListener('input',()=>{memoQ=s.value;clearTimeout(s._t);s._t=setTimeout(()=>window.archiveShow?.('records','memo'),250)});if(memoQ){s.focus();s.setSelectionRange(s.value.length,s.value.length)}}
 async function viewIdea(v){await loadFolders();if(ideaFolder&&ideaFolder!=='__none'&&!fOf(ideaFolder))ideaFolder='';showF=!ideaFolder;
  const all=(await R().all('idea')).sort((a,b)=>String(b.updatedAt).localeCompare(String(a.updatedAt)));const list=sortList(all.filter(r=>inFolder(r,ideaFolder)));
  const topics=[...new Set(list.map(r=>r.topic||'미분류'))].sort((a,b)=>a==='미분류'?1:b==='미분류'?-1:a.localeCompare(b,'ko'));
  if(ideaTopic&&!topics.includes(ideaTopic))ideaTopic='';
  const groups=(ideaTopic?[ideaTopic]:topics).map(t=>[t,list.filter(r=>(r.topic||'미분류')===t)]);
  v.insertAdjacentHTML('beforeend',`${folderBar('idea',all,ideaFolder)}<div class="memo-tools"><div class="idea-topics">${['',...topics].map(t=>`<button type="button" data-idea-topic="${esc(t)}" class="${t===ideaTopic?'on':''}">${t?esc(t):'전체'}${t?` <span>${list.filter(r=>(r.topic||'미분류')===t).length}</span>`:''}</button>`).join('')}</div><button type="button" class="btn primary" data-memo-new="idea">＋ 아이디어</button></div>
  ${all.length?sortBar():''}${!all.length?emptyBox('idea'):!list.length?'<p class="memo-none">이 폴더에 아이디어가 없습니다.</p>':groups.map(([t,rs])=>`<section class="idea-group"><h4 class="memo-h">${esc(t)} <span>${rs.length}</span></h4><div class="memo-grid">${rs.map(card).join('')}</div></section>`).join('')}`)}
 const emptyBox=k=>`<div class="panel area-empty"><b>${k==='memo'?'아직 메모가 없습니다':'아직 아이디어가 없습니다'}</b><p>${k==='memo'?'＋ 버튼으로 바로 적어 보세요. 글 일부를 선택해 카드 블록으로 만들 수도 있습니다.':'메모 속 카드 블록을 보내거나 ＋ 아이디어로 직접 추가하세요. 주제별로 모아 보여 줍니다.'}</p></div>`;
 document.addEventListener('click',e=>{const t=e.target.closest('[data-idea-topic]');if(t){ideaTopic=t.dataset.ideaTopic;window.archiveShow?.('records','idea')}});
 /* ── 편집기 ── */
 let cur=null,sheet=null,saveT=null,dirty=false,manualTags=[];
 let preset={};
 function open(rec,kind,pre){if(kind)openType=kind;preset=pre||{};cur=rec?JSON.parse(JSON.stringify(rec)):null;manualTags=[...(cur?.manualTags||[])];dirty=false;
  const type=cur?.type||openType;const dv=cur||preset;
  sheet?.remove();sheet=document.createElement('div');sheet.className='memo-sheet';sheet.setAttribute('role','dialog');sheet.setAttribute('aria-modal','true');
  sheet.innerHTML=`<div class="memo-panel">
   <div class="memo-top"><button type="button" class="memo-x" data-m="close" aria-label="닫기">✕</button>
    ${type==='diary'?'<span class="memo-kind" data-kind="diary">일기</span>':`<div class="memo-type" role="tablist"><button type="button" data-m="type" data-v="memo" class="${type==='memo'?'on':''}">메모</button><button type="button" data-m="type" data-v="idea" class="${type==='idea'?'on':''}">아이디어</button></div>`}
    <span class="memo-state" aria-live="polite">${cur?'저장됨':'새 기록'}</span>
    <button type="button" class="memo-ic ${cur?.pinned?'on':''}" data-m="pin" aria-label="고정">📌</button>
    <button type="button" class="memo-ic" data-m="color" aria-label="색">🎨</button>
    <button type="button" class="memo-ic danger" data-m="del" aria-label="삭제">🗑</button></div>
   <div class="memo-pop memo-colors" hidden>${COLORS.map(([k,c])=>`<button type="button" data-m="setcolor" data-v="${k}" style="background:${c}" aria-label="${k}"></button>`).join('')}<button type="button" data-m="setcolor" data-v="" aria-label="색 없음">∅</button></div>
   <input class="memo-title" placeholder="제목" maxlength="120" value="${esc(cur?.title||'')}">
   ${type==='diary'?`<div class="diary-row"><input type="date" class="diary-date" value="${esc(dv.date||todayStr())}" aria-label="일기 날짜"><div class="diary-pick" data-pick="mood" role="radiogroup" aria-label="기분">${MOODS.map((m,i)=>`<button type="button" data-m="mood" data-v="${i+1}" class="${Number(dv.mood)===i+1?'on':''}" aria-label="${m[1]}">${m[0]}</button>`).join('')}</div><div class="diary-pick" data-pick="weather" role="radiogroup" aria-label="날씨">${WEATHER.map(([k,e,n])=>`<button type="button" data-m="weather" data-v="${k}" class="${dv.weather===k?'on':''}" aria-label="${n}">${e}</button>`).join('')}</div></div>`:''}
   ${type==='diary'?'':`<div class="memo-meta">
    <div class="memo-mrow"><label>폴더</label><select class="memo-folder" aria-label="폴더"></select></div>
    <div class="memo-mrow"><label>중요도</label><div class="memo-starpick" role="radiogroup" aria-label="중요도">${[1,2,3,4,5].map(n=>`<button type="button" data-m="star" data-v="${n}" class="${(cur?.stars||0)>=n?'on':''}" aria-label="별 ${n}개">★</button>`).join('')}<span class="memo-starn">${cur?.stars?cur.stars+' / 5':'선택 안 함'}</span></div></div>
    <div class="memo-mrow memo-kwrow"><label>키워드</label><div class="memo-kwbox"><div class="memo-tags"></div><input class="memo-kwin" placeholder="키워드 적고 Enter" maxlength="30" autocomplete="off" enterkeyhint="done"></div></div></div>`}
   <div class="memo-topic-row" ${type==='idea'?'':'hidden'}><label>주제</label><input class="memo-topic" list="memoTopicList" placeholder="예: 사이트 개편, 여행" value="${esc(cur?.topic||'')}"><datalist id="memoTopicList"></datalist></div>
   <div class="memo-tb" role="toolbar" aria-label="서식">
    <button type="button" data-m="bold" title="굵게"><b>B</b></button>
    <button type="button" data-m="ul" title="목록">•≡</button>
    <button type="button" data-m="chk" title="체크리스트">☑</button>
    <button type="button" data-m="img" title="사진">🖼</button>
    <label class="memo-font" title="메모 전체 글꼴">Aa<select data-m="font">${fontOptions(cur?.font||'')}</select></label>
    <button type="button" class="memo-blockify" data-m="blockify" title="선택한 글을 카드 블록으로">▣ 블록으로</button>
    <input type="file" accept="image/*" class="memo-file" hidden></div>
   <div class="memo-body" contenteditable="true" spellcheck="false" data-placeholder="여기에 자유롭게 적어 보세요. 글을 선택한 뒤 「▣ 블록으로」를 누르면 카드 블록이 됩니다. #키워드 를 쓰면 자동으로 키워드가 됩니다.">${clean(cur?.html||'')}</div>
   <div class="memo-kw">${type==='diary'?'<div class="memo-tags"></div>':''}<button type="button" class="memo-suggest" data-m="suggest"># 키워드 추천</button><div class="memo-sugs"></div></div>
   <div class="memo-btb" hidden>
    <button type="button" data-b="up" title="위로">↑</button><button type="button" data-b="down" title="아래로">↓</button>
    <button type="button" data-b="color" title="색">🎨</button><button type="button" data-b="icon" title="아이콘">😀</button>
    <label class="memo-font" title="블록 글꼴">Aa<select data-b="font">${fontOptions('')}</select></label>
    <button type="button" data-b="send" title="브레인스토밍 카드로 보내기">💡 보내기</button>
    <button type="button" data-b="unwrap" title="블록 해제">해제</button><button type="button" data-b="del" class="danger" title="블록 삭제">삭제</button>
    <div class="memo-pop memo-bcolors" hidden>${COLORS.map(([k,c])=>`<button type="button" data-b="setcolor" data-v="${k}" style="background:${c}"></button>`).join('')}</div>
    <div class="memo-pop memo-bicons" hidden>${ICONS.map(i=>`<button type="button" data-b="seticon" data-v="${i}">${i}</button>`).join('')}<button type="button" data-b="seticon" data-v="">없음</button></div></div>
  </div>`;
  document.body.append(sheet);document.body.classList.add('memo-open');
  const body=q('.memo-body');applyFont();body.querySelectorAll('.mblk').forEach(decorate);refreshTags();
  if(type!=='diary'){const pf=cur?cur.folder:(dv.folder!=null?dv.folder:(type==='idea'?ideaFolder:memoFolder));loadFolders().then(()=>fillFolders(type,pf&&pf!=='__none'?pf:''))}
  R().all('idea').then(l=>{q('#memoTopicList').innerHTML=[...new Set(l.map(r=>r.topic).filter(Boolean))].map(t=>`<option value="${esc(t)}">`).join('')});
  if(!cur)setTimeout(()=>q('.memo-title').focus(),50);
  wire()}
 let openType='memo';
 const q=s=>sheet.querySelector(s);
 const curType=()=>q('.memo-kind')?.dataset.kind||q('.memo-type .on')?.dataset.v||'memo';
 function applyFont(){const id=q('[data-m="font"]').value;q('.memo-body').style.fontFamily=fontFamily(id)}
 function decorate(b){if(!b.querySelector(':scope>.mblk-h')){const h=document.createElement('div');h.className='mblk-h';h.contentEditable='false';b.prepend(h)}
  if(!b.querySelector(':scope>.mblk-c')){const c=document.createElement('div');c.className='mblk-c';[...b.childNodes].filter(n=>!(n.classList&&n.classList.contains('mblk-h'))).forEach(n=>c.append(n));b.append(c)}
  const h=b.querySelector(':scope>.mblk-h');h.textContent=b.dataset.icon||'';h.hidden=!b.dataset.icon;
  b.querySelector(':scope>.mblk-c').style.fontFamily=b.dataset.font?fontFamily(b.dataset.font):'';
  b.classList.toggle('sent',!!b.dataset.sent)}
 function topBlocks(range){const body=q('.memo-body');
  const hit=[...body.childNodes].filter(n=>range.intersectsNode(n)&&!(n.nodeType===1&&n.classList.contains('mblk'))&&(n.nodeType===1||n.textContent.trim()));
  // 줄 바꿈 없이 바로 적힌 글은 한 줄 단위(div)로 감싼 뒤 블록에 넣음
  return hit.map(n=>{if(n.nodeType===1)return n;const d=document.createElement('div');n.replaceWith(d);d.append(n);return d})}
 function blockify(){const sel=getSelection();if(!sel.rangeCount||sel.isCollapsed){flash('블록으로 만들 글을 먼저 선택해 주세요.');return}
  const range=sel.getRangeAt(0);if(!q('.memo-body').contains(range.commonAncestorContainer)){flash('본문의 글을 선택해 주세요.');return}
  if(range.commonAncestorContainer.closest?.('.mblk')||range.commonAncestorContainer.parentElement?.closest('.mblk')){flash('이미 블록 안에 있는 글입니다.');return}
  const els=topBlocks(range);if(!els.length){flash('선택한 줄을 찾지 못했습니다.');return}
  const b=document.createElement('div');b.className='mblk';b.dataset.color='blue';b.dataset.icon='💡';
  els[0].before(b);const c=document.createElement('div');c.className='mblk-c';els.forEach(el=>c.append(el));b.append(c);decorate(b);
  const r=document.createRange();r.selectNodeContents(c);r.collapse(false);sel.removeAllRanges();sel.addRange(r);focusBlock(b);changed()}
 let activeB=null;
 function focusBlock(b){activeB=b;q('.memo-body').querySelectorAll('.mblk.on').forEach(x=>x.classList.remove('on'));const bar=q('.memo-btb');
  if(!b){bar.hidden=true;return}b.classList.add('on');bar.hidden=false;bar.querySelector('[data-b="font"]').value=b.dataset.font||'';bar.querySelectorAll('.memo-pop').forEach(p=>p.hidden=true)}
 async function sendIdea(b){const c=b.querySelector('.mblk-c');const html=clean(c.innerHTML),text=textOf(html);if(!text&&!c.querySelector('img')){flash('블록이 비어 있습니다.');return}
  await ensureSaved();
  const title=text.split('\n')[0].slice(0,60)||'메모에서 가져온 아이디어';
  const tags=[...new Set([...hashTags(text),...suggest(text,[]).slice(0,3)])].slice(0,6);
  const idea={id:b.dataset.sent||uidM(),type:'idea',title,html,text,tags,topic:q('.memo-title').value.trim()||'미분류',color:b.dataset.color||'',icon:b.dataset.icon||'',font:b.dataset.font||'',sourceId:cur.id};
  await R().put(idea);b.dataset.sent=idea.id;decorate(b);changed();flash('Brainstorm에 카드로 보냈습니다. (주제: '+idea.topic+')')}
 function fillFolders(type,sel){const s=q('.memo-folder');if(!s)return;const sc=type==='idea'?'idea':'memo';const opts=[['','폴더 없음']];
  fRoots(sc).forEach(f=>{opts.push([f.id,fLabel(f)]);fKids(f.id).forEach(k=>opts.push([k.id,'　└ '+fLabel(k)]))});
  if(sel&&!opts.some(o=>o[0]===sel))sel='';s.innerHTML=opts.map(([id,n])=>`<option value="${esc(id)}" ${id===sel?'selected':''}>${esc(n)}</option>`).join('')}
 const curStars=()=>{const p=q('.memo-starpick');if(!p)return 0;const on=[...p.querySelectorAll('[data-m="star"].on')];return on.length?Number(on.pop().dataset.v):0};
 function flash(t){const s=q('.memo-state');s.textContent=t;s.classList.add('note');clearTimeout(s._t);s._t=setTimeout(()=>{s.classList.remove('note');s.textContent=dirty?'저장 중…':'저장됨'},2600)}
 function refreshTags(){const text=textOf(q('.memo-body').innerHTML);const hs=hashTags(text);const all=[...new Set([...hs,...manualTags])];
  q('.memo-tags').innerHTML=all.map(t=>`<span class="memo-tag ${hs.includes(t)?'hash':''}">#${esc(t)}${hs.includes(t)?'':`<button type="button" data-m="untag" data-v="${esc(t)}" aria-label="키워드 삭제">×</button>`}</span>`).join('')||(q('.memo-kwin')?'':'<span class="memo-tag-hint">#단어 를 쓰면 키워드가 됩니다</span>');return all}
 function changed(){dirty=true;q('.memo-state').textContent='저장 중…';refreshTags();clearTimeout(saveT);saveT=setTimeout(save,600)}
 async function save(){clearTimeout(saveT);if(!sheet)return;const body=q('.memo-body');const html=clean(body.innerHTML),text=textOf(html),title=q('.memo-title').value.trim();
  if(!cur&&!title&&!text&&!body.querySelector('img')){dirty=false;return}
  const tags=[...new Set([...hashTags(text),...manualTags])];
  const rec={...(cur||{id:uidM()}),type:curType(),title,html,text,tags,manualTags,font:q('[data-m="font"]').value,topic:curType()==='idea'?(q('.memo-topic').value.trim()||'미분류'):(cur?.topic||'')};
  if(rec.type!=='diary'&&q('.memo-folder')){rec.folder=q('.memo-folder').value||'';rec.stars=curStars()}
  if(rec.type==='diary'){rec.date=q('.diary-date').value||todayStr();rec.mood=Number(q('[data-m="mood"].on')?.dataset.v)||0;rec.weather=q('[data-m="weather"].on')?.dataset.v||''}
  cur=await R().put(rec);dirty=false;if(!q('.memo-state').classList.contains('note'))q('.memo-state').textContent='저장됨'}
 async function ensureSaved(){if(!cur||dirty){if(!q('.memo-title').value.trim())q('.memo-title').value=textOf(q('.memo-body').innerHTML).split('\n')[0].slice(0,40)||'새 메모';await save()}}
 async function close(){await save();sheet?.remove();sheet=null;cur=null;document.body.classList.remove('memo-open');window.archiveRefresh?.()}
 function insertImage(file){if(!file)return;if(file.size>15*1024*1024){flash('사진은 15MB 이하만 넣을 수 있습니다.');return}
  const img=new Image(),url=URL.createObjectURL(file);img.onload=()=>{const k=Math.min(1,1280/Math.max(img.width,img.height));const cv=document.createElement('canvas');cv.width=Math.round(img.width*k);cv.height=Math.round(img.height*k);cv.getContext('2d').drawImage(img,0,0,cv.width,cv.height);URL.revokeObjectURL(url);
   const data=cv.toDataURL('image/jpeg',.82);q('.memo-body').focus();document.execCommand('insertHTML',false,`<div><img src="${data}" alt="첨부 사진"></div><div><br></div>`);changed()};img.src=url}
 function wire(){const body=q('.memo-body');
  sheet.addEventListener('click',async e=>{const m=e.target.closest('[data-m]'),bb=e.target.closest('[data-b]');
   if(m){const k=m.dataset.m;
    if(k==='close')return close();
    if(k==='mood'||k==='weather'){const was=m.classList.contains('on');m.parentElement.querySelectorAll('.on').forEach(x=>x.classList.remove('on'));if(!was)m.classList.add('on');changed();return}
    if(k==='type'){q('.memo-type .on')?.classList.remove('on');m.classList.add('on');q('.memo-topic-row').hidden=m.dataset.v!=='idea';fillFolders(m.dataset.v,'');changed();return}
    if(k==='star'){const n=Number(m.dataset.v),now=curStars(),v2=now===n?0:n;q('.memo-starpick').querySelectorAll('[data-m="star"]').forEach(b=>b.classList.toggle('on',Number(b.dataset.v)<=v2));q('.memo-starn').textContent=v2?v2+' / 5':'선택 안 함';changed();return}
    if(k==='pin'){await ensureSaved();cur.pinned=!cur.pinned;m.classList.toggle('on',cur.pinned);cur=await R().put(cur);flash(cur.pinned?'목록 위에 고정했습니다.':'고정을 풀었습니다.');return}
    if(k==='color'){const p=q('.memo-colors');p.hidden=!p.hidden;return}
    if(k==='setcolor'){await ensureSaved();cur.color=m.dataset.v;cur=await R().put(cur);q('.memo-colors').hidden=true;q('.memo-panel').dataset.color=cur.color;return}
    if(k==='del'){if(!cur){sheet.remove();sheet=null;document.body.classList.remove('memo-open');return}if(!confirm('이 기록을 삭제할까요?'))return;cur.deletedAt=new Date().toISOString();await R().put(cur);sheet.remove();sheet=null;cur=null;document.body.classList.remove('memo-open');window.archiveRefresh?.();return}
    if(k==='bold'){body.focus();document.execCommand('bold');changed();return}
    if(k==='ul'){body.focus();document.execCommand('insertUnorderedList');changed();return}
    if(k==='chk'){body.focus();document.execCommand('insertUnorderedList');const n=getSelection().anchorNode;const ul=(n?.nodeType===1?n:n?.parentElement)?.closest('ul');if(ul){ul.className='mchk';ul.querySelectorAll('li').forEach(li=>li.dataset.done=li.dataset.done||'0')}changed();return}
    if(k==='img'){q('.memo-file').click();return}
    if(k==='blockify')return blockify();
    if(k==='untag'){manualTags=manualTags.filter(t=>t!==m.dataset.v);changed();return}
    if(k==='suggest'){const have=refreshTags().map(t=>t.toLowerCase());const sg=suggest(textOf(body.innerHTML)+' '+q('.memo-title').value,have);
     q('.memo-sugs').innerHTML=sg.length?sg.map(t=>`<button type="button" data-m="addtag" data-v="${esc(t)}">＋ ${esc(t)}</button>`).join(''):'<span class="memo-tag-hint">추천할 키워드가 없습니다. 글을 조금 더 적어 보세요.</span>';return}
    if(k==='addtag'){if(!manualTags.includes(m.dataset.v))manualTags.push(m.dataset.v);m.remove();changed();return}
   }
   if(bb&&activeB){const k=bb.dataset.b,b=activeB;
    if(k==='up'){const p=b.previousElementSibling;if(p){p.before(b);changed()}return}
    if(k==='down'){const n=b.nextElementSibling;if(n){n.after(b);changed()}return}
    if(k==='color'){q('.memo-bicons').hidden=true;const p=q('.memo-bcolors');p.hidden=!p.hidden;return}
    if(k==='icon'){q('.memo-bcolors').hidden=true;const p=q('.memo-bicons');p.hidden=!p.hidden;return}
    if(k==='setcolor'){b.dataset.color=bb.dataset.v;q('.memo-bcolors').hidden=true;changed();return}
    if(k==='seticon'){if(bb.dataset.v)b.dataset.icon=bb.dataset.v;else delete b.dataset.icon;decorate(b);q('.memo-bicons').hidden=true;changed();return}
    if(k==='send')return sendIdea(b);
    if(k==='unwrap'){const c=b.querySelector('.mblk-c');b.replaceWith(...c.childNodes);focusBlock(null);changed();return}
    if(k==='del'){if(!confirm('이 블록을 삭제할까요?'))return;b.remove();focusBlock(null);changed();return}
   }
   const li=e.target.closest('ul.mchk>li');if(li&&e.offsetX<26){li.dataset.done=li.dataset.done==='1'?'0':'1';changed()}
  });
  sheet.addEventListener('change',e=>{if(e.target.matches('[data-m="font"]')){applyFont();changed()}
   if(e.target.matches('[data-b="font"]')&&activeB){activeB.dataset.font=e.target.value;decorate(activeB);changed()}
   if(e.target.matches('.memo-file')){insertImage(e.target.files[0]);e.target.value=''}});
  body.addEventListener('input',changed);q('.memo-title').addEventListener('input',changed);q('.memo-folder')?.addEventListener('change',changed);
  const kwi=q('.memo-kwin');if(kwi){const add=()=>{const ws=kwi.value.split(/[,，#\s]+/).map(x=>x.trim()).filter(Boolean);if(!ws.length)return false;ws.forEach(w=>{if(!manualTags.some(t=>t.toLowerCase()===w.toLowerCase()))manualTags.push(w.slice(0,30))});kwi.value='';changed();return true};
   kwi.addEventListener('keydown',e=>{if(e.isComposing)return;if(e.key==='Enter'||e.key===','){if(kwi.value.trim()){e.preventDefault();e.stopPropagation();add()}else if(e.key==='Enter')e.preventDefault()}else if(e.key==='Backspace'&&!kwi.value&&manualTags.length){manualTags.pop();changed()}});
   kwi.addEventListener('input',()=>{if(/[,，]$/.test(kwi.value))add()});kwi.addEventListener('blur',add)}q('.diary-date')?.addEventListener('change',changed);q('.memo-topic').addEventListener('input',changed);
  const pick=()=>{if(!sheet)return;const sel=getSelection(),n=sel.anchorNode;
   q('.memo-blockify').classList.toggle('ready',!!n&&!sel.isCollapsed&&body.contains(n));
   if(!n||!body.contains(n))return; /* 도구 막대를 누른 경우 등: 선택한 블록 유지 */
   const b=(n.nodeType===1?n:n.parentElement)?.closest?.('.mblk');focusBlock(b&&body.contains(b)?b:null)};
  document.addEventListener('selectionchange',pick);body.addEventListener('click',e=>{const b=e.target.closest('.mblk');if(b)focusBlock(b)});
  sheet.addEventListener('keydown',e=>{if(e.key==='Escape')close()})}
 /* ── 폴더 만들기 · 고치기 · 관리 (mfolder-20261220) ── */
 const SCN=sc=>sc==='idea'?'브레인스토밍':'메모';
 function fsheet(html){const w=document.createElement('div');w.className='memo-sheet plan-sheet mf-sheet';w.setAttribute('role','dialog');w.setAttribute('aria-modal','true');
  w.innerHTML=`<div class="memo-panel plan-panel">${html}</div>`;document.body.append(w);document.body.classList.add('memo-open');
  const close=()=>{w.remove();if(!document.querySelector('.memo-sheet'))document.body.classList.remove('memo-open')};
  w.addEventListener('click',e=>{if(e.target===w||e.target.closest('[data-mf-x]'))close()});w.addEventListener('keydown',e=>{if(e.key==='Escape')close()});return [w,close]}
 async function folderSheet(sc,f,preParent=''){await loadFolders();const isNew=!f;const kids=f?fKids(f.id):[];
  const cur0={name:f?.name||'',emoji:f?.emoji||'📁',color:fColor(f),parent:f?(f.parent||''):(preParent||'')};
  const parents=fRoots(sc).filter(x=>!f||x.id!==f.id);
  const [w,close]=fsheet(`<div class="memo-top"><button type="button" class="memo-x" data-mf-x aria-label="닫기">✕</button><span class="memo-kind">${SCN(sc)} 폴더 ${isNew?'만들기':'고치기'}</span><span class="memo-state"></span></div>
   <div class="mf-prev" style="--fc:${cur0.color}"><span data-mfp-e>${esc(cur0.emoji)}</span><b data-mfp-n>${esc(cur0.name||'새 폴더')}</b></div>
   <div class="plan-field"><label>폴더 이름</label><input class="wline" data-mf-name maxlength="30" value="${esc(cur0.name)}" placeholder="예: 업무, 소설 아이디어" autocomplete="off"></div>
   <div class="plan-field"><label>위치</label>${kids.length?`<p class="pday-none">하위 폴더가 ${kids.length}개 있어 맨 위 폴더로만 둘 수 있습니다.</p>`:`<div class="plan-chips">${[['','맨 위 폴더'],...parents.map(x=>[x.id,fLabel(x)+' 안에'])].map(([id,n])=>`<button type="button" data-mf-par="${esc(id)}" class="${cur0.parent===id?'on':''}">${esc(n)}</button>`).join('')}</div>`}</div>
   <div class="field plan-field mf-emo"><label>폴더 아이콘 (이모지 선택)</label><div class="folder-emoji-options">${FEMO.map(e=>`<button type="button" class="btn ${e===cur0.emoji?'selected':''}" data-emoji="${e}">${e}</button>`).join('')}</div><input type="hidden" name="icon" value="${esc(cur0.emoji)}"></div>
   <div class="plan-field"><label>폴더 색 (색상표 또는 HEX 코드)</label><div class="folder-color-picker"><input type="color" data-mf-cpick value="${esc(cur0.color.toLowerCase())}" aria-label="색상표에서 고르기"><input type="text" data-mf-ctext maxlength="7" value="${esc(cur0.color.toUpperCase())}" placeholder="#000000" aria-label="HEX 색상 코드" autocomplete="off"></div></div>
   <div class="plan-actions">${isNew?'':'<button type="button" class="btn mf-del" data-mf-del>폴더 삭제</button>'}<button type="button" class="btn primary" data-mf-save>${isNew?'만들기':'저장'}</button></div>`);
  const qq=x=>w.querySelector(x);let parent=cur0.parent,color=cur0.color;
  const prev=()=>{qq('.mf-prev').style.setProperty('--fc',color);qq('[data-mfp-n]').textContent=qq('[data-mf-name]').value.trim()||'새 폴더';qq('[data-mfp-e]').textContent=qq('input[name="icon"]').value||'📁'};
  qq('[data-mf-name]').addEventListener('input',prev);
  new MutationObserver(prev).observe(qq('.mf-emo'),{subtree:true,childList:true,characterData:true,attributes:true});
  const pick=qq('[data-mf-cpick]'),txt=qq('[data-mf-ctext]');
  pick.addEventListener('input',()=>{color=pick.value.toUpperCase();txt.value=color;prev()});
  txt.addEventListener('input',()=>{let t=txt.value.trim();if(t&&t[0]!=='#')t='#'+t;if(HEXC.test(t)){color=t.toUpperCase();pick.value=color.toLowerCase();prev()}});
  w.addEventListener('click',async e=>{const b=e.target.closest('[data-mf-par],[data-mf-save],[data-mf-del],[data-emoji]');if(!b)return;
   if(b.dataset.emoji&&b.closest('.folder-emoji-options')){qq('input[name="icon"]').value=b.dataset.emoji;const se=w.querySelector('.cbh-emoji-selected');if(se)se.textContent=b.dataset.emoji;w.querySelectorAll('.folder-emoji-options [data-emoji]').forEach(x=>x.classList.toggle('selected',x===b));prev();return}
   if(b.hasAttribute('data-mf-par')){parent=b.dataset.mfPar;w.querySelectorAll('[data-mf-par]').forEach(x=>x.classList.toggle('on',x===b));return}
   if(b.hasAttribute('data-mf-save')){const name=qq('[data-mf-name]').value.trim();if(!name){qq('.memo-state').textContent='폴더 이름을 적어 주세요.';qq('[data-mf-name]').focus();return}
    const emoji=qq('input[name="icon"]').value||'📁';const sib=folders.filter(x=>x.scope===sc&&(x.parent||'')===parent&&(!f||x.id!==f.id));
    const rec={...(f||{id:uidM(),type:'mfolder',scope:sc}),name,title:name,emoji,color,parent,order:f&&(f.parent||'')===parent?f.order:(sib.reduce((m,x)=>Math.max(m,x.order||0),0)+1)};
    await R().put(rec);close();if(isNew){if(sc==='idea'){ideaFolder=rec.id;ideaTopic=''}else memoFolder=rec.id}window.archiveRefresh?.();document.dispatchEvent(new CustomEvent('mf-changed'));return}
   if(b.hasAttribute('data-mf-del')){const ids=[f.id,...kids.map(k=>k.id)];const recs=(await R().all(sc)).filter(r=>ids.includes(r.folder));
    if(!confirm(`'${f.name}' 폴더를 지울까요?${kids.length?`\n하위 폴더 ${kids.length}개도 함께 지워집니다.`:''}${recs.length?`\n안의 ${SCN(sc)} ${recs.length}개는 '폴더 없음'으로 옮겨집니다. (${SCN(sc)}는 지워지지 않습니다)`:''}`))return;
    for(const r of recs){r.folder='';await R().put(r)}for(const id of ids)await R().remove(id);
    if(ids.includes(sc==='idea'?ideaFolder:memoFolder)){if(sc==='idea')ideaFolder='';else memoFolder=''}
    close();window.archiveRefresh?.();document.dispatchEvent(new CustomEvent('mf-changed'));return}});
  setTimeout(()=>qq('[data-mf-name]')?.focus(),40)}
 async function manageSheet(sc){await loadFolders();
  const row=(f,sub)=>{const sibs=folders.filter(x=>x.scope===sc&&(x.parent||'')===(f.parent||''));const i=sibs.indexOf(f);
   return `<div class="mf-mrow ${sub?'sub':''}" style="--fc:${fColor(f)}"><span class="mf-mname">${sub?'└ ':''}${esc(f.emoji||'📁')} ${esc(f.name)}</span><span class="mf-mact"><button type="button" data-mf-mv="${esc(f.id)}" data-d="-1" ${i<=0?'disabled':''} aria-label="위로">↑</button><button type="button" data-mf-mv="${esc(f.id)}" data-d="1" ${i>=sibs.length-1?'disabled':''} aria-label="아래로">↓</button><button type="button" data-mf-edit="${esc(f.id)}">고치기</button>${sub?'':`<button type="button" data-mf-sub="${esc(f.id)}">＋ 하위</button>`}</span></div>`};
  const body=()=>fRoots(sc).map(f=>row(f,false)+fKids(f.id).map(k=>row(k,true)).join('')).join('')||'<p class="pday-none">아직 폴더가 없습니다.</p>';
  const [w,close]=fsheet(`<div class="memo-top"><button type="button" class="memo-x" data-mf-x aria-label="닫기">✕</button><span class="memo-kind">${SCN(sc)} 폴더 관리</span><span class="memo-state"></span></div>
   <div class="mf-mlist">${body()}</div><div class="plan-actions"><button type="button" class="btn primary" data-mf-new2>＋ 새 폴더</button></div>`);
  const redraw=async()=>{await loadFolders();w.querySelector('.mf-mlist').innerHTML=body()};
  document.addEventListener('mf-changed',redraw);const obs=new MutationObserver(()=>{if(!w.isConnected){document.removeEventListener('mf-changed',redraw);obs.disconnect()}});obs.observe(document.body,{childList:true});
  w.addEventListener('click',async e=>{const b=e.target.closest('[data-mf-mv],[data-mf-edit],[data-mf-sub],[data-mf-new2]');if(!b)return;
   if(b.dataset.mfMv){const f=fOf(b.dataset.mfMv);const sibs=folders.filter(x=>x.scope===sc&&(x.parent||'')===(f.parent||''));const i=sibs.indexOf(f),j=i+Number(b.dataset.d);if(j<0||j>=sibs.length)return;
    [sibs[i],sibs[j]]=[sibs[j],sibs[i]];for(let k=0;k<sibs.length;k++){if(sibs[k].order!==k+1){sibs[k].order=k+1;await R().put(sibs[k])}}await redraw();window.archiveRefresh?.();return}
   if(b.dataset.mfEdit){folderSheet(sc,fOf(b.dataset.mfEdit));return}
   if(b.dataset.mfSub){folderSheet(sc,null,b.dataset.mfSub);return}
   if(b.hasAttribute('data-mf-new2')){folderSheet(sc,null);return}})}
 document.addEventListener('click',e=>{const b=e.target.closest('[data-mf-go],[data-mf-new],[data-mf-manage],[data-mf-sort]');if(!b||b.closest('.memo-sheet'))return;e.preventDefault();
  if(b.dataset.mfGo!=null){const [sc,id]=[b.dataset.mfGo.slice(0,b.dataset.mfGo.indexOf(':')),b.dataset.mfGo.slice(b.dataset.mfGo.indexOf(':')+1)];if(sc==='idea'){ideaFolder=id;ideaTopic=''}else memoFolder=id;window.archiveShow?.('records',sc);return}
  if(b.dataset.mfNew){folderSheet(b.dataset.mfNew,null);return}
  if(b.dataset.mfManage){manageSheet(b.dataset.mfManage);return}
  if(b.dataset.mfSort){sortBy=b.dataset.mfSort;try{localStorage.setItem(SORTK,sortBy)}catch{}window.archiveRefresh?.();return}});
 /* ── 연결: 영역 화면 · ＋ 버튼 · 홈 ── */
 document.addEventListener('click',async e=>{const o=e.target.closest('[data-memo-open]');if(o){e.preventDefault();const list=await R().all();const r=list.find(x=>x.id===o.dataset.memoOpen);if(r){openType=r.type;open(r)}return}
  const n=e.target.closest('[data-memo-new]');if(n){e.preventDefault();openType=n.dataset.memoNew||'memo';open(null)}},true);
 window.archiveViews=Object.assign(window.archiveViews||{},{memo:viewMemo,idea:viewIdea});
 window.archiveMemo={MOODS,WEATHER,todayStr,open,folderSheet,manageSheet,loadFolders,recent:async n=>(await R().all()).filter(r=>r.type==='memo'||r.type==='idea').sort((a,b)=>String(b.updatedAt).localeCompare(String(a.updatedAt))).slice(0,n),clean,textOf,hashTags,suggest};
})();
''',
 'memo.css': r'''/* memo-20261218: Memo · Brainstorm 디자인 (리퀴드 글래스) */
.memo-tools{display:flex;gap:10px;align-items:center;margin:0 0 16px;flex-wrap:wrap}
.memo-tools input{flex:1 1 220px;min-height:46px;padding:0 16px;border-radius:14px;border:1px solid rgba(255,255,255,.9);background:rgba(255,255,255,.62);font:inherit;font-size:15px;color:#16244A}
.memo-tools .btn{min-height:46px;white-space:nowrap}
.memo-h{margin:18px 2px 10px;font-size:15px;color:#16244A;display:flex;align-items:center;gap:6px}
.memo-h span{font-size:12px;color:#5B6B90;background:rgba(255,255,255,.7);border-radius:999px;padding:1px 8px}
.memo-grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(230px,1fr));gap:12px}
.memo-card{display:flex;flex-direction:column;gap:6px;text-align:left;min-height:110px;padding:14px 16px;border-radius:18px;border:1px solid rgba(255,255,255,.9);background:rgba(255,255,255,.66);box-shadow:inset 0 1px 0 #fff,0 6px 20px rgba(30,80,230,.07);font:inherit;cursor:pointer;color:#16244A;-webkit-backdrop-filter:blur(14px);backdrop-filter:blur(14px)}
.memo-card[data-color="blue"]{background:#E3ECFF}.memo-card[data-color="sky"]{background:#E0F2FE}.memo-card[data-color="mint"]{background:#DDF3EF}.memo-card[data-color="yellow"]{background:#FFF6D6}.memo-card[data-color="peach"]{background:#FFE9DF}.memo-card[data-color="lilac"]{background:#EEE7FF}.memo-card[data-color="gray"]{background:#EEF1F6}
.memo-card-t{font-size:16px;font-weight:700;display:flex;gap:6px;align-items:center}.memo-card-t i{font-style:normal}
.memo-pin{font-size:13px}
.memo-card-s{font-size:13.5px;color:#4A5878;line-height:1.5;display:-webkit-box;-webkit-line-clamp:3;-webkit-box-orient:vertical;overflow:hidden}
.memo-card-m{margin-top:auto;display:flex;flex-wrap:wrap;gap:4px;align-items:center;font-size:12px}
.memo-card-m em{font-style:normal;color:#1E50E6;background:rgba(255,255,255,.75);border-radius:999px;padding:1px 8px}
.memo-card-m b{margin-left:auto;font-weight:400;color:#5B6B90}
.memo-none{color:#5B6B90;margin:16px 4px}
.idea-topics{display:flex;gap:6px;overflow-x:auto;flex:1 1 240px;scrollbar-width:none;padding:2px}
.idea-topics::-webkit-scrollbar{display:none}
.idea-topics button{flex:0 0 auto;min-height:40px;padding:0 14px;border-radius:999px;border:1px solid rgba(255,255,255,.9);background:rgba(255,255,255,.55);font:inherit;font-size:14px;color:#5B6B90;cursor:pointer}
.idea-topics button.on{background:#1E50E6;color:#fff;border-color:#1E50E6}
.idea-topics button span{font-size:12px;opacity:.8}
.idea-group{margin-bottom:6px}
/* 빠른 기록 버튼 */
.area-fab{position:fixed;right:18px;bottom:28px;z-index:9;width:58px;height:58px;border-radius:50%;border:0;background:linear-gradient(160deg,#4C8DFF,#1E50E6);color:#fff;font-size:30px;line-height:1;box-shadow:0 10px 24px rgba(30,80,230,.32),inset 0 1px 0 rgba(255,255,255,.5);cursor:pointer}
@media (max-width:699px){.area-fab{bottom:calc(96px + env(safe-area-inset-bottom))}}
body.memo-open{overflow:hidden}
body.memo-open .area-fab,body.memo-open .nav-tabbar,body.memo-open .nav-fabs{display:none!important}
/* 편집 창 */
.memo-sheet{position:fixed;inset:0;z-index:60;background:rgba(22,36,74,.28);display:flex;align-items:center;justify-content:center;-webkit-backdrop-filter:blur(6px);backdrop-filter:blur(6px)}
.memo-panel{position:relative;width:min(780px,calc(100vw - 40px));height:min(88vh,900px);display:flex;flex-direction:column;gap:10px;padding:16px 18px 14px;border-radius:26px;background:rgba(248,251,255,.97);border:1px solid #fff;box-shadow:0 24px 60px rgba(22,36,74,.25);overflow:hidden}
.memo-panel[data-color="blue"]{background:#F1F6FF}.memo-panel[data-color="yellow"]{background:#FFFBEA}.memo-panel[data-color="mint"]{background:#F0FAF7}.memo-panel[data-color="peach"]{background:#FFF5F0}.memo-panel[data-color="lilac"]{background:#F7F3FF}
@media (max-width:699px){.memo-sheet{align-items:stretch}.memo-panel{width:100vw;height:100%;border-radius:0;padding:calc(12px + env(safe-area-inset-top)) 14px calc(12px + env(safe-area-inset-bottom))}}
.memo-top{display:flex;align-items:center;gap:6px}
.memo-x,.memo-ic{min-width:44px;height:44px;border-radius:14px;border:1px solid rgba(255,255,255,.9);background:rgba(255,255,255,.7);font-size:17px;cursor:pointer;color:#16244A}
.memo-ic.on{background:#E3ECFF;border-color:#BFD2FB}
.memo-type{display:flex;gap:3px;padding:3px;border-radius:14px;background:#E6ECF8}
.memo-type button{min-height:38px;padding:0 14px;border:0;border-radius:11px;background:transparent;font:inherit;font-size:14px;font-weight:600;color:#5B6B90;cursor:pointer}
.memo-type button.on{background:#fff;color:#1E50E6;box-shadow:0 2px 8px rgba(30,80,230,.12)}
.memo-state{flex:1;text-align:right;font-size:12.5px;color:#5B6B90;padding-right:4px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.memo-state.note{color:#1E50E6;font-weight:600}
@media (max-width:699px){.memo-state:not(.note){display:none}.memo-state.note{position:fixed;left:50%;transform:translateX(-50%);top:calc(68px + env(safe-area-inset-top));z-index:3;flex:none;max-width:88vw;white-space:normal;text-align:center;background:#16244A!important;color:#fff!important;-webkit-backdrop-filter:none!important;backdrop-filter:none!important;border-radius:999px;padding:7px 14px;font-size:13px;box-shadow:0 8px 20px rgba(22,36,74,.25);pointer-events:none}}
.memo-type button{white-space:nowrap}
.memo-pop{display:flex;flex-wrap:wrap;gap:6px;padding:8px;border-radius:16px;background:#fff;box-shadow:0 8px 24px rgba(22,36,74,.14)}
.memo-pop button{min-width:36px;height:36px;border-radius:10px;border:1px solid #D9E3F4;background:#fff;cursor:pointer;font-size:17px}
.memo-pop[hidden]{display:none}
.memo-colors{align-self:flex-end}
.memo-title{border:0;background:transparent;font:inherit;font-size:24px;font-weight:700;color:#16244A;padding:4px 2px;outline:none}
.memo-topic-row{display:flex;align-items:center;gap:8px}.memo-topic-row[hidden]{display:none}
.memo-topic-row label{font-size:13px;color:#5B6B90}
.memo-topic-row input{flex:1;min-height:40px;padding:0 12px;border-radius:12px;border:1px solid #D9E3F4;background:#fff;font:inherit;font-size:14px}
.memo-tb{display:flex;gap:6px;align-items:center;overflow-x:auto;scrollbar-width:none;padding:2px 0}
.memo-tb::-webkit-scrollbar{display:none}
.memo-tb>button,.memo-font,.memo-btb>button{flex:0 0 auto;min-width:44px;height:44px;padding:0 12px;border-radius:13px;border:1px solid rgba(255,255,255,.9);background:rgba(255,255,255,.75);font:inherit;font-size:15px;color:#16244A;cursor:pointer;display:inline-flex;align-items:center;justify-content:center;gap:4px;box-shadow:0 2px 8px rgba(30,80,230,.06)}
.memo-font{position:relative;font-weight:700}
.memo-font select{position:absolute;inset:0;opacity:0;cursor:pointer;font-size:16px}
.memo-blockify{color:#1E50E6!important;font-weight:600}
.memo-blockify.ready{background:#1E50E6!important;color:#fff!important;box-shadow:0 4px 14px rgba(30,80,230,.3)!important}
.memo-body{flex:1;overflow-y:auto;padding:12px 4px 20px;font-size:16.5px;line-height:1.7;color:#16244A;outline:none;-webkit-user-select:text;user-select:text}
.memo-body:empty::before{content:attr(data-placeholder);color:#9AA6C2}
.memo-body img{max-width:100%;border-radius:12px;display:block;margin:6px 0}
.memo-body ul{padding-left:22px;margin:4px 0}
ul.mchk{list-style:none;padding-left:4px}
ul.mchk>li{position:relative;padding-left:30px;min-height:28px}
ul.mchk>li::before{content:"";position:absolute;left:2px;top:4px;width:18px;height:18px;border-radius:6px;border:1.8px solid #7C93C9;background:#fff;cursor:pointer}
ul.mchk>li[data-done="1"]{color:#8A97B8;text-decoration:line-through}
ul.mchk>li[data-done="1"]::before{background:#1E50E6;border-color:#1E50E6;box-shadow:inset 0 0 0 3px #fff}
/* 카드 블록 */
.mblk{position:relative;display:flex;gap:10px;margin:10px 0;padding:12px 14px;border-radius:16px;background:#E3ECFF;border:1px solid rgba(30,80,230,.16);box-shadow:0 4px 14px rgba(30,80,230,.08)}
.mblk[data-color="sky"]{background:#E0F2FE}.mblk[data-color="mint"]{background:#DDF3EF}.mblk[data-color="yellow"]{background:#FFF6D6}.mblk[data-color="peach"]{background:#FFE9DF}.mblk[data-color="lilac"]{background:#EEE7FF}.mblk[data-color="gray"]{background:#EEF1F6}
.mblk.on{outline:2px solid #1E50E6;outline-offset:2px}
.mblk-h{flex:0 0 auto;font-size:20px;line-height:1.5;user-select:none}
.mblk-h[hidden]{display:none}
.mblk-c{flex:1;min-width:0}
.mblk.sent::after{content:"💡 Brainstorm에 보냄";position:absolute;right:10px;top:-10px;font-size:11px;font-weight:600;color:#1E50E6;background:#fff;border:1px solid #BFD2FB;border-radius:999px;padding:1px 8px}
/* 블록 도구 막대 */
.memo-btb{position:relative;display:flex;gap:6px;align-items:center;flex-wrap:wrap;padding:8px;border-radius:18px;background:#16244A}
.memo-btb[hidden]{display:none}
.memo-btb>button,.memo-btb .memo-font{background:rgba(255,255,255,.12)!important;color:#fff!important;border-color:rgba(255,255,255,.18)!important;box-shadow:none!important;min-height:40px;height:40px}
.memo-btb>button.danger{color:#FFB4A0!important}
.memo-btb .memo-pop{position:absolute;bottom:calc(100% + 8px);left:8px;right:8px}
/* 키워드 */
.memo-kw{display:flex;flex-wrap:wrap;gap:6px;align-items:center;border-top:1px solid #E1E8F5;padding-top:10px}
.memo-tags,.memo-sugs{display:flex;flex-wrap:wrap;gap:6px}
.memo-tag{display:inline-flex;align-items:center;gap:4px;font-size:13px;color:#1E50E6;background:#E3ECFF;border-radius:999px;padding:4px 10px}
.memo-tag.hash{background:#fff;border:1px solid #BFD2FB}
.memo-tag button{border:0;background:none;color:#5B6B90;cursor:pointer;font-size:14px;padding:0 0 0 2px}
.memo-tag-hint{font-size:12.5px;color:#8A97B8}
.memo-suggest{min-height:36px;padding:0 12px;border-radius:999px;border:1px dashed #7C93C9;background:transparent;font:inherit;font-size:13px;color:#1E50E6;cursor:pointer}
.memo-sugs button{min-height:34px;padding:0 12px;border-radius:999px;border:1px dashed #BFD2FB;background:#fff;font:inherit;font-size:13px;color:#16244A;cursor:pointer}
@media (max-width:699px){
 .memo-btb{flex-wrap:nowrap;overflow-x:auto;scrollbar-width:none;padding:6px}
 .memo-btb::-webkit-scrollbar{display:none}
 .memo-btb>button,.memo-btb .memo-font{flex:0 0 auto}
 .memo-btb .memo-pop{position:fixed;left:14px;right:14px;bottom:calc(84px + env(safe-area-inset-bottom))}
 .memo-title{font-size:21px}
}
/* mfolder-20261220: 메모 · 브레인스토밍 폴더 · 중요도 별점 · 키워드 칸 */
.mf-bar{margin:0 0 12px;display:flex;flex-direction:column;gap:8px}
.mf-row{display:flex;gap:6px;overflow-x:auto;scrollbar-width:none;padding:2px;align-items:center}
.mf-row::-webkit-scrollbar{display:none}
.mf-chip,.mf-add,.mf-manage{flex:0 0 auto;min-height:40px;padding:0 14px;border-radius:999px;border:1px solid rgba(255,255,255,.9);background:rgba(255,255,255,.62);font:inherit;font-size:14px;color:#33446E;cursor:pointer;white-space:nowrap}
.mf-chip[style]{border:1.5px solid var(--fc);box-shadow:inset 4px 0 0 var(--fc)}
.mf-chip span{font-size:12px;opacity:.75}
.mf-chip.on{background:#1E50E6;color:#fff;border-color:#1E50E6;box-shadow:none}
.mf-chip[style].on{background:var(--fc);border-color:var(--fc)}
.mf-chip.part{background:#fff;font-weight:600}
.mf-add{border:1.5px dashed #9FB4E8;background:#F5F8FF;color:#1E50E6;font-weight:600}
.mf-manage{color:#5B6B90}
.mf-sub{padding-left:14px;position:relative}.mf-sub::before{content:'└';position:absolute;left:2px;top:50%;transform:translateY(-50%);color:#9AA6C3}
.mf-sub .mf-chip{min-height:34px;font-size:13px}
.mf-sort{margin:0 0 12px}
.memo-stars{display:block;font-style:normal;font-size:13px;letter-spacing:1px;color:#F2A60C;line-height:1;margin:0 0 4px}
.memo-stars s{text-decoration:none;color:rgba(22,36,74,.14)}
.memo-card-m .memo-cf{color:#16244A;background:#fff;border:1px solid var(--fc);box-shadow:inset 3px 0 0 var(--fc)}
/* 편집기: 폴더 · 중요도 · 키워드 */
.memo-meta{display:flex;flex-direction:column;gap:8px;padding:2px 0 4px}
.memo-mrow{display:flex;align-items:center;gap:10px;min-width:0}
.memo-mrow>label{flex:0 0 52px;font-size:13px;color:#5B6B90;font-weight:600}
.memo-folder{flex:1;min-width:0;min-height:40px;padding:0 12px;border-radius:12px;border:1px solid #D9E3F4;background:#fff;font:inherit;font-size:14px;color:#16244A}
.memo-starpick{display:flex;align-items:center;gap:2px}
.memo-starpick button{width:34px;height:34px;border:0;background:none;font-size:24px;line-height:1;color:#D5DCEA;cursor:pointer;padding:0;transition:transform .12s}
.memo-starpick button.on{color:#F2A60C}.memo-starpick button:active{transform:scale(1.2)}
.memo-starn{margin-left:8px;font-size:12.5px;color:#8A97B8}
.memo-kwbox{flex:1;min-width:0;display:flex;flex-wrap:wrap;gap:6px;align-items:center;min-height:40px;padding:4px 8px;border-radius:12px;border:1px solid #D9E3F4;background:#fff}
.memo-kwbox .memo-tags{display:contents}
.memo-kwbox .memo-kwin{flex:1 1 120px;min-width:100px;border:0!important;outline:0;background:none!important;box-shadow:none!important;padding:0 4px!important;font:inherit;font-size:14px;min-height:30px!important;height:30px;color:#16244A;border-radius:0!important}
.memo-kwrow{align-items:flex-start}.memo-kwrow>label{padding-top:11px}
/* 폴더 만들기 · 관리 */
.mf-prev{display:inline-flex;align-items:center;gap:8px;align-self:flex-start;padding:8px 16px 8px 12px;border-radius:999px;background:#fff;border:1.5px solid var(--fc);box-shadow:inset 5px 0 0 var(--fc);font-size:15px}
.mf-prev span{font-size:20px}
.mf-sheet .folder-color-picker{display:flex;gap:10px;align-items:center;max-width:320px}
.mf-sheet .folder-color-picker input[type=text]{flex:1;min-width:0;text-transform:uppercase}
.mf-sheet .folder-emoji-options{display:flex;flex-wrap:wrap;gap:5px}
.mf-sheet .folder-emoji-options button{font-size:22px;min-width:44px}
.mf-sheet .folder-emoji-options button.selected{background:#edf0ff;border-color:#465cc7}
.mf-del{color:#C0392B;margin-right:auto}
.mf-mlist{display:flex;flex-direction:column;gap:6px}
.mf-mrow{display:flex;align-items:center;gap:8px;padding:10px 12px;border-radius:14px;background:#fff;border:1px solid #E6ECF6;box-shadow:inset 4px 0 0 var(--fc)}
.mf-mrow.sub{margin-left:22px}
.mf-mname{flex:1;min-width:0;font-size:14.5px;color:#16244A;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.mf-mact{display:flex;gap:4px;flex:0 0 auto}
.mf-mact button{min-height:32px;padding:0 10px;border-radius:999px;border:1px solid #D9E3F4;background:#F7F9FD;font:inherit;font-size:12.5px;color:#33446E;cursor:pointer}
.mf-mact button:disabled{opacity:.35;cursor:default}
''',
 'records.js': r'''/* areas-20261218 · memo-20261218: 새 기록 저장소 (메모·일기·아이디어·할 일·프로젝트·목표·단어)
   - 스크랩 저장소(personal-scrap-hub-v1)와 완전히 분리된 별도 저장소
   - 게스트 게시(스크랩만)에는 포함되지 않음 */
(()=>{
 if(window.SCRAP_GUEST_MODE)return;
 const NAME='personal-archive-records-v1',STORE='records',TYPES=['memo','diary','idea','task','project','goal','word','wcat','character','relation','person','pcat','mfolder']; /* people-20261219: 실존 인물 · 인물 하위 분류 */ /* story-20261218: 단어·분류(+ 다음 단계 캐릭터·관계도) */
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
 const PAGE={proj:['work','project'],goalv:['work','goal'],wcat:['story','words'],word:['story','words'],char:['story','characters'],rboard:['story','relations'],person:['story','people'],kw:['home','kw'],tlc:['story','people']};let searchSeq=0;
 window.archiveArea=st;
 /* ── 주소(#/@home, #/@records/memo, #/@work/schedule, #/@scrap) ── */
 const hashOf=()=>st.area==='day'?'#/@day/'+st.day:PAGE[st.area]?'#/@'+st.area+'/'+encodeURIComponent(st.item):st.area==='scrap'?(route.platform?'#/'+encodeURIComponent(route.platform)+(route.folder?'/'+encodeURIComponent(route.folder):''):'#/@scrap'):st.area==='home'?'#/':'#/@'+st.area+'/'+st.sub[st.area];
 const setHash=()=>{try{history.replaceState({navkit:1,p:route.platform,f:route.folder,navDepth:0,area:st.area},'',hashOf())}catch{}};
 (()=>{const h=location.hash||'';const dm=/^#\/@day\/(\d{4}-\d{2}-\d{2})/.exec(h);if(dm){st.area='day';st.day=dm[1];return}const pm=/^#\/@(proj|goalv|wcat|word|char|rboard|person|kw|tlc)\/([^/?#]+)/.exec(h);if(pm){st.area=pm[1];st.item=decodeURIComponent(pm[2]);return}const m=/^#\/@(records|work|scrap|story)(?:\/([a-z]+))?/.exec(h);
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
    paint([]);(window.archiveRecords?.all()||Promise.resolve([])).then(all=>paint(all.filter(r=>r.type!=='wcat'&&r.type!=='pcat'&&r.type!=='mfolder'&&!(r.type==='relation'&&r.kind!=='board')&&[r.title,r.text,(r.tags||[]).join(' '),r.topic||''].join(' ').toLocaleLowerCase().includes(q)))).catch(()=>{});return}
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
  const PF={proj:()=>window.archiveWork?.viewProjectPage,goalv:()=>window.archiveWork?.viewGoalPage,wcat:()=>window.archiveStory?.viewCatPage,word:()=>window.archiveStory?.viewWordPage,char:()=>window.archiveChars?.viewCharPage,rboard:()=>window.archiveRel?.viewBoardPage,person:()=>window.archivePeople?.viewPersonPage,kw:()=>window.archiveKw?.view,tlc:()=>window.archiveTlc?.view}[st.area]?.();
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
}
for name, body in FILES.items():
    p = pathlib.Path(name)
    if not p.exists() or p.read_text(encoding='utf-8') != body:
        p.write_text(body, encoding='utf-8'); changed.append(name)

s0 = s
REPL = [
 ('<script src="./records.js?v=people-20261219"></script>', f'<script src="./records.js?v={MARK}"></script>'),
 ('<link rel="stylesheet" href="./memo.css?v=memo-20261218">', f'<link rel="stylesheet" href="./memo.css?v={MARK}">'),
 ('<script src="./memo.js?v=plan-20261218"></script>', f'<script src="./memo.js?v={MARK}"></script>'),
 ('<script src="./areas.js?v=tlc-20261220"></script>', f'<script src="./areas.js?v={MARK}"></script>'),
]
for old, new in REPL:
    if new in s: continue
    assert s.count(old) == 1, f'index.html에서 연결 위치를 찾지 못했습니다: {old} — 중단합니다.'
    s = s.replace(old, new)
if s != s0:
    shutil.copy(idx, f'index.html.before-mfolder-{stamp}.bak')
    idx.write_text(s, encoding='utf-8'); changed.append('index.html')

assert hashlib.md5(guest.read_bytes()).hexdigest() == g_md5, '게스트 화면 파일이 바뀌었습니다. 중단합니다.'
print('변경된 파일:', ', '.join(changed) if changed else '없음 (이미 적용됨)')
print('게스트 화면(guest-app.html): 변경 없음')
