# 웹사이트 개선 · 6단계 ① 인물 연표 비교 (tlc-20261220)
# - 여는 곳: People 목록 「연표 비교」 · 인물 페이지 주요 연표의 「다른 인물과 비교 →」(그 인물이 미리 선택됨)
# - 넣는 내용: 직접 적은 주요 연표 + 기본 정보의 출생 · 사망 + 캐릭터 연표(시점이 연도일 때만)
# - 보기: 연도 표 / 생애 막대 (버튼으로 전환 · 기억) · 인원 제한 없음 · 사건 당시 나이 표시
# ※ 새 파일: tl.js · tl.css / 바뀌는 파일: areas.js(연표 비교 페이지 주소) · index.html
#    게스트 화면(guest-app.html) 수정 없음 · 기존 기록 그대로
# 사용: 사이트 폴더에서 python3 tlc.py  (여러 번 실행해도 결과 같음)
# 되돌리기: 만들어진 .bak 파일로 index.html 복원, areas.js는 이전 버전으로, tl.js · tl.css 삭제
import pathlib, shutil, sys, datetime, hashlib

MARK = 'tlc-20261220'
idx, guest = pathlib.Path('index.html'), pathlib.Path('guest-app.html')
for f in (idx, guest, pathlib.Path('areas.js'), pathlib.Path('people.js'), pathlib.Path('records.js')):
    if not f.exists(): sys.exit(f'{f}을(를) 찾지 못했습니다. 사이트 폴더(sns-data)에서 실행해 주세요. 중단합니다.')
s = idx.read_text(encoding='utf-8')
g_md5 = hashlib.md5(guest.read_bytes()).hexdigest()
stamp = datetime.datetime.now().strftime('%Y%m%d-%H%M%S')
changed = []
if 'drivecopy.js?v=drivecopy-20261220' not in s:
    sys.exit('index.html에 드라이브 보이는 사본(drivecopy) 적용 내용이 없습니다. main 최신 내용에서 브랜치를 만들었는지 확인해 주세요. 중단합니다.')

