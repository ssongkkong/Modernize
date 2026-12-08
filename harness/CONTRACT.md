# CONTRACT — 업그레이드 검증 기준

Wagtail 2.16.3 · Django 4.0.10 · Python 3.10 → Wagtail 8.1 · Django 6.0 · Python 3.12
측정일: 2026-12-08 (현행 값은 모두 이 저장소의 `bakerydemodb` 복사본을 현행 환경에서 돌려 얻었다)
시작 커밋: `e6ce35a`

이 문서의 값이 "올린 뒤에도 같아야 하는 값"(기대값)이다. 값이 다르면 **코드를 맞추거나 사용자에게 알린다. 이 문서의 값을 고쳐서 통과시키지 않는다.**

## 0. 이 문서를 바꾸는 규칙

- 이 문서와 `harness/` 안의 파일은 사용자만 바꾼다. Claude는 고치기 전에 반드시 물어본다(권한 설정에서 `ask`).
- 기대값을 바꿀 때는 바꾸는 줄 옆에 `날짜 · 이유 · 결정한 사람`을 남긴다. 이유 없이 값만 바꾸지 않는다.
- 아래 `[결정]` 표시는 사용자가 정할 것이다. 정하기 전에는 **현행 값을 기대값으로 본다.**

## 1. 기준 환경

| 항목 | 현행(기준) | 목표 |
|---|---|---|
| Python | 3.10 (`.venv/bin/python`, 읽기 전용) | 3.12 (`.venv312/bin/python`) |
| Django | 4.0.10 | 6.0.x (시험한 값 6.0.11) |
| Wagtail | 2.16.3 | 8.1.x (시험한 값 8.1.1) |
| 설정 | `bakerydemo.settings.dev` | 같음 |

데이터 규모(현행): 전체 페이지 30(API `total_count`), 라이브 블로그 글 6, 빵 11, 매장 6, 이미지 37, 문서 0, 문의 제출 1.

모든 확인은 **DB 복사본**에서 한다. 원본 `bakerydemodb`와 `bakerydemo/media/`는 열지 않는다.

## 2. 지킬 기능 (`notes/request.md`)

| ID | 기능 | 확인 방법 | 기대값 (현행) |
|---|---|---|---|
| F1 | 메뉴 | `/` 등 48개 주소의 헤더 HTML (§6) | 메뉴 항목, 하위 메뉴, active 표시가 현행 HTML과 같다. ☰ 단추 마크업(`data-toggle="collapse"`, `#main-navigation`)이 그대로다. 열고 닫히는 동작은 브라우저에서 본다(§9). |
| F2 | 블로그 목록 순서 | `/blog/` 의 `blog-list-title` | `The Great Icelandic Baking Show` → `Desserts with Benefits` → `Bread and Circuses` → `The Joy of (Baking) Soda` → `The Greatest Thing Since Sliced Bread` → `Tracking Wild Yeast` (`date_published` 내림차순, 6건) |
| F3 | 블로그 태그 | `/blog/tags/<slug>/` | 태그 목록 6개: `baking`, `dessert`, `fermentation`, `fire`, `grain`, `sandwich`. 태그 화면에 그 태그의 글만 남는다. 없는 태그와 `/blog/tags/`는 `/blog/`로 302. 태그 화면의 글 **순서**는 K2 참고. |
| F4 | 빵 | `/breads/`, 빵 상세 11개 | 빵 11개, 각각 Origin과 Type이 현행 HTML과 같다. 빵 목록은 12개씩 쪽 나눔. |
| F5 | 매장 | 매장 목록과 상세 6개 | 영업시간 표시가 현행과 같다. 예: Reykjavik `MON 09:00-18:00`, `TUES 09:00-20:00`, `WED 06:00-18:00`, `THUR 09:00-22:00`, `FRI 09:00-18:00`, `SAT 09:00-13:00`, `SUN` 휴무. 영업 상태 문구는 K1 참고. |
| F6 | 검색 | `/search/?q=` | `bread` → 6건 · `cake` → 8건 · 빈 검색어 → 0건("You didn't search for anything!") · `zzzz` → 0건("No results found"). 결과 줄은 `Blog post:`, `Location:`, `Bread` 표시와 링크. 검색어는 `Query`에 기록된다. 8.1은 `bread`가 5건이다(§4 B1). |
| F7 | 문의 | `/contact-us/` 에 올바른 값으로 POST | 응답 200에 감사 화면(`form-page-thanks`), 메일 1통, 제출 내역 +1. 값이 빠진 POST의 오류 표시는 **미측정**(올리기 전에 측정해서 채운다). |
| F8 | 외부 연동 API | §6의 API 주소 | 아래 §3 |
| F9 | 데이터 | 복사본 DB | 페이지 30, 이미지 37, 문서 0. 기존 마이그레이션이 끝까지 적용된다. |

