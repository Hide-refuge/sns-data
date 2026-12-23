/* dash-20261223: Library 5단계 — 독서 홈
   - 지금 읽는 책 · 독서 목표 · 대출 알림 · 오늘의 문장 · 최근 활동 · 독서 캘린더 · 빠른 메뉴
   - 새로 저장하는 값은 목표 권수뿐(lib-settings의 goalY · goalM). 나머지는 도서 · 독서 노트 · 지식 보관함에서 계산 */
(()=>{
 const B=window.archiveBooks?.api;if(window.SCRAP_GUEST_MODE||!B||window.archiveDash)return;
 const {esc,ds,short,num,toast,sheet,cover,colorOf,bar,pct,isReading,addDays,diff,ownName,refresh,C}=B;const A=()=>window.archiveArea;
 const goal=()=>{const s=C().set||{};return {y:Number.isInteger(s.goalY)?s.goalY:24,m:Number.isInteger(s.goalM)?s.goalM:3}};
 /* 완독 목록: 지금 완독 + 재독 전 완독 기록 */
 const finishes=()=>C().books.flatMap(b=>[...(b.reads||[]).filter(r=>r.end).map(r=>({b,end:r.end})),...(b.status==='done'&&b.end?[{b,end:b.end}]:[])]);
 /* 날짜별 읽은 양 */
 function days(){const m=new Map();for(const n of C().notes){const d=m.get(n.date)||{min:0,pg:0,n:0};d.min+=n.min||0;d.pg+=n.to&&n.from&&n.to>n.from?n.to-n.from:0;d.n++;m.set(n.date,d)}return m}
 const level=d=>{if(!d)return 0;const v=Math.max(d.min,d.pg);return v>=60?4:v>=40?3:v>=20?2:1};
 function streak(m){let t=ds();if(!m.has(t))t=addDays(t,-1);let n=0;while(m.has(t)){n++;t=addDays(t,-1)}return n}
 const quote=()=>{const all=window.archiveKnow?.items('quote')||[];if(!all.length)return null;const fav=all.filter(q=>q.fav),l=(fav.length?fav:all).sort((a,b)=>a.key<b.key?-1:1);return l[Math.abs(diff(ds(),'2026-01-01'))%l.length]};
 /* 이번 달 목표까지: 읽는 중인 책의 남은 쪽수로 계산 */
 function advice(left,days){if(left<=0)return '이번 달 목표를 달성했습니다 🎉';const l=C().books.filter(b=>isReading(b)&&b.pages).map(b=>b.pages-(b.page||0)).filter(x=>x>0).sort((a,b)=>a-b);
  const d=days===1?'오늘이 마지막 날':`남은 ${days}일`;if(l.length<left)return `${d} · ${left}권 더 읽으면 달성`;return `${d} · 하루 ${Math.ceil(l.slice(0,left).reduce((a,b)=>a+b,0)/days)}쪽이면 달성`}
 const H=(t,s)=>`<div class="lb-h2"><b>${t}</b>${s}</div>`;
 const go=(a,n)=>`<button type="button" class="dh-go" data-area="library/${a}">${n} →</button>`;
 function activity(){const N=window.archiveNotes,o=[];const add=(b,t,d,at)=>o.push({b,t,d,at});
  for(const n of C().notes){const b=C().books.find(x=>x.id===n.bookId);if(b)add(b,['독서 기록',n.to?(n.from&&n.from<n.to?`p.${n.from} – ${n.to}`:`p.${n.to}`):n.chapter,n.min&&N.dur(n.min),n.quotes?.length&&`문장 ${n.quotes.length}개`].filter(Boolean).join(' · '),n.date,n.createdAt)}
  for(const i of C().items)if(i.kind==='quote'){const b=C().books.find(x=>x.id===i.bookId);if(b)add(b,'문장 수집',i.date||'',i.createdAt)}
  for(const f of finishes())add(f.b,`완독${f.b.after?.review?' · 독후감':''}`,f.end,f.b.updatedAt);
  return o.sort((a,b)=>String(b.d).localeCompare(String(a.d))||String(b.at||'').localeCompare(String(a.at||''))).slice(0,6)}
 const when=d=>{const n=diff(ds(),d);return n===0?'오늘':n===1?'어제':short(d)};
 let seq=0;
 async function viewDash(v,top){const my=++seq;await window.archiveBooks.load();if(my!==seq||A()?.area!=='library'||A().sub.library!=='home')return;
  const L=window.archiveLoans,t=ds(),now=new Date(),y=t.slice(0,4),ym=t.slice(0,7),g=goal(),f=finishes(),fy=f.filter(x=>x.end.startsWith(y)).length,fm=f.filter(x=>x.end.startsWith(ym)).length,left=new Date(now.getFullYear(),now.getMonth()+1,0).getDate()-now.getDate()+1;
  const rd=C().books.filter(isReading).sort((a,b)=>pct(b)-pct(a)||String(b.updatedAt).localeCompare(String(a.updatedAt))),q=quote(),qb=q&&C().books.find(b=>b.id===q.bookId),m=days(),yp=g.y?Math.min(100,Math.round(fy/g.y*100)):0;
  const out=L?L.list('out').sort((a,b)=>L.dday(a).n-L.dday(b).n):[],hold=L?L.list('hold'):[],al=[...out.map(b=>({b,c:L.dday(b).c,t:L.dday(b).t,m:b.loan?.due?short(b.loan.due):''})),...hold.map(b=>({b,c:'blue',t:b.loan.holdNo?`예약 ${b.loan.holdNo}번`:'예약',m:b.loan.lib||''}))],act=activity();
  const sx=v.querySelector('.dh-read')?.scrollLeft||0;let grass='';for(let i=62;i>=0;i--){const d=addDays(t,-i),x=m.get(d),lv=level(x);grass+=`<i class="${lv?'l'+lv:''}" title="${short(d)}${x?` · ${[x.min&&window.archiveNotes.dur(x.min),x.pg&&x.pg+'쪽'].filter(Boolean).join(' · ')||'기록 '+x.n+'개'}`:''}"></i>`}
  const mon=[...m.keys()].filter(d=>d.startsWith(ym)).length;
  v.innerHTML=top+`<section class="panel dh">${H(`지금 읽는 책 <em>${rd.length}</em>`,rd.length?'<span>진행률 순 · 표지를 누르면 도서 상세</span>':'')}${rd.length?`<div class="dh-read">${rd.map(b=>`<div class="dh-b"><button type="button" class="ln-cv" data-book-open="${esc(b.id)}" aria-label="${esc(b.title)} 상세 열기">${cover(b,'dh')}</button><div><button type="button" class="ln-t" data-book-open="${esc(b.id)}">${esc(b.title)}</button><small>${esc([b.author,ownName(b.own)].filter(Boolean).join(' · '))}</small>${b.pages?`${bar(pct(b))}<div class="lb-pct"><span>${pct(b)}%</span><span>${b.page||0} / ${b.pages}p</span></div>`:''}<button type="button" class="dh-rec" data-bn="new" data-v="${esc(b.id)}">＋ 오늘 기록</button></div></div>`).join('')}</div>`:`<div class="dh-none"><p>${C().books.length?"읽는 중인 책이 없습니다. 서재에서 책을 골라 첫 기록을 남기면 여기에 나옵니다.":'첫 책을 등록하면 여기에서 진행률을 볼 수 있습니다.'}</p>${C().books.length?go('shelf','나의 서재'):'<button type="button" class="btn primary" data-lbk="add">＋ 도서 추가</button>'}</div>`}</section>
  <div class="dh-3"><section class="panel dh">${H('독서 목표',`<button type="button" class="dh-go" data-dh="goal">목표 바꾸기</button>`)}<div class="dh-goal"><div class="dh-ring" style="--p:${yp}%" role="img" aria-label="올해 ${fy}권 완독, 목표 ${g.y}권"><div><b>${fy}</b><small>/ ${g.y||'–'}권</small></div></div><div><p>${y}년 달성률 <b>${g.y?yp+'%':'목표 없음'}</b></p><p>${now.getMonth()+1}월 <b>${fm}${g.m?` / ${g.m}`:''}권</b></p>${g.m?`${bar(Math.min(100,Math.round(fm/g.m*100)))}<small>${advice(g.m-fm,left)}</small>`:''}</div></div></section>
   <section class="panel dh">${H('대출 알림',go('loans','대출 관리'))}${al.length?al.slice(0,4).map(a=>`<button type="button" class="lb-row" data-book-open="${esc(a.b.id)}"><span class="lb-dday ${a.c}">${a.t}</span><span class="t">${esc(a.b.title)}</span><span class="m">${esc(a.m)}</span></button>`).join('')+(al.length>4?`<p class="kh">외 ${al.length-4}권</p>`:''):'<p class="none">빌리거나 예약한 책이 없습니다.</p>'}</section>
   <section class="panel dh">${H('오늘의 문장',go('knowledge','지식 보관함'))}${q?`<button type="button" class="dh-q" ${qb?`data-book-open="${esc(qb.id)}"`:'data-area="library/knowledge"'}><span>“${esc(q.text)}”</span><small>${esc([qb?.title||q.bookTitle||'직접 추가',q.page&&'p.'+q.page].filter(Boolean).join(' · '))}</small></button>`:'<p class="none">독서 노트에 문장을 적으면 매일 하나씩 보여 줍니다.</p>'}</section></div>
  <div class="dh-2"><section class="panel dh">${H('최근 활동','<span>독서 기록 · 문장 · 완독</span>')}${act.map(a=>`<button type="button" class="lb-row" data-book-open="${esc(a.b.id)}"><span class="lb-dot" style="background:${colorOf(a.b)[0]}"></span><span class="t"><b>${esc(a.b.title)}</b> · ${esc(a.t)}</span><span class="m">${when(a.d)}</span></button>`).join('')||'<p class="none">아직 활동이 없습니다.</p>'}</section>
   <div class="dh-s"><section class="panel dh">${H('독서 캘린더','<span>최근 9주</span>')}<div class="lb-grass" role="img" aria-label="최근 63일 가운데 ${[...m.keys()].filter(d=>diff(t,d)>=0&&diff(t,d)<63).length}일 읽음">${grass}</div><p class="kh">연속 독서 <b>${streak(m)}일</b> · 이번 달 ${mon}일 읽음</p></section>
    <section class="panel dh">${H('빠른 메뉴','')}<div class="dh-quick"><button type="button" data-lbk="add">＋ 도서 추가</button><button type="button" data-dh="note">＋ 독서 기록</button><button type="button" data-kn="new" data-kind="quote" data-v="">＋ 문장 수집</button></div></section></div></div>`;
  window.archiveLib?.centerTab?.(v);const r=v.querySelector('.dh-read');if(r)r.scrollLeft=sx}
 function goalSheet(){const g=goal(),s=sheet('독서 목표','small'),w=s.w,I=(k,l,v)=>`<div class="plan-field"><label for="dh-${k}">${l}</label><input id="dh-${k}" inputmode="numeric" maxlength="3" autocomplete="off" value="${v}"></div>`;
  w.innerHTML=`<form class="lb-spanel"><div class="lb-h2"><b>독서 목표</b></div><div class="lb-two">${I('y','1년에 (권)',g.y)}${I('m','한 달에 (권)',g.m)}</div><p class="kh">0으로 두면 목표를 표시하지 않습니다.</p><div class="lb-sfoot"><button type="button" class="btn" data-x>취소</button><button type="submit" class="btn primary">저장</button></div></form>`;
  w.addEventListener('click',e=>{if(e.target===w||e.target.closest('[data-x]'))s.close()});w.addEventListener('keydown',e=>{if(e.key==='Escape'){e.stopPropagation();s.close()}});
  w.querySelector('form').addEventListener('submit',async e=>{e.preventDefault();const y=w.querySelector('#dh-y').value.trim(),m=w.querySelector('#dh-m').value.trim();if(!/^\d+$/.test(y)||!/^\d+$/.test(m)){toast('권수를 숫자로 적어 주세요.');return}if(await B.setting({goalY:num(y),goalM:num(m)})){s.close();toast('목표를 저장했습니다.');refresh()}})}
 document.addEventListener('click',e=>{const t=e.target.closest?.('[data-dh]');if(!t)return;if(t.dataset.dh==='goal')goalSheet();else window.archiveNotes?.sheet({})});
 window.archiveDash={viewDash,finishes,days,level,streak,goal};
})();
