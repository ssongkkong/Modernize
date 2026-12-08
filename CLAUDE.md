# bakerydemo 업그레이드 규칙

이 저장소를 Wagtail 2.16 · Django 4.0 · Python 3.10에서 Wagtail 8.1 · Django 6 · Python 3.12로 올린다.
이 파일은 그동안 Claude가 지킬 규칙이다.

## 1. 목표

### 올리는 것
- Python 3.10 → **3.12**
- Django 4.0 → **6.0** (`6.0.x`)
- Wagtail 2.16 → **8.1** (`8.1.x`)
- 이에 딸린 의존성: `wagtailfontawesome`, `django-debug-toolbar`, `django-taggit` 등. 버전은 PyPI에서 확인한 값으로 정하고 추측하지 않는다.

### 그대로 두는 것 (`notes/request.md`)
- 메뉴: 홈과 위 메뉴로 모든 화면에 가고, 좁은 화면에서는 ☰ 단추로 메뉴가 열린다.
- 블로그: 글 목록의 순서가 그대로이고, 태그를 누르면 그 태그의 글만 남는다.
- 빵: 빵마다 원산지와 종류가 보인다.
- 매장: 영업시간과 영업 상태 문구가 보인다.
- 검색: 검색하면 맞는 글, 빵, 매장이 나온다.
- 문의: 문의를 보내면 감사 화면이 뜬다.
- 외부 연동 API: `/api/v2/pages/` 응답의 항목 이름과 값이 그대로다. `api_fields`를 추가하지 않는다.
- 데이터: DB의 페이지와 이미지가 그대로다.

### 지금 이미 틀린 것은 묻고 나서 건드린다 (`notes/keep.md`)
- K1: 매장 영업 상태가 화·목요일에 항상 "closed"로 나온다.
- K2: 블로그 태그 화면의 정렬이 목록과 다르다.
- K3: 빵이 한 페이지뿐이어도 페이지 이동 막대가 나온다.
- 고칠지 유지할지는 사용자가 정한다. 정하기 전에는 고치지 않는다.

### 기준 문서
`notes/request.md`(유지할 기능), `notes/keep.md`(이미 틀린 것), `notes/gap.md`(막는 것과 깨질 수 있는 것), `notes/problems.md`(항목별 근거와 확인 명령). 작업 전에 읽는다.

## 2. 실행 명령

저장소 루트에서 실행한다. `manage.py`의 기본 설정은 `bakerydemo.settings.dev`다.

| 용도 | 명령 |
|---|---|
| 현행 앱 Python (읽기 전용) | `.venv/bin/python` (3.10) |
| 목표 앱 Python | `.venv312/bin/python` (3.12, 아직 없으면 `/opt/homebrew/bin/python3.12 -m venv .venv312`로 만든다) |
| 서버 | `.venv312/bin/python manage.py runserver` |
| 점검 | `.venv312/bin/python manage.py check` |
| 마이그레이션 점검 | `.venv312/bin/python manage.py makemigrations --check --dry-run` |
| 마이그레이션 적용 | `.venv312/bin/python manage.py migrate` (복사본에서만) |
| 초기 데이터 | `.venv312/bin/python manage.py load_initial_data` (임시 복사본에서만) |
| 테스트 | **이 저장소에는 테스트가 없다.** 대신 `notes/problems.md`의 확인 명령과 위 점검 명령으로 확인한다. |

- 기존 `.venv`(3.10)는 덮어쓰지 않는다. `.venv*/`는 `.gitignore` 대상이다.
- 새 판의 확인은 현행 앱과 같은 주소의 응답을 비교하는 방식으로 한다. 올리기 전에 응답(주소들의 HTML, API JSON)을 저장해 둔다.

## 3. 폴더 규칙

