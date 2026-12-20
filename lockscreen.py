# 웹사이트 개선 · 메인 순서(Work · Memories · Story · Scrap) + Memories · Story 잠금 화면 (lock-20261220)
# 1) 순서: 휴대폰 하단 탭 · 태블릿 레일 · 컴퓨터 사이드바 · 홈 영역 카드 모두 Work → Memories → Story → Scrap
# 2) 잠금: 처음 들어올 때 · 화면을 끄거나 다른 앱으로 갔다 오면 Memories · Story(상세 페이지 · 키워드 · 데일리 포함)를
#    가우시안 블러 유리로 가리고 가운데 비밀번호 칸 / 홈에서는 최근 기록 · 오늘 일기 · 메모 · 검색 결과 속 기록만 흐리게
#    비밀번호는 코드에 글자로 넣지 않고 PBKDF2 값만 보관 · 메뉴 '잠금 비밀번호 바꾸기' · '지금 잠그기'
# ※ 새 파일: lock.js · lock.css / 바뀌는 파일: areas.js · records.js(설정 기록 종류 추가) · index.html
#    게스트 화면(guest-app.html) 수정 없음 · 기존 기록 그대로
# 사용: 사이트 폴더에서 python3 lockscreen.py  (여러 번 실행해도 결과 같음)
# 되돌리기: 만들어진 .bak 파일로 index.html 복원, areas.js · records.js는 이전 버전으로, lock.js · lock.css 삭제
import pathlib, shutil, sys, datetime, hashlib

MARK = 'lock-20261220'
idx, guest = pathlib.Path('index.html'), pathlib.Path('guest-app.html')
for f in (idx, guest, pathlib.Path('areas.js'), pathlib.Path('records.js'), pathlib.Path('memo.js')):
    if not f.exists(): sys.exit(f'{f}을(를) 찾지 못했습니다. 사이트 폴더(sns-data)에서 실행해 주세요. 중단합니다.')
s = idx.read_text(encoding='utf-8')
g_md5 = hashlib.md5(guest.read_bytes()).hexdigest()
stamp = datetime.datetime.now().strftime('%Y%m%d-%H%M%S')
changed = []
if 'memo.js?v=mfolder-20261220' not in s:
    sys.exit('index.html에 메모 폴더(mfolder) 적용 내용이 없습니다. main 최신 내용에서 브랜치를 만들었는지 확인해 주세요. 중단합니다.')

