# 웹사이트 개선 1차 · Story 3단계 인물 관계도 배치판 (rel-20261219)
# 1) Story › Relations: Characters의 작품 키워드마다 배치판 자동 생성 + 직접 만들기
# 2) 인물 카드 끌어서 배치 · 연결 모드에서 두 인물을 차례로 눌러 연결선 · 배치판 위 메모 · 확대/축소/맞춤
# 3) 연결선: 관계 유형(색) · 방향(화살표) · 사건 일지(시점·사건·감정 키워드·강도 1~5) · 자유 메모
# 4) 감정선: 사건 일지 강도를 시점 순 그래프 + 키워드로 표시 (배치판 아래 관계 목록에도 작은 감정선)
# 5) Diary · Memo에서 두 인물이 함께 나오는 기록의 감정 단어를 후보로 제시 → 골라서 사건 일지에 추가
# ※ 게스트 화면(guest-app.html)은 수정하지 않음 · 저장 형식 변경 없음
# 사용: 사이트 폴더에서 python3 relg.py  (여러 번 실행해도 결과 같음)
# 되돌리기: 만들어진 .bak 파일로 index.html 복원, rel.js · rel.css 삭제, areas.js는 이전 버전으로
import pathlib, shutil, sys, datetime, hashlib

MARK = 'rel-20261219'
idx, guest = pathlib.Path('index.html'), pathlib.Path('guest-app.html')
for f in (idx, guest, pathlib.Path('chars.js'), pathlib.Path('records.js')):
    if not f.exists(): sys.exit(f'{f}을(를) 찾지 못했습니다. 사이트 폴더(sns-data)에서 실행해 주세요. 중단합니다.')
s = idx.read_text(encoding='utf-8')
g_md5 = hashlib.md5(guest.read_bytes()).hexdigest()
stamp = datetime.datetime.now().strftime('%Y%m%d-%H%M%S')
changed = []
if 'chars.js?v=' not in s:
    sys.exit('index.html에 Story 2단계(chars) 적용 내용이 없습니다. main 최신 내용에서 브랜치를 만들었는지 확인해 주세요. 중단합니다.')

