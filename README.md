# 축의금 조회

이름(또는 초성)을 넣으면 그 사람이 낸 축의금만 보여주는 폰용 웹앱(PWA).
구조는 HIS 출석부와 같다: GitHub Pages(화면) + Supabase(DB).

| 파일 | 역할 |
|---|---|
| `docs/index.html` | 앱 전체 (검색 화면, 로그인 없음) |
| `docs/config.js` | Supabase 주소·공개 키 |
| `docs/sw.js`, `manifest.webmanifest`, 아이콘 | 설치형 웹앱 설정 |
| `supabase/schema.sql` | `gifts` 테이블·권한 |
| `import_xlsx.py` | 엑셀 → `data/setup-all.sql` (스키마 + 데이터) |

`data/`, `*.xlsx`, `*.csv` 는 개인정보라 git에 올리지 않는다(.gitignore).
링크를 아는 사람은 누구나 조회 가능(읽기 전용). 데이터 수정은 엑셀을 고쳐 다시 Run.

## 설정
1. `python import_xlsx.py 시트.xlsx` → `data/setup-all.sql` 생성.
2. HIS Supabase → **SQL Editor → New query** 에 `data/setup-all.sql` 전체 붙여넣고 Run. (엑셀이 원본: 다시 Run 하면 비우고 새로 넣음)
3. GitHub 저장소로 올리고 **Settings → Pages → main /docs**.
4. 폰에서 링크 열고 홈 화면에 추가.

수정 후 배포할 때는 `docs/sw.js` 의 `CACHE` 번호를 올린다.
