# problems — 올리기를 막는 것과 기능이 틀리게 나오는 것, 근거와 직접 확인 방법

출처: `notes/gap.md`의 A(올리기를 막는 것) 전부, `notes/keep.md`의 1~3번.
`keep.md` 4번(API 기준 응답)은 문제가 아니라고 적은 항목이라 뺐다.

## 준비

업그레이드한 환경(Python 3.12)을 켜고 저장소 루트에서 실행한다.

```
export DJANGO_SETTINGS_MODULE=bakerydemo.settings.dev
```

K1~K3의 명령은 현재 환경(Wagtail 2.16, Django 4.0)에서 먼저 돌려 아래 "지금 결과"와 같은 값이 나오는 것을 확인했다.
A1~A10은 8.1 환경에서 실제로 막힌 것을 확인했고, 아래 "풀린 상태"는 고친 뒤에 나와야 하는 값이다.

## A. 올리기를 막는 것

### A1. `wagtail.core`를 임포트한다 (코드 파일)
- 근거: `settings/base.py:60`, `urls.py:9`, `base/models.py:16-17`, `base/blocks.py:3`, `blog/models.py:14-15`, `breads/models.py:10-11`, `locations/models.py:9,11`, `search/views.py:5`, `base/templatetags/navigation_tags.py:3`, `base/management/commands/load_initial_data.py:8`
- 8.1에서의 모습: `No module named 'wagtail.core'`
- 확인: `grep -rn "wagtail\.core" bakerydemo --include='*.py' --exclude-dir=migrations`
- 풀린 상태: 출력이 없다.

### A2. 기존 마이그레이션이 `wagtail.core`를 임포트한다
- 근거: `base/migrations/0001_initial.py:8-9`, `0002_auto_20170329_0055.py:6-7`, `blog/migrations/0001_initial.py:10-11`, `0003_auto_20170329_0055.py:6-7`, `breads`와 `locations`의 `0001`, `0003`도 같다.
- 확인: `grep -rln "wagtail\.core" bakerydemo/*/migrations` 다음에 `python manage.py migrate` 다음에 `python manage.py showmigrations | grep "\[ \]"`
- 풀린 상태: grep은 출력이 없다. `migrate`는 오류 없이 끝난다. `showmigrations | grep`은 출력이 없다.
- 주의: 데이터를 지키려면 DB 복사본에 대고 먼저 한다.

### A3·A4. `edit_handlers`와 옛 패널 클래스
- 근거: `edit_handlers`는 `base/models.py:8,19`, `blog/models.py:13,16,18`, `breads/models.py:7,14`, `locations/models.py:10,13`에 있다. `StreamFieldPanel`, `ImageChooserPanel`, `SnippetChooserPanel`, `PageChooserPanel`은 `base/models.py:60,129-130,253-277,320-321,356-357`, `blog/models.py:38,82-83,156`, `breads/models.py:127-128,174`, `locations/models.py:123,169-170`에 있다.
- 8.1에서의 모습: `No module named 'wagtail.admin.edit_handlers'`, `cannot import name 'StreamFieldPanel'`
- 확인: `grep -rnE "edit_handlers|StreamFieldPanel|ImageChooserPanel|SnippetChooserPanel|PageChooserPanel" bakerydemo --include='*.py'`
- 풀린 상태: 출력이 없다.

### A5. `wagtail.contrib.modeladmin`이 없다
- 근거: `settings/base.py:57`, `base/wagtail_hooks.py:1-2,24-66,71-72`
- 8.1에서의 모습: `No module named 'wagtail.contrib.modeladmin'`
- 확인: `grep -rn modeladmin bakerydemo --include='*.py'`
- 풀린 상태: 출력이 없다. 그리고 관리자(`/admin/`)에서 빵 분류(원산지, 종류, 재료), 사람, 푸터 문구를 열어 편집할 수 있는지 직접 본다.

### A6. `wagtailfontawesome`이 8.1과 맞지 않는다
- 근거: `requirements/base.txt:4`, `settings/base.py:65`, `templates/includes/head.html:30-31`
- 8.1에서의 모습: 최신판(1.2.1)이 `from wagtail.wagtailcore import hooks`를 임포트해서 `No module named 'wagtail.wagtailcore'`로 실패한다. 앱이 뜨지 않는다.
- 확인: `python manage.py check`
- 풀린 상태: `ModuleNotFoundError` 없이 끝난다. 이어서 `/`를 브라우저로 열어 푸터의 아이콘 3개(GitHub, Twitter, 링크)가 보이는지 본다. 이 패키지를 빼면 푸터 아이콘(`templates/includes/footer.html:9-11`)의 스타일 파일이 같이 없어진다.

### A7. `Query`가 옮겨졌다
- 근거: `search/views.py:6` (`from wagtail.search.models import Query`)
- 8.1에서의 모습: `cannot import name 'Query' from 'wagtail.search.models'`. 새 위치는 `wagtail.contrib.search_promotions.models`다.
- 확인: `python manage.py shell -c "import bakerydemo.search.views; print('ok')"`
- 풀린 상태: `ok`가 나온다. 그리고 `/search/?q=bread`를 열어 오류 없이 결과가 나오는지 본다.

