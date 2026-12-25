/* lock-20261220: Memories · Story 잠금 화면
   - 처음 들어올 때, 화면을 끄거나 다른 앱 · 탭으로 갔다 오면 잠김
   - 잠그는 곳: Memories(메모 · 일기 · 브레인스토밍) · Story(단어 · 캐릭터 · 관계도 · 인물)와 그 상세 페이지, 키워드 모아보기, 데일리 노트
     홈에서는 '최근 기록' · 오늘의 일기 · 메모 칸 · 검색 결과 속 기록만 흐리게
   - 가우시안 블러 유리 화면 + 가운데 비밀번호 칸
   - 비밀번호는 코드에 글자로 넣지 않고 PBKDF2(SHA-256) 값만 보관 · 메뉴에서 바꾸면 기록(설정)으로 저장되어 드라이브 동기화
   - lockkeep-20261225: 비밀번호가 두 개 — ① 기본: 다른 탭 · 앱 · 창으로 가거나 Memories · Story 밖(홈 · Work · Archive)으로 나가면 잠김 ② 열림 유지: 이 탭을 닫을 때까지 열려 있음
     (새로고침 · 탭 전환 · 화면 끄기에도 유지, 메뉴의 '지금 잠그기'를 누르면 바로 잠김)
   ※ 사생활 가림용 화면 잠금입니다. 기기 안의 데이터 자체를 암호화하지는 않습니다. */
