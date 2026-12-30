"""읍면동 단위(선거일 투표만): 같은 구시군 안에서 K가 높은 동은 다음 선거에서도 높은가"""
from common import *
import re
from collections import defaultdict
RG = {'seoul':'서울','busan':'부산','daegu':'대구','incheon':'인천','gwangju':'광주','daejeon':'대전','ulsan':'울산','gyeonggi':'경기','gangwon':'강원','chungbuk':'충북','chungnam':'충남','jeonbuk':'전북','jeonnam':'전남','gyeongbuk':'경북','gyeongnam':'경남'}
def dn(s): return re.sub(r'제(?=\d)', '', re.sub(r'[\s·.,]', '', s))
rng = np.random.default_rng(20261231)
B = {y: defaultdict(lambda: [0]*4) for y in (19, 20, 21)}
def add(y, k, v):
    for i in range(4): B[y][k][i] += v[i]
for x in load('a19.csv'):
    if x['행구분'] == '투표구' and x['종류'] == '일반':
        add(19, key(x['시도'], x['구시군'])+(dn(x['읍면동']),), [num(x[c]) for c in ('미분류_홍준표','미분류_문재인','분류_홍준표','분류_문재인')])
for x in load('d20.csv'):
    m = re.match(r'(.+?(?:읍|면|동|가))제?\d+투', dn(x['precinct']))
    if x['nec_agree'] == '1' and x['constraint_pass'] == '1' and m and not NOT_DAY.search(x['precinct']):
        add(20, key(RG[x['region']], x['district'])+(dn(m[1]),), [num(x[c]) for c in ('g_rc_윤석열','g_rc_이재명','g_cl_윤석열','g_cl_이재명')])
for x in load('k21_precinct_classified_recheck.csv'):
    if x['구분'] == '선거일' and not x['제외 사유'].strip():
        add(21, key(x['시도명'], x['구시군명'])+(dn(x['읍면동명']),), [num(x[c]) for c in ('재확인_김문수','재확인_이재명','분류_김문수','분류_이재명')])

def demean(v, g):
    out = np.empty_like(v)
    for u in set(g):
        m = g == u; out[m] = v[m] - v[m].mean()
    return out

def analyse(a, b, min_u=10):
    ks = [k for k in B[a] if k in B[b] and min(B[a][k][:2]) >= min_u and min(B[b][k][:2]) >= min_u]
    g = np.array(['|'.join(k[:2]) for k in ks]); cnt = {u: (g == u).sum() for u in set(g)}
    keep = np.array([cnt[u] >= 3 for u in g]); ks = [k for k, z in zip(ks, keep) if z]; g = g[keep]
    M, Y = [], []
    for y in (a, b):
        t = [B[y][k] for k in ks]; r = np.array([math.log(v[2]/v[3]) for v in t])
        M += [demean(r, g), demean(r**2, g)]; Y.append(demean(np.array([logk(v) for v in t]), g))
    return g, np.column_stack(M), Y

def out(y, M): return y - M @ np.linalg.lstsq(M, y, rcond=None)[0]

if __name__ == '__main__':
    print('읍면동 수', {y: len(B[y]) for y in B})
    for a, b in ((19, 20), (20, 21), (19, 21)):
        g, M, (x, z) = analyse(a, b); ex, ez = out(x, M), out(z, M); r = wcorr(ex, ez)
        us = sorted(set(g)); pos = {u: np.where(g == u)[0] for u in us}; bs, c, Q = [], 0, np.linalg.qr(M)[0]
        for _ in range(1000):
            j = np.concatenate([pos[us[i]] for i in rng.integers(0, len(us), len(us))]); bs.append(wcorr(out(x[j], M[j]), out(z[j], M[j])))
        for _ in range(4999):
            p = ez.copy()
            for u in us: p[pos[u]] = ez[rng.permutation(pos[u])]
            c += abs(wcorr(ex, p - Q @ (Q.T @ p))) >= abs(r)
        print(f'{a}-{b}: 읍면동 {len(g)}, 구시군 {len(us)}, 구내 잔차 상관 {r:.3f} [{np.percentile(bs,2.5):.3f},{np.percentile(bs,97.5):.3f}] 양측 순열 p={(c+1)/5000:.4f}')
