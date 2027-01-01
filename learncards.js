/* learncards-20270101: Learn › Language › 오늘 카드
   - 언어마다 매일 단어 카드 10개. 아래 목록(뜻이 분명한 한국어 기본 단어)을 날짜와 언어로 섞어 뽑으므로 같은 날에는 어느 기기에서나 같은 10개가 나오고, 목록을 한 바퀴 돌 때까지 겹치지 않음
   - 단어 · 읽는 법 · 뜻풀이는 사전 중계(/api/lang, 한국어기초사전 번역)에서 받음. 목록에는 한국어 단어만 있음
   - 카드를 누르면 뒤집혀 한국어 뜻과 나머지 두 언어를 보여 줌(같은 뜻풀이를 가진 번역끼리 짝을 맞춤)
   - 랜덤 버튼(lcmix-20270101): 누르면 오늘 안 나온 단어로 새 카드 10개. 바꾼 카드는 이 기기에서 오늘 하루 유지
   - 받은 내용과 본 카드는 이 기기에 오늘 하루만 보관(localStorage archive-learn-daily). '단어장에 추가'를 누른 단어만 기록으로 저장 */
(()=>{
 if(window.SCRAP_GUEST_MODE||window.archiveLearnCards)return;
 const LIST=[...new Set(`학교 학생 교실 교과서 도서관 숙제 시험 졸업 입학 방학 공부 질문 대답 연습 수업 대학교 선생님 친구 가족 아버지 어머니 할머니 할아버지 부모 형제 자매 남편 아내 아기 어린이 어른 청소년 이웃 손님 주인공
 간호사 경찰관 소방관 요리사 가수 배우 작가 화가 기자 변호사 과학자 운동선수 회사원 농부 어부 군인
 병원 약국 우체국 경찰서 백화점 편의점 식당 공항 기차역 정류장 공원 박물관 미술관 영화관 극장 호텔 회사 사무실 공장 동물원 수영장 놀이터 주차장 도시 시골 마을 고향 외국 지하철 버스 택시 비행기 자전거 자동차 기차 트럭 오토바이 여행 여권 지도 표지판 횡단보도 신호등 고속도로
 아침 점심 저녁 오전 오후 새벽 어제 오늘 내일 모레 지금 나중 주말 평일 월요일 화요일 수요일 목요일 금요일 토요일 일요일 봄 여름 가을 겨울 계절 생일 휴일 명절 미래 현재 역사 시간
 하늘 바다 강물 호수 숲 나무 꽃 잔디 사막 섬 폭포 화산 지진 태풍 홍수 가뭄 바람 구름 천둥 번개 안개 무지개 햇빛 그림자 달빛 태양 우주 날씨 기온 얼음 모래 바위 동굴 해변 파도
 강아지 고양이 토끼 호랑이 코끼리 원숭이 늑대 돼지 독수리 비둘기 참새 부엉이 거북 개구리 뱀 상어 고래 나비 거미 개미 모기 물고기
 사과 바나나 포도 딸기 수박 복숭아 오렌지 레몬 감자 고구마 양파 마늘 당근 배추 오이 토마토 버섯 옥수수 콩 쌀 밀가루 소금 설탕 식초 고추 후추 달걀 우유 치즈 빵 국수 만두 고기 소고기 닭고기 커피 녹차 주스 맥주 과자 초콜릿 아이스크림 간식 요리 음식 과일 채소
 숟가락 젓가락 포크 접시 컵 냄비 냉장고 세탁기 청소기 선풍기 에어컨 텔레비전 컴퓨터 전화기 카메라 시계 거울 침대 의자 책상 소파 커튼 베개 이불 수건 비누 칫솔 치약 우산 열쇠 지갑 가방 안경 장갑 양말 신발 치마 바지 셔츠 외투 단추 반지 목걸이 연필 지우개 공책 종이 봉투 편지 엽서 우표 신문 잡지 소설 창문 지붕 계단 벽 부엌 화장실 거실 침실 마당
 머리카락 얼굴 이마 눈썹 입술 혀 귀 어깨 팔꿈치 손가락 손톱 무릎 발가락 심장 뼈 피부 근육 두통 감기 기침 상처 건강
 음악 노래 악기 피아노 바이올린 북소리 춤 연극 영화 그림 사진 조각가 축구 야구 농구 배구 수영 등산 낚시 산책 취미 게임 선물 축제 결혼식 초대 약속
 사랑 우정 행복 슬픔 기쁨 분노 두려움 희망 꿈 걱정 외로움 그리움 기억 추억 비밀 거짓말 진실 실수 성공  노력 경험 생각 의견 습관 성격 자유 평화 전쟁 정의감 법률 정부 대통령 국민 사회 문화 전통 종교 경제 과학 언어 단어 문법 발음 번역 외국어 이유 결과 문제 방법 목적 기회 변화 차이 관계 규칙 계획 정보 숫자 색깔 냄새 소리 크기 무게 길이 높이 모양  영수증 현금 할인 월급 세금 직업 면접 출장 은퇴
 배우다 가르치다 읽다 말하다 듣다 만나다 헤어지다 기다리다 도와주다 웃다 울다 자다 일어나다 달리다 뛰다 앉다 눕다 마시다 요리하다 청소하다 씻다 입다 벗다 사다 팔다 빌리다 돌려주다 찾다 잃어버리다 잊다 기억하다 생각하다 믿다 사랑하다 미워하다 선택하다 결정하다 시작하다 끝나다 열다 닫다 만들다 고치다 부수다 던지다 밀다 당기다 보내다 도착하다 출발하다 여행하다 운전하다 헤엄치다 노래하다 춤추다 그리다 설명하다 질문하다 대답하다 약속하다 거절하다 허락하다 사과하다 축하하다 감사하다 칭찬하다 초대하다 준비하다 연습하다 성공하다 실패하다 포기하다 노력하다 이기다 숨다 놀라다 후회하다 태어나다 죽다 자라다 변하다 사라지다 나타나다 비교하다 사용하다
 아름답다 예쁘다 귀엽다 크다 작다 높다 낮다 길다 짧다 넓다 좁다 무겁다 가볍다 빠르다 느리다 덥다 춥다 따뜻하다 시원하다 뜨겁다 차갑다 밝다 어둡다 조용하다 시끄럽다 깨끗하다 더럽다 새롭다 젊다 늙다  약하다 쉽다 어렵다 재미있다 지루하다 행복하다 슬프다 외롭다 피곤하다 배고프다 아프다 건강하다 바쁘다 한가하다 친절하다 정직하다 게으르다 부지런하다 똑똑하다 용감하다 부끄럽다 무섭다 위험하다 안전하다 편리하다 불편하다 비싸다 맛있다 달콤하다 맵다 싱겁다 유명하다 특별하다 중요하다 필요하다 가능하다 충분하다 부족하다 복잡하다 간단하다 자유롭다
 항상 자주 가끔 갑자기 천천히 빨리 함께 혼자 아마 매우 정말 벌써 아직`.split(/\s+/).filter(Boolean))];
 const N=10,L3=['zh','ja','en'],TAG={zh:'CN',ja:'JP',en:'EN',ko:'KO'},HL={zh:'zh-Hans',ja:'ja',en:'en',ko:'ko'},NAME={zh:'중국어',ja:'일본어',en:'영어',ko:'한국어'};
 const esc=s=>String(s??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
 const ds=(d=new Date())=>`${d.getFullYear()}-${String(d.getMonth()+1).padStart(2,'0')}-${String(d.getDate()).padStart(2,'0')}`;
 const dayNo=s=>{const [y,m,d]=s.split('-').map(Number);return Math.round(Date.UTC(y,m-1,d)/864e5)};
 /* ── 오늘의 단어 뽑기 ── */
 const rnd=a=>()=>{a=a+0x6D2B79F5|0;let t=Math.imul(a^a>>>15,1|a);t=t+Math.imul(t^t>>>7,61|t)^t;return((t^t>>>14)>>>0)/4294967296};
 function shuffled(l,round){const r=rnd((L3.indexOf(l)+1)*7919+round*104729),a=[...LIST];for(let i=a.length-1;i>0;i--){const j=Math.floor(r()*(i+1));[a[i],a[j]]=[a[j],a[i]]}return a}
 /* 앞 10개가 오늘 것, 뒤는 번역이 없을 때 대신 쓸 것(한참 뒤에 나올 단어부터) */
 function pool(l,day=ds()){const per=Math.floor(LIST.length/N),n=dayNo(day),a=shuffled(l,Math.floor(n/per)),s=(n%per)*N;return [...a.slice(s,s+N),...Array.from({length:N*2},(_,i)=>a[(s+(per>>1)*N+i)%a.length])]}
 /* ── 오늘 받은 내용 보관 ── */
 const KEY='archive-learn-daily';let box={d:'',v:{}};
 const today=()=>{const d=ds();if(box.d!==d){box={d,v:{}};try{const o=JSON.parse(localStorage.getItem(KEY)||'null');if(o?.d===d&&o.v&&typeof o.v==='object')box=o}catch{}}return box};
 const keep=()=>{try{localStorage.setItem(KEY,JSON.stringify(box))}catch{}};
 const st={},open=new Set();let adding='';
 const D=()=>window.archiveDict;
 const slim=(x,r)=>({term:x.term,alt:x.alt||'',reading:x.reading||'',pos:x.pos||'',ko:x.ko||'',link:x.link||'',senses:x.senses.slice(0,6).map(s=>({pos:s.pos,def:s.def})),src:r.src,name:r.name});
 /* amb: 사전에 글자가 같은 다른 낱말이 있음(동음이의어 번호가 붙음). '실패(실 감는 물건)'처럼 엉뚱한 뜻이 먼저 올 수 있어 뒤로 미룸 */
 async function main(l,ko){const r=await D().fetch(l,ko),x=r.items[0];return x?{amb:r.items.some(i=>i.senses.some(s=>Number(s.no)>0)),c:{ko,def:x.senses[0].def,[l]:slim(x,r)}}:null}
 /* 같은 뜻풀이가 있는 번역을 먼저 고름 */
 async function other(c,k){const r=await D().fetch(k,c.ko),x=r.items.find(i=>i.senses.some(s=>s.def===c.def))||r.items[0];c[k]=x?slim(x,r):{none:true}}
 async function each(L,n,fn){let i=0;await Promise.all(Array.from({length:n},async()=>{while(i<L.length){const x=L[i++];await fn(x)}}))}
 function ready(l){const b=today(),c=b.v[l];return c?.length===N?c:null}
 /* 후보 P에서 번역이 있고 겹치지 않는 카드 10개를 앞에서부터 모음 */
 async function gather(l,P,me){const got=new Map(),good=()=>[...got.values()].filter(x=>!x.amb).length;let stop=null;
  const ask=L=>each(L,4,async ko=>{if(stop)return;try{const c=await main(l,ko);if(c)got.set(ko,c);me.got=Math.min(N,good());head(l)}catch(e){stop=e}});
  const pick=all=>{const o=[],t=new Set();for(const amb of all?[false,true]:[false])for(const ko of P){const g=got.get(ko),c=g?.c;if(o.length<N&&c&&g.amb===amb&&!t.has(c[l].term)){t.add(c[l].term);o.push(c)}}return o};
  await ask(P.slice(0,N));for(let i=N;i<P.length&&!stop&&pick().length<N;i+=5)await ask(P.slice(i,i+5));
  if(stop)throw stop;const cards=pick(true);if(cards.length<N)throw Error('단어를 다 모으지 못했습니다. 잠시 후 다시 시도해 주세요.');return cards}
 /* 랜덤 버튼: 오늘 이 언어에서 아직 안 나온 단어 중에서 새로 10개. 다 받을 때까지 지금 카드를 그대로 두고, 실패해도 바꾸지 않음 */
 async function reroll(l){const C=ready(l),s=st[l];if(!C||!s||s.mix)return;const day=today().d,v=today().v,u=v.used=v.used||{};
  s.mix=true;s.got=0;head(l);
  try{const now=C.map(c=>c.ko);let old=new Set([...(u[l]||[]),...now]),L=LIST.filter(w=>!old.has(w));if(L.length<N*3){old=new Set(now);L=LIST.filter(w=>!old.has(w))}
   for(let i=L.length-1;i>0;i--){const j=Math.floor(Math.random()*(i+1));[L[i],L[j]]=[L[j],L[i]]}
   const cards=await gather(l,L.slice(0,N*3),s);s.mix=false;if(today().d!==day){paint(l);return mount(l)}
   u[l]=[...old];v[l]=cards;v.seen=(v.seen||[]).filter(x=>!cards.some(c=>x===l+c.ko));cards.forEach(c=>open.delete(key(l,c)));keep();s.w={};paint(l);more(l)}
  catch(e){s.mix=false;head(l);D().toast('카드를 바꾸지 못했습니다. '+(e?.message||''))}}
 async function load(l){const day=today().d,s=st[l];if(s?.busy&&s.day===day)return;const me=st[l]={busy:true,day,err:'',got:0};
  try{if(!D()?.fetch)throw Error('사전 기능을 불러오지 못했습니다. 새로고침해 주세요.');
   if(!ready(l)){const cards=await gather(l,pool(l),me);if(today().d!==day){me.busy=false;return paint(l)}today().v[l]=cards;keep()}
   me.busy=false;paint(l);more(l)}
  catch(e){me.busy=false;me.err=e?.message||'가져오지 못했습니다.';paint(l)}}
 /* 카드를 뒤집기 전에 나머지 두 언어를 미리 받음 */
 async function fill(l,c,k){const id=c.ko+k,s=st[l];s.w=s.w||{};if(c[k]||s.w[id]==='load')return;s.w[id]='load';try{await other(c,k);delete s.w[id];keep()}catch{s.w[id]='err'}one(l,c)}
 function more(l){const C=ready(l);if(C)each(C.flatMap(c=>L3.filter(k=>k!==l&&!c[k]).map(k=>[c,k])),3,([c,k])=>fill(l,c,k))}
 /* ── 화면 ── */
 const SPK='<svg width="19" height="19" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M4 9.5v5h3.5L12 18.5v-13L7.5 9.5z"/><path d="M15.5 9a4.2 4.2 0 0 1 0 6M18 6.5a8 8 0 0 1 0 11"/></svg>';
 /* 글자 크기: 영어는 가장 긴 낱말, 나머지는 글자 수에 맞춰 줄임(낱말이 중간에서 끊기지 않게) */
 const wide=(t,l)=>{if(l==='en'){const n=Math.max(...t.split(/[\s-]+/).map(x=>x.length));return n>12?'e4':n>8?'e3':n>5||t.length>12?'e2':'e1'}const n=[...t].length;return n>5?'s3':n>3?'s2':''};
 const key=(l,c)=>today().d+l+c.ko,saved=(l,c)=>(window.archiveStory?.tools.words()||[]).some(w=>w.term===c[l].term&&(w.lang||'ko')===l);
 const sayB=(l,c,k)=>`<button type="button" class="ln-say" data-lc="say" data-k="${k}" aria-label="${esc(c[k].term)} 발음 듣기">${SPK}</button>`;
 function inner(l,c,i){const m=c[l],on=open.has(key(l,c)),has=saved(l,c),w=st[l]?.w||{};
  const row=k=>{const x=c[k];return `<li><em>${TAG[k]}</em>${!x?w[c.ko+k]==='err'?`<button type="button" class="lc-re" data-lc="re" data-k="${k}">다시 시도</button>`:'<span class="x">찾는 중…</span>':x.none?'<span class="x">번역 없음</span>':`<span><b lang="${HL[k]}" class="${wide(x.term,k)}">${esc(x.term)}</b>${x.reading?`<i lang="${HL[k]}">${esc(x.reading)}</i>`:''}</span>${sayB(l,c,k)}`}</li>`};
  return `<div class="lc-in"><div class="lc-f" ${on?'inert':''}><button type="button" class="lc-hit" data-lc="flip" aria-label="${esc(m.term)} 카드 뒤집기"></button><small class="lc-no">${i+1}</small>${today().v.seen?.includes(l+c.ko)?'<small class="lc-ck" aria-label="본 카드">✓</small>':''}<strong lang="${HL[l]}" class="${wide(m.term,l)}">${esc(m.term)}</strong>${m.reading?`<span class="lc-rd" lang="${HL[l]}">${esc(m.reading)}</span>`:''}${sayB(l,c,l)}</div>
   <div class="lc-b" ${on?'':'inert'}><button type="button" class="lc-hit" data-lc="flip" aria-label="${esc(m.term)} 카드 앞면 보기"></button><p class="lc-t" lang="${HL[l]}">${esc(m.term)}</p><b class="lc-ko">${esc(c.ko)}</b><p class="lc-df">${esc(c.def)}</p><ul>${L3.filter(k=>k!==l).map(row).join('')}</ul><button type="button" class="lc-add" data-lc="add" ${has||adding===key(l,c)?'disabled':''}>${has?'✓ 단어장에 있음':adding===key(l,c)?'저장 중…':'＋ 단어장에 추가'}</button></div></div>`}
 const headT=l=>{const C=ready(l),s=st[l];return s?.mix?`새 단어 찾는 중… ${s.got||0} / ${N}`:C?`본 카드 ${C.filter(c=>today().v.seen?.includes(l+c.ko)).length} / ${N}`:s?.err?'':`사전에서 가져오는 중… ${s?.got||0} / ${N}`};
 const MIX='<svg width="17" height="17" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M3 7h3.5c5 0 6 10 11 10H21M3 17h3.5c1.9 0 3.2-1.4 4.3-3.1M13.2 10.1C14.3 8.4 15.600 7 17.500 7H21M18 4l3 3-3 3M18 14l3 3-3 3"/></svg>';
 const headHtml=l=>{const d=new Date(),on=ready(l)&&!st[l]?.mix;return `<div class="lc-h"><b>${d.getMonth()+1}월 ${d.getDate()}일의 단어 카드</b><button type="button" class="btn primary lc-mix" data-lc="mix" aria-label="랜덤 · 새로운 카드 ${N}개로 바꾸기" ${on?'':'disabled'}>${MIX}랜덤</button><span role="status">${headT(l)}</span></div>`};
 const head=l=>{const h=document.querySelector(`#lcBox[data-l="${l}"] .lc-h`);if(!h)return;h.querySelector('span').textContent=headT(l);h.querySelector('.lc-mix').disabled=!ready(l)||!!st[l]?.mix};
 function bodyHtml(l){const C=ready(l),s=st[l];
  if(s?.err&&!C)return `<div class="panel area-empty"><b>오늘의 카드를 가져오지 못했습니다</b><p>${esc(s.err)}</p><button type="button" class="btn primary" data-lc="retry">다시 시도</button></div>`;
  return `<div class="lc-g">${C?C.map((c,i)=>`<article class="lc-c${open.has(key(l,c))?' on':''}" data-i="${i}">${inner(l,c,i)}</article>`).join(''):'<div class="lc-c wait" aria-hidden="true"></div>'.repeat(N)}</div><p class="pt-tip">카드를 누르면 뒤집힙니다. 매일 0시에 새 단어 ${N}개로 바뀌고, 「랜덤」을 누르면 바로 바꿀 수 있습니다. 출처: <a href="https://krdict.korean.go.kr" target="_blank" rel="noopener noreferrer">한국어기초사전(국립국어원)</a></p>`}
 function paint(l){const b=document.querySelector(`#lcBox[data-l="${l}"]`);if(!b)return;b.innerHTML=headHtml(l)+bodyHtml(l);queueMicrotask(()=>window.scrapFontApply?.())}
 function one(l,c){const C=ready(l),i=C?C.indexOf(c):-1,a=document.querySelector(`#lcBox[data-l="${l}"] .lc-c[data-i="${i}"]`);if(!a)return;const f=document.activeElement,q=a.contains(f)&&f.dataset.lc?`${a.querySelector('.lc-b').contains(f)?'.lc-b':'.lc-f'} [data-lc="${f.dataset.lc}"]${f.dataset.k?`[data-k="${f.dataset.k}"]`:''}`:'';a.innerHTML=inner(l,c,i);if(q)a.querySelector(q)?.focus({preventScroll:true});window.scrapFontApply?.()}
 const html=l=>`<div id="lcBox" data-l="${l}">${headHtml(l)}${bodyHtml(l)}</div>`;
 function mount(l){if(ready(l)){if(!st[l]||st[l].day!==today().d)st[l]={day:today().d};more(l)}else if(!st[l]?.err||st[l].day!==today().d)load(l)}
 async function add(l,c){const k=key(l,c);if(adding)return;adding=k;one(l,c);
  try{const H=window.archiveStory.tools;await H.load();if(!saved(l,c)){const x=c[l],w=D().build(x,l,x.src,x.name);await D().saveWord(w);await H.load();const cat=w.cats.map(i=>H.cat(i)?.name).filter(Boolean);D().toast(`${NAME[l]}${cat.length?' › '+cat.join(', '):''} 단어장에 '${w.term}' 추가`);const t=document.querySelector('#view .pt-tabs [data-v="word"] i');if(t)t.textContent=H.words().filter(y=>y.lang===l).length}}
  catch(e){D().toast('저장하지 못했습니다. '+(e?.message||''))}adding='';one(l,c)}
 document.addEventListener('click',e=>{const B=e.target.closest?.('#lcBox');if(!B)return;const l=B.dataset.l,b=e.target.closest('[data-lc]'),a=e.target.closest('.lc-c[data-i]');if(e.target.closest('a'))return;
  if(b?.dataset.lc==='retry'){st[l]=null;load(l);paint(l);return}
  if(b?.dataset.lc==='mix'){reroll(l).then(()=>document.activeElement===document.body&&document.querySelector('.lc-mix')?.focus({preventScroll:true}));return}
  if(!a||st[l]?.mix)return;const C=ready(l);if(!C){mount(l);paint(l);return}const c=C[+a.dataset.i],k=b?.dataset.lc||'flip';
  if(k==='say')return window.archiveLearn.say({...c[b.dataset.k],lang:b.dataset.k});if(k==='add')return add(l,c);if(k==='re')return fill(l,c,b.dataset.k);
  const id=key(l,c),on=!open.has(id);on?open.add(id):open.delete(id);a.classList.toggle('on',on);a.querySelector('.lc-f').inert=on;a.querySelector('.lc-b').inert=!on;
  const v=today().v;v.seen=v.seen||[];if(on&&!v.seen.includes(l+c.ko)){v.seen.push(l+c.ko);keep();head(l);a.querySelector('.lc-no').insertAdjacentHTML('afterend','<small class="lc-ck" aria-label="본 카드">✓</small>')}
  if(b)a.querySelector((on?'.lc-b':'.lc-f')+' .lc-hit').focus({preventScroll:true})});
 window.archiveLearnCards={html,mount,pool,size:LIST.length};
})();
