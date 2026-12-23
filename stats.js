/* stats-20261223: Library 6단계 — 독서 통계 (저장하는 값 없음, 모두 도서 · 노트 · 지식 보관함에서 계산) */
(()=>{
 const B=window.archiveBooks?.api;if(window.SCRAP_GUEST_MODE||!B||window.archiveStats)return;
 const {esc,ds,short,addDays,diff,C}=B;const A=()=>window.archiveArea,N=()=>window.archiveNotes,D=()=>window.archiveDash;const pad=n=>String(n).padStart(2,'0');
 const P=[['day','일간'],['week','주간'],['month','월간'],['year','연간'],['all','누적']];
 const COLOR=['#1E50E6','#7C4DDB','#E24C7A','#1F9E78','#F08A3A','#9AA6BF'];
 const ui={p:'year',at:''};let seq=0;
 const wd=s=>{const [y,m,d]=s.split('-').map(Number);return new Date(y,m-1,d).getDay()};
 /* 기간: [처음, 끝, 이름] */
 function range(p,at){if(p==='day')return [at,at,at===ds()?'오늘':short(at)];if(p==='week'){const a=addDays(at,-wd(at)),b=addDays(a,6);return [a,b,`${short(a)} ~ ${short(b)}`]}
  const [y,m]=at.split('-').map(Number);if(p==='month')return [`${y}-${pad(m)}-01`,`${y}-${pad(m)}-${pad(new Date(y,m,0).getDate())}`,`${y}년 ${m}월`];if(p==='year')return [`${y}-01-01`,`${y}-12-31`,`${y}년`];return ['0000-01-01','9999-12-31','전체 기간']}
 function step(p,at,n){if(p==='day')return addDays(at,n);if(p==='week')return addDays(at,7*n);const [y,m]=at.split('-').map(Number),d=p==='month'?new Date(y,m-1+n,1):new Date(y+n,0,1);return ds(d)}
 const longest=l=>{let best=0,cur=0,prev='';for(const d of [...l].sort()){cur=prev&&diff(d,prev)===1?cur+1:1;best=Math.max(best,cur);prev=d}return best};
 const sum=(l,f)=>l.reduce((a,x)=>a+f(x),0);
 const top=m=>[...m.entries()].sort((a,b)=>b[1]-a[1]||String(a[0]).localeCompare(String(b[0]),'ko'));
 const count=(l,f)=>{const m=new Map();for(const x of l)for(const k of [f(x)].flat())if(k)m.set(k,(m.get(k)||0)+1);return m};
 /* 한 기간의 값 모으기 */
 function collect(a,b){const inR=d=>!!d&&d>=a&&d<=b,notes=C().notes.filter(n=>inR(n.date)),fin=D().finishes().filter(f=>inR(f.end)),ids=new Set([...notes.map(n=>n.bookId),...fin.map(f=>f.b.id),...C().books.filter(x=>inR(x.start)).map(x=>x.id)]),books=C().books.filter(x=>ids.has(x.id)&&x.status!=='want'),days=new Set(notes.map(n=>n.date)),K=k=>(window.archiveKnow?.items(k)||[]).filter(i=>inR(i.date));
  const done=books.filter(x=>x.status==='done'||fin.some(f=>f.b.id===x.id)).length,rated=books.filter(x=>x.ev?.rating);
  return {notes,fin,books,days,min:sum(notes,n=>n.min||0),pg:sum(notes,N().pagesOf),streak:longest(days),quotes:K('quote'),ideas:K('idea'),acts:K('act').filter(i=>i.status==='done'),rate:rated.length?(sum(rated,x=>x.ev.rating)/rated.length).toFixed(1):'–',done:books.length?Math.round(done/books.length*100)+'%':'–',stop:books.length?Math.round(books.filter(x=>x.status==='stop').length/books.length*100)+'%':'–',author:top(count(books,x=>x.author))[0]}}
 /* 막대: [이름, 값] */
 function bars(p,a,b,d){const useMin=d.min>0,val=l=>useMin?sum(l,n=>n.min||0):sum(l,N().pagesOf),unit=useMin?'분':'쪽';
  if(p==='year'){const y=a.slice(0,4);return {t:'월별 완독',s:`${y}년 · 권`,u:'권',l:Array.from({length:12},(_,i)=>[`${i+1}월`,d.fin.filter(f=>f.end.startsWith(`${y}-${pad(i+1)}`)).length])}}
  if(p==='all'){const ys=d.fin.map(f=>+f.end.slice(0,4)),z=new Date().getFullYear(),s=Math.min(z,...ys);return {t:'연도별 완독',s:'권',u:'권',l:Array.from({length:z-s+1},(_,i)=>[`${s+i}`,ys.filter(x=>x===s+i).length]).slice(-12)}}
  if(p==='month'){const n=+b.slice(8);return {t:useMin?'날짜별 독서 시간':'날짜별 읽은 쪽',s:unit,u:unit,thin:true,l:Array.from({length:n},(_,i)=>{const k=a.slice(0,8)+pad(i+1);return [(i+1)%5===0||i===0?String(i+1):'',val(d.notes.filter(x=>x.date===k)),`${i+1}일`]})}}
  if(p==='week')return {t:useMin?'요일별 독서 시간':'요일별 읽은 쪽',s:unit,u:unit,l:'일월화수목금토'.split('').map((w,i)=>[w,val(d.notes.filter(x=>x.date===addDays(a,i)))])};
  const m=new Map();for(const n of d.notes){const t=C().books.find(x=>x.id===n.bookId)?.title||n.bookTitle||'책';m.set(t,(m.get(t)||0)+val([n]))}return {t:useMin?'책별 독서 시간':'책별 읽은 쪽',s:unit,u:unit,row:true,l:top(m)}}
 function barHtml(x){const mx=Math.max(1,...x.l.map(i=>i[1]));if(!x.l.some(i=>i[1]))return '<p class="none st-no">이 기간에는 기록이 없습니다.</p>';
  if(x.row)return `<div class="st-rows">${x.l.map(([n,v])=>`<div><span>${esc(n)}</span><b>${v}${x.u}</b><i><u style="width:${v/mx*100}%"></u></i></div>`).join('')}</div>`;
  return `<div class="st-bars${x.thin?' thin':''}" role="img" aria-label="${esc(x.t)}: ${x.l.filter(i=>i[1]).map(i=>`${i[2]||i[0]} ${i[1]}${x.u}`).join(', ')}">${x.l.map(([n,v,f])=>`<div title="${esc(f||n)} · ${v}${x.u}">${x.thin||!v?'':`<b>${v}</b>`}<span style="height:${v?Math.max(4,v/mx*110):0}px"></span><em>${esc(n)}</em></div>`).join('')}</div>`}
 function donut(d){const byFin=d.fin.length>0,src=byFin?d.fin.map(f=>f.b):d.books,l=top(count(src,x=>x.cat||'미분류'));if(!l.length)return ['완독 기준','<p class="none st-no">이 기간에는 기록이 없습니다.</p>'];
  const t=src.length,s=l.length>6?[...l.slice(0,5),['그 밖',sum(l.slice(5),x=>x[1])]]:l;let p=0;const g=s.map(([,v],i)=>{const a=p;p+=v/t*100;return `${COLOR[i]} ${a}% ${p}%`}).join(',');
  return [byFin?'완독 기준':'기록한 책 기준',`<div class="st-dn"><div class="st-d" style="background:conic-gradient(${g})"><div><b>${t}</b><small>권</small></div></div><div class="st-lg">${s.map(([n,v],i)=>`<div><i style="background:${COLOR[i]}"></i><span>${esc(n)}</span><b>${Math.round(v/t*100)}%</b></div>`).join('')}</div></div>`]}
 function grass(){const m=D().days(),t=ds(),s=addDays(t,-wd(t)-51*7);let h='',n=0;for(let i=0;i<364;i++){const d=addDays(s,i),x=m.get(d),lv=D().level(x);if(d>t){h+='<i class="fu"></i>';continue}if(x)n++;h+=`<i class="${lv?'l'+lv:''}" title="${short(d)}${x?` · ${[x.min&&N().dur(x.min),x.pg&&x.pg+'쪽'].filter(Boolean).join(' · ')||'기록 '+x.n+'개'}`:''}"></i>`}return `<div class="lb-grass st-g" role="img" aria-label="최근 52주 가운데 ${n}일 읽음">${h}</div>`}
 /* 연간 결산 */
 function wrap(y){const d=collect(`${y}-01-01`,`${y}-12-31`),b=collect(`${y-1}-01-01`,`${y-1}-12-31`),time=id=>sum(d.notes.filter(n=>n.bookId===id),n=>n.min||0),best=[...new Set(d.fin.map(f=>f.b))].sort((p,q)=>(q.ev?.rating||0)-(p.ev?.rating||0)||time(q.id)-time(p.id))[0],q=d.quotes.find(i=>i.fav)||d.quotes[0],
   tags=top(count([...d.books,...d.notes],x=>x.tags||[])).slice(0,3).map(x=>x[0]),cat=top(count(d.fin.length?d.fin.map(f=>f.b):d.books,x=>x.cat))[0],act=d.acts[0],g=d.fin.length-b.fin.length;
  const r=[['올해의 책',best?.title],['올해의 문장',q&&`“${q.text}”`],['올해의 키워드',tags.join(' · ')],['가장 많이 읽은 분야',cat?.[0]],['가장 유용했던 지식',act?.text],['올해의 성장 기록',b.fin.length?`완독 ${d.fin.length}권 · 지난해보다 ${g>0?`${g}권 늘었습니다`:g<0?`${-g}권 줄었습니다`:'그대로입니다'}`:d.fin.length?`완독 ${d.fin.length}권`:'']];
  const end=`${y}-12-31`<=ds();return `<section class="panel dh st-w"><div class="lb-h2"><b>${y} 연간 결산</b><span>${end?'완성':'진행 중 · 12월 31일 완성'}</span></div><div class="st-kv">${r.map(([k,v])=>`<div>${k} <b>${v?esc(v):'<i>아직 없음</i>'}</b></div>`).join('')}</div></section>`}
 async function viewStats(v,head){const my=++seq;await window.archiveBooks.load();if(my!==seq||A()?.area!=='library'||A().sub.library!=='stats')return;const t=ds();if(!ui.at||ui.at>t)ui.at=t;
  const [a,b,nm]=range(ui.p,ui.at),d=collect(a,b),x=bars(ui.p,a,b,d),[ds2,dh]=donut(d),now=range(ui.p,t)[0]===a,kv=l=>`<div class="st-kv">${l.map(([k,q])=>`<div>${k} <b>${q}</b></div>`).join('')}</div>`,H=(p,s='')=>`<div class="lb-h2"><b>${p}</b><span>${s}</span></div>`,w={day:'오늘',week:'이번 주',month:'이번 달',year:'올해',all:''}[ui.p];
  v.innerHTML=head+`<div class="area-seg st-p" role="tablist" aria-label="기간">${P.map(([k,n])=>`<button type="button" role="tab" data-st="p" data-v="${k}" class="${ui.p===k?'on':''}" aria-selected="${ui.p===k}">${n}</button>`).join('')}</div>
   ${ui.p==='all'?'':`<div class="st-nav"><button type="button" data-st="go" data-v="-1" aria-label="이전 기간">‹</button><b>${nm}</b><button type="button" data-st="go" data-v="1" aria-label="다음 기간"${now?' disabled':''}>›</button>${now?'':`<button type="button" class="now" data-st="now">${w}</button>`}</div>`}
   <div class="lb-stat st-s"><div><small>완독한 책</small><b>${d.fin.length}권</b></div><div><small>독서 시간</small><b>${N().dur(d.min)}</b></div><div><small>읽은 페이지</small><b>${d.pg.toLocaleString('ko-KR')}쪽</b></div><div><small>독서 일수</small><b>${d.days.size}일</b></div><div><small>최장 연속 독서</small><b>${d.streak}일</b></div></div>
   <div class="dh-2 st-2"><section class="panel dh">${H(x.t,x.s)}${barHtml(x)}</section><section class="panel dh">${H('분야별 비율',ds2)}${dh}</section></div>
   <section class="panel dh st-gw">${H('독서 잔디','<i class="pc">최근 52주</i><i class="mo">최근 26주</i>')}${grass()}</section>
   <div class="dh-3 st-3"><section class="panel dh">${H('도서 분석',esc(nm))}${kv([['평균 평점',d.rate],['완독률',d.done],['중단률',d.stop],['가장 많이 읽은 저자',d.author?`${esc(d.author[0])} (${d.author[1]}권)`:'–']])}</section><section class="panel dh">${H('지식 축적',esc(nm))}${kv([['수집 문장',d.quotes.length],['작성한 노트',d.notes.length],['발견한 아이디어',d.ideas.length],['실천 완료',d.acts.length]])}</section>${wrap(+(ui.p==='year'?a:t).slice(0,4))}</div>`;
  window.archiveLib?.centerTab?.(v)}
 document.addEventListener('click',e=>{const t=e.target.closest?.('[data-st]');if(!t)return;const k=t.dataset.st;if(k==='p')ui.p=t.dataset.v;else if(k==='go')ui.at=step(ui.p,ui.at,+t.dataset.v);else if(k==='now')ui.at=ds();else return;B.refresh()});
 window.archiveStats={viewStats,collect};
})();
