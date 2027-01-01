/* codesnip-20270101: Learn › Coding › 코드 — 코드 조각 · 코드 읽기에서 쓰는 도구(화면과 저장은 codenote.js)
   - 바꿔 쓸 곳: 코드에 [[이름]] 또는 [[이름=처음 값]]. 쓸 때 채우면 코드와 미리 보기가 함께 바뀜. 채운 값은 저장하지 않음
   - 모양 미리 보기: HTML · CSS만. 아무 권한도 없는 칸(iframe sandbox="")에 그리고 스크립트 · 바깥 주소 불러오기를 모두 막음. 저장한 코드를 사이트 안에서 실행하지 않음
   - 줄마다 읽기: 코드를 붙여 넣으면 줄로 나누고, '1. 설명'처럼 번호가 있는 글을 붙여 넣으면 같은 번호 줄에 채움
   - 기본 코드 4개는 BASIC. '담기'를 눌러야 기록으로 저장 */
(()=>{
 if(window.SCRAP_GUEST_MODE||window.archiveSnip)return;
 const esc=s=>String(s??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
 const LANG=['HTML','CSS','JavaScript','기타'];
 function lang(t){t=String(t||'').trim();if(!t)return '';if(/^<(?:!|[a-z])/i.test(t))return 'HTML';if(/\b(?:const|let|var|function|return|await|import)\b\s*[\w({['"]|=>|\b(?:document|window|console)\.|\b(?:if|for|while)\s*\(/.test(t))return 'JavaScript';if(/^@(?:media|import|font-face|keyframes|supports)\b/.test(t)||/[^{}]+\{[^{}]*[\w-]+\s*:[^{}]*\}/.test(t)||/^[\w-]+\s*:\s*[^;{}]+;\s*$/m.test(t))return 'CSS';return '기타'}
 /* ── 바꿔 쓸 곳 ── */
 const SL=/\[\[([가-힣A-Za-z][^[\]\n=]{0,29})(?:=([^[\]\n]{0,200}))?\]\]/g;
 function slots(t){const m=new Map();for(const x of String(t||'').matchAll(SL)){const k=x[1].trim();if(!m.has(k)||(!m.get(k)&&x[2]))m.set(k,(x[2]||'').trim())}return [...m]}
 const valOf=(v,d,k)=>String(v[k]??'').trim()||d.get(k)||'';
 function fill(t,v={},mark){t=String(t||'');const d=new Map(slots(t));if(!mark)return t.replace(SL,(m,k)=>valOf(v,d,k.trim())||m);
  let o='',i=0;for(const m of t.matchAll(SL)){const k=m[1].trim(),x=valOf(v,d,k);o+=esc(t.slice(i,m.index))+`<em${x?'':' class="no"'}>${esc(x||k)}</em>`;i=m.index+m[0].length}return o+esc(t.slice(i))}
 const left=(t,v={})=>{const d=new Map(slots(t));return [...d.keys()].filter(k=>!valOf(v,d,k))};
 /* ── 미리 보기 ── */
 const canPreview=(l,t)=>l==='HTML'||(l==='CSS'&&!/@(?:media|import|font-face)/i.test(t)&&/\{/.test(t));
 function sample(css){const s=(/(?:^|\})\s*([^{}@]+)\{/.exec(css.replace(/\/\*[\s\S]*?\*\//g,''))||[])[1]||'',last=s.split(',')[0].trim().split(/[\s>+~]+/).pop()||'',cls=[...last.matchAll(/\.([\w-]+)/g)].map(m=>m[1]),id=(/#([\w-]+)/.exec(last)||[])[1]||'';let tag=(/^([a-z][a-z0-9]*)/i.exec(last)||[])[1]||'';
  if(!/^(?:button|a|p|h[1-6]|input|textarea|span|div|ul|section|article|label|strong|em|b)$/i.test(tag))tag=/btn|button|버튼/i.test(last)?'button':'div';tag=tag.toLowerCase();const at=`${cls.length?` class="${esc(cls.join(' '))}"`:''}${id?` id="${esc(id)}"`:''}`;
  return tag==='input'?`<input${at} value="보기 글">`:tag==='ul'?`<ul${at}><li>보기 하나</li><li>보기 둘</li></ul>`:`<${tag}${at}>${tag==='button'?'저장':'보기 글입니다'}</${tag}>`}
 const srcdoc=(l,t)=>`<!doctype html><meta charset="utf-8"><meta http-equiv="Content-Security-Policy" content="default-src 'none'; style-src 'unsafe-inline'; img-src data:"><style>body{margin:0;min-height:100vh;box-sizing:border-box;padding:16px;display:flex;flex-direction:column;align-items:center;justify-content:center;font:16px/1.6 system-ui,sans-serif;color:#16244A}</style>${l==='CSS'?`<style>${t.replace(/<\//g,'<\\/')}</style>${sample(t)}`:t}`;
 function preview(n,v){const f=document.getElementById('ckPv');if(f)f.srcdoc=srcdoc(n.lang,fill(n.f?.body,v))}
 /* ── 화면 ── */
 const H=(t,r='')=>`<div class="ck-h"><h5>${t}</h5>${r}</div>`;
 function snip(n,v){const t=n.f?.body||'',s=slots(t),f=n.f||{};return `${f.one?`<p class="ck-one">${esc(f.one)}</p>`:''}${s.length?H('바꿔 쓸 곳','<small>채우면 아래 코드가 바로 바뀝니다</small>')+`<div class="ck-sl">${s.map(([k,d],i)=>`<div class="cd-f"><label for="ckS${i}">${esc(k)}</label><input id="ckS${i}" data-slot="${esc(k)}" autocomplete="off" autocapitalize="off" spellcheck="false" maxlength="500" placeholder="${esc(d||k)}" value="${esc(v[k]??d)}"></div>`).join('')}</div>`:''}
  ${t?H('코드')+`<pre class="ck-code" id="ckCode" tabindex="0" aria-label="코드">${fill(t,v,1)}</pre><div class="cd-act l"><button type="button" class="btn primary" data-cd="copy" data-v="${esc(n.id)}">${s.length?'채워서 복사':'복사'}</button></div>`:'<p class="cd-none">아직 코드가 없습니다. 편집을 눌러 붙여 넣어 주세요.</p>'}
  ${t&&canPreview(n.lang,t)?H('모양 미리 보기','<small>실제 사이트에서는 조금 다를 수 있습니다</small>')+'<iframe class="ck-pv" id="ckPv" sandbox="" tabindex="-1" title="모양 미리 보기"></iframe>':''}${f.where?H('어디에 넣나요')+`<p class="ck-one">${esc(f.where)}</p>`:''}`}
 function read(n){const f=n.f||{},L=(f.rows||[]).filter(r=>r.some(x=>String(x||'').trim()));return `${f.one?`<p class="ck-one">${esc(f.one)}</p>`:''}${L.length?H('줄마다 읽기')+`<div class="ck-rd">${L.map((r,i)=>`<div><b>${i+1}</b><code>${esc(r[0])}</code>${String(r[1]||'').trim()?`<p>${esc(r[1])}</p>`:''}</div>`).join('')}</div>`:'<p class="cd-none">아직 코드가 없습니다. 편집을 눌러 붙여 넣어 주세요.</p>'}${f.ask?`<div class="ck-tip"><b>아직 모르는 것</b>\n${esc(f.ask)}</div>`:''}`}
 /* 코드를 줄로: 빈 줄은 빼고, 닫는 괄호만 있는 줄은 앞의 닫는 줄과 합침 */
 function split(t){const o=[];String(t||'').replace(/\r/g,'').replace(/\t/g,'  ').split('\n').map(x=>x.replace(/\s+$/,'')).filter(Boolean).forEach(x=>{const c=/^\s*[)}\];,]+$/;if(c.test(x)&&o.length&&o.at(-1).split('\n').every(y=>c.test(y)))o[o.length-1]+='\n'+x;else o.push(x)});return o.slice(0,200).map(x=>[x,''])}
 /* '1. 설명' → 1번 줄. 번호 없는 줄은 바로 앞 설명에 이어 붙임 */
 function explain(rows,t){let n=0,last=-1;String(t||'').split('\n').forEach(x=>{const s=x.replace(/\*\*/g,'').trim(),m=/^(?:[-•]\s*)?(\d{1,3})\s*(?:[.):]|번(?:\s*줄)?\s*[.):]?)\s*(.+)$/.exec(s);if(m){last=+m[1]-1;if(rows[last]){rows[last][1]=m[2].trim();n++}else last=-1}else if(s&&last>=0)rows[last][1]+=' '+s});return n}
 const ask=n=>{const L=(n.f?.rows||[]).filter(r=>String(r[0]||'').trim());return `아래 코드를 프로그래밍을 모르는 사람도 이해할 수 있게 설명해 주세요.\n\n먼저 무엇을 하는 코드인지 한 문장으로 말해 주세요. 그다음 줄 번호마다 한 줄씩 「1. 설명」 모양으로 적어 주세요. 번호는 아래에 적은 그대로 써 주세요.${n.f?.ask?`\n특히 궁금한 것: ${n.f.ask}`:''}\n\n${L.map((r,i)=>`${i+1}: ${r[0]}`).join('\n')}`};
 const autoTags=(l,g)=>[...new Set([...(l==='HTML'||l==='CSS'?['화면']:[]),...(LANG.slice(0,3).includes(l)?[l]:[]),...g])].slice(0,4);
 const BASIC=[['b-button','둥근 파란 버튼','CSS','화면에서 가장 중요한 버튼 하나를 눈에 띄게 만듭니다.',`.my-button {
  background: [[바탕색=#1E50E6]];
  color: [[글자색=white]];
  border: 0;
  border-radius: [[둥근 정도=14px]];
  font-size: [[글자 크기=16px]];
  padding: 12px 24px;
}`,'.css 파일 맨 아래에 붙이고, 버튼에 class="my-button"을 적습니다.',['화면','CSS','디자인']],
 ['b-hide','휴대폰에서만 숨기기','CSS','화면이 좁을 때 정한 칸을 보이지 않게 합니다.',`@media (max-width: [[기준 너비=699px]]) {
  .[[숨길 칸 이름=only-wide]] {
    display: none;
  }
}`,'.css 파일 맨 아래에 붙이고, 숨길 칸에 class="only-wide"를 적습니다.',['화면','CSS','디자인']],
 ['b-copy','누르면 글 복사하기','JavaScript','버튼을 누르면 정한 글을 복사하고 결과를 알려 줍니다.',`const button = document.querySelector('[[버튼 이름=#copy-button]]');

button.addEventListener('click', async () => {
  try {
    await navigator.clipboard.writeText('[[복사할 글=안녕하세요]]');
    alert('복사했습니다.');
  } catch {
    alert('복사하지 못했습니다.');
  }
});`,'.js 파일에 붙이고, 버튼에 id="copy-button"을 적습니다. https:// 로 시작하는 주소에서 작동합니다.',['JavaScript','화면']],
 ['b-link','새 창으로 열리는 링크','HTML','누르면 다른 사이트를 새 창에서 엽니다.',`<a href="[[주소=https://ko.wikipedia.org]]" target="_blank" rel="noopener noreferrer">[[보여 줄 글=위키백과 열기]]</a>`,'.html 파일에서 링크가 보일 자리에 넣습니다.',['화면','HTML','주소']]].map(([base,title,lang,one,body,where,tags])=>({base,title,lang,tags,f:{one,body,where}}));
 const basics=(notes,btn)=>{const L=BASIC.filter(b=>!notes.some(n=>n.base===b.base));return L.length?`<h4 class="memo-h">바로 담아 볼 수 있는 기본 코드 <span>${L.length}</span></h4><div class="cd-l">${L.map(b=>`<div class="cd-r"><span class="i" aria-hidden="true">✂️</span><span class="c"><b>${b.title}</b><small>${b.lang} · ${b.f.one}</small></span><button type="button" class="btn" data-${btn}="basic" data-v="${b.base}" aria-label="${b.title} 담기">담기</button></div>`).join('')}</div>`:''};
 window.archiveSnip={LANG,BASIC,lang,slots,fill,left,preview,snip,read,split,explain,ask,autoTags,basics};
})();
