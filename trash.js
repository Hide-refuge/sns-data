/* trash-20261220: 기록 휴지통 — 메모 · 일기 · 브레인스토밍 · 일정 · 프로젝트 · 목표 · 단어 · 캐릭터 · 관계도 · 인물 등 지운 기록 모아 보기
   - 복구(원래 자리로) · 완전 삭제 · 휴지통 비우기 · 종류별 거르기
   - 지운 지 30일이 지난 기록은 자동으로 완전 삭제
   - 여는 곳: 홈 화면 맨 아래 '기록 휴지통' 줄 · 오른쪽 위 메뉴(≡)의 '기록 휴지통' (스크랩은 기존 '스크랩 휴지통') */
(()=>{
 if(window.SCRAP_GUEST_MODE)return;
 const R=()=>window.archiveRecords;
 const DAYS=30,DAY=864e5;
 const esc=s=>String(s??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
 const TN={memo:'메모',idea:'브레인스토밍',diary:'일기',task:'일정',project:'프로젝트',goal:'목표',word:'단어',wcat:'단어 분류',character:'캐릭터',relation:'관계도',mind:'마인드맵',person:'인물',pcat:'인물 하위 분류',book:'도서',bcol:'도서 컬렉션',bnote:'독서 노트',kitem:'지식 보관함',board:'화이트보드',pdoc:'프로젝트 문서',cnote:'코딩 노트'};
 const ORDER=Object.keys(TN);
 function toast(t){let el=document.getElementById('planToast');if(!el){el=document.createElement('div');el.id='planToast';el.className='plan-toast';el.setAttribute('aria-live','polite');document.body.append(el)}
  el.textContent=t;el.classList.add('show');clearTimeout(el._t);el._t=setTimeout(()=>el.classList.remove('show'),2600)}
 const kindOf=r=>r.type==='relation'?(r.kind==='board'?'relation':r.kind==='mind'?'mind':'rlink'):r.type;
 const typeName=r=>r.type==='relation'&&r.kind==='mind'?'마인드맵':r.type==='relation'&&r.kind!=='board'?'관계 연결선':(TN[r.type]||'기록');
 const ymd=s=>{const d=new Date(s);return isNaN(d)?'':`${d.getFullYear()}-${String(d.getMonth()+1).padStart(2,'0')}-${String(d.getDate()).padStart(2,'0')}`};
 const left=r=>Math.max(0,Math.ceil((new Date(r.deletedAt).getTime()+DAYS*DAY-Date.now())/DAY));
 let all=[],deleted=[],filter='';
 async function load(){all=(await R().allRaw())||[];deleted=all.filter(r=>r&&r.deletedAt).sort((a,b)=>String(b.deletedAt).localeCompare(String(a.deletedAt)));return deleted}
 const nameOfChar=id=>all.find(r=>r.id===id)?.name||'?';
 const titleOf=r=>{if(r.type==='relation'&&r.kind!=='board'&&r.kind!=='mind')return `${nameOfChar(r.a)} ↔ ${nameOfChar(r.b)}`;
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
   if(k==='restore'){const r=deleted.find(x=>x.id===v);if(!r)return;const c={...r};delete c.deletedAt;await R().put(c);
    /* 프로젝트를 복구하면 함께 지워진 문서도 되돌림 */
    let nd=0;if(r.type==='project')for(const x of deleted.filter(x=>x.type==='pdoc'&&x.projectId===r.id&&x.withProject)){const y={...x};delete y.deletedAt;delete y.withProject;await R().put(y);nd++}
    const lone=r.type==='pdoc'&&all.some(x=>x.id===r.projectId&&x.deletedAt);await load();draw();toast(lone?`'${titleOf(r)}' 복구했습니다. 프로젝트도 복구해야 화면에 보입니다.`:`'${titleOf(r)}' 복구했습니다.${nd?` (문서 ${nd}개 포함)`:''}`);window.archiveRefresh?.();syncHome();return}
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