| 폴더, 파일 | Claude가 해도 되는 일 |
|---|---|
| `bakerydemo/settings/` | 업그레이드에 필요한 설정만 고친다(앱 이름, 설정 이름 변경, 저장소 설정 등). 값을 새로 정하는 일은 묻는다. |
| `bakerydemo/base`, `blog`, `breads`, `locations`, `search` (`models.py`, `blocks.py`, `views.py`, `wagtail_hooks.py`, `templatetags/`) | 임포트 경로, 패널 클래스, 관리자 등록처럼 목표 판에 맞추는 일만 한다. 화면 동작을 바꾸는 일은 하지 않는다. |
| `bakerydemo/*/migrations/` | 기존 파일은 임포트 경로(`wagtail.core` → `wagtail.blocks`, `wagtail.fields`)만 바꾼다. 삭제, 스쿼시, 재생성은 하지 않는다. 새로 필요한 마이그레이션(`base 0007`, `blog 0004`)은 별도로 만든다. |
| `bakerydemo/base/fixtures/` | 모델 이름 표기(`wagtailsearch.query` 등)만 고친다. 내용은 건드리지 않는다. |
| `bakerydemo/templates/` | 목표 판에서 깨지는 태그와 로드만 고친다(`wagtailfontawesome` 등). 마크업과 문구는 바꾸지 않는다. |
| `bakerydemo/static/` | 읽기만 한다. |
| `requirements/`, `requirements.txt`, `runtime.txt`, `Dockerfile`, `.travis.yml`, `Procfile` | 버전 줄만 목표 판에 맞춘다. 구조를 바꾸지 않는다. |
| `bakerydemodb`, `bakerydemo/media/` | **원본은 열지도 쓰지도 않는다.** 확인은 복사본에서 한다. 검색을 한 번 돌리면 검색 통계가 올라가고, 문의 폼을 제출하면 제출 내역이 쌓인다. |
| `notes/` | 읽기만 한다. 새 문서나 수정은 사용자가 요청할 때만 한다. |
| `.venv/` | 건드리지 않는다. |
| `vagrant/`, `.gitpod.*`, `docker-compose.yml`, `app.json` | 사용자가 요청하기 전에는 건드리지 않는다. |

## 4. 공통 규칙

1. **목표 판으로 한 번에 올린다.** 중간 판(Django 4.2, 5.2 등)을 거치지 않고 목표 판(Wagtail 8.1 · Django 6 · Python 3.12)으로 바로 간다. 다만 고치는 순서는 묶음으로 나눈다: 임포트 경로 → 패널 클래스 → `modeladmin` → `wagtailfontawesome` → 설정 이름 → 새 마이그레이션 → 버전 고정. 묶음마다 `manage.py check`를 돌린다.
2. **테스트와 기대값은 고치지 않는다.** 테스트 파일, 기대값, `notes/`의 기준, 올리기 전에 저장한 응답을 바꿔서 통과시키지 않는다. 결과가 기대와 다르면 코드를 맞추거나, 맞출 수 없으면 사용자에게 알린다. 오류를 `try/except`로 감싸거나 경고를 꺼서 숨기지 않는다.
3. **커밋은 사용자가 한다.** `git commit`, `git push`, 브랜치 만들기, `git reset`, `git checkout`으로 파일 되돌리기를 하지 않는다. 변경 내용을 보여 주기만 한다.
4. **실행하지 않은 것은 확인했다고 쓰지 않는다.** 운영 설정(Elasticsearch, S3/GCS, uwsgi, Docker)과 브라우저가 필요한 것(모바일 ☰ 메뉴, Google 지도, 관리자 화면)은 아직 확인하지 못했다. 그런 것은 "미확인"으로 적는다.
5. **동작을 바꾸지 않는다.** 업그레이드에 필요한 변경만 한다. 기능 수정, 리팩터링, 정리는 하지 않는다. 검색 결과가 현행과 달라지는 것(`notes/gap.md` B1)은 임의로 맞추지 않고 보고한다.
6. 답은 한국어로 쓰고, 근거는 `파일:줄`로 적는다.