### A8. 새 DB에서 초기 데이터 로드가 실패한다
- 근거: `base/fixtures/bakerydemo.json:1142,1149,1156,1163,1172,1181`(`wagtailsearch.query`, `wagtailsearch.querydailyhits`), 호출은 `load_initial_data.py:34`. `.travis.yml:25`도 이 명령을 쓴다.
- 8.1에서의 모습: `Invalid model identifier: wagtailsearch.query`
- 확인: 저장소를 임시 폴더에 복사해서 그곳에서 `rm -f bakerydemodb; python manage.py migrate; python manage.py load_initial_data`
- 풀린 상태: 마지막에 `Awesome. Your data is loaded!`가 나온다. 이 명령은 DB를 지우므로 원본에서는 하지 않는다.

### A9. 새 마이그레이션이 필요하다
- 근거: `base/models.py`(`FormField`, `FormPage`), `blog/models.py:35-45`(`BlogPageTag`). `.travis.yml:24`가 이 검사를 한다.
- 8.1에서의 모습: `makemigrations --check`가 `base 0007`(formfield choices/default_value, formpage from_address/to_address)과 `blog 0004`(blogpagetag tag)를 만들려 한다.
- 확인: `python manage.py makemigrations --check --dry-run; echo "exit=$?"`
- 풀린 상태: `No changes detected`와 `exit=0`이 나온다.

### A10. 버전 고정이 옛 값이다
- 근거: `requirements/base.txt:1-5`, `runtime.txt:1`, `Dockerfile:1,33`
- 확인: `python -c "import sys,django,wagtail; print(sys.version_info[:2], django.VERSION[:2], wagtail.__version__)"` 다음에 `grep -n "python" runtime.txt Dockerfile requirements/*.txt`
- 풀린 상태: 첫 줄이 `(3, 12) (6, 0) 8.1.x` 꼴이다. grep 결과에 3.9나 3.10이 남지 않는다.

### A 전체를 고친 뒤
`python manage.py runserver`를 띄우고 `/`, `/blog/`, `/breads/`, `/locations/`, `/search/?q=bread`, `/api/v2/pages/`가 모두 200으로 열리는지 본다.

## K. 기능이 틀리게 나오는 것 (`keep.md`)

K1~K3은 올려서 생기는 문제가 아니라 지금도 있는 오류다. 고치지 않고 올리면 그대로 따라온다.
태그 정렬(K2)은 8.1에서도 같은 것을 확인했다. 매장 영업 상태(K1)는 8.1에서 요일을 바꿔 돌려 보지 못했다.
세 가지 모두 고칠지, 지금 동작을 유지할지 먼저 정해야 "풀렸다"의 기준이 생긴다.

### K1. 매장: 화·목요일에 항상 "closed"
- 근거: `locations/choices.py`의 요일 값은 `TUES`, `THUR`이다. `locations/models.py:188`은 `strftime('%a').upper()`라서 `TUE`, `THU`가 나와 두 요일만 DB 값과 맞지 않는다.
- 확인:
  ```
  python manage.py shell -c "
  import datetime
  from unittest import mock
  from bakerydemo.locations import models as lm
  l = lm.LocationPage.objects.get(title='Reykjavik')
  for d in range(7,14):
      with mock.patch.object(lm,'datetime') as m:
          m.now.return_value = datetime.datetime(2026,12,d,12,0)
          print(datetime.date(2026,12,d).strftime('%a'), l.is_open())
  "
  ```
- 지금 결과: 월 True, 화 **False**, 수 True, 목 **False**, 금 True, 토 True, 일 False.
- 풀린 상태: 화와 목이 True가 된다. 일요일은 휴무라 False가 맞다.

### K2. 블로그: 태그 화면의 정렬이 목록과 다르다
- 근거: `BlogIndexPage.tag_archive()`가 정렬 없는 `get_posts()`를 쓴다(`blog/models.py`의 `tag_archive`와 `get_posts`). 목록은 `-date_published`로 정렬한다.
- 확인:
  ```
  python manage.py shell -c "
  import re
  from django.test import Client
  from bakerydemo.blog.models import BlogPage
  c = Client()
  for slug in ['yeast','fermentation']:
      h = c.get(f'/blog/tags/{slug}/').content.decode()
      got = re.findall(r'blog-list-title\">([^<]*)', h)
      exp = [p.title for p in BlogPage.objects.live().filter(tags__slug=slug).order_by('-date_published')]
      print(slug, got == exp)
  "
  ```
- 지금 결과: 두 줄 모두 `False`.
- 풀린 상태: 고치기로 했다면 두 줄 모두 `True`. 지금 순서를 유지하기로 했다면 올린 뒤에도 같은 `False`가 나와야 한다.

### K3. 빵 목록: 한 페이지뿐인데 페이지 이동 막대가 나온다
- 근거: `templates/breads/breads_index_page.html`의 `{% if breads.paginator.count > 1 %}`. `count`는 페이지 수가 아니라 빵 개수다.
- 확인:
  ```
  python manage.py shell -c "
  from django.test import Client
  h = Client().get('/breads/').content.decode()
  print('class=\"pagination\"' in h, h.count('bread-list-item'))
  "
  ```
- 지금 결과: `True 11`. 빵 11개가 한 페이지에 다 있는데도 막대가 나온다.
- 풀린 상태: 고치기로 했다면 `False 11`. 유지하기로 했다면 올린 뒤에도 `True 11`이다.
- 직접 눈으로 볼 것: 빵을 13개 이상 두고 `/breads/?page=2`로 가서 페이지 번호 링크가 동작하는지 본다. 데이터가 11개뿐이라 이 부분은 확인하지 못했다.