FILES = {
 'rel.js': r'''/* rel-20261219: Story 영역 3단계 — Relations(인물 관계도 배치판)
   - 배치판: Characters의 작품 키워드마다 자동으로 생기고, 직접 만들 수도 있음
   - 인물 카드를 끌어 배치 · 연결 모드에서 두 인물을 차례로 눌러 연결선 만들기 · 배치판 위 메모
   - 연결선: 관계 유형 · 방향 · 사건 일지(시점 · 사건 · 감정 키워드 · 강도 1~5) · 자유 메모
   - 감정선: 사건 일지의 강도를 시점 순 그래프 + 키워드로 표시
   - Diary · Memo에서 두 인물이 함께 나오는 기록의 감정 단어(Words 감정·정서 · 심리·내면)를 후보로 제시, 골라서 추가
   - 연결선은 인물 사이에 하나로 저장되어 어느 배치판에서나 같은 관계로 보임 */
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
 const avatar=c=>c.cover?`<img class="rav" src="${esc(c.cover)}" alt="">`:`<span class="rav" style="background:${colorOf(c.name)}">${esc((c.name||'?').trim().slice(0,1))}</span>`;
 const cmpWhen=(a,b)=>String(a.when||'').localeCompare(String(b.when||''),'ko',{numeric:true})||String(a.at||'').localeCompare(String(b.at||''));
 /* ── 데이터 ── */
 let cache={chars:[],boards:[],links:[],recs:[],emo:[]};
 async function load(){const all=await R().all();const chars=all.filter(r=>r.type==='character');const rel=all.filter(r=>r.type==='relation');
  const saved=rel.filter(r=>r.kind==='board'),works=[...new Set(chars.flatMap(c=>c.works||[]))];
  const boards=[...saved];works.forEach(w=>{const id='rbw-'+hash(w);if(!boards.some(b=>b.id===id))boards.push({id,type:'relation',kind:'board',name:w,work:w,nodes:[],notes:[],hidden:[],virtual:true})});
  const words=all.filter(r=>r.type==='word');
  const emo=words.filter(w=>(w.cats||[]).some(id=>id==='wc-01'||id==='wc-02')||w.intensity);
  cache={chars,boards:boards.sort((a,b)=>String(a.name).localeCompare(String(b.name),'ko')),links:rel.filter(r=>r.kind==='link'),recs:all.filter(r=>r.type==='memo'||r.type==='diary'),emo,words};return cache}
 const ch=id=>cache.chars.find(c=>c.id===id);
 const linkOf=(a,b)=>cache.links.find(l=>(l.a===a&&l.b===b)||(l.a===b&&l.b===a));
 /* 배치판 인물: 저장된 위치 + 작품 키워드 인물 자동 추가 */
 function boardNodes(b){const nodes=(b.nodes||[]).filter(n=>ch(n.cid));const hid=new Set(b.hidden||[]);
  if(b.work)cache.chars.filter(c=>(c.works||[]).includes(b.work)&&!hid.has(c.id)&&!nodes.some(n=>n.cid===c.id)).forEach(c=>nodes.push({cid:c.id,auto:true}));
  const free=nodes.filter(n=>n.x==null),k=free.length;free.forEach((n,i)=>{const t=(i/Math.max(1,k))*Math.PI*2-Math.PI/2,r=Math.min(W,H)*0.32;n.x=Math.round(W/2+r*Math.cos(t)-NW/2);n.y=Math.round(H/2+r*Math.sin(t)-NW/2)});
  return nodes}
 function toast(t){let el=document.getElementById('planToast');if(!el){el=document.createElement('div');el.id='planToast';el.className='plan-toast';el.setAttribute('aria-live','polite');document.body.append(el)}
  el.textContent=t;el.classList.add('show');clearTimeout(el._t);el._t=setTimeout(()=>el.classList.remove('show'),2600)}
 const refresh=()=>window.archiveRefresh?.();
 async function saveBoard(b,nodes){const rec={id:b.id,type:'relation',kind:'board',name:b.name,work:b.work||'',nodes:(nodes||b.nodes||[]).map(n=>({cid:n.cid,x:Math.round(n.x),y:Math.round(n.y)})),notes:b.notes||[],hidden:b.hidden||[],title:b.name,text:(b.notes||[]).map(n=>n.text).join(' ')};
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
  v.insertAdjacentHTML('beforeend',`<div class="wtools"><span class="pdiary-sum">배치판 ${cache.boards.length}개 · 관계 ${cache.links.length}개</span><button type="button" class="btn primary" data-rboard-new>＋ 배치판</button></div>`);
  if(!cache.boards.length){v.insertAdjacentHTML('beforeend',`<div class="panel area-empty"><b>아직 배치판이 없습니다</b><p>Characters에서 작품 키워드를 붙이면 작품마다 배치판이 자동으로 생깁니다. ＋ 배치판으로 직접 만들 수도 있습니다.</p></div>`);return}
  v.insertAdjacentHTML('beforeend',`<div class="rboards">${cache.boards.map(b=>{const ns=boardNodes(b),ids=new Set(ns.map(n=>n.cid)),ls=cache.links.filter(l=>ids.has(l.a)&&ids.has(l.b));
   return `<button type="button" class="panel rbcard" data-rboard-open="${esc(b.id)}"><span class="rbcard-t">${b.work?'📖 ':''}<b>${esc(b.name)}</b>${b.virtual?'<em>자동</em>':''}</span><span class="rbcard-av">${ns.slice(0,6).map(n=>avatar(ch(n.cid))).join('')}${ns.length>6?`<i>+${ns.length-6}</i>`:''}</span><span class="rbcard-m">인물 ${ns.length}명 · 관계 ${ls.length}개</span></button>`}).join('')}</div>`)}
 /* ── 배치판 페이지 ── */
 const view={zoom:0,linking:null,mode:'move'};
 async function viewBoardPage(v,id){await load();const b=cache.boards.find(x=>x.id===id);
  if(!b){window.archiveCrumb?.([['story','Story'],['story/relations','Relations'],['','찾을 수 없음']]);v.innerHTML='<div class="panel area-empty"><b>배치판을 찾지 못했습니다</b><p>작품 키워드가 바뀌었거나 삭제되었습니다.</p><button type="button" class="btn" data-area="story/relations">Relations로</button></div>';return}
  window.archiveCrumb?.([['story','Story'],['story/relations','Relations'],['',b.name]]);
  const nodes=boardNodes(b),ids=new Set(nodes.map(n=>n.cid)),links=cache.links.filter(l=>ids.has(l.a)&&ids.has(l.b));
  const z0=view.zoom||fitZoom(v),inv=invOf(z0);
  const pos=id=>{const n=nodes.find(x=>x.cid===id);return {x:n.x+NW/2,y:n.y+32}};
  v.innerHTML=`<div class="wpage-h"><div><span class="wst big">${b.work?'작품 배치판':'배치판'}${b.virtual?' · 자동':''}</span><h2>${b.work?'📖 ':''}${esc(b.name)}</h2><h3>인물 ${nodes.length}명 · 관계 ${links.length}개</h3></div>${b.virtual?'':`<button type="button" class="btn" data-rboard-edit="${esc(b.id)}">편집</button>`}</div>
   <div class="rtools"><div class="wtoggle" role="group" aria-label="배치판 도구"><button type="button" data-rmode="move" class="${view.mode==='move'?'on':''}">✋ 옮기기</button><button type="button" data-rmode="link" class="${view.mode==='link'?'on':''}">🔗 연결</button></div>
    <button type="button" class="btn" data-rnode-add="${esc(b.id)}">＋ 인물</button><button type="button" class="btn" data-rnote-add="${esc(b.id)}">＋ 메모</button>
    <span class="rzoom"><button type="button" data-rzoom="-1" aria-label="축소">−</button><button type="button" data-rzoom="0" aria-label="화면에 맞추기">맞춤</button><button type="button" data-rzoom="1" aria-label="확대">＋</button></span></div>
   ${view.mode==='link'?`<p class="rhint">${view.linking?`<b>${esc(ch(view.linking)?.name||'')}</b>와(과) 연결할 인물을 누르세요.`:'연결할 두 인물을 차례로 누르세요. 이미 있는 연결선을 누르면 관계를 고칠 수 있습니다.'}</p>`:''}
   <div class="rwrap" id="rWrap"><div class="rstage" id="rStage" style="width:${W}px;height:${H}px">
    <svg class="rlines" width="${W}" height="${H}" viewBox="0 0 ${W} ${H}"><defs>${TYPES.concat([['x','#7C8DB5']]).map(([t,c],i)=>`<marker id="rm${i}" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" fill="${c}"/></marker>`).join('')}</defs>
     ${links.map(l=>{const p=pos(l.a),q=pos(l.b),dx=q.x-p.x,dy=q.y-p.y,len=Math.hypot(dx,dy)||1,ux=dx/len,uy=dy/len,o=NW/2+4;const oo=(36)*inv;const x1=p.x+ux*oo,y1=p.y+uy*oo,x2=q.x-ux*oo,y2=q.y-uy*oo;
      const mi=Math.max(0,TYPES.findIndex(t=>t[0]===l.rtype));const mk=TYPES.some(t=>t[0]===l.rtype)?mi:TYPES.length;const c=tColor(l.rtype);
      return `<g class="rline" data-rlink="${esc(l.id)}"><line x1="${x1}" y1="${y1}" x2="${x2}" y2="${y2}" class="rl-hit"/><line x1="${x1}" y1="${y1}" x2="${x2}" y2="${y2}" stroke="${c}" class="rl" ${['ab','both'].includes(l.dir)?`marker-end="url(#rm${mk})"`:''} ${['ba','both'].includes(l.dir)?`marker-start="url(#rm${mk})"`:''}/></g>`}).join('')}</svg>
    ${links.map(l=>{const p=pos(l.a),q=pos(l.b);const last=[...(l.events||[])].sort(cmpWhen).pop();return `<button type="button" class="rlabel" data-rlink="${esc(l.id)}" style="left:${(p.x+q.x)/2}px;top:${(p.y+q.y)/2}px;--c:${tColor(l.rtype)}">${esc(l.rtype||'관계')}${last&&(last.kw||[])[0]?` · ${esc(last.kw[0])}`:''}${(l.events||[]).length?`<i>${l.events.length}</i>`:''}</button>`}).join('')}
    ${(b.notes||[]).map(n=>`<div class="rnote" data-rnote="${esc(n.id)}" style="left:${n.x}px;top:${n.y}px"><p>${esc(n.text).replace(/\n/g,'<br>')}</p></div>`).join('')}
    ${nodes.map(n=>{const c=ch(n.cid);return `<div class="rnode ${view.linking===c.id?'sel':''}" data-rnode="${esc(c.id)}" style="left:${n.x}px;top:${n.y}px">${avatar(c)}<b>${esc(c.name)}</b>${c.role?`<em>${esc(c.role)}</em>`:''}</div>`}).join('')}
   </div></div>
   <section class="pday-sec"><div class="pday-h"><h4>관계 · 감정선 <span>${links.length}</span></h4></div>
    ${links.length?`<div class="rlist">${links.map(l=>{const A=ch(l.a),B=ch(l.b),arrow={ab:'→',ba:'←',both:'↔',none:'—'}[l.dir||'none'];const ev=[...(l.events||[])].sort(cmpWhen);
     return `<button type="button" class="panel rlcard" data-rlink="${esc(l.id)}"><span class="rlcard-t"><b>${esc(A?.name)}</b> <i>${arrow}</i> <b>${esc(B?.name)}</b><em style="--c:${tColor(l.rtype)}">${esc(l.rtype||'관계 미정')}</em></span>${graph(l.events,280,42,true)}<span class="rlcard-m">${ev.length?ev.map(e=>(e.kw||[])[0]).filter(Boolean).slice(-4).join(' → ')||`사건 ${ev.length}개`:'사건 일지 없음'}</span></button>`}).join('')}</div>`:'<p class="pday-none">연결 모드에서 두 인물을 차례로 누르면 연결선이 생깁니다.</p>'}</section>`;
  setupStage(v,b,nodes)}
 /* 화면에 맞춘 배율 — 휴대폰은 너무 작아지지 않게 0.5 이상(좌우로 밀어서 보기), 인물·라벨은 배율의 역수만큼 키워 읽기 쉽게 */
 function fitZoom(wrap){const w=(wrap.clientWidth||360)-4;return Math.min(1,Math.max(w<700?.5:.35,w/W))}
 const invOf=z=>Math.min(1.7,Math.max(1,1/z));
 function setupStage(v,b,nodes){const wrap=v.querySelector('#rWrap'),stage=v.querySelector('#rStage');if(!wrap||!stage)return;
  const apply=()=>{const z=view.zoom||fitZoom(wrap);stage.style.transform=`scale(${z})`;stage.style.setProperty('--inv',invOf(z));wrap.style.height=Math.round(H*z+4)+'px';stage.dataset.z=z;
   if(view.centered!==b.id+'|'+z){view.centered=b.id+'|'+z;wrap.scrollLeft=Math.max(0,(W*z-wrap.clientWidth)/2)}};apply();
  let drag=null;
  const z=()=>Number(stage.dataset.z)||1;
  stage.addEventListener('pointerdown',e=>{const el=e.target.closest('.rnode,.rnote');if(!el||view.mode!=='move')return;e.preventDefault();el.setPointerCapture(e.pointerId);
   drag={el,id:el.dataset.rnode||el.dataset.rnote,note:!!el.dataset.rnote,sx:e.clientX,sy:e.clientY,ox:parseFloat(el.style.left),oy:parseFloat(el.style.top),moved:false}});
  stage.addEventListener('pointermove',e=>{if(!drag)return;const dx=(e.clientX-drag.sx)/z(),dy=(e.clientY-drag.sy)/z();if(Math.abs(dx)+Math.abs(dy)>3)drag.moved=true;
   const x=Math.max(0,Math.min(W-(drag.note?150:NW),drag.ox+dx)),y=Math.max(0,Math.min(H-(drag.note?60:NW+24),drag.oy+dy));drag.el.style.left=x+'px';drag.el.style.top=y+'px'});
  const end=async()=>{if(!drag)return;const d=drag;drag=null;if(!d.moved){d.el.dispatchEvent(new CustomEvent('rtap',{bubbles:true}));return}
   const x=parseFloat(d.el.style.left),y=parseFloat(d.el.style.top);
   if(d.note){const n=(b.notes||[]).find(n=>n.id===d.id);if(n){n.x=Math.round(x);n.y=Math.round(y)}await saveBoard(b,nodes)}
   else{const n=nodes.find(n=>n.cid===d.id);if(n){n.x=x;n.y=y}await saveBoard(b,nodes)}refresh()};
  stage.addEventListener('pointerup',end);stage.addEventListener('pointercancel',()=>{drag=null});
  stage.addEventListener('rtap',e=>{const n=e.target.closest('.rnode,.rnote');if(n?.dataset.rnode)openChar(n.dataset.rnode,b);else if(n?.dataset.rnote)noteSheet(b,n.dataset.rnote,nodes)});
  wrap.addEventListener('click',async e=>{if(view.mode!=='link')return;const n=e.target.closest('.rnode');if(!n)return;e.preventDefault();e.stopPropagation();const id=n.dataset.rnode;
   if(!view.linking){view.linking=id;refresh();return}if(view.linking===id){view.linking=null;refresh();return}
   const a=view.linking;view.linking=null;let l=linkOf(a,id);if(!l){l=await saveLink({id:uid(),a,b:id,rtype:'',dir:'both',memo:'',events:[]});cache.links.push(l)}refresh();linkSheet(l.id)})}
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
 async function addNodes(bid){await load();const b=cache.boards.find(x=>x.id===bid);if(!b)return;const nodes=boardNodes(b),have=new Set(nodes.map(n=>n.cid));const pick=new Set();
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
  if((b=t.closest('[data-rnote-add]'))){stop();load().then(()=>{const x=cache.boards.find(y=>y.id===b.dataset.rnoteAdd);if(x)noteSheet(x,null)});return}
  if((b=t.closest('[data-rlink]'))){if(b.closest('.memo-sheet'))return;stop();linkSheet(b.dataset.rlink);return}
 },true);
 window.archiveViews=Object.assign(window.archiveViews||{},{relations:viewRelations});
 window.archiveRel={load,viewBoardPage,boardSheet,addNodes,graph};
})();
''',
 'rel.css': r'''/* rel-20261219: Story · Relations (인물 관계도 배치판) */
.rav{flex:0 0 auto;width:52px;height:52px;border-radius:16px;object-fit:cover;display:inline-flex;align-items:center;justify-content:center;color:#fff;font-size:20px;font-weight:700;box-shadow:0 3px 10px rgba(22,36,74,.14)}
/* 목록 */
.rboards{display:grid;grid-template-columns:repeat(auto-fill,minmax(260px,1fr));gap:12px}
@media (max-width:699px){.rboards{grid-template-columns:1fr}}
.rbcard{display:flex;flex-direction:column;align-items:flex-start;gap:10px;text-align:left;font:inherit;cursor:pointer;padding:16px!important;color:#16244A}
.rbcard-t{display:flex;align-items:center;gap:6px;font-size:16px}
.rbcard-t em{font-style:normal;font-size:11px;font-weight:700;color:#0E7A6C;background:#DDF3EF;border-radius:999px;padding:1px 8px}
.rbcard-av{display:flex;align-items:center}
.rbcard-av .rav{width:38px;height:38px;border-radius:50%;font-size:15px;border:2px solid #fff;margin-right:-8px}
.rbcard-av i{font-style:normal;font-size:12px;color:#5B6B90;margin-left:14px}
.rbcard-m{font-size:12.5px;color:#5B6B90}
/* 도구 */
.rtools{display:flex;align-items:center;gap:8px;flex-wrap:wrap;margin:0 0 10px}
.rtools>.btn{min-height:42px}
.rzoom{margin-left:auto;display:flex;gap:3px;padding:3px;border-radius:14px;background:#E6ECF8}
.rzoom button{min-width:40px;min-height:38px;border:0;border-radius:11px;background:transparent;font:inherit;font-size:14px;color:#1E50E6;cursor:pointer;padding:0 8px}
.rzoom button:hover{background:#fff}
@media (max-width:699px){.rzoom{margin-left:0}}
.rhint{margin:0 0 10px;padding:10px 14px;border-radius:12px;background:#FFF4E5;color:#8A5300;font-size:13.5px}
/* 배치판 */
.rwrap{position:relative;overflow:auto;border-radius:22px;border:1px solid rgba(255,255,255,.9);background:
 radial-gradient(circle,rgba(30,80,230,.13) 1px,transparent 1.3px) 0 0/24px 24px,rgba(255,255,255,.55);box-shadow:inset 0 1px 0 #fff,0 8px 24px rgba(30,80,230,.06);margin-bottom:16px;-webkit-overflow-scrolling:touch}
.rstage{position:relative;transform-origin:0 0}
.rlines{position:absolute;left:0;top:0;overflow:visible}
.rl{stroke-width:3;stroke-linecap:round}
.rl-hit{stroke:transparent;stroke-width:22;cursor:pointer}
.rline:hover .rl{stroke-width:4.5}
.rnode{position:absolute;width:96px;transform:scale(var(--inv,1));transform-origin:50% 32px;display:flex;flex-direction:column;align-items:center;gap:4px;cursor:grab;touch-action:none;user-select:none;-webkit-user-select:none;text-align:center;z-index:2}
.rnode .rav{width:64px;height:64px;border-radius:50%;font-size:24px;border:3px solid #fff}
.rnode b{font-size:14px;color:#16244A;background:rgba(255,255,255,.92);border-radius:999px;padding:2px 10px;box-shadow:0 2px 6px rgba(22,36,74,.1);max-width:120px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.rnode em{font-style:normal;font-size:10.5px;font-weight:700;color:#1E50E6}
.rnode:active{cursor:grabbing}
.rnode.sel .rav{box-shadow:0 0 0 4px #FF5C1F}
.rlabel{position:absolute;transform:translate(-50%,-50%) scale(var(--inv,1));z-index:3;border:2px solid var(--c);background:#fff;color:#16244A;border-radius:999px;font:inherit;font-size:12.5px;font-weight:700;padding:3px 10px;cursor:pointer;white-space:nowrap;display:inline-flex;align-items:center;gap:4px;box-shadow:0 2px 8px rgba(22,36,74,.12)}
.rlabel i{font-style:normal;font-size:10.5px;color:#fff;background:var(--c);border-radius:999px;padding:0 6px}
.rnote{position:absolute;width:150px;min-height:50px;padding:8px 10px;border-radius:10px;background:#FFF6C8;border:1px solid #F0DE8A;box-shadow:0 4px 10px rgba(120,90,0,.12);font-size:12.5px;line-height:1.45;color:#4D3E00;cursor:grab;touch-action:none;user-select:none;z-index:1;transform:rotate(-1.2deg) scale(var(--inv,1));transform-origin:0 0}
.rnote p{margin:0}
/* 관계 목록 */
.rlist{display:grid;grid-template-columns:repeat(auto-fill,minmax(300px,1fr));gap:10px}
@media (max-width:699px){.rlist{grid-template-columns:1fr}}
.rlcard{display:flex;flex-direction:column;align-items:stretch;gap:6px;text-align:left;font:inherit;cursor:pointer;padding:12px 14px!important;color:#16244A}
.rlcard-t{display:flex;align-items:center;gap:6px;flex-wrap:wrap;font-size:15px}
.rlcard-t i{font-style:normal;color:#5B6B90}
.rlcard-t em{font-style:normal;margin-left:auto;font-size:11.5px;font-weight:700;color:#fff;background:var(--c);border-radius:999px;padding:2px 9px}
.rlcard-m{font-size:12.5px;color:#5B6B90}
/* 감정선 */
.rgraph{width:100%;height:auto;display:block}
.rgraph.mini{height:42px}
.rg-grid{stroke:rgba(30,80,230,.12);stroke-dasharray:3 4}
.rg-ax{font-size:10px;fill:#8A97B8}
.rg-line{fill:none;stroke:#FF5C1F;stroke-width:2.5;stroke-linejoin:round;stroke-linecap:round}
.rg-dot{fill:#fff;stroke:#FF5C1F;stroke-width:2.2}
.rg-kw{font-size:11px;font-weight:700;fill:#16244A}
.rgraph-box{padding:8px 10px!important}
/* 연결선 편집 */
.rlink-sheet .plan-chips button[style*="--c"].on{background:var(--c);border-color:var(--c)}
.rev{display:flex;flex-direction:column;gap:2px;margin-bottom:8px}
.rev-r{display:grid;grid-template-columns:80px 1fr auto;gap:10px;align-items:start;padding:8px 0;border-bottom:1px solid rgba(30,80,230,.07)}
.rev-r p{margin:0 0 4px;font-size:14px;line-height:1.5;color:#16244A}
.rev-k{display:flex;flex-wrap:wrap;gap:4px;align-items:center}
.rev-k i{font-style:normal;font-size:11.5px;color:#D2470F;background:#FFE9E0;border-radius:999px;padding:1px 8px}
.rev-k b{font-size:11.5px;color:#5B6B90}
.rev-k em{font-style:normal;font-size:11px;color:#0E7A6C}
.rev-add{display:flex;flex-direction:column;gap:8px;padding:10px;border-radius:14px;background:rgba(230,236,248,.55)}
.rev-add .ctl-add{margin-top:0}
.rlvl-l{font-size:12.5px;color:#5B6B90;font-weight:600;margin-right:2px}
.rev-add .btn{margin-left:auto;min-height:40px}
.rkw button{min-height:34px;padding:0 11px;font-size:13px}
.rcands{display:flex;flex-direction:column;gap:6px}
.rcand{display:grid;grid-template-columns:auto 1fr;column-gap:10px;text-align:left;font:inherit;border:1px dashed #F0B49B;border-radius:12px;background:#FFF8F4;padding:8px 12px;cursor:pointer}
.rcand b{grid-row:1/3;align-self:center;font-size:15px;color:#D2470F}
.rcand span{font-size:12px;color:#5B6B90}
.rcand em{font-style:normal;font-size:12.5px;color:#16244A;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
/* 인물 창 */
.ropen{display:flex;gap:12px;align-items:center}
.ropen b{font-size:17px;color:#16244A}.ropen em{font-style:normal;font-size:12px;color:#1E50E6}
.ropen p{margin:4px 0 0;font-size:13.5px;color:#5B6B90}
.ropen-a{gap:8px}
.rpick{grid-template-columns:auto auto 1fr!important;align-items:center}
.rpick .rav{width:36px;height:36px;border-radius:50%;font-size:14px;grid-row:1/3}
.rpick b{grid-row:1/3}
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
  relations:'<circle cx="6" cy="7" r="2.5"/><circle cx="18" cy="7" r="2.5"/><circle cx="12" cy="18" r="2.5"/><path d="M8.3 8.2l2.6 7.6M15.7 8.2l-2.6 7.6M8.5 7h7"/>'};
 const icon=(n,s=22)=>`<svg width="${s}" height="${s}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">${IC[n]||''}</svg>`;
 const AREAS={
  scrap:{name:'Scrap',ko:'스크랩',sub:Object.entries(platforms).map(([k,v])=>[k,k==='naverblog'?'블로그':k==='twitter'?'X':v.name])},
  records:{name:'Memories',ko:'메모 · 일기 · 브레인스토밍',sub:[['memo','Memo'],['diary','Diary'],['idea','Brainstorm']],stage:{memo:'B',diary:'C',idea:'B'}},
  work:{name:'Work',ko:'일정 · 프로젝트 · 목표',sub:[['schedule','Schedule'],['project','Project'],['goal','Goal']],stage:{schedule:'C',project:'D',goal:'D'}},
  story:{name:'Story',ko:'단어 · 캐릭터 · 관계도',sub:[['words','Words'],['characters','Characters'],['relations','Relations']],stage:{words:'Story 1',characters:'Story 2',relations:'Story 3'}}};
 const DESC={memo:['아직 메모가 없습니다','빠르게 적고, 고정하고, 색으로 구분하는 메모장입니다.'],
  diary:['아직 일기가 없습니다','날짜별 한 편, 사진과 오늘의 기분을 함께 남기는 일기장입니다.'],
  idea:['아직 아이디어가 없습니다','떠오른 생각을 카드로 적고 묶음별로 정리하는 보드입니다.'],
  schedule:['예정된 할 일이 없습니다','마감일과 중요도로 할 일을 관리하고 달력에서 한눈에 봅니다.'],
  project:['진행 중인 프로젝트가 없습니다','상태·기간과 관련 메모·스크랩을 한 페이지에 모읍니다.'],
  goal:['설정한 목표가 없습니다','목표 → 세부 결과 → 할 일로 나누고 진행률을 확인합니다.'],
  words:['아직 단어가 없습니다','분류별로 단어·뜻·예문을 모으는 집필용 단어 저장소입니다.'],
  characters:['캐릭터 설정 카드','단어 저장소의 분류에서 카드를 가져와 이름·설정·첨부를 정리합니다.'],
  relations:['인물 관계도 배치판','인물을 배치하고 연결선에 관계·사건을 적고, 기록에서 감정선을 추적합니다.']};
 const st={area:'home',sub:{records:'memo',work:'schedule',story:'words'},q:'',day:'',item:''};
 const PAGE={proj:['work','project'],goalv:['work','goal'],wcat:['story','words'],word:['story','words'],char:['story','characters'],rboard:['story','relations']};let searchSeq=0;
 window.archiveArea=st;
 /* ── 주소(#/@home, #/@records/memo, #/@work/schedule, #/@scrap) ── */
 const hashOf=()=>st.area==='day'?'#/@day/'+st.day:PAGE[st.area]?'#/@'+st.area+'/'+encodeURIComponent(st.item):st.area==='scrap'?(route.platform?'#/'+encodeURIComponent(route.platform)+(route.folder?'/'+encodeURIComponent(route.folder):''):'#/@scrap'):st.area==='home'?'#/':'#/@'+st.area+'/'+st.sub[st.area];
 const setHash=()=>{try{history.replaceState({navkit:1,p:route.platform,f:route.folder,navDepth:0,area:st.area},'',hashOf())}catch{}};
 (()=>{const h=location.hash||'';const dm=/^#\/@day\/(\d{4}-\d{2}-\d{2})/.exec(h);if(dm){st.area='day';st.day=dm[1];return}const pm=/^#\/@(proj|goalv|wcat|word|char|rboard)\/([^/?#]+)/.exec(h);if(pm){st.area=pm[1];st.item=decodeURIComponent(pm[2]);return}const m=/^#\/@(records|work|scrap|story)(?:\/([a-z]+))?/.exec(h);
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
    paint([]);(window.archiveRecords?.all()||Promise.resolve([])).then(all=>paint(all.filter(r=>r.type!=='wcat'&&!(r.type==='relation'&&r.kind!=='board')&&[r.title,r.text,(r.tags||[]).join(' '),r.topic||''].join(' ').toLocaleLowerCase().includes(q)))).catch(()=>{});return}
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
    <button type="button" class="panel area-card" data-area="story">${icon('story',26)}<div><strong>Story</strong><div class="muted">단어 · 캐릭터 · 관계도<span id="areaStoryCount"></span></div></div><span class="muted">열기 →</span></button>
   </div>
   <div id="areaRecent"></div>
   <div class="section-head"><div><h2>최근 스크랩</h2><h3>마지막으로 저장한 스크랩입니다.</h3></div></div>
   <div class="area-list panel">${recent(4).map(postRow).join('')||'<p class="area-empty-t">아직 스크랩이 없습니다.</p>'}</div>`;
   if(window.archivePlan){const tb=$('areaToday');if(tb)window.archivePlan.viewToday(tb).catch(()=>{})}
   if(window.archiveMemo){window.archiveMemo.recent(4).then(rs=>{const box=$('areaRecent');if(box&&rs.length)box.innerHTML=`<div class="section-head"><div><h2>최근 기록</h2><h3>Memo · Brainstorm에서 마지막으로 고친 기록입니다.</h3></div></div><div class="area-list panel">${rs.map(recRow).join('')}</div>`;
    window.archiveRecords.all().then(all=>{const n=all.filter(r=>['memo','idea','diary'].includes(r.type)).length,c=$('areaRecCount');if(c&&n)c.textContent=` · 기록 ${n}개`;
     const np=all.filter(r=>r.type==='project'&&r.status!=='done').length,ng=all.filter(r=>r.type==='goal').length,w=$('areaWorkCount');if(w&&(np||ng))w.textContent=` · 진행 프로젝트 ${np} · 목표 ${ng}`;
     const nw=all.filter(r=>r.type==='word').length,nc=all.filter(r=>r.type==='character').length,sw=$('areaStoryCount');if(sw&&(nw||nc))sw.textContent=[nw?` · 단어 ${nw}개`:'',nc?` · 캐릭터 ${nc}명`:''].join('')})}).catch(()=>{})}};
  draw();const inp=$('areaSearch');inp.addEventListener('input',()=>{st.q=inp.value;draw()})}
 const RT={memo:'Memo',idea:'Brainstorm',diary:'Diary',task:'할 일',project:'Project',goal:'Goal',word:'Word',character:'Character',relation:'Relations'};
 const recRow=r=>{const at=r.type==='relation'?`data-rboard-open="${esc(r.id)}"`:r.type==='character'?`data-char-open="${esc(r.id)}"`:r.type==='word'?`data-word-open="${esc(r.id)}"`:r.type==='task'?`data-task-open="${esc(r.id)}"`:r.type==='project'?`data-proj-open="${esc(r.id)}"`:r.type==='goal'?`data-goal-open="${esc(r.id)}"`:`data-memo-open="${esc(r.id)}"`;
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
  const PF={proj:()=>window.archiveWork?.viewProjectPage,goalv:()=>window.archiveWork?.viewGoalPage,wcat:()=>window.archiveStory?.viewCatPage,word:()=>window.archiveStory?.viewWordPage,char:()=>window.archiveChars?.viewCharPage,rboard:()=>window.archiveRel?.viewBoardPage}[st.area]?.();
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
  if(window.archiveRel&&st.area==='rboard'){window.archiveRel.addNodes(st.item);return}
  const S=window.archiveStory;if(S&&((st.area==='story'&&sub==='words')||st.area==='word')){S.wordSheet(null);return}if(S&&st.area==='wcat'){S.load().then(c=>{const k=c.cats.find(x=>x.id===st.item);S.wordSheet(null,{cat:k&&k.parentId?k.id:''})});return}const today=window.archivePlan?.ds?.();
  if(st.area==='work'&&sub==='schedule'&&window.archivePlan){window.archivePlan.taskSheet(null,today);return}
  if(st.area==='records'&&sub==='diary'&&window.archiveMemo){window.archiveMemo.open(null,'diary',{date:today});return}
  if(st.area==='day'&&window.archiveMemo){window.archiveMemo.open(null,'diary',{date:st.day});return}
  const W=window.archiveWork;if(W){if(st.area==='work'&&sub==='project'){W.projectSheet(null);return}if(st.area==='work'&&sub==='goal'){W.goalSheet(null);return}
   if(st.area==='proj'&&window.archivePlan){window.archivePlan.taskSheet(null,'',{projectId:st.item});return}if(st.area==='goalv'){W.projectSheet(null,{goalId:st.item,stay:true});return}}
  if(window.archiveMemo){window.archiveMemo.open(null,sub==='idea'?'idea':'memo')}});
 const syncFab=()=>{fab.hidden=!(window.archiveMemo&&(st.area==='home'||st.area==='day'||(st.area==='records'&&(['memo','idea'].includes(st.sub.records)||(st.sub.records==='diary'&&window.archivePlan)))||(st.area==='work'&&st.sub.work==='schedule'&&window.archivePlan)||(window.archiveWork&&(st.area==='proj'||st.area==='goalv'||(st.area==='work'&&['project','goal'].includes(st.sub.work))))||(window.archiveStory&&(st.area==='wcat'||st.area==='word'||(st.area==='story'&&st.sub.story==='words')))||(window.archiveChars&&st.area==='story'&&st.sub.story==='characters')||(window.archiveRel&&(st.area==='rboard'||(st.area==='story'&&st.sub.story==='relations')))))};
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
OLD = '<script src="./chars.js?v=chars-20261218"></script><script src="./areas.js?v=chars-20261218"></script>'
NEW = ('<script src="./chars.js?v=chars-20261218"></script>'
       f'<link rel="stylesheet" href="./rel.css?v={MARK}"><script src="./rel.js?v={MARK}"></script>'
       f'<script src="./areas.js?v={MARK}"></script>')
if NEW not in s:
    assert s.count(OLD) == 1, 'index.html에서 chars.js · areas.js 연결 위치를 찾지 못했습니다. 중단합니다.'
    s = s.replace(OLD, NEW)
if s != s0:
    shutil.copy(idx, f'index.html.before-rel-{stamp}.bak')
    idx.write_text(s, encoding='utf-8'); changed.append('index.html')

assert hashlib.md5(guest.read_bytes()).hexdigest() == g_md5, '게스트 화면 파일이 바뀌었습니다. 중단합니다.'
print('변경된 파일:', ', '.join(changed) if changed else '없음 (이미 적용됨)')
print('게스트 화면(guest-app.html): 변경 없음')
