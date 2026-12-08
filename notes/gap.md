# gap — Wagtail 8.1 · Django 6 · Python 3.12 로 올릴 때의 간극

현재: Wagtail 2.16.3 · Django 4.0.10 · Python 3.10 (`requirements/base.txt:1,3`, `runtime.txt:1`).
목표: Wagtail 8.1.1 · Django 6.0.11 · Python 3.12. Wagtail 8.1.1은 Python 3.11 이상과 Django 5.2 이상이 필요하다.

## 확인한 방법

저장소는 수정하지 않았다. 아래 작업은 모두 스크래치패드의 복사본에서 했다.
- Python 3.12 venv에 Wagtail 8.1.1과 Django 6.0.11을 설치했다.
- 저장소 코드를 복사해, 막히는 곳을 하나씩 임시로 고치며 다음 오류가 나올 때까지 진행했다.
- 현행 환경과 8.1 환경에서 같은 주소 48개를 받아 응답을 비교했다.
- DB는 복사본에 `migrate`를 돌려 확인했다. 새 DB에는 픽스처 로드를 확인했다.
- 표의 "확인"에 쓴 방법은 다음 세 가지다.
  - 실행해서 확인했다.
  - 8.1 소스에서 확인했다.
  - 코드를 읽기만 했다(미실행).

## A. 올리기를 막는 것 (고치기 전에는 앱이 뜨지 않거나 설치가 안 된다)

| # | 막는 것 | 근거 (파일:줄) | 8.1에서의 모습 | 확인 |
|---|---|---|---|---|
| A1 | `wagtail.core` 패키지가 없다 | `settings/base.py:60`, `urls.py:9`, `base/models.py:16-17`, `base/blocks.py:3`, `blog/models.py:14-15`, `breads/models.py:10-11`, `locations/models.py:9,11`, `search/views.py:5`, `base/templatetags/navigation_tags.py:3`, `base/management/commands/load_initial_data.py:8` | `No module named 'wagtail.core'`. `wagtail.models`, `wagtail.fields`, `wagtail.blocks`, `wagtail.urls`로 옮겨야 하고, 앱 이름은 `wagtail`이 된다. | 실행 |
| A2 | 기존 마이그레이션이 `wagtail.core`를 임포트한다 | `base/migrations/0001_initial.py:8-9`, `base/migrations/0002_auto_20170329_0055.py:6-7`, `blog/migrations/0001_initial.py:10-11`, `blog/migrations/0003_auto_20170329_0055.py:6-7`, `breads/migrations/0001_initial.py:8-9`, `breads/migrations/0003_auto_20170329_0055.py:6-7`, `locations/migrations/0001_initial.py:9-10`, `locations/migrations/0003_auto_20170329_0055.py:6-7`. 본문은 `StreamField((…))` 형태다. | A1을 고쳐도 마이그레이션 8개가 임포트에서 실패한다. 이 줄들을 `wagtail.blocks`와 `wagtail.fields`로 바꾸면 기존 DB 복사본에 `migrate`가 끝까지 통과했다. | 실행 |
| A3 | `edit_handlers` 모듈이 없다 | `base/models.py:8,19`, `blog/models.py:13,16,18`, `breads/models.py:7,14`, `locations/models.py:10,13` | `No module named 'wagtail.admin.edit_handlers'`. `wagtail.admin.panels`로 옮겨야 한다. | 실행 |
| A4 | `StreamFieldPanel`, `ImageChooserPanel`, `SnippetChooserPanel`, `PageChooserPanel`이 없다 | `base/models.py:60,129-130,253-277,320-321,356-357`, `blog/models.py:38,82-83,156`, `breads/models.py:127-128,174`, `locations/models.py:123,169-170` | `cannot import name 'StreamFieldPanel' from 'wagtail.admin.panels'`. 전부 `FieldPanel`로 바꿔야 한다. | 실행 |
| A5 | `wagtail.contrib.modeladmin`이 없다 | `settings/base.py:57`, `base/wagtail_hooks.py:1-2,24-66,71-72` | `No module named 'wagtail.contrib.modeladmin'`. 관리자의 "Bread Categories"와 "People" 그룹 메뉴를 만드는 파일이 임포트부터 실패한다. 스니펫 viewset으로 옮겨야 한다. | 실행 |
| A6 | `wagtailfontawesome`이 8.1과 맞지 않는다 | `requirements/base.txt:4`, `settings/base.py:65`, `templates/includes/head.html:30-31` | 최신판(1.2.1)은 `pkg_resources`를 쓰고 `from wagtail.wagtailcore import hooks`(2.x 시절 경로)를 임포트해서 `No module named 'wagtail.wagtailcore'`로 실패한다. 그대로 두면 앱이 뜨지 않는다. | 실행 |
| A7 | `Query`가 옮겨졌다 | `search/views.py:6` (`from wagtail.search.models import Query`) | `cannot import name 'Query' from 'wagtail.search.models'`. `wagtail.contrib.search_promotions.models.Query`에 있다(소스 확인). | 실행 |
| A8 | 새 DB의 초기 데이터 로드가 실패한다 | `base/fixtures/bakerydemo.json:1142,1149,1156,1163,1172,1181`(`wagtailsearch.query`, `wagtailsearch.querydailyhits`), 호출은 `load_initial_data.py:34` | `Invalid model identifier: wagtailsearch.query`. 새 환경에서 `load_initial_data`가 실패하고(`.travis.yml:25`도 마찬가지), 기존 DB 마이그레이션은 이 문제와 별개로 통과한다. | 실행 |
| A9 | 비운 마이그레이션이 새로 필요하다 | `base/models.py`(`FormField`, `FormPage`), `blog/models.py:35-45`(`BlogPageTag`) | `makemigrations --check`가 `base 0007`(formfield choices/default_value, formpage from_address/to_address)과 `blog 0004`(blogpagetag tag)를 만들려 한다. CI는 이 명령을 돌리므로(`.travis.yml:24`) 실패한다. | 실행 |
| A10 | Python 3.12와 Django 6 버전 고정 | `requirements/base.txt:1-5`, `requirements/production.txt`, `runtime.txt:1`, `Dockerfile:1,33` | Django `<4.1`, Wagtail `<2.17`, `python-3.10.2`, `python:3.9-slim`, `python3.9 -m venv`가 모두 목표와 어긋난다. | 코드 읽기 |

