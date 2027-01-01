/* areas-20261218 · memo-20261218: 새 기록 저장소 (메모·일기·아이디어·할 일·프로젝트·목표·단어)
   - 스크랩 저장소(personal-scrap-hub-v1)와 완전히 분리된 별도 저장소
   - 게스트 게시(스크랩만)에는 포함되지 않음 */
(()=>{
 if(window.SCRAP_GUEST_MODE)return;
 const NAME='personal-archive-records-v1',STORE='records',TYPES=['memo','diary','idea','task','project','goal','word','wcat','character','relation','person','pcat','mfolder','setting','book','bcol','bnote','kitem','board','pdoc','cnote']; /* people-20261219: 실존 인물 · 인물 하위 분류 */ /* story-20261218: 단어·분류(+ 다음 단계 캐릭터·관계도) */
 let dbp=null;
 const open=()=>dbp||(dbp=new Promise((ok,no)=>{const r=indexedDB.open(NAME,1);
  r.onupgradeneeded=()=>{const d=r.result;if(!d.objectStoreNames.contains(STORE)){const s=d.createObjectStore(STORE,{keyPath:'id'});s.createIndex('type','type');s.createIndex('date','date')}};
  r.onsuccess=()=>ok(r.result);r.onerror=()=>{dbp=null;no(r.error)}}));
 const tx=async(mode,fn)=>{const d=await open();return new Promise((ok,no)=>{const t=d.transaction(STORE,mode),q=fn(t.objectStore(STORE));t.oncomplete=()=>ok(q?.result);t.onerror=()=>no(t.error)})};
 const valid=r=>r&&typeof r.id==='string'&&r.id&&TYPES.includes(r.type);
 /* memo-20261218: 스크랩과 같은 방식으로 저장 — Google Drive 동기화(sync.js)가 있으면 그 사본에, 없으면 이 기기 저장소에 */
 const S=()=>window.scrapSync;
 /* Drive 사본(로그인 또는 마지막 사본)이 있을 때만 그 사본에 저장 — 순수 로컬 사용자는 이 기기 저장소 사용 */
 const viaSync=async()=>{const s=S();try{return !!(s?.put&&(s.active||await s.hasOfflineCache?.()))}catch{return false}};
 const readAll=async()=>{const s=S();
  if(s?.getAll){try{return (await s.getAll('records'))||[]}catch(e){if(s.active)throw e}}
  const cached=await s?.offlineGetAll?.('records').catch?.(()=>null);
  return cached??((await tx('readonly',st=>st.getAll()))||[])};
 window.archiveRecords={
  types:TYPES,
  all:async type=>(await readAll()).filter(r=>!r.deletedAt&&(!type||r.type===type)),
  allRaw:readAll,
  put:async rec=>{if(!valid(rec))throw Error('기록 형식이 올바르지 않습니다.');const now=new Date().toISOString();const r={...rec,createdAt:rec.createdAt||now,updatedAt:now};
   if(await viaSync())await S().put('records',r);else await tx('readwrite',st=>st.put(r));return r},
  remove:async id=>{if(await viaSync())return S().del('records',id);return tx('readwrite',st=>st.delete(id))},
  count:async type=>(await window.archiveRecords.all(type)).length,
  importMany:async list=>{const ok=(list||[]).filter(valid);
   if(await viaSync()){for(const r of ok)await S().put('records',r)}else if(ok.length)await tx('readwrite',st=>{let q;ok.forEach(r=>q=st.put(r));return q});return ok.length}
 };
})();
