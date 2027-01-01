/* kanji-20270101: Learn › Language › 일본어 › 한자
   - 히라가나를 적으면 발음이 같은 한자를 모두 찾아 글자마다 블록으로 보여 줌
   - 찾기 · 음독 · 훈독 · 영어 뜻 · 획수 · 학년 · JLPT: kanjiapi.dev(KANJIDIC2, EDRDG). 음독은 가타카나, 훈독은 'あか.い'처럼 점을 넣어 저장되어 있어 여러 모양으로 물어봄
   - 한국어 훈음과 자주 쓰는 순서: kanjiko.js(이 탭에서 찾을 때만 불러옴)
   - 글자별 내용은 화면에 가까워질 때 받음(한 발음에 500자가 넘기도 함). 기록으로 저장하는 것은 없음 */
(()=>{
 if(window.SCRAP_GUEST_MODE||window.archiveLearnKanji)return;
 const API='https://kanjiapi.dev/v1/',V='kanji-20270101';
 const esc=s=>String(s??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
 const ui={q:'',asked:'',f:'all',msg:''},found=new Map(),info=new Map();let seq=0,io=null;
 const hira=s=>s.replace(/[ァ-ヶ]/g,c=>String.fromCharCode(c.charCodeAt(0)-96)),kata=s=>s.replace(/[ぁ-ゖ]/g,c=>String.fromCharCode(c.charCodeAt(0)+96));
 const clean=s=>hira(String(s).normalize('NFKC').replace(/\s+/g,''));
 const KIND=[['on','음독'],['kun','훈독'],['name','이름']];
 /* ── 훈음 표 ── */
 let koP=null,KO=new Map(),JOYO=0;
 const loadKo=()=>KO.size?Promise.resolve():koP||(koP=new Promise(ok=>{const s=document.createElement('script');s.src='./kanjiko.js?v='+V;const end=()=>{clearTimeout(t);const d=window.archiveKanjiKo;if(d){d.list.split('|').forEach((x,i)=>{const c=String.fromCodePoint(x.codePointAt(0));KO.set(c,{i,t:x.slice(c.length)})});JOYO=d.joyo;delete window.archiveKanjiKo}else s.remove();koP=null;ok()};const t=setTimeout(end,15000);s.onload=s.onerror=end;document.head.append(s)}));
 const rank=c=>KO.get(c)?.i??99999,isJoyo=c=>rank(c)<JOYO;
 /* ── 찾기 ── */
 async function get(path,ms=15000){const ac=new AbortController(),t=setTimeout(()=>ac.abort(),ms);
  try{const r=await fetch(API+path.split('/').map(encodeURIComponent).join('/'),{signal:ac.signal});if(r.status===404)return null;if(!r.ok)throw Error('http '+r.status);return await r.json()}finally{clearTimeout(t)}}
 /* 없는 발음은 404. 브라우저가 404를 연결 오류로 알려 줄 수도 있어, 오류가 나면 반드시 있는 발음(ひ)으로 연결을 확인함 */
 async function search(q){const forms=[kata(q),q,'-'+q,q+'-',...Array.from({length:[...q].length-1},(_,i)=>q.slice(0,i+1)+'.'+q.slice(i+1))],hit=new Map();let bad=0;
  const put=(c,k)=>{if(!hit.has(c))hit.set(c,new Set());hit.get(c).add(k)};
  const ask=async(f,again)=>{try{const r=await get('reading/'+f);if(r){const on=f===forms[0]&&f!==q;(r.main_kanji||[]).forEach(c=>put(c,on?'on':'kun'));if(!on)(r.name_kanji||[]).forEach(c=>put(c,'name'))}}catch{if(!again)return ask(f,true);bad++}};
  await Promise.all([loadKo(),...forms.map(f=>ask(f))]);
  if(bad)try{if(!await get('reading/ひ'))throw 0}catch{throw Error('한자 사전에 연결하지 못했습니다. 인터넷 연결을 확인하고 다시 시도해 주세요.')}
  return [...hit].map(([c,k])=>({c,k})).sort((a,b)=>rank(a.c)-rank(b.c)||a.c.codePointAt(0)-b.c.codePointAt(0))}
 function go(raw){ui.q=raw;const q=clean(raw);ui.f='all';ui.msg='';const mine=++seq;
  if(!q){ui.asked='';return paint()}
  if(q.length>12||!/^[ぁ-ゖー]+$/.test(q)){ui.asked='';ui.msg=/\p{Script=Han}/u.test(q)?'한자가 아니라 발음을 히라가나로 적어 주세요. 예: 橋 → はし':q.length>12?'발음은 12자까지 적을 수 있습니다.':'히라가나로 적어 주세요. 예: はし';return paint()}
  ui.asked=q;if(found.get(q)?.l)return paint();found.set(q,{load:true});paint();
  search(q).then(l=>found.set(q,{l}),e=>found.set(q,{err:e.message})).then(()=>{if(mine===seq)paint()})}
 /* ── 글자별 내용 ── */
 const wait=[];let run=0;
 function want(c){if(info.has(c)&&info.get(c)!=='err')return;info.set(c,'load');wait.push(c);pump()}
 function pump(){while(run<6&&wait.length){const c=wait.shift();run++;get('kanji/'+c).then(r=>info.set(c,r||'none'),()=>info.set(c,'err')).then(()=>{run--;const a=document.querySelector(`#lkOut [data-k="${c}"]`);if(a){const d=a.querySelector('.lk-d');d.innerHTML=detail(c)}pump()})}}
 const GR=g=>g>=1&&g<=6?`초등 ${g}학년`:g===8?'중학교':g===9||g===10?'인명용':'';
 const read=(r,on)=>{const plain=r.replace(/[.-]/g,''),hit=hira(plain)===ui.asked,[a,b]=r.replace(/-/g,'〜').split('.');return `<span${hit?' class="hit"':''}>${esc(a)}${b?`<i>${esc(b)}</i>`:''}</span>`};
 function detail(c){const d=info.get(c);if(d==='err')return '<button type="button" class="lc-re" data-lk="re">다시 시도</button>';if(d==='none')return '<p class="x">사전 내용 없음</p>';if(!d||d==='load')return '<p class="x">불러오는 중…</p>';
  const row=(t,h,l='ja')=>h?`<div><dt>${t}</dt><dd lang="${l}">${h}</dd></div>`:'',meta=[d.stroke_count?d.stroke_count+'획':'',GR(d.grade),d.jlpt?'JLPT N'+d.jlpt:''].filter(Boolean).join(' · '),nm=(d.name_readings||[]).filter(x=>hira(x)===ui.asked);
  return `<dl>${row('음독',(d.on_readings||[]).map(x=>read(x)).join(' '))}${row('훈독',(d.kun_readings||[]).map(x=>read(x)).join(' '))}${row('이름',nm.map(x=>read(x)).join(' '))}${row('영어',esc((d.meanings||[]).slice(0,5).join(', ')),'en')}</dl>${meta?`<p class="m">${meta}</p>`:''}`}
 const block=x=>{const t=KO.get(x.c)?.t||'';return `<article class="lk-c" data-k="${esc(x.c)}"><div class="lk-t"><strong lang="ja">${esc(x.c)}</strong><span>${KIND.filter(k=>x.k.has(k[0])).map(k=>`<em class="${k[0]}">${k[1]}</em>`).join('')}</span></div><b class="lk-ko">${t?esc(t.startsWith('음 ')?'한국 음: '+t.slice(2):t):'<span class="x">한국어 훈음 없음</span>'}</b><div class="lk-d">${detail(x.c)}</div></article>`};
 /* ── 화면 ── */
 const SPK='<svg width="19" height="19" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M4 9.5v5h3.5L12 18.5v-13L7.5 9.5z"/><path d="M15.5 9a4.2 4.2 0 0 1 0 6M18 6.5a8 8 0 0 1 0 11"/></svg>';
 const EX=['はし','こう','あかい'];
 function outHtml(){const q=ui.asked,r=found.get(q);
  if(!q)return `<div class="panel area-empty"><b>${ui.msg?esc(ui.msg):'발음을 히라가나로 적고 찾기를 눌러 주세요'}</b><p>발음이 같은 한자를 모두 찾아 글자마다 훈음 · 음독 · 훈독 · 뜻을 보여 줍니다.</p><div class="plan-chips lk-ex">${EX.map(x=>`<button type="button" data-lk="ex" data-v="${x}" lang="ja">${x}</button>`).join('')}</div></div>`;
  if(!r||r.load)return `<div class="panel area-empty"><b>「${esc(q)}」 한자를 찾는 중…</b></div>`;
  if(r.err)return `<div class="panel area-empty"><b>가져오지 못했습니다</b><p>${esc(r.err)}</p><button type="button" class="btn primary" data-lk="again">다시 시도</button></div>`;
  if(!r.l.length)return `<div class="panel area-empty"><b>「${esc(q)}」로 읽는 한자가 없습니다</b><p>한 글자의 발음으로 찾습니다. 두 글자 이상인 낱말은 나누어 적어 주세요. 예: がっこう → がく · こう</p></div>`;
  const n=k=>r.l.filter(x=>x.k.has(k)).length,F=[['all','전체',r.l.length],...KIND.map(([k,t])=>[k,t,n(k)])].filter(x=>x[2]),L=ui.f==='all'?r.l:r.l.filter(x=>x.k.has(ui.f)),only=x=>x.k.size===1&&x.k.has('name'),A=L.filter(x=>isJoyo(x.c)&&!only(x)),B=L.filter(x=>!isJoyo(x.c)&&!only(x)),N=L.filter(only);
  const sec=(t,l)=>l.length?`<h4 class="memo-h">${t} <span>${l.length}</span></h4><div class="lk-g">${l.map(block).join('')}</div>`:'';
  return `<div class="lk-h"><b lang="ja">「${esc(q)}」</b><button type="button" class="ln-say" data-lk="say" aria-label="${esc(q)} 발음 듣기">${SPK}</button>${F.length>2?`<div class="plan-chips">${F.map(([k,t,c])=>`<button type="button" data-lk="f" data-v="${k}" class="${ui.f===k?'on':''}" aria-pressed="${ui.f===k}">${t} ${c}</button>`).join('')}</div>`:`<span>한자 ${r.l.length}개</span>`}</div>${sec('자주 쓰는 한자 (일본 상용한자)',A)}${sec(KO.size?'그 밖의 한자':'한자',B)}${sec('이름에서만 이렇게 읽는 한자',N)}
   <p class="pt-tip">${KO.size?'':'한국어 훈음 자료를 불러오지 못했습니다. 새로고침하면 다시 시도합니다.<br>'}출처: <a href="https://kanjiapi.dev" target="_blank" rel="noopener noreferrer">kanjiapi.dev</a> · <a href="https://www.edrdg.org/edrdg/licence.html" target="_blank" rel="noopener noreferrer">KANJIDIC(EDRDG, CC BY-SA)</a> · 훈음 libhangul</p>`}
 function paint(){const o=document.getElementById('lkOut');if(!o)return;io?.disconnect();o.innerHTML=outHtml();
  const C=o.querySelectorAll('.lk-c');if(C.length){if('IntersectionObserver' in window){io=new IntersectionObserver(E=>E.forEach(e=>{if(e.isIntersecting){io.unobserve(e.target);want(e.target.dataset.k)}}),{rootMargin:'500px 0px'});C.forEach(c=>io.observe(c))}else C.forEach(c=>want(c.dataset.k))}
  queueMicrotask(()=>window.scrapFontApply?.())}
 const html=()=>`<form class="dc-q lk-q" id="lkForm" role="search"><input id="lkQ" type="search" lang="ja" enterkeyhint="search" autocomplete="off" autocapitalize="off" autocorrect="off" spellcheck="false" maxlength="20" placeholder="히라가나 (예: はし)" aria-label="찾을 발음 (히라가나)" value="${esc(ui.q)}"><button type="submit" class="btn primary">찾기</button></form><div id="lkOut" aria-live="polite"></div>`;
 function mount(){const i=document.getElementById('lkQ');if(!i)return;
  i.addEventListener('input',()=>{ui.q=i.value});
  /* 일본어 입력기에서 글자를 확정하는 엔터는 찾기로 보지 않음 */
  i.addEventListener('keydown',e=>{if(e.key==='Enter'&&(e.isComposing||e.keyCode===229))e.preventDefault()});
  document.getElementById('lkForm').addEventListener('submit',e=>{e.preventDefault();i.blur();go(i.value)});paint()}
 document.addEventListener('click',e=>{const b=e.target.closest?.('#lkOut [data-lk]');if(!b)return;const k=b.dataset.lk,v=b.dataset.v;
  if(k==='ex'){document.getElementById('lkQ').value=v;return go(v)}if(k==='again')return go(ui.asked);if(k==='say')return window.archiveLearn.say({lang:'ja',term:ui.asked,reading:ui.asked});
  if(k==='f'){ui.f=v;paint();document.querySelector(`#lkOut [data-lk="f"][data-v="${v}"]`)?.focus({preventScroll:true});return}
  if(k==='re'){const a=b.closest('.lk-c');want(a.dataset.k);a.querySelector('.lk-d').innerHTML=detail(a.dataset.k)}});
 window.archiveLearnKanji={html,mount};
})();
