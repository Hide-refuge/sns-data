# 웹사이트 개선 1차 · Story 2단계 캐릭터 설정 카드 (chars-20261218)
# 1) Story › Characters: 이름(필수) · 별칭 · 나이 · 성별 · 역할 · 한 줄 소개 · 대표 대사 · 욕망 · 결핍 · 비밀
# 2) 항목 칸: 칸마다 Words 단어 카드를 분류에 상관없이 추가 (칸 이름 변경·추가·삭제, 없는 단어는 바로 Words에 등록)
# 3) 배경 이야기(연표) · 기타 참고(메모장처럼 바로 적기·고치기·지우기)
# 4) 첨부: 사진(대표 이미지 + 여러 장) · 메모 연결 · 링크
# 5) 작품 구분 없이 두고 작품명 키워드를 붙이면 묶음 자동 생성 · 단어 페이지에 '쓰는 캐릭터' 표시 · Home 검색에 캐릭터 포함
# ※ 게스트 화면(guest-app.html)은 수정하지 않음 · 저장 형식 변경 없음
# 사용: 사이트 폴더에서 python3 charf.py  (여러 번 실행해도 결과 같음)
# 되돌리기: 만들어진 .bak 파일로 index.html 복원, chars.js · chars.css 삭제, areas.js · story.js는 이전 버전으로
import pathlib, shutil, sys, datetime, hashlib

MARK = 'chars-20261218'
idx, guest = pathlib.Path('index.html'), pathlib.Path('guest-app.html')
for f in (idx, guest, pathlib.Path('story.js'), pathlib.Path('records.js')):
    if not f.exists(): sys.exit(f'{f}을(를) 찾지 못했습니다. 사이트 폴더(sns-data)에서 실행해 주세요. 중단합니다.')
s = idx.read_text(encoding='utf-8')
g_md5 = hashlib.md5(guest.read_bytes()).hexdigest()
stamp = datetime.datetime.now().strftime('%Y%m%d-%H%M%S')
changed = []
if 'story.js?v=' not in s:
    sys.exit('index.html에 Story 1단계(story) 적용 내용이 없습니다. main 최신 내용에서 브랜치를 만들었는지 확인해 주세요. 중단합니다.')