FILES = {
 'tl.js': r'''/* tlc-20261220: 6단계 ① 인물 연표 비교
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
''',
 'tl.css': r'''/* tlc-20261220: 인물 연표 비교 */
.tlc-open{white-space:nowrap}
.pday-h .tlc-open{font-size:13px;min-height:34px;padding:0 12px}
.tlc-sel{display:flex;flex-wrap:wrap;gap:8px;align-items:center;margin:4px 0 12px}
.tlc-chip{display:inline-flex;align-items:center;background:#fff;border:1.5px solid var(--c);border-radius:999px;padding:3px 4px 3px 4px;box-shadow:0 2px 8px rgba(22,36,74,.06)}
.tlc-chip>button:first-child{display:inline-flex;align-items:center;gap:7px;border:0;background:none;font:inherit;color:#16244A;cursor:pointer;padding:0 4px 0 0}
.tlc-chip b{font-size:14px}.tlc-chip i{font-style:normal;font-size:11px;color:#fff;background:var(--c);border-radius:6px;padding:0 6px}
.tlc-sw{width:24px;height:24px;border-radius:8px;border:3px solid #fff;background:var(--c);box-shadow:0 0 0 1.5px var(--c),0 2px 6px rgba(22,36,74,.15);margin:0 6px 0 3px;cursor:pointer;padding:0;flex:0 0 auto}
.tlc-chip.on{box-shadow:0 0 0 3px rgba(30,80,230,.18)}
.tlc-x{border:0;background:#EEF2F8;color:#5B6B90;width:24px;height:24px;border-radius:50%;font-size:15px;line-height:1;cursor:pointer}
.tlc-add{border:1.5px dashed #9FB4E8;background:#F5F8FF;color:#1E50E6;border-radius:999px;padding:7px 14px;font:inherit;font-size:14px;font-weight:600;cursor:pointer}
.tlc-add.on{border-style:solid;background:#1E50E6;color:#fff}
.tlc-av{flex:0 0 auto;width:30px;height:30px;border-radius:50%;display:inline-flex;align-items:center;justify-content:center;background:var(--c);color:#fff;font-weight:700;font-size:13px;object-fit:cover;box-shadow:0 0 0 2px #fff,0 0 0 3.5px var(--c)}
.tlc-av.sm{width:26px;height:26px;font-size:12px}.tlc-av.xs{width:22px;height:22px;font-size:11px}
.tlc-picker{padding:14px!important;margin:0 0 14px}
.tlc-picker input{width:100%;margin:0 0 6px}
.tlc-picker h5{margin:12px 2px 6px;font-size:13px;color:#5B6B90}.tlc-picker h5 span{color:#8A97B8;font-weight:600}
.tlc-pk.on{background:#1E50E6!important;color:#fff!important;border-color:#1E50E6!important}
.tlc-bar{display:flex;justify-content:flex-start;margin:0 0 10px}
.tlc-seg{margin:0}
.tlc-note{font-size:12.5px;color:#8A97B8;margin:8px 2px 0}
/* 연도 표 */
.tlc-tablewrap{overflow:auto;max-height:70vh;border-radius:18px;background:#fff;box-shadow:0 4px 16px rgba(22,36,74,.07);-webkit-overflow-scrolling:touch}
.tlc-table{border-collapse:separate;border-spacing:0;width:100%;min-width:calc(64px + var(--n) * 150px);font-size:14px}
.tlc-table th,.tlc-table td{padding:10px 12px;border-bottom:1px solid #EEF2F8;vertical-align:top;text-align:left}
.tlc-table thead th{position:sticky;top:0;z-index:2;background:#fff;border-bottom:2px solid var(--c,#D9E3F4);min-width:150px}
.tlc-table thead th b{display:inline-block;margin-left:7px;vertical-align:middle;font-size:14.5px;color:#16244A}
.tlc-table thead th i{display:block;font-style:normal;font-size:11.5px;color:#8A97B8;margin-top:4px;font-weight:500}
.tlc-table .yh{position:sticky;left:0;z-index:1;background:#F7F9FD;width:64px;min-width:64px;font-weight:700;color:#1E50E6;font-variant-numeric:tabular-nums}
.tlc-table thead .yh{z-index:3;color:#8A97B8;font-size:12px}
.tlc-table td.alive{background:linear-gradient(90deg,transparent 0,transparent 10px,#EEF3FF 10px,#EEF3FF 13px,transparent 13px)}
.tlc-ev{line-height:1.45;color:#16244A}.tlc-ev+.tlc-ev{margin-top:4px}
.tlc-ev em{font-style:normal;font-size:11px;font-weight:700;border-radius:6px;padding:1px 7px;margin-right:6px;background:#E6F6F1;color:#12A38A}
.tlc-ev.death em{background:#EEF2F8;color:#5B6B90}
.tlc-table td small{display:inline-block;margin-top:4px;font-size:11.5px;color:#8A97B8;font-weight:600}
/* 생애 막대 */
.tlc-zoom{display:inline-flex;align-items:center;gap:6px;margin:0 0 8px;background:#fff;border-radius:999px;padding:4px;box-shadow:0 2px 8px rgba(22,36,74,.06)}
.tlc-zoom button{width:32px;height:32px;border-radius:50%;border:0;background:#EEF3FF;color:#1E50E6;font:inherit;font-size:17px;font-weight:700;cursor:pointer}
.tlc-zoom button:disabled{opacity:.35;cursor:default}.tlc-zoom span{font-size:13px;font-weight:600;color:#33446E;min-width:84px;text-align:center}
.tlc-barswrap{overflow-x:auto;border-radius:18px;background:#fff;box-shadow:0 4px 16px rgba(22,36,74,.07);padding:12px 0 8px;-webkit-overflow-scrolling:touch}
.tlc-bars{position:relative;min-width:100%}
.tlc-axis{position:relative;height:20px;margin:0 0 2px}
.tlc-axis span{position:absolute;transform:translateX(-50%);font-size:11.5px;color:#8A97B8;font-weight:600;white-space:nowrap}
.tlc-grid{position:absolute;left:0;right:0;top:32px;bottom:4px;pointer-events:none}
.tlc-grid i{position:absolute;top:0;bottom:0;border-left:1px dashed #E1E7F2}
.tlc-band{position:absolute;top:0;bottom:0;background:rgba(30,80,230,.08);border-left:2px solid rgba(30,80,230,.3);border-right:2px solid rgba(30,80,230,.3)}
.tlc-bandcap{margin:8px 4px 0;font-size:12.5px;color:#1E50E6;font-weight:700}
.tlc-row{position:relative;padding:6px 0 2px}
.tlc-lab{position:sticky;left:12px;display:inline-flex;align-items:center;gap:6px;z-index:2;background:rgba(255,255,255,.92);border-radius:999px;padding:2px 10px 2px 2px;margin-left:12px}
.tlc-lab b{font-size:13.5px;color:#16244A;white-space:nowrap}.tlc-lab i{font-style:normal;font-size:11.5px;color:#8A97B8;font-weight:600;white-space:nowrap}
.tlc-track{position:relative;height:30px}
.tlc-life{position:absolute;top:10px;height:10px;border-radius:999px;background:var(--c);opacity:.85}
.tlc-life.nob{border-top-left-radius:0;border-bottom-left-radius:0;background:linear-gradient(90deg,transparent,var(--c) 18px)}
.tlc-life.nod{border-top-right-radius:0;border-bottom-right-radius:0;background:linear-gradient(90deg,var(--c) calc(100% - 18px),transparent)}
.tlc-life.nob.nod{background:linear-gradient(90deg,transparent,var(--c) 18px,var(--c) calc(100% - 18px),transparent)}
.tlc-dot{position:absolute;top:5px;width:20px;height:20px;margin-left:-10px;border-radius:50%;background:#fff;border:3px solid var(--c);cursor:pointer;padding:0;z-index:1;box-shadow:0 2px 6px rgba(22,36,74,.18)}
.tlc-dot.birth,.tlc-dot.death{width:12px;height:12px;margin-left:-6px;top:9px;background:var(--c);border-width:2px;border-color:#fff}
.tlc-dot.on{transform:scale(1.3);background:var(--c);box-shadow:0 0 0 4px rgba(30,80,230,.2);z-index:3}
.tlc-none{position:absolute;top:6px;left:16px;font-size:12px;color:#8A97B8}
.tlc-detail{margin:12px 0 0;padding:14px 16px!important;font-size:14px}
.tlc-detail>span{color:#8A97B8}
.tlc-detail>b{display:block;font-size:16px;margin-bottom:8px;color:#16244A}
.tlc-dr{display:grid;grid-template-columns:auto 1fr;gap:2px 9px;align-items:center;padding:6px 0;border-top:1px solid #EEF2F8}
.tlc-dr p{grid-column:2;margin:0;color:#33446E;line-height:1.45}
.tlc-dr strong{color:var(--c)}
.tlc-dr.dim{display:block;color:#8A97B8;font-size:13px}
/* 표시 색 고르기 */
.tlc-colorbox{padding:14px 16px!important;margin:0 0 14px;border-top:4px solid var(--c)!important}
.tlc-cbh{display:flex;align-items:center;gap:8px;margin:0 0 10px}.tlc-cbh b{font-size:15px;color:#16244A}.tlc-cbh .tlc-x{margin-left:auto}
.tlc-colorbox .folder-color-picker{display:flex;gap:10px;align-items:center;max-width:320px}
.tlc-colorbox .folder-color-picker input[type=text]{flex:1;min-width:0;text-transform:uppercase;font-variant-numeric:tabular-nums}
.tlc-mine{display:inline-flex;align-items:center;gap:8px;margin:12px 0 10px;padding:5px 12px 5px 5px;border-radius:999px;background:#fff;border:1.5px solid var(--c);box-shadow:0 2px 8px rgba(22,36,74,.06)}
.tlc-mine[hidden]{display:none}
.tlc-minec{width:26px;height:26px;border-radius:50%;background:var(--c);box-shadow:inset 0 0 0 2px rgba(255,255,255,.7)}
.tlc-mine b{font-size:13.5px;color:#16244A;font-variant-numeric:tabular-nums;letter-spacing:.02em}.tlc-mine em{font-style:normal;font-size:12px;color:#8A97B8}
.tlc-cba{margin-top:10px}
.tlc-cba{display:flex;align-items:center;gap:10px;flex-wrap:wrap}.tlc-cba span{font-size:12.5px;color:#8A97B8}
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
    paint([]);(window.archiveRecords?.all()||Promise.resolve([])).then(all=>paint(all.filter(r=>r.type!=='wcat'&&r.type!=='pcat'&&!(r.type==='relation'&&r.kind!=='board')&&[r.title,r.text,(r.tags||[]).join(' '),r.topic||''].join(' ').toLocaleLowerCase().includes(q)))).catch(()=>{});return}
   body.innerHTML=`<div id="areaToday">${window.archivePlan?'':`<div class="section-head"><div><h2>오늘</h2><h3>${new Date().getMonth()+1}월 ${new Date().getDate()}일 · 할 일과 기록을 한눈에</h3></div></div>
   <div class="area-today">
    <button type="button" class="panel area-tile" data-area="work/schedule">${icon('schedule')}<b>오늘 할 일</b><span>0개 · 일정 기능 준비 중</span></button>
    <button type="button" class="panel area-tile" data-area="records/diary">${icon('diary')}<b>오늘 일기</b><span>아직 없음 · 일기 기능 준비 중</span></button>
   </div>`}</div>
   <div class="section-head"><div><h2>영역</h2><h3>Scrap · Memories · Work · Story로 이동합니다.</h3></div></div>
   <div class="area-cards">
    <button type="button" class="panel area-card" data-area="scrap">${icon('scrap',26)}<div><strong>Scrap</strong><div class="muted">플랫폼 4개 · 폴더 ${nF}개 · 스크랩 ${nP}개</div></div><span class="muted">열기 →</span></button>
    <button type="button" class="panel area-card" data-area="records">${icon('records',26)}<div><strong>Memories</strong><div class="muted">메모 · 일기 · 브레인스토밍<span id="areaRecCount"></span></div></div><span class="muted">열기 →</span></button>
    <button type="button" class="panel area-card" data-area="work">${icon('work',26)}<div><strong>Work</strong><div class="muted">일정 · 프로젝트 · 목표<span id="areaWorkCount"></span></div></div><span class="muted">열기 →</span></button>
    <button type="button" class="panel area-card" data-area="story">${icon('story',26)}<div><strong>Story</strong><div class="muted">단어 · 캐릭터 · 관계도 · 인물<span id="areaStoryCount"></span></div></div><span class="muted">열기 →</span></button>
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
 tab.innerHTML=['scrap','records','work','story'].map(k=>`<button type="button" data-area="${k}" data-areatab="${k}"><b>${icon(k)}</b><span>${AREAS[k].name}</span></button>`).join('');
 const side=document.createElement('nav');side.className='area-side';side.setAttribute('aria-label','영역 이동');
 side.innerHTML=`<button type="button" class="area-side-home" data-area="home" data-areatab="home">${icon('home',20)}<span>Home</span></button>`+
  ['scrap','records','work','story'].map(k=>`<div class="area-side-g"><button type="button" class="area-side-a" data-area="${k}" data-areatab="${k}">${icon(k,20)}<span>${AREAS[k].name}</span></button>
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
}
for name, body in FILES.items():
    p = pathlib.Path(name)
    if not p.exists() or p.read_text(encoding='utf-8') != body:
        p.write_text(body, encoding='utf-8'); changed.append(name)

s0 = s
REPL = [
 ('<script src="./areas.js?v=kw-20261220"></script>', f'<link rel="stylesheet" href="./tl.css?v={MARK}"><script src="./tl.js?v={MARK}"></script><script src="./areas.js?v={MARK}"></script>'),
]
for old, new in REPL:
    if new in s: continue
    assert s.count(old) == 1, f'index.html에서 연결 위치를 찾지 못했습니다: {old} — 중단합니다.'
    s = s.replace(old, new)
if s != s0:
    shutil.copy(idx, f'index.html.before-tlc-{stamp}.bak')
    idx.write_text(s, encoding='utf-8'); changed.append('index.html')

assert hashlib.md5(guest.read_bytes()).hexdigest() == g_md5, '게스트 화면 파일이 바뀌었습니다. 중단합니다.'
print('변경된 파일:', ', '.join(changed) if changed else '없음 (이미 적용됨)')
print('게스트 화면(guest-app.html): 변경 없음')
