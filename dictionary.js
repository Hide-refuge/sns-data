/* dictpage-20261227: Archive › Dictionary(사전)
   - 입력칸 + ↵, 아래 KO · CN · JP · EN 탭. 탭을 바꾸면 같은 단어를 그 언어의 사전에서 찾음
   - KO: 표준국어대사전(없으면 우리말샘) · /api/dict / 나머지: 한국어기초사전 번역 또는 Wiktionary · /api/lang
   - 찾은 단어는 Story › Words에 저장(기록 종류 word, 한국어가 아니면 lang에 언어를 적음)
   - langcat-20270101: 언어는 보고 있는 탭으로, 하위 분류는 뜻을 보고 자동으로 정함(저장 전에 바꿀 수 있음)
   - 저장 창은 .dc-sheet — 다른 앱에 다녀와도 비밀번호를 묻지 않음 */
(()=>{
 if(window.SCRAP_GUEST_MODE||window.archiveDict)return;
 const R=()=>window.archiveRecords,H=()=>window.archiveStory.tools;
 const esc=s=>String(s??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
 const uid=()=>crypto.randomUUID?.()||Date.now()+'-'+Math.random().toString(36).slice(2);
 const TABS=[['ko','KO','한국어'],['zh','CN','중국어'],['ja','JP','일본어'],['en','EN','영어']],HL={ko:'ko',zh:'zh-Hans',ja:'ja',en:'en'};
 const ui={q:'',asked:'',tab:'ko'},res=new Map();let seq=0;
 const key=()=>ui.tab+'|'+ui.asked,okLink=u=>/^https:\/\/(en\.wiktionary\.org|krdict\.korean\.go\.kr|stdict\.korean\.go\.kr|opendict\.korean\.go\.kr)\//.test(u||'')?u:'';
 function toast(t){let el=document.getElementById('planToast');if(!el){el=document.createElement('div');el.id='planToast';el.className='plan-toast';el.setAttribute('aria-live','polite');document.body.append(el)}
  el.textContent=t;el.classList.add('show');clearTimeout(el._t);el._t=setTimeout(()=>el.classList.remove('show'),3000)}
 const KO=/[\u1100-\u11ff\u3130-\u318f\uac00-\ud7a3]/,KANA=/[\u3040-\u30ff]/,HAN=/\p{Script=Han}/u,LAT=/[A-Za-z]/;
 /* 적은 글자에 맞는 탭: 한글은 보던 탭 그대로, 가나는 JP, 알파벳은 EN, 한자는 CN(보던 탭이 JP면 그대로) */
 const fit=(q,tab)=>KO.test(q)?tab:KANA.test(q)?'ja':HAN.test(q)?(tab==='ja'?'ja':'zh'):LAT.test(q)?'en':tab;
 async function fetchItems(tab,q){const base=String(window.DICT_PROXY_URL||'').replace(/\/+$/,'');if(!base)throw Error('사전 서버 주소가 설정되지 않았습니다.');
  const ac=new AbortController(),tm=setTimeout(()=>ac.abort(),22000);
  try{const r=await fetch(tab==='ko'?`${base}/api/dict?q=${encodeURIComponent(q)}`:`${base}/api/lang?lang=${tab}&q=${encodeURIComponent(q)}`,{signal:ac.signal}),j=await r.json().catch(()=>null);
   if(!r.ok)throw Object.assign(Error(j?.message||(r.status===404?'사전 서버가 아직 새 버전이 아닙니다. Vercel 배포가 끝났는지 확인해 주세요.':'사전에서 답을 받지 못했습니다. 잠시 후 다시 시도해 주세요.')),{told:true});
   return {src:j?.source||'',name:j?.sourceName||'사전',items:(j?.items||[]).filter(x=>x.term&&(x.senses||[]).length)}}
  catch(e){throw e.told?e:Error('사전 서버에 연결하지 못했습니다. 인터넷 연결을 확인하고 다시 시도해 주세요.')}finally{clearTimeout(tm)}}
 async function find(){const k=key(),q=ui.asked,tab=ui.tab,mine=++seq;if(!q)return paint();if(res.get(k)?.items)return paint();
  if(tab==='ko'&&!KO.test(q)){res.set(k,{note:'KO 탭은 한국어 단어를 찾습니다. 외국어는 CN · JP · EN 탭에서 찾아 주세요.'});return paint()}
  res.set(k,{load:true});paint();
  try{res.set(k,await fetchItems(tab,q))}catch(e){res.set(k,{err:e.message})}
  if(mine===seq||k===key())paint()}
 const words=()=>window.archiveStory?H().words():[];
 const first=it=>it.senses[0]?.def||'';
 const savedOf=(it,all)=>{const same=words().filter(w=>w.term===it.term&&(w.lang||'ko')===ui.tab);if(!same.length)return null;if(all.filter(x=>x.term===it.term).length===1)return same[0];return same.find(w=>it.senses.some(s=>s.def&&String(w.meaning||'').includes(s.def)))||null};
 const exT=e=>String(e?.t??e??'').trim();
 function card(it,i,all){const w=savedOf(it,all),many=it.senses.length>1,sup=all.filter(x=>x.term===it.term).length>1&&Number(it.no)?`<sup>${esc(it.no)}</sup>`:'',L=HL[ui.tab];
  const ex=it.senses.flatMap(s=>s.ex||[]).map(exT).filter(Boolean).slice(0,2),link=okLink(it.link);
  return `<article class="dc-w"><div class="dc-t"><div class="dc-n"><strong lang="${L}">${esc(it.term)}${sup}</strong>${it.alt||it.origin?`<i lang="${L}">${esc(it.alt||it.origin)}</i>`:''}${it.reading?`<i lang="${L}">${esc(it.reading)}</i>`:''}${it.pos?`<em>${esc(it.pos)}</em>`:''}</div>${w?`<button type="button" class="dc-b done" data-word-open="${esc(w.id)}" aria-label="${esc(it.term)} 저장됨 · 단어장에서 열기">✓ 저장됨</button>`:`<button type="button" class="dc-b" data-dc-add="${i}" aria-label="${esc(it.term)} 단어장에 추가">＋ 추가</button>`}</div>
   ${many?`<ol>${it.senses.slice(0,6).map(s=>`<li>${s.pos&&s.pos!==it.pos?`<b>${esc(s.pos)}</b> `:''}${esc(s.def)}</li>`).join('')}</ol>${it.senses.length>6?`<p class="x">뜻 ${it.senses.length-6}개 더 있음 · 추가할 때 고를 수 있습니다</p>`:''}`:`<p>${esc(first(it))}</p>`}
   ${it.ko?`<p class="x">한국어: ${esc(it.ko)}</p>`:''}${ex.map(x=>`<p class="x">예) ${esc(x)}</p>`).join('')}${(it.syn||[]).length?`<p class="x">비슷한말: ${esc(it.syn.slice(0,6).join(', '))}</p>`:''}${link?`<p class="x"><a href="${esc(link)}" target="_blank" rel="noopener noreferrer">사전에서 보기 ↗</a></p>`:''}</article>`}
 function bodyHtml(){const r=res.get(key()),n=TABS.find(t=>t[0]===ui.tab)[2];
  if(!ui.asked)return `<div class="dc-e"><b>찾을 단어를 적고 ↵ 를 눌러 주세요</b><p>한국어로 찾으면 네 가지 언어를 탭으로 볼 수 있습니다.<br>중국어 · 일본어 · 영어 단어를 바로 적어도 됩니다.</p></div>`;
  if(!r||r.load)return `<div class="dc-e" role="status"><b>${n} 사전에서 찾는 중…</b></div>`;
  if(r.note)return `<div class="dc-e"><p>${esc(r.note)}</p></div>`;
  if(r.err)return `<div class="dc-e"><b>가져오지 못했습니다</b><p>${esc(r.err)}</p><button type="button" class="btn" data-dc-retry>다시 시도</button></div>`;
  if(!r.items.length)return `<div class="dc-e"><b>'${esc(ui.asked)}' 결과가 없습니다</b><p>${esc(r.name)}에서 찾지 못했습니다. 기본형(예: 예쁜 → 예쁘다)으로 적었는지 확인해 주세요.</p><button type="button" class="btn" data-dc-bare>＋ 직접 적어서 추가</button></div>`;
  return `<div class="dc-m"><b>'${esc(ui.asked)}' 찾은 결과 ${r.items.length}개</b><span>${esc(r.name)}${ui.tab!=='ko'&&r.src==='krdict'?` · ${n} 번역`:''}${r.src==='wiktionary'?' · 영어 풀이 · CC BY-SA':''}</span></div>${r.items.map(card).join('')}`}
 function paint(){const v=document.getElementById('dcIn');if(!v)return;v.innerHTML=bodyHtml();v.setAttribute('aria-labelledby','dcT-'+ui.tab);
  document.querySelectorAll('[data-dc-tab]').forEach(b=>{const on=b.dataset.dcTab===ui.tab;b.classList.toggle('on',on);b.setAttribute('aria-selected',on);b.tabIndex=on?0:-1});queueMicrotask(()=>window.scrapFontApply?.())}
 async function view(v){if(window.archiveStory)await H().load();
  v.innerHTML=`<div class="section-head"><div><h2>Dictionary</h2><h3>사전 · 네 가지 언어의 단어를 찾아 단어장에 저장</h3></div></div>
  <form class="dc-q" id="dcForm" role="search"><input id="dcQ" type="search" enterkeyhint="search" autocomplete="off" autocapitalize="off" spellcheck="false" maxlength="40" placeholder="찾을 단어" aria-label="찾을 단어" value="${esc(ui.q)}"><button type="submit" aria-label="찾기"><svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M19 6v6a2 2 0 0 1-2 2H5M9 10l-4 4 4 4"/></svg></button></form>
  <section class="panel dc-out"><div class="dc-tabs" role="tablist" aria-label="사전 언어">${TABS.map(([k,s,n])=>`<button type="button" role="tab" id="dcT-${k}" data-dc-tab="${k}" aria-controls="dcIn" title="${n}">${s}</button>`).join('')}</div><div class="dc-in" id="dcIn" role="tabpanel" aria-live="polite"></div></section>`;
  const inp=v.querySelector('#dcQ');inp.addEventListener('input',()=>{ui.q=inp.value});
  v.querySelector('#dcForm').addEventListener('submit',e=>{e.preventDefault();ui.q=inp.value;const q=ui.q.normalize('NFC').replace(/\s+/g,' ').trim();if(!q){inp.focus();return}ui.asked=q;ui.tab=fit(q,ui.tab);if(!res.get(key())?.items)res.delete(key());inp.blur();find()});
  const tabs=v.querySelector('.dc-tabs');tabs.addEventListener('keydown',e=>{const d={ArrowRight:1,ArrowLeft:-1}[e.key];if(!d)return;e.preventDefault();const i=TABS.findIndex(t=>t[0]===ui.tab);pick(TABS[(i+d+4)%4][0]);document.getElementById('dcT-'+ui.tab)?.focus()});
  paint();if(ui.asked&&!res.get(key())?.items)find()}
 function pick(t){ui.tab=t;const typed=ui.q.normalize('NFC').replace(/\s+/g,' ').trim();if(typed&&!ui.asked)ui.asked=typed;find()}

 /* ── 저장 창 ── */
 function sheet(it,src,name){const h=H();let lang=ui.tab,pick=new Set([0]),cats=[],rec=[],open=false,busy=false,meaning='',touched=false;
  document.getElementById('planToast')?.classList.remove('show');const el=document.createElement('div');el.className='dc-sheet';el.setAttribute('role','dialog');el.setAttribute('aria-modal','true');el.setAttribute('aria-label','단어장에 추가');document.body.append(el);const back=document.activeElement;
  const close=()=>{el.remove();document.removeEventListener('keydown',esck,true);back?.isConnected&&back.focus?.({preventScroll:true})};const esck=e=>{if(e.key==='Escape'){e.stopPropagation();close()}};document.addEventListener('keydown',esck,true);
  const f={term:it?.term||ui.asked,reading:it?.reading||'',memo:''};
  const chosen=()=>it?[...pick].sort((a,b)=>a-b).map(i=>it.senses[i]):[];
  const auto=()=>{const l=chosen().map(s=>s.def),t=l.length>1?l.map((x,i)=>`${i+1}. ${x}`).join('\n'):l[0]||'';return it?.ko?`${it.ko} — ${t}`:t};
  const base=()=>it&&ui.tab==='ko'&&window.archiveWordBulk?.build?window.archiveWordBulk.build(it,Math.min(...pick),src,''):null;
  let more=[];const reco=()=>{const w=base();if(w||!it||ui.tab==='ko'){rec=w?w.cats:[];more=[]}else{const x={lang:ui.tab,term:it.term,meaning:auto(),pos:h.pos(chosen()[0]?.pos||it.pos)};rec=h.recommend(x);more=h.rank(x).filter(y=>y[1]>=.5&&!rec.includes(y[0])).slice(0,3).map(y=>y[0])}cats=[...rec]};meaning=auto();reco();
  const keep=()=>{const g=n=>el.querySelector(`[data-f="${n}"]`);if(!g('term'))return;f.term=g('term').value;if(g('reading'))f.reading=g('reading').value;f.memo=g('memo').value;meaning=g('meaning').value};
  const dup=()=>h.words().filter(w=>w.term===f.term.trim()&&(w.lang||'ko')===lang);
  const chip=(id)=>{const c=h.cat(id);return c?`<button type="button" data-c="cat" data-v="${esc(id)}" class="${cats.includes(id)?'on':''}" aria-pressed="${cats.includes(id)}">${rec.includes(id)?'✨ ':''}${esc(c.name)}</button>`:''};
  const draw=()=>{const y=el.querySelector('.dc-p')?.scrollTop||0,d=dup(),L=HL[lang];
   el.innerHTML=`<div class="dc-p"><div class="dc-h"><b>단어장에 추가</b><button type="button" data-c="close" aria-label="닫기">✕</button></div>
    <div class="dc-f"><label for="dcTerm">단어</label><input id="dcTerm" data-f="term" lang="${L}" maxlength="60" autocomplete="off" value="${esc(f.term)}"></div>
    ${d.length?`<p class="dc-dup">같은 단어가 이미 있습니다: ${esc((d[0].meaning||'뜻 미입력').slice(0,40))}<br>그대로 저장하면 번호를 붙여 따로 저장합니다.</p>`:''}
    ${lang==='ko'?'':`<div class="dc-f"><label for="dcRead">읽는 법 <small>(병음 · 히라가나 · 발음)</small></label><input id="dcRead" data-f="reading" lang="${L}" maxlength="80" autocomplete="off" value="${esc(f.reading)}" placeholder="${lang==='zh'?'예: wǎnxiá':lang==='ja'?'예: ゆうやけ':'예: /ˈsʌn.sɛt/'}"></div>`}
    ${it&&it.senses.length>1?`<div class="dc-f"><span class="lb">뜻 고르기 <small>(여러 개 선택 가능)</small></span><div class="dc-ss">${it.senses.map((s,i)=>`<button type="button" data-c="sense" data-v="${i}" class="${pick.has(i)?'on':''}" aria-pressed="${pick.has(i)}">${i+1}. ${esc(s.def.length>70?s.def.slice(0,70)+'…':s.def)}</button>`).join('')}</div></div>`:''}
    <div class="dc-f"><label for="dcMean">뜻${src==='wiktionary'?' <small>(영어 풀이 · 한국어로 바꿔 적어도 됩니다)</small>':''}</label><textarea id="dcMean" data-f="meaning" rows="3" maxlength="2000">${esc(meaning)}</textarea></div>
    <div class="dc-f"><span class="lb">저장 위치</span><div class="dc-c">${TABS.map(([k,,n])=>`<button type="button" data-c="lang" data-v="${k}" class="${lang===k?'on':''}" aria-pressed="${lang===k}">${n}</button>`).join('')}</div></div>
    <div class="dc-f"><span class="lb">하위 분류 <small>${rec.length?'(✨ 뜻을 보고 자동 선택 · 바꿀 수 있습니다)':it&&ui.tab!=='ko'?'(뜻만으로 정하지 못했습니다 · 골라 주세요)':'(여러 개 선택 가능)'}</small></span><div class="dc-c">${[...new Set([...rec,...cats,...more])].map(chip).join('')}<button type="button" class="dash" data-c="open" aria-expanded="${open}">${open?'접기 ▲':'분류 고르기 ▼'}</button></div>${open?`<div class="dc-all">${h.menus().map(m=>`<span class="lb">${esc(m.icon||'')} ${esc(m.name)}</span><div class="dc-c">${h.kids(m.id).map(c=>chip(c.id)).join('')}</div>`).join('')}</div>`:''}</div>
    <div class="dc-f"><label for="dcMemo">메모</label><textarea id="dcMemo" data-f="memo" rows="2" maxlength="1000" placeholder="기억할 점 (선택)">${esc(f.memo)}</textarea></div>
    <div class="dc-act"><button type="button" data-c="close">취소</button><button type="button" class="go" data-c="save" ${busy?'disabled':''}>${busy?'저장 중…':'저장'}</button></div></div>`;el.querySelector('.dc-p').scrollTop=y};
  draw();el.tabIndex=-1;el.focus({preventScroll:true});
  el.addEventListener('input',e=>{if(e.target.dataset.f==='meaning')touched=true});
  el.addEventListener('change',e=>{if(e.target.dataset.f==='term'){keep();setTimeout(()=>{if(el.isConnected&&!busy&&!el.contains(document.activeElement?.closest?.('button')))draw()},0)}});
  el.addEventListener('click',async e=>{if(e.target===el)return close();const b=e.target.closest('[data-c]');if(!b||busy)return;const k=b.dataset.c,v=b.dataset.v;if(k==='close')return close();keep();
   if(k==='sense'){const i=Number(v);if(pick.has(i)){if(pick.size>1)pick.delete(i)}else pick.add(i);if(!touched||confirm('뜻 칸에 고친 내용이 있습니다. 고른 뜻으로 바꿀까요?')){meaning=auto();touched=false}const old=cats.filter(c=>!rec.includes(c));reco();cats=[...new Set([...cats,...old])]}
   else if(k==='lang')lang=v;else if(k==='open')open=!open;else if(k==='cat')cats=cats.includes(v)?cats.filter(x=>x!==v):[...cats,v];
   else if(k==='save'){const term=f.term.replace(/\s+/g,' ').trim();if(!term){toast('단어를 적어 주세요.');el.querySelector('[data-f="term"]').focus();return}
    busy=true;draw();
    try{await h.load();const w=base()||{id:uid(),type:'word',sense:0,cats:[],example:'',srcType:'own',srcText:'',syn:[],ant:[],rel:[],pure:[],genre:[],mood:[],feel:[],dir:[],style:[],situ:[],assoc:[],intensity:0,importance:2,fav:false,status:'todo'};
     w.term=term;w.meaning=meaning.trim();w.memo=f.memo.trim();w.cats=cats;
     if(lang!=='ko'){w.lang=lang;w.reading=f.reading.trim()}
     if(it&&ui.tab!=='ko'){const s=chosen(),x=s.flatMap(y=>y.ex||[]).map(exT).find(Boolean);if(it.alt)w.origin=it.alt;const p=h.pos(s[0]?.pos||it.pos);if(p)w.pos=p;w.dictRef=[{k:src,d:h.today(),...(okLink(it.link)?{u:it.link}:{})}];if(x){w.example=x;w.srcType='dict';w.srcText=`${name} 용례 · ${h.today()}`}}
     const d=h.words().filter(x=>x.term===term&&(x.lang||'ko')===lang);if(d.length){for(const x of d)if(!x.sense){x.sense=1;await R().put(x)}w.sense=Math.max(...d.map(x=>x.sense||1))+1}
     w.title=w.term+h.sup(w.sense);w.text=[w.meaning,w.reading,w.example].filter(Boolean).join(' ');await R().put(w);await h.load();close();paint();const cn=cats.map(c=>h.cat(c)?.name).filter(Boolean);toast(`'${w.term}' 저장 · ${TABS.find(t=>t[0]===lang)[2]}${cn.length?' › '+cn.slice(0,2).join(', ')+(cn.length>2?` 외 ${cn.length-2}`:''):''}`)}
    catch(err){busy=false;if(el.isConnected)draw();toast('저장하지 못했습니다. '+(err?.message||''))}return}
   draw()})}

 document.addEventListener('click',e=>{const t=e.target;let b;if(!document.getElementById('dcIn')?.contains(t)&&!t.closest('.dc-tabs'))return;
  if((b=t.closest('[data-dc-tab]')))return pick(b.dataset.dcTab);if(t.closest('[data-dc-retry]')){res.delete(key());return find()}
  if(t.closest('[data-dc-bare]'))return sheet(null,'','');
  if((b=t.closest('[data-dc-add]'))){const r=res.get(key()),it=r?.items?.[Number(b.dataset.dcAdd)];if(it)sheet(it,r.src,r.name)}});
 async function count(){const all=await R().all('word');return {all:all.length}}
 window.archiveDict={view,count,ui,fit};
})();
