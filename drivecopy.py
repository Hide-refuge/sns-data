# 웹사이트 개선 · 구글 드라이브 '보이는 사본' 자동 저장 (drivecopy-20261220)
# - 원본은 지금처럼 앱 전용 숨김 폴더에 그대로 (바뀌지 않음)
# - '지금 동기화'가 끝날 때마다 내 드라이브 「Curated by Hide 백업」 폴더에 사본 저장
# - 하루 1개(같은 날은 그날 파일만 새 내용으로) · 최근 30일치 보관 · 30일 지난 사본은 드라이브 휴지통으로
# - 사본은 '백업 관리 → 가져오기'로 되살릴 수 있는 형식
# - 권한 추가: drive.file (이 사이트가 만든 파일만 접근 가능)
# ※ 새 파일: drivecopy.js / 바뀌는 파일: sync.js(동기화 끝에 사본 저장 한 줄) · sync-config.js(권한 추가) · index.html
#    게스트 화면(guest-app.html) 수정 없음 · 기존 데이터 그대로
# 사용: 사이트 폴더에서 python3 drivecopy.py  (여러 번 실행해도 결과 같음)
# 되돌리기: 만들어진 .bak 파일로 index.html · sync.js · sync-config.js 복원, drivecopy.js 삭제
import pathlib, shutil, sys, datetime, hashlib

MARK = 'drivecopy-20261220'
idx, guest = pathlib.Path('index.html'), pathlib.Path('guest-app.html')
sj, sc = pathlib.Path('sync.js'), pathlib.Path('sync-config.js')
for f in (idx, guest, sj, sc, pathlib.Path('records.js')):
    if not f.exists(): sys.exit(f'{f}을(를) 찾지 못했습니다. 사이트 폴더(sns-data)에서 실행해 주세요. 중단합니다.')
s = idx.read_text(encoding='utf-8')
g_md5 = hashlib.md5(guest.read_bytes()).hexdigest()
stamp = datetime.datetime.now().strftime('%Y%m%d-%H%M%S')
changed = []
if 'datein.js?v=icon-20261220' not in s:
    sys.exit('index.html에 날짜 직접 입력 · 인물 아이콘(icon) 적용 내용이 없습니다. main 최신 내용에서 브랜치를 만들었는지 확인해 주세요. 중단합니다.')

FILES = {
 'drivecopy.js': r'''/* drivecopy-20261220: Google Drive에 '보이는 사본' 자동 저장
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
 /* 사본 저장: snap = 동기화가 끝난 Drive 원본 내용, request = sync.js의 인증된 요청 함수 */
 async function saveCopy(snap,request,now=new Date()){
  const today=ymd(now),name=PREFIX+today+'.json';
  try{
   const payload={version:1,exportedAt:today,copyOf:'curated-by-hide-v1.json',savedAt:now.toISOString(),folders:snap?.folders||[],posts:snap?.posts||[],records:snap?.records||[]};
   const body=JSON.stringify(payload);
   /* 1) 폴더 찾기 → 없으면 만들기 */
   const fq=encodeURIComponent(`name=${qs(FOLDER)} and mimeType=${qs(FOLDER_MIME)} and trashed=false`);
   let folder=((await request(`${API}?q=${fq}&fields=files(id,name)&pageSize=10`))?.files||[])[0];
   if(!folder)folder=await request(`${API}?fields=id,name`,{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({name:FOLDER,mimeType:FOLDER_MIME})});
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
''',
}
for name, body in FILES.items():
    p = pathlib.Path(name)
    if not p.exists() or p.read_text(encoding='utf-8') != body:
        p.write_text(body, encoding='utf-8'); changed.append(name)

def patch(path, pairs, tag):
    t = path.read_text(encoding='utf-8'); t0 = t
    for old, new in pairs:
        if new in t: continue
        assert t.count(old) == 1, f'{path}에서 고칠 위치를 찾지 못했습니다: {old[:60]} — 중단합니다.'
        t = t.replace(old, new)
    if t != t0:
        shutil.copy(path, f'{path.name}.before-{tag}-{stamp}.bak')
        path.write_text(t, encoding='utf-8'); changed.append(path.name)

patch(sj, [
 ("await window.scrapRefresh?.();await window.scrapFontCloudRefresh?.();syncState();\n }catch(e){msg('동기화 중단: '",
  "await window.scrapRefresh?.();await window.scrapFontCloudRefresh?.();syncState();\n  window.scrapDriveCopy?.(clone(snapshot),request); /* drivecopy-20261220: 내 드라이브에 보이는 사본 저장(실패해도 동기화에는 영향 없음) */\n }catch(e){msg('동기화 중단: '"),
 ("<p class=\"hint\">Drive의 앱 전용 숨김 저장소에 저장합니다.",
  "<p class=\"hint\">Drive의 앱 전용 숨김 저장소에 저장하고, 동기화할 때마다 내 드라이브 「Curated by Hide 백업」 폴더에 보이는 사본(최근 30일)을 남깁니다."),
], 'drivecopy')
patch(sc, [
 ("scope: 'https://www.googleapis.com/auth/drive.appdata'\n",
  "scope: 'https://www.googleapis.com/auth/drive.appdata https://www.googleapis.com/auth/drive.file' // drivecopy-20261220: 보이는 사본 저장용 권한(이 사이트가 만든 파일만)\n"),
], 'drivecopy')

s0 = s
REPL = [
 ('<script src="./sync-config.js"></script>', f'<script src="./sync-config.js?v={MARK}"></script>'),
 ('<script src="./sync.js?v=memo-20261218"></script>', f'<script src="./sync.js?v={MARK}"></script><script src="./drivecopy.js?v={MARK}"></script>'),
]
for old, new in REPL:
    if new in s: continue
    assert s.count(old) == 1, f'index.html에서 연결 위치를 찾지 못했습니다: {old} — 중단합니다.'
    s = s.replace(old, new)
if s != s0:
    shutil.copy(idx, f'index.html.before-drivecopy-{stamp}.bak')
    idx.write_text(s, encoding='utf-8'); changed.append('index.html')

assert hashlib.md5(guest.read_bytes()).hexdigest() == g_md5, '게스트 화면 파일이 바뀌었습니다. 중단합니다.'
print('변경된 파일:', ', '.join(changed) if changed else '없음 (이미 적용됨)')
print('게스트 화면(guest-app.html): 변경 없음')
