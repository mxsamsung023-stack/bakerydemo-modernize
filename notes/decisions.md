# 결정 기록

## 검색 기대값: bagel을 빼고 5개로 (2026-12-15)
- `/search/?q=bread`와 `/api/v2/pages/?search=bread`의 기대값을 6개에서 5개로 바꿨다(bagel 제외). `keep.md`와 테스트 두 개(`test_search_bread_lists_matching_pages`, `test_search_gives_5`)를 함께 고쳤다.
- 이유: Bagel 페이지에는 본문이 없고 제목에도 bread가 없다. 옛 DB 색인에서 bagel이 잡힌 것은 id 39 이미지(Rye Bread)와 id 39 페이지(Bagel)를 옛 검색 엔진이 혼동한 오검출이었다.
- 옛 엔진의 오검출을 기준으로 삼지 않으려는 결정이다. 원래 기대값(6개, bagel 포함)은 git 태그 `baseline-tests`에 남아 있다.
