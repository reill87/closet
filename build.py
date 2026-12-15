#!/usr/bin/env python3
"""~/Documents/내옷장 → 공개용 closet.json + 위치정보 없는 사진 + index.html 생성."""
import csv, json, os, re, datetime
from PIL import Image, ImageOps

SRC = os.path.expanduser('~/Documents/내옷장')
OUT = os.path.dirname(os.path.abspath(__file__))
BASE = 'https://reill87.github.io/closet/'
CAT = {'아우터': ('outer', 'o'), '상의': ('top', 't'), '하의': ('bottom', 'b')}
SPORTY = ['아디다스', '나이키', '푸마', '널디', '카파', '그래픽', '트랙탑']
ACCENT = {'카키', '그린', '버건디', '오렌지', '블루'}   # 민트 후드는 아주 옅어서 포인트색으로 치지 않는다

def office_ok(r):
    sub, name = r['종류'], r['이름']
    casual = sub in ('후드', '집업', '플리스', '바람막이', '맨투맨', '츄리닝') or any(k in name for k in SPORTY) \
        or '연청' in name or '워싱' in name or '반팔' in name
    return (not casual) or sub in ('셔츠', '맨투맨')   # 맨투맨은 출근 때도 입는다

items, n = [], {}
for r in csv.DictReader(open(os.path.join(SRC, '옷장목록.csv'), encoding='utf-8-sig')):
    if r['상태'] == '정리예정':
        continue
    cat, pre = CAT[r['구분']]
    n[pre] = n.get(pre, 0) + 1
    iid = f'{pre}{n[pre]:02d}'
    if r['상태'] == '제외':         # 번호는 차지하되 공개하지 않는다(기존 id 유지)
        for f in (os.path.join(OUT, 'img', iid + '.jpg'),):
            if os.path.exists(f): os.remove(f)
        continue
    im = ImageOps.exif_transpose(Image.open(os.path.join(SRC, r['사진파일']))).convert('RGB')
    im.thumbnail((600, 600))
    im.save(os.path.join(OUT, 'img', iid + '.jpg'), 'JPEG', quality=72)   # exif 미포함 = GPS 제거
    items.append({
        'id': iid, 'category': cat, 'category_ko': r['구분'], 'type': r['종류'],
        'name': re.sub(r'\(상의 더미\)', '', r['이름']).strip(), 'color': r['메인색'],
        'warmth': int(r['보온(0~4)'] or 1), 'office_ok': office_ok(r),
        'accent_color': r['메인색'] in ACCENT, 'has_hood': '후드' in r['이름'],
        'pattern': r.get('무늬') or '무지', 'sub_colors': [c for c in (r.get('보조색') or '').split('·') if c],
        'preference': int(r.get('선호(1~3)') or 2), 'note': r.get('메모') or None,
        'status': r['상태'] or None, 'image': BASE + 'img/' + iid + '.jpg',
    })

def outer_range(lo):
    return [4, 4] if lo <= -3 else [3, 4] if lo <= 3 else [2, 3] if lo <= 8 else [1, 2] if lo <= 13 else [1, 1] if lo <= 18 else None

def summary(items):
    """쇼핑 조언용 요약: 무엇이 몇 벌 있고 어느 날씨에 후보가 적은지."""
    cats = ['outer', 'top', 'bottom']
    def tally(key):
        out = {}
        for c in cats:
            d = {}
            for i in items:
                if i['category'] != c: continue
                e = d.setdefault(str(i[key]), {'total': 0, 'office_ok': 0})
                e['total'] += 1; e['office_ok'] += i['office_ok']
            out[c] = dict(sorted(d.items(), key=lambda kv: -kv[1]['total']))
        return out
    bands = [('한파', -5, 2), ('겨울', 0, 8), ('초겨울', 5, 12), ('환절기', 10, 17), ('봄가을', 15, 22), ('여름', 20, 28)]
    weather = []
    for label, lo, hi in bands:
        r = outer_range(lo); tw = [2] if hi <= 12 else [1, 2] if hi <= 19 else [1]
        row = {'label': label, 'morning_low_c': lo, 'daytime_high_c': hi}
        for k, off in (('office', True), ('any', False)):
            ok = [i for i in items if i['office_ok'] or not off]
            row[k] = {
                'outer': sum(1 for i in ok if i['category'] == 'outer' and i['type'] != '조끼' and r and r[0] <= i['warmth'] <= r[1]),
                'top': sum(1 for i in ok if i['category'] == 'top' and i['warmth'] in tw),
                'bottom': sum(1 for i in ok if i['category'] == 'bottom'),
            }
        weather.append(row)
    ko = {'outer': '아우터', 'top': '상의', 'bottom': '하의'}
    thin = [f"{w['label']}(아침 {w['morning_low_c']}도·낮 {w['daytime_high_c']}도) 출근용 {ko[c]} {w['office'][c]}벌"
            for w in weather for c in cats if 0 < w['office'][c] <= 7]
    return {
        'note': 'items 를 센 값. 한 줄에 여러 벌이 묶인 항목(이름에 "2벌", "+", "(+")은 한 벌로 센다.',
        'counts': {c: {'total': sum(1 for i in items if i['category'] == c),
                       'office_ok': sum(1 for i in items if i['category'] == c and i['office_ok'])} for c in cats},
        'by_type': tally('type'), 'by_color': tally('color'), 'by_warmth': tally('warmth'), 'by_pattern': tally('pattern'),
        'candidates_by_weather': weather,
        'thin_spots': thin,
    }

