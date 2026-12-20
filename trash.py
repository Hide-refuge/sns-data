# 웹사이트 개선 · 기록 휴지통 (trash-20261220)
# 1) 지운 기록(메모 · 브레인스토밍 · 일기 · 일정 · 프로젝트 · 목표 · 단어 · 캐릭터 · 관계도 · 인물 등)을 한곳에 모아 보기
# 2) 복구(원래 자리로) · 완전 삭제 · 휴지통 비우기 · 종류별 거르기 · 남은 날 표시
# 3) 지운 지 30일이 지난 기록은 자동으로 완전 삭제
# 4) 여는 곳: 홈 화면 맨 아래 '기록 휴지통' 줄 · 관리 메뉴의 '기록 휴지통' (기존 휴지통 버튼은 '스크랩 휴지통'으로 이름만 바뀜)
# ※ 새 파일: trash.js · trash.css / 바뀌는 파일: index.html (연결 한 줄) / 게스트 화면(guest-app.html) 수정 없음 · 기존 기록 형식 그대로
# 사용: 사이트 폴더에서 python3 trash.py  (여러 번 실행해도 결과 같음)
# 되돌리기: 만들어진 .bak 파일로 index.html 복원, trash.js · trash.css 삭제
import pathlib, shutil, sys, datetime, hashlib

MARK = 'trash-20261220'
idx, guest = pathlib.Path('index.html'), pathlib.Path('guest-app.html')
for f in (idx, guest, pathlib.Path('areas.js'), pathlib.Path('records.js'), pathlib.Path('chars.js'), pathlib.Path('story.js')):
    if not f.exists(): sys.exit(f'{f}을(를) 찾지 못했습니다. 사이트 폴더(sns-data)에서 실행해 주세요. 중단합니다.')
s = idx.read_text(encoding='utf-8')
g_md5 = hashlib.md5(guest.read_bytes()).hexdigest()
stamp = datetime.datetime.now().strftime('%Y%m%d-%H%M%S')
changed = []
if 'people.js?v=ph-20261220' not in s:
    sys.exit('index.html에 표 붙여넣기 안내 문구(phtext) 적용 내용이 없습니다. main 최신 내용에서 브랜치를 만들었는지 확인해 주세요. 중단합니다.')

