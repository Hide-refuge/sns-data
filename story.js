/* story-20261218: Story 영역 1단계 — Words(단어 저장소)
   - 「HIDE / WRITING DICTIONARY」 안내서 기준: 8메뉴 · 40분류(31 장르는 공통 필터), 한 단어 = 여러 분류
   - 등록: 1차(표제어·뜻·분류·예문·출처) · 2차(표현 비교) · 3차(다시 찾기 태그) · 관리 정보
     PC는 전체 항목 한 화면, 휴대폰·태블릿은 1차만 기본(펼친 묶음 기억)
   - 검색: 다른 조건끼리는 모두 충족(AND), 같은 조건 안에서는 하나라도(OR)
   - 사전 내용 붙여넣기 → 품사·뜻·한자·예문·비슷한말·관련어 자동 채움(발음·활용·문형【】·화면 버튼 글자는 건너뜀, 발음은 화면에 표시하지 않음), 뜻으로 분류 추천 자동 선택(✨)
   - 사전 바로가기(dict-20261219): 표준국어대사전 · 우리말샘 · 한국어기초사전 검색 결과를 새 탭으로 열고, 확인한 사전·날짜를 기록
   - 기본 분류는 코드에 들어 있고, 이름 변경·숨김·추가한 분류만 기록(wcat)으로 저장 */
