# 사전 중계 서버 (dict-proxy)

PERSONAL ARCHIVE DATABASE의 단어 등록 창에서 **'📖 사전에서 가져오기'**를 누르면 이 서버가 국립국어원 사전 API에 대신 물어보고, 결과를 정리해서 돌려줍니다.

- 표준국어대사전에서 먼저 찾고, 없으면 우리말샘에서 찾습니다.
- API 키는 코드에 없습니다. Vercel 프로젝트 설정의 **Environment Variables**에만 넣습니다.
  - `STDICT_KEY` : 표준국어대사전 Open API 인증키
  - `OPENDICT_KEY` : 우리말샘 Open API 인증키 (없으면 표준국어대사전만 사용)
  - `ALLOW_ORIGINS` (선택) : 허용할 사이트 주소, 쉼표로 구분 · 기본값 `https://hide-refuge.github.io`
- 허용한 사이트에서 온 요청만 받습니다. 찾는 단어 외의 정보는 받지도 저장하지도 않습니다.
- 서버 위치: 서울(icn1)

## 책 검색 (api/book.js)
Library의 도서 추가 창에서 **'제목 · ISBN 검색'**을 누르면 국립중앙도서관 'ISBN 서지정보' Open API에 대신 물어봅니다.
- `NLK_KEY` : 국립중앙도서관 Open API 인증키 (Environment Variables에만 넣음)
- `GET /api/book?q=제목 또는 ISBN` : 검색 결과
- `GET /api/book?health=1` : 키 설정 여부만 확인
- `GET /api/book?q=제목&diag=1` : 결과 건수만 확인 (책 내용 · 키 표시 안 함)

## 주소
- `GET /api/dict?q=단어` : 사전 검색 결과(정리된 형식)
- `GET /api/dict?health=1` : 키 설정 여부만 확인 (사전은 부르지 않음)

## Vercel에 올리는 방법
1. Vercel → Add New… → Project → GitHub 저장소 `sns-data` 가져오기
2. **Root Directory**를 `dict-proxy`로 지정, Framework Preset은 `Other`
3. Environment Variables에 위 키를 넣고 Deploy
