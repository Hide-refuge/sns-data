/* memo-20261218: Memories › Memo · Brainstorm (B단계)
   - 간단 서식 편집기(굵게·목록·체크리스트·사진·폰트)
   - 작성한 글을 선택해 '카드 블록'으로 만들기 (이동·색·아이콘·폰트·브레인스토밍으로 보내기·해제·삭제)
   - #단어 → 키워드 자동 인식, 키워드 추천
   - Brainstorm: 주제별 카드 묶음 */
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
   <span class="memo-card-t">${r.pinned?'<i class="memo-pin" aria-label="고정">📌</i>':''}${r.icon?`<i>${esc(r.icon)}</i>`:''}${esc(r.title||'제목 없음')}</span>
   ${r.text?`<span class="memo-card-s">${snippet(r)}</span>`:''}
   <span class="memo-card-m">${(r.tags||[]).slice(0,4).map(t=>`<em>#${esc(t)}</em>`).join('')}<b>${r.type==='idea'&&r.sourceId?'메모에서 · ':''}${fmt(r.updatedAt)}</b></span></button>`;
 let memoQ='',ideaTopic='';
 async function viewMemo(v){const list=(await R().all('memo')).sort((a,b)=>String(b.updatedAt).localeCompare(String(a.updatedAt)));
  const q=memoQ.trim().toLowerCase();const shown=q?list.filter(r=>[r.title,r.text,(r.tags||[]).join(' ')].join(' ').toLowerCase().includes(q)):list;
  const pin=shown.filter(r=>r.pinned),rest=shown.filter(r=>!r.pinned);
  v.insertAdjacentHTML('beforeend',`<div class="memo-tools"><input id="memoSearch" type="search" placeholder="메모 검색 · 제목 · 내용 · #키워드" value="${esc(memoQ)}" autocomplete="off"><button type="button" class="btn primary" data-memo-new="memo">＋ 새 메모</button></div>
  <div id="memoListBody">${!list.length?emptyBox('memo'):!shown.length?'<p class="memo-none">찾는 메모가 없습니다.</p>':`${pin.length?`<h4 class="memo-h">📌 고정</h4><div class="memo-grid">${pin.map(card).join('')}</div>`:''}${rest.length?`<h4 class="memo-h">${pin.length?'최근':'전체 메모'} <span>${rest.length}</span></h4><div class="memo-grid">${rest.map(card).join('')}</div>`:''}`}</div>`);
  const s=document.getElementById('memoSearch');s.addEventListener('input',()=>{memoQ=s.value;clearTimeout(s._t);s._t=setTimeout(()=>window.archiveShow?.('records','memo'),250)});if(memoQ){s.focus();s.setSelectionRange(s.value.length,s.value.length)}}
 async function viewIdea(v){const list=(await R().all('idea')).sort((a,b)=>String(b.updatedAt).localeCompare(String(a.updatedAt)));
  const topics=[...new Set(list.map(r=>r.topic||'미분류'))].sort((a,b)=>a==='미분류'?1:b==='미분류'?-1:a.localeCompare(b,'ko'));
  if(ideaTopic&&!topics.includes(ideaTopic))ideaTopic='';
  const groups=(ideaTopic?[ideaTopic]:topics).map(t=>[t,list.filter(r=>(r.topic||'미분류')===t)]);
  v.insertAdjacentHTML('beforeend',`<div class="memo-tools"><div class="idea-topics">${['',...topics].map(t=>`<button type="button" data-idea-topic="${esc(t)}" class="${t===ideaTopic?'on':''}">${t?esc(t):'전체'}${t?` <span>${list.filter(r=>(r.topic||'미분류')===t).length}</span>`:''}</button>`).join('')}</div><button type="button" class="btn primary" data-memo-new="idea">＋ 아이디어</button></div>
  ${!list.length?emptyBox('idea'):groups.map(([t,rs])=>`<section class="idea-group"><h4 class="memo-h">${esc(t)} <span>${rs.length}</span></h4><div class="memo-grid">${rs.map(card).join('')}</div></section>`).join('')}`)}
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
   <div class="memo-kw"><div class="memo-tags"></div><button type="button" class="memo-suggest" data-m="suggest"># 키워드 추천</button><div class="memo-sugs"></div></div>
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
 function flash(t){const s=q('.memo-state');s.textContent=t;s.classList.add('note');clearTimeout(s._t);s._t=setTimeout(()=>{s.classList.remove('note');s.textContent=dirty?'저장 중…':'저장됨'},2600)}
 function refreshTags(){const text=textOf(q('.memo-body').innerHTML);const hs=hashTags(text);const all=[...new Set([...hs,...manualTags])];
  q('.memo-tags').innerHTML=all.map(t=>`<span class="memo-tag ${hs.includes(t)?'hash':''}">#${esc(t)}${hs.includes(t)?'':`<button type="button" data-m="untag" data-v="${esc(t)}" aria-label="키워드 삭제">×</button>`}</span>`).join('')||'<span class="memo-tag-hint">#단어 를 쓰면 키워드가 됩니다</span>';return all}
 function changed(){dirty=true;q('.memo-state').textContent='저장 중…';refreshTags();clearTimeout(saveT);saveT=setTimeout(save,600)}
 async function save(){clearTimeout(saveT);if(!sheet)return;const body=q('.memo-body');const html=clean(body.innerHTML),text=textOf(html),title=q('.memo-title').value.trim();
  if(!cur&&!title&&!text&&!body.querySelector('img')){dirty=false;return}
  const tags=[...new Set([...hashTags(text),...manualTags])];
  const rec={...(cur||{id:uidM()}),type:curType(),title,html,text,tags,manualTags,font:q('[data-m="font"]').value,topic:curType()==='idea'?(q('.memo-topic').value.trim()||'미분류'):(cur?.topic||'')};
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
    if(k==='type'){q('.memo-type .on')?.classList.remove('on');m.classList.add('on');q('.memo-topic-row').hidden=m.dataset.v!=='idea';changed();return}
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
  body.addEventListener('input',changed);q('.memo-title').addEventListener('input',changed);q('.diary-date')?.addEventListener('change',changed);q('.memo-topic').addEventListener('input',changed);
  const pick=()=>{if(!sheet)return;const sel=getSelection(),n=sel.anchorNode;
   q('.memo-blockify').classList.toggle('ready',!!n&&!sel.isCollapsed&&body.contains(n));
   if(!n||!body.contains(n))return; /* 도구 막대를 누른 경우 등: 선택한 블록 유지 */
   const b=(n.nodeType===1?n:n.parentElement)?.closest?.('.mblk');focusBlock(b&&body.contains(b)?b:null)};
  document.addEventListener('selectionchange',pick);body.addEventListener('click',e=>{const b=e.target.closest('.mblk');if(b)focusBlock(b)});
  sheet.addEventListener('keydown',e=>{if(e.key==='Escape')close()})}
 /* ── 연결: 영역 화면 · ＋ 버튼 · 홈 ── */
 document.addEventListener('click',async e=>{const o=e.target.closest('[data-memo-open]');if(o){e.preventDefault();const list=await R().all();const r=list.find(x=>x.id===o.dataset.memoOpen);if(r){openType=r.type;open(r)}return}
  const n=e.target.closest('[data-memo-new]');if(n){e.preventDefault();openType=n.dataset.memoNew||'memo';open(null)}},true);
 window.archiveViews=Object.assign(window.archiveViews||{},{memo:viewMemo,idea:viewIdea});
 window.archiveMemo={MOODS,WEATHER,todayStr,open,recent:async n=>(await R().all()).filter(r=>r.type==='memo'||r.type==='idea').sort((a,b)=>String(b.updatedAt).localeCompare(String(a.updatedAt))).slice(0,n),clean,textOf,hashTags,suggest};
})();
