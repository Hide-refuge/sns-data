/* rel-20261219: Story 영역 3단계 — Relations(인물 관계도 배치판)
   - 배치판: Characters의 작품 키워드마다 자동으로 생기고, 직접 만들 수도 있음
   - 인물 카드를 끌어 배치 · 연결 모드에서 두 인물을 차례로 눌러 연결선 만들기 · 배치판 위 메모
   - 연결선: 관계 유형 · 방향 · 사건 일지(시점 · 사건 · 감정 키워드 · 강도 1~5) · 자유 메모
   - 감정선: 사건 일지의 강도를 시점 순 그래프 + 키워드로 표시
   - Diary · Memo에서 두 인물이 함께 나오는 기록의 감정 단어(Words 감정·정서 · 심리·내면)를 후보로 제시, 골라서 추가
   - 연결선은 인물 사이에 하나로 저장되어 어느 배치판에서나 같은 관계로 보임
   - link-20261220: People의 참고 인물을 연결된 캐릭터가 있는 배치판에 점선 테두리로 자동 표시 · 캐릭터와 '참고' 점선 · 끌어서 옮기기 · 배치판에서 숨기기 */
(()=>{
 if(window.SCRAP_GUEST_MODE)return;
 const R=()=>window.archiveRecords;
 const esc=s=>String(s??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
 const uid=()=>crypto.randomUUID?.()||Date.now()+'-'+Math.random().toString(36).slice(2);
 const hash=s=>{let h=2166136261;for(const c of String(s))h=Math.imul(h^c.charCodeAt(0),16777619)>>>0;return h.toString(36)};
 const TYPES=[['가족','#12A38A'],['연인','#E2557A'],['친구','#4F7BFF'],['동료','#3A9BD9'],['경쟁','#E8A33A'],['적대','#D63C3C'],['스승·제자','#9B5DE5'],['기타','#8A97B8']];
 const tColor=t=>(TYPES.find(x=>x[0]===t)||[0,'#7C8DB5'])[1];
 const DIRS=[['ab','→ 한쪽'],['ba','← 반대쪽'],['both','↔ 양쪽'],['none','— 없음']];
 const W=1200,H=820,NW=96;
 const COLORS=['#4F7BFF','#FF7A45','#12A38A','#9B5DE5','#E8A33A','#E2557A','#3A9BD9'];
 const colorOf=s=>{let h=0;for(const c of String(s||''))h=(h*31+c.charCodeAt(0))>>>0;return COLORS[h%COLORS.length]};
 const pav=p=>p.icon?`<img class="rav rpav" src="${esc(p.icon)}" alt="">`:`<span class="rav rpav">${esc((p.name||'?').trim().slice(0,1))}</span>`;
 const avatar=c=>c.cover?`<img class="rav" src="${esc(c.cover)}" alt="">`:`<span class="rav" style="background:${colorOf(c.name)}">${esc((c.name||'?').trim().slice(0,1))}</span>`;
 const cmpWhen=(a,b)=>String(a.when||'').localeCompare(String(b.when||''),'ko',{numeric:true})||String(a.at||'').localeCompare(String(b.at||''));
 /* ── 데이터 ── */
 let cache={chars:[],boards:[],links:[],recs:[],emo:[]};
 async function load(){await window.archiveMind?.load();const all=await R().all();const chars=all.filter(r=>r.type==='character');const rel=all.filter(r=>r.type==='relation');
  const saved=rel.filter(r=>r.kind==='board'),works=[...new Set(chars.flatMap(c=>c.works||[]))];
  const boards=[...saved];works.forEach(w=>{const id='rbw-'+hash(w);if(!boards.some(b=>b.id===id))boards.push({id,type:'relation',kind:'board',name:w,work:w,nodes:[],notes:[],hidden:[],virtual:true})});
  const words=all.filter(r=>r.type==='word');
  const emo=words.filter(w=>(w.cats||[]).some(id=>id==='wc-01'||id==='wc-02')||w.intensity);
  cache={chars,boards:boards.sort((a,b)=>String(a.name).localeCompare(String(b.name),'ko')),links:rel.filter(r=>r.kind==='link'),recs:all.filter(r=>r.type==='memo'||r.type==='diary'),emo,words,people:all.filter(r=>r.type==='person')};return cache}
 const ch=id=>cache.chars.find(c=>c.id===id);
 const linkOf=(a,b)=>cache.links.find(l=>(l.a===a&&l.b===b)||(l.a===b&&l.b===a));
 /* 배치판 인물: 저장된 위치 + 작품 키워드 인물 자동 추가 */
 function boardNodes(b){const nodes=(b.nodes||[]).filter(n=>ch(n.cid));const hid=new Set(b.hidden||[]);
  if(b.work)cache.chars.filter(c=>(c.works||[]).includes(b.work)&&!hid.has(c.id)&&!nodes.some(n=>n.cid===c.id)).forEach(c=>nodes.push({cid:c.id,auto:true}));
  const free=nodes.filter(n=>n.x==null),k=free.length;free.forEach((n,i)=>{const t=(i/Math.max(1,k))*Math.PI*2-Math.PI/2,r=Math.min(W,H)*0.32;n.x=Math.round(W/2+r*Math.cos(t)-NW/2);n.y=Math.round(H/2+r*Math.sin(t)-NW/2)});
  return nodes}
 /* 참고 인물(People): 배치판 캐릭터와 연결된 인물만 · 숨긴 인물 제외 · 위치는 저장값, 없으면 첫 연결 캐릭터 오른쪽 위 */
 function boardPeople(b,nodes){const ids=new Set(nodes.map(n=>n.cid)),hid=new Set(b.phide||[]),saved=b.pnodes||[];const used={};
  return (cache.people||[]).filter(p=>!hid.has(p.id)&&(p.chars||[]).some(c=>ids.has(c))).sort((a,b)=>String(a.name).localeCompare(String(b.name),'ko')).map(p=>{const cs=(p.chars||[]).filter(c=>ids.has(c));const sv=saved.find(x=>x.pid===p.id);
   if(sv)return {pid:p.id,p,cs,x:sv.x,y:sv.y};const n=nodes.find(x=>x.cid===cs[0]);const k=used[cs[0]]=(used[cs[0]]||0)+1;
   return {pid:p.id,p,cs,x:Math.max(0,Math.min(W-NW,n.x+NW+44+(k-1)*16)),y:Math.max(0,Math.min(H-NW-24,n.y-70+(k-1)*100))}})}
 function toast(t){let el=document.getElementById('planToast');if(!el){el=document.createElement('div');el.id='planToast';el.className='plan-toast';el.setAttribute('aria-live','polite');document.body.append(el)}
  el.textContent=t;el.classList.add('show');clearTimeout(el._t);el._t=setTimeout(()=>el.classList.remove('show'),2600)}
 const refresh=()=>window.archiveRefresh?.();
 async function saveBoard(b,nodes){const rec={id:b.id,type:'relation',kind:'board',name:b.name,work:b.work||'',nodes:(nodes||b.nodes||[]).map(n=>({cid:n.cid,x:Math.round(n.x),y:Math.round(n.y)})),notes:b.notes||[],hidden:b.hidden||[],pnodes:(b.pnodes||[]).map(n=>({pid:n.pid,x:Math.round(n.x),y:Math.round(n.y)})),phide:b.phide||[],title:b.name,text:(b.notes||[]).map(n=>n.text).join(' ')};
  if(b.createdAt)rec.createdAt=b.createdAt;await R().put(rec);Object.assign(b,rec,{virtual:false});return b}
 async function saveLink(l){l.type='relation';l.kind='link';l.text=[l.memo,(l.events||[]).map(e=>e.text+' '+(e.kw||[]).join(' ')).join(' ')].filter(Boolean).join(' ');await R().put(l);return l}
 /* 감정선 그래프 */
 function graph(events,w=320,h=110,mini){const ev=[...(events||[])].filter(e=>e.lvl).sort(cmpWhen);if(!ev.length)return mini?'':'<p class="pday-none">사건 일지에 감정 강도를 적으면 감정선이 그려집니다.</p>';
  const px=36,py=mini?6:18,iw=w-px*2,ih=h-py*2,x=i=>px+(ev.length===1?iw/2:iw*i/(ev.length-1)),y=v=>py+ih*(1-(v-1)/4);
  const d=ev.map((e,i)=>`${i?'L':'M'}${x(i).toFixed(1)},${y(e.lvl).toFixed(1)}`).join(' ');
  return `<svg class="rgraph ${mini?'mini':''}" viewBox="0 0 ${w} ${h}" role="img" aria-label="감정선: ${esc(ev.map(e=>(e.when||'')+' '+(e.kw||[]).join('·')+' '+e.lvl).join(', '))}">
   ${mini?'':[1,3,5].map(v=>`<line x1="${px}" x2="${w-px}" y1="${y(v)}" y2="${y(v)}" class="rg-grid"/><text x="${px-8}" y="${y(v)+4}" class="rg-ax" text-anchor="end">${v}</text>`).join('')}
   <path d="${d}" class="rg-line"/>${ev.map((e,i)=>`<circle cx="${x(i)}" cy="${y(e.lvl)}" r="${mini?2.6:4.5}" class="rg-dot"/>${mini?'':`<text x="${x(i)}" y="${y(e.lvl)-10}" text-anchor="middle" class="rg-kw">${esc((e.kw||[])[0]||'')}</text><text x="${x(i)}" y="${h-2}" text-anchor="middle" class="rg-ax">${esc(String(e.when||'').slice(0,6))}</text>`}`).join('')}</svg>`}
 /* ── 배치판 목록 ── */
 async function viewRelations(v){await load();
  v.insertAdjacentHTML('beforeend',`<div class="wtools"><span class="pdiary-sum">배치판 ${cache.boards.length}개 · 마인드맵 ${window.archiveMind?.count()||0}개 · 관계 ${cache.links.length}개</span><span class="mm-btns"><button type="button" class="btn primary" data-rboard-new>＋ 배치판</button>${window.archiveMind?'<button type="button" class="btn" data-mm-new>＋ 마인드맵</button>':''}</span></div>`);
  if(!cache.boards.length&&!window.archiveMind?.count()){v.insertAdjacentHTML('beforeend',`<div class="panel area-empty"><b>아직 배치판이 없습니다</b><p>Characters에서 작품 키워드를 붙이면 작품마다 배치판이 자동으로 생깁니다. ＋ 배치판으로 직접 만들 수도 있습니다.</p></div>`);return}
  v.insertAdjacentHTML('beforeend',`<div class="rboards">${cache.boards.map(b=>{const ns=boardNodes(b),ids=new Set(ns.map(n=>n.cid)),ls=cache.links.filter(l=>ids.has(l.a)&&ids.has(l.b));
   return `<button type="button" class="panel rbcard" data-rboard-open="${esc(b.id)}"><span class="rbcard-t">${b.work?'📖 ':''}<b>${esc(b.name)}</b>${b.virtual?'<em>자동</em>':''}</span><span class="rbcard-av">${ns.slice(0,6).map(n=>avatar(ch(n.cid))).join('')}${ns.length>6?`<i>+${ns.length-6}</i>`:''}</span><span class="rbcard-m">인물 ${ns.length}명 · 관계 ${ls.length}개</span></button>`}).join('')}${window.archiveMind?.cards()||''}</div>`)}
 /* ── 배치판 페이지 ── */
 const view={zoom:0,linking:null,mode:'move'};
 async function viewBoardPage(v,id){await load();if(window.archiveMind?.has(id))return window.archiveMind.viewPage(v,id);const b=cache.boards.find(x=>x.id===id);
  if(!b){window.archiveCrumb?.([['story','Story'],['story/relations','Relations'],['','찾을 수 없음']]);v.innerHTML='<div class="panel area-empty"><b>배치판을 찾지 못했습니다</b><p>작품 키워드가 바뀌었거나 삭제되었습니다.</p><button type="button" class="btn" data-area="story/relations">Relations로</button></div>';return}
  window.archiveCrumb?.([['story','Story'],['story/relations','Relations'],['',b.name]]);
  const nodes=boardNodes(b),ids=new Set(nodes.map(n=>n.cid)),links=cache.links.filter(l=>ids.has(l.a)&&ids.has(l.b)),ppl=boardPeople(b,nodes);
  const z0=view.zoom||fitZoom(v),inv=invOf(z0);
  const pos=id=>{const n=nodes.find(x=>x.cid===id);return {x:n.x+NW/2,y:n.y+32}};
  v.innerHTML=`<div class="wpage-h"><div><span class="wst big">${b.work?'작품 배치판':'배치판'}${b.virtual?' · 자동':''}</span><h2>${b.work?'📖 ':''}${esc(b.name)}</h2><h3>인물 ${nodes.length}명 · 관계 ${links.length}개</h3></div>${b.virtual?'':`<button type="button" class="btn" data-rboard-edit="${esc(b.id)}">편집</button>`}</div>
   <div class="rtools"><div class="wtoggle" role="group" aria-label="배치판 도구"><button type="button" data-rmode="move" class="${view.mode==='move'?'on':''}">✋ 옮기기</button><button type="button" data-rmode="link" class="${view.mode==='link'?'on':''}">🔗 연결</button></div>
    <button type="button" class="btn" data-rnode-add="${esc(b.id)}">＋ 인물</button><button type="button" class="btn" data-rnote-add="${esc(b.id)}">＋ 메모</button>${(b.phide||[]).length?`<button type="button" class="btn" data-rpunhide="${esc(b.id)}">숨긴 참고 인물 ${b.phide.length}명 다시 보기</button>`:''}
    <span class="rzoom"><button type="button" data-rzoom="-1" aria-label="축소">−</button><button type="button" data-rzoom="0" aria-label="화면에 맞추기">맞춤</button><button type="button" data-rzoom="1" aria-label="확대">＋</button></span></div>
   ${view.mode==='link'?`<p class="rhint">${view.linking?`<b>${esc(ch(view.linking)?.name||'')}</b>와(과) 연결할 인물을 누르세요.`:'연결할 두 인물을 차례로 누르세요. 이미 있는 연결선을 누르면 관계를 고칠 수 있습니다.'}</p>`:''}
   <div class="rwrap" id="rWrap"><div class="rstage" id="rStage" style="width:${W}px;height:${H}px">
    <svg class="rlines" width="${W}" height="${H}" viewBox="0 0 ${W} ${H}"><defs>${TYPES.concat([['x','#7C8DB5']]).map(([t,c],i)=>`<marker id="rm${i}" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" fill="${c}"/></marker>`).join('')}</defs>
     ${ppl.flatMap(pn=>pn.cs.map(cid=>{const p={x:pn.x+NW/2,y:pn.y+32},q=pos(cid);return `<line x1="${p.x}" y1="${p.y}" x2="${q.x}" y2="${q.y}" class="rl-ref"/>`})).join('')}
     ${links.map(l=>{const p=pos(l.a),q=pos(l.b),dx=q.x-p.x,dy=q.y-p.y,len=Math.hypot(dx,dy)||1,ux=dx/len,uy=dy/len,o=NW/2+4;const oo=(36)*inv;const x1=p.x+ux*oo,y1=p.y+uy*oo,x2=q.x-ux*oo,y2=q.y-uy*oo;
      const mi=Math.max(0,TYPES.findIndex(t=>t[0]===l.rtype));const mk=TYPES.some(t=>t[0]===l.rtype)?mi:TYPES.length;const c=tColor(l.rtype);
      return `<g class="rline" data-rlink="${esc(l.id)}"><line x1="${x1}" y1="${y1}" x2="${x2}" y2="${y2}" class="rl-hit"/><line x1="${x1}" y1="${y1}" x2="${x2}" y2="${y2}" stroke="${c}" class="rl" ${['ab','both'].includes(l.dir)?`marker-end="url(#rm${mk})"`:''} ${['ba','both'].includes(l.dir)?`marker-start="url(#rm${mk})"`:''}/></g>`}).join('')}</svg>
    ${links.map(l=>{const p=pos(l.a),q=pos(l.b);const last=[...(l.events||[])].sort(cmpWhen).pop();return `<button type="button" class="rlabel" data-rlink="${esc(l.id)}" style="left:${(p.x+q.x)/2}px;top:${(p.y+q.y)/2}px;--c:${tColor(l.rtype)}">${esc(l.rtype||'관계')}${last&&(last.kw||[])[0]?` · ${esc(last.kw[0])}`:''}${(l.events||[]).length?`<i>${l.events.length}</i>`:''}</button>`}).join('')}
    ${(b.notes||[]).map(n=>`<div class="rnote" data-rnote="${esc(n.id)}" style="left:${n.x}px;top:${n.y}px"><p>${esc(n.text).replace(/\n/g,'<br>')}</p></div>`).join('')}
    ${nodes.map(n=>{const c=ch(n.cid);return `<div class="rnode ${view.linking===c.id?'sel':''}" data-rnode="${esc(c.id)}" style="left:${n.x}px;top:${n.y}px">${avatar(c)}<b>${esc(c.name)}</b>${c.role?`<em>${esc(c.role)}</em>`:''}</div>`}).join('')}
    ${ppl.map(pn=>`<div class="rpnode" data-rperson="${esc(pn.pid)}" style="left:${pn.x}px;top:${pn.y}px">${pav(pn.p)}<b>${esc(pn.p.name)}</b><em>참고 인물</em></div>`).join('')}
   </div></div>
   <section class="pday-sec"><div class="pday-h"><h4>관계 · 감정선 <span>${links.length}</span></h4></div>
    ${links.length?`<div class="rlist">${links.map(l=>{const A=ch(l.a),B=ch(l.b),arrow={ab:'→',ba:'←',both:'↔',none:'—'}[l.dir||'none'];const ev=[...(l.events||[])].sort(cmpWhen);
     return `<button type="button" class="panel rlcard" data-rlink="${esc(l.id)}"><span class="rlcard-t"><b>${esc(A?.name)}</b> <i>${arrow}</i> <b>${esc(B?.name)}</b><em style="--c:${tColor(l.rtype)}">${esc(l.rtype||'관계 미정')}</em></span>${graph(l.events,280,42,true)}<span class="rlcard-m">${ev.length?ev.map(e=>(e.kw||[])[0]).filter(Boolean).slice(-4).join(' → ')||`사건 ${ev.length}개`:'사건 일지 없음'}</span></button>`}).join('')}</div>`:'<p class="pday-none">연결 모드에서 두 인물을 차례로 누르면 연결선이 생깁니다.</p>'}</section>`;
  b._ppl=ppl;setupStage(v,b,nodes)}
 /* 화면에 맞춘 배율 — 휴대폰은 너무 작아지지 않게 0.5 이상(좌우로 밀어서 보기), 인물·라벨은 배율의 역수만큼 키워 읽기 쉽게 */
 function fitZoom(wrap){const w=(wrap.clientWidth||360)-4;return Math.min(1,Math.max(w<700?.5:.35,w/W))}
 const invOf=z=>Math.min(1.7,Math.max(1,1/z));
 function setupStage(v,b,nodes){const wrap=v.querySelector('#rWrap'),stage=v.querySelector('#rStage');if(!wrap||!stage)return;
  const apply=()=>{const z=view.zoom||fitZoom(wrap);stage.style.transform=`scale(${z})`;stage.style.setProperty('--inv',invOf(z));wrap.style.height=Math.round(H*z+4)+'px';stage.dataset.z=z;
   if(view.centered!==b.id+'|'+z){view.centered=b.id+'|'+z;wrap.scrollLeft=Math.max(0,(W*z-wrap.clientWidth)/2)}};apply();
  let drag=null;
  const z=()=>Number(stage.dataset.z)||1;
  stage.addEventListener('pointerdown',e=>{const el=e.target.closest('.rnode,.rnote,.rpnode');if(!el||(view.mode!=='move'&&!el.dataset.rperson))return;e.preventDefault();el.setPointerCapture(e.pointerId);
   drag={el,id:el.dataset.rnode||el.dataset.rnote||el.dataset.rperson,note:!!el.dataset.rnote,person:!!el.dataset.rperson,sx:e.clientX,sy:e.clientY,ox:parseFloat(el.style.left),oy:parseFloat(el.style.top),moved:false}});
  stage.addEventListener('pointermove',e=>{if(!drag)return;const dx=(e.clientX-drag.sx)/z(),dy=(e.clientY-drag.sy)/z();if(Math.abs(dx)+Math.abs(dy)>3)drag.moved=true;
   const x=Math.max(0,Math.min(W-(drag.note?150:NW),drag.ox+dx)),y=Math.max(0,Math.min(H-(drag.note?60:NW+24),drag.oy+dy));drag.el.style.left=x+'px';drag.el.style.top=y+'px'});
  const end=async()=>{if(!drag)return;const d=drag;drag=null;if(!d.moved){d.el.dispatchEvent(new CustomEvent('rtap',{bubbles:true}));return}
   const x=parseFloat(d.el.style.left),y=parseFloat(d.el.style.top);
   if(d.person){b.pnodes=[...(b.pnodes||[]).filter(n=>n.pid!==d.id),{pid:d.id,x,y}];await saveBoard(b,nodes)}
   else if(d.note){const n=(b.notes||[]).find(n=>n.id===d.id);if(n){n.x=Math.round(x);n.y=Math.round(y)}await saveBoard(b,nodes)}
   else{const n=nodes.find(n=>n.cid===d.id);if(n){n.x=x;n.y=y}await saveBoard(b,nodes)}refresh()};
  stage.addEventListener('pointerup',end);stage.addEventListener('pointercancel',()=>{drag=null});
  stage.addEventListener('rtap',e=>{const n=e.target.closest('.rnode,.rnote,.rpnode');if(n?.dataset.rperson)openPerson(n.dataset.rperson,b,nodes);else if(n?.dataset.rnode)openChar(n.dataset.rnode,b);else if(n?.dataset.rnote)noteSheet(b,n.dataset.rnote,nodes)});
  wrap.addEventListener('click',async e=>{if(view.mode!=='link')return;const n=e.target.closest('.rnode');if(!n)return;e.preventDefault();e.stopPropagation();const id=n.dataset.rnode;
   if(!view.linking){view.linking=id;refresh();return}if(view.linking===id){view.linking=null;refresh();return}
   const a=view.linking;view.linking=null;let l=linkOf(a,id);if(!l){l=await saveLink({id:uid(),a,b:id,rtype:'',dir:'both',memo:'',events:[]});cache.links.push(l)}refresh();linkSheet(l.id)})}
 function openPerson(pid,b,nodes){const p=(cache.people||[]).find(x=>x.id===pid);if(!p)return;const ids=new Set(nodes.map(n=>n.cid));const cs=(p.chars||[]).map(ch).filter(c=>c&&ids.has(c.id));
  const wrap=document.createElement('div');wrap.className='memo-sheet plan-sheet';wrap.setAttribute('role','dialog');document.body.append(wrap);document.body.classList.add('memo-open');
  const close=()=>{wrap.remove();document.body.classList.remove('memo-open')};
  wrap.innerHTML=`<div class="memo-panel plan-panel"><div class="memo-top"><button type="button" class="memo-x" data-o="close" aria-label="닫기">✕</button><span class="memo-kind">참고 인물</span><span class="memo-state"></span></div>
   <div class="ropen">${pav(p)}<div><b>${esc(p.name)}</b>${p.alias?` <em>${esc(p.alias)}</em>`:''}<p>${esc(p.desc||'')}</p></div></div>
   <h4 class="memo-h">이 배치판에서 참고한 캐릭터 <span>${cs.length}</span></h4>${cs.map(c=>`<div class="area-row"><span class="area-row-t">${esc(c.name)}</span><span class="area-row-m">${esc(c.role||'')}</span></div>`).join('')}
   <div class="plan-actions ropen-a"><button type="button" class="btn" data-o="hide">배치판에서 숨기기</button><button type="button" class="btn primary" data-o="page">인물 페이지</button></div></div>`;
  wrap.addEventListener('click',async e=>{const x=e.target.closest('[data-o]');if(!x)return;const k=x.dataset.o;if(k==='close')return close();
   if(k==='page'){close();const st=window.archiveArea;st.item=pid;window.archiveShow?.('person');return}
   if(k==='hide'){b.phide=[...new Set([...(b.phide||[]),pid])];b.pnodes=(b.pnodes||[]).filter(n=>n.pid!==pid);await saveBoard(b,nodes);close();toast('배치판에서 숨겼습니다. 인물과 연결은 그대로입니다.');refresh()}})}
 function openChar(cid,b){const c=ch(cid);if(!c)return;
  const wrap=document.createElement('div');wrap.className='memo-sheet plan-sheet';wrap.setAttribute('role','dialog');document.body.append(wrap);document.body.classList.add('memo-open');
  const close=()=>{wrap.remove();document.body.classList.remove('memo-open')};const ls=cache.links.filter(l=>l.a===cid||l.b===cid);
  wrap.innerHTML=`<div class="memo-panel plan-panel"><div class="memo-top"><button type="button" class="memo-x" data-o="close" aria-label="닫기">✕</button><span class="memo-kind">${esc(c.name)}</span><span class="memo-state"></span></div>
   <div class="ropen">${avatar(c)}<div><b>${esc(c.name)}</b>${c.role?` <em>${esc(c.role)}</em>`:''}<p>${esc(c.intro||'')}</p></div></div>
   <h4 class="memo-h">관계 <span>${ls.length}</span></h4>${ls.map(l=>{const o=ch(l.a===cid?l.b:l.a);return `<button type="button" class="area-row" data-o="link" data-v="${esc(l.id)}"><span class="area-row-t">${esc(o?.name||'')} · ${esc(l.rtype||'관계 미정')}</span><span class="area-row-m">사건 ${(l.events||[]).length}개</span></button>`}).join('')||'<p class="pday-none">아직 연결선이 없습니다.</p>'}
   <div class="plan-actions ropen-a"><button type="button" class="btn" data-o="hide">배치판에서 빼기</button><button type="button" class="btn primary" data-o="page">캐릭터 페이지</button></div></div>`;
  wrap.addEventListener('click',async e=>{const x=e.target.closest('[data-o]');if(!x)return;const k=x.dataset.o;if(k==='close')return close();
   if(k==='link'){close();linkSheet(x.dataset.v);return}
   if(k==='page'){close();const st=window.archiveArea;st.item=cid;window.archiveShow?.('char');return}
   if(k==='hide'){const nodes=boardNodes(b).filter(n=>n.cid!==cid);if(b.work)b.hidden=[...new Set([...(b.hidden||[]),cid])];await saveBoard(b,nodes);close();toast('배치판에서 뺐습니다. 캐릭터와 관계는 그대로입니다.');refresh()}})}
 /* ── 연결선 편집 ── */
 function candidates(l){const A=ch(l.a),B=ch(l.b);if(!A||!B)return [];const nm=c=>[c.name,c.alias].filter(Boolean);
  const has=(t,c)=>nm(c).some(n=>n&&t.includes(n));const used=new Set((l.events||[]).map(e=>e.src).filter(Boolean));const out=[];
  for(const r of cache.recs){const t=String(r.text||'');if(!has(t,A)||!has(t,B))continue;
   for(const w of cache.emo){if(!w.term||!t.includes(w.term))continue;const key=r.id+'|'+w.id;if(used.has(key))continue;const i=t.indexOf(w.term);
    out.push({key,rid:r.id,kind:r.type==='diary'?'일기':'메모',title:r.title||(r.date?r.date+' 일기':'제목 없음'),date:r.date||String(r.updatedAt||'').slice(0,10),term:w.term,lvl:w.intensity||3,snip:t.slice(Math.max(0,i-24),i+w.term.length+24)})}}
  return out.slice(0,20)}
 async function linkSheet(id){await load();const l=JSON.parse(JSON.stringify(cache.links.find(x=>x.id===id)||{}));if(!l.id)return;const A=ch(l.a),B=ch(l.b);
  let fm={when:'',text:'',kw:[],lvl:3,src:''};
  const wrap=document.createElement('div');wrap.className='memo-sheet plan-sheet rlink-sheet';wrap.setAttribute('role','dialog');wrap.setAttribute('aria-modal','true');document.body.append(wrap);document.body.classList.add('memo-open');
  const close=()=>{wrap.remove();document.body.classList.remove('memo-open')};
  const kwOpts=()=>[...new Set([...cache.emo.map(w=>w.term),...cache.links.flatMap(x=>(x.events||[]).flatMap(e=>e.kw||[])),...fm.kw])].slice(0,40);
  const keep=()=>{const q=s=>wrap.querySelector(`[data-l-in="${s}"]`);if(q('memo'))l.memo=q('memo').value;if(q('when')){fm.when=q('when').value;fm.text=q('text').value}const r=q('rtypeIn');if(r&&r.value.trim())l.rtype=r.value.trim()};
  const draw=()=>{const ev=[...(l.events||[])].sort(cmpWhen),cands=candidates(l);
   wrap.innerHTML=`<div class="memo-panel plan-panel"><div class="memo-top"><button type="button" class="memo-x" data-l="close" aria-label="닫기">✕</button><span class="memo-kind">${esc(A?.name)} · ${esc(B?.name)}</span><span class="memo-state"></span><button type="button" class="memo-ic danger" data-l="del" aria-label="연결선 삭제">🗑</button></div>
    <div class="plan-field"><label>관계 유형</label><div class="plan-chips">${TYPES.map(([t,c])=>`<button type="button" data-l="rtype" data-v="${esc(t)}" class="${l.rtype===t?'on':''}" style="--c:${c}">${esc(t)}</button>`).join('')}${l.rtype&&!TYPES.some(t=>t[0]===l.rtype)?`<button type="button" class="on" data-l="rtype" data-v="${esc(l.rtype)}">${esc(l.rtype)}</button>`:''}</div><input class="wtag-add" data-l-in="rtypeIn" placeholder="+ 직접 입력 (Enter)"></div>
    <div class="plan-field"><label>방향 <small>${esc(A?.name)} → ${esc(B?.name)} 기준</small></label><div class="plan-chips">${DIRS.map(([k,n])=>`<button type="button" data-l="dir" data-v="${k}" class="${(l.dir||'none')===k?'on':''}">${n}</button>`).join('')}</div></div>
    <div class="plan-field"><label>감정선</label><div class="panel rgraph-box">${graph(l.events,340,130)}</div></div>
    <div class="plan-field"><label>사건 일지 <small>시점 순</small></label>
     <div class="rev">${ev.map(e=>`<div class="rev-r"><span class="ctl-w">${esc(e.when||'—')}</span><div><p>${esc(e.text)}</p><span class="rev-k">${(e.kw||[]).map(k=>`<i>${esc(k)}</i>`).join('')}${e.lvl?`<b>강도 ${e.lvl}</b>`:''}${e.src?'<em>기록에서 가져옴</em>':''}</span></div><button type="button" class="cwc-x" data-l="evdel" data-v="${esc(e.id)}" aria-label="삭제">×</button></div>`).join('')||'<p class="pday-none">아직 사건이 없습니다.</p>'}</div>
     <div class="rev-add"><div class="ctl-add"><input class="wline" data-l-in="when" placeholder="시점 (예: 1부, 7살)" value="${esc(fm.when)}" maxlength="30"><input class="wline" data-l-in="text" placeholder="사건 · 상황" value="${esc(fm.text)}" maxlength="300"></div>
      <div class="plan-chips rkw">${kwOpts().map(k=>`<button type="button" data-l="kw" data-v="${esc(k)}" class="${fm.kw.includes(k)?'on':''}">${esc(k)}</button>`).join('')}<input class="wtag-add" data-l-in="kwIn" placeholder="+ 감정 키워드 (Enter)"></div>
      <div class="plan-chips"><span class="rlvl-l">감정 강도</span>${[1,2,3,4,5].map(n=>`<button type="button" data-l="lvl" data-v="${n}" class="${fm.lvl===n?'on':''}">${n}</button>`).join('')}<button type="button" class="btn primary" data-l="evadd">사건 추가</button></div></div></div>
    ${cands.length?`<div class="plan-field"><label>Diary · Memo에서 찾은 감정 키워드 후보 <small>두 인물이 함께 나오는 기록 · 눌러서 일지에 추가</small></label><div class="rcands">${cands.map(c=>`<button type="button" class="rcand" data-l="cand" data-v="${esc(c.key)}"><b>${esc(c.term)}</b><span>${esc(c.kind)} · ${esc(c.title)} · ${esc(c.date)}</span><em>…${esc(c.snip)}…</em></button>`).join('')}</div></div>`:''}
    <div class="plan-field"><label>자유 메모</label><textarea class="wta" data-l-in="memo" rows="3">${esc(l.memo||'')}</textarea></div>
    <div class="plan-actions"><button type="button" class="btn primary" data-l="save">저장</button></div></div>`};
  draw();
  const redraw=()=>{const y=wrap.querySelector('.memo-panel')?.scrollTop||0;draw();const p=wrap.querySelector('.memo-panel');if(p)p.scrollTop=y};
  wrap.addEventListener('keydown',e=>{if(e.key==='Escape')close();if(e.key!=='Enter'||e.isComposing)return;
   if(e.target.matches('[data-l-in="kwIn"]')){e.preventDefault();keep();const t=e.target.value.trim();if(t&&!fm.kw.includes(t))fm.kw.push(t);redraw()}
   if(e.target.matches('[data-l-in="rtypeIn"]')){e.preventDefault();keep();redraw()}
   if(e.target.matches('[data-l-in="text"]')){e.preventDefault();wrap.querySelector('[data-l="evadd"]').click()}});
  wrap.addEventListener('click',async e=>{const b=e.target.closest('[data-l]');if(!b)return;const k=b.dataset.l,v=b.dataset.v;if(k==='close')return close();keep();
   if(k==='rtype'){l.rtype=l.rtype===v?'':v;redraw();return}
   if(k==='dir'){l.dir=v;redraw();return}
   if(k==='kw'){fm.kw=fm.kw.includes(v)?fm.kw.filter(x=>x!==v):[...fm.kw,v];redraw();return}
   if(k==='lvl'){fm.lvl=Number(v);redraw();return}
   if(k==='evadd'){if(!fm.text.trim()&&!fm.kw.length){wrap.querySelector('[data-l-in="text"]').focus();toast('사건이나 감정 키워드를 적어 주세요.');return}
    l.events=[...(l.events||[]),{id:uid(),when:fm.when.trim(),text:fm.text.trim(),kw:fm.kw,lvl:fm.lvl,src:fm.src,at:new Date().toISOString()}];fm={when:fm.when,text:'',kw:[],lvl:3,src:''};await saveLink(l);redraw();toast('사건 일지에 추가했습니다.');return}
   if(k==='evdel'){l.events=(l.events||[]).filter(x=>x.id!==v);await saveLink(l);redraw();return}
   if(k==='cand'){const c=candidates(l).find(x=>x.key===v);if(!c)return;fm={when:c.date||'',text:`${c.kind} '${c.title}'에서: …${c.snip}…`,kw:[c.term],lvl:c.lvl,src:c.key};redraw();wrap.querySelector('[data-l-in="text"]')?.focus();toast('사건 칸에 채웠습니다. 확인 후 사건 추가를 눌러 주세요.');return}
   if(k==='del'){if(!confirm('이 연결선을 삭제할까요? 사건 일지도 함께 지워집니다.'))return;l.deletedAt=new Date().toISOString();await R().put(l);close();toast('연결선을 삭제했습니다.');refresh();return}
   if(k==='save'){await saveLink(l);close();toast('저장했습니다.');refresh()}});
 }
 /* ── 인물 추가 · 메모 · 배치판 편집 ── */
 async function addNodes(bid){await load();if(window.archiveMind?.has(bid))return window.archiveMind.addChild();const b=cache.boards.find(x=>x.id===bid);if(!b)return;const nodes=boardNodes(b),have=new Set(nodes.map(n=>n.cid));const pick=new Set();
  const wrap=document.createElement('div');wrap.className='memo-sheet plan-sheet';wrap.setAttribute('role','dialog');document.body.append(wrap);document.body.classList.add('memo-open');
  const close=()=>{wrap.remove();document.body.classList.remove('memo-open')};const rest=cache.chars.filter(c=>!have.has(c.id)).sort((a,b)=>String(a.name).localeCompare(String(b.name),'ko'));
  wrap.innerHTML=`<div class="memo-panel plan-panel"><div class="memo-top"><button type="button" class="memo-x" data-n="close" aria-label="닫기">✕</button><span class="memo-kind">인물 놓기 · ${esc(b.name)}</span><span class="memo-state"></span></div>
   <div class="cpicks">${rest.map(c=>`<button type="button" class="cpick rpick" data-n="c" data-v="${esc(c.id)}">${avatar(c)}<b>${esc(c.name)}</b><span>${esc([c.role,(c.works||[]).join(', ')].filter(Boolean).join(' · '))}</span></button>`).join('')||'<p class="pday-none">놓을 수 있는 캐릭터가 모두 배치판에 있습니다. Characters에서 새 캐릭터를 만들어 주세요.</p>'}</div>
   <div class="plan-actions"><button type="button" class="btn primary" data-n="done">놓기</button></div></div>`;
  wrap.addEventListener('click',async e=>{const x=e.target.closest('[data-n]');if(!x)return;const k=x.dataset.n;if(k==='close')return close();
   if(k==='c'){const v=x.dataset.v;pick.has(v)?pick.delete(v):pick.add(v);x.classList.toggle('on');return}
   if(k==='done'){if(!pick.size)return close();let i=0;for(const cid of pick){nodes.push({cid,x:40+(i%6)*130,y:H-NW-50-Math.floor(i/6)*130});i++}b.hidden=(b.hidden||[]).filter(h=>!pick.has(h));await saveBoard(b,nodes);close();toast(`인물 ${pick.size}명을 놓았습니다.`);refresh()}})}
 async function noteSheet(b,nid,nodes){const n=nid?(b.notes||[]).find(x=>x.id===nid):null;
  const wrap=document.createElement('div');wrap.className='memo-sheet plan-sheet';wrap.setAttribute('role','dialog');document.body.append(wrap);document.body.classList.add('memo-open');
  const close=()=>{wrap.remove();document.body.classList.remove('memo-open')};
  wrap.innerHTML=`<div class="memo-panel plan-panel"><div class="memo-top"><button type="button" class="memo-x" data-m="close" aria-label="닫기">✕</button><span class="memo-kind">배치판 메모</span><span class="memo-state"></span>${n?'<button type="button" class="memo-ic danger" data-m="del" aria-label="메모 삭제">🗑</button>':''}</div>
   <textarea class="wta" data-m-in rows="5" placeholder="필요한 곳에 붙여 둘 메모">${esc(n?.text||'')}</textarea><div class="plan-actions"><button type="button" class="btn primary" data-m="save">${n?'저장':'붙이기'}</button></div></div>`;
  setTimeout(()=>wrap.querySelector('[data-m-in]')?.focus(),40);
  wrap.addEventListener('click',async e=>{const x=e.target.closest('[data-m]');if(!x)return;const k=x.dataset.m;if(k==='close')return close();const t=wrap.querySelector('[data-m-in]').value.trim();
   if(k==='del'){b.notes=(b.notes||[]).filter(y=>y.id!==nid);await saveBoard(b,nodes||boardNodes(b));close();refresh();return}
   if(k==='save'){if(!t)return close();if(n)n.text=t;else b.notes=[...(b.notes||[]),{id:uid(),text:t,x:W/2-75,y:24+((b.notes||[]).length%5)*70}];await saveBoard(b,nodes||boardNodes(b));close();refresh()}})}
 async function boardSheet(b){await load();const isNew=!b;b=b?{...b}:{id:'rb-'+uid(),name:'',work:'',nodes:[],notes:[],hidden:[]};const works=[...new Set(cache.chars.flatMap(c=>c.works||[]))];
  const wrap=document.createElement('div');wrap.className='memo-sheet plan-sheet';wrap.setAttribute('role','dialog');document.body.append(wrap);document.body.classList.add('memo-open');
  const close=()=>{wrap.remove();document.body.classList.remove('memo-open')};
  wrap.innerHTML=`<div class="memo-panel plan-panel"><div class="memo-top"><button type="button" class="memo-x" data-b="close" aria-label="닫기">✕</button><span class="memo-kind">배치판</span><span class="memo-state"></span>${isNew?'':'<button type="button" class="memo-ic danger" data-b="del" aria-label="배치판 삭제">🗑</button>'}</div>
   <input class="memo-title" data-b-in="name" value="${esc(b.name)}" placeholder="배치판 이름 (예: 1부 관계, 가문 관계도)" maxlength="40">
   <div class="plan-field"><label>작품 키워드 <small>(고르면 그 작품 인물이 자동으로 놓입니다)</small></label><div class="plan-chips"><button type="button" data-b="work" data-v="" class="${!b.work?'on':''}">선택 안 함</button>${works.map(w=>`<button type="button" data-b="work" data-v="${esc(w)}" class="${b.work===w?'on':''}">📖 ${esc(w)}</button>`).join('')}</div></div>
   <div class="plan-actions"><button type="button" class="btn primary" data-b="save">${isNew?'만들기':'저장'}</button></div></div>`;
  setTimeout(()=>wrap.querySelector('[data-b-in]')?.focus(),40);
  wrap.addEventListener('click',async e=>{const x=e.target.closest('[data-b]');if(!x)return;const k=x.dataset.b;if(k==='close')return close();b.name=wrap.querySelector('[data-b-in]').value.trim();
   if(k==='work'){b.work=x.dataset.v;wrap.querySelectorAll('[data-b="work"]').forEach(y=>y.classList.toggle('on',y===x));return}
   if(k==='del'){if(!confirm(`'${b.name}' 배치판을 삭제할까요? 캐릭터와 연결선은 그대로 남습니다.`))return;await R().put({...b,type:'relation',kind:'board',deletedAt:new Date().toISOString()});close();window.archiveShow?.('story','relations');return}
   if(k==='save'){if(!b.name){toast('이름을 적어 주세요.');return}await saveBoard(b,b.nodes);close();toast(isNew?'배치판을 만들었습니다.':'저장했습니다.');if(isNew){window.archiveArea.item=b.id;window.archiveShow?.('rboard')}else refresh()}})}
 /* ── 클릭 ── */
 document.addEventListener('click',e=>{const t=e.target;let b;const stop=()=>{e.preventDefault();e.stopImmediatePropagation()};
  if((b=t.closest('[data-rboard-open]'))){stop();view.linking=null;view.zoom=0;window.archiveArea.item=b.dataset.rboardOpen;window.archiveShow?.('rboard');return}
  if((b=t.closest('[data-rboard-new]'))){stop();boardSheet(null);return}
  if((b=t.closest('[data-rboard-edit]'))){stop();load().then(()=>{const x=cache.boards.find(y=>y.id===b.dataset.rboardEdit);if(x)boardSheet(x)});return}
  if((b=t.closest('[data-rmode]'))){stop();view.mode=b.dataset.rmode;view.linking=null;refresh();return}
  if((b=t.closest('[data-rzoom]'))){stop();const wrap=document.getElementById('rWrap');const cur=view.zoom||fitZoom(wrap);const d=Number(b.dataset.rzoom);view.zoom=d===0?0:Math.max(.35,Math.min(1.6,+(cur+d*.15).toFixed(2)));refresh();return}
  if((b=t.closest('[data-rnode-add]'))){stop();addNodes(b.dataset.rnodeAdd);return}
  if((b=t.closest('[data-rpunhide]'))){stop();load().then(async()=>{const x=cache.boards.find(y=>y.id===b.dataset.rpunhide);if(!x)return;x.phide=[];await saveBoard(x,boardNodes(x));toast('숨긴 참고 인물을 다시 보이게 했습니다.');refresh()});return}
  if((b=t.closest('[data-rnote-add]'))){stop();load().then(()=>{const x=cache.boards.find(y=>y.id===b.dataset.rnoteAdd);if(x)noteSheet(x,null)});return}
  if((b=t.closest('[data-rlink]'))){if(b.closest('.memo-sheet'))return;stop();linkSheet(b.dataset.rlink);return}
 },true);
 window.archiveViews=Object.assign(window.archiveViews||{},{relations:viewRelations});
 window.archiveRel={load,viewBoardPage,boardSheet,addNodes,graph};
})();
