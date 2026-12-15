# 풀 문제 — 올리기를 막는 줄과, 기능을 깨뜨릴 수 있는 줄만 (notes/gap.md에서 골랐다)

한 문제에 넷을 적는다: 무엇이 막나 · 근거 · 완료 상태 · 확인 방법.
기준 결정: 이 저장소는 로컬 데모로만 올린다(운영 배포 · Elasticsearch · S3는 범위 밖). 기존 DB는 보존하지 않고 새 DB에 데이터를 다시 넣어도 된다(페이지 30개 · 이미지 37개가 같으면 된다).

## 문제 1 — 의존성 상한이 대상 판을 막는다
- 무엇이 막나: 지금 pin으로는 Wagtail 8.1 · Django 6이 설치되지 않는다
- 근거: gap.md 1번 — `requirements/base.txt:1` Django>=4.0,<4.1 · wagtail >=2.16,<2.17 · wagtailfontawesome<1.2 · django-debug-toolbar<4. Wagtail 8.1.1은 Python 3.11 이상, Django 5.2 이상을 요구한다
- 완료 상태: 새 가상환경(Python 3.12)에 Wagtail 8.1.x · Django 6.x가 설치된다
- 확인 방법: `.\.venv312\Scripts\python.exe -m pip list`에서 Wagtail 8.1 · Django 6 판 번호를 본다

## 문제 2 — wagtail.core · edit_handlers 경로가 없어 앱이 뜨지 않는다
- 무엇이 막나: 8.1.1에는 `wagtail.core`와 `wagtail.admin.edit_handlers`가 없다. 모든 앱이 import에서 실패한다
- 근거: gap.md 2 · 3 · 14번 — `base/models.py:16-17` · `blog/models.py:14-15` · `breads/models.py:10-11` · `locations/models.py:9-11` · `base/blocks.py:3` · `base/templatetags/navigation_tags.py:3` · `search/views.py:5` · `urls.py:9` · `settings/base.py:60`
- 완료 상태: 코드가 새 경로(`wagtail`, `wagtail.fields`, `wagtail.blocks`, `wagtail.admin.panels`)를 쓰고 `manage.py check`가 오류 없이 끝난다
- 확인 방법: `.\.venv312\Scripts\python.exe manage.py check`

## 문제 3 — 패널 클래스가 사라졌다
- 무엇이 막나: ImageChooserPanel · StreamFieldPanel · SnippetChooserPanel · PageChooserPanel을 가져올 수 없다
- 근거: gap.md 4번 — `base/models.py:60,129,130,253,261,265,320,321,356,357` · `blog/models.py:82,83,156` · `breads/models.py:127,128,174` · `locations/models.py:170`
- 완료 상태: 해당 패널이 `FieldPanel`(또는 새 판의 대응 클래스)로 바뀌고 모델이 로드된다
- 확인 방법: `manage.py check`와 `manage.py makemigrations --check`

## 문제 4 — modeladmin 패키지가 없어 관리자 훅이 부팅을 막는다
- 무엇이 막나: `wagtail.contrib.modeladmin`이 8.1.1에 없다. 관리자 메뉴 「Bread Categories」 · 「Bakery Misc」가 사라지거나 부팅 오류가 난다
- 근거: gap.md 5번 — `base/wagtail_hooks.py:1-2,71-72` · `settings/base.py:57`
- 완료 상태: 앱이 오류 없이 뜬다. 관리자 메뉴는 이번 범위 밖이라, 가장 적게 고치는 방법(훅 정리 또는 스니펫 ViewSet)을 쓴다
- 확인 방법: `manage.py check` 통과, `/admin/`이 오류 없이 열린다

## 문제 5 — 기존 마이그레이션이 wagtail.core를 import한다
- 무엇이 막나: 마이그레이션 파일 8개가 `wagtail.core.fields` · `wagtail.core.blocks`를 import해서 `migrate`가 import 단계에서 실패한다
- 근거: gap.md 6번 — `*/migrations/0001_initial.py`, `0003_auto_…`, base 0002까지 8개 파일(예: `base/migrations/0001_initial.py:8-9,58-59`)
- 완료 상태: 새 DB에 `migrate`가 끝나고, `load_initial_data`로 페이지 30개 · 이미지 37개가 들어간다
- 확인 방법: 새 DB에서 `manage.py migrate`, `manage.py load_initial_data` 후 `/api/v2/pages/` 개수 30, `/api/v2/images/` 개수 37

## 문제 6 — StreamField 정의와 저장 데이터
- 무엇이 막나: 새 판의 StreamField 시그니처와 JSON 저장 방식이 달라 기존 본문 데이터를 못 읽을 수 있다
- 근거: gap.md 13번 — `base/models.py:124,174,306,350` · `blog/models.py:70` · `breads/models.py:101` · `locations/models.py:142`
- 완료 상태: fixture를 올린 뒤 블로그 · 빵 · 매장 본문이 오류 없이 렌더링된다
- 확인 방법: `/blog/`, `/breads/bolani/`, `/locations/akranes/`이 200이고 본문이 보인다

## 문제 7 — 외부 연동 API 응답이 같은지
- 무엇이 막나: 8.1.1이 API 계층을 바꿨을 수 있다(추정). 응답 항목과 개수가 달라지면 외부 시스템이 깨진다
- 근거: gap.md 기능별 표 「API pages · 필터」
- 완료 상태: 키 구조와 개수가 keep.md 그대로다
- 확인 방법: `/api/v2/pages/` → 키 `meta` · `items`, 개수 30, 항목 키 `id` · `meta` · `title`. `?type=breads.BreadPage` 11개, `?search=bread` 6개, images 37개, documents 0개

## 문제 8 — 검색 결과가 같은지
- 무엇이 막나: 검색 엔진 내부가 modelsearch로 옮겨져 결과의 순서와 범위가 달라질 수 있다
- 근거: gap.md 10 · 11번 — `settings/base.py:179-185` · `search/views.py:19-34`
- 완료 상태: `/search/?q=bread`의 결과가 keep.md의 주소들과 같다. 빈 검색어는 0건이다
- 확인 방법: 결과 주소(bagel · black-bread · bread-circuses · icelandic-baking · joy-baking-soda · sliced-bread)를 본다

## 문제 9 — 설정과 부수 패키지
- 무엇이 막나: 새 판에서 설정이 어긋날 수 있다. `django-dotenv` · `wagtailfontawesome` · `debug_toolbar`의 호환은 설치해 봐야 안다
- 근거: gap.md 9 · 12 · 15 · 17 · 18번 — `settings/production.py:92,101,110` · `urls.py:5,24` · `settings/base.py:65,66,78,152` · `manage.py:5,9`
- 완료 상태: dev 설정으로 서버가 뜨고 모든 화면이 열린다. 운영 설정의 저장소 키(STORAGES)는 로컬 데모라 범위 밖이다
- 확인 방법: `manage.py runserver`로 keep.md의 화면들을 연다

## 범위 밖 (이번에 풀지 않는다)
- 운영 배포 의존성: `requirements/production.txt`의 whitenoise · django-storages · boto3 · psycopg2 · elasticsearch · uwsgi 등 (gap.md 8 · 10번)
- `runtime.txt` · `Dockerfile`의 Python 판(gap.md 7번): 로컬은 Python 3.12다
- 관리 화면의 메뉴 구성, 다국어, Google 지도, 갤러리와 블록 렌더링의 값 비교
- Django 6과의 세부 동작 호환(설치해 돌려 봐야 알 수 있다)
