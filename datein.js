/* datein-20261220: 날짜 칸 직접 입력
   - 날짜 칸을 처음 누르면 지금처럼 달력이 뜹니다 (컴퓨터에서는 달력 열기)
   - 달력이 떠 있을 때(또는 방금 누른 뒤) 날짜 칸을 한 번 더 누르면 글자 입력으로 바뀝니다
   - 숫자만 적어도 됩니다: 20261225 → 2026-12-25, 1225 → 올해 12-25, 2026.12.25 / 2026/12/25 / 26.12.25 도 알아봅니다
   - 칸을 벗어나거나 Enter를 누르면 날짜로 확정되고, 원래 날짜 칸으로 돌아갑니다
   - 앱 안의 모든 날짜 칸(일기 · 할 일 · 프로젝트 · 목표)에 적용, 게스트 화면은 해당 없음 */
(()=>{
 if(window.SCRAP_GUEST_MODE||window.archiveDateIn)return;
 const st=new WeakMap();           // 날짜 칸별 상태 {tap: 마지막으로 누른 시각, prev: 입력 전 값}
 const AGAIN=10000;                // 이 시간 안에 다시 누르면 '한 번 더 누름'
 const HINT='date-type-hint';
 const pad=n=>String(n).padStart(2,'0');
 const valid=(y,m,d)=>{const t=new Date(y,m-1,d);return y>=1000&&y<=9999&&t.getFullYear()===y&&t.getMonth()===m-1&&t.getDate()===d};
 /* 적은 글자 → 'YYYY-MM-DD' (알아볼 수 없으면 null, 비우면 '') */
 function parse(s){s=String(s||'').trim();if(!s)return '';
  const now=new Date().getFullYear();let y,m,d,g;
  if((g=s.match(/^(\d{4})\D+(\d{1,2})\D+(\d{1,2})\D*$/)))[y,m,d]=[+g[1],+g[2],+g[3]];
  else if((g=s.match(/^(\d{2})\D+(\d{1,2})\D+(\d{1,2})\D*$/)))[y,m,d]=[2000+ +g[1],+g[2],+g[3]];
  else if((g=s.match(/^(\d{1,2})\D+(\d{1,2})\D*$/)))[y,m,d]=[now,+g[1],+g[2]];
  else if(/^\d{8}$/.test(s))[y,m,d]=[+s.slice(0,4),+s.slice(4,6),+s.slice(6)];
  else if(/^\d{6}$/.test(s))[y,m,d]=[2000+ +s.slice(0,2),+s.slice(2,4),+s.slice(4)];
  else if(/^\d{4}$/.test(s))[y,m,d]=[now,+s.slice(0,2),+s.slice(2)];
  else return null;
  return valid(y,m,d)?`${y}-${pad(m)}-${pad(d)}`:null}
 /* 숫자만 적을 때 자동으로 '-' 넣기 (2026-12-25 모양) */
 const shape=v=>{if(/[^\d-]/.test(v))return v;const n=v.replace(/-/g,'').slice(0,8);return n.length>6?`${n.slice(0,4)}-${n.slice(4,6)}-${n.slice(6)}`:n.length>4?`${n.slice(0,4)}-${n.slice(4)}`:n};
 let tEl,tT;
 function toast(t){if(!tEl){tEl=document.createElement('div');tEl.className='plan-toast';tEl.setAttribute('role','status');document.body.appendChild(tEl)}
  tEl.textContent=t;tEl.classList.add('show');clearTimeout(tT);tT=setTimeout(()=>tEl.classList.remove('show'),2200)}
 const isDate=el=>el instanceof HTMLInputElement&&el.type==='date'&&!el.disabled&&!el.readOnly;
 const typing=el=>el instanceof HTMLInputElement&&el.dataset.dtTyping==='1';
 function toText(el){const s=st.get(el)||{};s.prev=el.value;st.set(el,s);
  el.dataset.dtTyping='1';el.classList.add('dt-typing');el.type='text';el.setAttribute('inputmode','numeric');el.setAttribute('enterkeyhint','done');
  el.placeholder='예: 20261225';el.autocomplete='off';el.value=s.prev}
 function toDate(el,v){el.type='date';delete el.dataset.dtTyping;el.classList.remove('dt-typing');el.removeAttribute('inputmode');el.removeAttribute('enterkeyhint');el.removeAttribute('placeholder');
  el.value=v;const s=st.get(el);if(s)s.tap=0}
 function commit(el){if(!typing(el))return;const s=st.get(el)||{},prev=s.prev||'',raw=el.value,v=parse(raw);
  if(v===null){toDate(el,prev);toast('날짜를 알아보지 못했습니다. 예: 20261225');return}
  toDate(el,v);if(v!==prev){el.dispatchEvent(new Event('input',{bubbles:true}));el.dispatchEvent(new Event('change',{bubbles:true}))}}
 /* 누를 때: 처음이면 달력, 한 번 더면 글자 입력 */
 document.addEventListener('pointerdown',e=>{
  const a=document.activeElement;
  if(typing(a)&&e.target!==a){const t=e.target;commit(a);   // 다른 곳을 누르면 먼저 확정
   if(t instanceof Element&&!t.isConnected)lost=true}      // 확정하면서 화면이 다시 그려져 누른 버튼이 바뀐 경우
  const el=e.target;if(!isDate(el))return;
  const s=st.get(el)||{tap:0};const again=document.activeElement===el||Date.now()-s.tap<AGAIN;
  if(again&&s.tap){e.preventDefault();toText(el);s.tap=0;st.set(el,s);el.focus();try{el.setSelectionRange(0,el.value.length)}catch(_){}return}
  s.tap=Date.now();st.set(el,s);
  if(e.pointerType==='mouse'&&typeof el.showPicker==='function'){try{el.showPicker()}catch(_){}}
  try{if(!localStorage.getItem(HINT)){localStorage.setItem(HINT,'1');setTimeout(()=>toast('날짜 칸을 한 번 더 누르면 직접 적을 수 있습니다'),400)}}catch(_){}
 },true);
 /* 다시 그려진 화면에서 같은 자리의 버튼을 대신 눌러 줌 (저장 버튼 한 번에 저장) */
 let lost=false;
 document.addEventListener('pointerup',e=>{if(!lost)return;lost=false;const b=document.elementFromPoint(e.clientX,e.clientY)?.closest('button,a,label,[role="button"]');if(!b)return;
  let got=false;const h=ev=>{if(b.contains(ev.target))got=true};document.addEventListener('click',h,true);   // 브라우저가 이미 눌렀으면 두 번 누르지 않음
  setTimeout(()=>{document.removeEventListener('click',h,true);if(!got&&b.isConnected)b.click()},60)},true);
 /* 글자 입력으로 바꾼 뒤 키보드가 확실히 뜨도록 */
 document.addEventListener('click',e=>{if(typing(e.target)&&document.activeElement!==e.target)e.target.focus()},true);
 document.addEventListener('input',e=>{const el=e.target;if(!typing(el)||!e.isTrusted)return;const v=shape(el.value);if(v!==el.value){el.value=v;try{el.setSelectionRange(v.length,v.length)}catch(_){}}},true);
 document.addEventListener('keydown',e=>{const el=e.target;if(!typing(el))return;
  if(e.key==='Enter'){e.preventDefault();e.stopPropagation();commit(el);el.blur()}
  else if(e.key==='Escape'){e.preventDefault();e.stopPropagation();const s=st.get(el)||{};toDate(el,s.prev||'');el.blur()}},true);
 document.addEventListener('focusout',e=>{if(typing(e.target))commit(e.target)},true);
 /* 달력에서 날짜를 고르면 '한 번 더 누름' 기다림을 끝냄 */
 document.addEventListener('change',e=>{if(isDate(e.target)&&e.isTrusted){const s=st.get(e.target);if(s)s.tap=0}},true);
 const css=document.createElement('style');css.id='datein-20261220-css';
 css.textContent='input.dt-typing{flex:1 1 140px;min-width:0;cursor:text;outline:2px solid #1E50E6;outline-offset:1px;letter-spacing:.02em;font-variant-numeric:tabular-nums}';
 document.head.appendChild(css);
 window.archiveDateIn={parse,shape};
})();
