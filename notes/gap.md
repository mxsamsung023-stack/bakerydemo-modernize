# 차이 분석 — bakerydemo를 Wagtail 8.1 · Django 6 · Python 3.12로 올릴 때

대상 버전은 PyPI에서 확인했다(wagtail 8.1.1, django 6.1.4). Wagtail 8.1.1 패키지를 내려받아 요구 조건과 모듈 존재 여부를 직접 봤다.
코드는 아직 고치지 않았다. 「확인」이라고 적은 것은 8.1.1 wheel의 파일 목록과 메타데이터를 직접 본 것이고, 나머지는 코드 구조와 기억에 근거한 추정이다. 설치 후 `manage.py check`와 `migrate`로 확정해야 한다.

Wagtail 8.1.1은 Python 3.11 이상, Django 5.2 이상을 요구하고 Django 상한은 없다. 그래서 Python 3.12와 Django 6.1은 Wagtail 자체로는 막히지 않는다. 막는 것은 이 저장소의 오래된 코드와 고정된 의존성이다.

## 1. 올리기를 막는 것 (import 실패, 설치 실패)

| # | 항목 | 근거 | 이유 |
|---|---|---|---|
| 1 | 의존성 상한 | `requirements/base.txt:1` `Django>=4.0,<4.1`, 같은 파일의 wagtail `>=2.16,<2.17`, `wagtailfontawesome<1.2`, `django-debug-toolbar<4` | 지금 pin으로는 대상 버전이 설치되지 않는다. |
| 2 | `wagtail.core` 패키지 | 코드: `base/models.py:16-17`, `blog/models.py:14-15`, `breads/models.py:10-11`, `locations/models.py:9,11`, `base/blocks.py:3`, `base/templatetags/navigation_tags.py:3`, `search/views.py:5`, `urls.py:9`, `load_initial_data.py:8`. 설정: `settings/base.py:60` | 8.1.1 패키지에 `wagtail/core/`가 없다(확인). 모든 앱이 로드되지 않는다. 새 경로는 `wagtail`, `wagtail.fields`, `wagtail.blocks`다. |
| 3 | `wagtail.admin.edit_handlers`, `wagtail.snippets.edit_handlers` | `base/models.py:8`, `blog/models.py:13,18`, `breads/models.py:7`, `locations/models.py:10` | 8.1.1에 `wagtail/admin/edit_handlers`가 없다(확인). `wagtail.admin.panels`는 있다. |
| 4 | `ImageChooserPanel`, `StreamFieldPanel`, `SnippetChooserPanel`, `PageChooserPanel` | `ImageChooserPanel`은 `base/models.py:60,130,253,261,321,356`, `blog/models.py:82,156`, `breads/models.py:127,174`. `StreamFieldPanel`은 `base/models.py:129,265,320,357`, `blog/models.py:83`, `breads/models.py:128`, `locations/models.py:170` | `wagtail/images/edit_handlers.py`는 남아 있지만 내용이 diff 비교 클래스뿐이라 `ImageChooserPanel`을 가져올 수 없다(확인). `StreamFieldPanel` 등은 새 버전에서 `FieldPanel`로 통합된 것으로 알고 있지만 직접 확인하지 않았다. |
| 5 | `wagtail.contrib.modeladmin` | `base/wagtail_hooks.py:1-2,71-72`, `settings/base.py:57` | 8.1.1에 해당 패키지가 없다(확인). 관리자 메뉴 「Bread Categories」와 「Bakery Misc」 전체가 사라지거나 부팅 오류가 난다. 대체는 스니펫 `ViewSet`이거나 별도 `wagtail-modeladmin` 패키지다. |
| 6 | 기존 마이그레이션 | `*/migrations/0001_initial.py`와 `0003_auto_…`, `base`의 `0002`까지 8개 파일이 `wagtail.core.fields`, `wagtail.core.blocks`를 import한다. 예: `base/migrations/0001_initial.py:8-9,58-59` | `wagtail.core`가 없으므로 `migrate`가 import 단계에서 실패한다. 기존 DB의 마이그레이션 이력을 어떻게 이어갈지 결정이 필요하다. |
| 7 | Python 런타임 | `runtime.txt:1` `python-3.10.2`, `Dockerfile:1` `python:3.9-slim`, `Dockerfile:33` `python3.9` | 3.9와 3.10은 Wagtail 8.1.1(3.11 이상)에서 설치되지 않는다. 이 PC의 Python은 3.12.10이라 로컬은 문제없다. |
| 8 | 운영 의존성 | `requirements/production.txt`: `whitenoise<5.1`, `django-storages<1.9`, `boto3==1.9.189`, `psycopg2<3`, `dj-database-url==0.4.1`, `elasticsearch==5.5.3`, `uwsgi<2.1`, `google-cloud-storage==1.20.0` | 오래된 pin 고정이라 Django 6, Python 3.12와 충돌할 가능성이 크다. 개별 호환은 확인하지 않았다. |

