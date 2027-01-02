/* projfiles-20270102: 프로젝트 파일 첨부 — 파일은 내 드라이브 project / 프로젝트명 폴더에 원본 그대로 저장
   - 프로젝트 기록의 files [{id,driveId,name,size,at,docId}]에는 목록만 저장(파일 내용은 기기 · 백업 JSON에 없음)
   - ✕는 목록에서만 뺌. Drive 파일은 지우지 않음
   - 폴더는 파일 속성(appProperties)으로 찾으므로 Drive에서 옮겨도 다시 찾고, 프로젝트 이름이 바뀌면 폴더 이름도 맞춤
   - 필요한 권한은 기존 drive.file 그대로(이 사이트가 만든 파일 · 폴더만) */
(()=>{
 if(window.SCRAP_GUEST_MODE||window.archiveFiles)return;
 const API='https://www.googleapis.com/drive/v3/files',UP='https://www.googleapis.com/upload/drive/v3/files';
 const DIR='application/vnd.google-apps.folder',ROOT='project',MAX=100*1024*1024;
 const R=()=>window.archiveRecords;
 const esc=s=>String(s??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
 const uid=()=>crypto.randomUUID?.()||Date.now()+'-'+Math.random().toString(36).slice(2);
 const size=n=>n>=1048576?(n/1048576).toFixed(1)+'MB':Math.max(1,Math.round(n/1024))+'KB';
 const day=s=>{const d=new Date(s);return isNaN(d)?'':`${d.getMonth()+1}월 ${d.getDate()}일`};
 const dirName=p=>(String(p.title||'').replace(/[\u0000-\u001f]+/g,' ').trim()||'제목 없는 프로젝트').slice(0,120);
 const ready=()=>!!window.scrapDriveReady?.();
 const req=(...a)=>window.scrapDriveRequest(...a);
 const json=(method,body)=>({method,headers:{'Content-Type':'application/json; charset=UTF-8'},body:JSON.stringify(body)});
 function toast(t){let el=document.getElementById('planToast');if(!el){el=document.createElement('div');el.id='planToast';el.className='plan-toast';el.setAttribute('aria-live','polite');document.body.append(el)}
  el.textContent=t;el.classList.add('show');clearTimeout(el._t);el._t=setTimeout(()=>el.classList.remove('show'),3600)}
 const project=async id=>(await R().all('project')).find(x=>x.id===id);
 /* 최신 기록을 다시 읽어 files만 바꿈 */
 async function edit(id,fn){const p=await project(id);if(!p)throw Error('프로젝트를 찾지 못했습니다.');fn(p);const r=await R().put(p);window.archiveProjTabs?.setFiles(id,p.files);return r}
 const find=async q=>((await req(`${API}?q=${encodeURIComponent(q+` and mimeType='${DIR}' and trashed=false`)}&orderBy=createdTime&fields=files(id,name)&pageSize=10`))?.files||[])[0];
 const make=(name,appProperties,parent,description)=>req(`${API}?fields=id,name`,json('POST',{name,mimeType:DIR,appProperties,...(parent?{parents:[parent]}:{}),description}));
 async function rootDir(){return await find("appProperties has { key='cbh' and value='projroot' }")||make(ROOT,{cbh:'projroot'},'','Curated by Hide 프로젝트 첨부 파일')}
 const findDir=pid=>find(`appProperties has { key='cbhproj' and value='${String(pid).replace(/[^\w-]/g,'')}' }`);
 async function projectDir(p){const name=dirName(p);let d=await findDir(p.id);
  if(!d)d=await make(name,{cbhproj:String(p.id).replace(/[^\w-]/g,'')},(await rootDir()).id,'Curated by Hide 프로젝트 파일. 지우면 사이트에서 열 수 없습니다.');
  else if(d.name!==name)await req(`${API}/${encodeURIComponent(d.id)}?fields=id`,json('PATCH',{name}));
  return d.id}
 async function upload(file,parent){
  const start=await req(`${UP}?uploadType=resumable&fields=id`,{method:'POST',headers:{'Content-Type':'application/json; charset=UTF-8','X-Upload-Content-Type':file.type||'application/octet-stream'},body:JSON.stringify({name:file.name,parents:[parent],appProperties:{cbh:'projfile'}})},'response');
  const url=start.headers.get('Location');if(!url)throw Error('업로드 주소를 받지 못했습니다.');
  const res=await req(url,{method:'PUT',headers:{'Content-Type':file.type||'application/octet-stream'},body:file},'response');
  const f=await res.json();if(!f?.id)throw Error('파일을 저장했다는 응답을 받지 못했습니다.');return f.id}
 /* ── 올리기: 한 번에 하나씩(폴더가 두 번 만들어지지 않게) ── */
 const pending=[];let chain=Promise.resolve();
 function attach(pid,list,docId=''){for(const file of list){
   if(!file.size){toast(`'${file.name}' 은 빈 파일이라 올리지 않았습니다.`);continue}
   if(file.size>MAX){toast(`'${file.name}' 은 100MB를 넘어 올리지 않았습니다.`);continue}
   const job={key:uid(),pid,docId,file,error:''};pending.push(job);chain=chain.then(()=>run(job))}
  paint()}
 async function run(job){if(!pending.includes(job))return;job.error='';paint();
  try{if(!ready())throw Error('Google 계정으로 로그인해 주세요.');const p=await project(job.pid);if(!p)throw Error('프로젝트를 찾지 못했습니다.');
   job.driveId=job.driveId||await upload(job.file,await projectDir(p));
   await edit(job.pid,x=>{x.files=[...(x.files||[]),{id:job.key,driveId:job.driveId,name:job.file.name,size:job.file.size,at:new Date().toISOString(),...(job.docId?{docId:job.docId}:{})}];x.fileDir=dirName(x)});
   pending.splice(pending.indexOf(job),1);toast(`'${job.file.name}' 저장 · Drive project / ${dirName(p)}`)}
  catch(e){job.error=String(e?.message||e).slice(0,100);toast('파일을 저장하지 못했습니다. '+job.error)}
  paint()}
 const retry=key=>{const j=pending.find(x=>x.key===key);if(j){j.error='';chain=chain.then(()=>run(j));paint()}};
 /* ── 보이기 ── */
 const KINDS=[[/\.pdf$/i,'PDF','#C8402C'],[/\.(png|jpe?g|gif|webp|heic|svg)$/i,'IMG','#0E7A6C'],[/\.(xlsx?|csv|numbers)$/i,'XLS','#187A41'],[/\.(docx?|hwpx?|txt|md|pages)$/i,'DOC','#1E50E6'],[/\.(pptx?|key)$/i,'PPT','#C05A14'],[/\.(zip|7z|rar)$/i,'ZIP','#6B3FC0'],[/\.(mp4|mov|mp3|m4a|wav)$/i,'AV','#9A3A7A']];
 const icon=n=>{const k=KINDS.find(x=>x[0].test(n));const t=k?k[1]:'FILE',c=k?k[2]:'#4A5878';return `<i class="pf-ic" style="color:${c};background:${c}18" aria-hidden="true">${t}</i>`};
 const row=(f,pid,sub)=>{const ok=/^[\w-]+$/.test(f.driveId||'');return `<div class="pf-row">${icon(f.name)}<span class="pf-t"><b>${esc(f.name)}</b><small>${size(f.size||0)} · ${day(f.at)}${sub?' · '+esc(sub):''}</small></span>${ok?`<a class="btn" href="https://drive.google.com/file/d/${f.driveId}/view" target="_blank" rel="noopener noreferrer">열기</a>`:''}<button type="button" class="btn" data-pfile="remove" data-p="${esc(pid)}" data-v="${esc(f.id)}" aria-label="${esc(f.name)} 목록에서 빼기">✕</button></div>`};
 const wait=j=>`<div class="pf-row">${icon(j.file.name)}<span class="pf-t"><b>${esc(j.file.name)}</b><small class="${j.error?'pf-bad':''}">${j.error?esc(j.error):'올리는 중… 이 화면을 닫지 말아 주세요'}</small></span>${j.error?`<button type="button" class="btn" data-pfile="retry" data-v="${j.key}">다시</button><button type="button" class="btn" data-pfile="drop" data-v="${j.key}" aria-label="올리기 취소">✕</button>`:''}</div>`;
 /* data-pf-box="project"(자료 탭) | "doc"(문서 창) 자리만 다시 그림 — 다른 입력칸은 건드리지 않음 */
 let turn=0;
 async function paint(){const boxes=[...document.querySelectorAll('[data-pf-box]')];if(!boxes.length||!R())return;const n=++turn;
  const all=await R().all('project'),docs=await R().all('pdoc');if(n!==turn)return;
  for(const box of boxes){const pid=box.dataset.p,doc=box.dataset.pfBox==='doc'?box.dataset.d:'',p=all.find(x=>x.id===pid);if(!p)continue;
   const list=(p.files||[]).filter(f=>!doc||f.docId===doc).sort((a,b)=>String(b.at).localeCompare(String(a.at))),jobs=pending.filter(j=>j.pid===pid&&(!doc||j.docId===doc));
   const rows=jobs.map(wait).join('')+list.map(f=>{const d=!doc&&f.docId&&docs.find(x=>x.id===f.docId&&!x.deletedAt);return row(f,pid,d?'문서: '+(d.title||'제목 없음'):'Drive에 보관됨')}).join('');
   const add=`<button type="button" class="btn" data-pfile="add" data-p="${esc(pid)}"${doc?` data-d="${esc(doc)}"`:''}>${doc?'📎':'＋'} 파일 첨부</button>`;
   box.innerHTML=doc?`<div class="pf-h"><b>첨부 파일 ${list.length||''}</b>${add}</div>${rows}`
    :`<div class="pday-h"><h4>파일 <span>${list.length}</span></h4>${add}</div>${list.length||jobs.length?`<p class="pf-path">📁 내 드라이브 › ${ROOT} › ${esc(dirName(p))}</p>${rows}`:`<p class="pday-none">올린 파일은 내 드라이브의 ${ROOT} / ${esc(dirName(p))} 폴더에 보관됩니다.</p>`}`}
  for(const p of all)if(boxes.some(b=>b.dataset.p===p.id))syncName(p)}
 /* 프로젝트 이름을 바꾼 뒤 폴더 이름 맞추기 (로그인했을 때, 실패하면 다음에 다시) */
 const naming=new Set();
 async function syncName(p){const name=dirName(p);if(!p.fileDir||p.fileDir===name||!ready()||naming.has(p.id))return;naming.add(p.id);
  try{const d=await findDir(p.id);if(d){await req(`${API}/${encodeURIComponent(d.id)}?fields=id`,json('PATCH',{name}));await edit(p.id,x=>{x.fileDir=name})}}catch{}finally{naming.delete(p.id)}}
 /* 파일 고르기 창. before(): 문서 창이 먼저 저장하고 문서 id를 돌려줌 */
 function pick(pid,docId){if(!ready()){toast('파일을 올리려면 화면 아래에서 Google 계정으로 로그인해 주세요.');return}
  document.getElementById('pfInput')?.remove();const i=document.createElement('input');i.type='file';i.multiple=true;i.id='pfInput';i.hidden=true;
  i.addEventListener('change',async()=>{const l=[...i.files];i.remove();if(!l.length)return;
   if(docId&&!await window.archiveProjDoc?.ensureSaved(docId,l[0].name)){toast('문서를 먼저 저장하지 못했습니다. 다시 시도해 주세요.');return}
   attach(pid,l,docId)});document.body.append(i);i.click()}
 document.addEventListener('click',async e=>{const b=e.target.closest?.('[data-pfile]');if(!b)return;e.preventDefault();const k=b.dataset.pfile,v=b.dataset.v;
  if(k==='add')return pick(b.dataset.p,b.dataset.d||'');
  if(k==='retry')return retry(v);
  if(k==='drop'){const i=pending.findIndex(x=>x.key===v);if(i>=0)pending.splice(i,1);return paint()}
  if(k==='remove'){const p=await project(b.dataset.p),f=p?.files?.find(x=>x.id===v);if(!f||!confirm(`'${f.name}' 파일을 목록에서 뺄까요?\n내 드라이브의 파일은 지워지지 않습니다.`))return;
   try{await edit(p.id,x=>{x.files=(x.files||[]).filter(y=>y.id!==v)});toast('목록에서 뺐습니다. 파일은 Drive에 남아 있습니다.')}catch(err){toast('빼지 못했습니다. '+(err?.message||''))}paint()}});
 addEventListener('beforeunload',e=>{if(pending.some(j=>!j.error)){e.preventDefault();e.returnValue=''}});
 window.archiveFiles={attach,paint,syncName,MAX};
})();