(()=>{
 if(window.SCRAP_GUEST_MODE||window.archiveLock)return;
 const R=()=>window.archiveRecords;
 const DEF={salt:'cbh-lock-default-v1',iter:120000,hash:'af5cbed62895c45b8d95b936b11a8b7509007daecf4147d2cbc9fc0cdb2d810c'};
 const SID='cbh-lock',CACHE='cbh-lock-cache-v1';
 const LOCKED_AREAS=new Set(['records','story','wcat','word','char','rboard','board','person','tlc','kw','day']);
 const OPENERS='[data-memo-open],[data-person-open],[data-char-open],[data-word-open],[data-rboard-open],[data-wboard-open],[data-wcat-open],[data-kw-open],[data-diary-open],[data-diary-new],[data-tlc-open],[data-pref-pick]';
 /* 열림 유지 비밀번호의 기본값(PBKDF2 값만) · 유지 표시는 이 탭에만(sessionStorage) */
 const KDEF={salt:'cbh-7cdd7550a3b98679ede7cd419e1176ce',iter:120000,hash:'a55e75a8cff4d3435d408919133996a049bd43bb5ea0ce7d18af1acdbe3c926f'},KEEP='cbh-lock-keep';
 let unlocked=false;
 let keep=false;try{keep=sessionStorage.getItem(KEEP)==='1'}catch{}
 if(keep)unlocked=true;
 const setKeep=on=>{keep=!!on;try{on?sessionStorage.setItem(KEEP,'1'):sessionStorage.removeItem(KEEP)}catch{}};
 const say=t=>{let el=document.getElementById('planToast');if(!el){el=document.createElement('div');el.id='planToast';el.className='plan-toast';el.setAttribute('aria-live','polite');document.body.append(el)}
  el.textContent=t;el.classList.add('show');clearTimeout(el._t);el._t=setTimeout(()=>el.classList.remove('show'),3200)};
 const enc=new TextEncoder();
 const hex=b=>[...new Uint8Array(b)].map(x=>x.toString(16).padStart(2,'0')).join('');
 async function derive(pw,salt,iter){const k=await crypto.subtle.importKey('raw',enc.encode(pw),'PBKDF2',false,['deriveBits']);
  return hex(await crypto.subtle.deriveBits({name:'PBKDF2',hash:'SHA-256',salt:enc.encode(salt),iterations:iter},k,256))}
 async function setting(){try{const r=(await R()?.all('setting')||[]).find(x=>x.id===SID);if(r?.hash||r?.keep?.hash){try{localStorage.setItem(CACHE,JSON.stringify({salt:r.salt,iter:r.iter,hash:r.hash,keep:r.keep}))}catch{}return r}}catch{}
  try{const c=JSON.parse(localStorage.getItem(CACHE)||'null');if(c?.hash||c?.keep?.hash)return c}catch{}return DEF}
 async function check(pw){if(!pw)return false;const s=await setting(),m=s.hash?s:DEF,k=s.keep?.hash?s.keep:KDEF;
  if((await derive(pw,m.salt,m.iter||DEF.iter))===m.hash)return 'once';
  return (await derive(pw,k.salt,k.iter||KDEF.iter))===k.hash?'keep':false}
 const st=()=>window.archiveArea||{};
 const pageLocked=()=>!unlocked&&LOCKED_AREAS.has(st().area);
 /* ── 화면 가리기 ── */
 const cardHtml=(id,title,sub)=>`<form class="lock-card" data-lock-form autocomplete="off"><div class="lock-ic" aria-hidden="true"><svg width="26" height="26" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round"><rect x="4.5" y="10.5" width="15" height="10" rx="2.5"/><path d="M8 10.5V7.5a4 4 0 0 1 8 0v3"/></svg></div>
   <b>${title}</b><p>${sub}</p><div class="lock-in"><input id="${id}" type="password" inputmode="text" autocomplete="off" autocapitalize="off" spellcheck="false" placeholder="비밀번호" aria-label="비밀번호" enterkeyhint="go"><button type="submit" class="btn primary">열기</button></div><em class="lock-err" aria-live="polite"></em></form>`;
 let inside=false;   // 잠그는 영역을 보고 있었는지
 function leave(){const a=st().area;if(!a)return;if(LOCKED_AREAS.has(a)){inside=true;return}if(inside){inside=false;if(!keep)unlocked=false}}
 function apply(){const v=document.getElementById('view');if(!v)return;leave();
  document.body.classList.toggle('lock-page-fab',pageLocked());
  if(pageLocked()){if(!v.querySelector(':scope>.lock-ov')){v.classList.add('lock-page');const o=document.createElement('div');o.className='lock-ov';
    o.innerHTML=cardHtml('lockPw','Memories · Story는 잠겨 있습니다','비밀번호를 입력하면 열립니다');v.appendChild(o);
    [...v.children].forEach(c=>{if(c!==o)c.setAttribute('inert','')});
    if(document.visibilityState==='visible'&&!document.querySelector('.memo-sheet'))setTimeout(()=>{const i=document.getElementById('lockPw');if(i&&matchMedia('(hover:hover)').matches)i.focus()},60)}
   else [...v.children].forEach(c=>{if(!c.classList.contains('lock-ov')&&!c.hasAttribute('inert'))c.setAttribute('inert','')});
   return}
  if(v.classList.contains('lock-page')){v.classList.remove('lock-page');v.querySelector(':scope>.lock-ov')?.remove();[...v.children].forEach(c=>c.removeAttribute('inert'))}
  /* 홈: 기록 부분만 흐리게 */
  const blur=el=>{if(!el||el.classList.contains('lock-blur'))return;el.classList.add('lock-blur');const b=document.createElement('button');b.type='button';b.className='lock-chip';b.dataset.lockAsk='';b.innerHTML='🔒 잠금 풀기';el.prepend(b)};
  if(unlocked){document.querySelectorAll('.lock-blur').forEach(el=>{el.classList.remove('lock-blur');el.querySelector(':scope>.lock-chip')?.remove()});document.querySelectorAll('.lock-row').forEach(r=>r.classList.remove('lock-row'));return}
  if(st().area==='home'){blur(document.getElementById('areaRecent')?.firstElementChild?document.getElementById('areaRecent'):null);
   document.querySelectorAll('#areaToday .pday-sec').forEach(sec=>{const h=sec.querySelector('h4')?.textContent||'';if(/^(일기|메모)/.test(h))blur(sec)});
   document.querySelectorAll('#areaHomeBody .area-row').forEach(r=>{if(r.matches(OPENERS)||r.querySelector(OPENERS))r.classList.add('lock-row')});
   const kw=document.querySelector('.kw-homerow');if(kw)kw.classList.add('lock-row')}}
 /* 잠금 풀기 창(홈 · 열려 있던 창 위) */
 let modal=null;
 function ask(){if(unlocked)return;if(modal){modal.querySelector('input')?.focus();return}
  modal=document.createElement('div');modal.className='lock-modal';modal.setAttribute('role','dialog');modal.setAttribute('aria-modal','true');
  modal.innerHTML=cardHtml('lockPwM','잠금 풀기','Memories · Story 기록을 보려면 비밀번호를 입력하세요');
  document.body.appendChild(modal);setTimeout(()=>modal?.querySelector('input')?.focus(),60)}
 const closeModal=()=>{modal?.remove();modal=null};
 async function tryUnlock(form){const inp=form.querySelector('input'),err=form.querySelector('.lock-err');const btn=form.querySelector('[type=submit]');btn.disabled=true;
  const ok=await check(inp.value).catch(()=>false);btn.disabled=false;
  if(ok){unlocked=true;setKeep(ok==='keep');if(keep)say('이 탭을 닫을 때까지 열어 둡니다.');closeModal();document.body.classList.remove('lock-sheets');apply();window.archiveRefresh?.();return true}
  err.textContent='비밀번호가 맞지 않습니다.';inp.value='';form.classList.remove('shake');void form.offsetWidth;form.classList.add('shake');inp.focus();return false}
 function lock(){if(keep)return;if(!unlocked&&document.querySelector('.lock-ov'))return;unlocked=false;apply();if(document.querySelector('.memo-sheet'))document.body.classList.add('lock-sheets')}
 document.addEventListener('submit',e=>{const f=e.target.closest('[data-lock-form]');if(!f)return;e.preventDefault();if(f.dataset.mode==='change')return;tryUnlock(f)},true);
 addEventListener('click',e=>{const t=e.target;if(!(t instanceof Element))return;   // window 단계에서 먼저 받아 다른 화면의 열기보다 앞섬
  if(t.closest('[data-lock-ask]')){e.preventDefault();e.stopPropagation();ask();return}
  if(modal&&t===modal&&!document.body.classList.contains('lock-sheets')){closeModal();return}
  if(t.closest('[data-lock-now]')){e.preventDefault();e.stopImmediatePropagation();const d=document.getElementById('archiveMenuDrawer');if(d&&!d.hidden)d.querySelector('.archive-menu-close')?.click();setKeep(false);unlocked=false;closeModal();apply();window.archiveRefresh?.();return}
  if(t.closest('[data-lock-pw]')){e.preventDefault();e.stopImmediatePropagation();const d=document.getElementById('archiveMenuDrawer');if(d&&!d.hidden)d.querySelector('.archive-menu-close')?.click();pwSheet();return}
  if(unlocked||t.closest('.lock-modal,.lock-ov,.lock-chip'))return;
  /* 잠긴 동안 홈 · 메뉴에서 기록을 여는 누르기는 잠금 풀기 창으로 (이동 막대의 Memories · Story 이동은 그대로 → 잠금 화면) */
  const o=t.closest(OPENERS);if(o&&!o.closest('.area-tabbar,.area-side,.area-cards,.area-seg,#crumb')){e.preventDefault();e.stopImmediatePropagation();ask()}},true);
 /* 다시 잠그기: 화면을 끄거나 다른 앱 · 탭으로 갔을 때 */
 document.addEventListener('visibilitychange',()=>{if(document.visibilityState==='hidden'){closeModal();lock()}else if(!unlocked&&document.querySelector('.memo-sheet'))ask()});
 addEventListener('pageshow',e=>{if(e.persisted)lock()});
 /* lockaway-20261225: 아이패드에서 창을 나란히 띄우고 다른 앱으로 가면 화면이 '숨김'이 되지 않음 → 기본 비밀번호는 아래 신호로 잠금(터치 기기만)
    ① 페이지가 초점을 잃고(blur) 1초 안에 이 페이지를 다시 쓰지 않음  ② Cmd만 눌렀다 뗌 = Cmd+Tab (실제 아이패드 점검 결과: 초점 · 숨김 신호는 없고 이 신호만 옴. Cmd+C처럼 다른 키가 끼면 제외)
    ③ 5분 동안 아무 조작이 없음(모든 기기)
    화면 키보드를 내릴 때도 ①이 생겨 화면 높이가 바뀐 직후는 제외, 사진을 고르는 중도 제외
    점검: 주소 끝에 ?locktest=1 을 붙이면 신호 이름과 시각만 화면에 보임(기록 내용은 보이지 않음) */
 const TOUCH=navigator.maxTouchPoints>0,IDLE=5*60e3;let picking=false,cmdOnly=false,awayT=0,lastUse=Date.now(),kbT=0,vh=window.visualViewport?.height||innerHeight;
 let note=()=>{};
 if(/[?&]locktest=1/.test(location.search)){const L=[],box=document.createElement('pre');box.id='lockTest';box.style.cssText='position:fixed;left:8px;bottom:8px;z-index:9999;margin:0;padding:10px 12px;max-width:92vw;border-radius:12px;background:#16244A;color:#fff;font-size:12px;line-height:1.5;pointer-events:none;white-space:pre-wrap';
  note=t=>{L.push(new Date().toTimeString().slice(0,8)+' '+t);while(L.length>14)L.shift();if(!box.isConnected&&document.body)document.body.append(box);box.textContent='잠금 점검\n'+L.join('\n')};note('시작 · 터치 '+navigator.maxTouchPoints)}
 const away=why=>{note(why+(keep?' (열림 유지라 그대로)':unlocked?' → 잠금':' (이미 잠김)'));if(unlocked&&!keep){closeModal();lock()}};
 const plan=(why,ms)=>{clearTimeout(awayT);awayT=setTimeout(()=>{awayT=0;if(!picking)away(why)},ms)};
 const used=()=>{lastUse=Date.now();if(awayT){clearTimeout(awayT);awayT=0;note('조작 있음, 취소')}};
 ['pointerdown','touchstart','wheel','input','copy','cut','paste'].forEach(k=>addEventListener(k,used,{capture:true,passive:true}));
 ['copy','cut','paste'].forEach(k=>addEventListener(k,()=>{cmdOnly=false},true));
 ['scroll','pointermove'].forEach(k=>addEventListener(k,()=>{lastUse=Date.now()},{capture:true,passive:true}));
 addEventListener('click',e=>{if(e.target instanceof HTMLInputElement&&e.target.type==='file')picking=true},true);
 window.visualViewport?.addEventListener('resize',()=>{const h=visualViewport.height;if(Math.abs(h-vh)>120){kbT=Date.now();if(awayT){clearTimeout(awayT);awayT=0;note('키보드 변화, 취소')}}vh=h});
 addEventListener('keydown',e=>{used();if(e.key!=='Meta'){cmdOnly=e.metaKey&&e.key==='Tab';return}if(e.repeat)return;cmdOnly=true;note('Cmd 누름');if(TOUCH){plan('Cmd 뒤 신호 없음',1200)}},true);
 addEventListener('keyup',e=>{if(e.key==='Meta'){note('Cmd 뗌'+(cmdOnly?'':' · 다른 키와 함께'));if(awayT){clearTimeout(awayT);awayT=0}if(TOUCH&&cmdOnly)plan('Cmd+Tab',1000);cmdOnly=false}},true);
 addEventListener('blur',e=>{if(e.target!==window)return;note('초점 잃음 · hasFocus '+document.hasFocus());if(TOUCH&&!picking&&Date.now()-kbT>600)plan('초점 잃음 1초',1000)});
 addEventListener('focus',e=>{if(e.target!==window)return;note('초점 돌아옴');if(awayT){clearTimeout(awayT);awayT=0}setTimeout(()=>{picking=false},500);if(!unlocked&&document.querySelector('.memo-sheet'))ask()});
 document.addEventListener('visibilitychange',()=>note('화면 '+document.visibilityState));
 setInterval(()=>{if(unlocked&&!keep&&Date.now()-lastUse>IDLE)away('5분 동안 조작 없음')},10e3);
 /* 비밀번호 바꾸기 */
 function pwSheet(){closeModal();const w=document.createElement('div');w.className='lock-modal';w.setAttribute('role','dialog');w.setAttribute('aria-modal','true');
  w.innerHTML=`<form class="lock-card" data-lock-form data-mode="change" autocomplete="off"><b>잠금 비밀번호 바꾸기</b><p>'지금 비밀번호' 칸에 적은 쪽(기본 · 열림 유지)이 바뀝니다. 바꾼 비밀번호는 '지금 동기화' 후 다른 기기에도 적용됩니다</p>
   <input type="password" data-p="cur" placeholder="지금 비밀번호" autocomplete="off" aria-label="지금 비밀번호">
   <input type="password" data-p="new" placeholder="새 비밀번호 (4자 이상)" autocomplete="off" aria-label="새 비밀번호">
   <input type="password" data-p="new2" placeholder="새 비밀번호 한 번 더" autocomplete="off" aria-label="새 비밀번호 확인">
   <div class="lock-act"><button type="button" class="btn" data-lock-cx>취소</button><button type="submit" class="btn primary">바꾸기</button></div><em class="lock-err" aria-live="polite"></em></form>`;
  document.body.appendChild(w);const f=w.querySelector('form'),v=k=>f.querySelector(`[data-p="${k}"]`).value,err=f.querySelector('.lock-err');
  setTimeout(()=>f.querySelector('[data-p="cur"]').focus(),60);
  w.addEventListener('click',e=>{if(e.target===w||e.target.closest('[data-lock-cx]'))w.remove()});
  f.addEventListener('submit',async e=>{e.preventDefault();err.textContent='';
   const kind=await check(v('cur')).catch(()=>false);if(!kind){err.textContent='지금 비밀번호가 맞지 않습니다.';return}
   if(v('new').length<4){err.textContent='새 비밀번호는 4자 이상으로 적어 주세요.';return}
   if(v('new')!==v('new2')){err.textContent='새 비밀번호가 서로 다릅니다.';return}
   const other=await check(v('new')).catch(()=>false);if(other&&other!==kind){err.textContent='이미 쓰고 있는 다른 잠금 비밀번호와 같습니다. 다르게 적어 주세요.';return}
   const salt='cbh-'+hex(crypto.getRandomValues(new Uint8Array(16)));const iter=DEF.iter;const hash=await derive(v('new'),salt,iter);
   const old=(await R().all('setting')).find(x=>x.id===SID)||{};const nw={...old,id:SID,type:'setting',key:'lock',title:'',...(kind==='keep'?{keep:{salt,iter,hash}}:{salt,iter,hash})};await R().put(nw);
   try{localStorage.setItem(CACHE,JSON.stringify({salt:nw.salt,iter:nw.iter,hash:nw.hash,keep:nw.keep}))}catch{}
   f.innerHTML=`<b>${kind==='keep'?'열림 유지':'기본'} 비밀번호를 바꿨습니다</b><p>다음 잠금부터 새 비밀번호를 쓰세요. 다른 기기에서는 '지금 동기화' 후 적용됩니다.</p><div class="lock-act"><button type="button" class="btn primary" data-lock-cx>확인</button></div>`})}
 /* 메뉴에 버튼 두 개 */
 function addMenuBtns(){const a=document.getElementById('recordTrashBtn')||document.getElementById('backupTrashBtn');if(!a||document.getElementById('lockNowBtn'))return;
  const b1=document.createElement('button');b1.type='button';b1.className='btn';b1.id='lockNowBtn';b1.dataset.lockNow='';b1.textContent='🔒 지금 잠그기';
  const b2=document.createElement('button');b2.type='button';b2.className='btn';b2.id='lockPwBtn';b2.dataset.lockPw='';b2.textContent='잠금 비밀번호 바꾸기';a.after(b1,b2)}
 const start=()=>{const v=document.getElementById('view');apply();if(v)new MutationObserver(apply).observe(v,{childList:true,subtree:true});
  addMenuBtns();new MutationObserver(addMenuBtns).observe(document.body,{childList:true,subtree:true})};
 if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',start);else start();
 window.archiveLock={lock:()=>{setKeep(false);unlocked=false;apply()},isUnlocked:()=>unlocked,check,
  unlock:async pw=>{const ok=await check(pw).catch(()=>false);if(!ok)return false;unlocked=true;setKeep(ok==='keep');closeModal();document.body.classList.remove('lock-sheets');apply();window.archiveRefresh?.();return true}};
})();