## 2. 올리면 깨질 수 있는 것 (기동은 되지만 동작이 달라질 가능성)

| # | 항목 | 근거 | 위험 |
|---|---|---|---|
| 9 | `STATICFILES_STORAGE`, `DEFAULT_FILE_STORAGE` | `settings/production.py:92,101,110` | Django 5.1에서 제거되어 `STORAGES`로 바뀐 것으로 알고 있다(코드로 확인은 안 함). 운영 정적 파일과 S3, GCS 미디어 저장이 설정을 무시하고 기본 저장소로 돌아갈 수 있다. |
| 10 | Elasticsearch 백엔드 | `settings/production.py:48-59`, 검색 분기 `search/views.py:19-22` | 8.1.1에는 elasticsearch7, 8, 9 백엔드가 있고, 코드가 쓰는 `elasticsearch==5.5.3`과 맞지 않는다. 운영에서 ES를 쓴다면 검색 전체가 영향을 받는다. |
| 11 | DB 검색 | `settings/base.py:179-185` `wagtail.search.backends.database`, `search/views.py:23-34` | 백엔드 경로는 8.1.1에 있다. 다만 검색 엔진 내부가 `modelsearch` 패키지로 옮겨졌으므로, 검색 결과의 순서와 범위가 달라질 수 있어 실제 질의로 비교해야 한다. |
| 12 | `debug_toolbar` 무조건 로드 | `urls.py:5,24`, `settings/base.py:66,78` | 현재도 운영에서 import된다. 새 버전은 `django>=5.2`를 요구하고 6.1을 지원한다(확인). 설정이 달라진 부분은 확인하지 않았다. |
| 13 | StreamField 정의와 저장 데이터 | `base/models.py:124,174,306,350`, `blog/models.py:70`, `breads/models.py:101`, `locations/models.py:142` | 현재 `StreamField(블록객체, …)` 형태다. 새 버전의 시그니처와 JSON 저장 방식이 달라 기존 본문 데이터를 못 읽을 수 있다. 실행해서 확인한 것은 아니다. |
| 14 | `locations/models.py:10` | 같은 줄이 `StreamField`를 `wagtail.admin.edit_handlers`에서 가져온다. | 원래도 어색한 import이고, 3번과 같은 이유로 이 줄이 가장 먼저 깨진다. |
| 15 | `USE_L10N` | `settings/base.py:152` | Django 5.0에서 제거된 설정으로 알고 있다. 무시되므로 영향은 작지만 정리 대상이다. |
| 16 | 템플릿 디렉터리 | `settings/base.py:97` `'DIRS': ['bakerydemo/templates']` | 상대경로다. 작업 디렉터리가 바뀌면 템플릿을 못 찾는 기존 문제다. 업그레이드가 원인은 아니지만 함께 점검한다. |
| 17 | `django-dotenv` | `manage.py:5,9`, `wsgi.py:12,16` (`dotenv.read_dotenv`), `requirements/base.txt:2` | 1.4.2 버전이 있다. 새 Django와의 호환은 확인하지 않았다. 설치 후 확인이 필요하다. |
| 18 | `wagtailfontawesome` | `settings/base.py:65`, 템플릿 `{% load wagtailfontawesome %}` | 최신 1.2.1은 `wagtail>=1.4`로만 선언되어 있다. 선언상으로는 설치되지만 8.1에서 동작하는지는 미확인이다. |
| 19 | 템플릿 태그 | `{% load wagtailcore_tags %}` 등, `base.html:1,8` `wagtailuserbar` | 태그 라이브러리 이름은 유지되는 것으로 알고 있으나 직접 확인하지 않았다. 템플릿은 렌더링해 봐야 안다. |