FILES = {
 'chars.js': r'''/* chars-20261218: Story 영역 2단계 — Characters(캐릭터 설정 카드)
   - 기본 정보: 이름(필수) · 별칭 · 나이 · 성별 · 역할 · 한 줄 소개 · 대표 대사 · 욕망 · 결핍 · 비밀
   - 항목 칸: 칸마다 Words 단어 카드를 분류에 상관없이 추가(칸 이름·추가·삭제 자유)
   - 배경 이야기(연표) · 기타 참고(메모장처럼 바로 적는 아이디어)
   - 첨부: 사진(대표 이미지 + 여러 장) · 메모 연결 · 링크
   - 작품 구분 없이 두고, 작품명 키워드를 붙이면 그 이름으로 묶음이 생김 */
(()=>{
 if(window.SCRAP_GUEST_MODE)return;
 const R=()=>window.archiveRecords;
 const esc=s=>String(s??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
 const uid=()=>crypto.randomUUID?.()||Date.now()+'-'+Math.random().toString(36).slice(2);
 const SUP='⁰¹²³⁴⁵⁶⁷⁸⁹';const sup=n=>n?String(n).split('').map(d=>SUP[d]||d).join(''):'';
 const list=s=>String(s||'').split(/[,，、\n]/).map(x=>x.trim()).filter(Boolean);
 const ROLES=['주인공','조연','적대자','조력자','단역'];
 const GENDER=['여성','남성','기타','미정'];
 const DEFAULT_SECS=['외모','성격','말투','습관 · 버릇'];
 const COLORS=['#4F7BFF','#FF7A45','#12A38A','#9B5DE5','#E8A33A','#E2557A','#3A9BD9'];
 const colorOf=s=>{let h=0;for(const c of String(s||''))h=(h*31+c.charCodeAt(0))>>>0;return COLORS[h%COLORS.length]};
 const avatar=(c,size='')=>c.cover?`<img class="cav ${size}" src="${esc(c.cover)}" alt="">`:`<span class="cav ${size}" style="background:${colorOf(c.name)}">${esc((c.name||'?').trim().slice(0,1))}</span>`;
 /* ── 데이터 ── */
 let cache={chars:[],words:[],memos:[],cats:[]};
 async function load(){const all=await R().all();const S=window.archiveStory;let cats=[];try{if(S)cats=(await S.load()).cats}catch{}
  cache={chars:all.filter(r=>r.type==='character'),words:all.filter(r=>r.type==='word'),memos:all.filter(r=>r.type==='memo'),cats};return cache}
 const fmtAt=at=>{const d=new Date(at);return isNaN(d)?'':d.toLocaleString('ko-KR',{year:'numeric',month:'numeric',day:'numeric',hour:'2-digit',minute:'2-digit'})};
 const works=()=>[...new Set(cache.chars.flatMap(c=>c.works||[]))].sort((a,b)=>a.localeCompare(b,'ko'));
 const word=id=>cache.words.find(w=>w.id===id);
 const byWord=id=>cache.chars.filter(c=>(c.secs||[]).some(s=>(s.words||[]).includes(id)));
 function toast(t){let el=document.getElementById('planToast');if(!el){el=document.createElement('div');el.id='planToast';el.className='plan-toast';el.setAttribute('aria-live','polite');document.body.append(el)}
  el.textContent=t;el.classList.add('show');clearTimeout(el._t);el._t=setTimeout(()=>el.classList.remove('show'),2600)}
 const refresh=()=>window.archiveRefresh?.();
 const textOf=c=>[c.alias,c.intro,c.line,c.desire,c.lack,c.secret,(c.notes||[]).map(n=>n.text).join(' '),(c.timeline||[]).map(t=>t.text).join(' ')].filter(Boolean).join(' ');
 async function save(c){c.title=c.name;c.text=textOf(c);await R().put(c);return c}
 function resize(file,max){return new Promise((ok,no)=>{const img=new Image(),url=URL.createObjectURL(file);img.onload=()=>{const k=Math.min(1,max/Math.max(img.width,img.height));const cv=document.createElement('canvas');cv.width=Math.round(img.width*k);cv.height=Math.round(img.height*k);cv.getContext('2d').drawImage(img,0,0,cv.width,cv.height);URL.revokeObjectURL(url);ok(cv.toDataURL('image/jpeg',.82))};img.onerror=()=>{URL.revokeObjectURL(url);no(Error('이미지를 읽지 못했습니다.'))};img.src=url})}
 /* ── 목록 ── */
 const ui={q:'',work:''};
 const charCard=c=>`<button type="button" class="panel ccard" data-char-open="${esc(c.id)}">${avatar(c)}<span class="ccard-b"><span class="ccard-t"><b>${esc(c.name||'이름 없음')}</b>${c.role?`<em>${esc(c.role)}</em>`:''}</span>
  <span class="ccard-m">${[c.alias,c.age,c.gender].filter(Boolean).map(esc).join(' · ')}</span>${c.intro?`<span class="ccard-i">${esc(c.intro)}</span>`:''}${c.line?`<span class="ccard-l">“${esc(c.line)}”</span>`:''}</span></button>`;
 async function viewCharacters(v){await load();const ws=works(),q=ui.q.trim().toLowerCase();
  if(ui.work&&ui.work!=='__none'&&!ws.includes(ui.work))ui.work='';
  const hit=c=>!q||[c.name,c.alias,c.role,c.intro,c.line,(c.works||[]).join(' ')].join(' ').toLowerCase().includes(q);
  const all=cache.chars.filter(hit).sort((a,b)=>String(a.name).localeCompare(String(b.name),'ko'));
  const none=all.filter(c=>!(c.works||[]).length);
  v.insertAdjacentHTML('beforeend',`<div class="memo-tools"><input id="charQ" type="search" placeholder="이름 · 별칭 · 소개 · 작품 검색" value="${esc(ui.q)}" autocomplete="off"><button type="button" class="btn primary" data-char-new>＋ 캐릭터</button></div>
   ${ws.length?`<div class="plan-chips wfilter" role="tablist" aria-label="작품 묶음"><button type="button" data-cwork="" class="${!ui.work?'on':''}">전체 ${cache.chars.length}</button>${ws.map(w=>`<button type="button" data-cwork="${esc(w)}" class="${ui.work===w?'on':''}">📖 ${esc(w)} ${cache.chars.filter(c=>(c.works||[]).includes(w)).length}</button>`).join('')}${cache.chars.some(c=>!(c.works||[]).length)?`<button type="button" data-cwork="__none" class="${ui.work==='__none'?'on':''}">작품 없음</button>`:''}</div>`:''}<div id="charBody"></div>`);
  const body=v.querySelector('#charBody');
  if(!cache.chars.length){body.innerHTML='<div class="panel area-empty"><b>아직 캐릭터가 없습니다</b><p>＋ 캐릭터로 이름부터 적어 보세요. 작품명을 키워드로 붙이면 작품별 묶음이 자동으로 생깁니다.</p></div>';return}
  const grid=l=>l.length?`<div class="cgrid">${l.map(charCard).join('')}</div>`:'<p class="pday-none">해당하는 캐릭터가 없습니다.</p>';
  if(ui.work==='__none'){body.innerHTML=`<h4 class="memo-h">작품 없음 <span>${none.length}</span></h4>${grid(none)}`}
  else if(ui.work){const l=all.filter(c=>(c.works||[]).includes(ui.work));body.innerHTML=`<h4 class="memo-h">📖 ${esc(ui.work)} <span>${l.length}</span></h4>${grid(l)}`}
  else{body.innerHTML=ws.map(w=>{const l=all.filter(c=>(c.works||[]).includes(w));return l.length?`<h4 class="memo-h">📖 ${esc(w)} <span>${l.length}</span></h4>${grid(l)}`:''}).join('')+(none.length?`<h4 class="memo-h">${ws.length?'작품 없음':'캐릭터'} <span>${none.length}</span></h4>${grid(none)}`:'')||'<p class="pday-none">찾는 캐릭터가 없습니다.</p>'}
  const inp=v.querySelector('#charQ');inp.addEventListener('keydown',e=>{if(e.key==='Enter'){ui.q=inp.value;refresh()}});inp.addEventListener('search',()=>{ui.q=inp.value;refresh()})}
 /* ── 캐릭터 페이지 ── */
 async function viewCharPage(v,id){await load();const c=cache.chars.find(x=>x.id===id);
  if(!c){window.archiveCrumb?.([['story','Story'],['story/characters','Characters'],['','찾을 수 없음']]);v.innerHTML='<div class="panel area-empty"><b>캐릭터를 찾지 못했습니다</b><p>삭제되었거나 다른 기기에서 아직 동기화되지 않았습니다.</p><button type="button" class="btn" data-area="story/characters">Characters로</button></div>';return}
  window.archiveCrumb?.([['story','Story'],['story/characters','Characters'],['',c.name||'캐릭터']]);
  const secs=c.secs||[],tl=[...(c.timeline||[])].sort((a,b)=>String(a.when).localeCompare(String(b.when),'ko',{numeric:true})),notes=[...(c.notes||[])].sort((a,b)=>String(b.at).localeCompare(String(a.at)));
  const wcard=(w,sid)=>w?`<span class="cwc"><button type="button" class="cwc-b" data-word-open="${esc(w.id)}"><b>${esc(w.term)}${sup(w.sense)}</b><span>${esc(w.meaning||'')}</span></button><button type="button" class="cwc-x" data-csec-unword="${esc(sid)}" data-v="${esc(w.id)}" aria-label="빼기">×</button></span>`:'';
  const field=(k,label,val)=>`<div class="cfield"><span>${label}</span><p>${val?esc(val).replace(/\n/g,'<br>'):'<i>비어 있음</i>'}</p></div>`;
  v.innerHTML=`<div class="chead panel">${avatar(c,'big')}<div class="chead-b"><div class="chead-t"><h2>${esc(c.name)}</h2>${c.role?`<span class="wst big">${esc(c.role)}</span>`:''}</div>
    <p class="chead-m">${[c.alias&&'별칭 '+c.alias,c.age,c.gender].filter(Boolean).map(esc).join(' · ')||'별칭 · 나이 · 성별 미입력'}</p>
    ${c.intro?`<p class="chead-i">${esc(c.intro)}</p>`:''}${c.line?`<p class="chead-l">“${esc(c.line)}”</p>`:''}
    <div class="wtags">${(c.works||[]).map(w=>`<button type="button" class="memo-tag" data-cwork-go="${esc(w)}">📖 ${esc(w)}</button>`).join('')}</div></div>
    <button type="button" class="btn" data-char-edit="${esc(c.id)}">편집</button></div>
   <section class="pday-sec"><div class="pday-h"><h4>항목 칸 <span>${secs.length}</span></h4><button type="button" class="btn" data-csec-add="${esc(c.id)}">＋ 칸 추가</button></div>
    <div class="csecs">${secs.map(s=>`<div class="panel csec"><div class="csec-h"><b>${esc(s.title)}</b><span class="csec-n">${(s.words||[]).length}</span><button type="button" class="csec-e" data-csec-rename="${esc(s.id)}" aria-label="칸 이름 바꾸기">✎</button><button type="button" class="csec-e" data-csec-del="${esc(s.id)}" aria-label="칸 삭제">🗑</button></div>
     <div class="cwcs">${(s.words||[]).map(id=>wcard(word(id),s.id)).join('')}<button type="button" class="cwc-add" data-csec-pick="${esc(s.id)}">＋ 단어 카드</button></div>${s.memo?`<p class="csec-memo">${esc(s.memo)}</p>`:''}</div>`).join('')||'<p class="pday-none">칸을 추가해 단어 카드를 모아 보세요.</p>'}</div></section>
   <section class="pday-sec"><div class="pday-h"><h4>욕망 · 결핍 · 비밀</h4></div><div class="panel cfields">${field('desire','욕망 · 원하는 것',c.desire)}${field('lack','결핍',c.lack)}${field('secret','비밀',c.secret)}</div></section>
   <section class="pday-sec"><div class="pday-h"><h4>배경 이야기 (연표) <span>${tl.length}</span></h4></div>
    <div class="panel ctl">${tl.map(t=>`<div class="ctl-r"><span class="ctl-w">${esc(t.when||'—')}</span><p>${esc(t.text)}</p><button type="button" class="cwc-x" data-ctl-del="${esc(t.id)}" aria-label="삭제">×</button></div>`).join('')||'<p class="pday-none">시점과 사건을 순서대로 적어 보세요.</p>'}
    <div class="ctl-add"><input id="ctlWhen" class="wline" placeholder="시점 (예: 7살, 2019년, 1부)" maxlength="30"><input id="ctlText" class="wline" placeholder="사건 · 내용 (Enter)" maxlength="300"><button type="button" class="btn" data-ctl-add="${esc(c.id)}">추가</button></div></div></section>
   <section class="pday-sec"><div class="pday-h"><h4>기타 참고 <span>${notes.length}</span></h4></div>
    <div class="panel cnotes"><div class="cnote-add"><textarea id="cnoteIn" class="wta" rows="2" placeholder="생각날 때마다 바로 적기"></textarea><button type="button" class="btn primary" data-cnote-add="${esc(c.id)}">추가</button></div>
    ${notes.map(n=>`<div class="cnote" data-cnote="${esc(n.id)}"><p>${esc(n.text).replace(/\n/g,'<br>')}</p><span>${esc(fmtAt(n.at))}</span><div class="cnote-a"><button type="button" data-cnote-edit="${esc(n.id)}" aria-label="고치기">✎</button><button type="button" data-cnote-del="${esc(n.id)}" aria-label="삭제">🗑</button></div></div>`).join('')}</div></section>
   <section class="pday-sec"><div class="pday-h"><h4>사진 <span>${(c.photos||[]).length}</span></h4><label class="btn cfile">＋ 사진<input type="file" accept="image/*" multiple id="cphotoIn" hidden></label></div>
    ${(c.photos||[]).length?`<div class="cphotos">${c.photos.map((p,i)=>`<figure><img src="${esc(p)}" alt="첨부 사진 ${i+1}" data-cphoto-view="${i}"><figcaption><button type="button" data-cphoto-cover="${i}">대표로</button><button type="button" data-cphoto-del="${i}" aria-label="사진 삭제">🗑</button></figcaption></figure>`).join('')}</div>`:'<p class="pday-none">참고 사진을 여러 장 붙일 수 있습니다. 한 장을 대표 이미지로 고를 수 있습니다.</p>'}</section>
   <section class="pday-sec"><div class="pday-h"><h4>연결한 메모 <span>${(c.memos||[]).length}</span></h4></div>
    <div class="panel clinks">${(c.memos||[]).map(id=>{const m=cache.memos.find(x=>x.id===id);return `<span class="clink"><button type="button" class="area-row" data-memo-open="${esc(id)}"><span class="area-row-t">${esc(m?(m.title||'제목 없는 메모'):'삭제된 메모')}</span></button><button type="button" class="cwc-x" data-cmemo-del="${esc(id)}" aria-label="연결 해제">×</button></span>`}).join('')}
     <input id="cmemoQ" class="wline" type="search" placeholder="연결할 메모 검색" autocomplete="off"><div class="plan-linkres" id="cmemoRes"></div></div></section>
   <section class="pday-sec"><div class="pday-h"><h4>링크 <span>${(c.links||[]).length}</span></h4></div>
    <div class="panel clinks">${(c.links||[]).map((l,i)=>`<span class="clink"><a class="area-row" href="${esc(l.url)}" target="_blank" rel="noopener noreferrer"><span class="area-row-t">${esc(l.label||l.url)}</span><span class="area-row-m">${esc(l.url)}</span></a><button type="button" class="cwc-x" data-clink-del="${i}" aria-label="링크 삭제">×</button></span>`).join('')}
     <div class="ctl-add"><input id="clinkUrl" class="wline" type="url" placeholder="https:// 주소" inputmode="url"><input id="clinkLabel" class="wline" placeholder="이름 (선택)" maxlength="60"><button type="button" class="btn" data-clink-add="${esc(c.id)}">추가</button></div></div></section>`;
  /* 페이지 안 입력 */
  const get=async()=>{await load();return cache.chars.find(x=>x.id===id)};
  const ti=v.querySelector('#ctlText');ti?.addEventListener('keydown',e=>{if(e.key==='Enter'&&!e.isComposing){e.preventDefault();v.querySelector('[data-ctl-add]').click()}});
  const ni=v.querySelector('#cnoteIn');ni?.addEventListener('keydown',e=>{if(e.key==='Enter'&&(e.metaKey||e.ctrlKey)){e.preventDefault();v.querySelector('[data-cnote-add]').click()}});
  const pi=v.querySelector('#cphotoIn');pi?.addEventListener('change',async()=>{const files=[...pi.files||[]];if(!files.length)return;const x=await get();x.photos=x.photos||[];
   for(const f of files.slice(0,10)){try{x.photos.push(await resize(f,1280))}catch(err){toast(err.message)}}if(!x.cover&&x.photos.length)x.cover=await shrink(x.photos[0]);await save(x);toast(`사진 ${files.length}장을 붙였습니다.`);refresh()});
  const mq=v.querySelector('#cmemoQ'),mr=v.querySelector('#cmemoRes');mq?.addEventListener('input',()=>{const q=mq.value.trim().toLowerCase();if(!q){mr.innerHTML='';return}
   const have=new Set(c.memos||[]);mr.innerHTML=cache.memos.filter(m=>!have.has(m.id)&&[m.title,m.text].join(' ').toLowerCase().includes(q)).slice(0,8).map(m=>`<button type="button" data-cmemo-add="${esc(m.id)}">메모 · ${esc(m.title||'제목 없는 메모')}</button>`).join('')||'<span class="memo-tag-hint">찾는 메모가 없습니다.</span>'})}
 function shrink(dataUrl){return new Promise(ok=>{const img=new Image();img.onload=()=>{const k=Math.min(1,480/Math.max(img.width,img.height));const cv=document.createElement('canvas');cv.width=Math.round(img.width*k);cv.height=Math.round(img.height*k);cv.getContext('2d').drawImage(img,0,0,cv.width,cv.height);ok(cv.toDataURL('image/jpeg',.82))};img.onerror=()=>ok(dataUrl);img.src=dataUrl})}
 /* ── 기본 정보 편집 창 ── */
 async function charSheet(c){await load();const isNew=!c;
  c=c?JSON.parse(JSON.stringify(c)):{id:uid(),type:'character',name:'',alias:'',age:'',gender:'',role:'',intro:'',line:'',desire:'',lack:'',secret:'',works:ui.work&&ui.work!=='__none'?[ui.work]:[],secs:DEFAULT_SECS.map(t=>({id:uid(),title:t,words:[]})),timeline:[],notes:[],photos:[],memos:[],links:[]};
  const wrap=document.createElement('div');wrap.className='memo-sheet plan-sheet char-sheet';wrap.setAttribute('role','dialog');wrap.setAttribute('aria-modal','true');document.body.append(wrap);document.body.classList.add('memo-open');
  const close=()=>{wrap.remove();document.body.classList.remove('memo-open')};
  const q=s=>wrap.querySelector(`[data-c="${s}"]`);
  const keep=()=>{['name','alias','age','intro','line','desire','lack','secret'].forEach(k=>{if(q(k))c[k]=q(k).value});const g=q('genderIn');if(g&&g.value.trim())c.gender=g.value.trim();const r=q('roleIn');if(r&&r.value.trim())c.role=r.value.trim()};
  const ch=(k,opts,cur)=>`<div class="plan-chips">${opts.map(o=>`<button type="button" data-ck="${k}" data-v="${esc(o)}" class="${cur===o?'on':''}">${esc(o)}</button>`).join('')}</div>`;
  const draw=()=>{const ws=[...new Set([...works(),...c.works])];
   wrap.innerHTML=`<div class="memo-panel plan-panel"><div class="memo-top"><button type="button" class="memo-x" data-ck="close" aria-label="닫기">✕</button><span class="memo-kind">캐릭터</span><span class="memo-state"></span>${isNew?'':'<button type="button" class="memo-ic danger" data-ck="del" aria-label="삭제">🗑</button>'}</div>
    <div class="csheet-top">${avatar(c,'mid')}<div><label class="btn cfile">대표 이미지<input type="file" accept="image/*" data-c="cover" hidden></label>${c.cover?'<button type="button" class="btn" data-ck="uncover">지우기</button>':''}</div></div>
    <input class="memo-title" data-c="name" placeholder="이름 (필수)" maxlength="40" value="${esc(c.name)}">
    <div class="wgrid2"><div class="plan-field"><label>별칭</label><input class="wline" data-c="alias" value="${esc(c.alias)}" maxlength="40"></div><div class="plan-field"><label>나이</label><input class="wline" data-c="age" value="${esc(c.age)}" maxlength="20" placeholder="예: 27세, 10대 후반"></div></div>
    <div class="plan-field"><label>성별</label>${ch('gender',GENDER,c.gender)}</div>
    <div class="plan-field"><label>역할</label>${ch('role',[...new Set([...ROLES,...cache.chars.map(x=>x.role).filter(Boolean)])],c.role)}<input class="wtag-add" data-c="roleIn" placeholder="+ 직접 입력"></div>
    <div class="plan-field"><label>한 줄 소개</label><input class="wline" data-c="intro" value="${esc(c.intro)}" maxlength="120"></div>
    <div class="plan-field"><label>대표 대사</label><input class="wline" data-c="line" value="${esc(c.line)}" maxlength="160"></div>
    <div class="plan-field"><label>욕망 · 원하는 것 <small>(내세우는 이유와 실제로 원하는 것을 나눠 적어 보세요)</small></label><textarea class="wta" data-c="desire" rows="2">${esc(c.desire)}</textarea></div>
    <div class="wgrid2"><div class="plan-field"><label>결핍</label><textarea class="wta" data-c="lack" rows="2">${esc(c.lack)}</textarea></div><div class="plan-field"><label>비밀</label><textarea class="wta" data-c="secret" rows="2">${esc(c.secret)}</textarea></div></div>
    <div class="plan-field"><label>작품 키워드 <small>(붙이면 작품별 묶음이 생깁니다)</small></label><div class="plan-chips">${ws.map(w=>`<button type="button" data-ck="work" data-v="${esc(w)}" class="${c.works.includes(w)?'on':''}">📖 ${esc(w)}</button>`).join('')}</div><input class="wtag-add" data-c="workIn" placeholder="+ 새 작품명 (Enter)"></div>
    <div class="plan-actions"><button type="button" class="btn primary" data-ck="save">${isNew?'만들기':'저장'}</button></div></div>`};
  draw();setTimeout(()=>q('name')?.focus(),40);
  const redraw=()=>{const y=wrap.querySelector('.memo-panel')?.scrollTop||0;draw();const p=wrap.querySelector('.memo-panel');if(p)p.scrollTop=y};
  wrap.addEventListener('keydown',e=>{if(e.key==='Escape')close();if(e.target.matches('[data-c="workIn"]')&&e.key==='Enter'&&!e.isComposing){e.preventDefault();keep();const t=e.target.value.trim();if(t&&!c.works.includes(t))c.works.push(t);redraw()}
   if(e.target.matches('[data-c="roleIn"]')&&e.key==='Enter'&&!e.isComposing){e.preventDefault();keep();redraw()}});
  wrap.addEventListener('change',async e=>{if(e.target.matches('[data-c="cover"]')){const f=e.target.files?.[0];if(!f)return;keep();try{c.cover=await resize(f,480);redraw()}catch(err){toast(err.message)}}});
  wrap.addEventListener('click',async e=>{const b=e.target.closest('[data-ck]');if(!b)return;const k=b.dataset.ck,v=b.dataset.v;if(k==='close')return close();keep();
   if(k==='gender'){c.gender=c.gender===v?'':v;redraw();return}
   if(k==='role'){c.role=c.role===v?'':v;redraw();return}
   if(k==='work'){c.works=c.works.includes(v)?c.works.filter(x=>x!==v):[...c.works,v];redraw();return}
   if(k==='uncover'){c.cover='';redraw();return}
   if(k==='del'){if(!confirm(`'${c.name}' 캐릭터를 삭제할까요?`))return;c.deletedAt=new Date().toISOString();await R().put(c);close();toast('캐릭터를 삭제했습니다.');window.archiveShow?.('story','characters');return}
   if(k==='save'){const wi=q('workIn');if(wi&&wi.value.trim()&&!c.works.includes(wi.value.trim()))c.works.push(wi.value.trim());c.name=c.name.trim();if(!c.name){q('name').focus();toast('이름을 적어 주세요.');return}
    await save(c);close();toast(isNew?`'${c.name}' 캐릭터를 만들었습니다.`:'저장했습니다.');if(isNew)openPage(c.id);else refresh()}});
 }
 /* ── 단어 카드 고르기 ── */
 async function pickWords(cid,sid){await load();const c=cache.chars.find(x=>x.id===cid),s=(c?.secs||[]).find(x=>x.id===sid);if(!s)return;
  let q='',catF='';const chosen=new Set(s.words||[]);
  const wrap=document.createElement('div');wrap.className='memo-sheet plan-sheet';wrap.setAttribute('role','dialog');wrap.setAttribute('aria-modal','true');document.body.append(wrap);document.body.classList.add('memo-open');
  const close=()=>{wrap.remove();document.body.classList.remove('memo-open')};
  const menus=cache.cats.filter(x=>!x.parentId);
  const inMenu=(w,m)=>(w.cats||[]).some(id=>id===m||cache.cats.find(x=>x.id===id)?.parentId===m);
  const res=()=>{const t=q.trim().toLowerCase();const l=cache.words.filter(w=>(!catF||inMenu(w,catF))&&(!t||[w.term,w.meaning,(w.syn||[]).join(' ')].join(' ').toLowerCase().includes(t))).sort((a,b)=>String(a.term).localeCompare(String(b.term),'ko')).slice(0,80);
   return (l.map(w=>`<button type="button" class="cpick ${chosen.has(w.id)?'on':''}" data-p="w" data-v="${esc(w.id)}"><b>${esc(w.term)}${sup(w.sense)}</b><span>${esc(w.meaning||'')}</span><em>${(w.cats||[]).map(id=>cache.cats.find(x=>x.id===id)?.name).filter(Boolean).slice(0,2).join(' · ')}</em></button>`).join('')||'<p class="pday-none">찾는 단어가 없습니다.</p>')+(t&&!cache.words.some(w=>w.term===q.trim())?`<button type="button" class="cpick-new" data-p="new">＋ '${esc(q.trim())}' 새 단어로 등록하고 넣기</button>`:'')};
  const draw=()=>{wrap.innerHTML=`<div class="memo-panel plan-panel"><div class="memo-top"><button type="button" class="memo-x" data-p="close" aria-label="닫기">✕</button><span class="memo-kind">단어 카드 · ${esc(s.title)}</span><span class="memo-state"></span></div>
   <input class="wline" data-p-q placeholder="단어 · 뜻 검색 (분류에 상관없이)" value="${esc(q)}" autocomplete="off">
   <div class="plan-chips wfilter"><button type="button" data-p="cat" data-v="" class="${!catF?'on':''}">모든 분류</button>${menus.map(m=>`<button type="button" data-p="cat" data-v="${esc(m.id)}" class="${catF===m.id?'on':''}">${esc(m.icon||'')} ${esc(m.name)}</button>`).join('')}</div>
   <div class="cpicks">${res()}</div><div class="plan-actions"><button type="button" class="btn primary" data-p="done">넣기 (${chosen.size})</button></div></div>`;
   const i=wrap.querySelector('[data-p-q]');i.addEventListener('input',()=>{q=i.value;wrap.querySelector('.cpicks').innerHTML=res()})};
  draw();setTimeout(()=>wrap.querySelector('[data-p-q]')?.focus(),40);
  wrap.addEventListener('keydown',e=>{if(e.key==='Escape')close()});
  wrap.addEventListener('click',async e=>{const b=e.target.closest('[data-p]');if(!b)return;const k=b.dataset.p;
   if(k==='close')return close();
   if(k==='cat'){catF=b.dataset.v;draw();return}
   if(k==='w'){const v=b.dataset.v;chosen.has(v)?chosen.delete(v):chosen.add(v);b.classList.toggle('on');wrap.querySelector('[data-p="done"]').textContent=`넣기 (${chosen.size})`;return}
   if(k==='new'){const t=q.trim();const w={id:uid(),type:'word',term:t,title:t,meaning:'',cats:[],example:'',srcType:'own',syn:[],ant:[],rel:[],genre:[],mood:[],feel:[],dir:[],style:[],situ:[],assoc:[],importance:2,status:'todo',memo:`캐릭터 '${c.name}'에서 등록`};await R().put(w);cache.words.push(w);chosen.add(w.id);q='';draw();toast(`'${t}'을(를) Words에 등록했습니다.`);return}
   if(k==='done'){const x=(await load()).chars.find(y=>y.id===cid),ss=x.secs.find(y=>y.id===sid);const keepOrder=(ss.words||[]).filter(id=>chosen.has(id));ss.words=[...keepOrder,...[...chosen].filter(id=>!keepOrder.includes(id))];await save(x);close();refresh()}});
 }
 /* ── 클릭 ── */
 function openPage(id){const st=window.archiveArea;if(!st)return;st.item=id;window.archiveShow?.('char')}
 async function mutate(id,fn,msg){await load();const c=cache.chars.find(x=>x.id===id);if(!c)return;const r=await fn(c);if(r===false)return;await save(c);if(msg)toast(msg);refresh()}
 const curId=()=>window.archiveArea?.item;
 document.addEventListener('click',e=>{const t=e.target;let b;const stop=()=>{e.preventDefault();e.stopImmediatePropagation()};
  if((b=t.closest('[data-char-open]'))){stop();openPage(b.dataset.charOpen);return}
  if((b=t.closest('[data-char-new]'))){stop();charSheet(null);return}
  if((b=t.closest('[data-char-edit]'))){stop();load().then(()=>{const c=cache.chars.find(x=>x.id===b.dataset.charEdit);if(c)charSheet(c)});return}
  if((b=t.closest('[data-cwork]'))){stop();ui.work=b.dataset.cwork;refresh();return}
  if((b=t.closest('[data-cwork-go]'))){stop();ui.work=b.dataset.cworkGo;window.archiveShow?.('story','characters');return}
  if((b=t.closest('[data-csec-pick]'))){stop();pickWords(curId(),b.dataset.csecPick);return}
  if((b=t.closest('[data-csec-unword]'))){stop();const sid=b.dataset.csecUnword,v=b.dataset.v;mutate(curId(),c=>{const s=c.secs.find(x=>x.id===sid);s.words=s.words.filter(x=>x!==v)});return}
  if((b=t.closest('[data-csec-add]'))){stop();const n=prompt('새 칸 이름','');if(!n||!n.trim())return;mutate(b.dataset.csecAdd,c=>{c.secs=[...(c.secs||[]),{id:uid(),title:n.trim(),words:[]}]},'칸을 추가했습니다.');return}
  if((b=t.closest('[data-csec-rename]'))){stop();const sid=b.dataset.csecRename;load().then(()=>{const c=cache.chars.find(x=>x.id===curId()),s=c?.secs.find(x=>x.id===sid);if(!s)return;const n=prompt('칸 이름',s.title);if(!n||!n.trim())return;mutate(c.id,cc=>{cc.secs.find(x=>x.id===sid).title=n.trim()})});return}
  if((b=t.closest('[data-csec-del]'))){stop();const sid=b.dataset.csecDel;if(!confirm('이 칸을 삭제할까요? 단어는 Words에 그대로 남습니다.'))return;mutate(curId(),c=>{c.secs=c.secs.filter(x=>x.id!==sid)},'칸을 삭제했습니다.');return}
  if((b=t.closest('[data-ctl-add]'))){stop();const w=document.getElementById('ctlWhen'),x=document.getElementById('ctlText');const text=x.value.trim();if(!text){x.focus();return}
   mutate(b.dataset.ctlAdd,c=>{c.timeline=[...(c.timeline||[]),{id:uid(),when:w.value.trim(),text}]},'연표에 추가했습니다.');return}
  if((b=t.closest('[data-ctl-del]'))){stop();const id=b.dataset.ctlDel;mutate(curId(),c=>{c.timeline=c.timeline.filter(x=>x.id!==id)});return}
  if((b=t.closest('[data-cnote-add]'))){stop();const x=document.getElementById('cnoteIn');const text=x.value.trim();if(!text){x.focus();return}
   mutate(b.dataset.cnoteAdd,c=>{c.notes=[...(c.notes||[]),{id:uid(),text,at:new Date().toISOString()}]},'기타 참고에 적었습니다.');return}
  if((b=t.closest('[data-cnote-edit]'))){stop();const id=b.dataset.cnoteEdit;load().then(()=>{const c=cache.chars.find(x=>x.id===curId()),n=c?.notes.find(x=>x.id===id);if(!n)return;const v=prompt('기타 참고 고치기',n.text);if(v==null||!v.trim())return;mutate(c.id,cc=>{cc.notes.find(x=>x.id===id).text=v.trim()})});return}
  if((b=t.closest('[data-cnote-del]'))){stop();const id=b.dataset.cnoteDel;if(!confirm('이 메모를 지울까요?'))return;mutate(curId(),c=>{c.notes=c.notes.filter(x=>x.id!==id)});return}
  if((b=t.closest('[data-cphoto-del]'))){stop();const i=Number(b.dataset.cphotoDel);if(!confirm('이 사진을 지울까요?'))return;mutate(curId(),c=>{c.photos.splice(i,1)});return}
  if((b=t.closest('[data-cphoto-cover]'))){stop();const i=Number(b.dataset.cphotoCover);mutate(curId(),async c=>{c.cover=await shrink(c.photos[i])},'대표 이미지로 정했습니다.');return}
  if((b=t.closest('[data-cphoto-view]'))){stop();const src=b.getAttribute('src');const o=document.createElement('div');o.className='cphoto-view';o.innerHTML=`<img src="${esc(src)}" alt="사진 크게 보기"><button type="button" aria-label="닫기">✕</button>`;o.addEventListener('click',()=>o.remove());document.body.append(o);return}
  if((b=t.closest('[data-cmemo-add]'))){stop();const id=b.dataset.cmemoAdd;mutate(curId(),c=>{c.memos=[...(c.memos||[]),id]},'메모를 연결했습니다.');return}
  if((b=t.closest('[data-cmemo-del]'))){stop();const id=b.dataset.cmemoDel;mutate(curId(),c=>{c.memos=c.memos.filter(x=>x!==id)});return}
  if((b=t.closest('[data-clink-add]'))){stop();const u=document.getElementById('clinkUrl'),l=document.getElementById('clinkLabel');let url=u.value.trim();if(!url){u.focus();return}if(!/^https?:\/\//i.test(url))url='https://'+url;
   try{new URL(url)}catch{toast('주소 형식을 확인해 주세요.');return}mutate(b.dataset.clinkAdd,c=>{c.links=[...(c.links||[]),{url,label:l.value.trim()}]},'링크를 추가했습니다.');return}
  if((b=t.closest('[data-clink-del]'))){stop();const i=Number(b.dataset.clinkDel);mutate(curId(),c=>{c.links.splice(i,1)});return}
 },true);
 window.archiveViews=Object.assign(window.archiveViews||{},{characters:viewCharacters});
 window.archiveChars={load,charSheet,viewCharPage,byWord:id=>byWord(id),chars:()=>cache.chars};
 load().catch(()=>{});
})();
''',
 'chars.css': r'''/* chars-20261218: Story · Characters */
.cav{flex:0 0 auto;width:56px;height:56px;border-radius:18px;object-fit:cover;display:inline-flex;align-items:center;justify-content:center;color:#fff;font-size:22px;font-weight:700;box-shadow:0 4px 12px rgba(22,36,74,.12)}
.cav.mid{width:72px;height:72px;border-radius:22px;font-size:28px}
.cav.big{width:104px;height:104px;border-radius:28px;font-size:40px}
@media (max-width:699px){.cav.big{width:84px;height:84px;font-size:32px;border-radius:24px}}
.cgrid{display:grid;grid-template-columns:repeat(auto-fill,minmax(280px,1fr));gap:12px;margin-bottom:12px}
@media (max-width:699px){.cgrid{grid-template-columns:1fr;gap:10px}}
.ccard{display:flex;gap:14px;align-items:flex-start;text-align:left;font:inherit;cursor:pointer;padding:14px!important;color:#16244A}
.ccard-b{flex:1;min-width:0;display:flex;flex-direction:column;gap:3px}
.ccard-t{display:flex;align-items:center;gap:6px;flex-wrap:wrap}
.ccard-t b{font-size:17px}
.ccard-t em{font-style:normal;font-size:11.5px;font-weight:700;color:#1E50E6;background:#E3ECFF;border-radius:999px;padding:2px 8px}
.ccard-m{font-size:12.5px;color:#5B6B90}
.ccard-i{font-size:13.5px;color:#16244A;line-height:1.45}
.ccard-l{font-size:13px;color:#5B6B90;font-style:italic;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
/* 페이지 머리 */
.chead{display:flex;gap:16px;align-items:flex-start;padding:16px!important;margin-bottom:14px}
.chead-b{flex:1;min-width:0;display:flex;flex-direction:column;gap:6px}
.chead-t{display:flex;align-items:center;gap:8px;flex-wrap:wrap}
.chead-t h2{margin:0;font-size:26px;color:#16244A}
.chead-m{margin:0;font-size:13.5px;color:#5B6B90}
.chead-i{margin:0;font-size:15px;color:#16244A;line-height:1.5}
.chead-l{margin:0;font-size:14.5px;color:#3E5DA6;font-style:italic}
.chead .wtags .memo-tag{border:0;cursor:pointer;font:inherit;font-size:13px;min-height:30px;background:#FFE9E0;color:#D2470F}
.chead>.btn{min-height:44px}
@media (max-width:699px){.chead{flex-wrap:wrap;position:relative}.chead>.btn{position:absolute;top:14px;right:14px}.chead-b{flex-basis:100%}}
/* 항목 칸 */
.csecs{display:grid;grid-template-columns:repeat(auto-fill,minmax(300px,1fr));gap:12px}
@media (max-width:699px){.csecs{grid-template-columns:1fr}}
.csec{padding:12px 14px!important;display:flex;flex-direction:column;gap:10px}
.csec-h{display:flex;align-items:center;gap:6px}
.csec-h b{font-size:15px;color:#16244A}
.csec-n{font-size:11.5px;color:#5B6B90;background:rgba(230,236,248,.9);border-radius:999px;padding:1px 8px}
.csec-e{margin-left:auto;border:0;background:transparent;font-size:14px;color:#8A97B8;cursor:pointer;min-width:36px;min-height:36px;border-radius:10px}
.csec-e+.csec-e{margin-left:0}
.csec-e:hover{background:#fff}
.cwcs{display:flex;flex-wrap:wrap;gap:8px}
.cwc{display:inline-flex;align-items:stretch;border-radius:14px;background:#fff;border:1px solid #D9E3F4;overflow:hidden;max-width:100%}
.cwc-b{display:flex;flex-direction:column;align-items:flex-start;gap:1px;border:0;background:transparent;font:inherit;text-align:left;cursor:pointer;padding:7px 4px 7px 12px;min-width:0}
.cwc-b b{font-size:14px;color:#16244A}
.cwc-b span{font-size:11.5px;color:#5B6B90;max-width:200px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.cwc-x{border:0;background:transparent;color:#8A97B8;font-size:16px;cursor:pointer;min-width:34px;min-height:34px}
.cwc-x:hover{color:#E2553A}
.cwc-add{border:1px dashed #BFD2FB;border-radius:14px;background:rgba(255,255,255,.5);color:#1E50E6;font:inherit;font-size:13px;min-height:44px;padding:0 14px;cursor:pointer}
/* 욕망·결핍·비밀 */
.cfields{padding:6px 16px!important}
.cfield{display:grid;grid-template-columns:120px 1fr;gap:10px;padding:10px 0;border-bottom:1px solid rgba(30,80,230,.07)}
.cfield:last-child{border-bottom:0}
.cfield span{font-size:13px;font-weight:600;color:#5B6B90}
.cfield p{margin:0;font-size:14.5px;line-height:1.6;color:#16244A}
.cfield p i{color:#B8C3DC;font-style:normal}
@media (max-width:699px){.cfield{grid-template-columns:1fr;gap:4px}}
/* 연표 */
.ctl{padding:10px 14px!important;display:flex;flex-direction:column;gap:2px}
.ctl-r{display:grid;grid-template-columns:110px 1fr auto;gap:10px;align-items:start;padding:8px 0;border-bottom:1px solid rgba(30,80,230,.07);position:relative}
.ctl-w{font-size:13px;font-weight:700;color:#1E50E6;padding-top:2px}
.ctl-r p{margin:0;font-size:14.5px;line-height:1.55;color:#16244A}
@media (max-width:699px){.ctl-r{grid-template-columns:76px 1fr auto}}
.ctl-add{display:grid;grid-template-columns:160px 1fr auto;gap:8px;margin-top:10px}
.ctl-add .btn{min-height:44px;white-space:nowrap}
@media (max-width:699px){.ctl-add{grid-template-columns:1fr auto}.ctl-add>input:first-child{grid-column:1/-1}}
/* 기타 참고 */
.cnotes{padding:12px 14px!important;display:flex;flex-direction:column;gap:8px}
.cnote-add{display:flex;gap:8px;align-items:flex-end}
.cnote-add .btn{min-height:44px;white-space:nowrap;flex:0 0 auto}
.cnote{position:relative;padding:10px 12px;border-radius:12px;background:#FFFBEA;border:1px solid #F5E7B0}
.cnote p{margin:0 64px 4px 0;font-size:14.5px;line-height:1.55;color:#16244A;white-space:normal}
.cnote>span{font-size:11.5px;color:#9A8A50}
.cnote-a{position:absolute;top:4px;right:4px;display:flex}
.cnote-a button{border:0;background:transparent;cursor:pointer;min-width:32px;min-height:32px;border-radius:8px;color:#9A8A50}
.cnote-a button:hover{background:#fff}
/* 사진 · 연결 */
.cfile{cursor:pointer;min-height:40px;display:inline-flex;align-items:center}
.cphotos{display:grid;grid-template-columns:repeat(auto-fill,minmax(140px,1fr));gap:10px}
@media (max-width:699px){.cphotos{grid-template-columns:repeat(3,1fr);gap:6px}}
.cphotos figure{margin:0;border-radius:14px;overflow:hidden;background:#fff;border:1px solid #D9E3F4}
.cphotos img{display:block;width:100%;aspect-ratio:1;object-fit:cover;cursor:zoom-in}
.cphotos figcaption{display:flex;justify-content:space-between}
.cphotos figcaption button{border:0;background:transparent;font:inherit;font-size:12px;color:#1E50E6;cursor:pointer;min-height:34px;padding:0 8px}
.cphoto-view{position:fixed;inset:0;z-index:90;background:rgba(15,22,44,.86);display:flex;align-items:center;justify-content:center;padding:20px}
.cphoto-view img{max-width:100%;max-height:100%;border-radius:12px}
.cphoto-view button{position:absolute;top:calc(14px + env(safe-area-inset-top));right:14px;width:44px;height:44px;border-radius:50%;border:0;background:#fff;font-size:18px;cursor:pointer}
.clinks{padding:10px 12px!important;display:flex;flex-direction:column;gap:6px}
.clink{display:flex;align-items:center;gap:4px}
.clink .area-row{flex:1;min-width:0;text-decoration:none}
.clink .area-row-m{word-break:break-all}
/* 편집 창 · 단어 고르기 */
.csheet-top{display:flex;align-items:center;gap:14px}
.csheet-top>div{display:flex;gap:8px;flex-wrap:wrap}
.cpicks{display:flex;flex-direction:column;gap:6px;overflow-y:auto;max-height:52vh}
@media (max-width:699px){.cpicks{max-height:none;flex:1}}
.cpick{display:grid;grid-template-columns:auto 1fr;grid-template-rows:auto auto;column-gap:10px;text-align:left;font:inherit;border:1px solid #D9E3F4;border-radius:12px;background:#fff;padding:8px 12px;cursor:pointer;min-height:48px}
.cpick b{font-size:15px;color:#16244A;grid-row:1/3;align-self:center}
.cpick span{font-size:12.5px;color:#5B6B90;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.cpick em{font-style:normal;font-size:11px;color:#8A97B8}
.cpick.on{border-color:#1E50E6;background:#EEF3FF;box-shadow:inset 0 0 0 1px #1E50E6}
.cpick.on b::before{content:'✓ ';color:#1E50E6}
.cpick-new{border:1px dashed #BFD2FB;border-radius:12px;background:rgba(255,255,255,.6);color:#1E50E6;font:inherit;font-size:14px;min-height:46px;cursor:pointer}
.memo-tools #charQ{flex:1 1 0;min-width:0;width:auto}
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
  relations:'<circle cx="6" cy="7" r="2.5"/><circle cx="18" cy="7" r="2.5"/><circle cx="12" cy="18" r="2.5"/><path d="M8.3 8.2l2.6 7.6M15.7 8.2l-2.6 7.6M8.5 7h7"/>'};
 const icon=(n,s=22)=>`<svg width="${s}" height="${s}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">${IC[n]||''}</svg>`;
 const AREAS={
  scrap:{name:'Scrap',ko:'스크랩',sub:Object.entries(platforms).map(([k,v])=>[k,k==='naverblog'?'블로그':k==='twitter'?'X':v.name])},
  records:{name:'Memories',ko:'메모 · 일기 · 브레인스토밍',sub:[['memo','Memo'],['diary','Diary'],['idea','Brainstorm']],stage:{memo:'B',diary:'C',idea:'B'}},
  work:{name:'Work',ko:'일정 · 프로젝트 · 목표',sub:[['schedule','Schedule'],['project','Project'],['goal','Goal']],stage:{schedule:'C',project:'D',goal:'D'}},
  story:{name:'Story',ko:'단어 · 캐릭터 · 관계도',sub:[['words','Words'],['characters','Characters'],['relations','Relations']],stage:{words:'Story 1',characters:'Story 2',relations:'Story 3'}}};
 const DESC={memo:['아직 메모가 없습니다','빠르게 적고, 고정하고, 색으로 구분하는 메모장입니다.'],
  diary:['아직 일기가 없습니다','날짜별 한 편, 사진과 오늘의 기분을 함께 남기는 일기장입니다.'],
  idea:['아직 아이디어가 없습니다','떠오른 생각을 카드로 적고 묶음별로 정리하는 보드입니다.'],
  schedule:['예정된 할 일이 없습니다','마감일과 중요도로 할 일을 관리하고 달력에서 한눈에 봅니다.'],
  project:['진행 중인 프로젝트가 없습니다','상태·기간과 관련 메모·스크랩을 한 페이지에 모읍니다.'],
  goal:['설정한 목표가 없습니다','목표 → 세부 결과 → 할 일로 나누고 진행률을 확인합니다.'],
  words:['아직 단어가 없습니다','분류별로 단어·뜻·예문을 모으는 집필용 단어 저장소입니다.'],
  characters:['캐릭터 설정 카드','단어 저장소의 분류에서 카드를 가져와 이름·설정·첨부를 정리합니다.'],
  relations:['인물 관계도 배치판','인물을 배치하고 연결선에 관계·사건을 적고, 기록에서 감정선을 추적합니다.']};
 const st={area:'home',sub:{records:'memo',work:'schedule',story:'words'},q:'',day:'',item:''};
 const PAGE={proj:['work','project'],goalv:['work','goal'],wcat:['story','words'],word:['story','words'],char:['story','characters']};let searchSeq=0;
 window.archiveArea=st;
 /* ── 주소(#/@home, #/@records/memo, #/@work/schedule, #/@scrap) ── */
 const hashOf=()=>st.area==='day'?'#/@day/'+st.day:PAGE[st.area]?'#/@'+st.area+'/'+encodeURIComponent(st.item):st.area==='scrap'?(route.platform?'#/'+encodeURIComponent(route.platform)+(route.folder?'/'+encodeURIComponent(route.folder):''):'#/@scrap'):st.area==='home'?'#/':'#/@'+st.area+'/'+st.sub[st.area];
 const setHash=()=>{try{history.replaceState({navkit:1,p:route.platform,f:route.folder,navDepth:0,area:st.area},'',hashOf())}catch{}};
 (()=>{const h=location.hash||'';const dm=/^#\/@day\/(\d{4}-\d{2}-\d{2})/.exec(h);if(dm){st.area='day';st.day=dm[1];return}const pm=/^#\/@(proj|goalv|wcat|word|char)\/([^/?#]+)/.exec(h);if(pm){st.area=pm[1];st.item=decodeURIComponent(pm[2]);return}const m=/^#\/@(records|work|scrap|story)(?:\/([a-z]+))?/.exec(h);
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
    paint([]);(window.archiveRecords?.all()||Promise.resolve([])).then(all=>paint(all.filter(r=>r.type!=='wcat'&&[r.title,r.text,(r.tags||[]).join(' '),r.topic||''].join(' ').toLocaleLowerCase().includes(q)))).catch(()=>{});return}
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
    <button type="button" class="panel area-card" data-area="story">${icon('story',26)}<div><strong>Story</strong><div class="muted">단어 · 캐릭터 · 관계도<span id="areaStoryCount"></span></div></div><span class="muted">열기 →</span></button>
   </div>
   <div id="areaRecent"></div>
   <div class="section-head"><div><h2>최근 스크랩</h2><h3>마지막으로 저장한 스크랩입니다.</h3></div></div>
   <div class="area-list panel">${recent(4).map(postRow).join('')||'<p class="area-empty-t">아직 스크랩이 없습니다.</p>'}</div>`;
   if(window.archivePlan){const tb=$('areaToday');if(tb)window.archivePlan.viewToday(tb).catch(()=>{})}
   if(window.archiveMemo){window.archiveMemo.recent(4).then(rs=>{const box=$('areaRecent');if(box&&rs.length)box.innerHTML=`<div class="section-head"><div><h2>최근 기록</h2><h3>Memo · Brainstorm에서 마지막으로 고친 기록입니다.</h3></div></div><div class="area-list panel">${rs.map(recRow).join('')}</div>`;
    window.archiveRecords.all().then(all=>{const n=all.filter(r=>['memo','idea','diary'].includes(r.type)).length,c=$('areaRecCount');if(c&&n)c.textContent=` · 기록 ${n}개`;
     const np=all.filter(r=>r.type==='project'&&r.status!=='done').length,ng=all.filter(r=>r.type==='goal').length,w=$('areaWorkCount');if(w&&(np||ng))w.textContent=` · 진행 프로젝트 ${np} · 목표 ${ng}`;
     const nw=all.filter(r=>r.type==='word').length,nc=all.filter(r=>r.type==='character').length,sw=$('areaStoryCount');if(sw&&(nw||nc))sw.textContent=[nw?` · 단어 ${nw}개`:'',nc?` · 캐릭터 ${nc}명`:''].join('')})}).catch(()=>{})}};
  draw();const inp=$('areaSearch');inp.addEventListener('input',()=>{st.q=inp.value;draw()})}
 const RT={memo:'Memo',idea:'Brainstorm',diary:'Diary',task:'할 일',project:'Project',goal:'Goal',word:'Word',character:'Character'};
 const recRow=r=>{const at=r.type==='character'?`data-char-open="${esc(r.id)}"`:r.type==='word'?`data-word-open="${esc(r.id)}"`:r.type==='task'?`data-task-open="${esc(r.id)}"`:r.type==='project'?`data-proj-open="${esc(r.id)}"`:r.type==='goal'?`data-goal-open="${esc(r.id)}"`:`data-memo-open="${esc(r.id)}"`;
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
  const PF={proj:()=>window.archiveWork?.viewProjectPage,goalv:()=>window.archiveWork?.viewGoalPage,wcat:()=>window.archiveStory?.viewCatPage,word:()=>window.archiveStory?.viewWordPage,char:()=>window.archiveChars?.viewCharPage}[st.area]?.();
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
  const S=window.archiveStory;if(S&&((st.area==='story'&&sub==='words')||st.area==='word')){S.wordSheet(null);return}if(S&&st.area==='wcat'){S.load().then(c=>{const k=c.cats.find(x=>x.id===st.item);S.wordSheet(null,{cat:k&&k.parentId?k.id:''})});return}const today=window.archivePlan?.ds?.();
  if(st.area==='work'&&sub==='schedule'&&window.archivePlan){window.archivePlan.taskSheet(null,today);return}
  if(st.area==='records'&&sub==='diary'&&window.archiveMemo){window.archiveMemo.open(null,'diary',{date:today});return}
  if(st.area==='day'&&window.archiveMemo){window.archiveMemo.open(null,'diary',{date:st.day});return}
  const W=window.archiveWork;if(W){if(st.area==='work'&&sub==='project'){W.projectSheet(null);return}if(st.area==='work'&&sub==='goal'){W.goalSheet(null);return}
   if(st.area==='proj'&&window.archivePlan){window.archivePlan.taskSheet(null,'',{projectId:st.item});return}if(st.area==='goalv'){W.projectSheet(null,{goalId:st.item,stay:true});return}}
  if(window.archiveMemo){window.archiveMemo.open(null,sub==='idea'?'idea':'memo')}});
 const syncFab=()=>{fab.hidden=!(window.archiveMemo&&(st.area==='home'||st.area==='day'||(st.area==='records'&&(['memo','idea'].includes(st.sub.records)||(st.sub.records==='diary'&&window.archivePlan)))||(st.area==='work'&&st.sub.work==='schedule'&&window.archivePlan)||(window.archiveWork&&(st.area==='proj'||st.area==='goalv'||(st.area==='work'&&['project','goal'].includes(st.sub.work))))||(window.archiveStory&&(st.area==='wcat'||st.area==='word'||(st.area==='story'&&st.sub.story==='words')))||(window.archiveChars&&st.area==='story'&&st.sub.story==='characters')))};
 window.archiveRefresh=()=>{if(st.area!=='scrap')render()};
 const start=()=>{document.body.append(tab,side,fab);syncNav();
  new MutationObserver(()=>{if(st.area==='scrap')decorateScrap();syncNav()}).observe($('view'),{childList:true});
  addEventListener('resize',syncNav);if(st.area!=='scrap')render()};
 if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',start);else start();
})();
''',
 'story.js': r'''/* story-20261218: Story 영역 1단계 — Words(단어 저장소)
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
''',
}
for name, body in FILES.items():
    p = pathlib.Path(name)
    if not p.exists() or p.read_text(encoding='utf-8') != body:
        p.write_text(body, encoding='utf-8'); changed.append(name)

s0 = s
OLD = '<script src="./story.js?v=story-20261218"></script><script src="./areas.js?v=story-20261218"></script>'
NEW = (f'<script src="./story.js?v={MARK}"></script>'
       f'<link rel="stylesheet" href="./chars.css?v={MARK}"><script src="./chars.js?v={MARK}"></script>'
       f'<script src="./areas.js?v={MARK}"></script>')
if NEW not in s:
    assert s.count(OLD) == 1, 'index.html에서 story.js · areas.js 연결 위치를 찾지 못했습니다. 중단합니다.'
    s = s.replace(OLD, NEW)
if s != s0:
    shutil.copy(idx, f'index.html.before-chars-{stamp}.bak')
    idx.write_text(s, encoding='utf-8'); changed.append('index.html')

assert hashlib.md5(guest.read_bytes()).hexdigest() == g_md5, '게스트 화면 파일이 바뀌었습니다. 중단합니다.'
print('변경된 파일:', ', '.join(changed) if changed else '없음 (이미 적용됨)')
print('게스트 화면(guest-app.html): 변경 없음')