## 3. 외부 연동 API 기준 (F8)

| 주소 | 기대값 |
|---|---|
| `/api/v2/pages/?limit=50` | 현행과 **글자까지 같다**. `total_count` 30, 첫 항목 `id` 60(`base.HomePage`), 둘째 `id` 3(`breads.BreadsIndexPage`) |
| `/api/v2/pages/?type=blog.BlogPage&limit=50` | 현행과 같다 |
| `/api/v2/pages/?type=locations.LocationPage` | 현행과 같다 |
| `/api/v2/pages/?type=breads.BreadPage&limit=1` | `total_count` 11 |
| `/api/v2/pages/34/` | 현행과 같다 |
| `/api/v2/pages/?order=-first_published_at&limit=3` | 현행과 같다 |
| `/api/v2/images/?limit=50` | 현행과 같다. `total_count` 37 |
| `/api/v2/documents/?limit=1` | `total_count` 0 |
| `/api/v2/pages/?type=blog.BlogPage&fields=introduction,date_published,tags` | HTTP 400, 메시지 `unknown fields: date_published, introduction, tags` (`api_fields`를 추가하지 않는다) |
| `/api/v2/pages/?search=bread` | 현행 `total_count` 6. 8.1은 5(§4 B1) |

항목 이름, 값, `meta.type`, `detail_url`, `html_url`이 같아야 한다. 도메인은 시험 서버 주소로 같은 조건에서 비교한다.

## 4. 현행의 알려진 차이와 결정 (`notes/keep.md`, `notes/gap.md`)

기대값은 **현행 값**이다. 사용자가 고치기로 정하면 정한 값으로 바꾸고 §0의 기록을 남긴다.

| ID | 현행 값(지금 기대값) | 결정 |
|---|---|---|
| K1 매장 영업 상태 | 2026-12-07(월)~13(일) 낮 12시에 Reykjavik `is_open()`: 월 True, 화 **False**, 수 True, 목 **False**, 금 True, 토 True, 일 False | `[결정]` 유지 / 고침(화·목 True) |
| K2 태그 화면 정렬 | `yeast` → `Tracking Wild Yeast`, `Bread and Circuses`, `The Joy of (Baking) Soda` (목록과 다름). `fermentation` → `Tracking Wild Yeast`, `The Great Icelandic Baking Show` (목록과 다름). `grain`은 목록과 같다 | `[결정]` 유지 / 고침(날짜 내림차순) |
| K3 빵 쪽 나눔 막대 | `/breads/` 가 `class="pagination"`을 포함, 빵 항목 11개 | `[결정]` 유지 / 고침(막대 없음) |
| B1 검색 결과 | 8.1에서 `bread` 검색이 6건 → 5건(`Bagel` 빠짐), API 검색도 6 → 5. `cake`, `icelandic`, `wild`, `Reykjavik`, `flour`는 같았다 | `[결정]` 현행과 같게 맞춘다 / 차이를 받아들인다 |

허용 차이 후보(시험에서 보인 것). 사용자가 허용하기 전에는 **허용하지 않는다**.

| ID | 차이 | 허용 |
|---|---|---|
| B7 | 본문 블록 래퍼 클래스에 `w-block-…`가 추가됨(기존 `block-…` 클래스는 남음) | `[결정]` |
| B6 | 문의 폼 이메일 입력에 `maxlength="320"`, 본문에 `aria-describedby="id_body_helptext"`가 붙음 | `[결정]` |

푸터 아이콘이 사라지는 것(B2)은 허용 차이가 아니다. 아이콘 스타일을 대체해서 현행과 같게 보여야 한다.

## 5. 올리기를 막는 것의 해소 기준 (`notes/gap.md` A, 확인 명령은 `notes/problems.md`)

