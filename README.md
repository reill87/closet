# closet

한 사람의 옷장(아우터·상의·하의) 데이터와 조합 보드.

- 보드: https://reill87.github.io/closet/
- 데이터(JSON): https://reill87.github.io/closet/closet.json

## 에이전트용 안내

`closet.json` 을 GET 하면 된다. 인증 없음, 읽기 전용.

| 필드 | 의미 |
|---|---|
| `items[].id` | `o`=아우터, `t`=상의, `b`=하의 + 번호 |
| `items[].category` | `outer` / `top` / `bottom` |
| `items[].type` | 패딩·코트·자켓·니트·셔츠·데님·슬랙스 등 |
| `items[].color` | 메인 색 |
| `items[].pattern` | 무지·체크·스트라이프·블록·그래픽 |
| `items[].sub_colors` | 메인 색 외에 눈에 띄는 색 |
| `items[].warmth` | 0(반팔)~4(패딩), 옷 종류로 추정 |
| `items[].office_ok` | 출근(오피스 캐주얼) 가능 여부 |
| `items[].image` | 사진 URL (위치정보 제거됨) |
| `recommend_hints` | 기온별 보온 기준, 피할 조합, 반복 금지 기간(`repeat_window_days`), 겹쳐 입기 규칙(`layering`) |
| `items[].preference`, `items[].note` | 선호도(1 불편 ~ 3 좋아함)와 착용감 메모 |
| `history.jsonl` | 날짜별 추천과 실제 착용 기록. 한 줄에 하루(JSON Lines). 새 기록은 맨 아래에 한 줄 추가 |
| `summary` | 종류·색·보온별 벌수와 날씨별 후보 수. 쇼핑 조언 때 직접 세지 말고 이 값을 쓴다 |
| `summary.thin_spots` | 후보가 7벌 이하인 날씨·종류. 새로 사면 도움이 되는 곳 |

추천 예: 그날 아침 최저/낮 최고 기온을 구한 뒤 `recommend_hints` 기준으로 아우터 1 + 상의 1 + 하의 1 을 고르고, 옷 `name` 과 `image` 를 함께 보낸다.

쇼핑 조언 예: 사려는 옷의 종류·색·보온을 정한 뒤 `summary.by_type`, `summary.by_color` 로 이미 가진 비슷한 옷을 확인하고, `summary.thin_spots` 에 해당하는지 본다.

## 갱신

원본은 로컬 `~/Documents/내옷장/옷장목록.csv`. `python3 build.py` 로 다시 만든다.
