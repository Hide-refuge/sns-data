/* mind-20270102: Story · Relations의 마인드맵 (10가지 유형의 빈 칸 템플릿)
   - 기록 종류는 relation, kind 'mind' (배치판·연결선과 섞이지 않음)
   - 칸: 글 직접 입력 또는 캐릭터 · 단어 · 메모 불러오기 · 끌어서 이동 · 하위 칸 추가 · 삭제 · 자동 저장 */
(()=>{
 if(window.SCRAP_GUEST_MODE)return;
 const R=()=>window.archiveRecords;
 const esc=s=>String(s??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
 const uid=()=>crypto.randomUUID?.()||Date.now()+'-'+Math.random().toString(36).slice(2);
 const NW=136,NH=58;
 const TYPES=[['radial','Radial','가운데 주제에서 사방으로'],['sides','Two-sided','주제를 양쪽으로 정리'],['tree','Tree','위에서 아래로 분류'],['org','Org Chart','가문 · 조직의 위아래'],['person','Character','주인공과 주변 인물'],['flow','Flowchart','선택에 따른 전개'],['timeline','Timeline','사건의 순서'],['fishbone','Cause & Effect','결과 하나와 여러 원인'],['compare','Comparison','두 대상의 공통점과 차이'],['brace','Brace','전체와 부분']];
 const tName=t=>(TYPES.find(x=>x[0]===t)||TYPES[0])[1];
 /* 처음 붙은 한글 기본 이름은 영문으로 보여 줍니다 (직접 지은 이름은 그대로) */
 const OLD={radial:'방사형',sides:'좌우 가지형',tree:'트리형',org:'조직도형',person:'인물 중심형',flow:'흐름도형',timeline:'타임라인형',fishbone:'원인·결과형',compare:'비교형',brace:'괄호형'};
 const dn=m=>{const p=OLD[m.mtype]+' 마인드맵',n=String(m.name||'');if(n===p||(n.startsWith(p+' ')&&/^\d+$/.test(n.slice(p.length+1))))return tName(m.mtype)+' Mind Map'+n.slice(p.length);return n};
 const SHAPES=[['','기본'],['l','ㄱ형'],['z','ㄱ+ㄴ형'],['lr','둥근 ㄱ형'],['zr','둥근 ㄱ+ㄴ형']];
 /* 선 모양 버튼은 글자 대신 선 그림 (이름은 읽어 주기용) */
 const ICONS={l:'M5,6H29V20',z:'M4,6H18V18H32',lr:'M5,6H22Q29,6 29,13V20',zr:'M4,6H12Q18,6 18,12Q18,18 24,18H32'};
 const icon=(k,type)=>`<svg viewBox="0 0 36 24" aria-hidden="true"><path d="${ICONS[k]||(type==='sides'?'M4,19C18,19 18,5 32,5':['tree','org'].includes(type)?'M18,3V12M6,21V12H30V21':'M5,19L31,5')}"/></svg>`;
 const HEX={red:'#D63C3C',orange:'#E8702A',yellow:'#C99A06',green:'#0E8F6E',sky:'#1D8FC4',purple:'#7B4FD0',gray:'#6B7590'};
 const lineOf=n=>n.line??n.color??'',bgOf=n=>n.bg??n.color??'';
 /* ── 템플릿: 모두 빈 칸. [키, x, y, 부모 키들, 모양] ── */
 function template(type){let s=[];
  if(type==='radial'){s=[['c',532,380,[],'root']];[[532,170],[780,275],[780,490],[532,590],[284,490],[284,275]].forEach((p,i)=>s.push(['n'+i,p[0],p[1],['c']]))}
  else if(type==='sides'){s=[['c',532,380,[],'root']];[200,380,560].forEach((y,i)=>{s.push(['r'+i,810,y,['c']]);s.push(['l'+i,254,y,['c']])})}
  else if(type==='tree'){s=[['c',532,90,[],'root']];[180,532,884].forEach((x,i)=>{s.push(['a'+i,x,280,['c']]);s.push(['a'+i+'x',x-80,470,['a'+i]]);s.push(['a'+i+'y',x+80,470,['a'+i]])})}
  else if(type==='org'){s=[['c',532,90,[],'root']];[222,532,842].forEach((x,i)=>{s.push(['a'+i,x,250,['c']]);s.push(['a'+i+'x',x+34,370,['a'+i]]);s.push(['a'+i+'y',x+34,470,['a'+i]])})}
  else if(type==='person'){s=[['c',532,380,[],'root']];for(let i=0;i<6;i++){const t=i*Math.PI/3-Math.PI/2;s.push(['n'+i,Math.round(532+340*Math.cos(t)),Math.round(380+260*Math.sin(t)),['c']])}}
  else if(type==='flow'){s=[['c',60,380,[],'root'],['a',260,380,['c']],['d',460,380,['a'],'ask'],['y',680,250,['d']],['n',680,510,['d']],['ye',900,250,['y']],['ne',900,510,['n']]]}
  else if(type==='timeline'){for(let i=0;i<6;i++)s.push(['t'+i,60+i*180,i%2?480:280,[],i?'':'root'])}
  else if(type==='fishbone'){s=[['c',980,380,[],'root']];[150,420,690].forEach((x,i)=>{s.push(['u'+i,x,170,['c']]);s.push(['d'+i,x,590,['c']])})}
  else if(type==='compare'){s=[['a',270,380,[],'root'],['b',794,380,[],'root'],['s0',532,200,['a','b']],['s1',532,380,['a','b']],['s2',532,560,['a','b']],['a0',40,270,['a']],['a1',40,490,['a']],['b0',1024,270,['b']],['b1',1024,490,['b']]]}
  else if(type==='brace'){s=[['c',80,380,[],'root']];[160,380,600].forEach((y,i)=>{s.push(['p'+i,360,y,['c']]);s.push(['p'+i+'x',640,y-50,['p'+i]]);s.push(['p'+i+'y',640,y+50,['p'+i]])})}
  const ids={};s.forEach(n=>ids[n[0]]=uid());
  return s.map(n=>({id:ids[n[0]],x:n[1],y:n[2],pids:n[3].map(k=>ids[k]),shape:n[4]||'',text:'',ref:null}))}
 const SIZES=[['s','작게'],['','보통'],['l','크게'],['xl','아주 크게']];
 const COLORS=[['','기본'],['red','빨강'],['orange','주황'],['yellow','노랑'],['green','초록'],['sky','하늘'],['purple','보라'],['gray','회색']];
 /* ── 선 ── */
 const cx=n=>n.x+NW/2,cy=n=>n.y+NH/2;
 function rounded(pts,r){let d=`M${pts[0][0]},${pts[0][1]}`;for(let i=1;i<pts.length-1;i++){const [ax,ay]=pts[i-1],[bx,by]=pts[i],[qx,qy]=pts[i+1],u=Math.hypot(bx-ax,by-ay),v=Math.hypot(qx-bx,qy-by),k=Math.min(r,u/2,v/2);
   if(!k){d+=`L${bx},${by}`;continue}d+=`L${bx-(bx-ax)/u*k},${by-(by-ay)/u*k}Q${bx},${by} ${bx+(qx-bx)/v*k},${by+(qy-by)/v*k}`}const e=pts[pts.length-1];return d+`L${e[0]},${e[1]}`}
 function route(type,shape,p,n,D){const x1=cx(p),y1=cy(p),x2=cx(n),y2=cy(n);
  const across=!['tree','org'].includes(type)&&Math.abs(x2-x1)>(D(p).w+D(n).w)/2+12;
  let pts;if(shape[0]==='l')pts=[[x1,y1],[x2,y1],[x2,y2]];
  else if(across){const a=x1+Math.sign(x2-x1)*D(p).w/2,b=x2-Math.sign(x2-x1)*D(n).w/2,m=(a+b)/2;pts=[[x1,y1],[m,y1],[m,y2],[x2,y2]]}
  else{const s=Math.sign(y2-y1)||1,a=y1+s*D(p).h/2,b=y2-s*D(n).h/2,m=(a+b)/2;pts=[[x1,y1],[x1,m],[x2,m],[x2,y2]]}
  return pts.filter((q,i)=>!i||q[0]!==pts[i-1][0]||q[1]!==pts[i-1][1])}
 function lines(type,nodes,dim,shape=''){const D=n=>dim?.get(n.id)||{w:NW,h:NH};const by=new Map(nodes.map(n=>[n.id,n]));let o='';
  const paint=n=>HEX[lineOf(n)]?` style="stroke:${HEX[lineOf(n)]}"`:'';
  const path=(d,cls='',n)=>o+=`<path d="${d}" class="mm-l ${cls}"${n?paint(n):''}/>`;
  const head=(ex,ey,a,n)=>path(`M${ex-12*Math.cos(a-.45)},${ey-12*Math.sin(a-.45)}L${ex},${ey}L${ex-12*Math.cos(a+.45)},${ey-12*Math.sin(a+.45)}`,'',n);
  const pairs=nodes.flatMap(n=>(n.pids||[]).map(p=>[by.get(p),n])).filter(x=>x[0]);
  if(type==='timeline'&&nodes.length){const xs=nodes.map(cx),ax=380+NH/2,x1=Math.max(0,Math.min(...xs)-70),x2=Math.max(...xs)+90;path(`M${x1},${ax}H${x2}m-14,-9l14,9l-14,9`,'axis');
   nodes.forEach(n=>{path(`M${cx(n)},${cy(n)}V${ax}`,'',n);o+=`<circle cx="${cx(n)}" cy="${ax}" r="7" class="mm-dot"/>`});
   pairs.forEach(([p,n])=>path(`M${cx(p)},${cy(p)}L${cx(n)},${cy(n)}`,'',n));return o}
  /* 선 모양을 고르면 모든 연결을 그 모양으로 */
  if(shape){pairs.forEach(([p,n])=>{const pts=route(type,shape,p,n,D);path(rounded(pts,shape.endsWith('r')?22:0),'',n);
    if(type==='flow'&&pts.length>1){const [ax,ay]=pts[pts.length-2],[bx,by]=pts[pts.length-1],a=Math.atan2(by-ay,bx-ax),c=Math.abs(Math.cos(a)),s=Math.abs(Math.sin(a)),k=Math.min(c?(D(n).w/2+4)/c:1e9,s?(D(n).h/2+4)/s:1e9);head(bx-k*Math.cos(a),by-k*Math.sin(a),a,n)}});return o}
  if(type==='fishbone'){const h=nodes.find(n=>n.shape==='root');if(h){const ax=cy(h);const causes=nodes.filter(n=>(n.pids||[]).includes(h.id));const start=Math.max(0,Math.min(...causes.map(cx),h.x-400)-40);path(`M${start},${ax}H${h.x}`,'axis');
    causes.forEach(n=>path(`M${cx(n)},${cy(n)}L${cx(n)+90},${ax}`,'',n));pairs.filter(([p])=>p.id!==h.id).forEach(([p,n])=>path(`M${cx(p)},${cy(p)}L${cx(n)},${cy(n)}`,'',n));return o}}
  if(type==='brace'){nodes.forEach(p=>{const kids=nodes.filter(n=>(n.pids||[]).includes(p.id));if(!kids.length)return;const l=Math.min(...kids.map(n=>cx(n)-D(n).w/2))-14,m=l-18,t=Math.min(...kids.map(cy))-16,b=Math.max(...kids.map(cy))+16,y=Math.max(t+12,Math.min(b-12,cy(p)));
    path(`M${l},${t}Q${m},${t} ${m},${t+14}V${y-10}Q${m},${y} ${m-16},${y}Q${m},${y} ${m},${y+10}V${b-14}Q${m},${b} ${l},${b}`,'brace',p)});return o}
  pairs.forEach(([p,n])=>{const x1=cx(p),y1=cy(p),x2=cx(n),y2=cy(n);
   if(type==='tree'){const m=(y1+y2)/2;path(`M${x1},${y1}V${m}H${x2}V${y2}`,'',n)}
   else if(type==='org'){if(p.shape==='root'){const m=(y1+y2)/2;path(`M${x1},${y1}V${m}H${x2}V${y2}`,'',n)}else path(`M${x1-D(p).w/2+14},${y1}V${y2}H${x2}`,'',n)}
   else if(type==='sides'){const m=(x1+x2)/2;path(`M${x1},${y1}C${m},${y1} ${m},${y2} ${x2},${y2}`,'',n)}
   else if(type==='flow'){const dx=x2-x1,dy=y2-y1,k=Math.min(Math.abs(dx)?(D(n).w/2+5)/Math.abs(dx):9,Math.abs(dy)?(D(n).h/2+5)/Math.abs(dy):9,.5),ex=x2-dx*k,ey=y2-dy*k;
    path(`M${x1},${y1}L${ex},${ey}`,'',n);head(ex,ey,Math.atan2(dy,dx),n)}
   else path(`M${x1},${y1}L${x2},${y2}`,'',n)});
  return o}
 const size=nodes=>({W:Math.max(1200,...nodes.map(n=>n.x+NW+80)),H:Math.max(760,...nodes.map(n=>n.y+NH+80))});
 function thumb(type,nodes,shape){const ns=nodes||template(type),{W,H}=size(ns);return `<svg class="mm-thumb" viewBox="0 0 ${W} ${H}" aria-hidden="true">${lines(type,ns,null,shape)}${ns.map(n=>`<rect x="${n.x}" y="${n.y}" width="${NW}" height="${NH}" rx="${['radial','person','compare'].includes(type)?29:12}" class="mm-tn ${n.shape}"/>`).join('')}</svg>`}
 /* ── 데이터 ── */
 let data={minds:[],chars:[],words:[],memos:[]};
 async function load(){const all=await R().all();data={minds:all.filter(r=>r.type==='relation'&&r.kind==='mind'),chars:all.filter(r=>r.type==='character'),words:all.filter(r=>r.type==='word'),memos:all.filter(r=>r.type==='memo')};return data}
 const SRC={character:['캐릭터','chars',r=>r.name,r=>r.role||''],word:['단어','words',r=>r.term||r.title,r=>r.meaning||''],memo:['메모','memos',r=>r.title||String(r.text||'').slice(0,40)||'제목 없음',r=>String(r.text||'').slice(0,60)]};
 const refOf=n=>n.ref&&SRC[n.ref.type]?data[SRC[n.ref.type][1]].find(r=>r.id===n.ref.id):null;
 const label=n=>{const r=refOf(n);return String((r?SRC[n.ref.type][2](r):n.text)||'')};
 /* 이전 · 복구: 이 화면에서 바꾼 내용을 50번까지 기억 (새로고침하면 비워짐) */
 let hist={id:'',now:'',past:[],future:[]};
 const snap=m=>JSON.stringify({name:m.name,line:m.line||'',nodes:m.nodes});
 function track(m){if(hist.id!==m.id||hist.now!==snap(m))hist={id:m.id,now:snap(m),past:[],future:[]}}
 function record(m){if(hist.id!==m.id)return;const s=snap(m);if(s===hist.now)return;hist.past.push(hist.now);if(hist.past.length>50)hist.past.shift();hist.future=[];hist.now=s;syncUndo()}
 function syncUndo(){const u=root?.querySelector('[data-mm-undo]'),r=root?.querySelector('[data-mm-redo]');if(u)u.disabled=!hist.past.length;if(r)r.disabled=!hist.future.length}
 async function step(back){const m=cur,from=back?hist.past:hist.future;if(!m||hist.id!==m.id||!from.length)return;(back?hist.future:hist.past).push(hist.now);hist.now=from.pop();Object.assign(m,JSON.parse(hist.now));view.sel='';
  window.archiveCrumb?.([['story','Story'],['story/relations','Relations'],['',dn(m)]]);draw();await save(m)}
 async function save(m){record(m);m.title=dn(m);m.text=m.nodes.map(label).filter(Boolean).join(' ');await R().put(m)}
 function toast(t){let el=document.getElementById('planToast');if(!el){el=document.createElement('div');el.id='planToast';el.className='plan-toast';el.setAttribute('aria-live','polite');document.body.append(el)}
  el.textContent=t;el.classList.add('show');clearTimeout(el._t);el._t=setTimeout(()=>el.classList.remove('show'),2600)}
 function sheet(html){const wrap=document.createElement('div');wrap.className='memo-sheet plan-sheet mm-sheet';wrap.setAttribute('role','dialog');wrap.innerHTML=`<div class="memo-panel plan-panel">${html}</div>`;document.body.append(wrap);document.body.classList.add('memo-open');
  return {wrap,close:()=>{wrap.remove();document.body.classList.remove('memo-open')}}}
 const top=(title,extra='')=>`<div class="memo-top"><button type="button" class="memo-x" data-x="close" aria-label="닫기">✕</button><span class="memo-kind">${esc(title)}</span><span class="memo-state"></span>${extra}</div>`;
 const open=id=>{view.zoom=0;view.sel='';view.centered='';window.archiveArea.item=id;window.archiveShow?.('rboard')};
 /* ── 유형 고르기 ── */
 async function chooser(){await load();const s=sheet(`${top('마인드맵 유형 고르기')}<div class="mm-types">${TYPES.map(([k,n,d])=>`<button type="button" class="mm-type" data-x="t" data-v="${k}">${thumb(k)}<b>${n}</b><span>${d}</span></button>`).join('')}</div>`);let busy=false;
  s.wrap.addEventListener('click',async e=>{const x=e.target.closest('[data-x]');if(!x)return;if(x.dataset.x==='close')return s.close();if(busy)return;busy=true;const type=x.dataset.v;
   const used=new Set(data.minds.map(dn));let name=tName(type)+' Mind Map';for(let i=2;used.has(name);i++)name=`${tName(type)} Mind Map ${i}`;
   const m={id:'mm-'+uid(),type:'relation',kind:'mind',mtype:type,name,nodes:template(type)};
   try{await save(m);s.close();open(m.id)}catch(err){busy=false;toast('만들지 못했습니다. '+err.message)}})}
 /* ── 목록 카드 ── */
 const cards=()=>data.minds.slice().sort((a,b)=>dn(a).localeCompare(dn(b),'ko',{numeric:true})).map(m=>`<button type="button" class="panel rbcard mm-card" data-rboard-open="${esc(m.id)}"><span class="rbcard-t"><b>${esc(dn(m))}</b><span class="mm-badge">Mind Map</span></span>${thumb(m.mtype,m.nodes||[],m.line)}<span class="rbcard-m">${tName(m.mtype)} · 칸 ${(m.nodes||[]).length}개</span></button>`).join('');
 /* ── 마인드맵 화면 ── */
 const view={zoom:0,sel:'',centered:'',shapes:false,map:'',multi:false,picked:new Set()};
 let lastTap={id:'',at:0};
 let cur=null,root=null;
 const fit=(w,W)=>{const cw=(w.clientWidth||360)-4;return Math.min(1,Math.max(cw<700?.68:.35,cw/W))};
 const nodeHTML=n=>{const r=refOf(n),t=label(n),c=r&&n.ref.type==='character';
  return `<div class="mm-n ${n.shape||''} ${t?'':'mm-blank'} ${view.sel===n.id?'sel':''} ${n.size?'sz-'+esc(n.size):''} ${lineOf(n)?'ln ln-'+esc(lineOf(n)):''} ${bgOf(n)?'bg bg-'+esc(bgOf(n)):''}" data-mm="${esc(n.id)}" role="button" tabindex="0">${c&&r.cover?`<img src="${esc(r.cover)}" alt="">`:''}<span>${esc(t||'빈 칸')}</span>${r?`<em>${SRC[n.ref.type][0]}</em>`:''}</div>`};
 /* 칸은 글에 맞춰 커지고, 저장된 위치(x, y)의 가운데를 기준으로 놓입니다 */
 const place=(el,n,d,off)=>{el.style.left=Math.round(cx(n)-d.w/2+off.x)+'px';el.style.top=Math.round(cy(n)-d.h/2+off.y)+'px'};
 let geo=null;
 function layout(){const m=cur,stage=root?.querySelector('.mm-stage');if(!stage?.isConnected)return;const els=new Map([...stage.querySelectorAll('.mm-n')].map(e=>[e.dataset.mm,e]));
  const dim=new Map(m.nodes.map(n=>{const e=els.get(n.id);return [n.id,{w:e?.offsetWidth||NW,h:e?.offsetHeight||NH}]}));
  const off={x:Math.max(0,...m.nodes.map(n=>Math.ceil(8-(cx(n)-dim.get(n.id).w/2)))),y:Math.max(0,...m.nodes.map(n=>Math.ceil(14-(cy(n)-dim.get(n.id).h/2))))};
  const base=size(m.nodes),W=Math.max(base.W,...m.nodes.map(n=>Math.ceil(cx(n)+dim.get(n.id).w/2+60)))+off.x,H=Math.max(base.H,...m.nodes.map(n=>Math.ceil(cy(n)+dim.get(n.id).h/2+60)))+off.y;
  geo={dim,off,W,H,els};m.nodes.forEach(n=>{const e=els.get(n.id);if(e)place(e,n,dim.get(n.id),off)});
  stage.style.width=W+'px';stage.style.height=H+'px';const svg=stage.querySelector('svg');svg.setAttribute('width',W);svg.setAttribute('height',H);paint();zoomApply()}
 const paint=()=>{root.querySelector('.mm-stage svg').innerHTML=`<g transform="translate(${geo.off.x},${geo.off.y})">${lines(cur.mtype,cur.nodes,geo.dim,cur.line||'')}</g>`};
 function zoomApply(){const wrap=root.querySelector('.mm-wrap'),stage=wrap.querySelector('.mm-stage'),box=wrap.querySelector('.mm-size');const z=view.zoom||fit(wrap,geo.W);stage.style.transform=`scale(${z})`;box.style.width=geo.W*z+'px';box.style.height=geo.H*z+'px';wrap.dataset.z=z}
 function draw(){const m=cur;if(!root?.isConnected||!m)return;closeMenu();const old=root.querySelector('.mm-wrap'),sx=old?.scrollLeft,sy=old?.scrollTop;
  root.innerHTML=`<div class="wpage-h"><div><span class="wst big">Mind Map · ${tName(m.mtype)}</span><h2>${esc(dn(m))} <button type="button" class="mm-pen" data-mm-edit aria-label="마인드맵 이름 편집 · 삭제">✎</button></h2><h3>칸 ${m.nodes.length}개 · ${view.multi?'칸들을 누른 뒤 리셋 · 삭제 · 컬러 변경을 고르세요':'한 번 누르면 선택 · 두 번 누르면 내용 · 길게 누르면 선택창(누른 채 움직이면 이동)'}</h3></div><div class="mm-head"><button type="button" class="btn ${view.multi?'on':''}" data-mm-select aria-pressed="${view.multi}">${view.multi?'선택 완료':'선택'}</button>${view.multi?'<div class="mm-bar" role="toolbar" aria-label="선택한 칸"><button type="button" class="btn" data-mm-reset>리셋</button><button type="button" class="btn" data-mm-del>삭제</button><button type="button" class="btn" data-mm-color aria-haspopup="dialog">컬러 변경</button></div>':''}</div></div>
   <div class="rtools"><button type="button" class="btn" data-mm-undo>↩︎ 이전</button><button type="button" class="btn" data-mm-redo>↪︎ 복구</button><button type="button" class="btn" data-mm-add>＋ 칸</button>${m.mtype==='timeline'?'':`<button type="button" class="btn" data-mm-shape aria-expanded="${!!view.shapes}">선 모양 ${view.shapes?'▴':'▾'}</button>`}<span class="rzoom"><button type="button" data-mm-zoom="-1" aria-label="축소">−</button><button type="button" data-mm-zoom="0" aria-label="화면에 맞추기">맞춤</button><button type="button" data-mm-zoom="1" aria-label="확대">＋</button></span></div>
   ${view.shapes&&m.mtype!=='timeline'?`<div class="plan-chips mm-shapes">${SHAPES.map(([k,t])=>`<button type="button" data-mm-line="${k}" class="${(m.line||'')===k?'on':''}" aria-label="${t}" title="${t}">${icon(k,m.mtype)}</button>`).join('')}</div>`:''}
   <div class="rwrap mm-wrap"><div class="mm-size"><div class="mm-stage t-${m.mtype}"><svg></svg>${m.nodes.map(nodeHTML).join('')}</div></div></div>`;
  const wrap=root.querySelector('.mm-wrap'),stage=root.querySelector('.mm-stage');
  window.scrapFontApply?.();syncUndo();mark();layout();document.fonts?.ready.then(()=>{if(stage.isConnected)layout()});
  const z=()=>Number(wrap.dataset.z)||1;
  if(view.centered!==m.id){view.centered=m.id;const r=m.nodes.find(n=>n.shape==='root');if(r&&!['flow','timeline','brace'].includes(m.mtype)){wrap.scrollLeft=Math.max(0,((['compare','fishbone'].includes(m.mtype)?532+NW/2:cx(r))+geo.off.x)*z()-wrap.clientWidth/2);wrap.scrollTop=Math.max(0,(cy(r)+geo.off.y)*z()-wrap.clientHeight/2)}}
  else{wrap.scrollLeft=sx||0;wrap.scrollTop=sy||0}
  /* 한 번: 선택 · 두 번: 내용 · 길게: 선택창 · 길게 누른 채 이동: 위치 변경 */
  let drag=null,hold=0;const stopHold=()=>{clearTimeout(hold);hold=0};
  const held=()=>{stopHold();if(view.multi||!drag||drag.away||drag.held)return;drag.held=true;lastTap={id:'',at:0};navigator.vibrate?.(12);drag.el.classList.add('lift');openMenu(drag.n.id,drag.sx,drag.sy)};
  stage.addEventListener('pointerdown',e=>{const el=e.target.closest('.mm-n');if(!el||drag||e.button!==0||e.ctrlKey)return;e.preventDefault();el.setPointerCapture(e.pointerId);const n=m.nodes.find(x=>x.id===el.dataset.mm);if(!n)return;closeMenu();drag={el,n,sx:e.clientX,sy:e.clientY,ox:n.x,oy:n.y,moved:false,held:false,away:false};
   stopHold();hold=setTimeout(held,450)});
  stage.addEventListener('pointermove',e=>{if(!drag)return;const dx=e.clientX-drag.sx,dy=e.clientY-drag.sy;
   if(!drag.moved&&Math.abs(dx)+Math.abs(dy)>10){if(!drag.held){drag.away=true;stopHold();return}drag.moved=true;closeMenu()}if(!drag.moved)return;
   drag.n.x=Math.round(Math.max(0,Math.min(2600,drag.ox+dx/z())));drag.n.y=Math.round(Math.max(0,Math.min(2000,drag.oy+dy/z())));place(drag.el,drag.n,geo.dim.get(drag.n.id),geo.off);paint()});
  stage.addEventListener('pointerup',async()=>{stopHold();if(!drag)return;const d=drag;drag=null;d.el.classList.remove('lift');if(d.moved){await save(m);draw();return}if(d.held||d.away)return;const id=d.n.id;
   if(view.multi){view.picked.has(id)?view.picked.delete(id):view.picked.add(id);mark();return}
   if(lastTap.id===id&&Date.now()-lastTap.at<400){lastTap={id:'',at:0};nodeSheet(id);return}
   lastTap={id,at:Date.now()};view.sel=id;mark()});
  stage.addEventListener('pointercancel',()=>{stopHold();if(!drag)return;drag.el.classList.remove('lift');drag.n.x=drag.ox;drag.n.y=drag.oy;drag=null;layout()});
  stage.addEventListener('contextmenu',e=>{const el=e.target.closest('.mm-n');if(!el)return;e.preventDefault();if(view.multi)return;if(drag){held();return}const r=el.getBoundingClientRect();openMenu(el.dataset.mm,e.clientX||r.left+20,e.clientY||r.bottom)});
  wrap.addEventListener('click',e=>{if(!view.multi&&view.sel&&!e.target.closest('.mm-n')){view.sel='';mark()}});
  stage.addEventListener('keydown',e=>{const el=e.target.closest('.mm-n');if(el&&(e.key==='Enter'||e.key===' ')){e.preventDefault();if(view.multi){(view.picked.has(el.dataset.mm)?view.picked.delete(el.dataset.mm):view.picked.add(el.dataset.mm));mark()}else nodeSheet(el.dataset.mm)}});
  wrap.addEventListener('scroll',closeMenu,{passive:true})}
 /* ── 선택 · 삭제 ── */
 const targets=()=>view.multi?[...view.picked]:view.sel?[view.sel]:[];
 function mark(){if(!root)return;root.querySelectorAll('.mm-n').forEach(e=>{const id=e.dataset.mm;e.classList.toggle('sel',!view.multi&&view.sel===id);e.classList.toggle('picked',view.multi&&view.picked.has(id))});
  const ids=targets(),del=ids.filter(id=>cur.nodes.find(n=>n.id===id)?.shape!=='root').length,d=root.querySelector('[data-mm-del]');
  if(d){d.disabled=!del;d.textContent=del?`삭제 ${del}`:'삭제'}
  root.querySelectorAll('[data-mm-reset],[data-mm-color]').forEach(b=>b.disabled=!ids.length)}
 const restyle=n=>{const node=geo.els.get(n.id);if(!node)return;[...node.classList].filter(c=>/^(sz-|ln$|ln-|bg$|bg-)/.test(c)).forEach(c=>node.classList.remove(c));
  if(n.size)node.classList.add('sz-'+n.size);if(lineOf(n))node.classList.add('ln','ln-'+lineOf(n));if(bgOf(n))node.classList.add('bg','bg-'+bgOf(n))};
 async function resetNodes(ids){const m=cur,list=m.nodes.filter(n=>ids.includes(n.id)&&(n.text||n.ref));
  if(!list.length){toast('고른 칸에 지울 글이 없습니다.');return}
  if(!confirm(`칸 ${list.length}개의 글을 지울까요?`))return;
  list.forEach(n=>{n.text='';n.ref=null});await save(m);draw()}
 async function removeNodes(ids){const m=cur;const chosen=new Set(m.nodes.filter(n=>ids.includes(n.id)&&n.shape!=='root').map(n=>n.id));
  if(!chosen.size){toast('가운데(시작) 칸은 삭제할 수 없습니다.');return false}
  const gone=new Set(chosen);for(let more=true;more;){more=false;m.nodes.forEach(c=>{if(!gone.has(c.id)&&c.shape!=='root'&&c.pids?.length&&c.pids.every(p=>gone.has(p))){gone.add(c.id);more=true}})}
  const extra=gone.size-chosen.size;if(!confirm(`칸 ${chosen.size}개${extra?`와 아래 칸 ${extra}개`:''}를 삭제할까요?`))return false;
  m.nodes=m.nodes.filter(c=>!gone.has(c.id));m.nodes.forEach(c=>c.pids=(c.pids||[]).filter(p=>!gone.has(p)));view.sel='';view.picked.clear();view.multi=false;await save(m);draw();return true}
 /* ── 우클릭 · 길게 누르기 선택창 ── */
 let menu=null;
 function closeMenu(){if(!menu)return;menu.off();menu.el.remove();menu=null}
 function openMenu(id,x,y,many){closeMenu();const m=cur,list=m.nodes.filter(k=>(many||[id]).includes(k.id)),n=list[0];if(!n)return;if(!many){view.sel=id;mark()}
  const same=f=>list.every(k=>f(k)===f(n))?f(n):null;
  const el=document.createElement('div');el.className='mm-menu';el.setAttribute('role','dialog');el.setAttribute('aria-label',many?'컬러 선택창':'칸 선택창');const at=Date.now();let acc='';
  const group=(kind,title,val)=>`<div class="mm-mg"><button type="button" class="mm-acc" data-k="acc" data-v="${kind}" aria-expanded="${acc===kind}"><span>${title}</span><i class="dot ${val?'c-'+val:''}"></i><em>${acc===kind?'▴':'▾'}</em></button>${acc===kind?`<div class="mm-colors">${COLORS.map(([k,t])=>`<button type="button" data-k="${kind}" data-v="${k}" class="sw ${k?'c-'+k:''} ${val===k?'on':''}" aria-label="${title} ${t}" title="${t}"></button>`).join('')}</div>`:''}</div>`;
  const fit2=()=>{const r=el.getBoundingClientRect();el.style.left=Math.max(8,Math.min(parseFloat(el.style.left)||x+6,innerWidth-r.width-8))+'px';el.style.top=Math.max(8,Math.min(parseFloat(el.style.top)||y+6,innerHeight-r.height-8))+'px'};
  const colors=()=>`${group('line','라인 컬러',same(lineOf))}${group('bg','배경 컬러',same(bgOf))}`;
  const fill=()=>el.innerHTML=many?`<div class="mm-mg"><b>칸 ${list.length}개 컬러 변경</b></div>${colors()}`:`<button type="button" class="mm-mi" data-k="edit">✏️ 내용 수정</button>
   <div class="mm-mg"><b>사이즈 조정</b><div class="mm-sizes">${SIZES.map(([k,t])=>`<button type="button" data-k="size" data-v="${k}" class="${(n.size||'')===k?'on':''}">${t}</button>`).join('')}</div></div>
   ${colors()}${n.shape==='root'?'':'<button type="button" class="mm-mi mm-del" data-k="del">🗑 삭제</button>'}`;
  fill();document.body.append(el);fit2();
  const out=e=>{if(!el.contains(e.target))closeMenu()},key=e=>{if(e.key==='Escape')closeMenu()},gone=()=>closeMenu();
  document.addEventListener('pointerdown',out,true);document.addEventListener('keydown',key);addEventListener('hashchange',gone);addEventListener('popstate',gone);addEventListener('resize',gone);
  menu={el,off:()=>{document.removeEventListener('pointerdown',out,true);document.removeEventListener('keydown',key);removeEventListener('hashchange',gone);removeEventListener('popstate',gone);removeEventListener('resize',gone)}};
  el.addEventListener('contextmenu',e=>e.preventDefault());
  el.addEventListener('click',async e=>{const b=e.target.closest('[data-k]');if(!b||Date.now()-at<350)return;const k=b.dataset.k;
   if(k==='edit'){closeMenu();nodeSheet(id);return}
   if(k==='del'){closeMenu();await removeNodes([id]);return}
   if(k==='acc'){acc=acc===b.dataset.v?'':b.dataset.v;fill();fit2();return}
   list.forEach(n=>{if(k==='line'||k==='bg'){n.line=lineOf(n);n.bg=bgOf(n);delete n.color}n[k]=b.dataset.v;restyle(n)});
   fill();layout();await save(m)})}
 async function viewPage(v,id){await load();const m=data.minds.find(x=>x.id===id);if(!m)return;
  window.archiveCrumb?.([['story','Story'],['story/relations','Relations'],['',dn(m)]]);
  cur=m;cur.nodes=cur.nodes||[];track(cur);if(view.map!==m.id){view.map=m.id;view.multi=false;view.picked.clear()}v.innerHTML='<div class="mm-page"></div>';root=v.firstChild;view.centered='';draw();
  root.addEventListener('click',e=>{let b;
   if((b=e.target.closest('[data-mm-zoom]'))){const d=Number(b.dataset.mmZoom),now=Number(root.querySelector('.mm-wrap').dataset.z);view.zoom=d?Math.max(.35,Math.min(1.6,+(now+d*.15).toFixed(2))):0;draw();return}
   if(e.target.closest('[data-mm-select]')){view.multi=!view.multi;view.picked.clear();if(view.multi&&view.sel)view.picked.add(view.sel);view.sel='';draw();return}
   if(e.target.closest('[data-mm-reset]')){resetNodes(targets());return}
   if((b=e.target.closest('[data-mm-color]'))){const r=b.getBoundingClientRect();openMenu('',r.right-244,r.bottom,targets());return}
   if(e.target.closest('[data-mm-del]')){const ids=targets();if(ids.length)removeNodes(ids);return}
   if(e.target.closest('[data-mm-undo]')){view.picked.clear();step(true);return}
   if(e.target.closest('[data-mm-redo]')){step(false);return}
   if(e.target.closest('[data-mm-add]')){addChild(view.sel);return}
   if(e.target.closest('[data-mm-shape]')){view.shapes=!view.shapes;draw();return}
   if((b=e.target.closest('[data-mm-line]'))){cur.line=b.dataset.mmLine;draw();save(cur);return}
   if(e.target.closest('[data-mm-edit]'))editSheet()})}
 /* ── 칸 추가 ── */
 async function addChild(pid){const m=cur;if(!m)return;const p=m.nodes.find(n=>n.id===pid)||m.nodes.find(n=>n.shape==='root')||m.nodes[0];let x=532,y=380,pids=[];
  const free=(x,y)=>!m.nodes.some(n=>Math.abs(n.x-x)<NW+8&&Math.abs(n.y-y)<NH+8);
  if(m.mtype==='timeline'){const last=m.nodes.reduce((a,n)=>!a||n.x>a.x?n:a,null);x=last?last.x+180:60;y=last&&last.y<380?480:280}
  else if(p){pids=[p.id];const t=m.mtype,mid=532;
   if(t==='tree'||(t==='org'&&p.shape==='root')){x=p.x;y=p.y+160}else if(t==='org'){x=p.x+34;y=p.y+100}
   else if(t==='fishbone'&&p.shape==='root'){x=p.x-300;y=p.y-210}else if(t==='fishbone'){x=p.x-170;y=p.y}
   else if(t==='brace'||t==='flow'){x=p.x+(t==='flow'?220:280);y=p.y}
   else{const left=p.x<mid-10||(p.shape==='root'&&m.mtype==='compare'&&p.x<mid);x=p.x+(left?-190:190);y=p.y+(p.shape==='root'?-90:0)}
   x=Math.max(0,x);y=Math.max(0,y);const bx=x,by=y;
   for(let i=1;i<60&&!free(x,y);i++){const k=Math.ceil(i/2)*(i%2?1:-1);if(['tree','fishbone'].includes(m.mtype)||(m.mtype==='org'&&p?.shape==='root'))x=Math.max(0,bx+k*(NW+20));else y=Math.max(0,by+k*(NH+18))}
   for(let i=0;i<40&&!free(x,y);i++)y+=NH+18}
  const n={id:uid(),x,y,pids,shape:'',text:'',ref:null};m.nodes.push(n);view.sel=n.id;await save(m);draw();
  const wrap=root.querySelector('.mm-wrap'),el=root.querySelector(`[data-mm="${n.id}"]`);if(wrap&&el){const a=el.getBoundingClientRect(),b=wrap.getBoundingClientRect();wrap.scrollLeft+=a.left-b.left-(b.width-a.width)/2;wrap.scrollTop+=a.top-b.top-(b.height-a.height)/2}}
 /* ── 칸 내용 ── */
 function nodeSheet(id){closeMenu();const m=cur,n=m.nodes.find(x=>x.id===id);if(!n)return;view.sel=id;mark();
  let tab='',q='',ref=n.ref;
  const s=sheet(`${top('칸 내용',n.shape==='root'?'':'<button type="button" class="memo-ic danger" data-x="del" aria-label="칸 삭제">🗑</button>')}
   <textarea class="wta" data-in rows="2" maxlength="200" placeholder="직접 적기">${esc(label(n))}</textarea>
   <div class="plan-field"><label>불러오기</label><div class="plan-chips">${Object.entries(SRC).map(([k,v])=>`<button type="button" data-x="tab" data-v="${k}">${v[0]}</button>`).join('')}</div></div>
   <div data-pick hidden><input class="mm-q" data-q type="search" autocomplete="off" placeholder="검색" aria-label="불러올 기록 검색"><div class="cpicks" data-list></div></div>
   <div class="mm-actions"><button type="button" class="btn" data-x="child">＋ 하위 칸</button><button type="button" class="btn primary" data-x="save">저장</button></div>`);
  const w=s.wrap,input=w.querySelector('[data-in]');
  const list=()=>{const S=SRC[tab],items=data[S[1]].filter(r=>(S[2](r)+' '+S[3](r)).toLocaleLowerCase().includes(q.toLocaleLowerCase())).sort((a,b)=>String(S[2](a)).localeCompare(String(S[2](b)),'ko'));
   w.querySelector('[data-list]').innerHTML=items.slice(0,60).map(r=>`<button type="button" class="cpick rpick" data-x="ref" data-v="${esc(r.id)}"><b>${esc(S[2](r))}</b><span>${esc(S[3](r))}</span></button>`).join('')+(items.length>60?`<p class="pday-none">외 ${items.length-60}개 — 검색으로 좁혀 주세요.</p>`:'')||`<p class="pday-none">불러올 ${S[0]}가 없습니다.</p>`};
  input.addEventListener('input',()=>{ref=null});
  w.querySelector('[data-q]').addEventListener('input',e=>{q=e.target.value;list()});
  let busy=false;
  const apply=async()=>{const t=input.value.trim();n.ref=ref;n.text=t;await save(m)};
  w.addEventListener('click',async e=>{const x=e.target.closest('[data-x]');if(!x||busy)return;const k=x.dataset.x;
   if(k==='close'){s.close();return}
   if(k==='tab'){tab=x.dataset.v;w.querySelectorAll('[data-x="tab"]').forEach(y=>y.classList.toggle('on',y===x));w.querySelector('[data-pick]').hidden=false;list();return}
   if(k==='ref'){const r=data[SRC[tab][1]].find(r=>r.id===x.dataset.v);if(!r)return;ref={type:tab,id:r.id};input.value=SRC[tab][2](r);w.querySelector('[data-pick]').hidden=true;w.querySelectorAll('[data-x="tab"]').forEach(y=>y.classList.remove('on'));return}
   if(k==='del'){busy=true;if(await removeNodes([n.id]))s.close();else busy=false;return}
   if(k==='save'){busy=true;await apply();s.close();draw();return}
   if(k==='child'){busy=true;await apply();s.close();await addChild(n.id)}})}
 /* ── 이름 편집 · 삭제 ── */
 function editSheet(){const m=cur;const s=sheet(`${top('마인드맵','<button type="button" class="memo-ic danger" data-x="del" aria-label="마인드맵 삭제">🗑</button>')}<input class="memo-title" data-in value="${esc(dn(m))}" placeholder="마인드맵 이름" maxlength="40"><div class="plan-actions"><button type="button" class="btn primary" data-x="save">저장</button></div>`);
  s.wrap.addEventListener('click',async e=>{const x=e.target.closest('[data-x]');if(!x)return;const k=x.dataset.x;if(k==='close')return s.close();
   if(k==='del'){if(!confirm(`'${dn(m)}' 마인드맵을 삭제할까요? 휴지통에서 30일 안에 복구할 수 있습니다.`))return;await R().put({...m,deletedAt:new Date().toISOString()});s.close();window.archiveShow?.('story','relations');return}
   const name=s.wrap.querySelector('[data-in]').value.trim();if(!name){toast('이름을 적어 주세요.');return}m.name=name;await save(m);s.close();window.archiveRefresh?.()})}
 document.addEventListener('click',e=>{if(!e.target.closest('[data-mm-new]'))return;e.preventDefault();e.stopImmediatePropagation();chooser()},true);
 window.archiveMind={load,cards,count:()=>data.minds.length,has:id=>data.minds.some(m=>m.id===id),viewPage,addChild:()=>addChild(view.sel),chooser};
})();
