/* learn-20270101: 대분류 Learn — Language(중국어 · 일본어 · 영어) · Coding · Writing
   - 단어는 Story › Words에 저장한 외국어 단어를 그대로 씀(따로 복사하지 않음, 단어 기록은 바꾸지 않음)
   - 복습 상태는 기록 종류 'setting', id 'learn-srs-기기' {cards:{단어id:{l,d,t,n,m}}, days:{날짜:{언어:[본 수, 맞힘, 새 단어]}}}
     기기마다 자기 기록에만 쓰고 읽을 때 합침 → 아이패드와 휴대폰에서 각각 복습해도 동기화 충돌이 없음
       l 단계(1~6) · d 다음 복습일 · t 마지막으로 답한 시각(가장 최근 것을 씀) · n 본 횟수 · m 모름 횟수
   - 저장이 안 되는 상태(로그아웃 등)에서는 이 기기에 임시로 두었다가 다음에 저장
   - 비밀번호 없이 열림. 단어장을 여는 단추만 비밀번호를 물음 */
(()=>{
 if(window.SCRAP_GUEST_MODE||window.archiveLearn)return;
 const R=()=>window.archiveRecords,H=()=>window.archiveStory?.tools;
 const esc=s=>String(s??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
 const ds=(d=new Date())=>`${d.getFullYear()}-${String(d.getMonth()+1).padStart(2,'0')}-${String(d.getDate()).padStart(2,'0')}`;
 const parse=s=>{const [y,m,d]=s.split('-').map(Number);return new Date(y,m-1,d)},plus=(s,n)=>{const d=parse(s);d.setDate(d.getDate()+n);return ds(d)};
 const LANGS=[['zh','CN','중국어','zh-CN'],['ja','JP','일본어','ja-JP'],['en','EN','영어','en-US']],HL={zh:'zh-Hans',ja:'ja',en:'en'},name=k=>LANGS.find(l=>l[0]===k)?.[2]||'';
 const STEP=[0,1,3,7,14,30,60],DONE=4,NEW=10;
 const svg=(p,s=34)=>`<svg width="${s}" height="${s}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">${p}</svg>`;
 const SPK=svg('<path d="M4 9.5v5h3.5L12 18.5v-13L7.5 9.5z"/><path d="M15.5 9a4.2 4.2 0 0 1 0 6M18 6.5a8 8 0 0 1 0 11"/>',21);
 function toast(t){let el=document.getElementById('planToast');if(!el){el=document.createElement('div');el.id='planToast';el.className='plan-toast';el.setAttribute('aria-live','polite');document.body.append(el)}
  el.textContent=t;el.classList.add('show');clearTimeout(el._t);el._t=setTimeout(()=>el.classList.remove('show'),3200)}
 /* ── 저장 ── */
 const DEV='archive-learn-device',PEND='archive-learn-pending';
 const dev=(()=>{try{let v=localStorage.getItem(DEV);if(!/^[a-z0-9]{8}$/.test(v||'')){v=Array.from(crypto.getRandomValues(new Uint8Array(8)),b=>'abcdefghijklmnopqrstuvwxyz0123456789'[b%36]).join('');localStorage.setItem(DEV,v)}return v}catch{return 'shared00'}})();
 const SID='learn-srs-'+dev,pre='learn-srs-';
 let words=[],cards={},days={},mine={cards:{},days:{}},dirty=false,timer=0,chain=Promise.resolve();
 const newer=(a,b)=>!a||String(b.t)>=String(a.t)?b:a;
 function merge(recs){cards={};days={};recs.forEach(r=>{Object.entries(r.cards||{}).forEach(([k,c])=>{cards[k]=newer(cards[k],c)});
   Object.entries(r.days||{}).forEach(([d,o])=>{const t=days[d]||(days[d]={});Object.entries(o).forEach(([l,a])=>{const b=t[l]||(t[l]=[0,0,0]);a.forEach((v,i)=>{b[i]+=Number(v)||0})})})})}
 async function load(){if(H())await H().load();const all=await R().all();words=all.filter(r=>r.type==='word'&&LANGS.some(l=>l[0]===r.lang)&&r.term);
  const recs=all.filter(r=>r.type==='setting'&&String(r.id).startsWith(pre)),old=recs.find(r=>r.id===SID);
  if(!dirty){mine={cards:{...(old?.cards||{})},days:{...(old?.days||{})}};
   try{const p=JSON.parse(localStorage.getItem(PEND)||'null');if(p?.cards&&p.days){mine=p;dirty=true;flush()}}catch{}}
  merge([...recs.filter(r=>r.id!==SID),mine])}
 function flush(){clearTimeout(timer);if(!dirty)return chain;dirty=false;const snap=JSON.parse(JSON.stringify(mine));
  return chain=chain.then(()=>R().put({id:SID,type:'setting',key:'learn',title:'',...snap})).then(()=>{if(!dirty)try{localStorage.removeItem(PEND)}catch{}},e=>{dirty=true;toast('복습 결과를 아직 저장하지 못했습니다. 이 기기에 보관했다가 다음에 저장합니다. '+(e?.message||''))})}
 function touch(){dirty=true;try{localStorage.setItem(PEND,JSON.stringify(mine))}catch{}clearTimeout(timer);timer=setTimeout(flush,1200)}
 document.addEventListener('visibilitychange',()=>{if(document.visibilityState==='hidden')flush()});addEventListener('pagehide',()=>{flush()});
 /* ── 계산 ── */
 const ofLang=l=>words.filter(w=>!l||w.lang===l),newToday=l=>days[ds()]?.[l]?.[2]||0,inCat=(w,c)=>!c||(w.cats||[]).includes(c);
 /* 오늘 볼 것: 복습일이 된 단어 + 새 단어(언어마다 하루 10개, more로 더 추가) */
 const more={};
 function due(l,c=''){if(!l)return LANGS.flatMap(x=>due(x[0]));const t=ds(),L=ofLang(l).filter(w=>inCat(w,c));
  const rev=L.filter(w=>cards[w.id]&&cards[w.id].d<=t).sort((a,b)=>cards[a.id].d.localeCompare(cards[b.id].d)),fresh=L.filter(w=>!cards[w.id]).sort((a,b)=>String(a.createdAt).localeCompare(String(b.createdAt)));
  return [...rev,...fresh.slice(0,Math.max(0,NEW+(more[l]||0)-newToday(l)))]}
 const learned=w=>(cards[w.id]?.l||0)>=DONE;
 const sumDay=(d,l)=>{const o=days[d]||{};return (l?[o[l]]:Object.values(o)).filter(Boolean).reduce((a,b)=>a.map((v,i)=>v+b[i]),[0,0,0])};
 function streak(l){let d=ds(),n=0;if(!sumDay(d,l)[0])d=plus(d,-1);while(sumDay(d,l)[0]){n++;d=plus(d,-1)}return n}
 const catOf=w=>(w.cats||[]).map(c=>H()?.cat(c)?.name).find(Boolean)||'';
 function mean(w){const m=String(w.meaning||'').trim(),h=/^([가-힣][가-힣 ]{0,29}) — /.exec(m),L=(h?m.slice(h[0].length):m).split('\n').map(x=>x.trim()).filter(Boolean);return {h:h?h[1]:'',L}}
 const short=w=>{const m=mean(w),t=m.h||String(m.L[0]||'뜻 미입력').replace(/^\d+\.\s*/,'');return t.length>46?t.slice(0,46)+'…':t};
 const ago=d=>{const n=Math.round((parse(ds())-parse(d))/864e5);return n===0?'오늘':n===1?'어제':`${parse(d).getMonth()+1}. ${parse(d).getDate()}.`};
 /* ── 발음 (기기에 들어 있는 음성) ── */
 const TTS=window.speechSynthesis;try{TTS?.getVoices()}catch{}
 const tag=s=>String(s).replace('_','-').toLowerCase();
 function say(w,quiet){if(!TTS||!window.SpeechSynthesisUtterance){if(!quiet)toast('이 브라우저는 발음 듣기를 지원하지 않습니다.');return}
  const code=LANGS.find(l=>l[0]===w.lang)[3],vs=TTS.getVoices()||[],v=vs.find(x=>tag(x.lang)===tag(code))||vs.find(x=>tag(x.lang).startsWith(w.lang));
  if(vs.length&&!v){if(!quiet)toast(`이 기기에 ${name(w.lang)} 음성이 없습니다. 기기 설정에서 음성을 추가해 주세요.`);return}
  const txt=w.lang==='ja'&&w.reading?String(w.reading).split(/[・·,、/]/)[0]:String(w.term).replace(/[…·~〜]+/g,' ');
  TTS.cancel();const u=new SpeechSynthesisUtterance(txt);u.lang=code;if(v)u.voice=v;u.rate=.85;u.onerror=e=>{if(!quiet&&!/interrupted|canceled/.test(e.error||''))toast('발음을 재생하지 못했습니다. 잠시 후 다시 눌러 주세요.')};TTS.speak(u)}
 const sayBtn=w=>`<button type="button" class="ln-say" data-ln="say" data-v="${esc(w.id)}" aria-label="${esc(w.term)} 발음 듣기">${SPK}</button>`;
 /* ── 화면 ── */
 const ui={tab:{},cat:{},n:'all',month:'',mode:(()=>{try{return localStorage.getItem('archive-learn-mode')||'word'}catch{return 'word'}})()};
 const MODE=[['word','단어 → 뜻'],['mean','뜻 → 단어'],['sound','소리 → 뜻']];if(!MODE.some(m=>m[0]===ui.mode))ui.mode='word';
 const chips=(k,L,on)=>`<div class="plan-chips">${L.map(([v,t])=>`<button type="button" data-ln="${k}" data-v="${esc(v)}" class="${v===on?'on':''}" aria-pressed="${v===on}">${esc(t)}</button>`).join('')}</div>`;
 const bar=(a,b)=>`<div class="wbar"><i style="width:${b?Math.round(a/b*100):0}%"></i></div>`;
 const wrow=(w,r)=>`<div class="ln-w">${sayBtn(w)}<span><b lang="${HL[w.lang]}">${esc(w.term)}</b>${w.reading?`<em lang="${HL[w.lang]}">${esc(w.reading)}</em>`:''}<small>${esc(short(w))}</small></span><u>${r}</u></div>`;
 async function viewLanguage(v){await load();const D=LANGS.map(l=>[l,due(l[0]).length]),n=D.reduce((a,x)=>a+x[1],0),t=ds(),mon=plus(t,-((parse(t).getDay()+6)%7)),any=words.length,today=sumDay(t),s=streak();
  const rec=Object.keys(days).sort().reverse().slice(0,10).flatMap(d=>LANGS.map(l=>[d,l,sumDay(d,l[0])]).filter(x=>x[2][0])).slice(0,5);
  v.insertAdjacentHTML('beforeend',!any?`<div class="panel area-empty"><b>아직 복습할 단어가 없습니다</b><p>사전에서 중국어 · 일본어 · 영어 단어를 저장하면 여기에 자동으로 모입니다.</p><button type="button" class="btn primary" data-area="dictionary">사전에서 찾기</button></div>`:
  `<div class="panel ln-today"><div><span class="ln-l">오늘의 학습${s?` · 연속 ${s}일`:''}</span><b>${n?`복습할 단어 ${n}개`:today[0]?'오늘 복습을 마쳤습니다':'오늘 복습할 단어가 없습니다'}</b><p>${n?D.filter(x=>x[1]).map(x=>`${x[0][2]} ${x[1]}`).join(' · ')+` · 약 ${Math.max(1,Math.round(n/3))}분`:today[0]?`${today[0]}개를 보고 ${today[1]}개를 맞혔습니다.`:'다음 복습일이 되면 자동으로 나옵니다.'}</p></div>
   <div class="ln-wk" role="img" aria-label="이번 주 학습한 날 ${[0,1,2,3,4,5,6].filter(i=>sumDay(plus(mon,i))[0]).length}일">${[...'월화수목금토일'].map((d,i)=>{const k=plus(mon,i),on=sumDay(k)[0];return `<span class="${on?'on':''} ${k===t?'now':''}"><i>${on?'✓':''}</i>${d}</span>`}).join('')}</div>${n?'<button type="button" class="btn primary" data-ln="start" data-v="">복습 시작</button>':''}</div>
   <h4 class="memo-h">언어 <span>${LANGS.length}</span></h4><div class="ln-langs">${D.map(([l,c])=>{const L=ofLang(l[0]),k=L.filter(learned).length;return `<button type="button" class="panel ln-lang" data-ln="lang" data-v="${l[0]}"><span class="ln-lt"><em>${l[1]}</em><strong>${l[2]}</strong>${c?`<u>복습 ${c}</u>`:''}</span>${bar(k,L.length)}<small>${L.length?`외운 단어 ${k} / ${L.length}`:'저장한 단어 없음'}</small></button>`}).join('')}</div>
   ${rec.length?`<h4 class="memo-h">최근 학습</h4><div class="panel pt-ev">${rec.map(([d,l,a])=>`<div class="pt-e"><i><b class="ln-c">${l[1]}</b></i><span><b>단어 복습</b>${l[2]} ${a[0]}개 · ${a[1]}개 맞힘</span><time>${ago(d)}</time></div>`).join('')}</div>`:''}`)}
 const soon=(t,p)=>async v=>{v.insertAdjacentHTML('beforeend',`<div class="panel area-empty"><b>${t}은 준비 중입니다</b><p>${p}</p></div>`)};
 function tabWord(l){const L=ofLang(l);if(!L.length)return `<div class="panel area-empty"><b>저장한 ${name(l)} 단어가 없습니다</b><p>사전에서 찾아 저장하면 여기서 바로 복습할 수 있습니다.</p><button type="button" class="btn primary" data-area="dictionary">사전에서 찾기</button></div>`;
  const all=due(l),cnt=new Map();all.forEach(w=>(w.cats||[]).forEach(c=>{if(H()?.cat(c))cnt.set(c,(cnt.get(c)||0)+1)}));if(ui.cat[l]&&!cnt.has(ui.cat[l]))ui.cat[l]='';
  const cs=[...cnt].sort((a,b)=>b[1]-a[1]).slice(0,8),c=ui.cat[l]||'',Q=c?all.filter(w=>inCat(w,c)):all,ns=[['all',`${Q.length}개 모두`],...[10,20].filter(x=>x<Q.length).map(x=>[String(x),x+'개'])],n=ns.some(x=>x[0]===ui.n)?ui.n:'all',go=n==='all'?Q.length:+n;
  const fresh=L.filter(w=>!cards[w.id]).length,k=L.filter(learned).length;
  return `<div class="pt-sum"><div class="panel"><b>${fresh}개</b><span>새 단어</span></div><div class="panel"><b>${L.length-fresh-k}개</b><span>익히는 중</span></div><div class="panel"><b>${k}개</b><span>외움</span></div></div>
   ${Q.length?`<div class="panel ln-set"><div class="plan-field"><label>보는 방법</label>${chips('mode',MODE,ui.mode)}</div>${cs.length?`<div class="plan-field"><label>분류</label>${chips('cat',[['','전체 '+all.length],...cs.map(([i,x])=>[i,H().cat(i).name+' '+x])],c)}</div>`:''}${ns.length>1?`<div class="plan-field"><label>개수</label>${chips('n',ns,n)}</div>`:''}<button type="button" class="btn primary" data-ln="start" data-v="${l}">${go}개 복습 시작</button></div>
   <h4 class="memo-h">오늘 복습할 단어 <span>${Q.length}</span></h4><div class="panel ln-wl">${Q.slice(0,30).map(w=>wrow(w,cards[w.id]?`${cards[w.id].n+1}번째`:'새 단어')).join('')}</div>${Q.length>30?`<p class="pt-tip">외 ${Q.length-30}개는 복습할 때 나옵니다.</p>`:''}`
   :`<div class="panel area-empty"><b>오늘 볼 단어를 모두 봤습니다</b><p>${fresh?`아직 보지 않은 새 단어가 ${fresh}개 있습니다. 새 단어는 하루 ${NEW}개씩 나옵니다.`:'복습일이 되면 다시 나옵니다.'}</p>${fresh?`<button type="button" class="btn primary" data-ln="more" data-v="${l}">새 단어 ${Math.min(NEW,fresh)}개 더 보기</button>`:''}</div>`}`}
 function tabLog(l){const ks=Object.keys(days).filter(d=>sumDay(d,l)[0]).sort();if(!ks.length)return '<div class="panel area-empty"><b>아직 학습 기록이 없습니다</b><p>단어를 복습하면 날짜와 결과가 자동으로 남습니다.</p></div>';
  const now=ds().slice(0,7),first=ks[0].slice(0,7);if(!ui.month||ui.month>now||ui.month<first)ui.month=now;const M=ui.month,y=+M.slice(0,4),m=+M.slice(5),inM=ks.filter(d=>d.startsWith(M)),tot=ks.reduce((a,d)=>{const s=sumDay(d,l);return [a[0]+s[0],a[1]+s[1]]},[0,0]);
  const miss=ofLang(l).filter(w=>(cards[w.id]?.m||0)>=2&&!learned(w)).sort((a,b)=>cards[b.id].m-cards[a.id].m).slice(0,8);
  return `<div class="pt-sum"><div class="panel"><b>${streak(l)}일</b><span>연속 학습</span></div><div class="panel"><b>${inM.length}일</b><span>${m}월 학습한 날</span></div><div class="panel"><b>${Math.round(tot[1]/tot[0]*100)}%</b><span>맞힌 비율</span></div></div>
   <div class="ln-2"><section class="panel ln-cal"><div class="pt-mon"><button type="button" data-ln="mon" data-v="-1" ${M<=first?'disabled':''} aria-label="이전 달">‹</button><b>${y}년 ${m}월</b><button type="button" data-ln="mon" data-v="1" ${M>=now?'disabled':''} aria-label="다음 달">›</button></div><div class="ln-cg">${[...'일월화수목금토'].map(d=>`<em>${d}</em>`).join('')}${'<span></span>'.repeat(new Date(y,m-1,1).getDay())}${Array.from({length:new Date(y,m,0).getDate()},(_,i)=>{const s=sumDay(`${M}-${String(i+1).padStart(2,'0')}`,l),n=s[0];return `<i class="l${n>=20?3:n>=10?2:n?1:0}" ${n?`role="img" aria-label="${i+1}일 ${n}개 복습, ${s[1]}개 맞힘" title="${n}개 복습 · ${s[1]}개 맞힘"`:''}>${i+1}</i>`}).join('')}</div><p>색이 진할수록 많이 복습한 날입니다.</p></section>
   <section class="panel ln-miss"><h4>자주 틀린 단어</h4>${miss.length?miss.map(w=>wrow(w,cards[w.id].m+'번')).join('')+`<button type="button" class="btn" data-ln="miss" data-v="${l}">이 단어만 연습</button>`:'<p class="pday-none">두 번 넘게 틀린 단어가 여기에 모입니다.</p>'}</section></div>`}
 const TABS=[['word','단어'],['gram','문법'],['sent','문장'],['log','기록'],['card','오늘 카드'],['kanji','한자','ja']];
 async function viewLang(v,l){if(!LANGS.some(x=>x[0]===l))l='zh';await load();const n=due(l).length,s=streak(l),t=ui.tab[l]||'word',c=LANGS.find(x=>x[0]===l);window.archiveCrumb?.([['learn','Learn'],['learn/language','Language'],['',c[2]]]);
  v.innerHTML=`<div class="wpage-h"><div><span class="wst big">${c[1]}</span><h2>${c[2]}</h2><h3>${n?`오늘 복습할 단어 ${n}개`:'오늘 복습할 단어 없음'}${s?` · 연속 ${s}일`:''}</h3></div><button type="button" class="btn" data-wcat-open="lang-${l}">단어장</button></div>
   <div class="pt-tabs" role="tablist" aria-label="${c[2]} 학습">${TABS.filter(x=>!x[2]||x[2]===l).map(([k,x])=>`<button type="button" role="tab" data-ln="tab" data-v="${k}" class="${t===k?'on':''}" aria-selected="${t===k}">${x}${k==='word'&&ofLang(l).length?` <i>${ofLang(l).length}</i>`:''}</button>`).join('')}</div>
   <div role="tabpanel" id="lnBody">${t==='word'?tabWord(l):t==='log'?tabLog(l):t==='card'?window.archiveLearnCards?.html(l)||'':t==='kanji'?window.archiveLearnKanji?.html()||'':`<div class="panel area-empty"><b>${t==='gram'?'문법 노트':'문장'}은 다음 업데이트에서 열립니다</b><p>${t==='gram'?'문장 구조와 예문을 적고 이해한 정도를 표시하는 곳입니다.':'문장을 병음 · 뜻과 함께 모으고, 뜻을 가려 연습하는 곳입니다.'}</p></div>`}</div>`;if(t==='card')window.archiveLearnCards?.mount(l);if(t==='kanji')window.archiveLearnKanji?.mount()}
 const cur=()=>window.archiveArea?.area==='lang'?window.archiveArea.item:'';
 const redraw=()=>window.archiveRefresh?.();
 /* ── 복습 ── */
 function start(list,o={}){if(!list.length||document.querySelector('.ln-rv'))return;const Q=list.map(w=>({w})),total=list.length,back=document.activeElement,mode=ui.mode;let i=0,open=false,first=new Map(),last=null,end=false;
  const el=document.createElement('div');el.className='ln-rv';el.tabIndex=-1;el.setAttribute('role','dialog');el.setAttribute('aria-modal','true');el.setAttribute('aria-label','단어 복습');document.body.append(el);document.body.classList.add('ln-open');
  const close=()=>{try{TTS?.cancel()}catch{}document.removeEventListener('keydown',key,true);el.remove();document.body.classList.remove('ln-open');flush().then(()=>{redraw();if(back?.isConnected)back.focus({preventScroll:true})})};
  const plan=(q,a)=>{const c=cards[q.w.id];if(a==='no')return {l:1,add:0};if(a==='so')return {l:q.again?1:Math.max(1,(c?.l||1)-1),add:1};const l=q.again?1:c?Math.min(6,c.l+1):2;return {l,add:STEP[l]}};
  const when=n=>n===0?'오늘 다시':n===1?'내일':`${n}일 뒤`;
  function meanHtml(w){const m=mean(w);return `<div class="ln-m">${m.h?`<b>${esc(m.h)}</b>`:''}${m.L.slice(0,4).map(x=>`<p>${esc(x)}</p>`).join('')||(m.h?'':'<p>뜻을 적지 않은 단어입니다.</p>')}</div>`}
  const big=w=>{const n=[...w.term].length,wide=w.lang==='en'?n/2:n;return `<strong lang="${HL[w.lang]}" class="${wide>9?'s3':wide>5?'s2':''}">${esc(w.term)}</strong>`};
  function draw(){if(end)return drawEnd();const q=Q[i],w=q.w,c=catOf(w),p=Math.round(first.size/total*100);
   const read=w.reading?`<em lang="${HL[w.lang]}">${esc(w.reading)}</em>`:'',hid=mode==='sound'&&!open;
   const front=mode==='mean'?meanHtml(w):mode==='sound'?`<button type="button" class="ln-say xl" data-rv="say" aria-label="발음 듣기">${SPK}</button><p class="h">듣고 뜻을 떠올려 보세요</p>`:big(w)+`<button type="button" class="ln-say" data-rv="say" aria-label="발음 듣기">${SPK}</button>`;
   el.innerHTML=`<div class="ln-rp"><div class="ln-rh"><button type="button" data-rv="close" aria-label="복습 그만하기">✕</button><div class="wbar" role="progressbar" aria-valuenow="${p}" aria-valuemin="0" aria-valuemax="100" aria-label="진행"><i style="width:${p}%"></i></div><span>${first.size} / ${total}</span>${last?'<button type="button" data-rv="undo" aria-label="방금 고른 것 취소">↩</button>':''}</div>
    <div class="ln-card ${open?'back':''}" ${open?'':'data-rv="flip"'}><span class="ln-cat">${esc([o.mix?name(w.lang):'',hid?'':c].filter(Boolean).join(' · ')||name(w.lang))}</span>${q.again?'<span class="ln-cat r">다시 보기</span>':''}${open?`${big(w)}${read}<button type="button" class="ln-say" data-rv="say" aria-label="발음 듣기">${SPK}</button><hr>${meanHtml(w)}${w.example?`<div class="ln-ex">${esc(w.example)}</div>`:''}`:front}</div>
    ${open?`<div class="ln-gr">${[['no','모름','n'],['so','헷갈림','s'],['ok','알겠음','y']].map(([k,t,c])=>`<button type="button" class="${c}" data-rv="${k}"><b>${t}</b><span>${o.practice?(k==='no'?'한 번 더':'다음'):when(plan(q,k).add)}</span></button>`).join('')}</div>`:'<button type="button" class="btn primary ln-show" data-rv="flip">'+(mode==='mean'?'단어 보기':'뜻 보기')+'</button>'}</div>`;
   el.focus({preventScroll:true})}
  function drawEnd(){const c=k=>[...first.values()].filter(x=>x===k).length,bad=list.filter(w=>first.get(w.id)==='no'),l=o.lang,fresh=l?ofLang(l).filter(w=>!cards[w.id]).length:0;
   el.innerHTML=`<div class="ln-rp"><div class="ln-card end"><p class="h">${o.practice?'연습':'복습'} 완료</p><strong class="s2">${total}개를 봤습니다</strong><div class="ln-res"><span class="y"><b>${c('ok')}</b>알겠음</span><span class="s"><b>${c('so')}</b>헷갈림</span><span class="n"><b>${c('no')}</b>모름</span></div>${bad.length?`<div class="ln-bad"><h4>모른 단어</h4>${bad.slice(0,20).map(w=>wrow(w,esc(catOf(w)||name(w.lang)))).join('')}</div>`:''}</div>
    ${bad.length?'<button type="button" class="btn ln-show" data-rv="bad">모른 단어만 연습</button>':''}${!o.practice&&l&&fresh&&!due(l).length?`<button type="button" class="btn ln-show" data-rv="more">새 단어 ${Math.min(NEW,fresh)}개 더 보기</button>`:''}<button type="button" class="btn primary ln-show" data-rv="close">닫기</button></div>`;el.focus({preventScroll:true})}
  const auto=()=>{if(mode==='sound'&&!end&&!open)say(Q[i].w,true)};
  function answer(a){const q=Q[i],id=q.w.id,t=ds(),l=q.w.lang,isFirst=!first.has(id),old=cards[id];
   last={i,len:Q.length,first:new Map(first),id,card:mine.cards[id],all:old,day:mine.days[t]?.[l]&&[...mine.days[t][l]],t,l};
   if(!o.practice){const p=plan(q,a);mine.cards[id]=cards[id]={l:p.l,d:plus(t,p.add),t:new Date().toISOString(),n:(old?.n||0)+(isFirst?1:0),m:(old?.m||0)+(a==='no'&&isFirst?1:0)};
    if(isFirst){const o1=mine.days[t]||(mine.days[t]={}),d=o1[l]||(o1[l]=[0,0,0]);d[0]++;if(a==='ok')d[1]++;if(!old)d[2]++;const s=days[t]||(days[t]={}),e=s[l]||(s[l]=[0,0,0]);if(e!==d){e[0]++;if(a==='ok')e[1]++;if(!old)e[2]++}}touch()}
   if(isFirst)first.set(id,a);if(a==='no')Q.splice(Math.min(Q.length,i+4),0,{w:q.w,again:true});
   i++;open=false;if(i>=Q.length)end=true;try{TTS?.cancel()}catch{}draw();auto()}
  /* 방금 고른 것 한 번 되돌리기 */
  function undo(){const u=last;if(!u)return;const q=Q[u.i];if(Q.length>u.len){const k=Q.findIndex((x,n)=>n>u.i&&x.again&&x.w.id===u.id&&x!==q);if(k>=0)Q.splice(k,1)}
   first=u.first;i=u.i;end=false;open=true;last=null;if(!o.practice){const now=mine.days[u.t]?.[u.l],e=days[u.t]?.[u.l];if(now){const b=u.day||[0,0,0];if(e&&e!==now)now.forEach((v,n)=>{e[n]-=v-b[n]});if(u.day)mine.days[u.t][u.l]=u.day;else delete mine.days[u.t][u.l];if(e===now){if(u.day)days[u.t][u.l]=u.day;else delete days[u.t][u.l]}}
    if(u.card)mine.cards[u.id]=u.card;else delete mine.cards[u.id];if(u.all)cards[u.id]=u.all;else delete cards[u.id];touch()}draw()}
  const act=k=>{if(k==='close')return close();if(k==='say')return say(Q[i].w);if(k==='undo')return undo();if(k==='bad'){const L=list.filter(w=>first.get(w.id)==='no');close();setTimeout(()=>start(L,{...o,practice:true}),60);return}
   if(k==='more'){more[o.lang]=(more[o.lang]||0)+NEW;const L=due(o.lang);close();setTimeout(()=>start(L,{...o}),60);return}
   if(end)return;if(k==='flip'){if(!open){open=true;draw();if(mode==='sound')return}return}if(open)answer(k)};
  el.addEventListener('click',e=>{const s=e.target.closest('[data-ln="say"]');if(s){const w=words.find(x=>x.id===s.dataset.v);if(w)say(w);return}const b=e.target.closest('[data-rv]');if(b)act(b.dataset.rv)});
  const key=e=>{if(!el.isConnected||e.metaKey||e.ctrlKey||e.altKey)return;if(e.key==='Escape'){e.preventDefault();e.stopPropagation();return close()}
   if(e.key==='Tab'){const f=[...el.querySelectorAll('button')];const a=document.activeElement;if(!f.length)return;if(e.shiftKey&&(a===f[0]||a===el)){e.preventDefault();f[f.length-1].focus()}else if(!e.shiftKey&&a===f[f.length-1]){e.preventDefault();f[0].focus()}return}
   if(end||e.repeat||(/^( |Enter)$/.test(e.key)&&document.activeElement?.closest?.('.ln-rv button')))return;const k=!open&&/^( |Enter)$/.test(e.key)?'flip':open?{1:'no',2:'so',3:'ok'}[e.key]:'';if(k){e.preventDefault();act(k)}};
  document.addEventListener('keydown',key,true);draw();auto()}
 /* ── 누르기 ── */
 document.addEventListener('click',e=>{const b=e.target.closest?.('#view [data-ln]');if(!b)return;e.preventDefault();const k=b.dataset.ln,v=b.dataset.v,l=cur();
  if(k==='say'){const w=words.find(x=>x.id===v);if(w)say(w);return}
  if(k==='lang'){const st=window.archiveArea;st.item=v;window.archiveShow('lang');return}
  if(k==='start'){let Q=due(v);if(v){const c=ui.cat[v];if(c)Q=Q.filter(w=>inCat(w,c));if(ui.n!=='all'&&+ui.n<Q.length)Q=Q.slice(0,+ui.n)}return start(Q,{lang:v,mix:!v})}
  if(k==='more'){more[v]=(more[v]||0)+NEW;redraw();return}
  if(k==='miss'){start(ofLang(v).filter(w=>(cards[w.id]?.m||0)>=2&&!learned(w)).sort((a,b)=>cards[b.id].m-cards[a.id].m).slice(0,8),{lang:v,practice:true});return}
  if(k==='tab')ui.tab[l]=v;else if(k==='cat')ui.cat[l]=v;else if(k==='n')ui.n=v;else if(k==='mode'){ui.mode=v;try{localStorage.setItem('archive-learn-mode',v)}catch{}}
  else if(k==='mon'){const d=parse(ui.month+'-01');d.setMonth(d.getMonth()+Number(v));ui.month=ds(d).slice(0,7)}else return;
  const q=`#view [data-ln="${k}"][data-v="${CSS.escape(v)}"]`;viewLang(document.getElementById('view'),l).then(()=>{document.querySelector(q)?.focus({preventScroll:true});window.scrapFontApply?.()})});
 window.archiveViews=Object.assign(window.archiveViews||{},{language:viewLanguage,coding:soon('Coding','Language를 먼저 만든 뒤, 필요한 기능을 정해 이어서 만듭니다.'),writing:soon('Writing','Language를 먼저 만든 뒤, 필요한 기능을 정해 이어서 만듭니다.')});
 window.archiveLearn={viewLang,load,say,summary:async()=>{await load();const n=due().length,s=streak();return words.length?[n?`오늘 복습 ${n}개`:'오늘 복습 없음',s?`연속 ${s}일`:''].filter(Boolean).join(' · '):'복습할 단어 없음'}};
})();
