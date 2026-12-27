/* drivecopy-20261220: Google Drive에 '보이는 사본' 자동 저장
   - 원본은 지금처럼 앱 전용 숨김 폴더(curated-by-hide-v1.json)에 그대로 둡니다
   - '지금 동기화'가 끝날 때마다 내 드라이브의 「Curated by Hide 백업」 폴더에 같은 내용의 사본을 저장합니다
   - 하루에 파일 1개(같은 날 여러 번 동기화하면 그날 파일만 새 내용으로 바뀜), 최근 30일치 보관
   - 30일이 지난 사본은 드라이브 휴지통으로 옮김(구글이 30일 뒤 자동으로 비움)
   - 사본은 '백업 관리 → 가져오기'로 그대로 되살릴 수 있는 형식입니다
   - 필요한 권한: drive.file (이 사이트가 만든 파일만 보고 쓸 수 있음 · 내 드라이브의 다른 파일은 접근 불가)
   - 사본 저장에 실패해도 원본 동기화에는 영향이 없습니다 */
(()=>{
 if(window.SCRAP_GUEST_MODE||window.scrapDriveCopy)return;
 const API='https://www.googleapis.com/drive/v3/files',UP='https://www.googleapis.com/upload/drive/v3/files';
 const FOLDER='Curated by Hide 백업',PREFIX='curated-by-hide-백업-',KEEP=30,LAST='drive-copy-last-v1';
 const FOLDER_MIME='application/vnd.google-apps.folder';
 const pad=n=>String(n).padStart(2,'0');
 const ymd=d=>`${d.getFullYear()}-${pad(d.getMonth()+1)}-${pad(d.getDate())}`;
 const qs=s=>"'"+String(s).replace(/\\/g,'\\\\').replace(/'/g,"\\'")+"'";
 const kb=n=>n>=1048576?(n/1048576).toFixed(1)+'MB':Math.max(1,Math.round(n/1024))+'KB';
 const readLast=()=>{try{return JSON.parse(localStorage.getItem(LAST)||'null')}catch{return null}};
 const writeLast=v=>{try{localStorage.setItem(LAST,JSON.stringify(v))}catch{}};
 /* 동기화 화면에 사본 상태 한 줄 */
 function show(){const panel=document.getElementById('syncPanel');if(!panel)return;
  let el=document.getElementById('cbhDriveCopy');
  if(!el){el=document.createElement('p');el.id='cbhDriveCopy';el.className='hint drive-copy';el.setAttribute('aria-live','polite');
   const after=document.getElementById('cbhLocalSyncState')||document.getElementById('syncStatus');if(after)after.after(el);else panel.appendChild(el)}
  const l=readLast();
  el.textContent=!l?`📁 보이는 사본: 아직 없음 · '지금 동기화'를 누르면 내 드라이브 「${FOLDER}」 폴더에 저장됩니다 (최근 ${KEEP}일치 보관)`
   :l.ok?`📁 보이는 사본: ${l.at} 저장 · 「${FOLDER}」 폴더의 ${l.name} (${l.size}) · 최근 ${KEEP}일치 보관${l.trashed?` · 오래된 사본 ${l.trashed}개 휴지통으로`:''}`
   :`📁 보이는 사본 저장 실패 (${l.at}): ${l.err} · 원본 동기화는 정상입니다`;
  el.classList.toggle('bad',!!l&&!l.ok)}
 async function backupFolder(request){
  const fq=encodeURIComponent(`name=${qs(FOLDER)} and mimeType=${qs(FOLDER_MIME)} and trashed=false`);
  let folder=((await request(`${API}?q=${fq}&fields=files(id,name)&pageSize=10`))?.files||[])[0];
  if(!folder)folder=await request(`${API}?fields=id,name`,{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({name:FOLDER,mimeType:FOLDER_MIME})});
  return folder}
 /* 사진 분리 저장으로 바꾸기 전 원본을 한 번 보관(30일 정리 대상이 아님 · '가져오기'로 되살릴 수 있는 형식) */
 window.scrapDriveKeepOriginal=async(old,request,now=new Date())=>{
  const folder=await backupFolder(request),name='사진 분리 전 원본-'+ymd(now)+'.json';
  const nq=encodeURIComponent(`name=${qs(name)} and ${qs(folder.id)} in parents and trashed=false`);
  if(((await request(`${API}?q=${nq}&fields=files(id)&pageSize=1`))?.files||[])[0])return;
  const b='cbh'+Math.random().toString(36).slice(2),body=JSON.stringify({...old,version:1,exportedAt:ymd(now),records:old?.records||[]});
  await request(`${UP}?uploadType=multipart&fields=id`,{method:'POST',headers:{'Content-Type':`multipart/related; boundary=${b}`},body:`--${b}\r\nContent-Type: application/json; charset=UTF-8\r\n\r\n${JSON.stringify({name,parents:[folder.id],mimeType:'application/json'})}\r\n--${b}\r\nContent-Type: application/json; charset=UTF-8\r\n\r\n${body}\r\n--${b}--`})};
 /* 사본 저장: snap = 동기화가 끝난 Drive 원본 내용, request = sync.js의 인증된 요청 함수 */
 async function saveCopy(snap,request,now=new Date()){
  const today=ymd(now),name=PREFIX+today+'.json';
  try{
   const payload={version:1,exportedAt:today,copyOf:'curated-by-hide-v1.json',savedAt:now.toISOString(),folders:snap?.folders||[],posts:snap?.posts||[],records:snap?.records||[]};
   /* drivephotos-20261227: 사진 폴더에 있는 사진은 표시만 남겨 사본을 작게 만듦 */
   let body=JSON.stringify(payload);const slim=await window.scrapDrivePhotos?.forCopy(body);if(slim&&slim!==body)body=JSON.stringify({...JSON.parse(slim),version:3,photos:'내 드라이브 「'+window.scrapDrivePhotos.FOLDER+'」 폴더'});
   /* 1) 폴더 찾기 → 없으면 만들기 */
   const folder=await backupFolder(request);
   /* 2) 오늘 파일이 있으면 내용만 바꾸고, 없으면 새로 만들기 */
   const nq=encodeURIComponent(`name=${qs(name)} and ${qs(folder.id)} in parents and trashed=false`);
   const same=((await request(`${API}?q=${nq}&fields=files(id,name)&pageSize=10`))?.files||[])[0];
   if(same)await request(`${UP}/${encodeURIComponent(same.id)}?uploadType=media&fields=id`,{method:'PATCH',headers:{'Content-Type':'application/json; charset=UTF-8'},body});
   else{const b='cbh'+Math.random().toString(36).slice(2);
    const multi=`--${b}\r\nContent-Type: application/json; charset=UTF-8\r\n\r\n${JSON.stringify({name,parents:[folder.id],mimeType:'application/json',description:'Curated by Hide 보이는 사본 · 원본은 앱 전용 숨김 폴더에 있습니다'})}\r\n--${b}\r\nContent-Type: application/json; charset=UTF-8\r\n\r\n${body}\r\n--${b}--`;
    await request(`${UP}?uploadType=multipart&fields=id`,{method:'POST',headers:{'Content-Type':`multipart/related; boundary=${b}`},body:multi})}
   /* 3) 30일이 지난 사본은 휴지통으로 */
   const cut=new Date(now.getFullYear(),now.getMonth(),now.getDate()-(KEEP-1)),cutS=ymd(cut);
   const lq=encodeURIComponent(`${qs(folder.id)} in parents and trashed=false`);
   const all=(await request(`${API}?q=${lq}&fields=files(id,name)&pageSize=200`))?.files||[];
   let trashed=0;
   for(const f of all){const m=String(f.name||'').match(/^curated-by-hide-백업-(\d{4}-\d{2}-\d{2})\.json$/);if(!m||m[1]>=cutS)continue;
    await request(`${API}/${encodeURIComponent(f.id)}?fields=id`,{method:'PATCH',headers:{'Content-Type':'application/json'},body:JSON.stringify({trashed:true})});trashed++}
   const r={ok:true,at:now.toLocaleString('ko-KR',{month:'numeric',day:'numeric',hour:'2-digit',minute:'2-digit'}),name,size:kb(new Blob([body]).size),trashed};
   writeLast(r);show();return r}
  catch(e){const m=String(e?.message||e);
   const err=/접근 거부|403|insufficient/i.test(m)?'사본 저장 권한이 아직 없습니다. Google 로그아웃 후 다시 로그인해 「Drive 파일」 권한을 허용해 주세요'
    :/인증 만료|401/.test(m)?'로그인이 만료되었습니다. 다시 로그인해 주세요':m.slice(0,120);
   const r={ok:false,at:now.toLocaleString('ko-KR',{month:'numeric',day:'numeric',hour:'2-digit',minute:'2-digit'}),err};writeLast(r);show();return r}}
 let chain=Promise.resolve();   // 동기화를 연달아 눌러도 사본은 하나씩 차례로 저장
 window.scrapDriveCopy=(snap,request,now)=>chain=chain.then(()=>saveCopy(snap,request,now));
 window.scrapDriveCopyInfo={FOLDER,PREFIX,KEEP,show};
 const start=()=>{show();const p=document.getElementById('syncPanel');if(p)new MutationObserver(()=>{if(!document.getElementById('cbhDriveCopy'))show()}).observe(p,{childList:true,subtree:true})};
 if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',start);else start();
 const css=document.createElement('style');css.id='drivecopy-20261220-css';css.textContent='#cbhDriveCopy.bad{color:#C0392B}';document.head.appendChild(css);
})();
