/* stats-20261223: 나의 서재 보기 3가지 — 책장 · 테이블 · 캘린더 (그리드 · 리스트는 books.js) */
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
