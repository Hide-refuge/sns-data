# 웹사이트 개선 · 사전 중계 서버 주소 연결 (dictlink-20261221)
# - dict-config.js에 Vercel 중계 서버 주소(https://hide-dict.vercel.app)를 넣습니다 (비밀 정보 아님)
# - index.html의 dict-config.js 버전 표시만 바꿔서 새 주소가 바로 적용되게 합니다
# ※ 바뀌는 파일: dict-config.js · index.html / 게스트 화면(guest-app.html) 수정 없음
# 사용: 사이트 폴더에서 python3 dictlink.py  (여러 번 실행해도 결과 같음)
import pathlib, shutil, sys, datetime, hashlib

URL = 'https://hide-dict.vercel.app'
MARK = 'dictlink-20261221'
idx, guest, cfg = pathlib.Path('index.html'), pathlib.Path('guest-app.html'), pathlib.Path('dict-config.js')
for f in (idx, guest, cfg):
    if not f.exists(): sys.exit(f'{f}을(를) 찾지 못했습니다. 사이트 폴더(sns-data)에서 실행해 주세요. 중단합니다.')
s = idx.read_text(encoding='utf-8')
g_md5 = hashlib.md5(guest.read_bytes()).hexdigest()
stamp = datetime.datetime.now().strftime('%Y%m%d-%H%M%S')
changed = []
BODY = f"""/* dictapi-20261221: 사전 중계 서버 주소 (Vercel에 올린 뒤 받은 주소 · 비밀 정보 아님)
   dictlink-20261221: hide-dict 프로젝트 주소 연결 */
window.DICT_PROXY_URL = '{URL}';
"""
if cfg.read_text(encoding='utf-8') != BODY:
    cfg.write_text(BODY, encoding='utf-8'); changed.append('dict-config.js')
old, new = '<script src="./dict-config.js?v=dictapi-20261221"></script>', f'<script src="./dict-config.js?v={MARK}"></script>'
if new not in s:
    if s.count(old) != 1: sys.exit('index.html에서 dict-config.js 연결 위치를 찾지 못했습니다. main 최신 내용에서 브랜치를 만들었는지 확인해 주세요. 중단합니다.')
    shutil.copy(idx, f'index.html.before-dictlink-{stamp}.bak')
    idx.write_text(s.replace(old, new), encoding='utf-8'); changed.append('index.html')
assert hashlib.md5(guest.read_bytes()).hexdigest() == g_md5, '게스트 화면 파일이 바뀌었습니다. 중단합니다.'
print('변경된 파일:', ', '.join(changed) if changed else '없음 (이미 적용됨)')
print('게스트 화면(guest-app.html): 변경 없음')
