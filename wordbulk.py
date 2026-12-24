# 여러 단어 한 번에 추가 적용 스크립트 — 저장소 맨 위 폴더에서: python3 wordbulk.py
# 고치는 파일: story.js, index.html / 새 파일: wordbulk.js, wordbulk.css
import hashlib, os, sys
md = lambda b: hashlib.md5(b).hexdigest()
BEFORE = {'story.js': '12e34c9b4c04ce76c5993a5429b23927', 'index.html': 'e5dbdedf8793853d5b4809559b122e52'}
AFTER = {'story.js': 'bae0540b6e3a6c42f5d086a4bd51cd83', 'index.html': '68f996056ca2abba739ad0b596a31f76', 'wordbulk.js': '26d4ce57a07fef0e0cd353db2c5cd50d', 'wordbulk.css': 'ceded645e287529a89b2e5b71e1f1372'}
EDITS = [('story.js', '<button type="button" class="btn primary" data-word-new="">＋ 단어</button></div>${filterPanel()}', '<button type="button" class="btn primary" data-word-new="">＋ 단어</button><button type="button" class="btn" data-word-bulk="">＋ 여러 단어</button></div>${filterPanel()}'), ('story.js', 'data-word-new="${c.parentId?esc(c.id):\'\'}">＋ 단어</button></div>', 'data-word-new="${c.parentId?esc(c.id):\'\'}">＋ 단어</button><button type="button" class="btn" data-word-bulk="${c.parentId?esc(c.id):\'\'}">＋ 여러 단어</button></div>'), ('story.js', 'window.archiveStory={load,', "window.archiveStory={tools:{load,cat,sup,today,dictName,words:()=>cache.words,recommend:recommendCats,pos:x=>POSMAP[String(x||'').trim()]||(x?'기타':'')},load,"), ('index.html', '<script src="./story.js?v=loancat-20261223"></script>', '<script src="./story.js?v=wordbulk-20261224"></script><link rel="stylesheet" href="./wordbulk.css?v=wordbulk-20261224"><script src="./wordbulk.js?v=wordbulk-20261224"></script>')]
NEW = {'wordbulk.js': r'''/* wordbulk-20261224: Words — 여러 단어 한 번에 추가
   - 쉼표 · 줄바꿈으로 적은 단어를 사전 중계 서버에서 차례로 찾아 한 화면에 보여 주고, 버튼 한 번으로 모두 추가
   - 표제어가 하나면 바로 고른 상태 / 동음이의어는 직접 고름(여러 개 가능) / 이미 있는 단어는 건너뜀 / 사전에 없으면 원할 때 단어만 추가
   - 채우는 규칙(품사 · 한자 · 예문 · 비슷한말 · 다듬은 말 · 분류 추천)은 단어 하나를 가져올 때와 같음 — story.js의 도우미를 함께 씀
   - 방금 추가한 묶음은 한 번에 취소(휴지통으로) */
(()=>{
 if(window.SCRAP_GUEST_MODE||window.archiveWordBulk)return;
 const MAX=50,AT_ONCE=2;
 const R=()=>window.archiveRecords,H=()=>window.archiveStory.tools;
 const esc=s=>String(s??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
 const uid=()=>crypto.randomUUID?.()||Date.now()+'-'+Math.random().toString(36).slice(2);
 const cut=(s,n)=>{s=String(s||'');return s.length>n?s.slice(0,n)+'…':s};
 function toast(t){let el=document.getElementById('planToast');if(!el){el=document.createElement('div');el.id='planToast';el.className='plan-toast';el.setAttribute('aria-live','polite');document.body.append(el)}
  el.textContent=t;el.classList.add('show');clearTimeout(el._t);el._t=setTimeout(()=>el.classList.remove('show'),3000)}
 /* 적은 글 → 단어 목록. 쉼표나 줄바꿈이 하나도 없고 띄어 쓴 말이 3개 이상이면 띄어쓰기로 나눔 */
 function split(text){const t=String(text||'').normalize('NFC');let l=t.split(/[,，、;；\n\r\t]+/);if(l.filter(x=>x.trim()).length===1&&t.trim().split(/\s+/).length>=3)l=t.trim().split(/\s+/);
  l=l.map(x=>x.replace(/^\s*(?:[-*•·▪◦]+|\d+[.)])\s*/,'').replace(/^["'“‘「]+|["'”’」.]+$/g,'').replace(/\s+/g,' ').trim()).filter(Boolean);
  const seen=new Set(),out=[];let same=0;for(const x of l){if(seen.has(x)){same++;continue}seen.add(x);out.push(x)}return {list:out,same}}
 const valid=t=>t.length<=30&&/^[\p{L}\p{N}\s\-^·]+$/u.test(t);
 /* 사전 결과 하나 + 고른 뜻 → 단어 기록 */
 function build(it,si,src,cat0){const h=H(),p=h.pos(it.pos),ss=(it.senses||[]).map(x=>({...x,ex:(x.ex||[]).map(e=>{const t=String(e?.t??e??'').trim(),m=t.match(/^(.*?)\s*≪([^≫]+)≫\s*$/);return m?{t:m[1],src:m[2]}:{t,src:''}}).filter(e=>e.t)})),s=ss[si]||ss[0]||{def:'',ex:[]};
  const w={id:uid(),type:'word',term:it.term,sense:0,meaning:s.def||'',cats:[],example:'',srcType:'own',srcText:'',syn:[...new Set(it.syn||[])],ant:[...new Set(it.ant||[])],rel:[...new Set(it.rel||[])],pure:[],genre:[],mood:[],feel:[],dir:[],style:[],situ:[],assoc:[],intensity:0,importance:2,fav:false,status:'todo'};
  const pos=h.pos(s.pos)||p;if(pos)w.pos=pos;if(it.origin)w.origin=it.origin;
  w.pure=[...new Set(ss.some(x=>(x.pure||[]).length)?s.pure||[]:it.pure||[])].filter(x=>x&&x!==w.term);
  const e=s.ex[0];if(e){w.example=e.t;w.srcType='dict';w.srcText=[h.dictName(src)+(e.src?' 용례 · '+e.src:' 용례'),h.today()].join(' · ')}
  w.dictRef=[{k:src,d:h.today()}];
  const rec=h.recommend(w,{ex:s.ex.map(x=>x.t),cats:s.cats||[],lang:it.lang||''});w.cats=[...new Set([...(cat0?[cat0]:[]),...rec])];return w}
 async function ask(term,signal){const base=String(window.DICT_PROXY_URL||'').replace(/\/+$/,'');if(!base)throw Object.assign(Error('사전 서버 주소가 설정되지 않았습니다.'),{stop:true});
  for(let n=0;;n++){const ac=new AbortController(),tm=setTimeout(()=>ac.abort(),20000),off=()=>ac.abort();signal.addEventListener('abort',off);
   try{const r=await fetch(`${base}/api/dict?q=${encodeURIComponent(term)}`,{signal:ac.signal}),j=await r.json().catch(()=>({}));
    if(r.ok)return {items:(j.items||[]).filter(x=>x.term&&(x.senses||[]).length),src:j.source||'stdict',name:j.sourceName||'사전'};
    if(j.error==='key'||r.status===403)throw Object.assign(Error(j.message||'사전 서버 설정을 확인해 주세요.'),{stop:true});
    if(r.status===400)throw Object.assign(Error(j.message||'찾을 수 없는 형식입니다.'),{once:true});
    throw Error(j.message||'사전 서버에서 답을 받지 못했습니다.')}
   catch(e){if(signal.aborted||e.stop||e.once||n>=1)throw e.stop||e.once?e:Error('사전 서버에서 답을 받지 못했습니다.');await new Promise(r=>setTimeout(r,900))}
   finally{clearTimeout(tm);signal.removeEventListener('abort',off)}}}

 async function open(cat0=''){const h=H();await h.load();if(document.querySelector('.wbulk'))return;
  let step='in',text='',rows=[],busy=false,adding='',batch=[],stopMsg='';const life=new AbortController();
  const el=document.createElement('div');el.className='memo-sheet plan-sheet wbulk';el.tabIndex=-1;el.setAttribute('role','dialog');el.setAttribute('aria-modal','true');el.setAttribute('aria-label','여러 단어 추가');document.body.append(el);document.body.classList.add('memo-open');
  const picks=()=>rows.flatMap(r=>r.st==='found'?r.pick.filter(p=>p.on).map(p=>({r,p})):r.st==='none'&&r.bareOn?[{r,p:null}]:[]);
  const close=(force)=>{if(adding)return;if(!force&&((step==='list'&&picks().length)||(step==='in'&&split(text).list.length>2))&&!confirm(step==='list'?'아직 추가하지 않은 단어가 있습니다. 창을 닫을까요?':'적은 단어가 지워집니다. 창을 닫을까요?'))return;life.abort();el.remove();if(!document.querySelector('.memo-sheet'))document.body.classList.remove('memo-open')};
  const has=t=>h.words().some(w=>w.term===t);
  const catRow=(p)=>{const w=p.w,all=p.all;return all.length?`<span class="wbk-c">${all.map(id=>{const c=h.cat(id);return c?`<button type="button" data-b="cat" data-id="${esc(id)}" class="${w.cats.includes(id)?'on':''}" aria-pressed="${w.cats.includes(id)}">${esc(c.name)}</button>`:''}).join('')}</span>`:'<span class="wbk-c"><small>분류 추천 없음</small></span>'};
  const one=(r,i)=>{const n=esc(r.t);
   if(r.st==='wait'||r.st==='load')return `<div class="wbk-r wait"><b>${n}</b><small>${r.st==='load'?'찾는 중…':'기다리는 중'}</small></div>`;
   if(r.st==='done')return `<div class="wbk-r done"><b>${n}</b><small>✓ 추가했습니다${r.added>1?` (${r.added}개)`:''}</small></div>`;
   if(r.st==='dup')return `<div class="wbk-r off"><b>${n}</b><small>이미 단어장에 있어 건너뜁니다</small></div>`;
   if(r.st==='bad')return `<div class="wbk-r off"><b>${n}</b><small>${esc(r.msg)}</small></div>`;
   if(r.st==='err')return `<div class="wbk-r err"><b>${n}</b><small>${esc(r.msg)}</small></div>`;
   if(r.st==='none')return `<label class="wbk-r none"><input type="checkbox" data-bare="${i}" ${r.bareOn?'checked':''}><span><b>${n}</b><small>사전에 없습니다. 고르면 뜻 없이 단어만 추가합니다.</small></span></label>`;
   const many=r.pick.length>1;
   return `<div class="wbk-r found ${many&&!r.pick.some(p=>p.on)?'need':''}" data-r="${i}">${many?`<p class="wbk-q"><b>${n}</b> 뜻이 다른 단어가 ${r.pick.length}개 있습니다. <em>${r.pick.some(p=>p.on)?`${r.pick.filter(p=>p.on).length}개 고름`:'골라 주세요'}</em></p>`:''}${r.pick.map((p,k)=>{const s=p.it.senses,w=p.w;return `<div class="wbk-p ${p.on?'on':''}" data-p="${k}"><label><input type="checkbox" data-on="${k}" ${p.on?'checked':''} aria-label="${esc(w.term)} ${esc(cut(w.meaning,20))} 추가"><span><b>${esc(w.term)}${many?h.sup(p.it.no||k+1):''}</b>${w.origin?` <i>${esc(w.origin)}</i>`:''}${w.pos?` <em>${esc(w.pos)}</em>`:''}<span class="wbk-m">${esc(cut(w.meaning,120))}</span></span></label>
     ${p.on||!many?`${catRow(p)}${s.length>1?`<button type="button" class="wbk-s" data-b="senses" aria-expanded="${!!p.open}">뜻 ${s.length}개 중 ${p.si+1}번째 · ${p.open?'접기':'바꾸기'}</button>${p.open?`<div class="wbk-ss">${s.map((x,q)=>`<button type="button" data-b="sense" data-q="${q}" class="${q===p.si?'on':''}" aria-pressed="${q===p.si}">「${q+1}」 ${esc(cut(x.def,70))}</button>`).join('')}</div>`:''}`:''}`:''}</div>`}).join('')}</div>`};
  const GROUP=[['need','뜻을 골라 주세요',r=>r.st==='found'&&r.pick.length>1],['ok','추가할 단어',r=>r.st==='found'&&r.pick.length===1],['err','가져오지 못함',r=>r.st==='err'],['none','사전에 없음',r=>r.st==='none'],['done','추가 완료',r=>r.st==='done'],['skip','건너뜀',r=>r.st==='dup'||r.st==='bad'],['wait','찾는 중',r=>r.st==='wait'||r.st==='load']];
  const catName=cat0?h.cat(cat0)?.name:'';
  function sum(){const s=split(text),bad=s.list.filter(x=>!valid(x));return {n:s.list.length,html:!s.list.length?'예: 윤슬, 노을, 여명, 땅거미':`<b>${s.list.length}개</b>${s.same?` · 같은 단어 ${s.same}개는 한 번만`:''}${s.list.length>MAX?` · <em>한 번에 ${MAX}개까지 됩니다. ${s.list.length-MAX}개를 줄여 주세요.</em>`:''}${bad.length?` · <em>찾을 수 없는 형식: ${esc(cut(bad.slice(0,3).join(', '),40))}</em>`:''}<br>${esc(cut(s.list.join(' · '),160))}`}}
  function draw(){const y=el.querySelector('.wbk')?.scrollTop||0,F='button,input',fi=el.contains(document.activeElement)?[...el.querySelectorAll(F)].indexOf(document.activeElement):-1;let body,foot;
   if(step==='in'){const s=sum();body=`<div class="plan-field"><label for="wbkT">추가할 단어 <small>(쉼표나 줄바꿈으로 구분 · 최대 ${MAX}개)</small></label><textarea id="wbkT" class="wta wbk-t" rows="7" placeholder="윤슬, 노을, 여명, 땅거미" autocapitalize="off" spellcheck="false">${esc(text)}</textarea></div><p class="wbk-sum" data-sum aria-live="polite">${s.html}</p>${catName?`<p class="wbk-tip">'${esc(catName)}' 분류에 함께 연결합니다.</p>`:''}<p class="wbk-tip">표준국어대사전에서 찾고, 없으면 우리말샘에서 찾습니다. 찾은 뒤 확인하고 추가합니다.</p>`;
    foot=`<button type="button" class="btn primary" data-b="find" ${s.n&&s.n<=MAX?'':'disabled'}>사전에서 찾기</button>`}
   else{const left=rows.filter(r=>r.st==='wait'||r.st==='load').length,n=picks().length,errs=rows.filter(r=>r.st==='err').length,tot=rows.length;
    body=`${busy?`<div class="wbk-pg" role="progressbar" aria-valuemin="0" aria-valuemax="${tot}" aria-valuenow="${tot-left}"><i style="width:${Math.round((tot-left)/tot*100)}%"></i></div><p class="wbk-sum" aria-live="polite">사전에서 찾는 중 · ${tot-left} / ${tot}</p>`:''}${stopMsg?`<p class="wbk-stop">${esc(stopMsg)}</p>`:''}${batch.length?`<div class="wbk-undo"><span>방금 ${batch.length}개를 추가했습니다.</span><button type="button" class="btn" data-b="undo">추가 취소</button></div>`:''}<div class="wbk-list">${GROUP.map(([k,name,f])=>{const l=rows.map((r,i)=>[r,i]).filter(([r])=>f(r));return l.length?`<h4 class="wbk-h ${k}">${name} <span>${l.length}</span></h4>${l.map(([r,i])=>one(r,i)).join('')}`:''}).join('')}</div>`;
    foot=`${errs&&!busy?`<button type="button" class="btn" data-b="retry">${errs}개 다시 찾기</button>`:''}${!n&&!busy?`<button type="button" class="btn ${batch.length?'primary':''}" data-b="again">다른 단어 더 넣기</button>`:''}${n||busy||!batch.length?`<button type="button" class="btn primary" data-b="add" ${n&&!busy&&!adding?'':'disabled'}>${adding||(busy?'찾는 중…':n?`${n}개 추가`:'추가할 단어 없음')}</button>`:`<button type="button" class="btn" data-b="close">닫기</button>`}`}
   el.innerHTML=`<div class="memo-panel plan-panel wbk"><div class="memo-top"><button type="button" class="memo-x" data-b="close" aria-label="닫기">✕</button><span class="memo-kind">여러 단어 추가</span><span class="memo-state"></span>${step==='list'&&!busy&&!batch.length?'<button type="button" class="btn wbk-back" data-b="back">단어 고치기</button>':''}</div>${body}<div class="plan-actions wbk-a">${foot}</div></div>`;
   const l=el.querySelector('.wbk');if(l)l.scrollTop=y;if(fi>-1&&step==='list')el.querySelectorAll(F)[fi]?.focus({preventScroll:true})}
  let pend=0;const soon=()=>{if(pend)return;pend=requestAnimationFrame(()=>{pend=0;if(el.isConnected)draw()})};
  function setRow(r,res){r.src=res.src;if(!res.items.length){r.st='none';r.bareOn=false;return}
   /* 사전 표제어 기준으로도 이미 있는지 확인 */
   const items=res.items.filter(it=>!has(it.term));if(!items.length){r.st='dup';return}
   r.st='found';r.pick=items.map(it=>{const w=build(it,0,res.src,cat0);return {it,si:0,w,all:[...w.cats],on:items.length===1,open:false}})}
  async function run(list){busy=true;stopMsg='';list.forEach(r=>{r.st='wait'});draw();let k=0,fails=0;
   const work=async()=>{while(k<list.length&&!life.signal.aborted&&!stopMsg){const r=list[k++];r.st='load';soon();
     try{setRow(r,await ask(r.t,life.signal));fails=0}catch(e){if(life.signal.aborted)return;r.st='err';r.msg=e.message;if(e.once)r.st='bad';else fails++;if(e.stop)stopMsg=e.message;else if(fails>=4)stopMsg='사전 서버가 계속 답하지 않아 멈췄습니다. 잠시 후 다시 찾아 주세요.'}
     soon()}};
   await Promise.all(Array.from({length:AT_ONCE},work));if(life.signal.aborted)return;rows.forEach(r=>{if(r.st==='wait'||r.st==='load'){r.st='err';r.msg='아직 찾지 않았습니다.'}});busy=false;draw()}
  async function add(){const l=picks();if(!l.length||adding||busy)return;adding='추가 중…';draw();const made=[];let bad='';
   await h.load();const byRow=new Map();
   for(const x of l){adding=`추가 중 ${made.length+1} / ${l.length}`;const b=el.querySelector('[data-b="add"]');if(b)b.textContent=adding;
    try{const w=x.p?JSON.parse(JSON.stringify(x.p.w)):{...build({term:x.r.t,senses:[]},0,x.r.src,cat0),dictRef:[]};
     /* 같은 표제어가 있으면 번호를 붙임 (단어 하나를 저장할 때와 같은 규칙) */
     const d=h.words().filter(q=>q.term===w.term);if(d.length){for(const q of d)if(!q.sense){q.sense=1;await R().put({...q,title:q.term+h.sup(1)})}w.sense=Math.max(...d.map(q=>q.sense||1))+1}
     w.title=w.term+h.sup(w.sense);w.text=[w.meaning,w.example].filter(Boolean).join(' ');const s=await R().put(w);h.words().push(s&&s.id?s:w);made.push(w.id);byRow.set(x.r,(byRow.get(x.r)||0)+1)}
    catch(e){bad=e?.message||'저장하지 못했습니다.';break}}
   if(made.length)rows.forEach(r=>{r.last=false});byRow.forEach((n,r)=>{r.last=true;const want=l.filter(x=>x.r===r).length;if(n===want){r.st='done';r.added=n}else r.pick.filter(p=>p.on).slice(0,n).forEach(p=>{r.pick=r.pick.filter(q=>q!==p)})});
   if(made.length)batch=made;adding='';window.archiveRefresh?.();draw();toast(bad?`${made.length}개를 추가하고 멈췄습니다. ${bad}`:`${made.length}개를 추가했습니다.`)}
  async function undo(){if(adding||!batch.length||!confirm(`방금 추가한 단어 ${batch.length}개를 취소할까요?\n기록 휴지통으로 옮겨지며 30일 안에 복구할 수 있습니다.`))return;adding='취소 중…';draw();let n=0;
   try{const at=new Date().toISOString(),all=await R().all();for(const id of batch){const w=all.find(x=>x.id===id);if(w)await R().put({...w,deletedAt:at});n++}batch=[];rows.forEach(r=>{if(r.st==='done'&&r.last){r.st=r.pick?'found':'none'}});await h.load();toast('추가를 취소했습니다.')}catch(e){batch=batch.slice(n);toast('취소하지 못했습니다. '+(e?.message||''))}
   adding='';window.archiveRefresh?.();draw()}
  el.addEventListener('input',e=>{if(e.target.id!=='wbkT')return;text=e.target.value;const s=sum();el.querySelector('[data-sum]').innerHTML=s.html;el.querySelector('[data-b="find"]').disabled=!s.n||s.n>MAX});
  el.addEventListener('change',e=>{const t=e.target;if(t.dataset.bare!=null){rows[+t.dataset.bare].bareOn=t.checked;draw();return}
   if(t.dataset.on!=null){const r=rows[+t.closest('[data-r]').dataset.r];r.pick[+t.dataset.on].on=t.checked;draw()}});
  el.addEventListener('click',e=>{const b=e.target.closest('[data-b]');if(!b||adding)return;const k=b.dataset.b,R0=b.closest('[data-r]'),r=R0&&rows[+R0.dataset.r],p=r&&r.pick[+b.closest('[data-p]').dataset.p];
   if(k==='close')close();
   else if(k==='find'){const s=split(text).list;if(!s.length||s.length>MAX)return;step='list';batch=[];rows=s.map(t=>valid(t)?has(t)?{t,st:'dup'}:{t,st:'wait'}:{t,st:'bad',msg:'한글 · 영문 · 숫자로 30자까지 찾을 수 있습니다'});el.focus();run(rows.filter(x=>x.st==='wait'))}
   else if(k==='back'||k==='again'){if(k==='again')text='';step='in';rows=[];batch=[];stopMsg='';draw();el.querySelector('#wbkT').focus()}
   else if(k==='retry')run(rows.filter(x=>x.st==='err'));
   else if(k==='add')add();else if(k==='undo')undo();
   else if(k==='cat'){const id=b.dataset.id;p.w.cats=p.w.cats.includes(id)?p.w.cats.filter(x=>x!==id):p.all.filter(x=>x===id||p.w.cats.includes(x));draw()}
   else if(k==='senses'){p.open=!p.open;draw()}
   else if(k==='sense'){p.si=+b.dataset.q;p.w=build(p.it,p.si,r.src,cat0);p.all=[...p.w.cats];p.on=true;p.open=false;draw()}});
  el.addEventListener('keydown',e=>{if(e.key==='Escape'){e.stopPropagation();close()}else if(e.key==='Enter'&&(e.ctrlKey||e.metaKey)&&e.target.id==='wbkT')el.querySelector('[data-b="find"]')?.click()});
  draw();el.querySelector('#wbkT').focus()}
 document.addEventListener('click',e=>{const b=e.target.closest?.('[data-word-bulk]');if(!b)return;e.preventDefault();e.stopImmediatePropagation();open(b.dataset.wordBulk||'')},true);
 window.archiveWordBulk={open,split};
})();
''', 'wordbulk.css': r'''/* wordbulk-20261224: 여러 단어 추가 */
.wbk .wbk-t{min-height:150px;font-size:16px;line-height:1.6}
.wbk-sum{margin:0 4px;font-size:13.5px;line-height:1.6;color:#4A5878;overflow-wrap:anywhere}
.wbk-sum b{color:#1E50E6}.wbk-sum em{font-style:normal;font-weight:600;color:#B93C0A}
.wbk-tip{margin:0 4px;font-size:12.5px;line-height:1.55;color:#5B6B90}
.wbk-back{margin-left:auto;min-height:40px}
.wbk-pg{height:8px;border-radius:9px;background:#DFE7F8;overflow:hidden}
.wbk-pg i{display:block;height:100%;border-radius:9px;background:#1E50E6;transition:width .25s}
.wbk-stop{margin:0;padding:10px 14px;border-radius:12px;background:#FFF0E8;color:#9A3412;font-size:13.5px;line-height:1.5}
.wbk-undo{display:flex;align-items:center;justify-content:space-between;gap:10px;padding:8px 8px 8px 16px;border-radius:14px;background:#E3F5EC;color:#14532D;font-size:14px;font-weight:600}
.wbk-undo .btn{min-height:42px}
.wbk-list{display:flex;flex-direction:column;gap:8px}
.wbk-h{margin:8px 4px 0;font-size:14px;color:#16244A}.wbk-h span{color:#1E50E6}
.wbk-h.need,.wbk-h.err{color:#B93C0A}.wbk-h.need span,.wbk-h.err span{color:#B93C0A}
.wbk-r{box-sizing:border-box;border-radius:14px;background:#fff;border:1px solid #DFE6F5;color:#16244A}
.wbk-r.wait,.wbk-r.done,.wbk-r.off,.wbk-r.err{display:flex;align-items:baseline;justify-content:space-between;gap:12px;padding:11px 14px}
.wbk-r.off,.wbk-r.wait{background:#F6F8FD}
.wbk-r small{font-size:12.5px;line-height:1.5;color:#4A5878}
.wbk-r.wait small,.wbk-r.done small,.wbk-r.off small,.wbk-r.err small{text-align:right}
.wbk-r.done small{color:#1E6B45;font-weight:600}.wbk-r.err small{color:#B93C0A}
.wbk-r b{font-size:15.5px;overflow-wrap:anywhere}
.wbk-r.need{border-color:#FFB48F;background:#FFFAF7}
.wbk-r.none{display:flex;align-items:flex-start;gap:12px;padding:12px 14px;cursor:pointer}.wbk-r.none small{display:block;margin-top:2px}
.wbk-r input[type=checkbox]{flex:0 0 22px;width:22px;height:22px;margin:1px 0 0;accent-color:#1E50E6}
.wbk-q{margin:0;padding:12px 14px 4px;font-size:13px;line-height:1.5;color:#4A5878}.wbk-q b{color:#16244A;margin-right:4px}.wbk-q em{font-style:normal;font-weight:700;color:#B93C0A}
.wbk-p{padding:12px 14px}.wbk-p+.wbk-p{border-top:1px solid #E8EDF9}
.wbk-p label{display:flex;align-items:flex-start;gap:12px;cursor:pointer;min-height:26px}
.wbk-p label>span{min-width:0;flex:1}
.wbk-p i{font-style:normal;font-size:13px;color:#4A5878}
.wbk-p label em{font-style:normal;font-size:12px;font-weight:600;color:#1E50E6;background:#E3ECFF;border-radius:6px;padding:1px 6px;margin-left:2px}
.wbk-m{display:block;margin-top:3px;font-size:13.5px;line-height:1.55;color:#33426A;overflow-wrap:anywhere;word-break:keep-all}
.wbk-c{display:flex;flex-wrap:wrap;gap:6px;margin:8px 0 0 34px}
.wbk-c button{min-height:34px;padding:0 12px;border-radius:999px;border:1px dashed #B9C6E4;background:#fff;color:#5B6B90;font:inherit;font-size:12.5px;text-decoration:line-through;cursor:pointer}
.wbk-c button.on{border:1px solid #BFD2FB;background:#EEF3FF;color:#1E50E6;font-weight:600;text-decoration:none}
.wbk-s{margin:4px 0 0 34px;min-height:40px;padding:0;border:0;background:none;font:inherit;font-size:13px;font-weight:600;color:#1E50E6;cursor:pointer}
.wbk-ss{display:flex;flex-direction:column;gap:6px;margin-left:34px}
.wbk-ss button{padding:9px 12px;min-height:42px;border-radius:11px;border:1px solid #DFE6F5;background:#fff;text-align:left;font:inherit;font-size:13px;line-height:1.5;color:#33426A;cursor:pointer;word-break:keep-all}
.wbk-ss button.on{border-color:#1E50E6;background:#EEF3FF;color:#16244A}
.wbulk .wbk-a{position:sticky;bottom:-14px;margin:0 -18px -14px;padding:14px 18px;display:flex;gap:8px;background:linear-gradient(180deg,rgba(248,251,255,0),rgba(248,251,255,.97) 30%);z-index:2}
.wbk-a .btn{flex:1;min-height:50px}.wbk-a .btn:disabled{opacity:.5}
.wbulk:focus{outline:none}
@media(max-width:699px){.wbulk .wbk-a{bottom:calc(-12px - env(safe-area-inset-bottom));margin:0 -14px calc(-12px - env(safe-area-inset-bottom));padding:12px 14px calc(12px + env(safe-area-inset-bottom))}}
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
print('완료 - 여러 단어 한 번에 추가')
