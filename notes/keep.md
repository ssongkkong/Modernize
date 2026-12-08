# keep — 유지 기능 중 현재 실제로 문제가 있는 것

현재 앱(Wagtail 2.16 · Django 4.0 · Python 3.10, `bakerydemodb`)을 직접 띄워 Django 테스트 클라이언트로 확인한 것만 적었다.
확인 날짜: 2026-12-08. 코드만 읽고 짐작한 것은 넣지 않았다.

올리기 전에 항목마다 "지금 동작 그대로 둔다"와 "고쳐서 올린다" 중 하나를 정해야 한다.
정하지 않으면 올린 뒤 이 동작이 바뀌었는지 가늠할 기준이 없다.

## 1. 매장: 화·목요일에 항상 "closed"로 나온다 (오류)

- 화면: 매장 상세(`/locations/<매장>/`)의 영업 상태 문구
- 현상: 화요일과 목요일에는 영업시간 안이어도 "Sorry, this location is currently closed"가 나온다.
- 확인: Reykjavik(화 09:00-20:00, 목 09:00-22:00)에 시각을 낮 12시로 고정하고 요일별로 `is_open()`을 호출했다.

  | 요일 | 월 | 화 | 수 | 목 | 금 | 토 | 일 |
  |---|---|---|---|---|---|---|---|
  | `is_open()` | True | **False** | True | **False** | True | True | False |

  일요일은 휴무라서 False가 맞다.
- 원인: `locations/choices.py`의 요일 값은 `MON, TUES, WED, THUR, FRI, SAT, SUN`이다. 그런데 `locations/models.py`의 `is_open()`은 `strftime('%a').upper()`를 쓴다. 이 값은 `TUE`, `THU`로 나오므로 두 요일만 DB 값과 맞지 않는다.
- 결정할 것: 고쳐서 올릴지, 지금 동작을 유지할지. 요청서의 "영업 상태 문구가 보인다"를 지키려면 고치는 쪽이 맞다.
- 같이 볼 것: 시각이 서버 로컬 시각(`datetime.now()`)이라 타임존을 쓰지 않는다. `TIME_ZONE`은 UTC다. 현재는 이 상태로 판정하므로, 고칠 때 기준 시각을 함께 정한다.

## 2. 블로그: 태그 화면의 정렬이 목록과 다르다 (오류)

- 화면: `/blog/tags/<태그>/`
- 현상: 블로그 목록은 `date_published` 내림차순이다. 태그 화면은 같은 순서가 아니고 트리(경로) 순서로 나온다.
- 확인: 글이 둘 이상인 태그로 비교했다.

  | 태그 | 실제 순서 | 목록 기준 순서 | 같은가 |
  |---|---|---|---|
  | `yeast` | Tracking Wild Yeast → Bread and Circuses → The Joy of (Baking) Soda | Bread and Circuses → The Joy of (Baking) Soda → Tracking Wild Yeast | 다름 |
  | `fermentation` | Tracking Wild Yeast → The Great Icelandic Baking Show | The Great Icelandic Baking Show → Tracking Wild Yeast | 다름 |
  | `grain` | The Great Icelandic Baking Show → The Joy of (Baking) Soda | 같음 | 같음 |

  `grain`이 같은 것은 우연이다.
- 원인: `BlogIndexPage.tag_archive()`가 `get_posts()`를 쓰는데 정렬이 없다. 목록(`get_context`)에는 `order_by('-date_published')`가 있다.
- 요청서의 "글 목록의 순서가 그대로"가 태그 화면까지 포함하는지 정해야 한다. 포함한다면 고쳐서 올리고, 아니면 지금 순서를 기준으로 삼는다.

## 3. 빵 목록: 한 페이지뿐이어도 페이지 이동 막대가 나온다 (사소)

- 화면: `/breads/`
- 현상: 빵 11개는 한 페이지(12개씩)에 다 들어가는데도 페이지 이동 막대가 나온다. 막대에는 이전/다음(비활성)과 `1`만 있다.
- 원인: 템플릿 조건이 `breads.paginator.count > 1`이다. `count`는 빵의 개수이므로 빵이 2개만 있어도 나온다.
- 올린 뒤에도 같은 상태로 두려면 이 조건을 그대로 옮긴다. 고치려면 `num_pages > 1`로 바꾼다.
- 확인 못 한 것: 데이터에 빵이 11개뿐이라 페이지 번호 링크(`?page=&page=2` 모양)가 실제로 어떻게 열리는지는 돌려 보지 못했다. 12개를 넘기는 데이터로 따로 확인해야 한다.

## 4. 외부 연동 API: 올릴 때 기준이 되는 지금 응답 (문제는 아니지만 알아 둘 것)

- `/api/v2/pages/`는 `id`, `meta`(`type`, `detail_url`, `html_url`, `slug`, `first_published_at`, `locale`), `title`만 돌려준다.
- 모델에 `api_fields`가 없어서 `fields=introduction,date_published,tags`를 붙이면 400(`unknown fields: …`)이 난다.
- 이 상태가 "항목 이름과 값이 그대로"의 기준이다. 올린 뒤에 항목이 늘어나거나 줄어들면 외부 호출자가 영향을 받을 수 있다.
- `/api/v2/documents/`는 현재 DB에 문서가 없어서 `total_count: 0`이다. 문서가 있는 상태의 응답은 확인하지 못했다.

## 정상으로 확인된 것

- 메뉴, 홈, 블로그 목록과 태그 링크(없는 태그와 `/tags/`는 목록으로 이동), 빵 목록의 `page` 오류 처리, 매장 목록, 검색(글, 빵, 매장이 나오고 검색어가 없으면 결과가 없음), 문의 폼 화면, 사이트맵, 404가 현재 응답한다.
- 문의 폼의 제출과 감사 화면, 메일 발송은 이번에 제출을 보내 보지 않았다.
- 모바일 ☰ 메뉴와 Google 지도는 브라우저가 필요해서 확인하지 못했다.