(()=>{
 if(window.SCRAP_GUEST_MODE)return;
 const R=()=>window.archiveRecords;
 const esc=s=>String(s??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
 const uid=()=>crypto.randomUUID?.()||Date.now()+'-'+Math.random().toString(36).slice(2);
 const SUP='⁰¹²³⁴⁵⁶⁷⁸⁹';const sup=n=>n?String(n).split('').map(d=>SUP[d]||d).join(''):'';
 const list=s=>String(s||'').split(/[,，、\n]/).map(x=>x.trim()).filter(Boolean);
 /* ── 안내서 분류 ── */
 const CATS={'01':['감정·정서','기쁨, 안도, 그리움, 수치심, 분노, 질투, 상실, 애증'],'02':['심리·내면','욕망, 결핍, 충동, 망설임, 자기합리화, 기억, 결심'],'03':['성격·기질','신중함, 대담함, 완벽주의, 집요함, 관대함, 모순'],'04':['외모·신체','얼굴형, 눈매, 피부, 골격, 체형, 자세, 흉터, 노화'],
  '05':['표정·시선','눈맞춤, 응시, 곁눈질, 회피, 입매, 안색, 미소'],'06':['행동·동작','이동, 자세, 접촉, 조작, 반복, 멈춤, 무의식적 반응'],'07':['언어·화법','음색, 억양, 말버릇, 높임말, 반문, 회유, 침묵'],'08':['인간관계','가족, 동료, 경쟁, 계약, 의존, 신뢰, 배신, 화해'],
  '09':['감각·지각','시각, 청각, 후각, 미각, 촉각, 온도, 압력, 균형'],'10':['분위기·이미지','몽환, 청량, 평온, 장엄, 애상, 음산함, 긴박감'],'11':['색채·빛','색상, 명도, 채도, 투명도, 광원, 반사, 굴절, 그림자'],'12':['소리·음향','자연음, 발소리, 마찰음, 파열음, 울림, 잔향, 정적'],
  '13':['자연·환경','대기, 구름, 강수, 바람, 지형, 수계, 동식물, 재해'],'14':['시간·계절','동틀 녘, 한낮, 황혼, 심야, 계절, 경과, 반복, 정지'],'15':['공간·장소','도시, 골목, 광장, 주거지, 역, 지하, 폐허, 경계'],'16':['건축·구조','외벽, 기둥, 지붕, 창, 문턱, 복도, 계단, 안뜰'],
  '17':['사물·소재','유리, 목재, 금속, 종이, 직물, 무게, 마모, 부식'],'18':['의복·장신구','일상복, 예복, 제복, 장갑, 신발, 장신구, 옷감, 착용감'],'19':['생활·문화','식사, 직업, 여가, 교육, 교통, 예절, 축제, 장례'],'20':['사회·조직','정치, 계급, 법률, 화폐, 군대, 길드, 조직, 금기'],
  '21':['사건·상황','발견, 약속, 분실, 실종, 추적, 폭로, 재회, 귀환'],'22':['갈등·긴장','내적 갈등, 이해 충돌, 딜레마, 대치, 압박, 해소'],'23':['전투·생존','위험 감지, 방어, 회피, 추격, 조난, 탈진, 구조'],'24':['생명·죽음','탄생, 성장, 노화, 질병, 회복, 사별, 애도, 재생'],
  '25':['가치·철학','자유, 정의, 책임, 희생, 용서, 진실, 윤리, 선택'],'26':['추상적 개념','존재, 경계, 순환, 인과, 가능성, 단절, 균형, 역설'],'27':['상징·모티프','천체, 식물, 동물, 거울, 열쇠, 유리, 매듭, 나선'],'28':['판타지·초자연','마법, 정령, 종족, 유물, 저주, 계약, 차원, 영혼'],
  '29':['과학·미래','우주, 행성, 에너지, 인공지능, 로봇, 가상현실, 데이터'],'30':['신화·종교','창세, 신격, 신전, 의식, 제물, 예언, 금기, 사후세계'],'32':['문체·수사법','간결체, 만연체, 직유, 은유, 반복, 대조, 도치, 시점'],
  '33':['의성어·의태어','발소리, 마찰, 충돌, 낙하, 흔들림, 반짝임, 반복'],'34':['순우리말·고어','고유어, 옛말, 방언, 시대어, 비교용 한자어, 관용구'],'35':['유의어·반의어','비슷한 뜻, 반대 뜻, 강도 차이, 말투, 결합 표현'],'36':['서사·플롯','발단, 전환점, 복선, 회수, 반전, 절정, 결말, 여운'],
  '37':['명칭·작명','인명, 별칭, 지명, 국가명, 단체명, 유물명, 작품명'],'38':['창작 조어','합성어, 변형어, 가상 언어, 고유명사, 설정어'],'39':['문장·표현 수집','첫 문장, 대사, 독백, 풍경, 전환, 비유, 마지막 문장'],'40':['영감·키워드','연상, 조합, 가정, 역발상, 질문, 이미지, 인물, 사건'],'41':['외래어','영어·외국어 원어, 다듬은 말, 본말·준말, 외래 의성어·의태어']};
 const MENUS=[['wm-1','인물','👤',['01','02','03','04','05','06','07','08']],['wm-2','묘사','🎨',['09','10','11','12']],['wm-3','배경','🏞️',['13','14','15','16','17','18','19','20']],['wm-4','사건','⚡',['21','22','23','24','36']],
  ['wm-5','세계관','🌌',['25','26','27','28','29','30']],['wm-6','어휘','📚',['34','35','41']],['wm-7','표현','✒️',['32','33','39']],['wm-8','창작','💡',['37','38','40']]];
 const BUILTIN=[];MENUS.forEach(([id,name,icon,nos],mi)=>{BUILTIN.push({id,name,icon,parentId:'',order:mi,hint:nos.map(n=>CATS[n][0]).join(' · '),builtin:true});
  nos.forEach((n,i)=>BUILTIN.push({id:'wc-'+n,name:CATS[n][0],no:n,parentId:id,order:i,hint:CATS[n][1],builtin:true}))});
 /* 태그 묶음 */
 const POS=['명사','동사','형용사','부사','의성어·의태어','관용구','기타'];
 const G={genre:['장르',['일상','로맨스','판타지','사극','추리','공포','SF','모험']],mood:['분위기',['몽환적','청량','평온','장엄','애상','음산함','긴박감']],feel:['어감',['맑음','묵직함','부드러움','날카로움','따뜻함','서늘함']],
  dir:['감정 방향',['긍정','부정','양가','중립']],style:['문체',['간결체','만연체','서정','긴박','구어체','문어체']]};
 /* 사전 바로가기(API 없이 새 탭에서 검색 결과 열기) */
 const DICTS=[['stdict','표준국어대사전',q=>'https://stdict.korean.go.kr/search/searchResult.do?searchKeyword='+encodeURIComponent(q)],
  ['opendict','우리말샘',q=>'https://opendict.korean.go.kr/search/searchResult?query='+encodeURIComponent(q)],
  ['krdict','한국어기초사전',q=>'https://krdict.korean.go.kr/kor/dicSearch/search?mainSearchWord='+encodeURIComponent(q)]];
 const today=()=>{const d=new Date();return `${d.getFullYear()}-${String(d.getMonth()+1).padStart(2,'0')}-${String(d.getDate()).padStart(2,'0')}`};
 const dictLinks=(term,cls='')=>`<div class="wdict ${cls}"><span>사전에서 찾기</span>${DICTS.map(([k,n,u])=>`<a class="wdict-a" href="${term?esc(u(term)):'#'}" target="_blank" rel="noopener noreferrer" data-dict="${k}" ${term?'':'aria-disabled="true"'}>${n} ↗</a>`).join('')}</div>`;
 const dictName=k=>k==='wiktionary'?'Wiktionary':DICTS.find(d=>d[0]===k)?.[1]||k;
 /* ── 사전 내용 붙여넣기 → 자동 정리 (표준국어대사전 화면 복사 형식 기준) ── */
 const POSMAP={'명사':'명사','대명사':'명사','수사':'명사','의존 명사':'명사','동사':'동사','보조 동사':'동사','형용사':'형용사','보조 형용사':'형용사','부사':'부사','감탄사':'기타','관형사':'기타','조사':'기타','어미':'기타','접사':'기타'};
 /* loancat-20261223: 외래어 — 다듬은 말(‘○○’으로 순화) · 본말(‘○○’을 줄여 이르는 말) */
 const LQ='[‘\'"“]',LQE='[’\'"”]';
 const quotedW=t=>[...String(t).matchAll(new RegExp(LQ+'([^’\'"”]{1,30})'+LQE,'g'))].map(m=>bare(m[1])).filter(Boolean);
 const pureFrom=d=>[...String(d).matchAll(new RegExp('((?:'+LQ+'[^’\'"”]{1,30}'+LQE+'\\s*(?:,|또는|이나|나|과|와)?\\s*)+)(?:으)?로\\s*(?:순화|다듬)','g'))].flatMap(m=>quotedW(m[1]));
 const fullFrom=d=>[...String(d).matchAll(new RegExp(LQ+'([^’\'"”]{1,30})'+LQE+'\\s*(?:(?:을|를)\\s*(?:줄여|일상적으로|흔히|속되게)\\s*이르는\\s*말|의\\s*준말)','g'))].map(m=>bare(m[1])).filter(Boolean);
 const isForeignO=o=>/[A-Za-zÀ-ÿ\u0400-\u04FF\u3040-\u30FF]|←/.test(String(o||''));
 const cleanO=t=>String(t||'').replace(/\s*[\[［]?\s*원어\s*보기\s*[\]］]?/g,'').trim();
 const bare=t=>String(t||'').replace(/\([^)]*\)/g,'').replace(/[-^]/g,'').replace(/\d+$/,'').trim();
 function parseDict(text){
  /* 화면 버튼·안내 글자, 글머리표(◆ 등)는 건너뜀 · 발음·활용은 채우지 않음 · 문형【…】은 뜻에서 뺌 */
  const NOISE=/^(사전 내려받기|목록으로 보기|내용으로 보기|확대하기|축소하기|인쇄하기|내 단어장|내가 살펴본 단어|일러두기|도움말|국립국어원 발음 듣기|발음 듣기|편집 이력|편집 이력 보기|공유하기|오류 신고)$/;
  const lines=String(text||'').split(/\r?\n/).map(l=>cleanO(l.replace(/\u00a0/g,' ')).replace(/^[◆◇•·▪■□○●*-]+\s*/,'').trim()).filter(l=>l&&!/^\[설명/.test(l)&&!NOISE.test(l)&&!/정보를 보완하시려면/.test(l));
  const pat=t=>String(t||'').replace(/^(\s*【[^】]*】)+\s*/,'').trim();
  const out={term:'',no:'',origin:'',pos:'',senses:[],syn:[],ant:[],rel:[],pure:[]};let cur=null,stop=false;
  let gpos='';const sense=()=>{cur={def:'',ex:[],pos:gpos};out.senses.push(cur);return cur};
  const head=/^([가-힣ㆍ\-\^ ]+?)(\d*)\s*(?:\(([^)]+)\))?\s*$/;
  lines.forEach((l,i)=>{let m;
   if(i===0&&(m=head.exec(l))){out.term=bare(m[1]);out.no=m[2]||'';out.origin=m[3]||'';return}
   if((m=/^(?:부표제어|주표제어)\s*(.+)$/.exec(l))){list(m[1]).forEach(x=>{const b=bare(x);if(b)out.rel.push(b)});return}
   if((m=/^「(참고 어휘|비슷한말|반대말|높임말|낮춤말|본말|준말|센말|여린말|큰말|작은말)」\s*(.+)$/.exec(l))){const arr=m[1]==='비슷한말'?out.syn:m[1]==='반대말'?out.ant:out.rel;list(m[2]).forEach(x=>{const b=bare(x);if(b)arr.push(b)});return}
   if(/^발음(\s|\[|$)/.test(l)||/^\[[^\]]*\]?$/.test(l)||l===']')return;
   if(/^(활용|관용구|속담|어원|규범 정보|역사 정보|다중 매체)/.test(l)){stop=true;return}
   if(/^(【[^】]*】\s*)+$/.test(l))return;
   if((m=/^「[ⅠⅡⅢⅣⅤⅥⅦⅧⅨⅩ]+」\s*(.*)$/.exec(l))){stop=false;cur=null;l=m[1];if(!l)return}
   if((m=/^「([가-힣 ]+)」\s*(.*)$/.exec(l))&&POSMAP[m[1]]){gpos=POSMAP[m[1]];if(!out.pos)out.pos=gpos;stop=false;cur=null;l=pat(m[2]);if(!l)return}
   if((m=/^「(\d+)」\s*(.*)$/.exec(l))){stop=false;sense();l=pat(m[2]);if(!l)return}
   if(stop)return;
   if(!cur)sense();
   if(!cur.def){cur.def=pat(l);return}
   const sm=/^(.*?)\s*≪([^≫]+)≫\s*$/.exec(l);cur.ex.push(sm?{t:sm[1],src:sm[2]}:{t:l,src:''})});
  out.senses=out.senses.filter(x=>x.def);out.senses.forEach(x=>{x.pure=pureFrom(x.def);x.full=fullFrom(x.def);out.pure.push(...x.pure);out.rel.push(...x.full)});out.pure=[...new Set(out.pure)].filter(x=>x!==out.term);out.syn=[...new Set(out.syn)];out.rel=[...new Set(out.rel)].filter(x=>x&&x!==out.term);out.ant=[...new Set(out.ant)];return out}
 /* 분류 추천: 뜻의 단서어 + 품사 + 이미 저장한 비슷한말·관련어의 분류 */
 const CUE=[['01',/마음|감정|기쁘|기쁨|슬프|슬픔|화가|화를|분노|노여|두려|무서|불안|걱정|초조|실망|서운|그리|외로|부끄|수치|질투|미워|미움|사랑|설레|안도|괴로|섭섭|억울|짜증|즐거|상함|상하다/,2],['02',/생각|희망|바라|욕망|욕구|결심|망설|의지|기억|충동|각오|뜻대로|기대|의심|고민/,1],['03',/성격|성질|기질|성품|됨됨이|고집|너그럽|대담|신중/,1],
  ['04',/얼굴|몸|신체|체격|피부|눈썹|입술|손가락|생김새/,1],['05',/표정|눈빛|눈길|시선|바라보|쳐다|노려|미소|찡그/,1],['06',/움직|동작|걷|뛰|달리|붙잡|던지|앉|일어서|행동/,1],['07',/말하|말을|말투|목소리|대답|속삭|외치|중얼|어조/,1],['08',/사이|관계|친구|가족|부모|형제|동료|이웃|사귀|배신|화해/,1],
  ['09',/냄새|맛이|촉감|감각|온도|차갑|찬 |뜨겁|따뜻|시원|부드럽|거칠|어렴풋|희미|흐릿|들리|보이|느낌이 있/,1],['10',/분위기|기운|고요|쓸쓸|아늑|음산|으스스|아련|몽롱/,1],['11',/빛|색깔|밝|어둡|그림자|반짝|눈부/,1],['12',/소리|울림|메아리|시끄럽/,1],['13',/날씨|기온|바람|구름|하늘|바다|숲|들판|비가|눈이 /,1],['14',/시간|무렵|계절|아침|저녁|새벽|해가 질/,1],
  ['15',/장소|골목|마을|도시|거리/,1],['16',/건물|지붕|계단|마루|창문/,1],['17',/물건|도구|그릇|종이|유리/,1],['18',/옷|신발|모자|장신구/,1],['19',/음식|풍습|관습|예절|명절|잔치|장례|혼례/,1],['20',/나라|국가|법률|조직|단체|계급|벼슬/,1],['21',/사건|상황|형편|처지/,1],['22',/다툼|갈등|맞서|대립|긴장/,1],['23',/싸움|전쟁|전투|공격|방어/,1],['24',/죽음|죽다|태어|목숨|생명|질병|늙/,1],['34',/옛말|방언|사투리/,2]];
 /* catrec-20261221: 분류 점수 매기기 — 뜻 · 표제어 · 예문 · 비슷한말/관련어 · 사전 전문 분야를 모두 보고 계산
    - 각 분류의 설명 낱말(CATS의 두 번째 칸)도 단서로 사용
    - 가장 맞는 1~2개는 자동 선택, 그다음 후보 3개는 '✨ 추천' 칩 */
 const CUE2=[['01',/웃음|울음|눈물|한숨|흐뭇|서글|애틋|원망|후회|부럽|반가|그립|싫어|좋아하/],['02',/마음먹|다짐|욕심|소망|갈망|집착|망각|회상|떠올|상상|착각|깨달/],['03',/착하|악하|게으르|부지런|성실|교활|비겁|용감|겸손|거만|소심|까다롭|느긋|어질|슬기|현명|지혜|총명|영리|똑똑|어리석|미련하|우직|온화|온순|다정|냉정|침착|경솔|교만|정직|강직|의젓|점잖|소탈|인자|인색|후하|야무지|당차|무던|변덕|덤벙|꼼꼼|사려/],
  ['04',/머리카락|키가|살갗|뼈대|허리|어깨|이마|턱|체형|흉터/],['05',/눈살|눈초리|흘겨|쏘아보|웃음을 짓|낯빛|안색|입꼬리/],['06',/붙잡|움켜|쥐다|넘어지|구부리|휘두르|돌아서|다가가|물러나|밀치/],
  ['07',/이야기|부르짖|묻다|여쭈|타이르|꾸짖|칭찬|변명|사과하|사죄|빎|빌다|부탁|약속|대꾸|농담|높임/],['08',/사람|상대|서로|우정|짝|연인|혼인|은혜|원수|잘못|용서|사죄|인정하|신뢰|의지하|도와|돕다/],
  ['09',/감각|맛이|향기|아프|저리|간지럽|쓰라|매끄럽|축축|보드랍|따갑/],['10',/평화|적막|활기|생기|을씨년|화사|침울/],['11',/붉|푸르|하얗|까맣|색깔|빛깔|광채|햇살|불빛/],['12',/노래|울리|두드리|삐걱|쨍그|딸랑|음악|악기/],
  ['13',/바다|하늘|구름|비가|눈이|꽃|나무|짐승|벌레|동물|식물|열매|흙|땅|태양|달빛|별빛|산과|강물|냇물/],['14',/해마다|봄|여름|가을|겨울|오늘|어제|내일|한밤|대낮|무렵|동안/],['15',/장소|동네|마을|골목|광장|들판|공간/],['16',/건물|집채|벽|기둥|대문|담장|다리|탑/],
  ['17',/물건|도구|기구|연장|그릇|상자|칼|끈|나무로 만든|쇠붙이/],['18',/입는|두르|저고리|치마|바지|허리띠|반지|목걸이|비녀/],['19',/먹는|마시|요리|밥|떡|직업|놀이|공부|학교|시장|장사|제사|잔치/],['20',/임금|왕|백성|관리|벼슬|세금|재물|법률|죄|군사|정치|회사|나라의/],
  ['21',/일이 일어|사고|우연|잃어|찾아내|만나|헤어지|돌아오|떠나|드러나/],['22',/어긋|충돌|미워하|원망|오해|다투|시비/],['23',/칼싸움|무기|적군|지키|피하|쫓|도망|살아남/],['24',/낳|자라|질병|앓|낫다|죽|삶|목숨|장례/],
  ['25',/옳|그르|정의|도리|양심|책임|자유|희생|진실|거짓|윤리|선택|용서/],['26',/개념|존재|본질|원리|까닭|결과|가능성|무한/],['28',/귀신|도깨비|요괴|마법|주술|저주|신령|혼령|영혼/],['29',/과학|기계|전기|컴퓨터|로봇|우주|행성|실험/],['30',/하느님|하나님|부처|신령|제사|기도|무당|굿|종교|교회|사찰|예언/],
  ['32',/비유|표현|문장|수사/],['36',/줄거리|결말|복선|반전/]];
 /* 사전 전문 분야(「식물」 등) → 분류 */
 const CATMAP=[[/동물|식물|생명|지리|지구|해양|천문|기상|자연/,'13'],[/건설|건축/,'16'],[/복식|공예|의복/,'18'],[/음악|소리/,'12'],[/미술|사진|색/,'11'],[/법률|정치|경제|행정|사회|역사|경영|무역/,'20'],
  [/군사|무기/,'23'],[/의학|약학|보건|한의/,'24'],[/종교|불교|가톨릭|기독교|천주교|민속|신화/,'30'],[/심리/,'02'],[/언어|국어|문법/,'07'],[/문학|연기|영상|매체/,'32'],[/교육|체육|음식|교통|복지|농업|임업|수산|가사|생활|취미|오락/,'19'],
  [/물리|화학|정보|통신|기계|전기|전자|공업|컴퓨터/,'29'],[/철학|윤리|논리/,'25'],[/수학|추상/,'26'],[/광업|재료|금속/,'17'],[/인명|지명|고유/,'37'],[/옛말|북한|방언/,'34']];
 const HINTRE=Object.fromEntries(Object.entries(CATS).map(([n,[,h]])=>[n,new RegExp(String(h).split(/\s*,\s*/).map(x=>x.replace(/[.*+?^${}()|[\]\\]/g,'')).filter(x=>x.length>1).join('|')||'^$')]));
  /* loancat: 소리·동작을 흉내 낸 영어 낱말(원어) */
 const ONO_EN=/^(knock|click|clack|clap|tick|tock|ticktock|bang|boom|pop|buzz|beep|honk|ding|dingdong|dong|ring|splash|crash|crack|zip|zap|whoosh|swish|thud|bump|hiccup|sniff|cuckoo|meow|bowwow|oink|tictoc|tap|rap|knockknock|hum|chirp|purr|smack|slam|snap)$/;
 /* dictcat3: 빛·색과 상관없는 관용 표현은 점수 전에 바꿔 읽음 (예: 사리에 밝다 → 슬기, 귀가 밝다 → 감각) */
 const IDIOM=[[/(사리|물정|이치|세상일|세상|셈|잇속|경우|시세|법|글|길|지리|앞일)\S{0,2}\s*(밝|어둡)/g,'슬기 '],[/(눈|귀)[이가]?\s*(밝|어둡)/g,'감각 '],[/(얼굴|표정|낯빛|안색)[이가]?\s*(밝|어둡)/g,'표정 '],[/(마음|기분|성격)[이가]?\s*(밝|어둡)/g,'마음 '],[/(사물|물질|물체|현상|대상)(의|이나|과|와)?\s*성질/g,'$1 속성']];
 /* abscat-20261222: 추상적 개념(26) 단서 — 강한 단서는 1점, 일반 뜻풀이에 흔한 약한 단서는 0.5점
    · 강한 단서 하나 또는 약한 단서 둘이면 자동 선택, 약한 단서 하나뿐이면 추천 칩 */
 const ABS_STRONG=/핵심|중심이 되|중심을 이루|본질|근본|근원|요점|요지|골자|개념|원리|이치|법칙|원칙|추상|관념|의의|가치 있|정체성|실체|속성|특성|특징|구조|체계|요소|요인|본바탕/;
 const ABS_WEAK=/현상|영역|한도|한정|분야|측면|정도|중심|바탕|기초|기본|상태|성질|방법|방식|수단|과정|단계|기준|조건|범위|한계|차이|변화|관계|원인|까닭|결과|효과|영향|목적|의미|형태|모양새|경우|사물|대상|전체|일부/;
 const deId=t=>IDIOM.reduce((a,[re,to])=>a.replace(re,to),String(t||''));
 function rankCats(w,extra={}){const sc={};w={...w,meaning:deId(w.meaning),example:deId(w.example)};extra={...extra,ex:(extra.ex||[]).map(deId)};const add=(n,v)=>{sc['wc-'+n]=(sc['wc-'+n]||0)+v};
  const cnt=(t,re)=>{if(!t)return 0;const m=String(t).match(new RegExp(re.source,'g'));return m?m.length:0};
  const main=[w.meaning,w.term].join(' '),mean=w.meaning||'',sub=w.example||(extra.ex||[])[0]||'',words=[...(w.syn||[]),...(w.rel||[]),...(w.ant||[])].join(' ');
  CUE.forEach(([n,re,wt])=>{add(n,cnt(main,re)*wt+cnt(sub,re)*wt*.3)});
  CUE2.forEach(([n,re])=>{add(n,cnt(mean,re)*.8+cnt(w.term,re)*.8+cnt(sub,re)*.2+cnt(words,re)*.4)});
  Object.entries(HINTRE).forEach(([n,re])=>{add(n,cnt(mean,re)*1.5+cnt(sub,re)*.3+cnt(words,re)*.5)});
  {const cs=(t,re)=>cnt(t,re);add('26',Math.min(2,cs(mean,ABS_STRONG))*1+Math.min(2,cs(mean,ABS_WEAK))*.5+cs(w.term,ABS_STRONG)*.8+(cs(w.term,ABS_STRONG)?0:cs(w.term,ABS_WEAK))*.6)}
  (extra.cats||[]).forEach(c=>CATMAP.forEach(([re,n])=>{if(re.test(c))add(n,3)}));
  if(w.pos==='의성어·의태어'||(w.pos==='부사'&&/모양|소리/.test(w.meaning||'')))add('33',3);
  /* loancat: 외래어 — 원어가 영어 등 외국 글자이거나 다듬은 말이 있으면 41, 그중 소리·동작을 흉내 낸 말은 33도 */
  {const foreign=isForeignO(w.origin)||(extra.lang&&!/한자|고유어|혼종/.test(extra.lang))||(w.pure||[]).length>0;
   if(foreign){add('41',/[가-힣\u4E00-\u9FFF]/.test(String(w.origin||''))?1.5:3);const o=String(w.origin||'').toLowerCase().replace(/[^a-z]/g,'');
    if(ONO_EN.test(o)||/소리|흉내|두드리|두드려|딸깍|찰칵|똑딱|울리는|울림/.test(mean))add('33',2)}}
  if(w.pos==='관용구')add('39',.6);
  [...(w.syn||[]),...(w.rel||[])].forEach(t=>cache.words.filter(x=>x.term===t&&x.id!==w.id).forEach(x=>(x.cats||[]).forEach(c=>sc[c]=(sc[c]||0)+2)));
  /* 단서가 하나도 없을 때만 품사로 약한 후보(칩 전용) */
  if(!Object.values(sc).some(v=>v>0)){if(w.pos==='동사')add('06',.3);else if(w.pos==='형용사'){add('09',.3);add('01',.2)}else if(w.pos==='명사'){add('17',.2);add('21',.1)}}
  return Object.entries(sc).filter(([id,v])=>v>0&&cat(id)).sort((a,b)=>b[1]-a[1])}
 /* langcat-20270101: 중국어 · 일본어 · 영어 단어의 자동 분류 — 분류는 한국어와 같은 것을 함께 씀
   - 한국어 뜻(한국어기초사전): 한국어와 같은 점수 계산, 외래어(41) 단서는 쓰지 않음
   - 영어 뜻(Wiktionary): 아래 영어 단서 낱말로 계산. 맞는 단서가 없으면 분류하지 않음(잘못 넣지 않음) */
 const EN_CUE={'01':'happy happiness joy joyful sad sadness sorrow sorrowful anger angry rage fury fear afraid scared terror love affection hate hatred jealous jealousy envy lonely loneliness lonesome longing nostalgia shame ashamed embarrassed embarrassment regret grief delight pleasure anxious anxiety worry worried despair excitement excited emotion feeling miss disappointed disappointment melancholy content satisfied',
  '02':'think thought desire wish want hope mind memory remember recall forget decide decision intention intend consider imagine imagination doubt believe belief dream consciousness hesitate willpower ambition psychology expect',
  '03':'personality temperament honest honesty diligent lazy laziness brave bravery courageous cowardly generous selfish stubborn gentle patient patience humble modest arrogant wise clever intelligent smart foolish stupid cautious careful shy cruel friendly polite',
  '04':'body face hair skin eye nose ear mouth lip tooth hand finger arm leg foot knee head forehead neck shoulder chest back waist bone beard slender wrinkle scar physique appearance beautiful handsome pretty',
  '05':'smile smiling frown gaze stare glance glare wink grin expression countenance look',
  '06':'walk run jump sit stand grab grasp hold throw push pull climb kick hit move movement motion turn carry lift crawl bend lie step action act gesture',
  '07':'say speak speech talk tell word language voice answer whisper shout conversation reply murmur chat pronounce pronunciation greet greeting ask',
  '08':'friend friendship family father mother brother sister son daughter parent husband wife lover marriage marry married relationship colleague companion neighbor neighbour betray betrayal relative child couple partner acquaintance reconcile promise agreement contract',
  '09':'taste tasty delicious sweet bitter sour salty spicy smell fragrance fragrant scent odor odour hot cold warm cool soft hard rough smooth touch hear sensation sense pain painful hurt itchy',
  '10':'atmosphere quiet calm tranquil peaceful gloomy desolate serene serenity mysterious dreamy lively silent cozy cosy solemn dreary mood ambience',
  '11':'color colour colored coloured red blue green yellow white black purple pink brown gray grey light bright brightness dark darkness shadow shine shining glow sparkle sparkling radiance brilliant',
  '12':'sound noise noisy music musical song echo melody sing instrument loud tone rhythm',
  '13':'nature natural tree flower plant animal bird fish insect cat dog horse mountain hill river sea ocean lake forest sky cloud cloudy rain snow wind star moon sun weather grass leaf earth genus species blossom fruit stone storm island wave mammal climate ice sunset sunrise',
  '14':'time day night morning evening afternoon noon midnight dawn dusk twilight season springtime summer autumn winter year month week hour minute today tomorrow yesterday period moment era century eternity eternal',
  '15':'place city town village street road alley region station location district harbor harbour airport neighborhood park square field',
  '16':'building house wall roof door window room stairs staircase gate tower bridge floor palace pillar corridor hallway architecture castle',
  '17':'tool paper glass wood wooden metal iron steel cloth fabric box knife bottle cup table chair object container pen rope thread utensil key mirror lamp umbrella',
  '18':'clothes clothing garment dress shirt skirt trousers pants coat shoe hat cap jewelry jewellery necklace glove sleeve scarf kimono costume uniform',
  '19':'eat food drink cook cooking meal dish rice bread tea coffee alcohol school study learn teach education work job occupation travel trip sport game festival custom student teacher holiday vacation shop shopping breakfast lunch dinner restaurant',
  '20':'government law legal king queen emperor monarch nation politics political money army military company organization organisation society social tax trade economy economic citizen police court',
  '21':'event accident incident discover discovery find lose lost meet meeting encounter happen occur occurrence arrive disappear coincidence opportunity situation',
  '22':'conflict quarrel argue argument dispute oppose opposition tension dilemma rival rivalry disagreement confrontation',
  '23':'fight fighting war battle combat attack defend defense weapon sword gun enemy escape survive survival danger dangerous soldier chase warrior',
  '24':'life live alive born birth die death dead disease illness sick heal recover recovery funeral aging ageing corpse doctor medicine medical hospital',
  '25':'freedom liberty justice truth virtue responsibility moral morality ethics ethical sacrifice forgive forgiveness peace value fairness duty',
  '26':'concept existence exist essence principle cause result possibility possible abstract infinite infinity boundary balance contradiction paradox causality',
  '27':'symbol symbolic symbolize emblem motif','28':'magic magical ghost demon monster dragon fairy witch wizard curse spell supernatural phantom goblin soul',
  '29':'science scientific scientist computer robot electric electricity electronic planet universe energy data machine software physics chemistry internet technology spacecraft astronomy',
  '30':'god goddess deity religion religious buddhist buddhism christian christianity shinto taoism temple shrine church prayer pray myth mythology ritual sacred holy prophet heaven hell monk priest',
  '32':'metaphor simile rhetoric rhetorical literary poem poetry literature prose','33':'onomatopoeia onomatopoeic imitating mimetic ideophone','34':'archaic obsolete dialectal','36':'plot climax narrative storyline','37':'surname toponym','39':'proverb saying idiom chengyu quotation'};
 const EN_RE=Object.entries(EN_CUE).map(([n,t])=>[n,new RegExp('\\b(?:'+t.split(' ').join('|')+')(?:s|es|ed|ing)?\\b','g')]);
 const HANGUL=/[가-힣]/;
 function rankForeign(w){const sc={},m=String(w.meaning||''),h=/^([가-힣][가-힣 ]{0,29}) — /.exec(m),body=h?m.slice(h[0].length):m;
  if(HANGUL.test(m))rankCats({id:w.id,term:h?h[1]:'',meaning:body,pos:w.pos,syn:[],ant:[],pure:[],rel:h?[h[1]]:[]}).forEach(([id,v])=>{sc[id]=(sc[id]||0)+v});
  /* 뜻마다 앞쪽 낱말일수록 그 단어의 핵심이므로 더 높게 셈 */
  body.toLowerCase().replace(/\b(in the (face|light|eyes|name|hands) of|(kind|sort|type|body) of|at (the )?hand|on the other hand)\b/g,' ').split(/\n|;/).forEach(line=>{const t=line.replace(/^\s*\d+\.\s*/,''),core=t.replace(/\([^)]*\)/g,' ').trim().split(/\s+/).slice(0,5).join(' ');
   EN_RE.forEach(([n,re])=>{const a=new Set(t.match(re)||[]).size,b=new Set(core.match(re)||[]).size;if(a)sc['wc-'+n]=(sc['wc-'+n]||0)+Math.min(2,a)*.5+Math.min(2,b)*.7})});
  /* 영어 단어는 표제어 자체가 가장 확실한 단서 */
  if(w.lang==='en'){const t=String(w.term||'').toLowerCase();EN_RE.forEach(([n,re])=>{if(t.match(re))sc['wc-'+n]=(sc['wc-'+n]||0)+2.5})}
  return Object.entries(sc).filter(([id])=>cat(id)).sort((a,b)=>b[1]-a[1])}
 const rankOf=(w,ex)=>langOf(w)==='ko'?rankCats(w,ex):rankForeign(w);
 function recommendCats(w,extra){const top=rankOf(w,extra).filter(x=>x[1]>=1);if(!top.length)return [];
  return top.filter((x,i)=>i===0||(i<2&&x[1]>=top[0][1]*.4)).map(x=>x[0])}
 const SRC=[['own','직접 작성'],['book','책'],['web','웹'],['dict','사전']];
 const SRC_PH={own:'메모 (선택)',book:'저자 · 제목 · 쪽수',web:'문서명 · 주소 · 확인일',dict:'사전 이름 · 확인일'};
 /* ── 데이터 ── */
 let cache={words:[],cats:[],recs:[]};
 async function load(){const all=await R().all();const ov=all.filter(r=>r.type==='wcat');const map=new Map(BUILTIN.map(c=>[c.id,{...c}]));
  ov.forEach(o=>{map.set(o.id,{...(map.get(o.id)||{}),...o})});
  cache={words:all.filter(r=>r.type==='word'),cats:[...map.values()].filter(c=>!c.hidden).sort((a,b)=>(a.order??99)-(b.order??99)||String(a.name).localeCompare(String(b.name))),recs:all.filter(r=>['memo','idea','diary'].includes(r.type))};return cache}
 /* dictpage-20261227: 언어 — 단어의 lang이 없으면 한국어. 기존 분류는 모두 한국어 안에 보여 줌(저장된 자료는 바꾸지 않음) */
 const LANGS=[['ko','KO','한국어'],['zh','CN','중국어'],['ja','JP','일본어'],['en','EN','영어']];
 /* langcat-20270101: 분류는 네 언어가 함께 쓰고, 화면 주소만 'zh.wc-01'처럼 언어를 앞에 붙임(한국어는 예전 주소 그대로) */
 const catKey=(l,id)=>l==='ko'?id:l+'.'+id,parseCat=s=>{const m=/^(zh|ja|en)\.(.+)$/.exec(String(s||''));return m?{lang:m[1],id:m[2]}:{lang:'ko',id:String(s||'')}};
 const langOf=w=>LANGS.some(l=>l[0]===w?.lang)?w.lang:'ko',langName=k=>LANGS.find(l=>l[0]===k)?.[2]||'한국어';
 const cat=id=>cache.cats.find(c=>c.id===id);
 const hasCat=w=>(w.cats||[]).some(id=>cat(id)); /* 화면에 보이는 분류가 하나라도 있는지 */
 const menus=()=>cache.cats.filter(c=>!c.parentId);
 const kids=id=>cache.cats.filter(c=>c.parentId===id);
 const inCat=(w,c)=>{const ids=w.cats||[];if(ids.includes(c.id))return true;return !c.parentId&&ids.some(x=>cat(x)?.parentId===c.id)};
 const catLabel=c=>c?(c.no?c.no+' ':'')+c.name:'';
 const usage=w=>{const t=String(w.term||'').trim();if(!t)return 0;let n=0;for(const r of cache.recs){const s=String(r.text||'');let i=s.indexOf(t);while(i>-1){n++;i=s.indexOf(t,i+t.length)}}return n};
 function toast(t){let el=document.getElementById('planToast');if(!el){el=document.createElement('div');el.id='planToast';el.className='plan-toast';el.setAttribute('aria-live','polite');document.body.append(el)}
  el.textContent=t;el.classList.add('show');clearTimeout(el._t);el._t=setTimeout(()=>el.classList.remove('show'),2600)}
 const refresh=()=>window.archiveRefresh?.();
 /* ── 검색 · 조건 ── */
 const ui={q:'',f:{genre:new Set(),mood:new Set(),feel:new Set(),dir:new Set(),style:new Set(),pos:new Set(),lvl:new Set(),fav:new Set()},open:false};
 const FG=[['genre','장르 (공통)'],['mood','분위기'],['feel','어감'],['dir','감정 방향'],['lvl','감정 강도'],['pos','품사'],['style','문체'],['fav','표시']];
 const fCount=()=>Object.values(ui.f).reduce((a,s)=>a+s.size,0);
 const fval=(w,g)=>g==='pos'?[w.pos]:g==='lvl'?[String(w.intensity||'')]:g==='fav'?[w.fav?'즐겨찾기':'',w.importance===3?'중요':'']:(w[g]||[]);
 function match(w,q){if(q){const hay=[w.term,w.reading,w.origin,w.meaning,w.example,w.cexample,w.sub,w.alias,(w.syn||[]).join(' '),(w.pure||[]).join(' '),(w.ant||[]).join(' '),(w.rel||[]).join(' '),(w.assoc||[]).join(' '),(w.situ||[]).join(' ')].join(' ').toLowerCase();if(!q.toLowerCase().split(/\s+/).every(t=>hay.includes(t)))return false}
  for(const [g,s] of Object.entries(ui.f)){if(!s.size)continue;const v=fval(w,g);if(![...s].some(x=>v.includes(x)))return false}return true}
 const sortW=l=>l.sort((a,b)=>String(a.term).localeCompare(String(b.term),'ko')||(a.sense||0)-(b.sense||0));
 function filterPanel(){const opts=g=>g==='pos'?POS:g==='lvl'?['1','2','3','4','5']:g==='fav'?['즐겨찾기','중요']:[...new Set([...(G[g]?.[1]||[]),...cache.words.flatMap(w=>w[g]||[])])];
  return `<details class="wfilters panel" ${ui.open?'open':''}><summary>조건으로 찾기 ${fCount()?`<b>${fCount()}</b>`:''}<span class="wf-rule">다른 조건은 모두 충족 · 같은 조건은 하나라도</span></summary>
   ${FG.map(([g,n])=>`<div class="wf-g"><span>${n}</span><div class="plan-chips">${opts(g).map(o=>`<button type="button" data-wf="${g}" data-v="${esc(o)}" class="${ui.f[g].has(o)?'on':''}">${g==='lvl'?'강도 '+o:esc(o)}</button>`).join('')}</div></div>`).join('')}
   ${fCount()?'<button type="button" class="btn" data-wf-clear>조건 지우기</button>':''}</details>`}
 const lvlDots=n=>n?`<span class="wlvl" aria-label="감정 강도 ${n}">${'●'.repeat(n)}${'○'.repeat(5-n)}</span>`:'';
 const wordRow=w=>`<button type="button" class="area-row wrow" data-word-open="${esc(w.id)}"><span class="area-row-t">${w.fav?'★ ':''}<b>${esc(w.term)}${sup(w.sense)}</b>${w.pos?` <em>${esc(w.pos)}</em>`:''}${langOf(w)!=='ko'?`<span class="wrow-l">${LANGS.find(l=>l[0]===langOf(w))[1]}</span>`:''} ${lvlDots(w.intensity)}</span><span class="area-row-m">${w.reading?esc(w.reading)+' · ':''}${esc(w.meaning||'뜻 미입력')}</span><span class="wrow-c">${(w.cats||[]).map(id=>cat(id)).filter(Boolean).slice(0,3).map(c=>esc(c.name)).join(' · ')}</span></button>`;
 const catCard=(c,l='ko')=>{const n=cache.words.filter(w=>langOf(w)===l&&inCat(w,c)).length;return `<button type="button" class="panel wfolder" data-wcat-open="${esc(catKey(l,c.id))}"><span class="wfolder-i">${c.icon?esc(c.icon):c.no?`<em>${esc(c.no)}</em>`:'📁'}</span><strong>${esc(c.name)}</strong><small>${c.parentId?'':`분류 ${kids(c.id).length}개 · `}단어 ${n}개</small>${c.hint?`<span class="wfolder-h">${esc(c.hint)}</span>`:''}</button>`};
 const langCard=([k,s,n])=>{const c=cache.words.filter(w=>langOf(w)===k).length;return `<button type="button" class="panel wfolder" data-wcat-open="lang-${k}"><span class="wfolder-i wlang-i">${s}</span><strong>${n}</strong><small>분류 ${menus().length}개 · 단어 ${c}개</small><span class="wfolder-h">${esc(menus().map(m=>m.name).join(' · '))}</span></button>`};
 /* ── Words 첫 화면 ── */
 async function viewWords(v){await load();const q=ui.q.trim();
  v.insertAdjacentHTML('beforeend',`<div class="memo-tools"><input id="wordQ" type="search" placeholder="단어 · 뜻 · 예문 · 유의어 검색" value="${esc(ui.q)}" autocomplete="off"><button type="button" class="btn primary" data-word-new="">＋ 단어</button><button type="button" class="btn" data-word-bulk="">＋ 여러 단어</button></div>${filterPanel()}<div id="wordBody"></div>`);
  const body=v.querySelector('#wordBody');
  const draw=()=>{const q=ui.q.trim();if(q||fCount()){const l=sortW(cache.words.filter(w=>match(w,q)));body.innerHTML=`<h4 class="memo-h">찾은 단어 <span>${l.length}</span></h4>${l.length?`<div class="area-list panel">${l.slice(0,200).map(wordRow).join('')}</div>`:`<p class="pday-none">조건에 맞는 단어가 없습니다. 조건을 하나씩 풀어 보세요.</p>${q?`<div class="panel wdict-empty"><b>'${esc(q)}'</b>을(를) 저장소에 아직 등록하지 않았습니다.${dictLinks(q)}<button type="button" class="btn primary" data-word-new="" data-term="${esc(q)}">＋ '${esc(q)}' 등록</button></div>`:''}`}`;return}
   const recent=[...cache.words].sort((a,b)=>String(b.createdAt).localeCompare(String(a.createdAt))).slice(0,6),fav=cache.words.filter(w=>w.fav).slice(0,8);
   body.innerHTML=`<h4 class="memo-h">언어 <span>${LANGS.length}</span></h4><div class="wfolders">${LANGS.map(langCard).join('')}</div>
    ${fav.length?`<h4 class="memo-h">즐겨찾기 <span>${fav.length}</span></h4><div class="area-list panel">${fav.map(wordRow).join('')}</div>`:''}
    <h4 class="memo-h">최근 등록 <span>${cache.words.length}</span></h4>${recent.length?`<div class="area-list panel">${recent.map(wordRow).join('')}</div>`:'<div class="panel area-empty"><b>아직 등록한 단어가 없습니다</b><p>＋ 단어로 표제어 · 뜻 · 분류 · 예문부터 적어 보세요. 한 단어를 여러 분류에 연결할 수 있습니다.</p></div>'}`};
  draw();const inp=v.querySelector('#wordQ');inp.addEventListener('input',()=>{ui.q=inp.value;draw()})}
 /* ── 분류 페이지 ── */
 async function viewLangPage(v,k){const n=langName(k),none=k==='ko'?0:cache.words.filter(w=>langOf(w)===k&&!hasCat(w)).length;
  /* imefix-20261227: 검색 중에는 목록만 다시 그림 — 입력칸을 새로 만들면 핀인 · 한글 조합이 끊김 */
  const listHtml=()=>{const ws=sortW(cache.words.filter(w=>langOf(w)===k&&match(w,ui.q.trim())));return `<h4 class="memo-h">단어 <span>${ws.length}</span></h4>${ws.length?`<div class="area-list panel">${ws.map(wordRow).join('')}</div>`:`<p class="pday-none">${ui.q.trim()?'찾는 단어가 없습니다.':'아직 저장한 단어가 없습니다.'}</p>`}`};
  window.archiveCrumb?.([['story','Story'],['story/words','Words'],['',n]]);
  v.innerHTML=`<div class="wpage-h"><div><span class="wst big">언어</span><h2>${n}</h2><h3>분류별로 모은 ${n} 단어</h3></div><button type="button" class="btn" data-area="dictionary">사전에서 찾기</button></div>
   <h4 class="memo-h">분류 <span>${menus().length}</span></h4><div class="wfolders">${menus().map(c=>catCard(c,k)).join('')}</div>
   ${none?`<div class="panel wauto"><span>분류가 없는 단어 <b>${none}개</b></span><span class="wauto-b"><button type="button" class="btn" data-word-check="${k}">확인하기</button><button type="button" class="btn" data-word-auto="${k}">✨ 뜻을 보고 자동 분류</button></span></div>`:''}
   ${k==='ko'?'':tidyBar(k)}
   <div class="memo-tools"><input id="wordQ" type="search" placeholder="${n} 단어에서 검색" value="${esc(ui.q)}" autocomplete="off"><button type="button" class="btn primary" data-word-new="lang-${k}">＋ 단어</button>${k==='ko'?'<button type="button" class="btn" data-word-bulk="">＋ 여러 단어</button>':''}</div>
   <div id="wordList">${listHtml()}</div>`;
  const inp=v.querySelector('#wordQ');inp.addEventListener('input',()=>{ui.q=inp.value;v.querySelector('#wordList').innerHTML=listHtml()})}
 async function viewCatPage(v,id){await load();if(/^lang-/.test(id))return viewLangPage(v,LANGS.some(l=>l[0]===id.slice(5))?id.slice(5):'ko');const CL=parseCat(id).lang;id=parseCat(id).id;const c=cat(id);
  if(!c){window.archiveCrumb?.([['story','Story'],['story/words','Words'],['','찾을 수 없음']]);v.innerHTML='<div class="panel area-empty"><b>분류를 찾지 못했습니다</b><button type="button" class="btn" data-area="story/words">Words로</button></div>';return}
  const parent=c.parentId?cat(c.parentId):null;
  window.archiveCrumb?.([['story','Story'],['story/words','Words'],['wcat:lang-'+CL,langName(CL)],...(parent?[['wcat:'+catKey(CL,parent.id),parent.name]]:[]),['',c.name]]);
  const ws=sortW(cache.words.filter(w=>langOf(w)===CL&&inCat(w,c)&&match(w,ui.q.trim())));
  v.innerHTML=`<div class="wpage-h"><div><span class="wst big">${c.parentId?`분류 ${esc(c.no||'')}`:'메뉴'}${CL==='ko'?'':' · '+langName(CL)}</span><h2>${c.icon?esc(c.icon)+' ':''}${esc(c.name)}</h2><h3>${esc(c.hint||'')}</h3></div><button type="button" class="btn" data-wcat-edit="${esc(c.id)}">편집</button></div>
   ${c.parentId?'':`<div class="wfolders">${kids(c.id).map(x=>catCard(x,CL)).join('')}<button type="button" class="wfolder wfolder-add" data-wcat-new="${esc(c.id)}">＋ 분류 추가</button></div>`}
   <div class="memo-tools"><input id="wordQ" type="search" placeholder="이 분류에서 검색" value="${esc(ui.q)}" autocomplete="off"><button type="button" class="btn primary" data-word-new="${c.parentId?esc(catKey(CL,c.id)):CL==='ko'?'':'lang-'+CL}">＋ 단어</button>${CL==='ko'?`<button type="button" class="btn" data-word-bulk="${c.parentId?esc(c.id):''}">＋ 여러 단어</button>`:''}</div>
   <h4 class="memo-h">단어 <span>${ws.length}</span></h4>${ws.length?`<div class="area-list panel">${ws.map(wordRow).join('')}</div>`:`<p class="pday-none">${ui.q?'찾는 단어가 없습니다.':'아직 이 분류에 연결한 단어가 없습니다.'}</p>`}`;
  const inp=v.querySelector('#wordQ');inp.addEventListener('change',()=>{ui.q=inp.value;refresh()});inp.addEventListener('keydown',e=>{if(e.key==='Enter'&&!e.isComposing&&e.keyCode!==229){ui.q=inp.value;refresh()}})}
 /* ── 단어 페이지 ── */
 async function viewWordPage(v,id){await load();await window.archiveChars?.load?.().catch(()=>{});const w=cache.words.find(x=>x.id===id);
  if(!w){window.archiveCrumb?.([['story','Story'],['story/words','Words'],['','찾을 수 없음']]);v.innerHTML='<div class="panel area-empty"><b>단어를 찾지 못했습니다</b><p>삭제되었거나 다른 기기에서 아직 동기화되지 않았습니다.</p><button type="button" class="btn" data-area="story/words">Words로</button></div>';return}
  const WL=langOf(w);window.archiveCrumb?.([['story','Story'],['story/words','Words'],['wcat:lang-'+WL,langName(WL)],['',w.term+sup(w.sense)]]);
  const chips=(l,link)=>l&&l.length?`<div class="wtags">${l.map(t=>{const hit=link&&cache.words.find(x=>x.term===t);return hit?`<button type="button" class="memo-tag" data-word-open="${esc(hit.id)}">${esc(t)}</button>`:`<span class="memo-tag plain">${esc(t)}</span>`}).join('')}</div>`:'';
  const row=(k,val)=>val?`<div class="wdl"><dt>${k}</dt><dd>${val}</dd></div>`:'';
  const src=SRC.find(s=>s[0]===(w.srcType||'own'))?.[1]||'';const used=usage(w);
  const tags=Object.entries(G).map(([g,[n]])=>row(n,chips(w[g])) ).join('');
  v.innerHTML=`<div class="wpage-h"><div>${w.pos?`<span class="wst big">${esc(w.pos)}</span>`:''}<h2 class="wterm">${w.fav?'<span class="wfav">★</span>':''}${esc(w.term)}<sup>${sup(w.sense)}</sup>${cleanO(w.origin)?` <small>${esc(cleanO(w.origin))}</small>`:''}</h2><h3>${w.reading?`<b>${esc(w.reading)}</b> · `:''}${esc(w.meaning||'뜻 미입력')}</h3></div><div class="wpage-btns"><button type="button" class="btn" data-word-edit="${esc(w.id)}">편집</button><button type="button" class="btn wdel" data-word-del="${esc(w.id)}">삭제</button></div></div>
   <div class="wtags wcats">${(w.cats||[]).map(cat).filter(Boolean).map(c=>`<button type="button" class="memo-tag" data-wcat-open="${esc(catKey(WL,c.id))}">${esc(catLabel(c))}</button>`).join('')||`<span class="memo-tag-hint">연결한 분류 없음</span>`}</div>
   ${WL==='ko'?dictLinks(w.term,'page'):''}${(w.dictRef||[]).length?`<p class="wdict-ref">📖 ${(w.dictRef||[]).map(r=>`${/^https:\/\/(en\.wiktionary\.org|krdict\.korean\.go\.kr)\//.test(r.u||'')?`<a href="${esc(r.u)}" target="_blank" rel="noopener noreferrer">${esc(dictName(r.k))}</a>`:esc(dictName(r.k))}에서 확인 · ${esc(r.d)}`).join(' / ')}</p>`:''}
   ${w.example?`<blockquote class="panel wquote">${esc(w.example).replace(/\n/g,'<br>')}<cite>${esc(src)}${w.srcText?' · '+esc(w.srcText):''}</cite></blockquote>`:''}
   <section class="pday-sec"><div class="pday-h"><h4>표현 비교</h4></div><dl class="panel wdlist">${row('소분류',esc(w.sub||''))+row('유의어',chips(w.syn,1))+((w.pure||[]).length?row('다듬은 말',chips(w.pure,1)):'')+row('반의어',chips(w.ant,1))+row('관련 단어',chips(w.rel,1))+row('뉘앙스',esc(w.nuance||''))+row('대체 표현',esc(w.alt||''))+row('사용 시 주의점',esc(w.caution||''))+row('창작 예문',esc(w.cexample||'').replace(/\n/g,'<br>'))||'<p class="pday-none">아직 적지 않았습니다.</p>'}</dl></section>
   <section class="pday-sec"><div class="pday-h"><h4>다시 찾기 태그</h4></div><dl class="panel wdlist">${row('감정 강도',w.intensity?lvlDots(w.intensity)+` ${w.intensity}`:'')+tags+row('시대',[w.eraWork?'배경 '+esc(w.eraWork):'',w.eraWord?'단어 '+esc(w.eraWord):''].filter(Boolean).join(' · '))+row('활용 상황',chips(w.situ))+row('연상 키워드',chips(w.assoc))||'<p class="pday-none">아직 적지 않았습니다.</p>'}</dl></section>
   <section class="pday-sec"><div class="pday-h"><h4>관리 정보</h4></div><dl class="panel wdlist">${row('사용 빈도',`메모·일기에서 ${used}회`)+row('쓰는 캐릭터',(window.archiveChars?.byWord?.(w.id)||[]).map(c=>`<button type="button" class="memo-tag" data-char-open="${esc(c.id)}">${esc(c.name)}</button>`).join(' '))+row('사용 작품 · 장면',esc(w.works||'').replace(/\n/g,'<br>'))+row('중요도',['','낮음','보통','높음'][w.importance||0]||'')+row('검토 상태',w.status==='done'?'확인 완료':'미검토')+row('개인 메모',esc(w.memo||'').replace(/\n/g,'<br>'))+row('등록 · 수정',`${String(w.createdAt||'').slice(0,10)} · ${String(w.updatedAt||'').slice(0,10)}`)}</dl></section>`}
 /* ── 등록 · 편집 창 ── */
 async function wordSheet(w,pre={}){await load();const isNew=!w;
  w=w?JSON.parse(JSON.stringify(w)):{id:uid(),type:'word',term:pre.term||'',sense:0,meaning:'',cats:pre.cat?[pre.cat]:[],example:'',srcType:'own',srcText:'',syn:[],ant:[],rel:[],pure:[],genre:[],mood:[],feel:[],dir:[],style:[],situ:[],assoc:[],intensity:0,importance:2,fav:false,status:'todo',...(pre.lang&&pre.lang!=='ko'?{lang:pre.lang}:{})};
  /* PC(1024px 이상): 전체 항목 한 화면(B안) · 휴대폰·태블릿: 1차만 기본, 직전에 펼친 묶음은 기억(A안) */
  const ALL=window.__wordSheetAll??matchMedia('(min-width:1024px)').matches;
  const remembered=(()=>{try{return JSON.parse(localStorage.getItem('archive-word-sections')||'[]')}catch{return []}})();
  const openSec=new Set(ALL?['s2','s3','s4']:remembered.filter(x=>['s2','s3','s4'].includes(x)));let pickOpen=isNew&&!w.cats.length;let recCand=[];const seedC=new Set(isNew&&pre.cat?[pre.cat]:[]);let pasteOpen=false,parsed=null,recSet=new Set(),pickS=new Set(),pickE=new Map();
  const saveOpen=()=>{if(ALL)return;try{localStorage.setItem('archive-word-sections',JSON.stringify([...openSec]))}catch{}};
  const wrap=document.createElement('div');wrap.className='memo-sheet plan-sheet word-sheet '+(ALL?'mode-all':'mode-fold');wrap.setAttribute('role','dialog');wrap.setAttribute('aria-modal','true');document.body.append(wrap);document.body.classList.add('memo-open');
  const close=()=>{wrap.remove();document.body.classList.remove('memo-open')};
  const q=s=>wrap.querySelector(`[data-x="${s}"]`);
  const keep=()=>{const v=s=>q(s)?.value??'';if(!q('term'))return;w.term=v('term').trim();if(q('reading'))w.reading=v('reading').trim();w.meaning=v('meaning');w.example=v('example');w.srcText=v('srcText');
   if(q('sub')){w.sub=v('sub');w.origin=cleanO(v('origin'));w.syn=list(v('syn'));if(q('pure'))w.pure=list(v('pure'));w.ant=list(v('ant'));w.rel=list(v('rel'));w.nuance=v('nuance');w.alt=v('alt');w.caution=v('caution');w.cexample=v('cexample')}
   if(q('eraWork')){w.eraWork=v('eraWork');w.eraWord=v('eraWord');w.situ=list(v('situ'));w.assoc=list(v('assoc'))}
   if(q('works')){w.works=v('works');w.memo=v('memo')}};
  const ch=(x,opts,cur,multi)=>`<div class="plan-chips">${opts.map(o=>{const [k,n]=Array.isArray(o)?o:[o,o];const on=multi?(cur||[]).includes(k):String(cur??'')===String(k);return `<button type="button" data-x="${x}" data-v="${esc(k)}" class="${on?'on':''}">${esc(n)}</button>`}).join('')}</div>`;
  const tagCh=g=>{const opts=[...new Set([...G[g][1],...cache.words.flatMap(x=>x[g]||[]),...(w[g]||[])])];return `${ch('tag-'+g,opts,w[g],true)}<input class="wtag-add" data-x-add="${g}" placeholder="+ 직접 추가 (Enter)">`};
  const sec=(id,title,sub,body)=>`<details class="wsec" data-sec="${id}" ${openSec.has(id)?'open':''}><summary><b>${title}</b><span>${sub}</span></summary><div class="wsec-b">${body}</div></details>`;
  const dupes=()=>cache.words.filter(x=>x.id!==w.id&&x.term&&x.term===w.term.trim()&&langOf(x)===langOf(w));
  const dupeHtml=()=>{const d=w.term?dupes():[];return d.length?`<div class="wdupe"><b>같은 표제어가 이미 있습니다</b>${d.map(x=>`<button type="button" class="memo-tag" data-word-open="${esc(x.id)}" data-x="gotodupe">${esc(x.term)}${sup(x.sense||1)} · ${esc((x.meaning||'뜻 미입력').slice(0,24))}</button>`).join('')}<span>뜻이 다르면 그대로 저장하세요. 번호(${esc(w.term)}${sup((Math.max(0,...d.map(x=>x.sense||1)))+1)})가 붙어 따로 저장됩니다.</span></div>`:''};
  const dictHtml=()=>`<div class="wdf-bar"><button type="button" class="btn primary wdf-go" data-x="dictfetch" ${df.st==='load'?'disabled':''}>📖 사전에서 가져오기</button><span>표준국어대사전 · 없으면 우리말샘</span></div>${dfHtml()}${dictLinks(w.term.trim(),'sheet')}${(w.dictRef||[]).length?`<div class="wdict-ref">${w.dictRef.map((r,i)=>`<span class="memo-tag">📖 ${esc(dictName(r.k))}에서 확인 · ${esc(r.d)}<button type="button" data-x="undict" data-v="${i}" aria-label="확인 표시 지우기">×</button></span>`).join('')}</div>`:'<p class="wdict-tip">사전에서 뜻을 확인한 뒤 붙여 넣으면, 어느 사전에서 확인했는지 자동으로 남습니다.</p>'}`;
  const parsedHtml=()=>{const p=parsed,ex=p.senses.flatMap(x=>x.ex);const got=[p.pos&&'품사',p.senses.length&&'뜻',p.origin&&'한자',w.example&&'예문',p.syn.length&&`비슷한말 ${p.syn.length}`,p.ant.length&&`반대말 ${p.ant.length}`,p.rel.length&&`관련 단어 ${p.rel.length}`,(w.pure||[]).length&&`다듬은 말 ${(w.pure||[]).length}`,recSet.size&&`분류 추천 ${recSet.size}`].filter(Boolean);
   return `<div class="wparsed"><b>✨ 사전 내용으로 채웠습니다</b><span>${got.join(' · ')||'채울 항목을 찾지 못했습니다. 표제어부터 복사했는지 확인해 주세요.'}</span>
    ${p.senses.length>1?`<div class="wparsed-g"><em>뜻 고르기 <small>(여러 개 선택 가능)</small></em>${p.senses.map((x,i)=>`<button type="button" data-x="psense" data-v="${i}" class="${pickS.has(i)?'on':''}">「${i+1}」 ${new Set(p.senses.map(y=>y.pos)).size>1&&x.pos?`<b class="wexn">${esc(x.pos)}</b> `:''}${esc(x.def.slice(0,40))}${x.def.length>40?'…':''}</button>`).join('')}</div>`:''}
    ${(()=>{const multi=pickS.size>1,nums=numS(),list=exAll().filter(x=>pickS.has(x.si));if(!(list.length>1||(multi&&list.length)))return '';
     return `<div class="wparsed-g"><em>예문 고르기${multi?' <small>(뜻마다 하나씩)</small>':''}</em>${list.map(x=>`<button type="button" data-x="pex" data-v="${x.i}" class="${pickE.get(x.si)===x.ei?'on':''}">${multi?`<b class="wexn">[${nums.get(x.si)}]</b> `:''}${esc(x.t.slice(0,46))}${x.t.length>46?'…':''}${x.src?` <i>≪${esc(x.src)}≫</i>`:''}</button>`).join('')}</div>`})()}
    <small>✨ 표시 분류는 뜻을 보고 자동으로 고른 것입니다. 맞지 않으면 × 로 빼 주세요.</small></div>`};
  const joinS=()=>{const d=[...pickS].sort((a,b)=>a-b).map(i=>parsed.senses[i].def);return d.length>1?d.map((x,n)=>`${n+1}. ${x}`).join('\n'):(d[0]||'')};
  const fitTa=()=>wrap.querySelectorAll('textarea.wline,textarea.wta').forEach(t=>{t.style.height='auto';t.style.height=t.scrollHeight+2+'px'});
  const exAll=()=>{let i=0;return parsed.senses.flatMap((s,si)=>s.ex.map((x,ei)=>({...x,si,ei,i:i++})))};
  const numS=()=>new Map([...pickS].sort((a,b)=>a-b).map((si,n)=>[si,n+1]));
  const joinE=()=>{const multi=pickS.size>1,nums=numS(),list=exAll().filter(x=>pickS.has(x.si)&&pickE.get(x.si)===x.ei).sort((a,b)=>a.si-b.si);
   if(!list.length){w.example='';return}
   if(!multi&&list.length===1){setEx(list[0]);return}
   w.example=list.map(x=>(multi?`[${nums.get(x.si)}] `:'')+x.t+(x.src?` ≪${x.src}≫`:'')).join('\n');w.srcType='dict';w.srcText=[dictName('stdict')+' 용례',today()].join(' · ')};
  const setEx=x=>{w.example=x.t;w.srcType='dict';w.srcText=[dictName('stdict')+(x.src?' 용례 · '+x.src:''),today()].join(' · ')};
  const recExtra=()=>{if(!parsed)return {lang:''};const ss=parsed.senses.filter((_,i)=>!pickS.size||pickS.has(i));return {ex:ss.flatMap(x=>(x.ex||[]).map(e=>e.t||e)),cats:ss.flatMap(x=>x.cats||[]),lang:parsed.lang||''}};
  const applyRec=()=>{const ex=recExtra(),ranked=rankOf(w,ex).filter(x=>x[1]>=.5).map(x=>x[0]);const manual=w.cats.filter(id=>!recSet.has(id)&&!seedC.has(id));
   if(manual.length){recSet=new Set();recCand=ranked.filter(id=>!w.cats.includes(id)).slice(0,3);return}
   /* dictcat2: 분류 화면에서 '새 단어'로 열어 미리 들어간 분류는 그대로 두고 자동 선택을 더함 */
   const keep=w.cats.filter(id=>seedC.has(id)),r=recommendCats(w,ex).filter(id=>!keep.includes(id));recSet=new Set(r);w.cats=[...keep,...r];recCand=ranked.filter(id=>!w.cats.includes(id)).slice(0,3)};
  /* loancat: 고른 뜻의 다듬은 말만 채움 — 뜻을 바꾸면 사전에서 넣었던 것만 바꿔 넣음 */
  let pureAdded=[];
  const setPure=()=>{if(!parsed)return;const hasPer=parsed.senses.some(x=>(x.pure||[]).length);const ss=parsed.senses.filter((_,i)=>pickS.has(i));
   const want=[...new Set(hasPer?ss.flatMap(x=>x.pure||[]):(parsed.pure||[]))].filter(x=>x&&x!==w.term);
   const base=(w.pure||[]).filter(x=>!pureAdded.includes(x));pureAdded=want.filter(x=>!base.includes(x));w.pure=[...base,...pureAdded]};
  const applyP=(p,src)=>{parsed=p;
   if(p.term&&!w.term.trim())w.term=p.term;pickS=new Set([0]);pickE=new Map();if(p.senses[0]?.ex.length)pickE.set(0,0);if(p.senses[0])w.meaning=p.senses[0].def;if(p.pos)w.pos=p.pos;if(p.origin)w.origin=p.origin;
   const mg=(a,b)=>[...new Set([...(a||[]).filter(x=>x!=='해당 없음'),...b])];w.syn=mg(w.syn,p.syn);w.ant=p.ant.length?mg(w.ant,p.ant):w.ant;w.rel=mg(w.rel,p.rel);setPure();
   const ex=p.senses.flatMap(x=>x.ex);if(pickE.size)joinE();else if(ex[0])setEx(ex[0]);w.dictRef=(w.dictRef||[]).filter(r=>r.k!==src);w.dictRef.push({k:src,d:today()});
   applyRec();pasteOpen=false;openSec.add('s2');pickOpen=false};
  const applyPaste=t=>{const p=parseDict(t);if(!p.senses.length&&!p.pos&&!p.term){toast('사전 형식을 알아보지 못했습니다.');return}applyP(p,'stdict')};
  /* 사전에서 가져오기 (dictapi-20261221): Vercel 중계 서버 → 표준국어대사전 · 없으면 우리말샘 */
  let df={st:'',items:[],src:'',name:'',msg:''};
  const dfPos=x=>POSMAP[String(x||'').trim()]||(x?'기타':'');
  const applyItem=(it,src)=>{const p={term:it.term||'',no:it.no||'',origin:it.origin||'',pos:dfPos(it.pos),pure:it.pure||[],lang:it.lang||'',senses:(it.senses||[]).map(x=>({cats:x.cats||[],pure:x.pure||[],full:x.full||[],def:x.def||'',ex:(x.ex||[]).map(e=>{const t=String(e?.t??e??'').trim(),m=t.match(/^(.*?)\s*≪([^≫]+)≫\s*$/);return m?{t:m[1],src:m[2]}:{t,src:''}}).filter(e=>e.t),pos:dfPos(x.pos)})),syn:it.syn||[],ant:it.ant||[],rel:it.rel||[]};
   if(p.term)w.term=p.term;
   /* catrec: 다른 뜻(동음이의어)을 다시 고르면 앞서 사전에서 넣었던 비슷한말·반대말·관련어는 빼고 새로 채움 */
   ['syn','ant','rel'].forEach(k=>{if(dfAdded[k].length)w[k]=(w[k]||[]).filter(x=>!dfAdded[k].includes(x))});
   const bef={syn:[...(w.syn||[])],ant:[...(w.ant||[])],rel:[...(w.rel||[])]};
   applyP(p,src);['syn','ant','rel'].forEach(k=>{dfAdded[k]=(w[k]||[]).filter(x=>!bef[k].includes(x))});
   applyRec();df={st:'',items:[],src:'',name:'',msg:''}};
  let dfAdded={syn:[],ant:[],rel:[]};
  const dfHtml=()=>{const sup=n=>n?`<sup>${esc(n)}</sup>`:'';
   if(df.st==='load')return `<div class="wdf"><span class="wdf-load">📖 사전에서 찾는 중…</span></div>`;
   if(df.st==='list')return `<div class="wdf"><b>검색 결과 ${df.items.length}개 <small>(${esc(df.name)})</small></b><span>뜻을 보고 하나를 고르세요.</span>${df.items.map((it,i)=>`<button type="button" class="wdf-it" data-x="dictpick" data-v="${i}"><span class="wdf-t">${esc(it.term)}${sup(it.no)}${it.origin?` <i>${esc(it.origin)}</i>`:''}${it.pos?` <em>${esc(it.pos)}</em>`:''}</span><span class="wdf-d">${(it.senses||[]).slice(0,2).map((x,j)=>`「${j+1}」 ${esc(String(x.def).slice(0,48))}${String(x.def).length>48?'…':''}`).join('<br>')}${(it.senses||[]).length>2?`<br><small>뜻 ${it.senses.length}개</small>`:''}</span></button>`).join('')}<button type="button" class="btn wdf-x" data-x="dictcancel">닫기</button></div>`;
   if(df.st==='msg')return `<div class="wdf wdf-msg"><span>${esc(df.msg)}</span><button type="button" class="btn wdf-x" data-x="dictcancel">닫기</button></div>`;
   return ''};
  async function dictFetch(){const term=w.term.trim();if(!term){toast('표제어를 먼저 적어 주세요.');wrap.querySelector('[data-x="term"]')?.focus();return}
   const base=String(window.DICT_PROXY_URL||'').replace(/\/+$/,'');if(!base){df={st:'msg',items:[],src:'',name:'',msg:'사전 중계 서버 주소가 아직 설정되지 않았습니다. 지금은 아래 붙여넣기를 이용해 주세요.'};redraw();return}
   df={st:'load',items:[],src:'',name:'',msg:''};redraw();
   try{const ac=new AbortController(),tm=setTimeout(()=>ac.abort(),15000);const r=await fetch(`${base}/api/dict?q=${encodeURIComponent(term)}`,{signal:ac.signal});clearTimeout(tm);const j=await r.json().catch(()=>({}));
    if(!wrap.isConnected)return;
    if(!r.ok){df={st:'msg',items:[],src:'',name:'',msg:j.message||'사전에서 가져오지 못했습니다.'};redraw();return}
    const items=(j.items||[]).filter(x=>(x.senses||[]).length);
    if(!items.length){df={st:'msg',items:[],src:'',name:'',msg:`'${term}'을(를) ${j.sourceName||'사전'}에서 찾지 못했습니다. 철자를 확인하거나 아래 붙여넣기를 이용해 주세요.`};redraw();return}
    if(items.length===1){applyItem(items[0],j.source||'stdict');redraw();toast(`${j.sourceName||'사전'}에서 가져와 채웠습니다. 확인 후 등록해 주세요.`);return}
    df={st:'list',items,src:j.source||'stdict',name:j.sourceName||'사전',msg:''};redraw()}
   catch(err){if(!wrap.isConnected)return;df={st:'msg',items:[],src:'',name:'',msg:'사전 서버에 연결하지 못했습니다. 인터넷 연결을 확인하거나 잠시 후 다시 시도해 주세요.'};redraw()}}
  const catField=()=>{const sel=w.cats.map(cat).filter(Boolean);return `<div class="plan-field wcat-field"><label>분류 <small>(여러 개 선택 가능)</small></label><div class="plan-links">${sel.map(c=>`<span class="memo-tag ${recSet.has(c.id)?'rec':''}">${recSet.has(c.id)?'✨ ':''}${esc(catLabel(c))}<button type="button" data-x="uncat" data-v="${esc(c.id)}" aria-label="분류 해제">×</button></span>`).join('')||'<span class="memo-tag-hint">아래에서 분류를 골라 주세요.</span>'}<button type="button" class="wpick-btn" data-x="pick">${pickOpen?'접기 ▲':'분류 고르기 ▼'}</button></div>
     ${recCand.filter(id=>!w.cats.includes(id)&&cat(id)).length?`<div class="wrec"><span>✨ 추천</span>${recCand.filter(id=>!w.cats.includes(id)&&cat(id)).map(id=>`<button type="button" data-x="recadd" data-v="${esc(id)}">＋ ${esc(catLabel(cat(id)))}</button>`).join('')}</div>`:''}
     ${pickOpen?`<div class="wpick">${menus().map(m=>`<div class="wpick-m"><span>${esc(m.icon||'')} ${esc(m.name)}</span>${ch('cat',kids(m.id).map(c=>[c.id,catLabel(c)]),w.cats,true)}</div>`).join('')}</div>`:''}</div>`};
  const draw=()=>{const sel=w.cats.map(cat).filter(Boolean),hints=[...new Set(sel.flatMap(c=>list(c.hint||'')))].slice(0,16);
   wrap.innerHTML=`<div class="memo-panel plan-panel">
   <div class="memo-top"><button type="button" class="memo-x" data-x="close" aria-label="닫기">✕</button><span class="memo-kind">단어</span><span class="memo-state"></span>${isNew?'':'<button type="button" class="memo-ic danger wdel-top" data-x="del" aria-label="단어 삭제">🗑 삭제</button>'}</div>
   <div class="wsec-1"><div class="wsec-h"><b>1차 · 수집할 때</b><span>표제어 · 뜻 · 품사 · 분류 · 예문 · 출처</span></div>
    <input class="memo-title" data-x="term" placeholder="표제어 (기본형)" maxlength="60" value="${esc(w.term)}" autocomplete="off">
    <textarea class="wline wmean" data-x="meaning" placeholder="뜻 요약 · 이 문맥에서의 뜻" maxlength="800" rows="${Math.max(1,String(w.meaning||'').split('\n').length)}">${esc(w.meaning)}</textarea>
    <div class="wdupe-slot">${dupeHtml()}</div>
    <div class="plan-field"><label>언어</label>${ch('lang',LANGS.map(l=>[l[0],l[2]]),langOf(w))}</div>
    ${langOf(w)!=='ko'?`<div class="plan-field"><label>읽는 법 <small>(병음 · 히라가나 · 발음)</small></label><input class="wline" data-x="reading" maxlength="80" value="${esc(w.reading||'')}"></div>`:''}
    <div class="wdict-slot" ${langOf(w)!=='ko'?'hidden':''}>${dictHtml()}</div>
    <div class="wpaste" ${langOf(w)!=='ko'?'hidden':''}>${pasteOpen?`<textarea class="wta" data-x-paste rows="5" placeholder="사전 화면에서 단어 부분(표제어부터 예문 · 비슷한말까지)을 복사해 붙여 넣으세요."></textarea><div class="wpaste-a"><button type="button" class="btn primary" data-x="pasteapply">정리해서 채우기</button><button type="button" class="btn" data-x="pasteclose">닫기</button></div>`:`<button type="button" class="wpaste-btn" data-x="pasteopen">📋 사전 내용 붙여넣기 → 자동 채우기</button>`}${parsed?parsedHtml():''}</div>
    <div class="plan-field"><label>품사</label>${ch('pos',POS,w.pos)}</div>
    ${catField()}
    <div class="plan-field"><label>예문</label><textarea class="wta" data-x="example" rows="2" placeholder="예문 (원문 인용은 따옴표로)">${esc(w.example)}</textarea>
     <div class="wsrc">${ch('src',SRC,w.srcType||'own')}<input class="wline" data-x="srcText" placeholder="${esc(SRC_PH[w.srcType||'own'])}" value="${esc(w.srcText||'')}"></div></div></div>
   ${sec('s2','2차 · 표현을 비교할 때','소분류 · 한자 · 유의어 · 뉘앙스',`
    <div class="plan-field"><label>소분류</label><input class="wline" data-x="sub" value="${esc(w.sub||'')}" placeholder="예: 그리움">${hints.length?`<div class="plan-chips wsugg">${hints.map(h=>`<button type="button" data-x="subpick" data-v="${esc(h)}">${esc(h)}</button>`).join('')}</div>`:''}</div>
    <div class="plan-field"><label>한자 · 원어</label><input class="wline" data-x="origin" value="${esc(cleanO(w.origin))}"></div>
    <div class="plan-field"><label>유의어 <small>(쉼표로 구분)</small></label><input class="wline" data-x="syn" value="${esc((w.syn||[]).join(', '))}"></div>
    <div class="plan-field"><label>다듬은 말 <small>(외래어 대신 쓸 우리말)</small></label><input class="wline" data-x="pure" value="${esc((w.pure||[]).join(', '))}" placeholder="예: 프로 → 전문가"></div>
    <div class="plan-field"><label>반의어</label><div class="wrowin"><input class="wline" data-x="ant" value="${esc((w.ant||[]).join(', '))}"><button type="button" class="btn" data-x="antnone">해당 없음</button></div></div>
    <div class="plan-field"><label>관련 단어 <small>(함께 떠오르는 말)</small></label><input class="wline" data-x="rel" value="${esc((w.rel||[]).join(', '))}" placeholder="예: 유리, 파편"></div>
    <div class="plan-field"><label>뉘앙스</label><textarea class="wta" data-x="nuance" rows="2" placeholder="바꾸면 달라지는 점">${esc(w.nuance||'')}</textarea></div>
    <div class="wgrid2"><div class="plan-field"><label>대체 표현</label><input class="wline" data-x="alt" value="${esc(w.alt||'')}"></div><div class="plan-field"><label>사용 시 주의점</label><input class="wline" data-x="caution" value="${esc(w.caution||'')}"></div></div>
    <div class="plan-field"><label>창작 예문</label><textarea class="wta" data-x="cexample" rows="2">${esc(w.cexample||'')}</textarea></div>`)}
   ${sec('s3','3차 · 다시 찾을 때','감정 강도 · 분위기 · 장르 · 연상',`
    <div class="plan-field"><label>감정 강도 <small>1 본인만 아는 동요 · 3 행동의 변화 · 5 일상을 멈춤</small></label>${ch('lvl',[[0,'없음'],[1,'1'],[2,'2'],[3,'3'],[4,'4'],[5,'5']],w.intensity||0)}</div>
    <div class="plan-field"><label>감정 방향</label>${ch('dir1',G.dir[1],(w.dir||[])[0]||'')}</div>
    ${['feel','mood','genre','style'].map(g=>`<div class="plan-field"><label>${G[g][0]}</label>${tagCh(g)}</div>`).join('')}
    <div class="wgrid2"><div class="plan-field"><label>시대 · 작품 배경</label><input class="wline" data-x="eraWork" value="${esc(w.eraWork||'')}"></div><div class="plan-field"><label>시대 · 단어가 쓰인 때</label><input class="wline" data-x="eraWord" value="${esc(w.eraWord||'')}"></div></div>
    <div class="plan-field"><label>활용 상황 <small>(쉼표로 구분)</small></label><input class="wline" data-x="situ" value="${esc((w.situ||[]).join(', '))}" placeholder="예: 기다림, 이별"></div>
    <div class="plan-field"><label>연상 키워드</label><input class="wline" data-x="assoc" value="${esc((w.assoc||[]).join(', '))}"></div>`)}
   ${sec('s4','관리 정보','즐겨찾기 · 중요도 · 사용 작품 · 메모',`
    <div class="plan-chips"><button type="button" data-x="fav" class="${w.fav?'on':''}">★ 즐겨찾기</button></div>
    <div class="plan-field"><label>중요도</label>${ch('imp',[[1,'낮음'],[2,'보통'],[3,'높음']],w.importance||2)}</div>
    <div class="plan-field"><label>검토 상태</label>${ch('status',[['todo','미검토'],['done','확인 완료']],w.status||'todo')}</div>
    <div class="plan-field"><label>사용 작품 · 장면</label><textarea class="wta" data-x="works" rows="2" placeholder="작품명 · 장면 번호">${esc(w.works||'')}</textarea></div>
    <div class="plan-field"><label>개인 메모</label><textarea class="wta" data-x="memo" rows="2">${esc(w.memo||'')}</textarea></div>
    ${isNew?'':`<p class="memo-tag-hint">사용 빈도: 메모·일기에서 ${usage(w)}회 · 등록 ${String(w.createdAt||'').slice(0,10)}</p>`}`)}
   <div class="plan-actions"><button type="button" class="btn primary" data-x="save">${isNew?'등록':'저장'}</button></div></div>`;
   wrap.querySelectorAll('details.wsec').forEach(d=>d.addEventListener('toggle',()=>{d.open?openSec.add(d.dataset.sec):openSec.delete(d.dataset.sec);saveOpen()}))};
  draw();requestAnimationFrame(fitTa);setTimeout(()=>{fitTa();q('term')?.focus()},40);
  const redraw=()=>{const y=wrap.querySelector('.memo-panel')?.scrollTop||0;draw();fitTa();const p=wrap.querySelector('.memo-panel');if(p)p.scrollTop=y};
  wrap.addEventListener('input',e=>{if(e.target.matches('textarea.wline,textarea.wta'))fitTa()});
  wrap.addEventListener('focusout',e=>{if(e.target.matches('[data-x="term"]')){w.term=e.target.value.trim();const slot=wrap.querySelector('.wdupe-slot');if(slot)slot.innerHTML=dupeHtml()}});
  wrap.addEventListener('paste',e=>{if(!e.target.matches('[data-x-paste]'))return;setTimeout(()=>{const t=e.target.value;if(t.trim()){keep();applyPaste(t);redraw();toast('사전 내용으로 채웠습니다. 확인 후 등록해 주세요.')}},0)});
  /* 뜻을 직접 적을 때도 분류 추천(직접 고른 분류가 없을 때만) */
  let recT=0;wrap.addEventListener('input',e=>{if(!e.target.matches('[data-x="meaning"]'))return;clearTimeout(recT);recT=setTimeout(()=>{w.meaning=e.target.value;const before=w.cats.join()+'|'+recCand.join();applyRec();if(w.cats.join()+'|'+recCand.join()!==before){const f=wrap.querySelector('.wcat-field');if(f)f.outerHTML=catField()}},700)});
  wrap.addEventListener('input',e=>{if(e.target.matches('[data-x="term"]')){w.term=e.target.value;wrap.querySelectorAll('.wdict-slot .wdict-a').forEach(a=>{const d=DICTS.find(x=>x[0]===a.dataset.dict);const t=w.term.trim();a.href=t?d[2](t):'#';t?a.removeAttribute('aria-disabled'):a.setAttribute('aria-disabled','true')})}});
  /* 사전 바로가기를 누르면 새 탭으로 열고, '어느 사전에서 확인했는지'를 기록 */
  wrap.addEventListener('click',e=>{const a=e.target.closest('.wdict-a');if(!a)return;if(!w.term.trim()){e.preventDefault();q('term').focus();toast('표제어를 먼저 적어 주세요.');return}
   keep();const k=a.dataset.dict;w.dictRef=(w.dictRef||[]).filter(r=>r.k!==k);w.dictRef.push({k,d:today()});const ds=wrap.querySelector('.wdict-slot');if(ds)setTimeout(()=>{ds.innerHTML=dictHtml()},0)},true);
  wrap.addEventListener('keydown',e=>{if(e.key==='Escape')close();const a=e.target.closest('[data-x-add]');if(a&&e.key==='Enter'&&!e.isComposing){e.preventDefault();const g=a.dataset.xAdd,t=a.value.trim();keep();if(t&&!(w[g]||[]).includes(t))w[g]=[...(w[g]||[]),t];redraw()}});
  wrap.addEventListener('click',async e=>{const b=e.target.closest('[data-x]');if(!b)return;const k=b.dataset.x,v=b.dataset.v;
   if(k==='close')return close();if(k==='gotodupe'){close();return}
   keep();
   if(k==='pick'){pickOpen=!pickOpen;redraw();return}
   if(k==='cat'){w.cats=w.cats.includes(v)?w.cats.filter(x=>x!==v):[...w.cats,v];redraw();return}
   if(k==='uncat'){w.cats=w.cats.filter(x=>x!==v);redraw();return}
   if(k==='recadd'){if(!w.cats.includes(v))w.cats=[...w.cats,v];recSet.delete(v);recCand=recCand.filter(x=>x!==v);redraw();return}
   if(k==='dictfetch'){dictFetch();return}
   if(k==='dictpick'){const it=df.items[Number(v)];if(it){applyItem(it,df.src);redraw();toast('사전에서 가져와 채웠습니다. 확인 후 등록해 주세요.')}return}
   if(k==='dictcancel'){df={st:'',items:[],src:'',name:'',msg:''};redraw();return}
   if(k==='pasteopen'){pasteOpen=true;redraw();setTimeout(()=>wrap.querySelector('[data-x-paste]')?.focus(),30);return}
   if(k==='pasteclose'){pasteOpen=false;redraw();return}
   if(k==='pasteapply'){const t=wrap.querySelector('[data-x-paste]')?.value||'';if(!t.trim()){toast('사전 내용을 붙여 넣어 주세요.');return}applyPaste(t);redraw();toast('사전 내용으로 채웠습니다. 확인 후 등록해 주세요.');return}
   if(k==='psense'){const i=Number(v);if(pickS.has(i)){if(pickS.size>1){pickS.delete(i);pickE.delete(i)}}else{pickS.add(i);if(parsed.senses[i].ex.length&&!pickE.has(i))pickE.set(i,0)}w.meaning=joinS();joinE();const fp=parsed.senses[Math.min(...pickS)]?.pos;if(fp)w.pos=fp;setPure();applyRec();redraw();return}
   if(k==='pex'){const x=exAll()[Number(v)];if(pickE.get(x.si)===x.ei)pickE.delete(x.si);else pickE.set(x.si,x.ei);joinE();redraw();return}
   if(k==='undict'){w.dictRef=(w.dictRef||[]).filter((_,i)=>i!==Number(v));redraw();return}
   if(k==='src'){w.srcType=v;redraw();return}
   if(k==='lang'){if(v==='ko')delete w.lang;else w.lang=v;redraw();return}
   if(k==='subpick'){w.sub=v;redraw();return}
   if(k==='pos'){w.pos=w.pos===v?'':v;redraw();return}
   if(k==='antnone'){w.ant=['해당 없음'];redraw();return}
   if(k==='lvl'){w.intensity=Number(v);redraw();return}
   if(k==='dir1'){w.dir=(w.dir||[])[0]===v?[]:[v];redraw();return}
   if(k.startsWith('tag-')){const g=k.slice(4);w[g]=(w[g]||[]).includes(v)?w[g].filter(x=>x!==v):[...(w[g]||[]),v];redraw();return}
   if(k==='fav'){w.fav=!w.fav;redraw();return}
   if(k==='imp'){w.importance=Number(v);redraw();return}
   if(k==='status'){w.status=v;redraw();return}
   if(k==='del'){if(!confirm(`'${w.term}' 단어를 삭제할까요?`))return;w.deletedAt=new Date().toISOString();await R().put(w);close();toast('단어를 삭제했습니다.');if(window.archiveArea?.area==='word')window.archiveShow?.('story','words');else refresh();return}
   if(k==='save'){if(!w.term){q('term').focus();toast('표제어를 적어 주세요.');return}
    const d=dupes();if(d.length&&!w.sense){for(const x of d)if(!x.sense){x.sense=1;await R().put(x)}w.sense=Math.max(...d.map(x=>x.sense||1))+1}
    w.title=w.term+sup(w.sense);w.text=[w.meaning,w.reading,w.example,w.cexample].filter(Boolean).join(' ');await R().put(w);close();toast(isNew?`'${w.term}' 등록했습니다.`:'저장했습니다.');
    if(isNew&&!pre.stay)openPage('word',w.id);else refresh()}});
 }
 /* ── 분류 편집 ── */
 async function catSheet(c,parentId){await load();const isNew=!c;const base=c?{...c}:{id:'wc-'+uid(),name:'',icon:'',hint:'',parentId:parentId||'',order:99};
  const wrap=document.createElement('div');wrap.className='memo-sheet plan-sheet';wrap.setAttribute('role','dialog');document.body.append(wrap);document.body.classList.add('memo-open');
  const close=()=>{wrap.remove();document.body.classList.remove('memo-open')};
  wrap.innerHTML=`<div class="memo-panel plan-panel"><div class="memo-top"><button type="button" class="memo-x" data-c="close" aria-label="닫기">✕</button><span class="memo-kind">${base.parentId?'분류':'메뉴'}</span><span class="memo-state"></span>${isNew?'':'<button type="button" class="memo-ic danger" data-c="hide" aria-label="숨기기">🗑</button>'}</div>
   <input class="memo-title" data-c-in="name" value="${esc(base.name)}" placeholder="분류 이름" maxlength="40">
   <div class="wgrid2"><div class="plan-field"><label>아이콘 (이모지, 선택)</label><input class="wline" data-c-in="icon" value="${esc(base.icon||'')}" maxlength="4"></div>${base.parentId?`<div class="plan-field"><label>번호 (선택)</label><input class="wline" data-c-in="no" value="${esc(base.no||'')}" maxlength="4"></div>`:''}</div>
   <div class="plan-field"><label>대표어 · 설명</label><textarea class="wta" data-c-in="hint" rows="2" placeholder="쉼표로 구분하면 소분류 추천에 쓰입니다">${esc(base.hint||'')}</textarea></div>
   ${base.builtin?'<p class="memo-tag-hint">안내서 기본 분류입니다. 이름을 바꾸거나 숨겨도 연결된 단어는 지워지지 않습니다.</p>':''}
   <p class="memo-tag-hint">한국어 · 중국어 · 일본어 · 영어가 함께 쓰는 분류입니다. 여기서 바꾸면 네 언어에 모두 적용됩니다.</p>
   <div class="plan-actions"><button type="button" class="btn primary" data-c="save">${isNew?'추가':'저장'}</button></div></div>`;
  setTimeout(()=>wrap.querySelector('[data-c-in="name"]')?.focus(),40);
  wrap.addEventListener('click',async e=>{const b=e.target.closest('[data-c]');if(!b)return;const k=b.dataset.c;if(k==='close')return close();
   const g=n=>wrap.querySelector(`[data-c-in="${n}"]`)?.value??'';
   const rec={id:base.id,type:'wcat',name:g('name').trim(),icon:g('icon').trim(),hint:g('hint').trim(),parentId:base.parentId,order:base.order};if(base.parentId)rec.no=g('no').trim();
   if(k==='hide'){const n=cache.words.filter(w=>inCat(w,base)).length;if(!confirm(`'${base.name}'을(를) 숨길까요? 연결된 단어 ${n}개는 지워지지 않습니다.`))return;
    if(!base.parentId&&kids(base.id).length){toast('안의 분류를 먼저 옮기거나 숨겨 주세요.');return}await R().put({...rec,name:base.name,hidden:true});close();toast('숨겼습니다.');window.archiveShow?.('story','words');return}
   if(k==='save'){if(!rec.name){toast('이름을 적어 주세요.');return}await R().put(rec);close();toast(isNew?'분류를 추가했습니다.':'저장했습니다.');refresh()}});
 }
 /* 분류가 없는 외국어 단어를 한 번에 분류 (뜻에서 단서를 찾은 것만) */
 async function autoAll(l,b){await load();const L=cache.words.filter(w=>l!=='ko'&&langOf(w)===l&&!hasCat(w)),todo=L.map(w=>[w,recommendCats(w)]).filter(x=>x[1].length);
  if(!todo.length){toast('뜻에서 맞는 분류를 찾지 못했습니다. 단어의 편집 창에서 골라 주세요.');return}
  if(!confirm(`${langName(l)} 단어 ${L.length}개 가운데 ${todo.length}개를 분류할까요?\n\n${todo.slice(0,8).map(([w,c])=>`· ${w.term} → ${c.map(id=>cat(id).name).join(', ')}`).join('\n')}${todo.length>8?`\n· 그 밖에 ${todo.length-8}개`:''}`))return;
  b.disabled=true;let n=0;try{for(const [w,c] of todo){await R().put({...w,cats:c});n++}toast(`${n}개를 분류했습니다.${L.length>n?` 나머지 ${L.length-n}개는 편집 창에서 골라 주세요.`:''}`)}catch(e){toast(`${n}개까지 분류했습니다. ${e?.message||''}`)}refresh()}
 /* wcheck-20270101: 분류가 없는 단어 확인하기 — 내용을 보고 단어마다 분류를 고름. 체크한 단어만 저장(뜻에서 찾은 분류는 미리 골라 둠) */
 async function checkSheet(l,btn){btn.disabled=true;try{await load()}catch(e){toast(e?.message||'단어를 불러오지 못했습니다.');return}finally{btn.disabled=false}
  const X=sortW(cache.words.filter(w=>langOf(w)===l&&!hasCat(w))).map(w=>{const rec=recommendCats(w),more=rankOf(w).filter(x=>x[1]>=.5).map(x=>x[0]);return {w,rec,sug:[...new Set([...rec,...more])].slice(0,4),cats:[...rec],on:!!rec.length,open:false}});
  if(!X.length){toast('분류가 없는 단어가 없습니다.');refresh();return}
  const wrap=document.createElement('div');wrap.className='memo-sheet plan-sheet wtidy wcheck';wrap.tabIndex=-1;wrap.setAttribute('role','dialog');wrap.setAttribute('aria-modal','true');wrap.setAttribute('aria-label','분류가 없는 단어');document.body.append(wrap);document.body.classList.add('memo-open');let busy=false;
  const close=()=>{if(busy)return;wrap.remove();document.body.classList.remove('memo-open');document.querySelector('[data-word-check]')?.focus({preventScroll:true})};
  const chip=(x,i,id)=>{const c=cat(id),on=x.cats.includes(id);return c?`<button type="button" data-wk="cat" data-i="${i}" data-v="${esc(id)}" class="${on?'on':''}" aria-pressed="${on}">${x.rec.includes(id)?'✨ ':''}${esc(c.name)}</button>`:''};
  const item=(x,i)=>{const w=x.w,ex=String(w.example||'').trim(),show=[...new Set([...x.sug,...x.cats])];return `<article class="wk${x.on?' on':''}"><button type="button" role="checkbox" class="dc-r" data-wk="on" data-i="${i}" aria-checked="${x.on}"><i aria-hidden="true">${x.on?'✓':''}</i><span><b lang="${l}">${esc(w.term)}${sup(w.sense)}</b>${w.reading?` <em lang="${l}">${esc(w.reading)}</em>`:''}${w.pos?` <em>${esc(w.pos)}</em>`:''}<small>${esc(w.meaning||'뜻 미입력').replace(/\n/g,'<br>')}</small>${ex?`<small>예) ${esc(ex)}</small>`:''}${w.memo?`<small>메모: ${esc(w.memo)}</small>`:''}</span></button>
   <div class="dc-c">${show.map(id=>chip(x,i,id)).join('')}<button type="button" class="dash" data-wk="open" data-i="${i}" aria-expanded="${x.open}">${x.open?'접기 ▲':'분류 고르기 ▼'}</button></div>${x.open?`<div class="dc-all">${menus().map(m=>`<span class="lb">${esc(m.icon||'')} ${esc(m.name)}</span><div class="dc-c">${kids(m.id).map(c=>chip(x,i,c.id)).join('')}</div>`).join('')}</div>`:''}</article>`};
  const sel=()=>X.filter(x=>x.on&&x.cats.length);
  const draw=()=>{const y=wrap.querySelector('.memo-panel')?.scrollTop||0,ys=[...wrap.querySelectorAll('.wk')].map(a=>a.querySelector('.dc-all')?.scrollTop||0),n=sel().length;
   wrap.innerHTML=`<div class="memo-panel plan-panel"><div class="memo-top"><button type="button" class="memo-x" data-wk="close" aria-label="닫기">✕</button><span class="memo-kind">분류가 없는 ${langName(l)} 단어 ${X.length}개</span></div><p class="dc-note">단어마다 분류를 골라 주세요. 체크한 단어만 저장합니다. ✨는 뜻을 보고 찾은 분류입니다.</p>${X.map(item).join('')}
    <div class="plan-actions"><button type="button" class="btn primary" data-wk="go" ${n&&!busy?'':'disabled'}>${busy?'저장하는 중…':n?`${n}개 분류 저장`:'분류를 골라 주세요'}</button></div></div>`;
   wrap.querySelector('.memo-panel').scrollTop=y;wrap.querySelectorAll('.wk').forEach((a,i)=>{const d=a.querySelector('.dc-all');if(d)d.scrollTop=ys[i]})};
  draw();wrap.focus();wrap.addEventListener('keydown',e=>{if(e.key==='Escape')close()});
  wrap.addEventListener('click',async e=>{const b=e.target.closest('[data-wk]');if(!b||busy)return;const k=b.dataset.wk,i=+b.dataset.i,x=X[i],v=b.dataset.v;if(k==='close')return close();
   if(k!=='go'){const all=!!b.closest('.dc-all');
    if(k==='open')x.open=!x.open;
    else if(k==='cat'){x.cats=x.cats.includes(v)?x.cats.filter(c=>c!==v):[...x.cats,v];x.on=!!x.cats.length}
    else{x.on=!x.on;if(x.on&&!x.cats.length)x.open=true}   // 고른 분류가 없는 단어를 체크하면 분류 목록을 펼침
    draw();wrap.querySelectorAll('.wk')[i].querySelector(`${all?'.dc-all ':''}[data-wk="${k}"]${v?`[data-v="${CSS.escape(v)}"]`:''}`)?.focus({preventScroll:true});return}
   const L=sel();if(!L.length)return;busy=true;draw();let n=0,bad='';
   try{await load();for(const x of L){const w=cache.words.find(y=>y.id===x.w.id),c=x.cats.filter(id=>cat(id));if(!w||hasCat(w)||!c.length)continue;await R().put({...w,cats:c});n++}}catch(err){bad=err?.message||'저장하지 못했습니다.'}
   busy=false;close();const left=X.length-n;toast(`${n}개를 분류했습니다.${bad?` 나머지는 저장하지 못했습니다. ${bad}`:left?` 분류가 없는 단어 ${left}개가 남았습니다.`:''}`);refresh()})}
 /* dictfin-20270101: 저장한 외국어 단어 정리 — 비어 있는 병음 채우기 · 나뉘어 저장된 같은 단어 합치기 (고른 것만, 저장 전 목록 확인) */
 const D=()=>window.archiveDict,ofLang=l=>cache.words.filter(w=>langOf(w)===l),HANZI=/\p{Script=Han}/u,needPy=w=>langOf(w)==='zh'&&!String(w.reading||'').trim()&&HANZI.test(w.term||'');
 const headOf=w=>/^([가-힣][가-힣 ]{0,29}) — /.exec(w.meaning||'')?.[1]||'';
 const sameGroups=(l,read)=>D()?.groupSame?D().groupSame([...ofLang(l)].sort((a,b)=>(a.sense||0)-(b.sense||0)||String(a.createdAt).localeCompare(String(b.createdAt))),w=>w.term,read).filter(g=>g.length>1):[];
 function tidyBar(l){const a=ofLang(l).filter(needPy).length,b=sameGroups(l,w=>w.reading).length;return a||b?`<div class="panel wauto"><span>${[a?`병음이 없는 단어 <b>${a}개</b>`:'',b?`나뉘어 저장된 단어 <b>${b}개</b>`:''].filter(Boolean).join(' · ')}</span><button type="button" class="btn" data-word-tidy="${l}">정리하기</button></div>`:''}
 const uq=a=>[...new Set(a.filter(x=>x!=null&&x!==''))];
 function mergeWords(g,read){const k=g[0],line=w=>{const h=headOf(w),t=String(w.meaning||'').slice(h?h.length+3:0);return t.split('\n').map(x=>x.replace(/^\s*\d+\.\s*/,'').trim()).filter(Boolean).map(x=>[h,x])},one=uq(g.map(headOf)).length<2&&(g.every(headOf)||!g.some(headOf));
  const L=uq(g.flatMap(line).map(([h,x])=>one||!h?x:h+' — '+x)),txt=L.length>1?L.map((x,i)=>`${i+1}. ${x}`).join('\n'):L[0]||'',pick=f=>g.map(w=>w[f]).find(x=>x!=null&&String(x).trim()!=='');
  const m={...k,meaning:(one&&headOf(k)?headOf(k)+' — ':'')+txt,reading:uq(g.flatMap(w=>D().reads(read(w)))).join(langOf(k)==='ja'?'・':' / '),createdAt:g.map(w=>w.createdAt).filter(Boolean).sort()[0]||k.createdAt,fav:g.some(w=>w.fav),status:g.some(w=>w.status==='done')?'done':k.status,importance:Math.max(...g.map(w=>w.importance||0)),intensity:Math.max(...g.map(w=>w.intensity||0))};
  ['cats','syn','ant','rel','pure','genre','mood','feel','dir','style','situ','assoc'].forEach(f=>{m[f]=uq(g.flatMap(w=>w[f]||[]))});['memo','works','nuance','alt','caution','cexample'].forEach(f=>{const t=uq(g.map(w=>String(w[f]||'').trim())).join('\n');if(t)m[f]=t});
  ['origin','pos','sub','eraWork','eraWord'].forEach(f=>{const x=pick(f);if(x!=null)m[f]=x});const ex=g.find(w=>String(w.example||'').trim());if(ex)['example','srcType','srcText'].forEach(f=>{m[f]=ex[f]});
  const r=[];g.flatMap(w=>w.dictRef||[]).forEach(x=>{if(!r.some(y=>y.k===x.k&&y.u===x.u))r.push(x)});m.dictRef=r;return m}
 const putWord=w=>{w.title=w.term+sup(w.sense);w.text=[w.meaning,w.reading,w.example,w.cexample].filter(Boolean).join(' ');return R().put(w)};
 async function tidySheet(l,btn){btn.disabled=true;await load();let py=null,note='';
  if(ofLang(l).some(needPy)){try{py=await D().pinyin()}catch(e){note=e.message+' 인터넷 연결을 확인하고 다시 눌러 주세요.'}}btn.disabled=false;
  const fill=py?ofLang(l).filter(needPy).map(w=>({w,r:py(w.term),on:true})).filter(x=>x.r):[],rd=w=>fill.find(x=>x.w.id===w.id)?.r||w.reading||'';
  /* 같은 한국어로 찾은 단어끼리만 미리 선택 — 글자만 같고 뜻이 다른 단어(長 cháng · zhǎng 등)를 잘못 합치지 않게 */
  const join=sameGroups(l,rd).map(g=>({g,m:mergeWords(g,rd),on:!!headOf(g[0])&&g.every(w=>headOf(w)===headOf(g[0]))}));
  if(!fill.length&&!join.length){toast(note||'정리할 단어가 없습니다.');return}
  const wrap=document.createElement('div');wrap.className='memo-sheet plan-sheet wtidy';wrap.tabIndex=-1;wrap.setAttribute('role','dialog');wrap.setAttribute('aria-modal','true');wrap.setAttribute('aria-label','단어 정리');document.body.append(wrap);document.body.classList.add('memo-open');let busy=false;
  const close=()=>{if(busy)return;wrap.remove();document.body.classList.remove('memo-open')},L=langName(l);
  const row=(k,i,on,a,b,c)=>`<button type="button" role="checkbox" class="dc-r" data-ti="${k}" data-v="${i}" aria-checked="${on}"><i aria-hidden="true">${on?'✓':''}</i><span><b>${a}</b> <em>${b}</em><small>${c}</small></span></button>`;
  const draw=()=>{const y=wrap.querySelector('.memo-panel')?.scrollTop||0,a=fill.filter(x=>x.on).length,b=join.filter(x=>x.on).length;
   wrap.innerHTML=`<div class="memo-panel plan-panel"><div class="memo-top"><button type="button" class="memo-x" data-ti="close" aria-label="닫기">✕</button><span class="memo-kind">${L} 단어 정리</span></div>${note?`<p class="dc-dup">${esc(note)}</p>`:''}
    ${join.length?`<section class="dc-g"><div><b>같은 단어 합치기</b><span>${join.length}개</span></div><p>뜻 · 분류 · 메모를 한 단어에 모읍니다. 나머지는 휴지통에서 30일 안에 되돌릴 수 있습니다.</p>${join.map((x,i)=>row('join',i,x.on,esc(x.m.term),`${esc(x.m.reading||'')} · ${x.g.length}개 → 1개`,esc(x.m.meaning).replace(/\n/g,'<br>')+(x.on||headOf(x.g[0])&&x.g.every(w=>headOf(w)===headOf(x.g[0]))?'':'<br>뜻이 다른 단어일 수 있어 선택하지 않았습니다.'))).join('')}</section>`:''}
    ${fill.length?`<section class="dc-g"><div><b>병음 채우기</b><span>${fill.length}개</span></div>${fill.map((x,i)=>row('fill',i,x.on,esc(x.w.term),esc(x.r),esc(String(x.w.meaning||'뜻 미입력').split('\n')[0].slice(0,60)))).join('')}</section>`:''}
    <div class="plan-actions"><button type="button" class="btn primary" data-ti="go" ${a+b&&!busy?'':'disabled'}>${busy?'정리하는 중…':`${a+b}개 정리`}</button></div></div>`;wrap.querySelector('.memo-panel').scrollTop=y};
  draw();wrap.focus();wrap.addEventListener('keydown',e=>{if(e.key==='Escape')close()});
  wrap.addEventListener('click',async e=>{const b=e.target.closest('[data-ti]');if(!b||busy)return;const k=b.dataset.ti,v=+b.dataset.v;if(k==='close')return close();
   if(k!=='go'){const x=(k==='fill'?fill:join)[v];x.on=!x.on;draw();wrap.querySelector(`[data-ti="${k}"][data-v="${v}"]`)?.focus({preventScroll:true});return}
   busy=true;draw();let nf=0,nj=0,bad='';
   try{await load();const now=id=>cache.words.find(w=>w.id===id);
    for(const x of fill.filter(x=>x.on)){const w=now(x.w.id);if(w&&needPy(w)){w.reading=x.r;await putWord(w);nf++}}
    for(const x of join.filter(x=>x.on)){const g=x.g.map(w=>now(w.id)).filter(Boolean);if(g.length<2)continue;const gone=g.slice(1).map(w=>w.id),m=mergeWords(g,w=>w.reading||rd(w)),rest=cache.words.filter(w=>w.term===m.term&&langOf(w)===l&&!g.some(y=>y.id===w.id));
     if(!rest.length)m.sense=0;await putWord(m);
     /* 캐릭터에 연결한 단어 카드는 합친 단어로 옮김 */
     for(const c of await R().all('character')){let hit=false;const secs=(c.secs||[]).map(s=>{if(!(s.words||[]).some(id=>gone.includes(id)))return s;hit=true;return {...s,words:[...new Set(s.words.map(id=>gone.includes(id)?m.id:id))]}});if(hit)await R().put({...c,secs})}
     for(const w of g.slice(1))await R().put({...w,deletedAt:new Date().toISOString()});await load();nj++}}
   catch(err){bad=err?.message||'저장하지 못했습니다.'}
   busy=false;close();toast([nj?`${nj}개 단어를 합쳤습니다.`:'',nf?`병음 ${nf}개를 채웠습니다.`:'',bad?`나머지는 정리하지 못했습니다. ${bad}`:''].filter(Boolean).join(' '));refresh()})}
 /* ── 클릭 ── */
 function openPage(area,id){const st=window.archiveArea;if(!st)return;st.item=id;if(area==='wcat')ui.q='';window.archiveShow?.(area)}
 document.addEventListener('click',e=>{const t=e.target;let b;const stop=()=>{e.preventDefault();e.stopImmediatePropagation()};
  if((b=t.closest('#crumb [data-area^="wcat:"]'))){stop();openPage('wcat',b.dataset.area.slice(5));return}
  if((b=t.closest('.word-sheet [data-word-open]'))){return}
  if((b=t.closest('[data-word-open]'))){stop();openPage('word',b.dataset.wordOpen);return}
  if((b=t.closest('[data-wcat-open]'))){stop();openPage('wcat',b.dataset.wcatOpen);return}
  if((b=t.closest('[data-word-new]'))){stop();{const wn=b.dataset.wordNew||'',lg=/^lang-/.test(wn),pc=parseCat(wn);wordSheet(null,{cat:lg?'':pc.id,lang:lg?wn.slice(5):pc.lang,term:b.dataset.term||''})};return}
  if((b=t.closest('[data-word-tidy]'))){stop();tidySheet(b.dataset.wordTidy,b);return}
  if((b=t.closest('[data-word-check]'))){stop();checkSheet(b.dataset.wordCheck,b);return}
  if((b=t.closest('[data-word-auto]'))){stop();autoAll(b.dataset.wordAuto,b);return}
  if((b=t.closest('[data-word-del]'))){stop();load().then(async()=>{const w=cache.words.find(x=>x.id===b.dataset.wordDel);if(!w||!confirm(`'${w.term}' 단어를 삭제할까요?`))return;await R().put({...w,deletedAt:new Date().toISOString()});toast('단어를 삭제했습니다.');window.archiveShow?.('story','words')});return}
  if((b=t.closest('[data-word-edit]'))){stop();load().then(()=>{const w=cache.words.find(x=>x.id===b.dataset.wordEdit);if(w)wordSheet(w)});return}
  if((b=t.closest('[data-wcat-edit]'))){stop();load().then(()=>{const c=cat(b.dataset.wcatEdit);if(c)catSheet(c)});return}
  if((b=t.closest('[data-wcat-new]'))){stop();catSheet(null,b.dataset.wcatNew);return}
  if((b=t.closest('[data-wf]'))){stop();const s=ui.f[b.dataset.wf];s.has(b.dataset.v)?s.delete(b.dataset.v):s.add(b.dataset.v);ui.open=true;refresh();return}
  if((b=t.closest('[data-wf-clear]'))){stop();Object.values(ui.f).forEach(s=>s.clear());refresh();return}
 },true);
 document.addEventListener('toggle',e=>{if(e.target.matches?.('details.wfilters'))ui.open=e.target.open},true);
 /* 단어 편집 창 안의 '같은 표제어' 버튼: 창을 닫고 그 단어로 이동 */
 document.addEventListener('click',e=>{const b=e.target.closest('.word-sheet [data-word-open]');if(!b)return;e.preventDefault();e.stopImmediatePropagation();const id=b.dataset.wordOpen;b.closest('.word-sheet')?.remove();document.body.classList.remove('memo-open');openPage('word',id)},true);
 window.archiveViews=Object.assign(window.archiveViews||{},{words:viewWords});
 window.archiveStory={tools:{load,cat,menus,kids,sup,today,dictName,words:()=>cache.words,recommend:recommendCats,rank:rankOf,parseCat,pos:x=>POSMAP[String(x||'').trim()]||(x?'기타':'')},load,wordSheet,catSheet,viewCatPage,viewWordPage,ui,MENUS,CATS};
})();