doc = {
    'updated': datetime.date.today().isoformat(),
    'description': '한 사람의 옷장 목록. 아우터+상의+하의 조합 추천용 데이터.',
    'fields': {
        'warmth': '0(반팔)~4(패딩). 옷 종류로 추정한 보온 정도',
        'office_ok': '출근(오피스 캐주얼)에 입을 수 있는지',
        'accent_color': '네이비·그레이·블랙 등 무채색이 아닌 포인트 색인지',
        'pattern': '무지 / 체크 / 스트라이프 / 블록(배색) / 그래픽(로고·프린트). 사진을 보고 적은 값',
        'sub_colors': '메인 색 외에 눈에 띄는 색. 없으면 빈 배열',
        'preference': '1(불편해서 덜 입음) / 2(보통) / 3(좋아함). 1 은 다른 후보가 있으면 피한다',
        'note': '착용감 등 본인이 남긴 메모',
    },
    'recommend_hints': {
        'outer_by_morning_low_c': {'<=-3': [4], '-2~3': [3, 4], '4~8': [2, 3], '9~13': [1, 2], '14~18': [1], '>=19': '아우터 없음'},
        'top_by_daytime_high_c': {'<=12': '보온 2(니트·맨투맨·후드)', '13~19': '보온 1~2', '>=20': '보온 1'},
        'avoid': ['포인트색 2개 이상', '상의·하의 같은 색', '후드 상의 + 후드 아우터', '셋 다 같은 색', '츄리닝(type=츄리닝) + 코트·블레이저', '무늬 있는 아우터 + 무늬 있는 상의(pattern 이 둘 다 무지가 아님)'],
        'note': '셔츠 + 얇은 아우터로 아침 6도 이하면 경량 조끼(type=조끼)를 받쳐 입기',
        'repeat_window_days': {'top': 7, 'bottom': 3, 'outer': '제한 없음(같은 아우터를 연달아 입어도 됨)'},
        'layering': '낮 최고 12도 이하 출근일에 니트(터틀넥 제외)를 고르면 안에 받쳐 입을 무지 셔츠를 함께 제안한다. '
                    '니트와 다른 색으로 고르고 pattern 이 무지인 셔츠만 쓴다(플란넬·데님·샴브레이·워크셔츠 제외). 받친 셔츠도 상의 반복 기간(7일)에 포함한다. '
                    '후보가 모자라면 같은 니트를 반복하지 말고 이 조합으로 넓힌다.',
    },
    'history': {'url': BASE + 'history.jsonl', 'format': '한 줄에 하루. date, low, high, mode(office/casual), recommended(조합 배열), worn(실제 입은 옷 id 배열 또는 null), note'},
    'summary': summary(items),
    'items': items,
}
json.dump(doc, open(os.path.join(OUT, 'closet.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)

# 보드 페이지: 템플릿 재사용, 사진 경로만 공개용으로
board = [{'id': i['id'], 'cat': i['category_ko'], 'sub': i['type'], 'color': i['color'], 'warm': i['warmth'],
          'name': i['name'], 'img': 'img/' + i['id'] + '.jpg', 'office': i['office_ok'],
          'accent': i['accent_color'], 'hood': i['has_hood'], 'pat': i['pattern'], 'pref': i['preference']} for i in items]
html = open(os.path.join(SRC, '_보드템플릿.html'), encoding='utf-8').read()
html = html.replace('/*__ITEMS__*/[]', json.dumps(board, ensure_ascii=False))
html = html.replace('<h1>내 옷장 보드</h1>', '<h1>내 옷장 보드</h1>\n  <p class="sub">데이터: <a href="closet.json" style="color:inherit">closet.json</a></p>')
open(os.path.join(OUT, 'index.html'), 'w', encoding='utf-8').write(html)
print(len(items), 'items')
