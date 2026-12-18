/* areas-20261218: 새 기록 저장소 (메모·일기·아이디어·할 일·프로젝트·목표)
   - 스크랩 저장소(personal-scrap-hub-v1)와 완전히 분리된 별도 저장소
   - 게스트 게시(스크랩만)에는 포함되지 않음 */
(()=>{
 if(window.SCRAP_GUEST_MODE)return;
 const NAME='personal-archive-records-v1',STORE='records',TYPES=['memo','diary','idea','task','project','goal'];
 let dbp=null;
 const open=()=>dbp||(dbp=new Promise((ok,no)=>{const r=indexedDB.open(NAME,1);
  r.onupgradeneeded=()=>{const d=r.result;if(!d.objectStoreNames.contains(STORE)){const s=d.createObjectStore(STORE,{keyPath:'id'});s.createIndex('type','type');s.createIndex('date','date')}};
  r.onsuccess=()=>ok(r.result);r.onerror=()=>{dbp=null;no(r.error)}}));
 const tx=async(mode,fn)=>{const d=await open();return new Promise((ok,no)=>{const t=d.transaction(STORE,mode),q=fn(t.objectStore(STORE));t.oncomplete=()=>ok(q?.result);t.onerror=()=>no(t.error)})};
 const valid=r=>r&&typeof r.id==='string'&&r.id&&TYPES.includes(r.type);
 window.archiveRecords={
  types:TYPES,
  all:async type=>{const list=await tx('readonly',s=>s.getAll());return (list||[]).filter(r=>!r.deletedAt&&(!type||r.type===type))},
  allRaw:async()=>(await tx('readonly',s=>s.getAll()))||[],
  put:async rec=>{if(!valid(rec))throw Error('기록 형식이 올바르지 않습니다.');const now=new Date().toISOString();const r={...rec,createdAt:rec.createdAt||now,updatedAt:now};await tx('readwrite',s=>s.put(r));return r},
  remove:async id=>tx('readwrite',s=>s.delete(id)),
  count:async type=>(await window.archiveRecords.all(type)).length,
  importMany:async list=>{const ok=(list||[]).filter(valid);if(ok.length)await tx('readwrite',s=>{let q;ok.forEach(r=>q=s.put(r));return q});return ok.length}
 };
})();
