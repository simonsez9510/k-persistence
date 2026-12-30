"""제외 기준 점검: 19대에서 공식 득표와 2% 이상 다른 곳을 뺀 주분석, 21대에서 뺀 행의 규모."""
from importlib import import_module
from collections import Counter
from common import *
m = import_module('07_robust')

if __name__ == '__main__':
    D = districts(); L = {y: {k: logk(t) for k, t in D[y].items()} for y in D}; off = {}
    for x in load('r19.csv'):
        if x['읍면동'].strip() == '합계': off[key(x['시도'], x['구시군'])] = (num(x['자유한국당 홍준표']), num(x['더불어민주당 문재인']))
    bad = [k for k, t in D[19].items() if max(abs(t[i]+t[i+2]-off[k][i])/off[k][i] for i in (0, 1)) >= MAX_GAP]
    print('19대 공식 득표와 2% 이상 다른 곳', len(bad), ' '.join(sorted(a+b for a, b in bad)))
    T = {y: {k: t for k, t in D[y].items() if y != 19 or k not in bad} for y in D}
    m.table('[검정 E] 19대 2% 이상 다른 곳을 뺀 주분석', T, L, m.PAIRS)
    n = Counter(); v = [0, 0]; G = {}
    for x in load('k21_precinct_classified_recheck.csv'):
        s = num(x['최종_김문수']) + num(x['최종_이재명']); o = bool(x['제외 사유'].strip())
        if o: n[x['제외 사유'].strip()] += 1
        v[o] += s; g = G.setdefault(key(x['시도명'], x['구시군명']), [0, 0]); g[o] += s
    print(f'21대 제외 행 {sum(n.values())}, 두 후보 득표 {v[1]:,.0f} / {sum(v):,.0f} ({v[1]/sum(v):.2%})', dict(n))
    print('제외 비율이 큰 곳', [(k, f'{b/(a+b):.0%}') for k, (a, b) in sorted(G.items(), key=lambda q: -q[1][1]/sum(q[1]))[:5]])
    print('20대 포항시 남구', [x for x in load('pe20res_corrected.csv') if '남구' in x['district'] and '포항' in x['district']], official20()[('경북', '포항시남구')])
    print('20대 제외 표시', [(x['시도'], x['district'], x['보정']) for x in load('pe20res_corrected.csv') if '제외' in x['보정']])
