/* cmdpack-20270101 · mycmds · oaicmds: Learn › Coding › 단축 명령어 — 내 명령어(mycmds.js) + Claude Code의 / 명령(이 파일) + OpenAI의 / 명령(oaicmds.js)(보기 · 찾기 · 복사, 저장하는 기록 없음)
   - 분류는 두 줄. 윗줄은 내 명령어 사전의 12분류로 통일(뜻이 맞는 Claude Code 명령은 MOVE로 옮겨 함께 보임), 아랫줄은 프로그램 명령에만 있는 분류
   - 같은 이름이 양쪽에 있으면 카드를 따로 두고 창에서 차이를 알림(CLASH)
   - Claude Code와 OpenAI에 같은 이름이 있으면 카드 하나에 쓰는 곳을 함께 표시(oaicmds.js same)
   - 출처: Claude Code 공식 문서의 명령 목록(2027-01-01 확인). 설명은 쉬운 말로 직접 씀
   - 없어진 명령, 회사 계정 전용, 명령을 만드는 개발자용은 넣지 않음
   - [명령, 그림, 한글 이름, 설명, 적는 예(없으면 ''), 같은 명령, 알아 둘 점]. 새 명령은 알맞은 분류에 한 줄 추가 */
(()=>{
 if(window.SCRAP_GUEST_MODE||window.archiveCmds||!window.archiveMyCmds)return;
 const URL_='https://code.claude.com/docs/ko/commands',SEEN='2027. 1. 1.',OA=window.archiveOaiCmds||{list:[],same:{}},WN={cc:'Claude Code',g:'ChatGPT 앱',c:'Codex'};
 const P=[
['설정',[
['init','🌱','프로젝트 안내문 만들기','프로젝트를 살펴보고 Claude가 먼저 읽을 안내 파일(CLAUDE.md)을 만듭니다.','','','새 프로젝트에서 처음 한 번 쓰면 좋습니다.'],
['memory','🧠','기억할 규칙 고치기','안내 파일과 자동으로 기억해 둔 내용을 보고 고칩니다.','','','비밀번호나 API 키는 적지 마세요.'],
['permissions','🛂','허용 범위 정하기','묻지 않고 해도 되는 일, 물어볼 일, 하면 안 되는 일을 정합니다.','','/allowed-tools','모두 허용하면 편하지만 실수를 막기 어렵습니다.'],
['config','⚙️','설정 열기','화면과 동작 설정을 한곳에서 바꿉니다.','/config theme=dark','/settings',''],
['theme','🎨','화면 색 바꾸기','밝은 화면, 어두운 화면 같은 색 모음을 고릅니다.','','',''],
['output-style','🗣️','답변 방식 고르기','짧게 답하기 같은 답변 방식을 고릅니다.','/output-style concise','',''],
['statusline','📏','아래 상태 줄 꾸미기','입력칸 근처에 보여 줄 정보를 말로 부탁해 바꿉니다.','/statusline 모델 이름과 폴더를 보여 줘','',''],
['cd','📂','작업 폴더 옮기기','대화는 그대로 두고 다른 폴더로 옮겨 일합니다.','/cd ~/my-site','',''],
['add-dir','➕','폴더 더 열어 주기','지금 폴더와 함께 볼 폴더를 하나 더 추가합니다.','/add-dir ~/photos','','']]],
['대화',[
['clear','🧹','새 대화 시작','앞의 대화를 비우고 새 일을 시작합니다. 프로젝트 안내문은 그대로 읽습니다.','','/reset, /new','이전 대화는 /resume으로 다시 열 수 있습니다.'],
['compact','🗜️','대화 줄이기','긴 대화를 요약해 공간을 만들고 이어서 합니다.','/compact 정한 규칙과 남은 일 위주로','','요약하면서 자세한 내용이 빠질 수 있습니다.'],
['context','📊','대화 공간 확인','대화가 얼마나 찼는지, 무엇이 자리를 차지하는지 보여 줍니다.','','',''],
['resume','⏯️','이전 대화 이어 하기','전에 하던 대화를 골라 다시 엽니다.','','/continue',''],
['rename','🏷️','대화 이름 붙이기','나중에 찾기 쉽게 지금 대화에 이름을 붙입니다.','/rename 사전 페이지 만들기','',''],
['branch','🌿','대화 갈래 나누기','지금 대화를 남겨 두고 다른 방향을 시험해 봅니다.','/branch 다른 디자인','','원래 대화는 /resume으로 돌아갈 수 있습니다.'],
['rewind','⏪','이전 시점으로 되돌리기','대화나 코드를 앞의 한 시점으로 되돌립니다.','','/undo, /checkpoint','되돌리기 전에 지금 바뀐 내용을 확인해 주세요.'],
['recap','📌','한 줄 요약 보기','지금까지 한 일을 한 줄로 알려 줍니다.','','',''],
['btw','💭','잠깐 딴 질문','하던 대화에 남기지 않고 궁금한 것만 물어봅니다.','/btw 커밋이 무슨 뜻이야?','',''],
['copy','📋','답변 복사','마지막 답변을 복사합니다. 숫자를 붙이면 그만큼 앞의 답변을 복사합니다.','/copy 2','',''],
['export','💾','대화 내보내기','지금 대화를 글 파일로 저장하거나 복사합니다.','/export talk.txt','','개인정보가 들어 있는지 확인한 뒤 나누세요.']]],
['모델',[
['model','🤖','AI 모델 바꾸기','쓸 모델을 고릅니다. 다음에 새로 시작할 때도 그 모델을 씁니다.','/model sonnet','','목록에서 s를 누르면 이번 대화에만 적용됩니다.'],
['effort','🎚️','생각 깊이 조절','답하기 전에 얼마나 깊이 생각할지 정합니다.','/effort high','','깊을수록 오래 걸리고 사용량이 늘 수 있습니다.'],
['fast','⚡','빠른 모드','빠른 모드를 켜거나 끕니다.','/fast on','','켜기 전에 비용 조건을 확인해 주세요.'],
['usage','📈','사용량 확인','이번 대화의 비용과 요금제 한도를 보여 줍니다.','','/cost, /stats','']]],
['작업',[
['plan','🗺️','계획 먼저 세우기','바로 고치지 않고 어떻게 할지 계획부터 적게 합니다.','/plan 로그인 오류 고치기','','큰 변경 전에 쓰면 좋습니다.'],
['goal','🎯','목표까지 계속하기','정한 조건이 이루어질 때까지 이어서 일하게 합니다.','/goal 모든 시험이 통과할 때까지','','멈추려면 /goal clear를 적습니다.'],
['diff','🔍','바뀐 내용 보기','Claude가 고친 것을 포함해 파일에서 바뀐 곳을 보여 줍니다.','','',''],
['run','▶️','앱 실행해 보기','만든 앱을 실제로 켜서 바뀐 점이 되는지 봅니다.','','',''],
['loop','🔁','되풀이해서 시키기','같은 부탁을 정한 시간마다 다시 합니다. 대화를 열어 둔 동안만 됩니다.','/loop 5m 배포가 끝났는지 확인해 줘','/proactive','되풀이하는 만큼 사용량이 늘어납니다.'],
['schedule','⏰','예약 작업 만들기','정한 때에 클라우드에서 할 일을 만들고 관리합니다.','/schedule 매일 아침 9시에 오류 확인','/routines',''],
['ship','🚀','올릴 준비 한 번에','저장소에 올리고, 합치기 요청(PR)을 만들고, 점검까지 이어서 합니다.','','','실제 저장소에 올라갑니다. 멈추려면 /ship stop을 적습니다.'],
['deep-research','📚','깊이 조사하기','여러 자료를 찾아 서로 비교하고 출처가 있는 보고서로 정리합니다.','/deep-research 무료 사진 저장 서비스 비교','','']]],
['점검',[
['code-review','🐞','버그 찾기','바뀐 코드에서 잘못된 곳을 찾습니다. --fix를 붙이면 고치기까지 합니다.','/code-review --fix','/review',''],
['security-review','🔒','보안 점검','바뀐 코드에 정보가 새거나 악용될 곳이 있는지 봅니다.','','','원격 저장소가 연결되어 있어야 합니다.'],
['simplify','✨','코드 다듬기','겹치거나 복잡한 부분을 찾아 정리합니다.','','','버그를 찾는 명령은 /code-review입니다.'],
['verify','✅','실제로 되는지 확인','앱을 켜서 고친 것이 생각대로 움직이는지 확인합니다.','','',''],
['debug','🔦','문제 원인 찾기','Claude Code가 이상할 때 기록을 켜고 이유를 찾습니다.','/debug 연결이 자꾸 끊겨요','','이 명령을 쓴 뒤의 일부터 기록됩니다.'],
['doctor','🩺','설치와 설정 점검','설치, 설정, 안내 파일의 문제를 찾아 고칠 방법을 알려 줍니다.','','/checkup','고치기 전에 확인을 받습니다.']]],
['동시 작업',[
['tasks','🗒️','뒤에서 하는 일 보기','지금 대화에서 따로 돌아가는 일을 보고 관리합니다.','','/bashes',''],
['background','🌙','뒤에서 계속하게 하기','지금 대화를 뒤로 보내 계속 일하게 하고 화면을 비웁니다.','/background 끝나면 시험까지 해 줘','/bg',''],
['fork','🍴','대화 복사해 따로 시키기','지금 대화를 복사해 다른 일을 뒤에서 시키고, 나는 여기서 계속합니다.','/fork 휴대폰 화면도 맞춰 줘','',''],
['subtask','🧩','작은 일 맡기기','대화 내용을 아는 도우미에게 일을 맡기고 결과를 여기로 받습니다.','/subtask 관련 파일 찾아 줘','',''],
['batch','📦','큰 변경 나누어 하기','큰 변경을 여러 개로 나누어 한꺼번에 진행합니다.','/batch 모든 화면의 버튼 모양 통일','','사용량이 많이 들 수 있습니다. 계획을 먼저 보고 승인합니다.'],
['workflows','🛤️','묶음 작업 진행 보기','여러 도우미가 함께 하는 작업을 보고, 멈추고, 이어 갑니다.','','',''],
['stop','⏹️','뒤에서 하는 일 멈추기','지금 열어 본 뒤쪽 작업을 멈춥니다. 대화 내용은 남습니다.','','','']]],
['연결',[
['mcp','🔌','외부 도구 연결','다른 서비스와의 연결을 보고 켜거나 끕니다.','','','믿을 수 있는 곳만 연결해 주세요.'],
['plugin','🧱','추가 기능 관리','추가 기능 묶음을 찾아 설치하고 켜거나 끕니다.','/plugin list','',''],
['skills','🎒','쓸 수 있는 기술 보기','Claude가 쓸 수 있는 작업 안내 묶음을 보고 켜거나 끕니다.','','',''],
['chrome','🌐','크롬 연결 설정','Claude in Chrome 연결을 설정합니다.','','',''],
['ide','🖥️','편집기 연결','VS Code 같은 편집기와의 연결 상태를 보고 관리합니다.','','',''],
['install-github-app','🐙','GitHub 앱 설치','저장소에 Claude GitHub 앱을 설치하도록 안내합니다.','','','github.com 저장소에서만 됩니다.'],
['remote-control','📡','다른 기기에서 이어 하기','지금 대화를 claude.ai나 휴대폰에서 이어 할 수 있게 엽니다.','','/rc','Claude 구독이 필요합니다.'],
['teleport','🛸','클라우드 대화 가져오기','클라우드에서 하던 대화를 지금 터미널로 가져옵니다.','','/tp','Claude 구독이 필요합니다.'],
['desktop','💻','데스크톱 앱에서 계속','지금 대화를 데스크톱 앱에서 이어 합니다.','','/app',''],
['mobile','📱','휴대폰 앱 받기','휴대폰 앱을 내려받는 QR 코드를 보여 줍니다.','','/ios, /android',''],
['voice','🎙️','말로 입력하기','목소리로 적는 기능을 켜거나 끕니다.','/voice tap','','Claude 계정이 필요합니다.']]],
['만들기',[
['design','🖼️','화면 예시 만들기','앱 화면, 홍보 페이지, 포스터의 예시를 그립니다.','/design 독서 기록 앱의 첫 화면','','계정에 따라 보이지 않을 수 있습니다.'],
['slides','📽️','발표 자료 만들기','설명을 바탕으로 발표 자료를 만듭니다.','/slides 내 사이트 소개 5장','','계정에 따라 보이지 않을 수 있습니다.'],
['whiteboard','🧑‍🏫','화이트보드 만들기','흐름이나 구조를 판 위에 그려 정리합니다.','/whiteboard 글을 저장하는 순서','','계정에 따라 보이지 않을 수 있습니다.'],
['dataviz','📉','그래프 잘 만들기','자료에 맞는 그래프 모양과 색을 골라 만듭니다.','/dataviz 월별 독서량','',''],
['artifacts','🗃️','만든 결과물 보기','내가 만들었거나 공유받은 결과물을 찾아 엽니다.','','','계정에 따라 보이지 않을 수 있습니다.']]],
['도움말',[
['help','❓','도움말 보기','쓸 수 있는 명령과 사용법을 보여 줍니다.','','','무엇을 쓸지 모를 때 가장 먼저 적어 보세요.'],
['status','🪪','지금 상태 보기','버전, 모델, 계정, 연결 상태를 보여 줍니다.','','',''],
['powerup','🎓','기능 배우기','움직이는 예시로 기능을 하나씩 배웁니다.','','',''],
['insights','🔭','내 사용 습관 보기','이 기기에서 한 작업을 분석해 보고서로 보여 줍니다.','','',''],
['changelog','📰','새 소식 보기','버전마다 바뀐 점을 찾아봅니다.','','/release-notes',''],
['bug','📮','문제 신고','문제를 알립니다. 보내기 전에 함께 보낼 대화 범위를 고릅니다.','','/share','개인정보가 들어 있는지 확인해 주세요.'],
['login','🔑','로그인','Claude Code에 계정으로 들어갑니다.','','',''],
['logout','🚪','로그아웃','지금 계정에서 나갑니다.','','',''],
['exit','👋','끝내기','Claude Code를 닫습니다.','','/quit','']]]];
 const esc=s=>String(s??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const MY=window.archiveMyCmds,MOVE={조사:['deep-research'],계획:['plan','goal','loop','schedule'],디자인:['design','slides','whiteboard','artifacts'],코딩:['diff','run','ship','code-review','security-review','simplify','verify','debug'],데이터:['dataviz'],도움말:['doctor']};
 const to=Object.fromEntries(Object.entries(MOVE).flatMap(([g,L])=>L.map(x=>[x,g]))),CC=P.flatMap(([g,L])=>L.map(([id,i,name,desc,ex,al,tip])=>({key:id,id,i,name,desc,ex,al,tip,g:to[id]||g,on:['cc',...(OA.same[id]?.[0]||'')]})));
 const OC=OA.list.map(([g,w,id,i,name,desc,ex,al,tip])=>({key:'oa-'+id,id,i,name,desc,ex,al,tip,g,on:[...w],oa:true}));
 const ROW1=MY.list.map(x=>x[0]),ROW2=['설정','대화','모델','동시 작업','연결','도움말'],FULL=Object.fromEntries(MY.list.map(x=>[x[0],x[1]]));
 const mine=MY.list.flatMap(([g,,,L])=>L.map(([id,i,name,desc,ex])=>({key:'my-'+id,id,i,name,desc,ex,al:'',tip:'',g,my:true,on:[]})));
 /* 내 명령어와 이름이 같은 기본 명령(같은 명령 포함)과, 그 이름이 있는 프로그램 */
 const CLASH=new Map(CC.flatMap(c=>[[c.id,c],...c.al.split(', ').filter(Boolean).map(a=>[a.slice(1),c])]).concat([['feedback',{name:'제품 의견 보내기'}]]));
 const where=L=>L.map(k=>WN[k]).join(' · '),oaOf=id=>[...(OA.same[id]?.[0]||OC.find(c=>c.id===id)?.on||[])];
 const clash=c=>{if(!c.my)return mine.find(m=>m.id===c.id);const x=CLASH.get(c.id),o=OC.find(k=>k.id===c.id),on=[...(x?['cc']:[]),...oaOf(c.id)];return on.length?{name:(x||o).name,on}:undefined};
 const ALL=[...mine,...CC,...OC],ORDER=[...ROW1,...ROW2],get=k=>ALL.find(c=>c.key===k);
 const cards=L=>`<div class="cd-tg p4">${L.map(c=>`<button type="button" class="cd-tp cm-c" data-cd="cmd" data-v="${c.key}"><b>${c.i} /${c.id}</b><span>${esc(c.name)}</span><small>${esc(c.desc)}</small><i class="cm-w">${c.my?'<em class="cd-t">내 명령어</em>':c.on.map(k=>`<em class="cd-t ${k==='cc'?'g':'cm-o'}">${WN[k]}</em>`).join('')}</i></button>`).join('')}</div>`;
 const define=L=>MY.setup+'\n\n'+L.map(c=>`/${c.id}: ${c.desc}`).join('\n'),setupOf=g=>define(mine.filter(c=>!g||c.g===g));
 /* 찾기: 명령 · 한글 이름 · 설명 · 예문 · 같은 명령. 앞의 /는 있어도 없어도 됨 */
 function list(g,q){const s=String(q||'').trim().toLowerCase().replace(/^\//,''),L=ALL.filter(c=>(!g||c.g===g)&&(!s||[c.id,c.name,c.desc,c.al,c.ex,where(c.on)].join(' ').toLowerCase().includes(s)));
  if(!L.length)return `<p class="cd-none">맞는 명령어가 없습니다.${g?' 「전체」에서 다시 찾아 보세요.':''}</p>`;
  const combo=x=>{const m=!s&&MY.list.find(y=>y[0]===x);return m?`<button type="button" class="cm-two" data-cd="cmd" data-v="two:${x}"><b>함께 쓰기 ${m[4][0]}</b><span>${esc(m[4][1])}</span></button>`:''};
  return (g?[g]:ORDER).map(x=>{const A=L.filter(c=>c.g===x);return A.length?`${g?'':`<h4 class="cd-h">${FULL[x]||x}</h4>`}${cards(A)}${combo(x)}`:''}).join('')}
 const bars=cur=>[['',...ROW1],ROW2].map((R,i)=>`<div class="pt-tabs cd-gt cm-r${i+1}" role="group" aria-label="${i?'프로그램 명령 분류':'단축 명령어 분류'}">${R.map(g=>`<button type="button" data-cd="f" data-v="${g}" class="${cur===g?'on':''}" aria-pressed="${cur===g}">${g||'전체'}</button>`).join('')}</div>`).join('');
 function html(g,q){const L=ALL.filter(c=>!g||c.g===g),m=L.filter(c=>c.my).length,w=MY.list.find(x=>x[0]===g);
  return `${bars(g)}<div class="panel cd-p"><div class="cd-ph"><h3>${g?FULL[g]||g+' 명령어':'단축 명령어'}</h3><em class="cd-t g">${L.length}개</em></div><p class="cd-none">${w?`${esc(w[2])} 씁니다. `:''}${m?'「내 명령어」는 어느 AI 대화에서나, 나머지는 카드에 적힌 프로그램에서 씁니다.':'카드에 적힌 프로그램의 입력칸 맨 앞에 적는 명령입니다.'} 누르면 적는 방법을 보고 복사할 수 있습니다.</p>
   ${m?`<div class="cm-set"><div><b>새 대화에서는 이 문구를 먼저 보내세요</b><small>설정 문구와 ${g?'이 분류의 ':''}내 명령어 뜻 ${m}개가 함께 복사됩니다.</small></div><button type="button" class="btn primary" data-cd="cmd" data-v="setup:${g}">문구 복사</button></div>`:''}
   <div class="pt-bar cd-bar"><input id="cdQ" type="search" autocomplete="off" autocapitalize="off" spellcheck="false" placeholder="명령어 · 하고 싶은 일 검색" aria-label="단축 명령어 검색" value="${esc(q||'')}"></div><div id="cdList">${list(g,q)}</div><p class="cm-src">${m?`내 명령어: ${MY.from}<br>`:''}프로그램 명령은 기기, 요금제, 버전에 따라 보이지 않는 것이 있습니다.<br>Claude Code <a href="${URL_}" target="_blank" rel="noopener noreferrer">공식 목록 ↗</a> · ${SEEN} 확인${OC.length?`<br>OpenAI <a href="${OA.app}" target="_blank" rel="noopener noreferrer">ChatGPT 앱 목록 ↗</a> · <a href="${OA.cli}" target="_blank" rel="noopener noreferrer">Codex 목록 ↗</a> · ${OA.seen} 기준`:''}</p></div>`}
 const line=(t,l)=>`<div class="cm-u"><code>${esc(t)}</code><button type="button" class="btn" data-cm="cpc" data-v="${esc(t)}" aria-label="${l} 복사">복사</button></div>`,H=t=>`<div class="ck-h"><h5>${t}</h5></div>`;
 function sheet(c){const x=clash(c),tip=c.tip||'',o=!c.my&&!c.oa&&OA.same[c.id];
  return `<p class="ck-one">${esc(c.desc)}</p>${c.my?H('이렇게 씁니다')+line(c.ex,'예문')+H('처음 쓰는 대화에서는 뜻도 함께')+line(`/${c.id}: ${c.desc}\n\n${c.ex}`,'뜻과 예문'):H('적는 방법')+line('/'+c.id,'/'+c.id)+(c.ex?H('이렇게도 씁니다')+line(c.ex,'예시'):'')}${c.my?'':H('쓰는 곳')+`<p class="ck-one">${where(c.on)}</p>`}${c.al?H('같은 명령')+`<p class="ck-one">${c.al}</p>`:''}${tip?`<div class="ck-tip"><b>알아 둘 점</b>\n${tip}</div>`:''}${o?`<div class="ck-tip"><b>${where([...o[0]])}에서는</b>\n${o[1]}${c.ex||c.al||tip?' 위에 적은 예시, 같은 명령, 알아 둘 점은 Claude Code 기준입니다.':''}</div>`:''}${x?`<div class="ck-tip"><b>이름이 같은 명령이 있습니다</b>\n${c.my?`${where(x.on)}에서는 내 명령어가 아니라 프로그램의 기본 명령(${esc(x.name)})이 실행됩니다. 그 밖의 AI 대화에서는 내 명령어의 뜻으로 쓸 수 있습니다.`:`내 명령어에도 /${c.id}(${esc(x.name)})가 있습니다. ${where(c.on)}에서는 지금 보는 기본 명령이 실행됩니다.`}</div>`:''}`}
 const two=g=>{const m=MY.list.find(x=>x[0]===g);return m?`${m[4][0]} ${m[4][1]}`:''};
 window.archiveCmds={ROW1,ROW2,ALL,mine,CC,OC,get,list,html,sheet,setupOf,two,clash};
})();
