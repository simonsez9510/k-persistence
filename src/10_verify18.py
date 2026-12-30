"""18대 원본 판독값을 선관위 투표구별 공식 득표와 대조하고, 울릉군은 장별 합을 구시군 네 칸과 맞춘다"""
from common import *
import re
def nm(s): return re.sub(r'[\s·.,]|제(?=\d)', '', s)
M = list(csv.DictReader(open(os.path.join(RAW, '..', 'verify', 'manual_read18.csv'), encoding='utf-8-sig')))
O = {}
for x in load('r18.csv'): O.setdefault(key(x['시도'], x['구시군']), []).append((x['투표구'], num(x['새누리당 박근혜']), num(x['민주통합당 문재인'])))
ok = 0; assert len(M) == 26 and len({m['id'] for m in M}) == 26 and len({(m['구시군'], m['투표구'], m['f1']) for m in M}) == 26
for m in M:
    c = [num(m[k]) for k in ('c1','c2','r1','r2','f1','f2')]; arith = c[0]+c[2] == c[4] and c[1]+c[3] == c[5]
    hit = [o for o in O[key(m['시도'], m['구시군'])] if (nm(o[0]) == nm(m['투표구']))]
    good = len(hit) == 1 and hit[0][1:] == (c[4], c[5]); ok += good and arith
    if not (good and arith): print('불일치', m['id'], m['구시군'], m['투표구'], c, '산술', arith, '공식', hit)
print(f'18대 {len(M)}장: 분류+미분류=계 및 공식 득표 모두 일치 {ok}장')
u = districts()[18][('경북', '울릉군')]
s = [sum(num(m[k]) for m in M if m['구시군'] == '울릉군') for k in ('r1','r2','c1','c2')]
left = [a-b for a, b in zip(u, s)]; off = [o for o in O[('경북','울릉군')] if nm(o[0]) == '서면2투'][0]
print('울릉군 분석 파일 네 칸', u, '원본 6장 합', s, '남는 값', left, '| 원본이 없는 서면 제2투 공식 득표', off[1:], '남는 값의 후보별 합', (left[0]+left[2], left[1]+left[3]))
if ok != len(M) or (left[0]+left[2], left[1]+left[3]) != off[1:] or min(left) < 0: sys.exit('18대 대조 실패')
