# bakerydemo 현행화

- 목표: Wagtail 8.1 · Django 6 · Python 3.12로 올린다. 유저 화면과 `/api/v2/`는 그대로여야 한다.
- 앱 Python은 `.\.venv312\Scripts\python.exe`. 서버는 `manage.py runserver 8040`, 테스트는 `manage.py test`.
- 테스트(`bakerydemo/tests/`)와 기대값(`notes/keep.md`의 값)은 고치지 않는다. 안 통과하면 앱 코드를 고친다.
- 커밋과 태그는 사용자가 한다. 한 번에 목표 판으로 올린다(중간 판을 거치지 않는다).
- 올리기 전 차이 분석은 `notes/gap.md`, 지킬 기능은 `notes/keep.md`.
