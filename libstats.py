# Library 6단계(통계 · 설정 · 보기) 적용 스크립트 — 저장소 맨 위 폴더에서: python3 libstats.py
# 고치는 파일: library.js, books.js, notes.js, know.js, dash.js, index.html / 새 파일: shelfviews.js, stats.js, libset.js, stats.css
import hashlib, os, sys
md = lambda b: hashlib.md5(b).hexdigest()
BEFORE = {'library.js': 'adbdefd58fcbf880eb9faf40bbfba248', 'notes.js': '227e01c079c372f3f2160c1836b1a5ad', 'dash.js': '312d5a445a057ac962865dbdd88f3c5c', 'know.js': '330da35615dc6daf7f45965bc3c1ac83', 'books.js': '0d8cef5ed9f90b5f6d3b7e04aeb97c41', 'index.html': '2f63d57c4a0c4622ac56a79003f5c129'}
AFTER = {'library.js': 'c2bbd02663eb715f1a60fb378028cf34', 'notes.js': '188a159c5af9626cd09578eb47abf3e4', 'dash.js': '027971582469ab0f5b9ec0603204772d', 'know.js': '75b5486802ea1c02e0c988aa1763fbac', 'books.js': '6c52119950650ed04bf398fbfa75456b', 'index.html': '782bfc672e8796271feb584dd9ee7afb', 'shelfviews.js': '313f9ac9092777a340c9d01973766c4f', 'stats.js': '3be7aafe4d0f727c40617cc70b8a5838', 'libset.js': 'ab54224f33447c9c9f8a263b0628ce1f', 'stats.css': '8ba98f7577286d163fc12b9e6beb6fda'}
EDITS = [('library.js', "  if(T[0]==='home'&&window.archiveDash)", "  if(T[0]==='stats'&&window.archiveStats)return window.archiveStats.viewStats(v,top);\n  if(T[0]==='home'&&window.archiveDash)"), ('library.js', 'if(g){openSettings(g);return}', 'if(g){if(window.archiveLibSet)window.archiveLibSet.open();else openSettings(g);return}'), ('notes.js', 'window.archiveNotes={plain,', 'window.archiveNotes={fields:FIELD,custom,pagesOf,plain,'), ('notes.js', ' const book=id=>C().books.find(b=>b.id===id);', ' /* 읽은 쪽수: 시작 쪽이 없으면 저장 전 쪽수부터 */\n const pagesOf=n=>{const s=n.from||n.prev||0;return n.to>s?n.to-s:0};\n const book=id=>C().books.find(b=>b.id===id);'), ('dash.js', 'd.pg+=n.to&&n.from&&n.to>n.from?n.to-n.from:0;', 'd.pg+=window.archiveNotes.pagesOf(n);'), ('know.js', 'window.archiveKnow={viewKnow,', 'window.archiveKnow={view,viewKnow,'), ('books.js', "return localStorage.getItem(VK)==='list'?'list':'grid'}", "const k=localStorage.getItem(VK);return VIEWS.some(v=>v[0]===k)?k:'grid'}"), ('books.js', "${ui.view==='list'?`<div", "${window.archiveShelf?.[ui.view]?window.archiveShelf[ui.view](l):ui.view==='list'?`<div"), ('books.js', 'class="${ui.view===k?\'on\':\'\'}${i>1?\' off\':\'\'}"${i>1?\' aria-disabled="true"\':` aria-pressed="${ui.view===k}"`}>', 'class="${ui.view===k?\'on\':\'\'}" aria-pressed="${ui.view===k}">'), ('books.js', 'VIEWS.map(([k,nm],i)=>', 'VIEWS.map(([k,nm])=>'), ('books.js', "if(x.getAttribute('aria-disabled')){toast('책장 · 테이블 · 캘린더 보기는 6단계에서 열립니다.');return}", ''), ('books.js', 'api:{linkList,', 'drawList,setView:v=>{if(VIEWS.some(x=>x[0]===v))ui.view=v},api:{stName,stars,cats,CATS,COLS,askName,addCat,newCol,linkList,'), ('index.html', '<script src="./library.js?v=loans-20261223"></script>', '<script src="./library.js?v=stats-20261223"></script>'), ('index.html', '<script src="./books.js?v=loans-20261223"></script>', '<script src="./books.js?v=stats-20261223"></script>'), ('index.html', '<script src="./notes.js?v=loans-20261223"></script>', '<script src="./notes.js?v=stats-20261223"></script>'), ('index.html', '<script src="./know.js?v=know-20261223"></script>', '<script src="./know.js?v=stats-20261223"></script>'), ('index.html', '<script src="./dash.js?v=loans-20261223"></script>', '<script src="./dash.js?v=stats-20261223"></script><link rel="stylesheet" href="./stats.css?v=stats-20261223"><script src="./shelfviews.js?v=stats-20261223"></script><script src="./stats.js?v=stats-20261223"></script><script src="./libset.js?v=stats-20261223"></script>')]
NEW = {'shelfviews.js': r'''/* stats-20261223: 나의 서재 보기 3가지 — 책장 · 테이블 · 캘린더 (그리드 · 리스트는 books.js) */
(()=>{
 const B=window.archiveBooks?.api;if(window.SCRAP_GUEST_MODE||!B||window.archiveShelf)return;
 const {esc,ds,short,colorOf,pct,ownName,stName,stars}=B;const pad=n=>String(n).padStart(2,'0');
 const KEY='archive-shelf-table';const ui={cols:['author','status','pct','own'],sort:'',dir:1,ym:''};
 try{const s=JSON.parse(localStorage.getItem(KEY)||'{}');if(Array.isArray(s.cols))ui.cols=s.cols;ui.sort=String(s.sort||'');ui.dir=s.dir===-1?-1:1}catch{}
 const save=()=>{try{localStorage.setItem(KEY,JSON.stringify({cols:ui.cols,sort:ui.sort,dir:ui.dir}))}catch{}};
 const refresh=()=>window.archiveBooks.drawList();
 /* 책장: 쪽수가 많을수록 두꺼운 책등 */
 const shelf=l=>`<div class="sv-shelf">${l.map(b=>{const h=[...String(b.id)].reduce((a,c)=>(a*31+c.charCodeAt(0))>>>0,7),w=b.pages?Math.round(Math.min(58,Math.max(32,26+b.pages/14))):38;return `<div class="sv-slot"><button type="button" class="sv-sp" data-book-open="${esc(b.id)}" style="width:${w}px;height:${150+h%44}px;background:linear-gradient(90deg,${colorOf(b)[0]},${colorOf(b)[1]})" title="${esc(b.title)}"><span>${esc(b.title)}</span></button></div>`}).join('')}</div>`;
 /* 테이블 */
 const COL={author:['저자',b=>b.author||'',b=>esc(b.author||'')],status:['상태',b=>['read','again','want','hold','done','stop'].indexOf(b.status),b=>`<span class="lb-badge ${esc(b.status)}">${stName(b.status)}</span>`],pct:['진행률',b=>pct(b),b=>pct(b)+'%'],own:['보유',b=>ownName(b.own),b=>ownName(b.own)],cat:['카테고리',b=>b.cat||'',b=>esc(b.cat||'')],rating:['평점',b=>b.ev?.rating||0,b=>stars(b.ev?.rating||0)],pages:['쪽수',b=>b.pages||0,b=>b.pages||''],start:['시작일',b=>b.start||'',b=>short(b.start)],end:['완독일',b=>b.end||'',b=>short(b.end)],publisher:['출판사',b=>b.publisher||'',b=>esc(b.publisher||'')]};
 function table(l){const cs=Object.keys(COL).filter(k=>ui.cols.includes(k)),val=ui.sort==='title'?b=>b.title:COL[ui.sort]?.[1];
  if(val)l=[...l].sort((a,b)=>{const x=val(a),y=val(b),e=v=>v===''||v===0&&ui.sort!=='status';if(e(x)!==e(y))return e(x)?1:-1;return (typeof x==='number'?x-y:String(x).localeCompare(String(y),'ko'))*ui.dir});
  const th=(k,n)=>`<th scope="col" aria-sort="${ui.sort===k?(ui.dir>0?'ascending':'descending'):'none'}"><button type="button" data-sv="sort" data-v="${k}">${n}${ui.sort===k?(ui.dir>0?' ▲':' ▼'):''}</button></th>`;
  return `<details class="sv-cols"${ui.open?' open':''}><summary>열 고르기</summary><div class="plan-chips">${Object.entries(COL).map(([k,c])=>`<button type="button" data-sv="col" data-v="${k}" class="${ui.cols.includes(k)?'on':''}" aria-pressed="${ui.cols.includes(k)}">${c[0]}</button>`).join('')}</div></details>
   <div class="panel sv-tw" tabindex="0" role="group" aria-label="도서 표"><table class="sv-t"><thead><tr>${th('title','제목')}${cs.map(k=>th(k,COL[k][0])).join('')}</tr></thead><tbody>${l.map(b=>`<tr><th scope="row"><button type="button" data-book-open="${esc(b.id)}">${esc(b.title)}</button></th>${cs.map(k=>`<td>${COL[k][2](b)}</td>`).join('')}</tr>`).join('')}</tbody></table></div>`}
 /* 캘린더: 시작한 날 · 완독한 날 */
 function cal(l){const t=ds(),ym=ui.ym||t.slice(0,7),[y,m]=ym.split('-').map(Number),n=new Date(y,m,0).getDate(),f=new Date(y,m-1,1).getDay(),ev=new Map(),all=[];
  const add=(d,b,k)=>{if(!d?.startsWith(ym))return;const o={d,b,k};all.push(o);if(!ev.has(d))ev.set(d,[]);ev.get(d).push(o)};
  for(const b of l){for(const r of b.reads||[]){add(r.start,b,'시작');add(r.end,b,'완독')}add(b.start,b,'시작');if(b.status==='done')add(b.end,b,'완독')}
  const tag=o=>`<button type="button" data-book-open="${esc(o.b.id)}" class="${o.k==='완독'?'dn':''}"${o.k==='완독'?` style="background:${colorOf(o.b)[1]}"`:''} title="${o.k} · ${esc(o.b.title)}">${o.k} · ${esc(o.b.title)}</button>`;
  let c='';for(let i=0;i<f;i++)c+='<i class="e"></i>';for(let i=1;i<=n;i++){const d=`${ym}-${pad(i)}`,x=ev.get(d)||[];c+=`<i class="${d===t?'td':''}"><span>${i}</span>${x.slice(0,2).map(tag).join('')}${x.length>2?`<small>+${x.length-2}</small>`:''}</i>`}
  all.sort((a,b)=>a.d.localeCompare(b.d));
  return `<div class="panel sv-cal"><div class="sv-ch"><button type="button" data-sv="mon" data-v="-1" aria-label="이전 달">‹</button><b>${y}년 ${m}월</b><button type="button" data-sv="mon" data-v="1" aria-label="다음 달">›</button>${ym===t.slice(0,7)?'':'<button type="button" class="now" data-sv="mon" data-v="0">이번 달</button>'}<span>시작 · 완독</span></div><div class="sv-cg">${'일월화수목금토'.split('').map(x=>`<em>${x}</em>`).join('')}${c}</div>
   <div class="sv-cl">${all.map(o=>`<div><small>${short(o.d)}</small>${tag(o)}</div>`).join('')||'<p class="none">이 달에 시작하거나 완독한 책이 없습니다.</p>'}</div></div>`}
 document.addEventListener('click',e=>{const t=e.target.closest?.('[data-sv]');if(!t)return;const k=t.dataset.sv,v=t.dataset.v;ui.open=!!document.querySelector('.sv-cols[open]');
  if(k==='sort'){if(ui.sort===v){if(ui.dir===1)ui.dir=-1;else{ui.sort='';ui.dir=1}}else{ui.sort=v;ui.dir=1}save()}
  if(k==='col'){ui.cols=ui.cols.includes(v)?ui.cols.filter(x=>x!==v):[...ui.cols,v];save()}
  if(k==='mon'){if(v==='0')ui.ym='';else{const [y,m]=(ui.ym||ds().slice(0,7)).split('-').map(Number),d=new Date(y,m-1+Number(v),1);ui.ym=`${d.getFullYear()}-${pad(d.getMonth()+1)}`}}
  const x=document.querySelector('.sv-tw')?.scrollLeft||0;refresh();const w=document.querySelector('.sv-tw');if(w)w.scrollLeft=x;document.querySelector(`[data-sv="${k}"][data-v="${v}"]`)?.focus({preventScroll:true})});
 window.archiveShelf={shelf,table,cal};
})();
''', 'stats.js': r'''/* stats-20261223: Library 6단계 — 독서 통계 (저장하는 값 없음, 모두 도서 · 노트 · 지식 보관함에서 계산) */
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
''', 'libset.js': r'''/* stats-20261223: Library 6단계 — 독서 설정
   - 여러 기기에 함께 적용(lib-settings): 목표 · 반납 알림 · Custom 항목 · 분류 / 이 기기에만: 기본 보기 · 기본 작성 방식
   - 내보내기: JSON(보관용 원본) · Markdown(읽기용) · PDF(인쇄 창) */
(()=>{
 const B=window.archiveBooks?.api;if(window.SCRAP_GUEST_MODE||!B||window.archiveLibSet)return;
 const {esc,uid,ds,short,num,norm,toast,put,sheet,refresh,C,cats,CATS,COLS,stName,ownName,pct,askName,addCat,newCol}=B;
 const VIEW=[['grid','그리드'],['list','리스트'],['shelf','책장'],['table','테이블'],['cal','캘린더']],MODE=[['quick','Quick'],['basic','Basic'],['detail','Detail'],['custom','Custom']];
 const ls={get:(k,d)=>{try{return localStorage.getItem(k)||d}catch{return d}},set:(k,v)=>{try{localStorage.setItem(k,v)}catch{}}};
 const tags=()=>{const m=new Map();for(const b of C().books)for(const t of b.tags||[])m.set(t,(m.get(t)||0)+1);return [...m].sort((a,b)=>b[1]-a[1]||a[0].localeCompare(b[0],'ko'))};
 let S=null;
 async function open(){if(S)return;await window.archiveBooks.load();if(S)return;const s=sheet('독서 설정');S=s;const w=s.w;let page='main',d=null,base='',busy=false;
  const FS=window.archiveNotes?.fields||[];const init=()=>{const g=window.archiveDash?.goal()||{y:24,m:3},a=C().set?.loanAlert;d={y:g.y,m:g.m,al:Number.isInteger(a)?a:3,view:ls.get('archive-shelf-view','grid'),mode:ls.get('archive-note-mode','basic'),f:[...(window.archiveNotes?.custom()||[])]};base=JSON.stringify(d)};init();
  const keep=()=>w.querySelectorAll('[data-v0]').forEach(i=>d[i.dataset.v0]=i.dataset.v0==='al'?+i.value:i.value);
  const dirty=()=>{keep();return JSON.stringify({...d,y:+d.y,m:+d.m})!==base};
  const close=()=>{s.close();S=null},safe=()=>{if(page==='main'&&dirty()&&!confirm('저장하지 않은 설정이 있습니다. 닫을까요?'))return;close()};
  const sel=(k,l)=>`<select data-v0="${k}" id="ls-${k}">${l.map(([v,n])=>`<option value="${v}"${String(d[k])===String(v)?' selected':''}>${n}</option>`).join('')}</select>`,row=(k,n,c)=>`<div class="ls-r"><label for="ls-${k}">${n}</label>${c}</div>`,inp=k=>`<span><input id="ls-${k}" data-v0="${k}" inputmode="numeric" maxlength="3" autocomplete="off" value="${esc(d[k])}"> 권</span>`;
  const main=()=>`<div class="lb-stop"><button type="button" class="memo-x" data-g="close" aria-label="닫기">✕</button><b>독서 설정</b><span></span></div>
   <section class="ls"><h4>분류 관리</h4><div class="plan-chips"><button type="button" data-g="pg" data-v="cat">카테고리 ${cats().length} ›</button><button type="button" data-g="pg" data-v="col">컬렉션 ${COLS.length+C().cols.length} ›</button><button type="button" data-g="pg" data-v="tag">키워드 ${tags().length} ›</button></div></section>
   <section class="ls"><h4>기록과 화면</h4>${row('mode','기본 작성 방식 <small>이 기기</small>',sel('mode',MODE))}${row('view','서재 기본 보기 <small>이 기기</small>',sel('view',VIEW))}<div class="ls-c"><span>Custom에서 적을 항목</span><div class="plan-chips">${FS.map(([k,n])=>`<button type="button" data-g="f" data-v="${k}" class="${d.f.includes(k)?'on':''}" aria-pressed="${d.f.includes(k)}">${n}</button>`).join('')}</div></div></section>
   <section class="ls"><h4>목표와 알림</h4>${row('y','연간 목표',inp('y'))}${row('m','월간 목표',inp('m'))}${row('al','대출 반납 알림',sel('al',[[0,'당일부터'],[1,'1일 전부터'],[3,'3일 전부터'],[5,'5일 전부터'],[7,'7일 전부터']]))}<p class="kh">알림은 독서 홈과 대출 관리 화면에 색으로 표시됩니다.</p></section>
   <section class="ls"><h4>공개 범위</h4><div class="plan-chips"><button type="button" class="on" aria-pressed="true">나만 보기</button></div><p class="kh">Library 기록은 게스트 화면에 나오지 않습니다. 링크 공유와 게스트 공개는 아직 만들지 않았습니다.</p></section>
   <section class="ls"><h4>데이터 내보내기</h4><div class="plan-chips"><button type="button" data-g="ex" data-v="json">⬇ JSON</button><button type="button" data-g="ex" data-v="md">⬇ Markdown</button><button type="button" data-g="ex" data-v="pdf">⬇ PDF</button></div><p class="kh">JSON은 사진까지 담은 보관용, Markdown과 PDF는 읽기용입니다. 되돌리기(복원)에는 오른쪽 위 메뉴의 전체 백업을 써 주세요.</p></section>
   <div class="lb-sfoot"><button type="button" class="btn" data-g="close">닫기</button><button type="button" class="btn primary" data-g="save">저장</button></div>`;
  const T={cat:'카테고리',col:'컬렉션',tag:'키워드'};
  const list=()=>{const n=(k,v)=>k==='cat'?C().books.filter(b=>b.cat===v).length:C().books.filter(b=>(b.cols||[]).includes(v)).length;
   const l=page==='cat'?cats().map(c=>({id:c,n:c,c:n('cat',c),fix:!!CATS[c]})):page==='col'?[...COLS.map(c=>({id:c.id,n:`${c.emoji} ${c.name}`,c:n('col',c.id),fix:true})),...C().cols.map(c=>({id:c.id,n:`${c.emoji||'📁'} ${c.name}`,c:n('col',c.id)}))]:tags().map(([t,c])=>({id:t,n:'#'+t,c}));
   return `<div class="lb-stop"><button type="button" class="memo-x" data-g="pg" data-v="main" aria-label="설정으로 돌아가기">‹</button><b>${T[page]} 관리</b><span></span></div>${page==='tag'?'<p class="kh">이름을 이미 있는 키워드로 바꾸면 하나로 합쳐집니다.</p>':''}<div class="ls-l">${l.map(x=>`<div><b>${esc(x.n)}</b><small>${x.c}권</small>${x.fix?'<em>기본</em>':`<button type="button" data-g="ren" data-v="${esc(x.id)}">이름 바꾸기</button><button type="button" data-g="del" data-v="${esc(x.id)}">삭제</button>`}</div>`).join('')||'<p class="none">아직 키워드가 없습니다.</p>'}</div>
    <div class="lb-sfoot">${page==='tag'?'':`<button type="button" class="btn primary" data-g="new">＋ 새 ${T[page]}</button>`}<button type="button" class="btn" data-g="pg" data-v="main">설정으로</button></div>`};
  const draw=(top)=>{const y=top?0:w.querySelector('.lb-spanel')?.scrollTop||0;w.innerHTML=`<div class="lb-spanel">${page==='main'?main():list()}</div>`;w.querySelector('.lb-spanel').scrollTop=y;w.focus({preventScroll:true})};draw();
  const books=async(f,g)=>{let ok=true;for(const b of C().books.filter(f)){const n=JSON.parse(JSON.stringify(b));g(n);if(!await put(n))ok=false}return ok};
  async function rename(id){const col=C().cols.find(c=>c.id===id),old=page==='col'?col?.name:id;if(!old)return;const n=await askName(`${T[page]} 이름 바꾸기`,'',old);if(!n||n===old)return;
   if(page==='tag'){const v=n.replace(/^#+/,'').replace(/,/g,' ').trim();if(!v)return;await books(b=>(b.tags||[]).includes(old),b=>b.tags=[...new Set(b.tags.map(t=>t===old?v:t))]);return}
   if(page==='cat'?cats().includes(n):[...COLS,...C().cols].some(c=>c.name===n)){toast(`같은 이름의 ${T[page]}가 있습니다.`.replace('컬렉션가','컬렉션이'));return}
   if(page==='col'){await put({...col,name:n,title:n});return}if(await B.setting({cats:C().set.cats.map(c=>c===old?n:c)}))await books(b=>b.cat===old,b=>b.cat=n)}
  async function remove(id){const col=C().cols.find(c=>c.id===id),nm=page==='col'?col?.name:id;if(!confirm(`${T[page]} '${nm}'을(를) 삭제할까요?\n책은 그대로 남고 이 ${T[page]}만 빠집니다.`))return;
   if(page==='tag')await books(b=>(b.tags||[]).includes(id),b=>b.tags=b.tags.filter(t=>t!==id));else if(page==='col')await put({...col,deletedAt:new Date().toISOString()});else if(await B.setting({cats:C().set.cats.filter(c=>c!==id)}))await books(b=>b.cat===id,b=>b.cat='')}
  w.addEventListener('keydown',e=>{if(e.key==='Escape'){e.stopPropagation();if(page==='main')safe();else{page='main';draw(true)}}});
  w.addEventListener('click',async e=>{const t=e.target.closest('[data-g]');if(!t||busy)return;const k=t.dataset.g,v=t.dataset.v;busy=true;try{
   if(k==='close')safe();else if(k==='pg'){if(page==='main')keep();page=v;draw(true)}
   else if(k==='f'){keep();d.f=d.f.includes(v)?d.f.filter(x=>x!==v):FS.map(x=>x[0]).filter(x=>x===v||d.f.includes(x));draw();w.querySelector(`[data-g=f][data-v="${v}"]`)?.focus({preventScroll:true})}
   else if(['ren','del','new'].includes(k)){if(k==='ren')await rename(v);else if(k==='del')await remove(v);else if(page==='cat'){const n=await askName('새 카테고리','예: 여행');if(n)await addCat(n)}else await newCol();await window.archiveBooks.load();draw();refresh()}
   else if(k==='ex')await exportAs(v);
   else if(k==='save'){keep();if(!/^\d+$/.test(String(d.y).trim())||!/^\d+$/.test(String(d.m).trim())){toast('목표 권수를 숫자로 적어 주세요.');w.querySelector('#ls-y').focus();return}
    if(!await B.setting({goalY:num(d.y),goalM:num(d.m),loanAlert:d.al,noteFields:d.f}))return;ls.set('archive-shelf-view',d.view);ls.set('archive-note-mode',d.mode);window.archiveBooks.setView(d.view);close();toast('설정을 저장했습니다.');refresh()}}finally{busy=false}})}
 /* ── 내보내기 ── */
 function download(name,text,type){const u=URL.createObjectURL(new Blob([text],{type})),a=document.createElement('a');a.href=u;a.download=name;document.body.append(a);a.click();a.remove();setTimeout(()=>URL.revokeObjectURL(u),30000)}
 /* 책 한 권을 [종류, 글] 줄로 풀기 → Markdown과 인쇄 화면이 함께 씀 */
 function outline(){const N=window.archiveNotes,K=window.archiveKnow,o=[],KN={summary:'요약',think:'생각',ask:'질문',idea:'아이디어',act:'실천'},AF={review:'독후감',learned:'배운 점',apply:'적용할 내용',ask:'추가 질문'};
  const st=['read','again','done','want','hold','stop'];
  for(const b of [...C().books].sort((x,y)=>st.indexOf(x.status)-st.indexOf(y.status)||x.title.localeCompare(y.title,'ko'))){o.push(['h2',b.title]);
   for(const [k,v] of [['저자',b.author],['번역자',b.translator],['출판사',b.publisher],['ISBN',b.isbn],['상태',stName(b.status)+(b.pages&&b.status!=='want'?` · ${pct(b)}% (${b.status==='done'?b.pages:b.page||0} / ${b.pages}쪽)`:'')],['보유',ownName(b.own)],['카테고리',b.cat],['키워드',(b.tags||[]).join(', ')],['기간',[b.start,b.end].some(Boolean)?`${b.start||'?'} ~ ${b.end||''}`:''],['평점',b.ev?.rating?`${b.ev.rating} / 5`:'']])if(v)o.push(['li',`${k}: ${v}`]);
   for(const [k,n] of Object.entries(AF))if(b.after?.[k])o.push(['h3',n],['p',b.after[k]]);
   const l=N.ofBook(b.id);if(l.length)o.push(['h3',`독서 노트 ${l.length}개`]);for(const n of [...l].reverse()){o.push(['h4',[n.date,n.to&&(n.from&&n.from<n.to?`p.${n.from}–${n.to}`:`p.${n.to}`),n.min&&N.dur(n.min),n.chapter].filter(Boolean).join(' · ')]);for(const [k,t] of Object.entries(KN))if(n.body?.[k])o.push(['p',`${t}: ${n.body[k]}`]);for(const q of n.quotes||[])o.push(['q',q.text+(q.page?` (p.${q.page})`:'')+(q.memo?`\n— ${q.memo}`:'')]);for(const u of n.urls||[])o.push(['li',u])}
   const m=C().items.filter(i=>i.bookId===b.id&&i.kind!=='concept');if(m.length){o.push(['h3','따로 모은 기록']);for(const i of m)o.push([i.kind==='quote'?'q':'p',(KN[i.kind]?KN[i.kind]+': ':'')+i.text+(i.page?` (p.${i.page})`:'')+(i.memo?`\n— ${i.memo}`:'')])}}
  const ids=new Set(C().books.map(b=>b.id)),rest=C().items.filter(i=>i.kind!=='concept'&&!ids.has(i.bookId)),orph=C().notes.filter(n=>!ids.has(n.bookId));if(rest.length||orph.length){o.push(['h2','책과 이어지지 않은 기록']);for(const i of rest)o.push([i.kind==='quote'?'q':'p',i.text+(i.memo?`\n— ${i.memo}`:'')]);for(const n of orph)o.push(['p',`${n.date} · ${n.bookTitle||'삭제된 책'}: ${N.plain(n)}`])}
  const c=K?.items('concept')||[];if(c.length){o.push(['h2','개념 사전']);for(const i of c){const x=K.view(i);o.push(['li',`${x.term}: ${x.meaning||'뜻 미입력'}${i.example?` / 활용: ${i.example}`:''}`])}}return o}
 async function exportAs(k){await window.archiveBooks.load();if(!C().books.length&&!C().items.length){toast('내보낼 기록이 없습니다.');return}const day=ds();
  if(k==='json'){const recs=(await window.archiveRecords.all()).filter(r=>['book','bcol','bnote','kitem'].includes(r.type)||r.id==='lib-settings');download(`library-${day}.json`,JSON.stringify({format:'library-export',version:1,exportedAt:new Date().toISOString(),records:recs},null,1),'application/json');toast('JSON 파일을 만들었습니다.');return}
  const o=outline(),title=`Library · ${day}`;
  if(k==='md'){const e=s=>String(s).replace(/([\\`*_\[\]<>#])/g,'\\$1'),br=s=>e(s).replace(/\n/g,'  \n');download(`library-${day}.md`,`# ${title}\n\n`+o.map(([t,s])=>({h2:`\n## ${e(s)}\n`,h3:`\n### ${e(s)}\n`,h4:`\n#### ${e(s)}\n`,li:`- ${e(s).replace(/\n/g,' ')}`,p:`\n${br(s)}\n`,q:`\n${e(s).split('\n').map(x=>'> '+x).join('\n')}\n`})[t]).join('\n')+'\n','text/markdown;charset=utf-8');toast('Markdown 파일을 만들었습니다.');return}
  document.getElementById('lbPrint')?.remove();const p=document.createElement('div');p.id='lbPrint';p.innerHTML=`<h1>${esc(title)}</h1>`+o.map(([t,s])=>{const g={li:'p',q:'blockquote'}[t]||t;return `<${g}${t==='li'?' class="li"':''}>${esc(s).replace(/\n/g,'<br>')}</${g}>`}).join('');document.body.append(p);const old=document.title;document.title=`library-${day}`;
  const done=()=>{document.title=old;p.remove();removeEventListener('afterprint',done)};addEventListener('afterprint',done);toast("인쇄 창에서 'PDF로 저장'을 골라 주세요.");setTimeout(()=>window.print(),120)}
 window.archiveLibSet={open};
})();
''', 'stats.css': r'''/* stats-20261223: 독서 통계 · 독서 설정 · 서재 보기 */
.st-p{margin-bottom:10px}
.st-nav,.sv-ch{display:flex;align-items:center;gap:4px;margin:0 0 12px}.st-nav b,.sv-ch b{font-size:15.5px;color:#16244A;min-width:96px;text-align:center}
.st-nav button,.sv-ch button{min-width:40px;min-height:40px;border:0;background:none;font:inherit;font-size:20px;color:#1E50E6}.st-nav button:disabled{color:#B6C0D6}.st-nav .now,.sv-ch .now{font-size:13px;font-weight:600;padding:0 8px}
.sv-ch span{margin-left:auto;font-size:12.5px;color:#5B6B90}
.lb-stat.st-s{grid-template-columns:repeat(5,minmax(0,1fr));margin:0 0 14px}
.st-2{margin-bottom:14px}.st-gw{margin-bottom:14px}.st-3{margin:0 0 22px}
.st-no{margin:24px 0;text-align:center}
.st-bars{display:flex;align-items:flex-end;gap:8px;height:158px}.st-bars div{flex:1;min-width:0;display:flex;flex-direction:column;align-items:center;gap:4px}
.st-bars span{width:100%;max-width:28px;border-radius:7px 7px 2px 2px;background:linear-gradient(180deg,#5B9BFF,#1E50E6)}.st-bars b{font-size:12px;color:#16244A}.st-bars em{font-style:normal;font-size:11px;line-height:15px;height:15px;color:#5B6B90;white-space:nowrap}
.st-bars.thin{gap:3px}.st-bars.thin span{border-radius:3px 3px 1px 1px}
.st-rows>div{display:grid;grid-template-columns:minmax(0,1fr) auto;gap:4px 10px;margin-bottom:12px;font-size:13.5px;color:#293142}.st-rows span{overflow:hidden;text-overflow:ellipsis;white-space:nowrap}.st-rows i{grid-column:1/-1;height:8px;border-radius:99px;background:#E3EAF7}.st-rows u{display:block;height:100%;border-radius:99px;background:#1E50E6}
.st-dn{display:grid;grid-template-columns:128px minmax(0,1fr);gap:16px;align-items:center}
.st-d{width:128px;height:128px;border-radius:50%;display:grid;place-items:center}.st-d>div{width:80px;height:80px;border-radius:50%;background:#fff;display:flex;flex-direction:column;align-items:center;justify-content:center}.st-d b{font-size:22px;line-height:1.1;color:#16244A}.st-d small{font-size:12px}
.st-lg{display:flex;flex-direction:column;gap:7px;font-size:13px;color:#3A4A70}.st-lg div{display:flex;align-items:center;gap:8px}.st-lg i{flex:0 0 10px;height:10px;border-radius:3px}.st-lg span{flex:1;min-width:0;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}.st-lg b{color:#16244A}
.lb-grass.st-g{grid-template-columns:repeat(52,1fr);grid-template-rows:repeat(7,auto);grid-auto-flow:column;gap:3px}.st-g .fu{background:none}
.st-gw .lb-h2 i{font-style:normal}.st-gw .mo{display:none}
.st-kv{display:grid;gap:10px;font-size:13.5px;color:#3A4A70}.st-kv b{color:#16244A;overflow-wrap:anywhere}.st-kv b i{font-style:normal;font-weight:400;color:#5B6B90}
.st-w .st-kv b{display:-webkit-box;-webkit-line-clamp:2;-webkit-box-orient:vertical;overflow:hidden;margin-top:1px}
@media (max-width:1179px){.lb-stat.st-s{grid-template-columns:repeat(3,minmax(0,1fr))}}
@media (max-width:699px){.lb-stat.st-s{grid-template-columns:repeat(2,minmax(0,1fr))}.st-bars{gap:5px}.st-bars.thin{gap:2px}.st-bars em{font-size:10px}
 .lb-grass.st-g{grid-template-columns:repeat(26,1fr)}.st-g i:nth-child(-n+182){display:none}.st-gw .mo{display:inline}.st-gw .pc{display:none}}
/* 서재 보기 */
.sv-shelf{display:flex;flex-wrap:wrap;gap:0 4px;padding:0 10px;margin-bottom:22px;border-radius:14px;background:repeating-linear-gradient(180deg,rgba(255,255,255,.6) 0 200px,#D9C7A8 200px 208px,rgba(120,95,55,.10) 208px 214px,transparent 214px 226px)}
.sv-slot{height:200px;margin-bottom:26px;display:flex;align-items:flex-end}
.sv-sp{box-sizing:border-box;flex:0 0 auto;position:relative;margin:0;border:0;border-radius:4px 4px 2px 2px;padding:10px 0 8px;display:flex;justify-content:center;color:#fff;box-shadow:inset -3px 0 0 rgba(0,0,0,.14)}
.sv-sp::before{content:'';position:absolute;inset:-56px 0 0}
.sv-sp span{position:relative;writing-mode:vertical-rl;max-height:100%;overflow:hidden;font-size:12px;font-weight:700;line-height:1.25;text-align:left}
.sv-sp:hover,.sv-sp:focus-visible{filter:brightness(1.12)}
.sv-cols{margin:0 0 10px}.sv-cols summary{cursor:pointer;min-height:36px;line-height:36px;font-size:13.5px;font-weight:600;color:#1E50E6}.sv-cols .plan-chips button{min-height:36px;font-size:13px;padding:0 12px}
.sv-tw{padding:4px 0!important;overflow-x:auto;margin-bottom:22px}
.sv-t{width:100%;border-collapse:collapse;font-size:13.5px;color:#293142}.sv-t th,.sv-t td{padding:0 12px;height:46px;text-align:left;border-bottom:1px solid #E6ECFA;white-space:nowrap}.sv-t tbody tr:last-child>*{border-bottom:0}
.sv-t thead button{border:0;background:none;min-height:40px;padding:0;font:inherit;font-size:12.5px;font-weight:700;color:#5B6B90}
.sv-t tr>:first-child{position:sticky;left:0;z-index:1;background:#FBFCFF;max-width:300px}.sv-t tbody th button{display:block;max-width:276px;min-height:44px;border:0;background:none;padding:0;font:inherit;font-weight:700;color:#16244A;text-align:left;overflow:hidden;text-overflow:ellipsis}
.sv-cal{padding:14px!important;margin-bottom:22px}.sv-cg{display:grid;grid-template-columns:repeat(7,minmax(0,1fr));gap:5px}.sv-cg em{font-style:normal;font-size:12px;color:#5B6B90;text-align:center;padding:4px 0}
.sv-cg i{font-style:normal;box-sizing:border-box;min-height:84px;padding:5px;border-radius:10px;background:#fff;border:1px solid #E6ECFA;display:flex;flex-direction:column;gap:3px;min-width:0}.sv-cg i.e{background:none;border:0}.sv-cg i.td{border-color:#1E50E6}.sv-cg i>span{font-size:11.5px;color:#5B6B90}.sv-cg small{font-size:11px}
.sv-cal .sv-cg button,.sv-cl button{border:0;border-radius:6px;padding:0 6px;min-height:24px;background:#E7EEFF;font:inherit;font-size:11.5px;font-weight:600;color:#1E50E6;text-align:left;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}.sv-cal button.dn{color:#fff!important}
.sv-cl{display:none}
@media (max-width:699px){.sv-t tr>:first-child{max-width:160px}.sv-t tbody th button{max-width:136px}.sv-cg{gap:3px}.sv-cg i{min-height:50px;padding:3px;align-items:center}.sv-cg i button{width:100%;min-height:8px!important;height:8px;padding:0!important;font-size:0!important;border-radius:4px!important;background:#8EB0F7}
 .sv-cl{display:flex;flex-direction:column;gap:6px;margin-top:12px}.sv-cl div{display:flex;align-items:center;gap:8px}.sv-cl small{flex:0 0 58px;font-size:12px}.sv-cl button{flex:1;min-width:0;min-height:38px;font-size:13px;padding:0 10px}}
/* 설정 */
.ls{border-top:1px solid #E1E7F5;padding-top:14px;flex:0 0 auto}.ls h4{margin:0 0 10px;font-size:14.5px;color:#16244A}
.ls-r{display:flex;align-items:center;justify-content:space-between;gap:12px;min-height:50px;padding:0 14px;margin-bottom:6px;border-radius:12px;background:#fff;border:1px solid #E6ECFA;font-size:14px;color:#3A4A70}.ls-r small{margin-left:4px;font-size:12px}
.ls-r select,.ls-r input{min-height:38px;border:1px solid #D9E3F4;border-radius:10px;background:#fff;padding:0 8px;font:inherit;font-size:16px;color:#1E50E6}.ls-r input{width:58px;box-sizing:border-box;text-align:center}
.ls-c{padding:10px 14px;border-radius:12px;background:#F1F5FE}.ls-c>span{display:block;margin-bottom:8px;font-size:13px;color:#5B6B90}.ls-c .plan-chips button{min-height:36px;font-size:13px;padding:0 12px}
.ls-l>div{display:flex;align-items:center;gap:10px;min-height:48px;border-bottom:1px solid #E6ECFA;font-size:14px}.ls-l b{flex:1;min-width:0;color:#16244A;overflow-wrap:anywhere}.ls-l em{font-style:normal;font-size:12.5px;color:#5B6B90}.ls-l button{border:0;background:none;min-height:40px;padding:0 2px;font:inherit;font-size:13px;font-weight:600;color:#1E50E6;white-space:nowrap}
/* PDF(인쇄) */
#lbPrint{display:none}
@media print{body:has(>#lbPrint){background:#fff!important}body:has(>#lbPrint)::before{display:none!important}body:has(>#lbPrint)>*:not(#lbPrint){display:none!important}
 #lbPrint{display:block;color:#111;font-size:10.5pt;line-height:1.55}#lbPrint h1{font-size:18pt}#lbPrint h2{margin:18pt 0 6pt;padding-top:8pt;border-top:1pt solid #999;font-size:14pt;break-after:avoid}#lbPrint h3{margin:10pt 0 4pt;font-size:11.5pt;break-after:avoid}#lbPrint h4{margin:8pt 0 2pt;font-size:10.5pt;break-after:avoid}#lbPrint p{margin:0 0 4pt}#lbPrint .li::before{content:'· '}#lbPrint blockquote{margin:4pt 0;padding-left:8pt;border-left:2pt solid #88a}}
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
print('완료 - Library 6단계(통계 · 설정 · 보기)')