## B. 올리면 깨질 수 있는 기능 (앱은 뜨지만 동작이 달라지거나 환경에 따라 실패한다)

| # | 기능 | 근거 (파일:줄) | 차이 | 확인 |
|---|---|---|---|---|
| B1 | **검색** — 검색 결과가 달라진다 | `search/views.py:17-31` (DB 검색 분기), `search/views.py:35-36` (`Query.add_hit`), `templates/search/search_results.html` | `bread` 검색에서 현행은 6건(Bagel 포함)이고 8.1은 5건이다. Bagel이 빠진다. 같은 질의의 `/api/v2/pages/?search=bread`도 총 6건에서 5건으로 줄고 순서도 바뀐다. 검색 결과가 같아야 하는 요구와 충돌한다. `cake`, `icelandic`, `wild`, `Reykjavik`, `flour`는 같았다. | 실행(현행과 비교) |
| B2 | **푸터 아이콘** — 사라진다 | `templates/includes/footer.html:9-11` 외 `fa fa-github`·`fa fa-twitter`·`fa fa-link`, 스타일은 `templates/includes/head.html:31`(`fontawesome_css`)이 불러온다 | A6 때문에 패키지를 빼면 이 CSS 링크(`/static/wagtailfontawesome/css/fontawesome.css`)가 없어져 푸터 아이콘이 깨진다. `static/css`에는 FontAwesome이 없다. | 실행(HTML 비교) |
| B2a | 관리자 블록 아이콘 | `base/blocks.py:48,59,66`(`fa-quote-left` 등), `base/wagtail_hooks.py:43,51`(`menu_icon`) | 같은 이유로 관리자 아이콘이 사라질 수 있다(사용자 화면 아님). | 코드 읽기 |
| B3 | **운영 설정의 검색 백엔드** | `settings/production.py:54` (`wagtail.search.backends.elasticsearch5`), `requirements/production.txt` (`elasticsearch==5.5.3`) | 8.1의 백엔드는 `elasticsearch7`, `8`, `9`와 `opensearch2`, `3`, `database`만 있다. Elasticsearch를 쓰는 환경은 기동 시 실패한다. | 소스 확인 |
| B4 | **운영 설정의 저장소 이름** | `settings/production.py:92` (`STATICFILES_STORAGE`), `101`, `110` (`DEFAULT_FILE_STORAGE`) | Django 6에는 이 설정이 없다(전역 설정에 없음). 정적 파일 해시와 S3/GCS 업로드가 조용히 무시된다. `STORAGES`로 옮겨야 한다. | 소스 확인 |
| B5 | **운영 의존성** | `requirements/production.txt` (`uwsgi<2.1`, `psycopg2<3`, `whitenoise<5.1`, `django-storages<1.9`, `boto3==1.9.189`, `google-cloud-storage==1.20.0`, `dj-database-url==0.4.1` 등) | 모두 Django 4.0 시절에 맞춘 고정이다. Django 6과 Python 3.12에서 설치와 동작이 되는지 확인하지 못했다. | 미확인 |
| B6 | **문의 폼** | `base/models.py:326-358`(`FormPage`), `templates/base/form_page.html` | 제출 → 감사 화면 → 메일 1통 → 제출 1건 저장은 현행과 8.1에서 같았다. 다만 이메일 필드에 `maxlength="320"`, 본문에 `aria-describedby`가 새로 붙는다. 그리고 A9의 마이그레이션(폼 필드 `choices`, `default_value`, 보내는/받는 주소)이 데이터 모양에 영향을 준다. | 실행(현행과 비교) |
| B7 | **블록 HTML 클래스** | `templates/blocks/*.html`, `base/blocks.py` | 본문 블록의 래퍼 클래스가 `block-paragraph_block`에서 `w-block-paragraph_block block-paragraph_block`으로 바뀐다(`w-block-…` 추가). 기존 클래스는 남아 있어 현재 스타일은 유지된다. | 실행(HTML 비교) |
| B8 | **설정 이름 변경** | `settings/dev.py:8`, `settings/production.py:34` (`BASE_URL`), `settings/base.py:152` (`USE_L10N`) | `BASE_URL`은 `WAGTAILADMIN_BASE_URL`로 바뀌었다. 안 바꾸면 경고(`wagtailadmin.W003`)가 나고 알림 메일과 userbar 주소가 틀릴 수 있다. `USE_L10N`은 Django 5에서 제거되어 아무 효과가 없다. 둘 다 오류는 나지 않는다. | 실행(경고 확인) |
| B9 | **디버그 툴바** | `urls.py:5,24`, `settings/base.py:66,78` | 최신판(9.0.0)은 설치됐다. 지금은 `DEBUG`가 아니어도 `urls.py`가 항상 임포트하고 `/__debug__/`를 연다(`INTERNAL_IPS`는 주석 처리돼 화면은 안 뜬다). 운영에서 패키지가 없으면 앱이 못 뜬다. | 코드 읽기 |

