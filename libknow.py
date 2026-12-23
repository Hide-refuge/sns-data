# Library 4단계(지식 보관함) 적용 스크립트 — 저장소 맨 위 폴더에서: python3 libknow.py
# 고치는 파일: records.js, trash.js, areas.js, library.js, books.js, notes.js, index.html / 새 파일: know.js, know.css
import hashlib, os, sys
md = lambda b: hashlib.md5(b).hexdigest()
BEFORE = {'records.js': 'e905960983e1a811b8d68a0c82010984', 'trash.js': '17d831707d289908e47a902086f9dc4c', 'areas.js': 'ab75ab7cd05ee5f98678056c924b90ea', 'library.js': '6f132fb852f887478f318c1e54e2eb12', 'books.js': 'de9a6511e85709ff8cbb632639c8644b', 'notes.js': '6e6150b135b8bc96caa5ef58c9ade3b8', 'index.html': 'a45e44aafc0935b8bc41d3312813059a'}
AFTER = {'records.js': 'd8a0c46cf822204d597b2c1a3a9573c9', 'trash.js': '376d4a0abadc8f66208748d7d01b2d94', 'areas.js': '83760afe604a8e1f69c30f33a021d653', 'library.js': '14da873ce8e013525008760ccabd3186', 'books.js': '92f519e64644760c3ab9ada26f2e3953', 'notes.js': '6f63634a51af35b5d7152f352b16f3c8', 'index.html': 'a6343bb9191304f77102f8e02c1e1823', 'know.js': '330da35615dc6daf7f45965bc3c1ac83', 'know.css': '40dc2f6955feaac70ab7f131f1155055'}
EDITS = [('records.js', "'bcol','bnote'];", "'bcol','bnote','kitem'];"), ('trash.js', "bnote:'독서 노트'}", "bnote:'독서 노트',kitem:'지식 보관함'}"), ('areas.js', "bnote:'독서 노트'}", "bnote:'독서 노트',kitem:'지식 보관함'}"), ('areas.js', "const at=r.type==='bnote'?", 'const at=r.type===\'kitem\'?`data-kn="go" data-v="${esc(r.id)}"`:r.type===\'bnote\'?'), ('areas.js', 'const N=window.archiveNotes;if(N&&', "const K=window.archiveKnow;if(K&&st.area==='library'&&st.sub.library==='knowledge'){K.add();return}const N=window.archiveNotes;if(N&&"), ('areas.js', "fab.setAttribute('aria-label',note?", "fab.setAttribute('aria-label',st.area==='library'&&st.sub.library==='knowledge'&&window.archiveKnow?'지식 추가':note?"), ('library.js', "  if(T[0]==='notes'&&window.archiveNotes)", "  if(T[0]==='knowledge'&&window.archiveKnow)return window.archiveKnow.viewKnow(v,top);\n  if(T[0]==='notes'&&window.archiveNotes)"), ('books.js', 'projects:[],notes:[],set:null}', 'projects:[],notes:[],items:[],words:[],set:null}'), ('books.js', "notes:all.filter(r=>r.type==='bnote'),", "notes:all.filter(r=>r.type==='bnote'),items:all.filter(r=>r.type==='kitem'),words:all.filter(r=>r.type==='word'),"), ('books.js', 'new Set(q?C.notes.filter(n=>norm(n.text).includes(q)).map(n=>n.bookId):[])', "new Set(q?[...C.notes,...C.items].filter(n=>norm([n.title,n.text].join(' ')).includes(q)).map(n=>n.bookId):[])"), ('books.js', '<span class="none">Story 단어장 연결 · 4단계에서 열립니다</span>', '<span class="lb-tags">${window.archiveKnow?.conceptTags(b.id)||\'\'}</span>'), ('books.js', '<b>${sm.quotes}개</b>', '<b>${window.archiveKnow?window.archiveKnow.quotes(id):sm.quotes}개</b>'), ('books.js', '＋ 독서 기록</button>', '＋ 독서 기록</button>${window.archiveKnow?`<button type="button" data-kn="new" data-kind="quote" data-v="${esc(id)}">＋ 문장 수집</button>`:\'\'}'), ('books.js', 'window.archiveBooks={openBook,api:{', 'window.archiveBooks={openBook,api:{linkList,'), ('notes.js', 'window.archiveNotes={viewNotes,', 'window.archiveNotes={plain,viewNotes,'), ('notes.js', "confirm('이 독서 기록을 삭제할까요?\\n기록 휴지통에서 30일 안에 복구할 수 있습니다.')", "confirm('이 독서 기록을 삭제할까요?\\n기록 휴지통에서 30일 안에 복구할 수 있습니다.'+(n.quotes?.length||n.body?.idea||n.body?.ask||n.body?.act?'\\n이 기록에 적은 문장 · 아이디어 · 질문 · 실천도 지식 보관함에서 함께 빠집니다.':''))"), ('index.html', '<script src="./records.js?v=notes-20261223"></script>', '<script src="./records.js?v=know-20261223"></script>'), ('index.html', '<script src="./trash.js?v=notes-20261223"></script>', '<script src="./trash.js?v=know-20261223"></script>'), ('index.html', '<script src="./library.js?v=notes-20261223"></script>', '<script src="./library.js?v=know-20261223"></script>'), ('index.html', '<script src="./books.js?v=notes-20261223"></script>', '<script src="./books.js?v=know-20261223"></script>'), ('index.html', '<script src="./notes.js?v=notes-20261223"></script>', '<script src="./notes.js?v=know-20261223"></script>'), ('index.html', '<script src="./areas.js?v=notes-20261223"></script>', '<link rel="stylesheet" href="./know.css?v=know-20261223"><script src="./know.js?v=know-20261223"></script><script src="./areas.js?v=know-20261223"></script>')]
NEW = {'know.js': r'''/* know-20261223: Library 4단계 — 지식 보관함
   - 문장 수집 · 개념 사전 · 아이디어 · 질문 보관함 · 실천 항목 · 연관 자료
   - 독서 노트에 적은 문장 · 아이디어 · 질문 · 실천은 복사하지 않고 노트에서 바로 읽음(한 번만 저장). 여기서 고치면 노트가 고쳐짐
   - 직접 추가한 항목만 새 기록(type 'kitem')으로 저장
   - 개념 사전 ↔ Story 단어장: 같은 단어는 연결만 하고 새로 만들지 않음. 연결된 개념의 뜻은 Story 단어장 값을 보여 줌(잠금과 상관없이 표시 — 사용자 결정 B) */
(()=>{
 const B=window.archiveBooks?.api;if(window.SCRAP_GUEST_MODE||!B||window.archiveKnow)return;
 const {esc,uid,ds,short,num,norm,toast,put,sheet,colorOf,refresh,C}=B;const A=()=>window.archiveArea;
 const TABS=[['quote','문장 수집','문장'],['concept','개념 사전','개념'],['idea','아이디어','아이디어'],['ask','질문 보관함','질문'],['act','실천 항목','실천'],['ref','연관 자료','']];
 const ST={ask:[['open','미해결'],['dig','추가 조사'],['done','해결 완료']],act:[['todo','실천 예정'],['doing','진행 중'],['done','적용 완료']]};
 const IDEA=['기획','창작','개발','기타'];
 const MEMO={quote:'개인 메모',idea:'메모',ask:'찾은 답 · 메모',act:'실천 메모'};
 const one=k=>TABS.find(t=>t[0]===k)?.[2]||'';
 const book=id=>C().books.find(b=>b.id===id);
 const word=id=>C().words.find(w=>w.id===id);
 const first=k=>ST[k]?.[0][0]||'';
 /* ── 항목 모으기: 독서 노트에서 온 것 + 직접 추가한 것 ── */
 function items(kind){const out=[];
  for(const n of C().notes){const base={bookId:n.bookId,bookTitle:n.bookTitle,date:n.date,at:n.createdAt||'',noteId:n.id};
   if(kind==='quote')for(const q of n.quotes||[])out.push({...base,key:`n:${n.id}:${q.id}`,kind,text:q.text,page:q.page,memo:q.memo||'',fav:!!q.fav});
   else if(['idea','ask','act'].includes(kind)&&n.body?.[kind]){const m=n.k?.[kind]||{};out.push({...base,key:`n:${n.id}:${kind}`,kind,text:n.body[kind],page:0,memo:m.memo||'',fav:!!m.fav,status:m.status||first(kind),cat:m.cat||''})}}
  for(const r of C().items)if(r.kind===kind)out.push({...r,key:'k:'+r.id,date:r.date||String(r.createdAt||'').slice(0,10),at:r.createdAt||'',status:r.status||first(kind)});
  return out.sort((a,b)=>String(b.date).localeCompare(String(a.date))||String(b.at).localeCompare(String(a.at)))}
 const find=key=>{for(const k of ['quote','idea','ask','act','concept']){const x=items(k).find(i=>i.key===key);if(x)return x}return null};
 /* 항목 한 개 저장: 노트에서 온 것은 노트 안의 값을, 직접 추가한 것은 자기 기록을 고침 */
 async function write(it,o){await window.archiveBooks.load();
  if(it.noteId){const src=C().notes.find(n=>n.id===it.noteId);if(!src){toast('원래 독서 노트를 찾지 못했습니다.');return null}
   const n=JSON.parse(JSON.stringify(src));
   if(it.kind==='quote'){const id=it.key.split(':').slice(2).join(':'),i=(n.quotes||[]).findIndex(q=>q.id===id);if(i<0){toast('원래 문장을 찾지 못했습니다.');return null}if(o)n.quotes[i]={...n.quotes[i],...o};else n.quotes.splice(i,1)}
   else if(o){const {text,...m}=o;if(text!=null)n.body[it.kind]=text;if(Object.keys(m).length)n.k={...(n.k||{}),[it.kind]:{...(n.k?.[it.kind]||{}),...m}}}
   else{delete n.body[it.kind];if(n.k)delete n.k[it.kind]}
   n.text=window.archiveNotes.plain(n);return put(n)}
  const r=C().items.find(x=>x.id===it.id);if(!r){toast('항목을 찾지 못했습니다.');return null}
  return put(o?shape({...r,...o}):{...r,deletedAt:new Date().toISOString()})}
 /* 휴지통 · 홈 검색에 쓰는 제목 */
 function shape(r){r.title=r.kind==='concept'?r.term:String(r.text||'').replace(/\s+/g,' ').slice(0,60);if(r.kind==='concept')r.text=[r.meaning,r.example].filter(Boolean).join(' ');return r}
 /* 개념: Story에 연결돼 있으면 단어장 값을 보여 줌 */
 const view=c=>{const w=c.wordId?word(c.wordId):null;return {w,term:w?.term||c.term,meaning:w?(w.meaning||c.meaning):c.meaning}};
 const same=t=>{const k=norm(t).replace(/\s/g,'');return k?C().words.filter(w=>norm(w.term).replace(/\s/g,'')===k):[]};
 /* ── 화면 ── */
 const ui={tab:'quote',q:'',f:{},more:40};let seq=0;
 const src=i=>{const b=book(i.bookId),t=b?.title||(i.bookTitle?i.bookTitle+' (삭제된 책)':'');return `${t?`<${b?`button type="button" data-book-open="${esc(b.id)}"`:'span'} class="kb"><i style="background:${b?colorOf(b)[0]:'#9AA6BF'}"></i><span>${esc(t)}</span>${i.page?`<small> · p.${i.page}</small>`:''}</${b?'button':'span'}>`:'<span class="kb">직접 추가</span>'}`};
 const nl=s=>esc(s).replace(/\n/g,'<br>');
 function card(i){const q=i.kind==='quote';return `<article class="kc ${i.kind}"><p>${q?'“':''}${nl(i.text)}${q?'”':''}</p>${i.memo?`<div class="km"><em>${MEMO[i.kind]}</em>${nl(i.memo)}</div>`:''}
   ${ST[i.kind]?`<div class="ks" role="group" aria-label="상태">${ST[i.kind].map(([k,n])=>`<button type="button" class="${i.status===k?'on '+(k==='done'?'dn':''):''}" data-kn="st" data-k="${esc(i.key)}" data-v="${k}" aria-pressed="${i.status===k}">${n}</button>`).join('')}</div>`:''}
   <div class="kf">${src(i)}${i.cat?`<span class="lb-badge">${esc(i.cat)}</span>`:''}${q||i.kind==='idea'?`<button type="button" class="kv${i.fav?' on':''}" data-kn="fav" data-k="${esc(i.key)}" aria-label="즐겨찾기" aria-pressed="${i.fav}">${i.fav?'★':'☆'}</button>`:''}<button type="button" class="ke" data-kn="edit" data-k="${esc(i.key)}">편집</button></div></article>`}
 const storyTag=c=>{const {w}=view(c);return w?`<button type="button" class="kt on" data-word-open="${esc(w.id)}" title="Story 단어장에서 열기">Story 연결됨</button>`:`<button type="button" class="kt" data-kn="send" data-k="k:${esc(c.id)}">＋ 단어장으로</button>`};
 const cRow=c=>{const v=view(c),b=book(c.bookId);return `<article class="kr"><div class="kr-t"><b>${esc(v.term)}</b>${storyTag(c)}<button type="button" class="ke" data-kn="edit" data-k="k:${esc(c.id)}">편집</button></div><p>${v.meaning?nl(v.meaning):'<span class="none">뜻 미입력</span>'}</p>${c.example?`<div class="km"><em>활용 사례</em>${nl(c.example)}</div>`:''}${c.rel?.length?`<div class="kl">${c.rel.map(r=>`<button type="button" data-kn="rel" data-v="${esc(r)}">${esc(r)}</button>`).join('')}</div>`:''}${b?`<div class="kf">${src(c)}</div>`:''}</article>`};
 const mini=c=>{const v=view(c);return `<div class="lb-row"><span class="t"><b>${esc(v.term)}</b> · ${esc(v.meaning||'뜻 미입력')}</span>${storyTag(c)}</div>`};
 const filters=()=>({quote:[['fav','★ 즐겨찾기'],['memo','메모 있음']],concept:[['on','Story 연결됨'],['off','아직 안 보냄']],idea:[...IDEA.map(x=>[x,x])],ask:ST.ask,act:ST.act,ref:[]})[ui.tab];
 function pass(i,f){if(!f)return true;if(i.kind==='quote')return f==='fav'?i.fav:!!i.memo;if(i.kind==='concept')return !!view(i).w===(f==='on');if(i.kind==='idea')return (i.cat||'기타')===f;return i.status===f}
 const hay=i=>norm(i.kind==='concept'?[view(i).term,view(i).meaning,i.example,(i.rel||[]).join(' '),book(i.bookId)?.title].join(' '):[i.text,i.memo,book(i.bookId)?.title||i.bookTitle].join(' '));
 /* 연관 자료: 책마다 이어진 스크랩 · 도서 · 프로젝트 · 노트 링크 */
 function refs(){const q=norm(ui.q);return C().books.map(b=>{const l=B.linkList(b),u=[...new Map(C().notes.filter(n=>n.bookId===b.id).flatMap(n=>(n.urls||[]).filter(B.okUrl).map(x=>[x,n.date]))).entries()];return {b,l,u,n:C().notes.filter(n=>n.bookId===b.id).length}}).filter(x=>(x.l.length||x.u.length||x.n)&&(!q||norm([x.b.title,...x.l.map(i=>i.name),...x.u.map(y=>y[0])].join(' ')).includes(q))).sort((a,b)=>(b.l.length+b.u.length)-(a.l.length+a.u.length))}
 function refHtml(){const l=refs();if(!l.length)return empty(ui.q?'찾는 자료가 없습니다':'아직 이어진 자료가 없습니다','책 상세의 연결 정보에서 스크랩 · 다른 책 · Work 프로젝트를 이으면 여기에 모입니다.');
  const G=[['post','스크랩'],['book','관련 도서'],['project','프로젝트']];
  return `<div class="kref">${l.slice(0,ui.more).map(({b,l,u,n})=>`<section class="panel"><div class="kf">${src({bookId:b.id})}</div>${G.map(([k,nm])=>{const x=l.filter(i=>i.kind===k);return x.length?`<div class="kg"><em>${nm}</em><span class="lb-tags">${x.map(i=>`<span class="lb-tag"><button type="button" ${i.at}>${esc(i.name)}</button></span>`).join('')}</span></div>`:''}).join('')}${u.length?`<div class="kg"><em>노트 링크</em><span class="ku">${u.map(([x])=>`<a href="${esc(x)}" target="_blank" rel="noopener noreferrer">${esc(x)} ↗</a>`).join('')}</span></div>`:''}${n?`<div class="kg"><em>독서 노트</em><span class="lb-tags"><span class="lb-tag"><button type="button" data-bn="go" data-v="${esc(b.id)}">${n}개 보기</button></span></span></div>`:''}</section>`).join('')}</div>${l.length>ui.more?more(l.length):''}`}
 const empty=(t,d)=>`<div class="panel area-empty"><b>${t}</b><p>${d}</p></div>`;
 const more=n=>`<button type="button" class="btn bn-more" data-kn="more">${n-ui.more}개 더 보기</button>`;
 const NONE={quote:['아직 모은 문장이 없습니다','독서 노트에 적은 문장이 자동으로 모입니다. ＋ 문장으로 직접 추가할 수도 있습니다.'],concept:['아직 정리한 개념이 없습니다','＋ 개념으로 책에서 만난 용어와 뜻을 적어 보세요. Story 단어장에 있는 단어는 불러와서 연결합니다.'],idea:['아직 아이디어가 없습니다','독서 노트의 아이디어 칸에 적으면 여기에 모입니다.'],ask:['아직 질문이 없습니다','독서 노트의 질문 칸에 적으면 여기에 모이고, 해결 상태를 관리할 수 있습니다.'],act:['아직 실천 항목이 없습니다','독서 노트의 실천 칸에 적으면 여기에 모이고, 진행 상태를 관리할 수 있습니다.']};
 function drawList(){const box=document.getElementById('knList');if(!box)return;if(ui.tab==='ref'){box.innerHTML=refHtml();return}
  const all=items(ui.tab),f=ui.f[ui.tab]||'',q=norm(ui.q),l=all.filter(i=>pass(i,f)&&(!q||hay(i).includes(q)));
  if(!all.length){box.innerHTML=empty(...NONE[ui.tab]);return}if(!l.length){box.innerHTML=empty('조건에 맞는 항목이 없습니다','검색어나 고른 조건을 바꿔 보세요.');return}
  box.innerHTML=`<div class="${ui.tab==='concept'?'krs':'kcs'}">${l.slice(0,ui.more).map(ui.tab==='concept'?cRow:card).join('')}</div>${l.length>ui.more?more(l.length):''}`}
 function drawTools(){const t=document.getElementById('knTools');if(!t)return;const F=filters(),cur=ui.f[ui.tab]||'',all=ui.tab==='ref'?[]:items(ui.tab),sg=document.getElementById('knSeg'),x=sg.scrollLeft;
  sg.innerHTML=TABS.map(([k,n])=>`<button type="button" role="tab" data-kn="tab" data-v="${k}" class="${ui.tab===k?'on':''}" aria-selected="${ui.tab===k}">${n}${k==='ref'?'':` <small>${items(k).length}</small>`}</button>`).join('');sg.scrollLeft=x;
  t.innerHTML=F.length?`<div class="lb-frow" role="group" aria-label="거르기"><button type="button" class="lb-chip${cur?'':' on'}" data-kn="f" data-v="" aria-pressed="${!cur}">전체</button>${F.map(([k,n])=>`<button type="button" class="lb-chip${cur===k?' on':''}" data-kn="f" data-v="${esc(k)}" aria-pressed="${cur===k}">${n}<small>${all.filter(i=>pass(i,k)).length}</small></button>`).join('')}</div>`:'';
  const a=document.getElementById('knAdd');a.hidden=ui.tab==='ref';a.textContent='＋ '+one(ui.tab);const qi=document.getElementById('knQ');qi.placeholder=({quote:'문장 · 출처 도서 · 메모 검색',concept:'용어 · 뜻 · 활용 사례 검색',ref:'책 · 스크랩 · 프로젝트 · 링크 검색'})[ui.tab]||'내용 · 출처 도서 · 메모 검색'}
 function drawSide(){const s=document.getElementById('knSide');if(!s)return;const c=items('concept'),n=(k,v)=>items(k).filter(i=>i.status===v).length;s.dataset.tab=ui.tab;
  s.innerHTML=`${ui.tab==='concept'?'':`<div class="panel"><div class="lb-h2"><b>개념 사전</b><span>Story 단어장과 연결</span></div>${c.slice(0,4).map(mini).join('')||'<p class="none">아직 정리한 개념이 없습니다.</p>'}<p class="kh">Story 단어장에 이미 있는 단어는 불러오기만 하고 새로 만들지 않습니다.</p>${c.length>4?`<button type="button" class="bn-all" data-kn="tab" data-v="concept">개념 ${c.length}개 모두 보기 →</button>`:''}</div>`}
   <div class="panel"><div class="lb-h2"><b>질문 · 실천 현황</b><span>누르면 해당 목록</span></div><div class="kstat">${[['ask','open','미해결 질문'],['ask','dig','추가 조사'],['ask','done','해결 완료'],['act','todo','실천 예정'],['act','doing','진행 중'],['act','done','적용 완료']].map(([k,v,t])=>`<button type="button" data-kn="jump" data-k="${k}" data-v="${v}"><small>${t}</small><b>${n(k,v)}</b></button>`).join('')}</div></div>`}
 const redraw=()=>{drawTools();drawList();drawSide()};
 async function viewKnow(v,top){const my=++seq;await window.archiveBooks.load();if(my!==seq||A()?.area!=='library'||A().sub.library!=='knowledge')return;
  if(!document.getElementById('knList')){v.innerHTML=top+`<div id="knSeg" class="area-seg" role="tablist" aria-label="지식 종류"></div><div class="lb-toolbar"><input id="knQ" class="lb-search" type="search" autocomplete="off" aria-label="지식 보관함 검색" value="${esc(ui.q)}"><button type="button" class="lb-add" id="knAdd" data-kn="add"></button></div><div id="knTools" class="lb-filter"></div><div class="kn-grid"><div id="knList"></div><aside id="knSide"></aside></div>`;
   window.archiveLib?.centerTab?.(v);const q=v.querySelector('#knQ');q.addEventListener('input',()=>{ui.q=q.value;ui.more=40;drawList()})}
  redraw();const sg=document.getElementById('knSeg'),on=sg.querySelector('.on');sg.scrollLeft=on.offsetLeft-sg.offsetLeft-(sg.clientWidth-on.offsetWidth)/2}
 /* ── 추가 · 편집 창 ── */
 let openS=null;
 const chips=(k,l,cur)=>`<div class="plan-chips">${l.map(([v,n])=>`<button type="button" data-g="${k}" data-v="${esc(v)}" class="${cur===v?'on':''}" aria-pressed="${cur===v}">${esc(n)}</button>`).join('')}</div>`;
 async function itemSheet(kind,opt={}){if(openS)return;await window.archiveBooks.load();if(openS)return;const it=opt.key?find(opt.key):null;if(opt.key&&!it){toast('항목을 찾지 못했습니다.');return}
  kind=it?.kind||kind;const isC=kind==='concept',d=it?{text:it.text||'',bookId:it.bookId||'',page:it.page||'',memo:it.memo||'',cat:it.cat||'',status:it.status||'',term:it.term||'',meaning:it.meaning||'',example:it.example||'',rel:(it.rel||[]).join(', '),wordId:it.wordId||''}
   :{text:'',bookId:opt.bookId||'',page:'',memo:'',cat:'',status:first(kind),term:opt.term||'',meaning:'',example:'',rel:'',wordId:''};
  const s=sheet(`${one(kind)} ${it?'편집':'추가'}`);openS=s;const w=s.w,base=JSON.stringify(d);
  const close=()=>{s.close();openS=null},keep=()=>w.querySelectorAll('[data-i]').forEach(i=>d[i.dataset.i]=i.value),safe=()=>{keep();if(JSON.stringify(d)!==base&&!confirm('저장하지 않은 내용이 있습니다. 닫을까요?'))return;close()};
  const inp=(k,l,o='')=>`<div class="plan-field"><label for="kn-${k}">${l}</label><input id="kn-${k}" data-i="${k}" autocomplete="off" value="${esc(d[k])}" ${o}></div>`;
  const ta=(k,l,r,p='')=>`<div class="plan-field"><label for="kn-${k}">${l}</label><textarea id="kn-${k}" data-i="${k}" rows="${r}" placeholder="${p}">${esc(d[k])}</textarea></div>`;
  const wd=()=>d.wordId?word(d.wordId):null;
  const hits=()=>{const q=norm(d.term);if(!q||wd())return '';const ex=same(d.term),l=[...ex,...C().words.filter(x=>!ex.includes(x)&&norm(x.term).startsWith(q))].slice(0,5);return l.length?`<div class="kw"><em>Story 단어장에 있는 단어 — 누르면 연결합니다</em>${l.map(x=>`<button type="button" data-g="link" data-v="${esc(x.id)}"><b>${esc(x.term)}</b> ${esc((x.meaning||'뜻 미입력').slice(0,60))}</button>`).join('')}</div>`:''};
  const draw=()=>{const lw=wd(),b=book(d.bookId);
   w.innerHTML=`<div class="lb-spanel bn-sheet"><div class="lb-stop"><button type="button" class="memo-x" data-g="close" aria-label="닫기">✕</button><b>${one(kind)} ${it?'편집':'추가'}</b><span></span></div><div class="bn-form">
   ${it?.noteId?`<p class="bn-hint">독서 노트(${short(it.date)})에 적은 내용입니다. 여기서 고치면 독서 노트도 함께 바뀝니다.</p>`:''}
   ${isC?(lw?`<div class="kw on"><em>Story 단어장과 연결됨</em><b>${esc(lw.term)}</b><p>${lw.meaning?nl(lw.meaning):'뜻 미입력'}</p><small>뜻은 Story 단어장에 저장된 내용입니다. 고치려면 단어장에서 편집해 주세요.</small><button type="button" data-g="unlink">연결 끊기</button></div>`:`${inp('term','용어 <small>(필수)</small>','maxlength="60" placeholder="예: 프로토타입"')}<div id="knHits">${hits()}</div>${ta('meaning','뜻',3,'내 말로 풀어 적은 정의')}`)+ta('example','활용 사례',2,'어디에 어떻게 쓰이는지')+inp('rel','관련 개념 <small>(쉼표로 구분)</small>','maxlength="200"')
    :ta('text',one(kind)+' <small>(필수)</small>',4)}
   ${kind==='idea'?`<div class="plan-field"><label>종류</label>${chips('cat',IDEA.map(x=>[x,x]),d.cat)}</div>`:''}${ST[kind]?`<div class="plan-field"><label>상태</label>${chips('status',ST[kind],d.status)}</div>`:''}
   ${it?.noteId?`<div class="kf">${src(it)}</div>${kind==='quote'?inp('page','쪽','inputmode="numeric" maxlength="5"'):''}`:`<div class="${isC||kind==='quote'?'kbp':''}"><div class="plan-field"><label for="kn-book">출처 도서 <small>(선택)</small></label><select id="kn-book" data-i="bookId"><option value="">없음</option>${d.bookId&&!b?`<option value="${esc(d.bookId)}" selected>(삭제된 책)</option>`:''}${[...C().books].sort((a,b)=>String(b.updatedAt).localeCompare(String(a.updatedAt))).map(x=>`<option value="${esc(x.id)}"${x.id===d.bookId?' selected':''}>${esc(x.title)}</option>`).join('')}</select></div>${isC||kind==='quote'?inp('page','쪽','inputmode="numeric" maxlength="5"'):''}</div>`}
   ${isC?'':ta('memo',MEMO[kind],2)}
   <div class="bn-foot">${it?'<button type="button" class="btn danger" data-g="del">삭제</button>':''}<button type="button" class="lb-add" data-g="save">저장</button></div></div></div>`;
   const t=w.querySelector('#kn-term');t?.addEventListener('input',()=>{d.term=t.value;w.querySelector('#knHits').innerHTML=hits()})};
  draw();if(!it&&matchMedia('(hover:hover)').matches)setTimeout(()=>w.querySelector('[data-i]')?.focus(),40);
  w.addEventListener('keydown',e=>{if(e.key==='Escape'){e.stopPropagation();safe()}});let busy=false;
  w.addEventListener('click',async e=>{const t=e.target.closest('[data-g]');if(!t||busy)return;const k=t.dataset.g,v=t.dataset.v;if(k==='close'){safe();return}keep();
   if(k==='cat'||k==='status'){d[k]=k==='cat'&&d[k]===v?'':v;draw();w.querySelector(`[data-g=${k}][data-v="${CSS.escape(v)}"]`)?.focus({preventScroll:true});return}
   if(k==='link'){const x=word(v);d.wordId=v;d.term=x.term;draw();return}
   if(k==='unlink'){const x=wd();if(!d.meaning&&x)d.meaning=x.meaning||'';d.wordId='';draw();return}
   if(k==='del'){if(!confirm(it.noteId?`이 ${one(kind)}을(를) 삭제할까요?\n독서 노트에서도 지워지고, 휴지통으로 가지 않아 되돌릴 수 없습니다.`:`이 항목을 삭제할까요?\n기록 휴지통에서 30일 안에 복구할 수 있습니다.${isC&&wd()?'\nStory 단어장의 단어는 그대로 남습니다.':''}`))return;busy=true;const r=await write(it,null);busy=false;if(r){close();toast('삭제했습니다.');refresh()}return}
   if(k==='save'){const main=isC?'term':'text';if(!(isC&&wd())&&!d[main].trim()){w.querySelector(`[data-i=${main}]`).focus();toast(isC?'용어를 적어 주세요.':'내용을 적어 주세요.');return}
    const pg=num(d.page),bk=book(d.bookId);if(pg&&bk?.pages&&pg>bk.pages){w.querySelector('[data-i=page]').focus();toast(`전체 ${bk.pages}쪽보다 큽니다.`);return}
    if(isC){const nm=norm(wd()?.term||d.term),dup=C().items.find(x=>x.kind==='concept'&&x.id!==it?.id&&(d.wordId?x.wordId===d.wordId:norm(view(x).term)===nm));if(dup){toast('이미 개념 사전에 있는 용어입니다.');return}}
    let o;if(isC)o={term:(wd()?.term||d.term).replace(/\s+/g,' ').trim(),meaning:d.meaning.trim(),example:d.example.trim(),rel:[...new Set(d.rel.split(/[,#\n]/).map(x=>x.trim()).filter(Boolean))],wordId:d.wordId};
    else{o={text:d.text.trim(),memo:d.memo.trim()};if(kind==='idea')o.cat=d.cat;if(ST[kind])o.status=d.status}
    if(kind==='quote'||isC)o.page=pg;if(!it?.noteId){o.bookId=d.bookId;o.bookTitle=bk?.title||it?.bookTitle||''}
    busy=true;const r=it?await write(it,o):await put(shape({id:uid(),type:'kitem',kind,date:ds(),fav:false,...o}));busy=false;if(!r)return;close();toast(it?'저장했습니다.':`${one(kind)}을(를) 추가했습니다.`.replace('을(를)',/[장념]$/.test(one(kind))?'을':'를'));
    if(!it&&A()?.area==='library'&&A().sub.library==='knowledge'){ui.tab=kind;ui.f[kind]=''}refresh()}})}
 /* ── Story 단어장으로 보내기 ── */
 async function send(key){await window.archiveBooks.load();const c=find(key);if(!c||openS)return;const ex=same(c.term);
  const link=async id=>{if(await write(c,{wordId:id})){toast('Story 단어장의 단어와 연결했습니다.');refresh()}};
  if(ex.length===1){await link(ex[0].id);return}
  const S=window.archiveStory,s=sheet('단어장으로 보내기','small');openS=s;const close=()=>{s.close();openS=null};
  s.w.innerHTML=ex.length?`<div class="lb-spanel"><div class="lb-h2"><b>어느 뜻과 연결할까요?</b></div><div class="kw"><em>'${esc(c.term)}'이(가) 단어장에 ${ex.length}개 있습니다</em>${ex.map((x,i)=>`<button type="button" data-l="${esc(x.id)}"><b>${esc(x.term)} ${x.sense||i+1}</b> ${esc((x.meaning||'뜻 미입력').slice(0,60))}</button>`).join('')}</div><div class="lb-sfoot"><button type="button" class="btn" data-x>취소</button></div></div>`
   :`<form class="lb-spanel"><div class="lb-h2"><b>Story 단어장으로 보내기</b></div><p class="kp"><b>${esc(c.term)}</b><br>${c.meaning?nl(c.meaning):'뜻 미입력'}</p><div class="plan-field bn-form"><label for="knCat">단어장 분류</label><select id="knCat">${(S?.MENUS||[]).map(m=>`<optgroup label="${esc(m[1])}">${m[3].map(n=>`<option value="wc-${n}"${n==='26'?' selected':''}>${esc(S.CATS[n][0])}</option>`).join('')}</optgroup>`).join('')}</select></div><div class="lb-sfoot"><button type="button" class="btn" data-x>취소</button><button type="submit" class="btn primary">보내기</button></div></form>`;
  s.w.addEventListener('keydown',e=>{if(e.key==='Escape'){e.stopPropagation();close()}});
  s.w.addEventListener('click',async e=>{if(e.target.closest('[data-x]')||e.target===s.w){close();return}const l=e.target.closest('[data-l]');if(l){close();await link(l.dataset.l)}});
  let sent=false;s.w.querySelector('form')?.addEventListener('submit',async e=>{e.preventDefault();if(sent)return;sent=true;const w={id:uid(),type:'word',term:c.term,title:c.term,sense:0,meaning:c.meaning||'',cats:[s.w.querySelector('#knCat').value].filter(Boolean),example:c.example||'',srcType:'own',srcText:'',syn:[],ant:[],rel:c.rel||[],pure:[],genre:[],mood:[],feel:[],dir:[],style:[],situ:[],assoc:[],intensity:0,importance:2,fav:false,status:'todo'};
   w.text=[w.meaning,w.example].filter(Boolean).join(' ');const r=await put(w);if(!r){sent=false;return}close();if(await write(c,{wordId:w.id})){toast(`'${c.term}'을(를) 단어장에 등록하고 연결했습니다.`);refresh()}})}
 document.addEventListener('click',async e=>{const t=e.target.closest?.('[data-kn]');if(!t)return;const k=t.dataset.kn,v=t.dataset.v,key=t.dataset.k;
  if(k==='tab'){ui.tab=v;ui.more=40;redraw();t.closest('#knSide')&&document.getElementById('knSeg').scrollIntoView({block:'nearest'});return}
  if(k==='f'){ui.f[ui.tab]=v;ui.more=40;drawTools();drawList();return}
  if(k==='jump'){ui.tab=key;ui.f[key]=v;ui.q='';const q=document.getElementById('knQ');if(q)q.value='';redraw();document.getElementById('knSeg').scrollIntoView({block:'nearest'});return}
  if(k==='more'){ui.more+=40;drawList();return}
  if(k==='add'){itemSheet(ui.tab==='ref'?'quote':ui.tab);return}
  if(k==='new'){itemSheet(t.dataset.kind,{bookId:v});return}
  if(k==='edit'){itemSheet('',{key});return}
  if(k==='send'){send(key);return}
  if(k==='rel'){const x=items('concept').find(c=>norm(view(c).term)===norm(v));if(x)itemSheet('',{key:x.key});else itemSheet('concept',{term:v});return}
  if(k==='go'){await window.archiveBooks.load();const x=find('k:'+v);if(!x)return;ui.tab=x.kind;ui.f[x.kind]='';ui.q='';window.archiveShow?.('library','knowledge');itemSheet('',{key:x.key});return}
  const it=find(key);if(!it)return;
  if(k==='fav'){if(await write(it,{fav:!it.fav}))refresh()}else if(k==='st'&&it.status!==v){if(await write(it,{status:v}))refresh()}});
 /* 도서 상세에서 쓰는 값 */
 const ofBook=(id,k)=>items(k).filter(i=>i.bookId===id);
 const conceptTags=id=>ofBook(id,'concept').map(c=>{const {w,term}=view(c);return `<span class="lb-tag${w?' story':''}"><button type="button" data-kn="edit" data-k="${esc(c.key)}">${esc(term)}${w?' · Story':''}</button></span>`}).join('')+`<span class="lb-tag"><button type="button" data-kn="new" data-kind="concept" data-v="${esc(id)}">＋ 개념 추가</button></span>`;
 window.archiveKnow={viewKnow,items,quotes:id=>ofBook(id,'quote').length,conceptTags,add:()=>itemSheet(ui.tab==='ref'?'quote':ui.tab),addLabel:()=>`${one(ui.tab==='ref'?'quote':ui.tab)} 추가`};
})();
''', 'know.css': r'''/* know-20261223: 지식 보관함 */
#knSeg{margin-bottom:12px}#knSeg small{margin-left:3px;font-size:12px;color:#5B6B90!important}
.kn-grid{display:grid;grid-template-columns:minmax(0,1fr);gap:16px;align-items:start;margin-bottom:22px}
#knSide{display:flex;flex-direction:column;gap:14px;min-width:0}#knSide .panel{padding:18px!important}
@media (min-width:1180px){.kn-grid{grid-template-columns:minmax(0,1.65fr) minmax(300px,1fr)}}
@media (max-width:1179px){#knSide:not([data-tab="quote"]){display:none}}
.kcs{display:grid;grid-template-columns:repeat(auto-fill,minmax(min(100%,270px),1fr));gap:12px;align-items:start}
.krs{display:flex;flex-direction:column;gap:10px}
.kc,.kr{box-sizing:border-box;min-width:0;padding:16px 16px 10px;border-radius:16px;background:#fff;border:1px solid #E6ECFA;box-shadow:0 4px 14px #25315a08}
.kc>p,.kr>p{margin:0 0 10px;font-size:14.5px;line-height:1.65;color:#1E2A4A;word-break:keep-all;overflow-wrap:anywhere}
.kr>p{font-size:14px;margin:4px 0 8px}
.km{margin:0 0 10px;padding:8px 12px;border-radius:10px;background:#F5F8FF;font-size:13px;line-height:1.55;color:#3A4A70;overflow-wrap:anywhere}
.km em{display:block;font-style:normal;font-size:11.5px;font-weight:700;color:#5B6B90}
.kf{display:flex;align-items:center;gap:6px;min-width:0}
.kb{flex:1;min-width:0;min-height:34px;display:flex;align-items:center;border:0;background:none;padding:0;font:inherit;font-size:12.5px;color:#5B6B90;text-align:left;white-space:nowrap}
.kb span{min-width:0;overflow:hidden;text-overflow:ellipsis}.kb small{flex:0 0 auto;margin-left:4px;font-size:12.5px}
.kb i{flex:0 0 auto;width:8px;height:8px;border-radius:50%;margin-right:7px}
.kv,.ke{flex:0 0 auto;border:0;background:none;min-height:36px;min-width:36px;padding:0 4px;font:inherit}
.kv{font-size:18px;color:#8A97B8}.kv.on{color:#E8960C}.ke{font-size:12.5px;font-weight:600;color:#1E50E6}
.ks{display:flex;gap:2px;padding:3px;margin:0 0 8px;border-radius:11px;background:#EEF2FB}
.ks button{flex:1;min-height:34px;border:0;border-radius:9px;background:none;padding:0 4px;font:inherit;font-size:12.5px;font-weight:600;color:#4A5A80;white-space:nowrap}
.ks button.on{background:#fff;color:#1E50E6;box-shadow:0 1px 6px rgba(30,80,230,.14)}.ks button.dn{color:#1E7A4C}
.kr-t{display:flex;align-items:center;gap:8px}.kr-t>b{flex:1;min-width:0;font-size:15.5px;color:#16244A;overflow-wrap:anywhere}
.kt{flex:0 0 auto;min-height:32px;border:0;border-radius:999px;padding:0 11px;background:#EEF3FF;font:inherit;font-size:12px;font-weight:600;color:#1E50E6;white-space:nowrap}
.kt.on,.lb-tag.story{background:#F3EEFF}.kt.on,.lb-tag.story button{color:#6D28D9}
.kl{display:flex;flex-wrap:wrap;gap:6px;margin-bottom:6px}.kl button{border:1px solid #DFE6F5;background:#fff;border-radius:999px;min-height:32px;padding:0 11px;font:inherit;font-size:12.5px;color:#3A4A70}
.kh{margin:10px 0 0;font-size:12.5px;line-height:1.5;color:#5B6B90}
.kstat{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:8px}
.kstat button{text-align:left;padding:10px 12px;border-radius:12px;background:#F6F8FE;border:1px solid #E6ECFA;font:inherit}
.kstat small,.kstat b{display:block}.kstat small{font-size:11.5px;white-space:nowrap}.kstat b{font-size:17px;color:#16244A}
.kref{display:grid;gap:12px}.kref .panel{padding:14px 16px!important}.kref .kb{font-size:14.5px;font-weight:700;color:#16244A}
.kg{display:flex;gap:10px;align-items:flex-start;padding:5px 0}.kg em{flex:0 0 64px;font-style:normal;font-size:12px;font-weight:700;color:#5B6B90;line-height:30px}
.ku{min-width:0;display:flex;flex-direction:column}.ku a{font-size:13px;line-height:30px;color:#1E50E6;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
/* 창 */
.kbp{display:grid;grid-template-columns:minmax(0,1fr) 90px;gap:12px}
.kw{display:flex;flex-direction:column;gap:6px;padding:12px;border-radius:14px;background:#F7F3FF;border:1px solid #E6DCFB;font-size:13.5px;color:#293142}
.kw em{font-style:normal;font-size:12px;font-weight:700;color:#6D28D9}.kw p{margin:0;line-height:1.55}.kw small{color:#5B6B90}
.kw button{min-height:40px;border:1px solid #E6DCFB;border-radius:10px;background:#fff;padding:6px 12px;text-align:left;font:inherit;font-size:13px;color:#3A4A70}.kw button b{color:#16244A}
.kw.on button{align-self:flex-start;color:#B93C0A}
#knHits:empty{display:none}
.kp{margin:0;font-size:14px;line-height:1.6;color:#293142}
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
print('완료 - Library 4단계(지식 보관함)')