FILES = {
 'lock.js': r'''/* lock-20261220: Memories · Story 잠금 화면
   - 처음 들어올 때, 화면을 끄거나 다른 앱 · 탭으로 갔다 오면 잠김
   - 잠그는 곳: Memories(메모 · 일기 · 브레인스토밍) · Story(단어 · 캐릭터 · 관계도 · 인물)와 그 상세 페이지, 키워드 모아보기, 데일리 노트
     홈에서는 '최근 기록' · 오늘의 일기 · 메모 칸 · 검색 결과 속 기록만 흐리게
   - 가우시안 블러 유리 화면 + 가운데 비밀번호 칸
   - 비밀번호는 코드에 글자로 넣지 않고 PBKDF2(SHA-256) 값만 보관 · 메뉴에서 바꾸면 기록(설정)으로 저장되어 드라이브 동기화
   ※ 사생활 가림용 화면 잠금입니다. 기기 안의 데이터 자체를 암호화하지는 않습니다. */
(()=>{
 if(window.SCRAP_GUEST_MODE||window.archiveLock)return;
 const R=()=>window.archiveRecords;
 const DEF={salt:'cbh-lock-default-v1',iter:120000,hash:'af5cbed62895c45b8d95b936b11a8b7509007daecf4147d2cbc9fc0cdb2d810c'};
 const SID='cbh-lock',CACHE='cbh-lock-cache-v1';
 const LOCKED_AREAS=new Set(['records','story','wcat','word','char','rboard','person','tlc','kw','day']);
 const OPENERS='[data-memo-open],[data-person-open],[data-char-open],[data-word-open],[data-rboard-open],[data-wcat-open],[data-kw-open],[data-diary-open],[data-diary-new],[data-tlc-open],[data-pref-pick]';
 let unlocked=false;
 const enc=new TextEncoder();
 const hex=b=>[...new Uint8Array(b)].map(x=>x.toString(16).padStart(2,'0')).join('');
 async function derive(pw,salt,iter){const k=await crypto.subtle.importKey('raw',enc.encode(pw),'PBKDF2',false,['deriveBits']);
  return hex(await crypto.subtle.deriveBits({name:'PBKDF2',hash:'SHA-256',salt:enc.encode(salt),iterations:iter},k,256))}
 async function setting(){try{const r=(await R()?.all('setting')||[]).find(x=>x.id===SID);if(r?.hash){try{localStorage.setItem(CACHE,JSON.stringify({salt:r.salt,iter:r.iter,hash:r.hash}))}catch{}return r}}catch{}
  try{const c=JSON.parse(localStorage.getItem(CACHE)||'null');if(c?.hash)return c}catch{}return DEF}
 async function check(pw){if(!pw)return false;const s=await setting();return (await derive(pw,s.salt,s.iter||DEF.iter))===s.hash}
 const st=()=>window.archiveArea||{};
 const pageLocked=()=>!unlocked&&LOCKED_AREAS.has(st().area);
 /* ── 화면 가리기 ── */
 const cardHtml=(id,title,sub)=>`<form class="lock-card" data-lock-form autocomplete="off"><div class="lock-ic" aria-hidden="true"><svg width="26" height="26" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round"><rect x="4.5" y="10.5" width="15" height="10" rx="2.5"/><path d="M8 10.5V7.5a4 4 0 0 1 8 0v3"/></svg></div>
   <b>${title}</b><p>${sub}</p><div class="lock-in"><input id="${id}" type="password" inputmode="text" autocomplete="off" autocapitalize="off" spellcheck="false" placeholder="비밀번호" aria-label="비밀번호" enterkeyhint="go"><button type="submit" class="btn primary">열기</button></div><em class="lock-err" aria-live="polite"></em></form>`;
 function apply(){const v=document.getElementById('view');if(!v)return;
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
  if(ok){unlocked=true;closeModal();document.body.classList.remove('lock-sheets');apply();window.archiveRefresh?.();return true}
  err.textContent='비밀번호가 맞지 않습니다.';inp.value='';form.classList.remove('shake');void form.offsetWidth;form.classList.add('shake');inp.focus();return false}
 function lock(){if(!unlocked&&document.querySelector('.lock-ov'))return;unlocked=false;apply();if(document.querySelector('.memo-sheet'))document.body.classList.add('lock-sheets')}
 document.addEventListener('submit',e=>{const f=e.target.closest('[data-lock-form]');if(!f)return;e.preventDefault();if(f.dataset.mode==='change')return;tryUnlock(f)},true);
 addEventListener('click',e=>{const t=e.target;if(!(t instanceof Element))return;   // window 단계에서 먼저 받아 다른 화면의 열기보다 앞섬
  if(t.closest('[data-lock-ask]')){e.preventDefault();e.stopPropagation();ask();return}
  if(modal&&t===modal&&!document.body.classList.contains('lock-sheets')){closeModal();return}
  if(t.closest('[data-lock-now]')){e.preventDefault();e.stopImmediatePropagation();const d=document.getElementById('archiveMenuDrawer');if(d&&!d.hidden)d.querySelector('.archive-menu-close')?.click();unlocked=false;closeModal();apply();window.archiveRefresh?.();return}
  if(t.closest('[data-lock-pw]')){e.preventDefault();e.stopImmediatePropagation();const d=document.getElementById('archiveMenuDrawer');if(d&&!d.hidden)d.querySelector('.archive-menu-close')?.click();pwSheet();return}
  if(unlocked||t.closest('.lock-modal,.lock-ov,.lock-chip'))return;
  /* 잠긴 동안 홈 · 메뉴에서 기록을 여는 누르기는 잠금 풀기 창으로 (이동 막대의 Memories · Story 이동은 그대로 → 잠금 화면) */
  const o=t.closest(OPENERS);if(o&&!o.closest('.area-tabbar,.area-side,.area-cards,.area-seg,#crumb')){e.preventDefault();e.stopImmediatePropagation();ask()}},true);
 /* 다시 잠그기: 화면을 끄거나 다른 앱 · 탭으로 갔을 때 */
 document.addEventListener('visibilitychange',()=>{if(document.visibilityState==='hidden'){closeModal();lock()}else if(!unlocked&&document.querySelector('.memo-sheet'))ask()});
 addEventListener('pageshow',e=>{if(e.persisted)lock()});
 /* 비밀번호 바꾸기 */
 function pwSheet(){closeModal();const w=document.createElement('div');w.className='lock-modal';w.setAttribute('role','dialog');w.setAttribute('aria-modal','true');
  w.innerHTML=`<form class="lock-card" data-lock-form data-mode="change" autocomplete="off"><b>잠금 비밀번호 바꾸기</b><p>바꾼 비밀번호는 '지금 동기화' 후 다른 기기에도 적용됩니다</p>
   <input type="password" data-p="cur" placeholder="지금 비밀번호" autocomplete="off" aria-label="지금 비밀번호">
   <input type="password" data-p="new" placeholder="새 비밀번호 (4자 이상)" autocomplete="off" aria-label="새 비밀번호">
   <input type="password" data-p="new2" placeholder="새 비밀번호 한 번 더" autocomplete="off" aria-label="새 비밀번호 확인">
   <div class="lock-act"><button type="button" class="btn" data-lock-cx>취소</button><button type="submit" class="btn primary">바꾸기</button></div><em class="lock-err" aria-live="polite"></em></form>`;
  document.body.appendChild(w);const f=w.querySelector('form'),v=k=>f.querySelector(`[data-p="${k}"]`).value,err=f.querySelector('.lock-err');
  setTimeout(()=>f.querySelector('[data-p="cur"]').focus(),60);
  w.addEventListener('click',e=>{if(e.target===w||e.target.closest('[data-lock-cx]'))w.remove()});
  f.addEventListener('submit',async e=>{e.preventDefault();err.textContent='';
   if(!(await check(v('cur')).catch(()=>false))){err.textContent='지금 비밀번호가 맞지 않습니다.';return}
   if(v('new').length<4){err.textContent='새 비밀번호는 4자 이상으로 적어 주세요.';return}
   if(v('new')!==v('new2')){err.textContent='새 비밀번호가 서로 다릅니다.';return}
   const salt='cbh-'+hex(crypto.getRandomValues(new Uint8Array(16)));const iter=DEF.iter;const hash=await derive(v('new'),salt,iter);
   const old=(await R().all('setting')).find(x=>x.id===SID)||{};await R().put({...old,id:SID,type:'setting',key:'lock',title:'',salt,iter,hash});
   try{localStorage.setItem(CACHE,JSON.stringify({salt,iter,hash}))}catch{}
   f.innerHTML='<b>비밀번호를 바꿨습니다</b><p>다음 잠금부터 새 비밀번호를 쓰세요. 다른 기기에서는 \'지금 동기화\' 후 적용됩니다.</p><div class="lock-act"><button type="button" class="btn primary" data-lock-cx>확인</button></div>'})}
 /* 메뉴에 버튼 두 개 */
 function addMenuBtns(){const a=document.getElementById('recordTrashBtn')||document.getElementById('backupTrashBtn');if(!a||document.getElementById('lockNowBtn'))return;
  const b1=document.createElement('button');b1.type='button';b1.className='btn';b1.id='lockNowBtn';b1.dataset.lockNow='';b1.textContent='🔒 지금 잠그기';
  const b2=document.createElement('button');b2.type='button';b2.className='btn';b2.id='lockPwBtn';b2.dataset.lockPw='';b2.textContent='잠금 비밀번호 바꾸기';a.after(b1,b2)}
 const start=()=>{const v=document.getElementById('view');apply();if(v)new MutationObserver(apply).observe(v,{childList:true,subtree:true});
  addMenuBtns();new MutationObserver(addMenuBtns).observe(document.body,{childList:true,subtree:true})};
 if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',start);else start();
 window.archiveLock={lock:()=>{unlocked=false;apply()},isUnlocked:()=>unlocked,check,
  unlock:async pw=>{if(!(await check(pw).catch(()=>false)))return false;unlocked=true;closeModal();document.body.classList.remove('lock-sheets');apply();window.archiveRefresh?.();return true}};
})();
''',
 'lock.css': r'''/* lock-20261220: Memories · Story 잠금 화면 (가우시안 블러 유리) */
#view.lock-page{position:relative;min-height:72vh}
#view.lock-page>*:not(.lock-ov){filter:blur(16px) saturate(1.1);pointer-events:none;user-select:none;-webkit-user-select:none}
.lock-ov{position:absolute;inset:-8px;z-index:20;border-radius:26px;background:rgba(240,245,255,.38);-webkit-backdrop-filter:blur(22px) saturate(1.4);backdrop-filter:blur(22px) saturate(1.4);display:flex;justify-content:center;align-items:flex-start;padding:min(18vh,150px) 16px 40px}
.lock-card{position:sticky;top:22vh;width:min(360px,100%);display:flex;flex-direction:column;align-items:center;gap:8px;text-align:center;padding:26px 22px 20px;border-radius:26px;background:rgba(255,255,255,.62);border:1px solid rgba(255,255,255,.95);box-shadow:inset 1px 1px 0 #fff,0 18px 44px -12px rgba(30,64,175,.32);-webkit-backdrop-filter:blur(18px) saturate(1.5);backdrop-filter:blur(18px) saturate(1.5)}
.lock-ic{width:54px;height:54px;border-radius:18px;display:flex;align-items:center;justify-content:center;color:#fff;background:linear-gradient(135deg,#3B6BF0,#1E50E6);box-shadow:0 8px 20px -6px rgba(30,80,230,.55);margin-bottom:4px}
.lock-card b{font-size:17px;color:#16244A}
.lock-card p{margin:0 0 6px;font-size:13px;color:#5B6B90;line-height:1.5}
.lock-in{display:flex;gap:8px;width:100%}
.lock-in input,.lock-card>input{flex:1;min-width:0;min-height:46px;padding:0 14px;border-radius:14px;border:1px solid rgba(30,64,175,.18);background:rgba(255,255,255,.85);font:inherit;font-size:16px;color:#16244A;letter-spacing:.08em;width:100%}
.lock-card>input{margin-top:2px}
.lock-in .btn{min-height:46px;white-space:nowrap}
.lock-err{min-height:18px;font-style:normal;font-size:12.5px;color:#C0392B}
.lock-card.shake{animation:lockshake .38s}
@keyframes lockshake{0%,100%{transform:translateX(0)}20%{transform:translateX(-9px)}40%{transform:translateX(8px)}60%{transform:translateX(-5px)}80%{transform:translateX(3px)}}
.lock-act{display:flex;gap:8px;justify-content:flex-end;width:100%;margin-top:6px}
/* 홈: 기록 부분만 흐리게 */
.lock-blur{position:relative;border-radius:18px}
.lock-blur>*:not(.lock-chip){filter:blur(9px);pointer-events:none;user-select:none;-webkit-user-select:none}
.lock-chip{position:absolute;left:50%;top:50%;transform:translate(-50%,-50%);z-index:3;min-height:40px;padding:0 16px;border-radius:999px;border:1px solid rgba(255,255,255,.95);background:rgba(255,255,255,.75);-webkit-backdrop-filter:blur(12px);backdrop-filter:blur(12px);box-shadow:0 8px 20px -8px rgba(30,64,175,.4);font:inherit;font-size:14px;font-weight:600;color:#1E50E6;cursor:pointer;white-space:nowrap}
.lock-row{filter:blur(6px);user-select:none;-webkit-user-select:none}
/* 잠금 풀기 창 · 잠긴 동안 열려 있던 창 */
.lock-modal{position:fixed;inset:0;z-index:200;display:flex;align-items:center;justify-content:center;padding:16px;background:rgba(22,36,74,.22);-webkit-backdrop-filter:blur(20px) saturate(1.3);backdrop-filter:blur(20px) saturate(1.3)}
.lock-modal .lock-card{position:relative;top:auto}
body.lock-sheets .memo-sheet>*{filter:blur(18px);pointer-events:none}
body.lock-page-fab .area-fab{display:none}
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
    paint([]);(window.archiveRecords?.all()||Promise.resolve([])).then(all=>paint(all.filter(r=>r.type!=='wcat'&&r.type!=='pcat'&&r.type!=='mfolder'&&r.type!=='setting'&&!(r.type==='relation'&&r.kind!=='board')&&[r.title,r.text,(r.tags||[]).join(' '),r.topic||''].join(' ').toLocaleLowerCase().includes(q)))).catch(()=>{});return}
   body.innerHTML=`<div id="areaToday">${window.archivePlan?'':`<div class="section-head"><div><h2>오늘</h2><h3>${new Date().getMonth()+1}월 ${new Date().getDate()}일 · 할 일과 기록을 한눈에</h3></div></div>
   <div class="area-today">
    <button type="button" class="panel area-tile" data-area="work/schedule">${icon('schedule')}<b>오늘 할 일</b><span>0개 · 일정 기능 준비 중</span></button>
    <button type="button" class="panel area-tile" data-area="records/diary">${icon('diary')}<b>오늘 일기</b><span>아직 없음 · 일기 기능 준비 중</span></button>
   </div>`}</div>
   <div class="section-head"><div><h2>영역</h2><h3>Work · Memories · Story · Scrap으로 이동합니다.</h3></div></div>
   <div class="area-cards">
    <button type="button" class="panel area-card" data-area="work">${icon('work',26)}<div><strong>Work</strong><div class="muted">일정 · 프로젝트 · 목표<span id="areaWorkCount"></span></div></div><span class="muted">열기 →</span></button>
    <button type="button" class="panel area-card" data-area="records">${icon('records',26)}<div><strong>Memories</strong><div class="muted">메모 · 일기 · 브레인스토밍<span id="areaRecCount"></span></div></div><span class="muted">열기 →</span></button>
    <button type="button" class="panel area-card" data-area="story">${icon('story',26)}<div><strong>Story</strong><div class="muted">단어 · 캐릭터 · 관계도 · 인물<span id="areaStoryCount"></span></div></div><span class="muted">열기 →</span></button>
    <button type="button" class="panel area-card" data-area="scrap">${icon('scrap',26)}<div><strong>Scrap</strong><div class="muted">플랫폼 4개 · 폴더 ${nF}개 · 스크랩 ${nP}개</div></div><span class="muted">열기 →</span></button>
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
 tab.innerHTML=['work','records','story','scrap'].map(k=>`<button type="button" data-area="${k}" data-areatab="${k}"><b>${icon(k)}</b><span>${AREAS[k].name}</span></button>`).join('');
 const side=document.createElement('nav');side.className='area-side';side.setAttribute('aria-label','영역 이동');
 side.innerHTML=`<button type="button" class="area-side-home" data-area="home" data-areatab="home">${icon('home',20)}<span>Home</span></button>`+
  ['work','records','story','scrap'].map(k=>`<div class="area-side-g"><button type="button" class="area-side-a" data-area="${k}" data-areatab="${k}">${icon(k,20)}<span>${AREAS[k].name}</span></button>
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
 const NAME='personal-archive-records-v1',STORE='records',TYPES=['memo','diary','idea','task','project','goal','word','wcat','character','relation','person','pcat','mfolder','setting']; /* people-20261219: 실존 인물 · 인물 하위 분류 */ /* story-20261218: 단어·분류(+ 다음 단계 캐릭터·관계도) */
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
 ('<script src="./records.js?v=mfolder-20261220"></script>', f'<script src="./records.js?v={MARK}"></script>'),
 ('<script src="./areas.js?v=mfolder-20261220"></script>', f'<link rel="stylesheet" href="./lock.css?v={MARK}"><script src="./lock.js?v={MARK}"></script><script src="./areas.js?v={MARK}"></script>'),
]
for old, new in REPL:
    if new in s: continue
    assert s.count(old) == 1, f'index.html에서 연결 위치를 찾지 못했습니다: {old} — 중단합니다.'
    s = s.replace(old, new)
if s != s0:
    shutil.copy(idx, f'index.html.before-lock-{stamp}.bak')
    idx.write_text(s, encoding='utf-8'); changed.append('index.html')

assert hashlib.md5(guest.read_bytes()).hexdigest() == g_md5, '게스트 화면 파일이 바뀌었습니다. 중단합니다.'
print('변경된 파일:', ', '.join(changed) if changed else '없음 (이미 적용됨)')
print('게스트 화면(guest-app.html): 변경 없음')
