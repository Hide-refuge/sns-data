/* loanpaste-20261226: 대출 관리 — 도서관 정보 붙여넣기
   - 도서관 페이지에서 복사한 글자에서 청구기호 · 자료실 · 도서관 · 대출일 · 반납 예정일을 찾아 빈칸을 채움
   - 기기 안에서만 처리(도서관 사이트에 접속하지 않음). 소장 도서가 여러 권이면 고르게 함 */
(()=>{
 if(window.SCRAP_GUEST_MODE||window.archiveLoanPaste)return;
 const uniq=a=>[...new Set(a)],clean=s=>String(s||'').replace(/\s+/g,' ').trim();
 const LABEL=[['call',/^청구\s*기호$/],['room',/^(소장\s*위치|자료실(\s*(명|위치))?|배가\s*위치|비치\s*(장소|위치|자료실)|소장\s*(처|자료실|실)|자료\s*위치|서가\s*위치)$/],['lib',/^(소장\s*)?도서관(명)?$|^소장\s*(기관|관)$/],['due',/^반납\s*(예정)?\s*일(자)?$/],['from',/^대출\s*일(자)?$/],
  ['x',/^(등록\s*번호|상태|대출\s*상태|도서\s*상태|자료\s*상태|이용\s*상태|상호\s*대차|예약|부록|낱권\s*정보|번호|No\.?|ISBN|저자|발행처|출판사|발행년(도)?|서명|제목|형태\s*사항|분류\s*기호|매체\s*구분|인쇄|위치\s*출력|서비스|신청)$/i]];
 const label=s=>LABEL.find(l=>l[1].test(clean(s).replace(/\s*[:：]$/,'')))?.[0]||'';
 /* 청구기호: '325.04 윤83ㅊ' · '813.7-한31ㅊ' · '005.133 K39c' · 서울도서관 '843 2012-98 4' */
 const CALL=/(?<![\d.\-/])((?:(?:[가-힣]{1,4}|[A-Z]{1,3})\s+)?\d{3}(?:\.\d{1,6})?[\s-]+(?:(?:19|20)\d{2}-\d{1,5}|[가-힣]{1,2}\d{1,4}[가-힣ㄱ-ㅎa-zA-Z]{0,2}|[A-Z][a-z]?\d{1,4}[a-z]{0,2})(?:\s+(?:v\.?|c\.?|vol\.?)?\s?\d{1,3}(?![\d가-힣.\-/]))?)(?![\d\-/])/g;
 const ROOM=/((?:[가-힣A-Za-z0-9·]+\s?){0,2}?[가-힣A-Za-z0-9·]*(?:자료실|열람실|자료관|보존서고|서고|어린이실|유아실|문헌실|간행물실|서가)\s?\d{0,2}(?:\s?[\[(（][^\])）]{1,20}[\])）])?(?:\s?\d{1,2}층)?)/g;
 const STATE=/(대출|열람|예약|이용)\s*(가능|불가|중)|정리\s*중|비치\s*중/g;
 const LIBX=/^(전자|스마트|디지털|야외|작은|서울시|공공|통합|우리|주변|지역|국내|내|온라인|서울야외|스마트폰)\s*도서관$/;
 const date=s=>{const m=String(s).match(/(20\d{2})\s*[.\-/년]\s*(\d{1,2})\s*[.\-/월]\s*(\d{1,2})/);if(!m)return '';const d=new Date(Date.UTC(+m[1],m[2]-1,+m[3]));return d.getUTCMonth()===m[2]-1&&d.getUTCDate()===+m[3]?`${m[1]}-${m[2].padStart(2,'0')}-${m[3].padStart(2,'0')}`:''};
 const room=s=>{const t=clean(clean(s).replace(STATE,' ').replace(/[(\[（]\s*[)\]）]/g,'')).replace(/^[\s·|,:/-]+|[\s·|,:/-]+$/g,'');return t.length<=60&&/[가-힣A-Za-z]/.test(t)?t:''};
 const calls=s=>[...clean(s).matchAll(CALL)].map(m=>clean(m[1]).replace(/^(청구|기호|청구기호|분류)\s+/,'').replace(/^(?:층|실)\s+/,''));
 const callV=s=>{const t=clean(clean(s).replace(STATE,' ')),c=calls(t)[0];return c||(/\d/.test(t)&&t.length<=40?t:'')};
 const rooms=s=>{const u=clean(String(s).replace(STATE,'\n').replace(CALL,'\n'));return [...u.matchAll(ROOM)].map(m=>room(m[1])).filter(x=>x.length>=3&&!/^(자료실|열람실|서가|서고)$/.test(x))};
 function parse(raw){
  const text=String(raw||'').normalize('NFC').replace(/\r/g,'').replace(/\u00a0/g,' ').slice(0,20000),url=(text.match(/https?:\/\/[^\s<>"']+/)||[''])[0],body=text.replace(/https?:\/\/[^\s<>"']+/g,' ');
  const found=[],lib=[],due=[],from=[];let head=null,loose={call:[],room:[]};
  const put=(k,v,row)=>{if(k==='call'){const c=callV(v);if(c)row.call=c}else if(k==='room'){const r=room(v);if(/도서관$/.test(r)&&!/자료실|열람실/.test(r))lib.push(r);else if(r)row.room=r}else if(k==='lib'){const l=room(v);if(/도서관|정보관|문고/.test(l))lib.push(l)}else if(k==='due'){const d=date(v);if(d)due.push(d)}else if(k==='from'){const d=date(v);if(d)from.push(d)}};
  const L=body.split('\n').map(l=>l.replace(/ +/g,' ').trim()).filter(Boolean);
  for(let i=0;i<L.length;i++){
   const cells=L[i].split('\t').map(clean);
   /* 표 머리글 줄 → 다음 줄부터 같은 칸 순서 */
   if(cells.length>1&&cells.filter(label).length>=2&&cells.every(c=>!c||label(c)||c.length<=12)&&!cells.some(c=>calls(c).length||date(c))){head=cells.map(label);continue}
   if(head&&cells.length>1&&cells.length>=head.length-1){const row={};head.forEach((k,n)=>{if(k&&k!=='x'&&cells[n])put(k,cells[n],row)});if(row.call||row.room)found.push(row);continue}
   const row={};let hit=false,skip=0;
   cells.forEach((c,n)=>{
    const m=c.match(/^([가-힣\s]{2,10}?)\s*[:：]\s*(.+)$/)||c.match(/^(청구\s*기호|소장\s*위치|자료실\s*(?:명|위치)|소장\s*자료실|소장\s*도서관|반납\s*예정일|대출일|배가\s*위치)\s+(.+)$/);
    if(m&&label(m[1])){const k=label(m[1]);if(k!=='x'){hit=true;put(k,m[2],row)}return}
    const k=label(c);if(k){const nx=n+1<cells.length?cells[n+1]:cells.length===1?(L[i+1]||'').split('\t')[0]:'';if(k!=='x'&&nx&&!label(nx)){hit=true;put(k,nx,row);if(cells.length===1&&!L[i+1].includes('\t'))skip=1}}});
   i+=skip;const at=i-skip;
   if(hit){if(row.call||row.room)found.push(row);if(row.call&&row.room)continue}
   if(!hit&&!cells.some(c=>label(c))){const c=calls(L[at]),r=rooms(L[at]);if(c.length===1&&r.length===1)found.push({call:c[0],room:r[0]});else{loose.call.push(...c);loose.room.push(...r)}
    const b=clean(L[at]);if(/^[가-힣0-9 ]{1,14}도서관$/.test(b)&&!LIBX.test(b))lib.push(b)}}
  /* 이름표가 따로 떨어진 줄들: 순서대로 짝지음 */
  let rows=found.filter(r=>r.call&&r.room);const C=uniq([...found.filter(r=>r.call&&!r.room).map(r=>r.call),...loose.call]).filter(c=>!rows.some(r=>r.call===c)),Ro=[...found.filter(r=>r.room&&!r.call).map(r=>r.room),...loose.room].filter(x=>!rows.some(r=>r.room===x));
  if(!rows.length){const R1=uniq(Ro);if(C.length&&Ro.length===C.length)rows=C.map((c,i)=>({call:c,room:Ro[i]}));else if(C.length<=1)rows=R1.length?R1.map(r=>({call:C[0]||'',room:r})):C.map(c=>({call:c,room:''}));else rows=R1.length===1?C.map(c=>({call:c,room:R1[0]})):C.map(c=>({call:c,room:''}))}
  const seen=new Set();rows=rows.filter(r=>{const k=r.call+'|'+r.room;return !seen.has(k)&&seen.add(k)}).slice(0,12);
  let lb=uniq(lib);if(!lb.length&&/^https?:\/\/lib\.seoul\.go\.kr(\/|$)/.test(url))lb=['서울도서관'];
  const one=a=>uniq(a).length===1?uniq(a)[0]:'';
  return {rows,lib:lb.length===1?lb[0].slice(0,60):'',due:one(due),from:one(from),url:url.slice(0,500),text:clean(body)}}
 const NM={lib:'도서관',call:'청구기호',room:'자료실 위치',from:'대출일',due:'반납 예정일',url:'도서 검색 링크'};
 const html=()=>`<div class="bq-box ln-ps"><label for="lnPaste">도서관 정보 붙여넣기 <small>(청구기호 · 자료실 자동 입력)</small></label><div class="bq-in"><textarea id="lnPaste" rows="1" maxlength="20000" autocomplete="off" placeholder="도서관 페이지에서 복사한 내용"></textarea><button type="button" data-ps="clip">붙여넣기</button></div><div id="lnPasteOut"></div></div>`;
 /* 창 하나에 붙임. keep: 이미 저장된 값(날짜 포함)을 지킴(대출 정보 고치기) */
 function bind(w,{esc,keep}){
  const touched=new Set(),auto={};let last='',choice=-1;const q=k=>w.querySelector(`[data-i="${k}"]`);
  const say=h=>{const o=w.querySelector('#lnPasteOut');if(o)o.innerHTML=h};
  function run(){const o=w.querySelector('#lnPasteOut');if(!o)return;if(!last.trim()){say('');return}
   const p=parse(last),many=p.rows.length>1&&choice<0,row=many?{}:p.rows[Math.max(choice,0)]||{},v={lib:p.lib,call:row.call,room:row.room,from:p.from,due:p.due,url:p.url},done=[],kept=[];
   for(const k in v){const i=q(k);if(!v[k]||!i)continue;const val=v[k].slice(0,i.maxLength>0?i.maxLength:500),cur=i.value.trim(),day=k==='from'||k==='due';
    if(cur===val){if(auto[k]===val)done.push(NM[k]);continue}
    if(cur&&auto[k]!==cur&&(touched.has(k)||keep||!day)){kept.push(NM[k]);continue}
    i.value=val;auto[k]=val;touched.delete(k);done.push(NM[k])}
   const real=done.filter(x=>x!==NM.url),out=[];
   if(many)out.push(`<b class="q">소장 도서가 ${p.rows.length}권 있습니다. 빌릴 책을 골라 주세요.</b><div class="ln-pc">${p.rows.map((r,n)=>`<button type="button" data-ps="row" data-v="${n}"><b>${esc(r.call||'청구기호 없음')}</b><small>${esc(r.room||'자료실 정보 없음')}</small></button>`).join('')}</div>`);
   if(done.length)out.push(`<b>✓ 채웠습니다: ${done.join(' · ')}</b>`);
   if(kept.length)out.push(`<span>이미 적힌 칸은 그대로 두었습니다: ${kept.join(', ')}</span>`);
   if(done.includes(NM.due))out.push('<span>반납 예정일은 실제 대출 내역과 같은지 확인해 주세요.</span>');
   if(p.url&&!p.text&&!p.rows.length)out.push('<span class="w">링크만으로는 청구기호를 읽어 올 수 없습니다. 도서관 페이지에서 청구기호와 자료실이 보이는 부분을 복사해 붙여 넣어 주세요.</span>');
   else if(!real.length&&!kept.length&&!many)out.push('<span class="w">청구기호나 자료실을 찾지 못했습니다. 그 부분이 들어가게 다시 복사하거나 아래 칸에 직접 적어 주세요.</span>');
   else if(!many&&!row.call)out.push('<span>청구기호는 찾지 못했습니다.</span>');else if(!many&&!row.room)out.push('<span>자료실 위치는 찾지 못했습니다.</span>');
   if(!many&&p.rows.length>1)out.push('<button type="button" class="ln-re" data-ps="re">다른 소장 도서 고르기</button>');
   say(`<div class="bq-note" role="status">${out.join('')}</div>`)}
  w.addEventListener('input',e=>{if(e.target.id==='lnPaste'){last=e.target.value;choice=-1;run()}else if(e.target.dataset?.i)touched.add(e.target.dataset.i)});
  w.addEventListener('click',async e=>{const t=e.target.closest('[data-ps]');if(!t)return;const k=t.dataset.ps,a=w.querySelector('#lnPaste');
   if(k==='row'){choice=+t.dataset.v;run()}else if(k==='re'){choice=-1;for(const f of ['call','room'])if(q(f)&&q(f).value===auto[f]){q(f).value='';delete auto[f]}run()}
   else if(k==='clip'){let s='';try{s=await navigator.clipboard.readText()}catch{}if(!w.isConnected)return;if(s.trim()){last=a.value=s.slice(0,20000);choice=-1;run()}else{say('<p class="bq-msg warn" role="status">복사한 내용을 가져오지 못했습니다. 왼쪽 칸을 길게 눌러 붙여 넣어 주세요.</p>');a.focus()}}});
  return {again(){const a=w.querySelector('#lnPaste');if(a&&last){a.value=last;run()}}}}
 window.archiveLoanPaste={parse,html,bind};
})();
