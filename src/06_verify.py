"""원본 이미지 판독값과 전사값 대조, 20대·19대 구시군 파일과 하위 원자료 대조"""
from common import *
from collections import defaultdict
V = os.path.join(RAW, '..', 'verify')
def rd(f): return list(csv.DictReader(open(os.path.join(V, f), encoding='utf-8-sig')))
M = {x['id']: [num(x[c]) for c in ('c1','c2','r1','r2','f1','f2')] for x in rd('manual_read.csv')}
bad, n = defaultdict(list), defaultdict(int)
for x in rd('sample_key.csv'):
    k = [num(x[c]) for c in ('분류_이','분류_상대','재확인_이','재확인_상대','최종_이','최종_상대')]; y = x['id'][:2]; n[y] += 1
    if k != M[x['id']]: bad[y].append((x['id'], x['구시군'], x['투표구'] or x['읍면동'], '원본', M[x['id']], '파일', k))
for y in n:
    print(f'{y}대 표본 {n[y]}장 x 6칸: 불일치 {len(bad[y])}장')
    for b in bad[y]: print('  ', *b)
RG = {'seoul':'서울','busan':'부산','daegu':'대구','incheon':'인천','gwangju':'광주','daejeon':'대전','ulsan':'울산','gyeonggi':'경기','gangwon':'강원','chungbuk':'충북','chungnam':'충남','jeonbuk':'전북','jeonnam':'전남','gyeongbuk':'경북','gyeongnam':'경남'}
S = defaultdict(lambda: [0]*4)
for x in load('d20.csv'):
    v = [num(x[c]) for c in ('g_rc_윤석열','g_rc_이재명','g_cl_윤석열','g_cl_이재명')]
    if x['constraint_pass'] == '1' and v[0] <= .3*(v[0]+v[2]+1) and v[1] <= .3*(v[1]+v[3]+1):
        for i in range(4): S[key(RG[x['region']], x['district'])][i] += v[i]
D = districts(); off = official20()
c = [k for k in S if k in D[20] and sum(S[k]) > .9*sum(off[k])]
a, b = np.array([logk(S[k]) for k in c]), np.array([logk(D[20][k]) for k in c])
print(f'20대 구시군 K: 판독값 합산(공식 득표 90%+ 포착) vs 분석 파일, n={len(c)}, r={wcorr(a,b):.3f}, |로그차| 중앙값 {np.median(abs(a-b)):.3f}')
for k in sorted(c, key=lambda k: -abs(logk(S[k])-logk(D[20][k])))[:8]: print('  ', k, S[k], D[20][k])
A = defaultdict(lambda: [0]*4)
for x in load('a19.csv'):
    if x['행구분'] == '투표구' or (x['행구분'] == '구시군소계' and x['종류'] in ('관내사전','관외사전','재외')):
        for i, h in enumerate(('미분류_홍준표','미분류_문재인','분류_홍준표','분류_문재인')): A[key(x['시도'], x['구시군'])][i] += num(x[h])
m = [k for k in D[19] if A.get(k) != D[19][k]]
print(f'19대: 투표구 원자료 합 = 구시군 파일 {len(D[19])-len(m)}/{len(D[19])}', [(k, A.get(k), D[19][k]) for k in m[:6]])