## 5. 보고 틀

작업을 마치고 보고할 때는 아래 순서로 쓴다.

```
## 결론
(한두 문장. 끝났는지, 막혔는지, 무엇이 달라졌는지)

## 근거
- 바꾼 것: 파일:줄, 무엇을 왜
- 확인한 것: 돌린 명령과 나온 결과 (notes/problems.md의 항목 번호와 함께)
- 확인하지 못한 것: 무엇을, 왜

## 내가 판단할 것
- (사용자가 정해야 하는 것. 선택지와 Claude의 추천을 함께 적는다)
```

- "내가 판단할 것"이 없으면 "없음"이라고 쓴다.
- 결론에는 사용자가 읽고 바로 움직일 수 있는 내용만 쓴다.

## 6. 스킬 (`.claude/skills/`)

`upgrade-wagtail`, `diagnosing-bugs`, `grilling`은 공개 스킬을 고치지 않고 복사한 것이다. 스킬의 지시가 이 파일과 다르면 **이 파일이 우선한다**. 스킬 파일은 수정하지 않는다.

### `upgrade-wagtail` (`/upgrade-wagtail`)
- 모드는 "직접 올리기"다. 단, 한 묶음을 마칠 때마다 멈추고 보고한다.
- 스킬은 경로의 중간 판을 모두 차례로 거치라고 하지만, 여기서는 **목표 판으로 한 번에** 간다(4번 공통 규칙 1). 경로 표는 가져와 보고만 하고, 중간 판으로 나누어 반복하지는 않는다.
- 스킬은 브랜치를 만들고 단계마다 커밋하라고 하지만, **브랜치, 커밋, 푸시는 하지 않는다.** 커밋할 때가 되면 멈추고 알린다.
- 스킬은 "동작이 바뀌었으면 테스트를 고치라"고 하지만, **테스트, 기대값, `notes/`의 기준은 고치지 않는다.** 동작이 바뀌면 고치지 않고 보고한다.
- 린트(`setup.cfg`의 flake8)가 실패해도 업그레이드와 관계없는 줄은 고치지 않는다. 실패한 줄만 기록한다.
- 의존성은 PyPI에서 확인한 값으로 정하고, 올리기 전에 사용자에게 알린다. lockfile은 이 저장소에 없다.
- 릴리스 노트는 `docs.wagtail.org`와 `github.com/wagtail/wagtail`, `pypi.org`에서만 읽는다. 그 밖의 주소는 묻는다.
- 업그레이드 보고서는 파일로 쓰지 않고(`notes/`는 읽기 전용) 5번 보고 틀로 대화에 쓴다. 릴리스 노트 항목마다 "영향 없음"을 포함한 상태를 적는다.

### `diagnosing-bugs` (`/diagnosing-bugs`)
- 되풀이 루프는 같은 주소를 현행(`.venv/bin/python`, 3.10)과 목표(`.venv312/bin/python`, 3.12)에서 받아 비교하는 것이다.
- 원본 `bakerydemodb`와 `bakerydemo/media/`로는 루프를 돌리지 않는다. 복사본을 쓴다.
- 비밀 값은 보여 주기 전에 `<REDACTED>`로 바꾼다. 이 저장소의 `bakerydemo/settings/base.py`에는 `SECRET_KEY`와 `GOOGLE_MAP_API_KEY`가 들어 있다.
- `GLOSSARY.md`, 설계 결정 기록, 이슈 트래커는 이 저장소에 없다. 만들지 않고 건너뛴다.
- 원인을 찾은 뒤 고칠 곳이 `notes/keep.md`의 K1~K3이면 고치기 전에 묻는다.

### `grilling` (`/grilling`)
- 질문과 추천 답만 쓴다. 사용자가 "됐다"고 하기 전에는 파일을 고치지 않는다.
- 결정 내용은 파일로 남기지 않고 대화에 정리한다(`notes/`는 읽기 전용).
