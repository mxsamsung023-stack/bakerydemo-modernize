# 지킬 기능 체크리스트 — bakerydemo를 Wagtail 8.1 · Django 6 · Python 3.12로 올린다

고친 뒤에도 그대로여야 하는 기능을 한 줄에 하나씩 적는다. 한 줄은 「유저가 하는 일 → 보이는 결과」다.
범위는 유저가 쓰는 화면과 외부 연동 API다. 관리 화면(/admin/)은 범위에 넣지 않는다.
「확인」 칸은 2022년 원본 서버(8040)를 켜고 직접 요청해 본 결과다. 기대값은 지금 사이트가 실제로 내는 값이다.

## 유저 화면

- 홈 `/`을 연다 → 「Welcome to the Wagtail Bakery!」 제목이 보인다
  - 확인: 제목 문구 확인 (200)
- 메뉴를 쓴다 → 위 메뉴에 about · blog · breads · contact-us · gallery · locations 링크가 보인다. 좁은 창에서는 ☰ 단추(navbar-toggle)로 메뉴가 열린다
  - 확인: 홈 HTML에 여섯 링크와 ☰ 단추가 있다. 단추가 실제로 열리는지는 브라우저로 본다(jQuery · bootstrap.js에 기댄다)
- 블로그 `/blog/`를 연다 → 글이 최신순으로 나온다. 맨 앞 세 글은 「The Great Icelandic Baking Show」 · 「Desserts with Benefits」 · 「Bread and Circuses」다
  - 확인: 목록 순서 확인 (200)
- 블로그에서 태그 `/blog/tags/yeast/`를 누른다 → 그 태그의 글만 남는다: 「Tracking Wild Yeast」 · 「Bread and Circuses」 · 「The Joy of (Baking) Soda」 세 글
  - 확인: 세 글 확인 (200)
- 블로그에서 없는 태그 주소를 연다 → 블로그 목록으로 되돌아간다
  - 확인: 302 → `/blog/`
- 빵 `/breads/`를 연다 → 빵 목록이 나오고, `?page=2` · `?page=abc`도 오류 없이 열린다
  - 확인: 맨 앞 빵 Bolani · Black bread · Bhakri · Bazin, 세 주소 모두 200
- 빵 상세 `/breads/bolani/`를 연다 → 원산지 「Afghanistan」과 종류 「Flatbread」가 보인다
  - 확인: 원산지 · 종류 확인 (200)
- 매장 `/locations/`를 연다 → 매장 목록이 나오고, 상세에서 영업시간(요일별)과 주소가 보인다
  - 확인: akranes · new-york · hofn 상세가 열리고, 상세에 「Opening hours」와 주소가 있다
- 매장 상세를 본다 → 영업 상태 문구가 나온다. 확인한 시각(2026-12-15 오후)에는 세 매장 모두 「currently closed」
  - 확인: 영업 상태 문구는 시각에 따라 바뀌므로 테스트에서는 시각을 고정해 본다
- 검색 `/search/?q=bread`를 한다 → 맞는 빵 · 글이 나온다(예: bagel · black-bread · bread-circuses · icelandic-baking · joy-baking-soda · sliced-bread)
  - 확인: 결과 주소 확인 (200)
- 검색어를 비우고 `/search/?q=`를 한다 → 결과가 0건이다
  - 확인: 결과 없음
- 문의 `/contact-us/`에서 이름 · 이메일 · 제목 · 종류(Comment · Question · Feedback) · 내용을 채워 보낸다 → 「Thanks! We've received your message…」 감사 화면이 뜬다
  - 확인: 보낸 뒤 200과 감사 문구 확인. 종류에 목록 밖 값을 넣으면 감사 화면이 뜨지 않는다

## 외부 연동 API

- `/api/v2/pages/`를 연다 → JSON의 맨 위 키는 `meta` · `items`, 전체 30개(`total_count` 30), 항목 키는 `id` · `meta` · `title`, 항목의 `meta` 키는 `type` · `detail_url` · `html_url` · `slug` · `first_published_at` · `locale`
  - 확인: 키와 개수 확인 (200)
- `/api/v2/pages/?type=breads.BreadPage`를 연다 → 11개
  - 확인: 11
- `/api/v2/pages/?search=bread`를 연다 → 6개
  - 확인: 6
- `/api/v2/images/`를 연다 → 37개
  - 확인: 37
- `/api/v2/documents/`를 연다 → 0개
  - 확인: 0

## 데이터

- DB를 올리기 전후로 비교한다 → 페이지 30개(홈 1 · 빵 11 · 빵 목록 1 · 매장 6 · 매장 목록 1 · 그 밖), 이미지 37개가 그대로다
  - 확인: API의 개수(30 · 37)와 같다

## 이 목록에서 뺀 것 (이유)

- 관리 화면(/admin/, /django-admin/), 관리자 미리보기, 리다이렉트 관리: 교안이 범위 밖으로 둔 관리 화면이다
- 다국어(영어 · 독일어 · 아랍어)와 RTL: 홈 HTML에 언어 표시(hreflang)가 보이지 않아 화면에서 확인하지 못했다. 필요하면 다시 확인한다
- Elasticsearch · AWS · S3: 이 환경에서 쓰지 않는다
- Google 지도: 외부 키와 네트워크가 필요해 테스트로 지킬 수 없다(확인 못 함)
- StreamField 블록 렌더링(이미지 · 제목 · 인용 · 임베드), 갤러리 `/gallery/`: 화면은 열리지만 이번에 값까지 확인하지 못했다