FILES = {
 'trash.js': r'''/* trash-20261220: 기록 휴지통 — 메모 · 일기 · 브레인스토밍 · 일정 · 프로젝트 · 목표 · 단어 · 캐릭터 · 관계도 · 인물 등 지운 기록 모아 보기
   - 복구(원래 자리로) · 완전 삭제 · 휴지통 비우기 · 종류별 거르기
   - 지운 지 30일이 지난 기록은 자동으로 완전 삭제
   - 여는 곳: 홈 화면 맨 아래 '기록 휴지통' 줄 · 오른쪽 위 메뉴(≡)의 '기록 휴지통' (스크랩은 기존 '스크랩 휴지통') */
(()=>{
 if(window.SCRAP_GUEST_MODE)return;
 const R=()=>window.archiveRecords;
 const DAYS=30,DAY=864e5;
 const esc=s=>String(s??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
 const TN={memo:'메모',idea:'브레인스토밍',diary:'일기',task:'일정',project:'프로젝트',goal:'목표',word:'단어',wcat:'단어 분류',character:'캐릭터',relation:'관계도',person:'인물',pcat:'인물 하위 분류'};
 const ORDER=Object.keys(TN);
 function toast(t){let el=document.getElementById('planToast');if(!el){el=document.createElement('div');el.id='planToast';el.className='plan-toast';el.setAttribute('aria-live','polite');document.body.append(el)}
  el.textContent=t;el.classList.add('show');clearTimeout(el._t);el._t=setTimeout(()=>el.classList.remove('show'),2600)}
 const kindOf=r=>r.type==='relation'?(r.kind==='board'?'relation':'rlink'):r.type;
 const typeName=r=>r.type==='relation'&&r.kind!=='board'?'관계 연결선':(TN[r.type]||'기록');
 const ymd=s=>{const d=new Date(s);return isNaN(d)?'':`${d.getFullYear()}-${String(d.getMonth()+1).padStart(2,'0')}-${String(d.getDate()).padStart(2,'0')}`};
 const left=r=>Math.max(0,Math.ceil((new Date(r.deletedAt).getTime()+DAYS*DAY-Date.now())/DAY));
 let all=[],deleted=[],filter='';
 async function load(){all=(await R().allRaw())||[];deleted=all.filter(r=>r&&r.deletedAt).sort((a,b)=>String(b.deletedAt).localeCompare(String(a.deletedAt)));return deleted}
 const nameOfChar=id=>all.find(r=>r.id===id)?.name||'?';
 const titleOf=r=>{if(r.type==='relation'&&r.kind!=='board')return `${nameOfChar(r.a)} ↔ ${nameOfChar(r.b)}`;
  return String(r.title||r.term||r.name||(r.type==='diary'&&r.date?`${r.date} 일기`:'')||String(r.text||'').slice(0,40)||'제목 없음').trim()};
 const subOf=r=>{const t=String(r.meaning||r.summary||r.intro||r.text||'').replace(/\s+/g,' ').trim();return t&&t!==titleOf(r)?t.slice(0,60):''};
 /* 30일 지난 기록 자동 정리 */
 async function autoPurge(){try{if(!R())return 0;await load();const old=deleted.filter(r=>Date.now()-new Date(r.deletedAt).getTime()>DAYS*DAY);for(const r of old)await R().remove(r.id);if(old.length)await load();return old.length}catch{return 0}}
 /* ── 휴지통 창 ── */
 let wrap=null;
 const close=()=>{wrap?.remove();wrap=null;document.body.classList.remove('memo-open')};
 function draw(){if(!wrap)return;const kinds=ORDER.concat('rlink').filter(k=>deleted.some(r=>kindOf(r)===k));if(filter&&!kinds.includes(filter))filter='';
  const list=deleted.filter(r=>!filter||kindOf(r)===filter);
  const label=k=>k==='rlink'?'관계 연결선':TN[k];
  wrap.innerHTML=`<div class="memo-panel plan-panel">
  <div class="memo-top"><button type="button" class="memo-x" data-t="close" aria-label="닫기">✕</button><span class="memo-kind">기록 휴지통</span><span class="memo-state"></span>${deleted.length?'<button type="button" class="memo-ic danger rtrash-empty" data-t="empty">휴지통 비우기</button>':''}</div>
  <p class="rtrash-hint">지운 기록은 ${DAYS}일 동안 여기에 남고, 그 뒤에는 자동으로 완전히 삭제됩니다. 복구하면 원래 자리로 돌아갑니다. <button type="button" class="rtrash-link" data-t="scrap">스크랩 휴지통 열기 →</button></p>
  ${deleted.length?`<div class="plan-chips rtrash-f"><button type="button" data-t="f" data-v="" class="${filter?'':'on'}">전체 ${deleted.length}</button>${kinds.map(k=>`<button type="button" data-t="f" data-v="${k}" class="${filter===k?'on':''}">${esc(label(k))} ${deleted.filter(r=>kindOf(r)===k).length}</button>`).join('')}</div>`:''}
  <div class="rtrash-list">${list.map(r=>{const d=left(r);return `<div class="rtrash-item"><div class="rtrash-info"><span class="rtrash-type">${esc(typeName(r))}</span><strong>${esc(titleOf(r))}</strong>${subOf(r)?`<span class="rtrash-sub">${esc(subOf(r))}</span>`:''}<small>${esc(ymd(r.deletedAt))} 삭제 · <b class="${d<=3?'soon':''}">${d?`${d}일 후 자동 삭제`:'곧 자동 삭제'}</b></small></div>
   <div class="rtrash-a"><button type="button" class="btn" data-t="restore" data-v="${esc(r.id)}">복구</button><button type="button" class="btn danger" data-t="purge" data-v="${esc(r.id)}">완전 삭제</button></div></div>`}).join('')||'<div class="panel area-empty"><b>휴지통이 비어 있습니다</b><p>지운 단어 · 인물 · 캐릭터 · 메모 · 일정 등은 여기에 모입니다.</p></div>'}</div></div>`}
 async function openTrash(){await autoPurge();await load();close();wrap=document.createElement('div');wrap.className='memo-sheet plan-sheet rtrash-sheet';wrap.setAttribute('role','dialog');wrap.setAttribute('aria-modal','true');wrap.setAttribute('aria-label','기록 휴지통');
  document.body.append(wrap);document.body.classList.add('memo-open');draw();
  wrap.addEventListener('click',async e=>{const b=e.target.closest('[data-t]');if(!b||!wrap?.contains(b))return;e.preventDefault();const k=b.dataset.t,v=b.dataset.v;
   if(k==='close'){close();return}
   if(k==='scrap'){close();document.getElementById('backupTrashBtn')?.click();return}
   if(k==='f'){filter=v;draw();return}
   if(k==='restore'){const r=deleted.find(x=>x.id===v);if(!r)return;const c={...r};delete c.deletedAt;await R().put(c);await load();draw();toast(`'${titleOf(r)}' 복구했습니다.`);window.archiveRefresh?.();syncHome();return}
   if(k==='purge'){const r=deleted.find(x=>x.id===v);if(!r||!confirm(`'${titleOf(r)}'을(를) 완전히 삭제할까요?\n되돌릴 수 없습니다.`))return;await R().remove(r.id);await load();draw();toast('완전히 삭제했습니다.');syncHome();return}
   if(k==='empty'){const list=deleted.filter(r=>!filter||kindOf(r)===filter);if(!list.length||!confirm(`${filter?`'${filter==='rlink'?'관계 연결선':TN[filter]}' `:''}기록 ${list.length}개를 완전히 삭제할까요?\n되돌릴 수 없습니다.`))return;for(const r of list)await R().remove(r.id);await load();draw();toast(`${list.length}개를 완전히 삭제했습니다.`);syncHome();return}
  })}
 /* ── 여는 곳: 홈 맨 아래 줄 · 메뉴 버튼 ── */
 async function syncHome(){const row=document.querySelector('.rtrash-row [data-rtrash-n]');if(!row)return;try{const n=(await R().allRaw()).filter(r=>r&&r.deletedAt).length;row.textContent=n?`${n}개`:'비어 있음'}catch{}}
 function addHomeRow(){const body=document.getElementById('areaHomeBody');if(!body||!body.querySelector('.area-cards')||body.querySelector('.rtrash-row'))return;
  body.insertAdjacentHTML('beforeend',`<button type="button" class="panel rtrash-row" data-rtrash-open><span class="rtrash-ic" aria-hidden="true">🗑</span><b>기록 휴지통</b><span class="muted" data-rtrash-n>…</span><span class="muted">열기 →</span></button>`);syncHome()}
 function addMenuBtn(){const s=document.getElementById('backupTrashBtn');if(!s||document.getElementById('recordTrashBtn'))return;s.textContent='스크랩 휴지통';
  const b=document.createElement('button');b.type='button';b.className='btn';b.id='recordTrashBtn';b.dataset.rtrashOpen='';b.textContent='기록 휴지통';s.after(b)}
 document.addEventListener('click',e=>{const b=e.target.closest('[data-rtrash-open]');if(!b)return;e.preventDefault();e.stopImmediatePropagation();const d=document.getElementById('archiveMenuDrawer');if(d&&!d.hidden)d.querySelector('.archive-menu-close')?.click();openTrash()},true);
 document.addEventListener('keydown',e=>{if(e.key==='Escape'&&wrap)close()});
 const start=()=>{addMenuBtn();addHomeRow();const v=document.getElementById('view');if(v)new MutationObserver(()=>addHomeRow()).observe(v,{childList:true,subtree:true});
  new MutationObserver(()=>addMenuBtn()).observe(document.body,{childList:true,subtree:true});setTimeout(()=>autoPurge().then(n=>{if(n){window.archiveRefresh?.();syncHome()}}),4000)};
 if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',start);else start();
 window.archiveTrash={open:openTrash,autoPurge,load:()=>load()};
})();
''',
 'trash.css': r'''/* trash-20261220: 기록 휴지통 */
.rtrash-row{display:flex;align-items:center;gap:10px;width:100%;margin:14px 0 4px;padding:14px 16px!important;border:0;font:inherit;color:inherit;text-align:left;cursor:pointer}
.rtrash-row b{font-size:15px;color:#16244A}.rtrash-row [data-rtrash-n]{margin-left:auto}
.rtrash-ic{font-size:18px}
.rtrash-sheet .plan-panel{gap:10px}
.rtrash-empty{padding:0 12px;font-size:13px;font-family:inherit;color:#C2334D;white-space:nowrap}
.rtrash-hint{margin:0;font-size:12.5px;line-height:1.6;color:#5B6B90}
.rtrash-link{border:0;background:none;padding:0;font:inherit;color:#1E50E6;cursor:pointer;text-decoration:underline}
.rtrash-f button{min-height:34px;padding:0 11px;font-size:13px}
.rtrash-list{display:flex;flex-direction:column;gap:8px}
.rtrash-item{display:flex;gap:10px;align-items:center;padding:12px 14px;border-radius:16px;background:rgba(255,255,255,.85);border:1px solid #E3EAF6}
.rtrash-info{flex:1;min-width:0;display:flex;flex-direction:column;gap:3px}
.rtrash-info strong{font-size:15px;color:#16244A;overflow-wrap:anywhere}
.rtrash-type{align-self:flex-start;font-size:11px;font-weight:700;color:#5B6B90;background:#EEF2F8;border-radius:6px;padding:1px 7px}
.rtrash-sub{font-size:12.5px;color:#5B6B90;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.rtrash-info small{font-size:11.5px;color:#8A97B8}.rtrash-info small b{font-weight:600}.rtrash-info small b.soon{color:#C2334D}
.rtrash-a{display:flex;gap:6px;flex:0 0 auto}.rtrash-a .btn{min-height:38px;font-size:13px;padding:0 12px}
.rtrash-a .btn.danger{color:#C2334D}
@media (max-width:560px){.rtrash-item{flex-direction:column;align-items:stretch}.rtrash-a{justify-content:flex-end}}
@media (min-width:1024px){.rtrash-sheet .memo-panel{width:min(720px,calc(100vw - 60px))}}
@media (min-width:700px) and (min-height:540px){html body #archiveMenuDrawer #recordTrashBtn:not(#_){order:1!important;flex:0 0 100%!important;text-align:center}}
''',
}
for name, body in FILES.items():
    p = pathlib.Path(name)
    if not p.exists() or p.read_text(encoding='utf-8') != body:
        p.write_text(body, encoding='utf-8'); changed.append(name)

s0 = s
REPL = [
 ('<script src="./areas.js?v=people-20261219"></script>', f'<link rel="stylesheet" href="./trash.css?v={MARK}"><script src="./trash.js?v={MARK}"></script><script src="./areas.js?v=people-20261219"></script>'),
]
for old, new in REPL:
    if new in s: continue
    assert s.count(old) == 1, f'index.html에서 연결 위치를 찾지 못했습니다: {old} — 중단합니다.'
    s = s.replace(old, new)
if s != s0:
    shutil.copy(idx, f'index.html.before-trash-{stamp}.bak')
    idx.write_text(s, encoding='utf-8'); changed.append('index.html')

assert hashlib.md5(guest.read_bytes()).hexdigest() == g_md5, '게스트 화면 파일이 바뀌었습니다. 중단합니다.'
print('변경된 파일:', ', '.join(changed) if changed else '없음 (이미 적용됨)')
print('게스트 화면(guest-app.html): 변경 없음')
