/* chars-20261218: Story 영역 2단계 — Characters(캐릭터 설정 카드)
   - 기본 정보: 이름(필수) · 별칭 · 나이 · 성별 · 역할 · 한 줄 소개 · 대표 대사 · 욕망 · 결핍 · 비밀
   - 항목 칸: 칸마다 Words 단어 카드를 분류에 상관없이 추가(칸 이름·추가·삭제 자유)
   - 배경 이야기(연표) · 기타 참고(메모장처럼 바로 적는 아이디어)
   - 첨부: 사진(대표 이미지 + 여러 장) · 메모 연결 · 링크
   - 작품 구분 없이 두고, 작품명 키워드를 붙이면 그 이름으로 묶음이 생김
   - link-20261220: 편집 창에 '참고 인물'(People) 고르기 · 칸 메모 적기/고치기(📝) · People에서 넘긴 초안으로 새 캐릭터 만들기 */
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
  const inp=v.querySelector('#charQ');inp.addEventListener('keydown',e=>{if(e.key==='Enter'&&!e.isComposing&&e.keyCode!==229){ui.q=inp.value;refresh()}});inp.addEventListener('search',()=>{ui.q=inp.value;refresh()})}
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
    <div class="csecs">${secs.map(s=>`<div class="panel csec"><div class="csec-h"><b>${esc(s.title)}</b><span class="csec-n">${(s.words||[]).length}</span><button type="button" class="csec-e" data-csec-memo="${esc(s.id)}" aria-label="칸 메모 적기">📝</button><button type="button" class="csec-e" data-csec-rename="${esc(s.id)}" aria-label="칸 이름 바꾸기">✎</button><button type="button" class="csec-e" data-csec-del="${esc(s.id)}" aria-label="칸 삭제">🗑</button></div>
     <div class="cwcs">${(s.words||[]).map(id=>wcard(word(id),s.id)).join('')}<button type="button" class="cwc-add" data-csec-pick="${esc(s.id)}">＋ 단어 카드</button></div><div class="csec-mslot" data-csec-mslot="${esc(s.id)}">${s.memo?`<p class="csec-memo">${esc(s.memo).replace(/\n/g,'<br>')}</p>`:''}</div></div>`).join('')||'<p class="pday-none">칸을 추가해 단어 카드를 모아 보세요.</p>'}</div></section>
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
 async function charSheet(c,pre){await load();const isNew=!c;const P=window.archivePeople;try{await P?.load?.()}catch{}
  c=c?JSON.parse(JSON.stringify(c)):{id:uid(),type:'character',name:'',alias:'',age:'',gender:'',role:'',intro:'',line:'',desire:'',lack:'',secret:'',works:ui.work&&ui.work!=='__none'?[ui.work]:[],secs:DEFAULT_SECS.map(t=>({id:uid(),title:t,words:[]})),timeline:[],notes:[],photos:[],memos:[],links:[]};
  if(isNew&&pre){Object.entries(pre.secMemos||{}).forEach(([t,m])=>{if(!m)return;let sec=c.secs.find(x=>x.title===t);if(!sec){sec={id:uid(),title:t,words:[]};c.secs.push(sec)}sec.memo=m});
   c.notes=(pre.notes||[]).map(n=>({id:uid(),text:n,at:new Date().toISOString()}));c.links=pre.links||[];if(pre.intro)c.intro=pre.intro}
  const people=(P?.people?.()||[]).slice().sort((a,b)=>String(a.name).localeCompare(String(b.name),'ko'));
  let prefs=new Set([...(P?.refsOf?.(c.id)||[]),...((pre&&pre.prefs)||[])]);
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
    <div class="plan-field"><label>참고 인물 <small>(People의 실존 인물)</small></label>${people.length?`<div class="plan-chips">${people.map(p=>`<button type="button" data-ck="pref" data-v="${esc(p.id)}" class="${prefs.has(p.id)?'on':''}">👤 ${esc(p.name)}</button>`).join('')}</div>`:'<p class="pday-none">People에서 실존 인물을 등록하면 여기서 연결할 수 있습니다.</p>'}</div>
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
   if(k==='pref'){prefs.has(v)?prefs.delete(v):prefs.add(v);redraw();return}
   if(k==='del'){if(!confirm(`'${c.name}' 캐릭터를 삭제할까요?`))return;c.deletedAt=new Date().toISOString();await R().put(c);close();toast('캐릭터를 삭제했습니다.');window.archiveShow?.('story','characters');return}
   if(k==='save'){const wi=q('workIn');if(wi&&wi.value.trim()&&!c.works.includes(wi.value.trim()))c.works.push(wi.value.trim());c.name=c.name.trim();if(!c.name){q('name').focus();toast('이름을 적어 주세요.');return}
    await save(c);try{await P?.setCharRefs?.(c.id,[...prefs])}catch{}close();toast(isNew?`'${c.name}' 캐릭터를 만들었습니다.`:'저장했습니다.');if(isNew)openPage(c.id);else refresh()}});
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
  if((b=t.closest('[data-csec-memo]'))){stop();const sid=b.dataset.csecMemo;const slot=document.querySelector(`[data-csec-mslot="${CSS.escape(sid)}"]`);if(!slot)return;if(slot.querySelector('textarea')){slot.innerHTML='';refresh();return}
   load().then(()=>{const c=cache.chars.find(x=>x.id===curId()),sec=c?.secs.find(x=>x.id===sid);if(!sec)return;slot.innerHTML=`<div class="csec-medit"><textarea class="wta" rows="3" placeholder="이 칸에 대한 메모 (예: 성격 · 말투 설명)">${esc(sec.memo||'')}</textarea><div class="wpaste-a"><button type="button" class="btn primary" data-csec-msave="${esc(sid)}">저장</button></div></div>`;slot.querySelector('textarea').focus()});return}
  if((b=t.closest('[data-csec-msave]'))){stop();const sid=b.dataset.csecMsave;const v=b.closest('.csec-medit')?.querySelector('textarea')?.value||'';mutate(curId(),c=>{const sec=c.secs.find(x=>x.id===sid);if(sec)sec.memo=v.trim()},'칸 메모를 저장했습니다.');return}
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