## 3. 기능별 영향 (notes/keep.md 기준)

공통: 1~7번은 앱 기동이나 `migrate` 자체를 막으므로 아래 모든 기능의 전제 조건이다. 표의 「관련 차이 번호」는 그 공통 항목을 제외하고, 기능마다 따로 영향을 주는 번호를 먼저 적었다.
「올린 뒤 확인」의 기대값은 keep.md에 적힌 2022년 원본 서버의 값이다.

| 기능 | 관련 차이 번호 | 어떻게 깨질 수 있나 | 올린 뒤 내가 확인할 방법 |
|---|---|---|---|
| 홈 `/` 제목 | 2, 4, 13, 19 | 홈 모델이 `wagtail.core`와 `PageChooserPanel`, StreamField를 쓴다(`base/models.py:16-17,124-174`). 기동 실패가 아니어도 본문 블록이 비거나 `wagtailuserbar` 태그가 렌더링에서 오류를 낼 수 있다. | `GET /` → 200, 「Welcome to the Wagtail Bakery!」가 보인다. |
| 메뉴(상단 링크, ☰ 단추) | 2, 9, 18, 19 | 메뉴 태그가 `wagtail.core.models`를 직접 import한다(`navigation_tags.py:3`). 운영 설정에서는 정적 파일 저장소 설정이 무시돼 CSS, JS가 안 붙으면 ☰ 단추가 안 열린다. | 홈 HTML에 about · blog · breads · contact-us · gallery · locations 여섯 링크와 ☰ 단추가 있는지 본다. 브라우저에서 좁은 창으로 ☰를 눌러 열리는지 본다. |
| 블로그 목록 `/blog/` | 2, 4, 13 | `BlogIndexPage`가 `wagtail.core` import, `-date_published` 정렬, StreamField 본문을 쓴다(`blog/models.py:14-15,70,170-178`). | `GET /blog/` → 200. 맨 앞 세 글이 「The Great Icelandic Baking Show」 · 「Desserts with Benefits」 · 「Bread and Circuses」 순이다. |
| 블로그 태그 `/blog/tags/yeast/` | 2, 13, 6 | 태그 라우팅이 `RoutablePageMixin`과 `taggit`에 기댄다(`blog/models.py:181-198`). `taggit`, `modelcluster` 버전이 바뀌므로 태그 관계 테이블이나 쿼리가 달라질 수 있고, 마이그레이션 이력(6번)이 어긋나면 태그 데이터가 안 읽힌다. | `GET /blog/tags/yeast/` → 200, 「Tracking Wild Yeast」 · 「Bread and Circuses」 · 「The Joy of (Baking) Soda」 세 글만 나온다. |
| 없는 태그 → 목록 복귀 | 2 | 리다이렉트와 `messages` 안내가 `blog/models.py:181-198` 라우트에 있다. 기동만 되면 로직은 그대로이므로 위험은 낮다. | `GET /blog/tags/없는태그/` → 302, 위치가 `/blog/`다. |
| 빵 목록 `/breads/` (+ `?page=`) | 2, 4, 13 | `BreadsIndexPage`가 `wagtail.core`와 StreamField를 쓴다(`breads/models.py:10-11,101,195-206`). 페이지 나누기 자체는 Django 기본이라 위험이 낮다. | `GET /breads/`, `/breads/?page=2`, `/breads/?page=abc` 모두 200. 맨 앞 빵이 Bolani · Black bread · Bhakri · Bazin 순이다. |
| 빵 상세 `/breads/bolani/` | 2, 4, 6, 13 | 원산지, 종류, 재료가 스니펫 모델(`breads/models.py:19-83`)이고 `modeladmin`에 묶여 있다(5번). 관련 마이그레이션 이력이 어긋나면 이 관계 데이터가 안 읽힌다. | `GET /breads/bolani/` → 200, 원산지 「Afghanistan」과 종류 「Flatbread」가 보인다. |
| 매장 목록·상세 | 2, 4, 6, 13, 14 | `LocationPage`와 `LocationsIndexPage`가 `wagtail.core`, `StreamField`를 쓴다(`locations/models.py:9-11,142`). 14번(`locations/models.py:10`)은 이 앱이 가장 먼저 깨지는 줄이다. 영업시간 하위 모델의 마이그레이션도 6번에 걸린다. | `GET /locations/` → 200. `/locations/akranes/`, `/locations/new-york/`, `/locations/hofn/` 상세에 「Opening hours」와 주소가 있다. |
| 매장 영업 상태 문구 | 2, 6 | 영업 여부 판정(`is_open`)은 영업시간 모델 조회뿐이라 위험이 낮다. 다만 시각에 따라 값이 바뀌므로 변경 전후 비교가 어렵다. | 시각을 고정해 한 번 확인한다(테스트에서 시간을 고정). 비교가 안 되면 keep.md의 「currently closed」 문구가 영업시간 밖에서 나오는지만 본다. |
| 검색 `/search/?q=bread` | 2, 10, 11 | 뷰가 `wagtail.core.models`를 import한다(`search/views.py:5`). 검색 엔진 내부가 `modelsearch`로 옮겨졌고(11번), 결과 순서나 범위가 달라질 수 있다. ES 운영이면 10번도 해당한다. | `GET /search/?q=bread` → 200. bagel · black-bread · bread-circuses · icelandic-baking · joy-baking-soda · sliced-bread가 나오는지 본다. |
| 빈 검색 `/search/?q=` | 2 | 검색 분기가 아니라 `Page.objects.none()` 경로(`search/views.py:38-39`)라 위험이 낮다. 뷰 import(2번)만 해결되면 된다. | `GET /search/?q=` → 200, 결과 0건이다. |
| 문의 폼 `/contact-us/` | 2, 4, 6, 13 | `FormPage`가 `AbstractEmailForm`, StreamField, 폼 필드 마이그레이션을 쓴다(`base/models.py:330-360`). 제출 저장과 이메일 발송이 새 `wagtail.contrib.forms`에서 달라지는지는 미확인이다. | 이름 · 이메일 · 제목 · 종류 · 내용을 넣고 제출 → 200과 「Thanks! We've received your message…」. 종류에 목록 밖 값을 넣으면 감사 화면이 안 뜨는지도 본다. 콘솔 로그에 메일이 찍히는지 본다. |
| API `/api/v2/pages/` | 2, 6, 13 | 구조 키(`meta`, `items`)와 `meta` 필드가 버전에 따라 달라질 수 있다. Wagtail 8.1.1이 `django-ninja`를 새로 요구하므로(확인) API 계층이 바뀌었는지 확인이 필요하다(미확인). 전체 개수는 DB 이관(6번)이 맞아야 30이다. | `GET /api/v2/pages/` → 200. `meta`, `items` 키, `total_count` 30, 항목 키 `id` · `meta` · `title`, `meta` 키 여섯 개를 keep.md와 대조한다. |
| API `?type=breads.BreadPage` | 2, 6 | 타입 필터는 모델 라벨(`breads.BreadPage`)에 기댄다. 앱 라벨이 같으면 유지된다. | 결과가 11개인지 본다. |
| API `?search=bread` | 11 | 검색 엔진 변경(11번)의 영향을 직접 받는다. | 결과가 6개인지 본다. |
| API `/api/v2/images/` | 6 | 이미지 모델과 파일 URL이 마이그레이션 이력(6번)과 이미지 저장소 설정(9번)에 달려 있다. | 개수 37개이고 파일 URL이 열리는지 본다. |
| API `/api/v2/documents/` | 6 | 비어 있는 상태가 유지되는지만 본다. | 개수 0개. |
| 데이터(페이지 30, 이미지 37) | 6, 13 | 마이그레이션 이력(6번)이 끊기면 DB를 그대로 못 쓰고 다시 로드해야 한다. 다시 로드하면 `load_initial_data`와 fixture(`base/fixtures/bakerydemo.json`)가 새 StreamField와 맞아야 한다(13번). | 올린 뒤 `/api/v2/pages/`의 `total_count`가 30, `/api/v2/images/`가 37인지 본다. |

keep.md가 「뺀 것」으로 둔 항목(관리 화면, 다국어, Elasticsearch·AWS·S3, Google 지도, StreamField 블록 렌더링, 갤러리)은 이 표에서도 뺐다. 다만 차이 목록에서 10, 13번은 그 항목들과 관련이 있으므로, 나중에 범위를 넓히면 이 표에 행을 추가한다.
