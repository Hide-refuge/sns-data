/* codeday-20270101: Learn › Coding › 학습 — 오늘의 지식(하루 한 주제)
   - 주제는 daytopics.js. 날짜가 아니라 '아직 답하지 않은 첫 주제'가 열리므로 며칠 못 들어와도 건너뛰거나 쌓이지 않음
   - 답: no 모르겠음(내일 다시) · mid 헷갈림(3일 뒤) · ok 이해함(개념 카드로 저장할지 물음)
   - 저장: 기록 종류 'setting', id 'code-day-기기번호' {items:{주제id:{g 답, d 다시 볼 날, t 답한 시각, f 처음 답한 날, n 횟수}}, days:{날짜:1}}. 기기마다 따로 쓰고 읽을 때 합침
   - 저장하지 못하면 localStorage archive-day-pending에 두었다가 다음에 저장
   - 자세한 설명: 한국어 위키백과 공식 API(키 없음, CC BY-SA 4.0)의 첫머리. 한 번 받은 것은 이 기기에 보관. 못 받으면 링크만 */
(()=>{
 if(window.SCRAP_GUEST_MODE||window.archiveDay||!window.archiveDayTopics)return;
 const R=()=>window.archiveRecords,C=()=>window.archiveCode,esc=s=>String(s??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
 const ALL=window.archiveDayTopics.flatMap(([g,L],gi)=>L.map(([id,title,one,meta,site,code,wiki,mdn])=>({id,title,one,meta,site,code,wiki,mdn,g,gi}))).map((t,i)=>({...t,i})),by=new Map(ALL.map(t=>[t.id,t])),N=ALL.length;
 const ds=(d=new Date())=>`${d.getFullYear()}-${String(d.getMonth()+1).padStart(2,'0')}-${String(d.getDate()).padStart(2,'0')}`,parse=s=>{const [y,m,d]=s.split('-').map(Number);return new Date(y,m-1,d)},plus=(s,n)=>{const d=parse(s);d.setDate(d.getDate()+n);return ds(d)};
 const md=s=>{const d=parse(s);return `${d.getMonth()+1}월 ${d.getDate()}일`},ago=s=>{const n=Math.round((parse(ds())-parse(s))/864e5);return n<=0?'오늘':n===1?'어제':`${n}일 전`};
 const G={no:['모르겠음','n','내일 다시',1],mid:['헷갈림','s','3일 뒤 다시',3],ok:['이해함','y','개념에 저장',0]},tag=g=>`<em class="cd-t ${G[g][1]}">${G[g][0]}</em>`;
 /* ── 저장 ── */
 const DEV='archive-learn-device',PEND='archive-day-pending',pre='code-day-';
 const dev=(()=>{try{let v=localStorage.getItem(DEV);if(!/^[a-z0-9]{8}$/.test(v||'')){v=Array.from(crypto.getRandomValues(new Uint8Array(8)),b=>'abcdefghijklmnopqrstuvwxyz0123456789'[b%36]).join('');localStorage.setItem(DEV,v)}return v}catch{return 'shared00'}})(),SID=pre+dev;
 let others=[],mine={items:{},days:{}},items={},days={},dirty=false,chain=Promise.resolve();
 const good=c=>c&&G[c.g]&&/^\d{4}-\d\d-\d\d$/.test(c.f||'');
 function merge(){items={};days={};[...others,mine].forEach(r=>{Object.entries(r.items||{}).forEach(([k,c])=>{if(!by.has(k)||!good(c))return;const o=items[k];items[k]=!o?{...c}:{...(String(c.t)>=String(o.t)?c:o),f:o.f<c.f?o.f:c.f}});Object.keys(r.days||{}).forEach(d=>{days[d]=1})})}
 function load(all){const L=all.filter(r=>r.type==='setting'&&String(r.id).startsWith(pre));others=L.filter(r=>r.id!==SID);
  if(!dirty){const o=L.find(r=>r.id===SID);mine={items:{...(o?.items||{})},days:{...(o?.days||{})}};try{const p=JSON.parse(localStorage.getItem(PEND)||'null');if(p?.items&&p.days){mine=p;dirty=true;flush()}}catch{}}merge()}
 function flush(){if(!dirty)return chain;dirty=false;const snap=JSON.parse(JSON.stringify(mine));
  return chain=chain.then(()=>R().put({id:SID,type:'setting',key:'day',title:'',...snap})).then(()=>{if(!dirty)try{localStorage.removeItem(PEND)}catch{}return true},()=>{dirty=true;return false})}
 async function answer(id,g){const t=ds(),o=items[id];mine.items[id]={g,d:G[g][3]?plus(t,G[g][3]):'',t:new Date().toISOString(),f:o?.f||t,n:(o?.n||0)+1};mine.days[t]=1;dirty=true;try{localStorage.setItem(PEND,JSON.stringify(mine))}catch{}merge();
  if(!await flush())C().toast('아직 저장하지 못했습니다. 이 기기에 보관했다가 다음에 저장합니다.')}
 document.addEventListener('visibilitychange',()=>{if(document.visibilityState==='hidden'){flush();return}if(drawn&&drawn!==ds()&&document.getElementById('cdBox')&&!document.querySelector('.cd-m')&&['home','stu'].includes(C()?.ui.tab)){ui.more='';C().paint()}});
 /* ── 계산 ── */
 const ui={v:'today',id:'',more:''};let drawn='';
 const seen=()=>Object.keys(items).length,fresh=()=>ALL.find(t=>!items[t.id]),doneToday=()=>Object.values(items).some(c=>c.f===ds());
 const due=()=>ALL.filter(t=>{const c=items[t.id];return c&&c.g!=='ok'&&c.d<=ds()}).sort((a,b)=>items[a.id].d.localeCompare(items[b.id].d));
 const open=()=>{const f=fresh();return f&&(!doneToday()||ui.more===ds())?f:null};
 function streak(){let d=ds(),n=0;if(!days[d])d=plus(d,-1);while(days[d]){n++;d=plus(d,-1)}return n}
 const last=()=>ALL.filter(t=>items[t.id]).sort((a,b)=>String(items[b.id].t).localeCompare(String(items[a.id].t)));
 const day=t=>{const c=items[t.id];return ds(new Date(c.t))},card=t=>C().notes().find(n=>n.day===t.id)||C().notes().find(n=>n.kind==='con'&&String(n.title).trim().toLowerCase()===t.title.toLowerCase());
 const summary=()=>{const s=streak();return `${seen()} / ${N}${s?` · 연속 ${s}일`:''}`};
 /* ── 위키백과 ── */
 const WK='archive-wiki-intro';let wk;const cache=()=>{if(!wk)try{wk=JSON.parse(localStorage.getItem(WK)||'{}')||{}}catch{wk={}}return wk};
 /* 첫 괄호(영어 이름 · 한자 · 문화어)를 빼고 온전한 문장만 170자쯤까지 */
 function tidy(x){x=String(x||'').replace(/\s+/g,' ').trim();const a=x.indexOf('('),b=x.indexOf(')',a);if(a>0&&a<40&&b>a&&/[a-z]{3}|[一-龥]|문화어/i.test(x.slice(a,b)))x=x.slice(0,a)+x.slice(b+1);
  let o='';for(const s of x.match(/.*?다\.(?=\s|$)/g)||[]){if(o&&(o+s).length>170)break;o+=s}return o.trim()||(x.length>170?x.slice(0,170)+'…':x)}
 async function wiki(title){const c=cache();if(c[title])return c[title];const ab=new AbortController(),tm=setTimeout(()=>ab.abort(),8000);
  try{const r=await fetch('https://ko.wikipedia.org/w/api.php?'+new URLSearchParams({action:'query',format:'json',formatversion:'2',redirects:'1',prop:'extracts',exintro:'1',explaintext:'1',exchars:'600',origin:'*',titles:title}),{signal:ab.signal,credentials:'omit'});if(!r.ok)throw Error(r.status);const t=tidy((await r.json())?.query?.pages?.[0]?.extract);if(!t)throw Error('빈 답');c[title]=t;try{localStorage.setItem(WK,JSON.stringify(c))}catch{}return t}finally{clearTimeout(tm)}}
 const wurl=t=>'https://ko.wikipedia.org/wiki/'+encodeURIComponent(t.replace(/ /g,'_')),A=(u,x)=>`<a href="${u}" target="_blank" rel="noopener noreferrer">${x} ↗</a>`;
 const wtext=x=>`<p>${esc(x)}</p>`,credit=t=>`<span>출처: 한국어 위키백과 「${esc(t.wiki)}」 첫머리를 줄여 옮김 · ${A('https://creativecommons.org/licenses/by-sa/4.0/deed.ko','CC BY-SA 4.0')}</span>`;
 function moreBox(t){if(!t.wiki&&!t.mdn)return '';const x=t.wiki&&cache()[t.wiki];return `<section class="dy-box" id="dyMore" data-id="${t.id}"><h4>조금 더 자세히</h4><div id="dyWiki" aria-live="polite">${x?wtext(x):t.wiki?'<p class="w">설명을 불러오는 중입니다…</p>':''}</div><div class="dy-src">${t.wiki?A(wurl(t.wiki),'위키백과에서 더 보기'):''}${t.mdn?A('https://developer.mozilla.org/ko/docs/Glossary/'+t.mdn,'MDN에서 더 보기'):''}<span id="dyCr">${x?credit(t):''}</span></div></section>`}
 function after(){drawn=ds();const b=document.getElementById('dyMore'),t=b&&by.get(b.dataset.id);if(!t?.wiki||cache()[t.wiki])return;
  const put=(h,c)=>{const n=document.getElementById('dyMore');if(n?.dataset.id!==t.id)return;document.getElementById('dyWiki').innerHTML=h;document.getElementById('dyCr').innerHTML=c};
  wiki(t.wiki).then(x=>put(wtext(x),credit(t)),()=>put('<p class="w">지금은 설명을 불러오지 못했습니다. 아래에서 직접 열어 볼 수 있습니다.</p>',''))}
 /* ── 화면 ── */
 const row=(t,sub,when)=>`<button type="button" class="cd-r" data-dy="open" data-v="${t.id}"><span class="i" aria-hidden="true">🎓</span><span class="c"><b>${esc(t.title)}</b><small>${esc(sub)}</small></span>${tag(items[t.id].g)}<u>${when}</u></button>`;
 const dueRows=()=>due().slice(0,4).map(t=>row(t,`${ago(day(t))}에 본 지식`,'다시 보기'));
 function article(t){const c=items[t.id],today=!ui.id;
  return `<article class="panel cd-p" id="dyArt" tabindex="-1">${today?'':'<button type="button" class="dy-back" data-dy="back">← 오늘의 지식</button>'}<div class="dy-top"><span class="dy-l">${today?md(ds())+' · ':''}${t.i+1}번째 · ${esc(t.g)}</span>${c?tag(c.g):'<em class="cd-t g">1분</em>'}</div><h3 class="dy-t">${esc(t.title)}</h3><p class="dy-one">${esc(t.one)}</p>
   <section class="dy-box y"><h4>비유</h4><p>${esc(t.meta)}</p></section><section class="dy-box"><h4>내 사이트에서는</h4><p>${esc(t.site)}</p>${t.code?`<pre class="dy-code" tabindex="0" aria-label="짧은 코드 예시">${esc(t.code)}</pre>`:''}</section>${moreBox(t)}
   <div class="dy-a" role="group" aria-label="얼마나 이해했나요">${Object.entries(G).map(([k,g])=>`<button type="button" class="${g[1]}" data-dy="ans" data-v="${k}" data-i="${t.id}"><b>${g[0]}</b>${g[2]}</button>`).join('')}</div></article>`}
 function past(){const L=last().slice(0,5);return L.length?`<h4 class="memo-h">지난 지식</h4><div class="cd-l">${L.map(t=>row(t,t.one,ago(day(t)))).join('')}</div>`:''}
 function done(){const f=fresh(),t=last().find(x=>day(x)===ds()),c=t&&card(t);
  return `<div><div class="panel cd-p dy-done" id="dyArt" tabindex="-1"><div class="e" aria-hidden="true">🌱</div><b>${f?'오늘의 지식을 마쳤습니다':`주제 ${N}개를 모두 보았습니다`}</b><p>${t?`「${esc(t.title)}」: ${G[items[t.id].g][0]}${c&&items[t.id].g==='ok'?' · 개념 카드에 있습니다':''}.<br>`:''}${f?`다음은 「${esc(f.title)}」 차례입니다.`:'헷갈린 것은 다시 볼 날에 계속 나옵니다.'}</p><div class="dy-btn">${c?`<button type="button" class="btn" data-cd="open" data-v="${esc(c.id)}">개념 카드 보기</button>`:''}${f?'<button type="button" class="btn primary" data-dy="more">하나 더 보기</button>':''}</div></div>${past()}</div>`}
 function side(){const D=due(),s=streak(),o=open(),U=ALL.filter(t=>!items[t.id]&&t!==o).slice(0,3),W=['내일','모레','3일 뒤'];
  return `<aside class="dy-side"><div class="panel cd-p"><h4>진행</h4><div class="wbar" role="progressbar" aria-label="본 주제" aria-valuemin="0" aria-valuemax="${N}" aria-valuenow="${seen()}"><i style="width:${seen()/N*100}%"></i></div><p>${N}개 가운데 ${seen()}개${s?` · 연속 ${s}일`:''}</p></div>
   ${D.length?`<div class="panel cd-p"><h4>오늘 다시 볼 것 ${D.length}</h4>${D.slice(0,5).map(t=>`<button type="button" class="dy-i" data-dy="open" data-v="${t.id}"><span>${esc(t.title)}<small>${ago(day(t))}에 봄</small></span>${tag(items[t.id].g)}</button>`).join('')}</div>`:''}
   ${U.length?`<div class="panel cd-p"><h4>다음 주제</h4>${U.map((t,i)=>`<div class="dy-i"><span>${esc(t.title)}</span><small>${W[i]}</small></div>`).join('')}<p>매일 들어오셨을 때의 날짜입니다. 쉬는 날이 있으면 그만큼 뒤로 밀립니다.</p></div>`:''}</aside>`}
 function map(){const L=Object.values(items),n=g=>L.filter(c=>c.g===g).length,f=open();
  return `<div class="dy-k"><span><i class="y"></i>이해함 ${n('ok')}</span><span><i class="s"></i>헷갈림 ${n('mid')}</span><span><i class="n"></i>모르겠음 ${n('no')}</span>${f?'<span><i class="t"></i>오늘</span>':''}<span><i></i>아직 안 봄 ${N-seen()-(f?1:0)}</span></div>${window.archiveDayTopics.map(([g],gi)=>{const T=ALL.filter(t=>t.gi===gi),d=T.filter(t=>items[t.id]).length;return `<section class="panel cd-p dy-g"><div class="dy-gh"><h4>${gi+1}. ${g}</h4><span>${d} / ${T.length}</span>${d===T.length?'<em class="cd-t y">끝냄</em>':''}</div><div class="dy-c">${T.map(t=>{const c=items[t.id],k=c?G[c.g][1]:t===f?'t':'';return `<button type="button" class="${k}" data-dy="open" data-v="${t.id}" aria-label="${esc(t.title)}, ${c?G[c.g][0]:t===f?'오늘':'아직 안 봄'}">${esc(t.title)}</button>`}).join('')}</div></section>`}).join('')}`}
 function html(){const t=by.get(ui.id)||open();return `<div class="plan-chips pt-chips">${[['today','오늘의 지식'],['map','주제 순서 '+N]].map(([v,x])=>`<button type="button" data-dy="v" data-v="${v}" class="${ui.v===v?'on':''}" aria-pressed="${ui.v===v}">${x}</button>`).join('')}</div>${ui.v==='map'?map():`<div class="dy-two">${t?article(t):done()}${side()}</div>`}`}
 function homeCard(){const t=open(),f=fresh();return `<section class="panel dy-h"><div>${t?`<span class="dy-l">오늘의 지식 · ${t.i+1}번째 · ${esc(t.g)}</span><h4>${esc(t.title)}</h4><p>${esc(t.one)}</p>`:`<span class="dy-l">오늘의 지식</span><h4>${f?'오늘은 마쳤습니다':'모두 보았습니다'}</h4><p>${f?`다음은 「${esc(f.title)}」 차례입니다.`:`주제 ${N}개를 끝까지 보셨습니다.`}</p>`}</div><button type="button" class="btn${t?' primary':''}" data-dy="go">${t?'1분 읽기':'학습 보기'}</button></section>`}
 /* ── 개념 카드로 저장 ── */
 function saveSheet(t){const c=C(),el=c.modal('개념 카드로 저장');let st='ok',busy=false;const F=[['title','제목',t.title],['one','한 줄 뜻',t.one],['meta','비유',t.meta],['own','내 말로 적어 보기 (선택)','','이해한 대로 한 문장만 적어 보세요']];
  const chips=()=>[['new','처음 봄'],['mid','헷갈림'],['ok','이해함']].map(([v,x])=>`<button type="button" data-cm="st" data-v="${v}" class="${st===v?'on':''}" aria-pressed="${st===v}">${x}</button>`).join('');
  el.innerHTML=`<div class="cd-mp">${c.top('📘 개념 카드로 저장')}<div class="plan-chips">${chips()}</div>${F.map(([k,l,v,p])=>`<div class="cd-f dy-f"><label for="dyF-${k}">${l}</label>${k==='title'?`<input id="dyF-${k}" maxlength="120" value="${esc(v)}">`:`<textarea id="dyF-${k}" rows="2" maxlength="5000" placeholder="${p||''}">${esc(v)}</textarea>`}</div>`).join('')}<div class="cd-f dy-f" id="dyKw"></div><div class="cd-act"><button type="button" class="btn" data-cm="close">건너뛰기</button><button type="button" class="btn primary" data-cm="save">저장</button></div></div>`;
  const val=k=>el.querySelector('#dyF-'+k).value.trim();let kw=tags(t.id);const box=c.tagBox(el.querySelector('#dyKw'),()=>kw,v=>{kw=v});c.grow(el);el.focus();el._can=()=>!busy&&(!val('own')||confirm('적은 내용이 저장되지 않습니다. 닫을까요?'));
  el.addEventListener('input',e=>{if(e.target.tagName==='TEXTAREA')c.grow(el)});
  el.addEventListener('click',async e=>{const b=e.target.closest('[data-cm]');if(!b||busy)return;
   if(b.dataset.cm==='st'){st=b.dataset.v;el.querySelector('.plan-chips').innerHTML=chips();el.querySelector(`[data-cm="st"][data-v="${st}"]`).focus();return}
   if(b.dataset.cm!=='save')return;if(!val('title')){c.toast('제목을 적어 주세요.');el.querySelector('#dyF-title').focus();return}busy=true;b.disabled=true;
   try{const f={one:val('one'),meta:val('meta'),ex:t.site,own:val('own')};Object.keys(f).forEach(k=>{if(!f[k])delete f[k]});await c.put({id:c.uid(),type:'cnote',kind:'con',tpl:'con-card',title:val('title'),f,links:[],tags:(box.flush(),kw),st,day:t.id});if(st!=='ok')await answer(t.id,st==='mid'?'mid':'no');await c.load();busy=false;el.querySelector('#dyF-own').value='';el._close(true);c.paint();c.toast('개념 카드로 저장했습니다.')}
   catch(err){busy=false;b.disabled=false;c.toast('저장하지 못했습니다. 다시 눌러 주세요. '+(err?.message||''))}})}
 /* 분류 키워드: 주제에 정해 둔 것. 직접 쓰는 개념 카드는 제목이 주제와 같으면 그 키워드, 아니면 글에 나온 말로 고름(4개까지) */
 const TAGS=window.archiveDayTags||{},bare=s=>String(s||'').replace(/\(.*?\)/g,'').replace(/\s+/g,'').toLowerCase(),CUE=[['오류',/오류|버그|에러|디버깅/],['보안',/보안|비밀번호|암호|개인정보|로그인/],['API',/\bapi/i],['AI',/\bAI\b|인공지능|프롬프트|챗봇/],['Git',/\bgit|커밋|브랜치|깃허브/i],['배포',/배포|업데이트|호스팅/],['HTML',/\bhtml/i],['CSS',/\bcss/i],['JavaScript',/javascript|자바스크립트/i],['문법',/변수|함수|배열|객체|조건문|반복문/],['데이터',/데이터|\bjson/i],['저장',/저장|백업|동기화|드라이브/],['서버',/서버/],['주소',/주소|\burl|도메인/i],['디자인',/디자인|색상|글꼴|폰트/],['화면',/화면|버튼|메뉴|입력칸/],['웹',/웹|사이트|브라우저|인터넷/]];
 const tags=id=>[...(TAGS[id]||[])],guess=(title,text)=>{const k=bare(title),t=k&&ALL.find(x=>bare(x.title)===k);if(t)return tags(t.id);const hit=x=>CUE.filter(c=>c[1].test(x||'')).map(c=>c[0]);return [...new Set([...hit(title),...hit(text)])].slice(0,4)};
 /* ── 누르기 ── */
 const show=()=>{C().paint();const a=document.getElementById('dyArt'),r=a?.getBoundingClientRect();a?.focus({preventScroll:true});if(r&&(r.top<70||r.top>innerHeight*.6))scrollTo({top:r.top+scrollY-90})};
 let lock=false;
 document.addEventListener('click',async e=>{const b=e.target.closest?.('#cdBox [data-dy]');if(!b||lock)return;const k=b.dataset.dy,v=b.dataset.v;
  if(k==='v'){ui.v=v;ui.id='';C().paint();document.querySelector(`#cdBox [data-dy="v"][data-v="${v}"]`)?.focus({preventScroll:true});return}
  if(k==='open'||k==='go'||k==='back'){C().ui.tab='stu';ui.v='today';ui.id=k==='open'&&v!==open()?.id?v:'';show();return}
  if(k==='more'){ui.more=ds();ui.id='';show();return}
  if(k==='ans'){lock=true;try{const t=by.get(b.dataset.i);await answer(t.id,v);ui.id='';ui.more='';const c=card(t);if(c?.day===t.id){const st=v==='ok'?'ok':'mid';if(c.st!==st)try{await C().patch(c.id,{st})}catch{}}show();if(v==='ok'&&!c)saveSheet(t);else if(v!=='ok')C().toast(`${v==='no'?'내일':'3일 뒤'} 다시 보여 드립니다.`)}finally{lock=false}}});
 window.archiveDay={load,html,after,homeCard,dueRows,summary,tags,guess,reset:()=>{ui.v='today';ui.id='';ui.more=''}};
})();