| ID | 확인 명령 | 통과 조건 |
|---|---|---|
| A1 | `grep -rn "wagtail\.core" bakerydemo --include='*.py' --exclude-dir=migrations` | 출력 없음 |
| A2 | `grep -rln "wagtail\.core" bakerydemo/*/migrations` 후 복사본에서 `migrate`, `showmigrations \| grep "\[ \]"` | grep 출력 없음, `migrate` 오류 없음, 미적용 없음 |
| A3·A4 | `grep -rnE "edit_handlers\|StreamFieldPanel\|ImageChooserPanel\|SnippetChooserPanel\|PageChooserPanel" bakerydemo --include='*.py'` | 출력 없음 |
| A5 | `grep -rn modeladmin bakerydemo --include='*.py'` | 출력 없음. 관리자에서 빵 분류, 사람, 푸터 문구를 편집할 수 있다(§9) |
| A6 | `manage.py check` | `ModuleNotFoundError` 없음. 푸터 아이콘 3개가 보인다(§9) |
| A7 | `manage.py shell -c "import bakerydemo.search.views; print('ok')"` | `ok` |
| A8 | 저장소 복사본에서 `rm -f bakerydemodb; migrate; load_initial_data` | `Awesome. Your data is loaded!` |
| A9 | `manage.py makemigrations --check --dry-run` | `No changes detected`, 종료 코드 0 |
| A10 | `python -c "import sys,django,wagtail; print(sys.version_info[:2], django.VERSION[:2], wagtail.__version__)"` | `(3, 12) (6, 0) 8.1.x` |

모든 명령은 `.venv312/bin/python manage.py …` 로 실행한다. 새 마이그레이션(`base 0007`, `blog 0004`)은 별도로 만든다.

## 6. 응답 비교 방법

현행(`.venv`)과 목표(`.venv312`)에서 **같은 DB 복사본으로** 아래 주소를 받아 비교한다. 비교 전 `csrfmiddlewaretoken` 값은 가린다.

- 주소(48개): `/`, 라이브 페이지 전부의 주소, 그리고
  `/search/?q=bread`, `/search/?q=cake`, `/search/?q=icelandic`, `/search/?q=wild`, `/search/?q=Reykjavik`, `/search/?q=flour`, `/blog/tags/yeast/`, `/blog/tags/nonexist/`, `/breads/?page=2`, `/sitemap.xml`, `/nonexist/`, 그리고 §3의 API 주소들
- 같음의 정의: HTTP 상태와 `Location`이 같고 본문이 같다. 단, §4에서 허용한 차이는 제외한다. API 본문은 허용 차이 없이 같아야 한다.
- 현행에서 받은 응답이 기준 응답이다. 현재는 스크래치패드(`/private/tmp/claude-501/s/971873342587/scratchpad/out_old`, 48개)에 있다. 그 자리는 재부팅 등으로 사라질 수 있다.
- 시험 서버 주소는 비교 때마다 같은 조건으로 한다.

## 7. 확인 순서

1. 시작 전: 현행에서 §6의 응답을 저장하고 K1~K3, F7의 값을 다시 잰다(미측정 항목 채우기).
2. 묶음마다(임포트 경로 → 패널 클래스 → modeladmin → wagtailfontawesome → 설정 이름 → 새 마이그레이션 → 버전 고정): `manage.py check`, `makemigrations --check --dry-run`, 해당 A 항목의 확인 명령.
3. 앱이 뜬 뒤: §6 비교, F7 문의 POST, A8.
4. 끝: §8.

## 8. 완료 조건

- §5의 A1~A10이 모두 통과한다.
- §6 비교에서 허용 차이 밖의 차이가 없다. API 응답은 §3과 같다.
- §4의 `[결정]`이 모두 채워져 있고, 고치기로 한 것은 고친 값으로 통과한다.
- F7(문의), F9(데이터)가 통과한다.
- 확인하지 못한 것(§9)을 "미확인"으로 보고에 적었다.

## 9. 아직 확인하지 못한 것

- 브라우저가 필요한 것: ☰ 메뉴가 열리고 닫히는지(F1), Google 지도, 푸터 아이콘 모양, 관리자 화면(편집, 미리보기, 스니펫 메뉴)
- 빵 쪽 나눔의 번호 링크(`?page=2` 등): 데이터가 11개뿐이라 한 쪽이다. 13개 이상일 때 확인한다.
- 값이 빠진 문의 POST의 오류 표시(F7)
- 운영 설정: Elasticsearch 백엔드, 저장소(`STORAGES`), `uwsgi`, `whitenoise`, `psycopg2`, Docker 빌드
- K1은 8.1에서 요일을 바꿔 돌려 보지 않았다.
