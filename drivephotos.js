/* drivephotos-20261227: 사진을 Google Drive 폴더에 한 장씩 따로 저장
   - 화면과 이 기기 안의 자료는 예전 그대로(사진이 글 안에 들어 있음). Drive로 보낼 때만 사진을 떼고, 받을 때 다시 붙입니다
   - 사진 자리에는 cbhimg://지문.확장자 표시가 남습니다(지문 = 사진 내용의 SHA-256, 같은 사진은 한 번만 저장)
   - 사진은 내 드라이브 「Curated by Hide 사진」 폴더에 저장. 파일 이름이나 위치를 바꿔도 찾을 수 있게 파일 속성(appProperties)으로 찾습니다
   - 사진 파일을 자동으로 지우지 않습니다(지난 백업 사본이 같은 사진을 쓰기 때문) */
(()=>{
 if(window.SCRAP_GUEST_MODE||window.scrapDrivePhotos)return;
 const API='https://www.googleapis.com/drive/v3/files',UP='https://www.googleapis.com/upload/drive/v3/files';
 const FOLDER='Curated by Hide 사진',FOLDER_MIME='application/vnd.google-apps.folder',MIN=4000,PARALLEL=3;
 const EXT={'image/jpeg':'jpg','image/png':'png','image/webp':'webp','image/gif':'gif','image/svg+xml':'svg','image/avif':'avif','image/heic':'heic','image/bmp':'bmp'};
 const MIME=Object.fromEntries(Object.entries(EXT).map(([m,e])=>[e,m]));
 const REF=/cbhimg:\/\/([0-9a-f]{64})\.([a-z]{3,4})/g;
 const KIND={memo:'메모',diary:'일기',idea:'아이디어',person:'인물',character:'캐릭터',book:'책',bnote:'독서노트',board:'보드',pdoc:'프로젝트문서'};
 let request=null;                 // sync.js의 인증된 요청 함수: request(url,options,'response'면 응답 그대로)
 let remote=null;                  // 지문 → {id,trashed,explicit} (Drive에 있는 사진 목록)
 const session=new Map();          // 이번에 받은 사진. 중간에 끊겨도 다음에 이어서 받기 위함
 const sleep=t=>new Promise(r=>setTimeout(r,t));
 const enc=new TextEncoder();
 const hex=async s=>[...new Uint8Array(await crypto.subtle.digest('SHA-256',enc.encode(s)))].map(b=>b.toString(16).padStart(2,'0')).join('');
 const toBytes=b64=>{const s=atob(b64),a=new Uint8Array(s.length);for(let i=0;i<s.length;i++)a[i]=s.charCodeAt(i);return a};
 const toB64=a=>{let s='';for(let i=0;i<a.length;i+=32768)s+=String.fromCharCode.apply(null,a.subarray(i,i+32768));return btoa(s)};
 /* 글(JSON 문자열) 안의 사진 위치 찾기 */
 function scan(text){const out=[];let at=0;
  for(;;){const i=text.indexOf('data:image/',at);if(i<0)return out;
   const comma=text.indexOf(',',i);if(comma<0)return out;
   const m=comma-i<60&&/^data:(image\/[a-z0-9.+-]+);base64$/.exec(text.slice(i,comma));
   if(!m||!EXT[m[1]]){at=i+11;continue}
   const stop=/[^A-Za-z0-9+\/=]/g;stop.lastIndex=comma+1;const hit=stop.exec(text),end=hit?hit.index:text.length;
   if(end-comma>MIN)out.push({start:i,end,mime:m[1],b64:comma+1});at=end}}
 /* 사진 떼기: {text, photos(지문→{url,mime})}. only가 있으면 그 지문만 뗌 */
 async function pack(text,only){const photos=new Map(),parts=[];let at=0;
  for(const p of scan(text)){const url=text.slice(p.start,p.end);let good=false;
   try{const b=text.slice(p.b64,p.end);good=btoa(atob(b))===b}catch{}
   if(!good)continue;                                    // 되돌렸을 때 똑같지 않은 자료는 떼지 않음
   const h=await hex(url);if(only&&!only(h))continue;
   photos.set(h,{url,mime:p.mime});parts.push(text.slice(at,p.start),`cbhimg://${h}.${EXT[p.mime]}`);at=p.end}
  parts.push(text.slice(at));return {text:parts.join(''),photos}}
 const refs=text=>new Map([...text.matchAll(REF)].map(m=>[m[1],m[2]]));
 async function retry(fn){for(let n=0;;n++)try{return await fn()}catch(e){
   const again=e?.status===429||e?.status>=500||(e?.status===403&&/rateLimit/i.test(e.message))||(!e?.status&&e instanceof TypeError);
   if(!again||n>=3)throw e;await sleep(600*2**n)}}
 async function each(list,fn,tell){let i=0,done=0;tell?.(0,list.length);
  const run=async()=>{while(i<list.length){const x=list[i++];await fn(x);tell?.(++done,list.length)}};
  const r=await Promise.allSettled(Array.from({length:Math.min(PARALLEL,list.length)},run));
  const bad=r.find(x=>x.status==='rejected');if(bad)throw bad.reason}
 async function list(fresh){if(remote&&!fresh)return remote;
  const map=new Map(),q=encodeURIComponent("appProperties has { key='cbh' and value='photo' }");let page='';
  do{const r=await retry(()=>request(`${API}?q=${q}&fields=nextPageToken,files(id,trashed,explicitlyTrashed,appProperties)&pageSize=1000${page?'&pageToken='+encodeURIComponent(page):''}`));
   for(const f of r?.files||[]){const h=f.appProperties?.hash;if(!h)continue;const old=map.get(h);if(!old||old.trashed&&!f.trashed)map.set(h,{id:f.id,trashed:!!f.trashed,explicit:!!f.explicitlyTrashed})}
   page=r?.nextPageToken||''}while(page);
  return remote=map}
 async function folder(){const q=encodeURIComponent(`name='${FOLDER}' and mimeType='${FOLDER_MIME}'`);
  const fs=(await retry(()=>request(`${API}?q=${q}&orderBy=createdTime&fields=files(id,trashed)&pageSize=50`)))?.files||[];
  const live=fs.find(f=>!f.trashed);if(live)return live.id;
  if(fs[0]){try{await request(`${API}/${encodeURIComponent(fs[0].id)}?fields=id`,{method:'PATCH',headers:{'Content-Type':'application/json'},body:'{"trashed":false}'});return fs[0].id}catch{}}
  return (await request(`${API}?fields=id`,{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({name:FOLDER,mimeType:FOLDER_MIME,description:'Curated by Hide 사이트의 사진입니다. 지우면 다른 기기에서 사진이 보이지 않습니다.'})})).id}
 /* 드라이브에서 알아볼 수 있는 파일 이름. 메모 · 일기 등은 제목 대신 종류와 날짜만 */
 async function names(data){const out=new Map();
  for(const store of ['posts','records','folders'])for(const r of data[store]||[]){const t=JSON.stringify(r);let n=0;
   for(const p of scan(t)){const h=await hex(t.slice(p.start,p.end));n++;if(out.has(h))continue;
    const head=store==='records'?`${KIND[r.type]||'기록'}_${String(r.date||r.createdAt||'').slice(0,10)}`:`${store==='posts'?'스크랩':'폴더'}_${String(r.title||r.name||'').replace(/[\\/:*?"<>|\s]+/g,' ').trim().slice(0,40)}`;
    out.set(h,`${head}_${n}`)}}
  return out}
 /* 글에 쓰인 사진이 모두 Drive에 있게 함(없으면 올리고, 휴지통에 있으면 꺼냄) */
 async function ensure(photos,data,tell){if(!photos.size)return {uploaded:0};
  await list(true);
  if([...photos.keys()].some(h=>remote.get(h)?.trashed)){await folder();await list(true); // 폴더째 버렸으면 폴더를 되살린 뒤 다시 확인
   for(const h of photos.keys()){const f=remote.get(h);if(!f?.trashed)continue;
    if(!f.explicit){remote.delete(h);continue}
    try{await retry(()=>request(`${API}/${encodeURIComponent(f.id)}?fields=id`,{method:'PATCH',headers:{'Content-Type':'application/json'},body:'{"trashed":false}'}));f.trashed=false}catch{remote.delete(h)}}}
  const need=[...photos].filter(([h])=>!remote.has(h));if(!need.length)return {uploaded:0};
  const parent=await folder(),label=await names(data);
  await each(need,async([h,p])=>{const b='cbh'+Math.random().toString(36).slice(2);
   const meta={name:`${label.get(h)||'사진'}.${EXT[p.mime]}`,parents:[parent],mimeType:p.mime,appProperties:{cbh:'photo',hash:h}};
   const body=new Blob([`--${b}\r\nContent-Type: application/json; charset=UTF-8\r\n\r\n${JSON.stringify(meta)}\r\n--${b}\r\nContent-Type: ${p.mime}\r\n\r\n`,toBytes(p.url.slice(p.url.indexOf(',')+1)),`\r\n--${b}--`]);
   const f=await retry(()=>request(`${UP}?uploadType=multipart&fields=id`,{method:'POST',headers:{'Content-Type':'multipart/related; boundary='+b},body}));
   if(!f?.id)throw Error('사진을 저장했다는 응답을 받지 못했습니다.');remote.set(h,{id:f.id,trashed:false})},tell);
  return {uploaded:need.length}}
 /* 사진 붙이기: 이 기기에 이미 있는 사진(have)은 받지 않음. 못 찾은 사진은 표시를 그대로 남겨 나중에 되살릴 수 있게 함 */
 async function unpack(text,have,tell){const want=refs(text);if(!want.size)return {text,missing:0,got:0};
  const known=new Map();for(const t of have||[])for(const [h,p] of (await pack(t)).photos)known.set(h,p.url);
  for(const [h,u] of session)known.set(h,u);
  const need=[...want].filter(([h])=>!known.has(h));let missing=0;
  if(need.length){await list(true);
   await each(need,async([h,ext])=>{const f=remote.get(h);if(!f){missing++;return}
    let res;try{res=await retry(async()=>new Uint8Array(await (await request(`${API}/${encodeURIComponent(f.id)}?alt=media`,{},'response')).arrayBuffer()))}catch(e){if(e?.status===404){missing++;return}throw e}
    const url=`data:${MIME[ext]};base64,${toB64(res)}`;if(await hex(url)!==h){missing++;return}
    known.set(h,url);session.set(h,url)},tell)}
  return {text:text.replace(REF,(m,h)=>known.get(h)||m),missing,got:need.length-missing}}
 window.scrapDrivePhotos={FOLDER,scan,pack,unpack,ensure,refs,
  use:fn=>{request=fn},reset:()=>{remote=null;session.clear()},settled:()=>session.clear(),
  /* 매일 사본용: Drive에 확실히 있는 사진만 떼고, 나머지는 사본 안에 그대로 둠 */
  forCopy:async text=>{if(!scan(text).length)return text;const l=await list();return (await pack(text,h=>l.has(h)&&!l.get(h).trashed)).text}};
})();
