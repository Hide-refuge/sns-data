/* mood-20261225: 홈 — 일기 기분 통계 (검색창과 '오늘' 사이)
   - 월: 독서 캘린더처럼 날짜 칸에 기분 이모지와 색 / 연: 달(줄) × 날짜(칸) 표
   - 하루에 여러 편이면 기분을 고른 가장 최근 일기를 그날의 기분으로 봄(Diary 달력과 같은 기준)
   - 새 기록 종류 없음(일기의 mood 1~5를 읽기만 함). 월·연, 접기 상태는 이 기기에만 기억
   - 제목이 '일기'로 시작해 잠겨 있을 때는 lock.js가 다른 일기 칸처럼 흐리게 가림 */
(()=>{
 if(window.SCRAP_GUEST_MODE||window.archiveMood)return;
 const R=()=>window.archiveRecords,KEY='archive-mood-view';
 const pad=n=>String(n).padStart(2,'0'),ds=(d=new Date())=>`${d.getFullYear()}-${pad(d.getMonth()+1)}-${pad(d.getDate())}`;
 const M=()=>window.archiveMemo?.MOODS||[['😢','아주 나쁨'],['😕','나쁨'],['😐','보통'],['🙂','좋음'],['😄','아주 좋음']];
 const WD='일월화수목금토';
 /* 기분 아이콘: 좋음 · 아주 좋음 = 첫 번째 캐릭터 / 보통 ~ 아주 나쁨 = 두 번째 캐릭터 */
 const ic=v=>`<img class="md-ic" src="./mood-${Math.round(v)>=4?'good':'bad'}.png" alt="" draggable="false">`;
 let ui={mode:'month',fold:false},ym='',days=new Map();
 try{const s=JSON.parse(localStorage.getItem(KEY)||'{}');ui={mode:s.mode==='year'?'year':'month',fold:!!s.fold}}catch{}
 const save=()=>{try{localStorage.setItem(KEY,JSON.stringify(ui))}catch{}};
 async function load(){const l=(await R().all('diary')).filter(d=>d.mood>=1&&d.mood<=5&&/^\d{4}-\d{2}-\d{2}$/.test(d.date||''));l.sort((a,b)=>String(a.createdAt).localeCompare(String(b.createdAt)));days=new Map(l.map(d=>[d.date,Number(d.mood)]))}
 const pick=p=>[...days].filter(([d])=>d.startsWith(p)).map(x=>x[1]);
 const avg=l=>l.length?l.reduce((a,b)=>a+b,0)/l.length:0;
 const shift=(s,n)=>{const [y,m]=s.split('-').map(Number),d=new Date(y,m-1+n,1);return `${d.getFullYear()}-${pad(d.getMonth()+1)}`};
 const face=v=>M()[Math.min(5,Math.max(1,Math.round(v)))-1];
 /* 표 */
 function month(){const t=ds(),[y,m]=ym.split('-').map(Number),n=new Date(y,m,0).getDate(),f=new Date(y,m-1,1).getDay();let c='<i class="e"></i>'.repeat(f);
  for(let d=1;d<=n;d++){const s=`${ym}-${pad(d)}`,v=days.get(s),fu=s>t;c+=`<button type="button" class="${v?'m'+v:''} ${s===t?'td':''}" ${fu&&!v?'disabled':`data-day="${s}"`} aria-label="${m}월 ${d}일${v?' · '+M()[v-1][1]:' · 기록 없음'}"><span>${d}</span>${v?`<b>${ic(v)}</b>`:''}</button>`}
  return `<div class="md-cg">${[...WD].map(x=>`<em>${x}</em>`).join('')}${c}</div>`}
 function year(){const y=ym.slice(0,4),t=ds();
  return `<div class="md-y"><div class="md-yh" aria-hidden="true"><span></span><div>${Array.from({length:31},(_,i)=>`<i>${[1,5,10,15,20,25,30].includes(i+1)?i+1:''}</i>`).join('')}</div><em>평균</em></div>${Array.from({length:12},(_,i)=>{const p=`${y}-${pad(i+1)}`,n=new Date(+y,i+1,0).getDate(),l=pick(p),a=avg(l);
   return `<button type="button" data-md="open" data-v="${p}" aria-label="${i+1}월 · ${l.length?`기록 ${l.length}일 · 평균 ${a.toFixed(1)}점`:'기록 없음'} · 열기"><span>${i+1}월</span><div>${Array.from({length:31},(_,d)=>{const s=`${p}-${pad(d+1)}`,v=days.get(s);return `<i class="${d>=n?'x':v?'m'+v:''} ${s===t?'td':''}"></i>`}).join('')}</div><em>${l.length?`${ic(a)} ${a.toFixed(1)}`:'–'}</em></button>`}).join('')}</div>`}
 /* 통계 */
 function stat(){const yr=ui.mode==='year',p=yr?ym.slice(0,4):ym,l=pick(p),a=avg(l),prev=yr?String(+p-1):shift(ym,-1),b=pick(prev),name=yr?'지난해':'지난달';
  if(!l.length)return `<div class="md-s"><p class="md-none"><b>${yr?'이 해에는':'이 달에는'} 기록한 기분이 없습니다</b>일기를 쓸 때 기분을 고르면 여기에 모입니다.</p><button type="button" class="btn" data-diary-new="${ds()}">＋ 오늘 일기</button></div>`;
  const diff=b.length?Math.round((a-avg(b))*10)/10:null;
  return `<div class="md-s"><p class="md-kv"><b>${ic(a)} ${a.toFixed(1)}</b><span>평균 ${face(a)[1]}</span><span>${diff===null?`${name} 기록 없음`:diff===0?`${name}${yr?'와':'과'} 같음`:`${name}보다 ${diff>0?'▲':'▼'} ${Math.abs(diff).toFixed(1)}`}</span><span>기록한 날 ${l.length}일</span></p>
   <ul class="md-bar">${[5,4,3,2,1].map(v=>{const n=l.filter(x=>x===v).length,r=Math.round(n/l.length*100);return `<li><span class="m${v}">${ic(v)}</span><small>${M()[v-1][1]}</small><div><i class="m${v}" style="width:${r}%"></i></div><em>${n}일 · ${r}%</em></li>`}).join('')}</ul></div>`}
 function draw(){const t=ds(),yr=ui.mode==='year',[y,m]=ym.split('-').map(Number),now=yr?ym.slice(0,4)===t.slice(0,4):ym===t.slice(0,7);
  return `<section class="pday-sec md-sec"><div class="pday-h"><h4>일기 기분 통계</h4><button type="button" class="md-f" data-md="fold" aria-expanded="${!ui.fold}">${ui.fold?'펼치기 ▾':'접기 ▴'}</button></div>${ui.fold?'':`<div class="panel md-p ${yr?'yr':''}"><div class="md-h"><button type="button" data-md="go" data-v="-1" aria-label="${yr?'이전 해':'이전 달'}">‹</button><b>${yr?`${y}년`:`${y}년 ${m}월`}</b><button type="button" data-md="go" data-v="1" aria-label="${yr?'다음 해':'다음 달'}" ${now?'disabled':''}>›</button>${now?'':`<button type="button" class="now" data-md="go" data-v="0">${yr?'올해':'이번 달'}</button>`}<div class="md-t" role="group" aria-label="보기">${[['month','월'],['year','연']].map(([k,n])=>`<button type="button" data-md="mode" data-v="${k}" class="${ui.mode===k?'on':''}" aria-pressed="${ui.mode===k}">${n}</button>`).join('')}</div></div>${yr?year():month()}${stat()}</div>`}</section>`}
 async function html(){await load();if(!ym)ym=ds().slice(0,7);return draw()}
 document.addEventListener('click',e=>{const b=e.target.closest?.('.md-sec [data-md]');if(!b)return;e.preventDefault();const k=b.dataset.md,v=b.dataset.v,t=ds().slice(0,7);
  if(k==='fold'){ui.fold=!ui.fold;save()}
  if(k==='mode'){ui.mode=v;if(ym>t)ym=t;save()}
  if(k==='open'){ym=v>t?t:v;ui.mode='month';save()}
  if(k==='go'){ym=v==='0'?t:shift(ym,Number(v)*(ui.mode==='year'?12:1));if(ym>t)ym=t}
  const s=b.closest('.md-sec'),q=`[data-md="${k}"]${v!=null&&k!=='open'?`[data-v="${v}"]`:''}`;s.insertAdjacentHTML('afterend',draw());const n=s.nextElementSibling;s.remove();const f=n.querySelector(q);(f&&!f.disabled?f:n.querySelector('[data-md="mode"].on'))?.focus({preventScroll:true})});
 /* 일기 목록 · Diary 달력 · 일기 쓰기의 기분 버튼에서 함께 씀 (moodface-20261225) */
 const badge=v=>v>=1&&v<=5?`<span class="md-face m${v}" title="${M()[v-1][1]}">${ic(v)}</span>`:'';
 window.archiveMood={html,load,face:badge};
})();
