/* tlc-20261220: 6단계 ① 인물 연표 비교
   - 여는 곳: People 목록의 「연표 비교」 · 인물 페이지 주요 연표의 「다른 인물과 비교」(그 인물이 미리 선택됨)
   - 넣는 내용: 직접 적은 주요 연표 + 기본 정보의 출생 · 사망(생몰) + 캐릭터 연표(시점이 연도일 때만)
   - 보기: 연도 표(세로) / 생애 막대(가로) — 버튼으로 바꾸고, 고른 보기는 기억
   - 인원 제한 없음(많으면 옆으로 밀어 보기) · 주소 #/@tlc/p1,c:c1
   - 표시 색: 칩의 색 동그라미를 눌러 스크랩 폴더와 같은 색상표(컬러판 · HEX)로 고름 → 그 인물 · 캐릭터 기록에 저장(tlcColor) · 다른 기기에도 동기화 */
(()=>{
 if(window.SCRAP_GUEST_MODE||window.archiveTlc)return;
 const R=()=>window.archiveRecords;
 const esc=s=>String(s??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
 const COLORS=['#1E50E6','#E0484D','#12A38A','#E08A12','#8A4FD8','#0E8FB8','#C2417A','#5B6B90'];
 const VKEY='tlc-view';
 const ui={color:'',zoom:1,view:(()=>{try{return localStorage.getItem(VKEY)||'table'}catch{return 'table'}})(),pick:false,q:'',sel:''};
 /* ── 시점 글자 → 연도 ── */
 function yearOf(s){s=String(s||'').trim();if(!s)return null;
  let m=/(?:기원전|BC|B\.C\.?)\s*(\d{1,4})/i.exec(s);if(m)return {y:-(+m[1]),m:0};
  m=/(?:^|[^\d])(\d{3,4})(?:\s*년|\s*[.\-/]\s*(\d{1,2})|(?=[^\d]|$))/.exec(' '+s);if(!m)return null;
  const mm=m[2]?+m[2]:+((/(\d{1,2})\s*월/.exec(s)||[])[1]||0);return {y:+m[1],m:mm>0&&mm<13?mm:0}}
 const yLabel=y=>y<0?`기원전 ${-y}`:String(y);
 const infoVal=(r,re)=>(r.info||[]).find(i=>re.test(String(i.k||'').trim()))?.v||'';
 /* 기록 하나 → {key,name,kind,icon,birth,death,events,skipped} */
 function entityOf(r){const isP=r.type==='person';const ev=[];let birth=null,death=null,skipped=0;
  if(isP){const b=yearOf(infoVal(r,/^(출생|탄생|생년|생일)/)),d=yearOf(infoVal(r,/^(사망|서거|몰년|졸년|타계)/));
   const life=infoVal(r,/^(생몰|생몰년|생애)/);let lb=null,ld=null;if(life){const ys=[...life.matchAll(/(\d{3,4})/g)].map(x=>+x[1]);lb=ys[0]??null;ld=ys[1]??null}
   birth=b?.y??lb;death=d?.y??ld;
   if(birth!=null)ev.push({y:birth,m:b?.m||0,text:'출생',tag:'birth',src:'기본 정보'});
   if(death!=null)ev.push({y:death,m:d?.m||0,text:'사망',tag:'death',src:'기본 정보'})}
  (r.timeline||[]).forEach(t=>{const w=yearOf(t.when);if(!w){if(String(t.when||t.text||'').trim())skipped++;return}
   const txt=String(t.text||'').trim()||String(t.when);
   if(isP&&((w.y===birth&&/^(출생|탄생|태어)/.test(txt))||(w.y===death&&/^(사망|서거|전사|타계|세상)/.test(txt)))){const e=ev.find(x=>x.y===w.y&&x.tag);if(e){e.text=txt;return}}
   ev.push({y:w.y,m:w.m,text:txt,when:t.when})});
  ev.sort((a,b)=>a.y-b.y||a.m-b.m);
  return {key:(isP?'p:':'c:')+r.id,id:r.id,name:r.name||r.title||'이름 없음',kind:isP?'person':'character',icon:isP?r.icon:r.cover,birth,death,events:ev,skipped,r}}
 const ageAt=(e,y)=>e.birth!=null&&y>=e.birth&&(e.death==null||y<=e.death)?y-e.birth:null;
 const avatar=(e,c,cls='')=>e.icon?`<img class="tlc-av ${cls}" src="${esc(e.icon)}" alt="">`:`<span class="tlc-av ${cls}">${esc(String(e.name).trim().slice(0,1))}</span>`;
 const HEX=/^#[0-9a-f]{6}$/i;
 /* ── 선택 ── */
 const parseSel=s=>String(s||'').split(',').map(x=>x.trim()).filter(x=>x&&x!=='*').map(x=>x.includes(':')?x:'p:'+x);
 function go(keys){const st=window.archiveArea;if(!st)return;st.item=keys.length?keys.join(','):'*';window.archiveShow?.('tlc')}
 /* ── 화면 ── */
 async function view(v,item){
  const all=await R().all();const people=all.filter(r=>r.type==='person'),chars=all.filter(r=>r.type==='character');
  const byKey=new Map([...people,...chars].map(r=>[(r.type==='person'?'p:':'c:')+r.id,r]));
  let keys=parseSel(item).filter(k=>byKey.has(k));keys=[...new Set(keys)];
  if(ui.sel!==keys.join(',')){ui.sel=keys.join(',');if(keys.length<2)ui.pick=true}
  if(!keys.length)ui.pick=true;   // 아무도 안 골랐으면 고르기 열기
  window.archiveCrumb?.([['story','Story'],['story/people','People'],['','연표 비교']]);
  const ents=keys.map(k=>entityOf(byKey.get(k)));const col=i=>HEX.test(ents[i]?.r?.tlcColor||'')?ents[i].r.tlcColor:COLORS[i%COLORS.length];
  if(ui.color&&!keys.includes(ui.color))ui.color='';
  const ys=ents.flatMap(e=>e.events.map(x=>x.y));const y0=ys.length?Math.min(...ys):null,y1=ys.length?Math.max(...ys):null;
  const nP=ents.filter(e=>e.kind==='person').length,nC=ents.length-nP;
  const skipped=ents.filter(e=>e.skipped);
  v.innerHTML=`<div class="wpage-h"><div><span class="wst big">People</span><h2 class="wterm">연표 비교</h2><h3>${ents.length?[nP?`인물 ${nP}`:'',nC?`캐릭터 ${nC}`:'',y0!=null?`${yLabel(y0)} ~ ${yLabel(y1)}`:'연도가 있는 연표 없음'].filter(Boolean).join(' · '):'비교할 인물이나 캐릭터를 고르세요'}</h3></div></div>
   <div class="tlc-sel">${ents.map((e,i)=>`<span class="tlc-chip ${ui.color===e.key?'on':''}" data-tlc-ent="${esc(e.key)}" style="--c:${col(i)}"><button type="button" ${e.kind==='person'?`data-person-open="${esc(e.id)}"`:`data-char-open="${esc(e.id)}"`}>${avatar(e,col(i),'sm')}<b>${esc(e.name)}</b>${e.kind==='character'?'<i>캐릭터</i>':''}</button><button type="button" class="tlc-sw" data-tlc-color="${esc(e.key)}" aria-label="${esc(e.name)} 표시 색 바꾸기"></button><button type="button" class="tlc-x" data-tlc-rm="${esc(e.key)}" aria-label="${esc(e.name)} 빼기">×</button></span>`).join('')}
    <button type="button" class="tlc-add ${ui.pick?'on':''}" data-tlc-pick>${ui.pick?'고르기 닫기':'＋ 더 고르기'}</button></div>
   ${ui.color?colorHtml(ents.find(e=>e.key===ui.color),col(keys.indexOf(ui.color))):''}
   ${ui.pick?pickerHtml(people,chars,keys):''}
   ${ents.length?`<div class="tlc-bar"><div class="ppl-sort tlc-seg" role="group" aria-label="보기 방식"><button type="button" data-tlc-view="table" class="${ui.view==='table'?'on':''}">연도 표</button><button type="button" data-tlc-view="bars" class="${ui.view==='bars'?'on':''}">생애 막대</button></div></div>
    ${y0==null?`<div class="panel area-empty"><b>연도가 있는 연표가 없습니다</b><p>인물의 '주요 연표'에 연도를 적거나, 기본 정보에 출생 · 사망을 넣으면 여기에 나옵니다.</p></div>`:ui.view==='bars'?barsHtml(ents,col,y0,y1):tableHtml(ents,col)}
    ${skipped.length?`<p class="tlc-note">연도가 아닌 시점은 빠졌습니다: ${skipped.map(e=>`${esc(e.name)} ${e.skipped}개`).join(' · ')} (예: '17살', '1화')</p>`:''}
    <p class="tlc-note">나이는 연도 차이로 계산한 대략값입니다.</p>`:''}`;
  if(ui.view==='bars')wireBars(v,ents,col);
  wireColor(v,ents);
  const q=v.querySelector('#tlcQ');if(q)q.addEventListener('input',()=>{ui.q=q.value;filterPick(v)});filterPick(v)}
 /* 표시 색 고르기: 스크랩 폴더와 같은 색상표(컬러판) + HEX 코드 · 고른 색은 칩 1개로 표시 */
 function colorHtml(e,c){if(!e)return '';
  return `<div class="panel tlc-colorbox" style="--c:${c}"><div class="tlc-cbh">${avatar(e,c,'sm')}<b>${esc(e.name)} 표시 색</b><button type="button" class="tlc-x" data-tlc-cclose aria-label="닫기">×</button></div>
   <div class="folder-color-picker"><input type="color" data-tlc-cpick value="${esc(c)}" aria-label="색상표에서 고르기"><input type="text" data-tlc-ctext maxlength="7" value="${esc(c)}" placeholder="#000000" aria-label="HEX 색상 코드" autocomplete="off"></div>
   <div class="tlc-mine" ${HEX.test(e.r.tlcColor||'')?'':'hidden'}><span class="tlc-minec"></span><b>${esc(String(e.r.tlcColor||'').toUpperCase())}</b><em>내가 고른 색</em></div>
   <div class="tlc-cba"><span>왼쪽 네모를 누르면 컬러판이 열립니다 · 바꾼 색은 이 ${e.kind==='person'?'인물':'캐릭터'}에 저장됩니다</span></div></div>`}
 function paint(v,key,c){v.querySelectorAll(`[data-tlc-ent="${CSS.escape(key)}"],.tlc-colorbox`).forEach(el=>el.style.setProperty('--c',c));
  const m=v.querySelector('.tlc-mine');if(m){m.hidden=false;m.querySelector('b').textContent=c.toUpperCase()}}
 async function saveColor(key,c){const id=key.slice(2);const all=await R().all();const r=all.find(x=>x.id===id);if(!r)return;
  if(c){if(r.tlcColor===c)return;r.tlcColor=c}else{if(!r.tlcColor)return;delete r.tlcColor}await R().put(r)}
 function wireColor(v,ents){const box=v.querySelector('.tlc-colorbox');if(!box)return;const key=ui.color;
  const pick=box.querySelector('[data-tlc-cpick]'),txt=box.querySelector('[data-tlc-ctext]');
  const set=(c,save)=>{if(!HEX.test(c))return;c=c.toUpperCase();pick.value=c.toLowerCase();if(document.activeElement!==txt)txt.value=c;paint(v,key,c);if(save)saveColor(key,c)};
  pick.addEventListener('input',()=>set(pick.value,false));pick.addEventListener('change',()=>set(pick.value,true));
  txt.addEventListener('input',()=>{let t=txt.value.trim();if(t&&t[0]!=='#')t='#'+t;if(HEX.test(t))set(t,true)});
  box.addEventListener('click',e=>{const b=e.target.closest('[data-tlc-cclose]');if(!b)return;e.preventDefault();e.stopPropagation();
   ui.color='';window.archiveRefresh?.()})}
 function pickerHtml(people,chars,keys){const on=k=>keys.includes(k);
  const chip=(r,k)=>`<button type="button" class="tlc-pk ${on(k)?'on':''}" data-tlc-tog="${esc(k)}" data-q="${esc([r.name,r.alias,r.title,r.role,r.desc].filter(Boolean).join(' ').toLowerCase())}">${on(k)?'✓ ':''}${esc(r.name||r.title||'이름 없음')}</button>`;
  const sortN=(a,b)=>String(a.name||'').localeCompare(String(b.name||''),'ko');
  return `<div class="panel tlc-picker"><input id="tlcQ" type="search" placeholder="이름 검색" value="${esc(ui.q)}" autocomplete="off">
   <h5>실존 인물 <span>${people.length}</span></h5><div class="plan-chips">${[...people].sort(sortN).map(r=>chip(r,'p:'+r.id)).join('')||'<p class="pday-none">People에 등록한 인물이 없습니다.</p>'}</div>
   <h5>캐릭터 <span>${chars.length}</span></h5><div class="plan-chips">${[...chars].sort(sortN).map(r=>chip(r,'c:'+r.id)).join('')||'<p class="pday-none">Characters에 만든 캐릭터가 없습니다.</p>'}</div>
   <p class="tlc-note">누르면 바로 비교에 들어가고, 다시 누르면 빠집니다.</p></div>`}
 function filterPick(v){const t=ui.q.trim().toLowerCase();v.querySelectorAll('.tlc-pk').forEach(b=>{b.hidden=!!t&&!b.dataset.q.includes(t)})}
 /* 연도 표: 연도 한 줄 · 인물마다 칸 */
 function tableHtml(ents,col){const years=[...new Set(ents.flatMap(e=>e.events.map(x=>x.y)))].sort((a,b)=>a-b);
  const cell=(e,y)=>{const l=e.events.filter(x=>x.y===y);if(!l.length){const alive=e.birth!=null&&y>e.birth&&(e.death==null||y<e.death);return `<td class="${alive?'alive':''}"></td>`}
   const a=ageAt(e,y);return `<td>${l.map(x=>`<div class="tlc-ev ${x.tag||''}">${x.tag?`<em>${x.tag==='birth'?'출생':'사망'}</em>`:''}${x.tag&&/^(출생|사망)$/.test(x.text)?'':esc(x.text)}</div>`).join('')}${a!=null&&!l.some(x=>x.tag==='birth')?`<small>${a}세</small>`:''}</td>`};
  return `<div class="tlc-tablewrap"><table class="tlc-table" style="--n:${ents.length}"><thead><tr><th class="yh">연도</th>${ents.map((e,i)=>`<th data-tlc-ent="${esc(e.key)}" style="--c:${col(i)}">${avatar(e,col(i),'sm')}<b>${esc(e.name)}</b>${e.birth!=null?`<i>${yLabel(e.birth)}${e.death!=null?' ~ '+yLabel(e.death):' ~'}</i>`:''}</th>`).join('')}</tr></thead>
   <tbody>${years.map(y=>`<tr><th class="yh">${yLabel(y)}</th>${ents.map(e=>cell(e,y)).join('')}</tr>`).join('')}</tbody></table></div>`}
 /* 생애 막대: 연도 눈금 위에 막대와 사건 점 */
 function barsHtml(ents,col,y0,y1){const Z=ui.zoom||1;const span=Math.max(1,y1-y0);const step=[1,2,5,10,20,25,50,100,200,500,1000].find(s=>span/s<=5*Z)||1000;
  const pad=Math.max(1,span*.05),a=y0-pad,b=y1+pad;
  const x=y=>(((y-a)/(b-a))*100).toFixed(3);
  const ticks=[];for(let t=Math.ceil(a/step)*step;t<=b;t+=step)ticks.push(t);
  const lives=ents.filter(e=>e.birth!=null&&e.death!=null);let band='';
  if(lives.length>=2&&lives.length===ents.length){const s=Math.max(...lives.map(e=>e.birth)),t=Math.min(...lives.map(e=>e.death));if(s<=t)band=`<div class="tlc-band" style="left:${x(s)}%;width:${Math.max(.4,x(t)-x(s))}%"></div>`;band+=s<=t?`<p class="tlc-bandcap">▒ 모두 살았던 기간 ${yLabel(s)}~${yLabel(t)}</p>`:''}
  const row=(e,i)=>{const c=col(i);const fy=e.events[0]?.y,ly=e.events[e.events.length-1]?.y;
   const lab=`<div class="tlc-lab">${avatar(e,c,'xs')}<b>${esc(e.name)}</b>${e.birth!=null?`<i>${yLabel(e.birth)}${e.death!=null?'~'+yLabel(e.death):'~'}</i>`:''}</div>`;
   if(fy==null)return `<div class="tlc-row" data-tlc-ent="${esc(e.key)}" style="--c:${c}">${lab}<div class="tlc-track"><span class="tlc-none">연도가 있는 연표 없음</span></div></div>`;
   const s=e.birth??fy,t=e.death??ly;
   return `<div class="tlc-row" data-tlc-ent="${esc(e.key)}" style="--c:${c}">${lab}<div class="tlc-track"><div class="tlc-life ${e.birth==null?'nob':''} ${e.death==null?'nod':''}" style="left:${x(s)}%;width:${Math.max(.6,x(t)-x(s))}%"></div>
    ${e.events.map((ev,j)=>`<button type="button" class="tlc-dot ${ev.tag||''}" style="left:${x(ev.y)}%" data-tlc-dot="${i}:${j}" aria-label="${esc(yLabel(ev.y)+' '+ev.text)}"></button>`).join('')}</div></div>`};
  return `<div class="tlc-zoom" role="group" aria-label="확대"><button type="button" data-tlc-zoom="-1" ${Z<=1?'disabled':''} aria-label="축소">－</button><span>${Z===1?'화면에 맞춤':Z+'배 확대'}</span><button type="button" data-tlc-zoom="1" ${Z>=8?'disabled':''} aria-label="확대">＋</button></div>
   <div class="tlc-barswrap"><div class="tlc-bars" style="width:${Z*100}%"><div class="tlc-axis">${ticks.map(t=>`<span style="left:${x(t)}%">${yLabel(t)}</span>`).join('')}</div>
   <div class="tlc-grid">${ticks.map(t=>`<i style="left:${x(t)}%"></i>`).join('')}${band.split('<p')[0]}</div>${ents.map(row).join('')}</div></div>${band.includes('<p')?'<p'+band.split('<p')[1]:''}
   <div class="panel tlc-detail" id="tlcDetail"><span>점을 누르면 그해의 일이 여기에 보입니다.</span></div>`}
 function wireBars(v,ents,col){const det=v.querySelector('#tlcDetail');if(!det)return;
  v.querySelectorAll('[data-tlc-dot]').forEach(d=>d.addEventListener('click',()=>{const [i,j]=d.dataset.tlcDot.split(':').map(Number);const e=ents[i],ev=e.events[j];
   v.querySelectorAll('.tlc-dot.on').forEach(x=>x.classList.remove('on'));d.classList.add('on');
   const same=ents.map((o,k)=>({o,k,l:o.events.filter(x=>x.y===ev.y)})).filter(z=>z.l.length);
   det.innerHTML=`<b>${yLabel(ev.y)}년</b>${same.map(z=>{const a=ageAt(z.o,ev.y);return `<div class="tlc-dr" data-tlc-ent="${esc(z.o.key)}" style="--c:${col(z.k)}">${avatar(z.o,col(z.k),'xs')}<span><strong>${esc(z.o.name)}</strong>${a!=null?` · ${a}세`:''}</span><p>${z.l.map(x=>esc(x.text)).join(' · ')}</p></div>`}).join('')}
    ${ents.filter((o,k)=>!same.some(z=>z.k===k)).map(o=>{const a=ageAt(o,ev.y);return a!=null?`<div class="tlc-dr dim">${esc(o.name)} · ${a}세</div>`:''}).join('')}`}))}
 /* ── 누르기 ── */
 const curKeys=()=>parseSel(window.archiveArea?.item);
 document.addEventListener('click',e=>{const t=e.target;let b;
  if((b=t.closest('[data-tlc-open]'))){e.preventDefault();e.stopPropagation();const k=b.dataset.tlcOpen;ui.q='';ui.sel=null;go(k?[k]:[]);return}
  if(window.archiveArea?.area!=='tlc')return;
  if((b=t.closest('[data-tlc-tog]'))){e.preventDefault();const k=b.dataset.tlcTog,ks=curKeys();go(ks.includes(k)?ks.filter(x=>x!==k):[...ks,k]);return}
  if((b=t.closest('[data-tlc-color]'))){e.preventDefault();ui.color=ui.color===b.dataset.tlcColor?'':b.dataset.tlcColor;window.archiveRefresh?.();return}
  if((b=t.closest('[data-tlc-rm]'))){e.preventDefault();go(curKeys().filter(x=>x!==b.dataset.tlcRm));return}
  if((b=t.closest('[data-tlc-pick]'))){e.preventDefault();ui.pick=!ui.pick;window.archiveRefresh?.();return}
  if((b=t.closest('[data-tlc-zoom]'))){e.preventDefault();const z=ui.zoom||1;ui.zoom=Math.max(1,Math.min(8,+b.dataset.tlcZoom>0?z*2:z/2));window.archiveRefresh?.();return}
  if((b=t.closest('[data-tlc-view]'))){e.preventDefault();ui.view=b.dataset.tlcView;try{localStorage.setItem(VKEY,ui.view)}catch{}window.archiveRefresh?.();return}
 },true);
 /* ── 여는 버튼 달기: People 목록 · 인물 페이지 주요 연표 ── */
 function decorate(){const st=window.archiveArea;if(!st)return;
  const nb=document.querySelector('#view .memo-tools [data-person-new]');
  if(nb&&!nb.parentElement.querySelector('[data-tlc-open]'))nb.insertAdjacentHTML('afterend','<button type="button" class="btn tlc-open" data-tlc-open="">연표 비교</button>');
  if(st.area==='person'&&st.item){const h=[...document.querySelectorAll('#view .pday-h')].find(x=>x.querySelector('h4')?.textContent.startsWith('주요 연표'));
   if(h&&!h.querySelector('[data-tlc-open]'))h.insertAdjacentHTML('beforeend',`<button type="button" class="btn tlc-open" data-tlc-open="p:${esc(st.item)}">다른 인물과 비교 →</button>`)}}
 const start=()=>{const v=document.getElementById('view');if(!v)return;decorate();new MutationObserver(decorate).observe(v,{childList:true,subtree:true})};
 if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',start);else start();
 window.archiveTlc={view,yearOf,entityOf};
})();