## C. 올려도 그대로인 것 (비교로 확인)

| 기능 | 결과 |
|---|---|
| 외부 연동 API | `/api/v2/pages/`, `images/`, `pages/34/`, `type=blog.BlogPage`, `order=-first_published_at`의 응답이 현행과 글자 하나까지 같았다. 항목 이름, 값, `meta.type`, `detail_url`, `html_url`이 그대로다. **다만 `?search=`는 B1 때문에 다르다.** |
| 메뉴, 홈, 블로그, 빵, 매장, 갤러리, About, 문의 화면 | 48개 주소가 모두 같은 상태 코드이고, HTML은 B2, B6, B7의 차이를 빼면 같았다. `self`와 `breadcrumbs`는 8.1에서도 그대로 동작했다(`wagtail/models/pages.py:1334`). |
| 기존 DB | 현재 DB 복사본에 `migrate`가 통과했다(A2를 고친 뒤). 페이지 30개, 이미지 37개가 그대로 읽혔다. |
| 블로그 태그 정렬, 매장 화·목 영업 상태 | 태그 화면(`/blog/tags/yeast/`)과 매장 화면의 HTML이 현행과 같았으므로 태그 정렬은 `notes/keep.md`에 적은 동작이 8.1에서도 같다. 매장 영업 상태는 `is_open()` 코드가 그대로라 같을 것으로 보지만, 요일을 바꿔 8.1에서 돌려 보지는 않았다. 고칠지 말지는 올리는 일과 별개다. |

## D. 확인하지 못한 것

- 8.1에서 모바일 ☰ 메뉴(jQuery 1.12.4, Bootstrap 3)와 Google 지도의 동작. 브라우저가 필요하다.
- 8.1에서 페이지 번호 링크(`?page=&page=2`)의 동작. 빵 데이터가 11개뿐이라 한 페이지다.
- 운영 의존성(B5)과 `uwsgi`, Docker 빌드.
- 관리자 화면(편집, 미리보기, 스니펫 메뉴).
- `load_initial_data`는 A8까지만 확인했다. 그 뒤 픽스처가 끝까지 들어가는지는 보지 못했다.

## 작업 중 알려 둘 것

확인하느라 현행 앱을 `bakerydemodb`에 대고 돌려서 검색 통계(`Query` 방문 횟수)가 올라갔다. 이번 단계의 변화는 되돌려 두었고(작업 시작 시점으로 복원), 이전 단계(`keep.md`를 쓸 때)에 돌린 검색 몇 건은 그대로 남아 있다. 문의 폼 제출 1건도 한 번 들어갔다가 되돌렸다. 이 파일은 `.gitignore` 대상이다.
