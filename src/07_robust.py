"""주분석: 두 선거 구도·미분류율·규모·시도를 함께 통제한 로그 K 상관. Freedman-Lane 순열(양측), 매회 재적합 부트스트랩, Holm 보정.
층화 K(Mantel-Haenszel)는 선거일 투표구만 골라 같은 투표구 안에서 후보를 비교한다. 투표구별 K가 서로 다르면 투표구 크기 구성의 영향은 남는다."""
from common import *
from collections import defaultdict
PAIRS = ((18,19),(18,20),(18,21),(19,20),(19,21),(20,21)); NP, NB = 19999, 1000
RG = {'seoul':'서울','busan':'부산','daegu':'대구','incheon':'인천','gwangju':'광주','daejeon':'대전','ulsan':'울산','gyeonggi':'경기','gangwon':'강원','chungbuk':'충북','chungnam':'충남','jeonbuk':'전북','jeonnam':'전남','gyeongbuk':'경북','gyeongnam':'경남'}

def res(y, M): return y - M @ np.linalg.lstsq(M, y, rcond=None)[0]

def design(T, ks, a, b):
    c = [np.ones(len(ks))]
    for y in (a, b):
        t = np.array([T[y][k] for k in ks]); r = np.log(t[:,2]/t[:,3])
        c += [r, r**2, r**3, np.log(t[:,:2].sum(1)/t[:,2:].sum(1)), np.log(t.sum(1))]
    s = [k[0] for k in ks]; c += [np.array([float(v == u) for v in s]) for u in sorted(set(s))[1:]]
    M = np.column_stack(c); sd = M.std(0); sd[0] = 1
    return M / np.where(sd > 0, sd, 1)

def test(T, L, a, b, seed, boot=True):
    rng = np.random.default_rng(seed); ks = sorted(set(T[a]) & set(T[b]) & set(L[a]) & set(L[b])); M = design(T, ks, a, b)
    x, z = (np.array([L[y][k] for k in ks]) for y in (a, b)); H = np.eye(len(ks)) - M @ np.linalg.pinv(M)
    ex, ez = H @ x, H @ z; r = wcorr(ex, ez); s = np.array([k[0] for k in ks]); G = [np.where(s == u)[0] for u in sorted(set(s))]
    Z = np.empty((NP, len(ks)))
    for i in range(NP):
        for g in G: Z[i, g] = ez[rng.permutation(g)]
    Z = Z @ H; q = (Z @ ex)/np.sqrt((Z**2).sum(1)*(ex**2).sum()); p = (1+(abs(q) >= abs(r)).sum())/(NP+1); ci = None
    if boot:
        bs = []
        for _ in range(NB):
            j = rng.integers(0, len(ks), len(ks)); bs.append(wcorr(res(x[j], M[j]), res(z[j], M[j])))
        ci = np.percentile(bs, [2.5, 97.5])
    return len(ks), wcorr(x, z), r, ci, p

def holm(P):
    o = sorted(P, key=P.get); out, m = {}, 0
    for i, k in enumerate(o): m = max(m, min(1, (len(P)-i)*P[k])); out[k] = m
    return out

def table(title, T, L, pairs):
    R = {q: test(T, L, *q, seed=100*q[0]+q[1]) for q in pairs}; h = holm({q: R[q][4] for q in pairs}); print(title)
    for q in pairs:
        n, raw, r, ci, p = R[q]; print(f'  {q[0]}-{q[1]} n={n} 단순 {raw:.2f} | 전체 통제 {r:.2f} [{ci[0]:.2f},{ci[1]:.2f}] | 양측 p={p:.5f} Holm={h[q]:.4f}')
    return R

def strata(skip_blank=False):
    S = {y: defaultdict(list) for y in (19, 20, 21)}
    for x in load('a19.csv'):
        if x['행구분'] == '투표구' and x['종류'] == '일반' and not (skip_blank and '' in [x[c] for c in ('미분류_홍준표','미분류_문재인','분류_홍준표','분류_문재인')]):
            S[19][key(x['시도'], x['구시군'])].append([num(x[c]) for c in ('미분류_홍준표','미분류_문재인','분류_홍준표','분류_문재인')])
    for x in load('d20.csv'):
        if x['constraint_pass'] == '1' and x['nec_agree'] == '1' and '투' in x['precinct'] and not NOT_DAY.search(x['precinct']):
            S[20][key(RG[x['region']], x['district'])].append([num(x[c]) for c in ('g_rc_윤석열','g_rc_이재명','g_cl_윤석열','g_cl_이재명')])
    for x in load('k21_precinct_classified_recheck.csv'):
        if x['구분'] == '선거일' and not x['제외 사유'].strip():
            S[21][key(x['시도명'], x['구시군명'])].append([num(x[c]) for c in ('재확인_김문수','재확인_이재명','분류_김문수','분류_이재명')])
    T, L = {}, {}
    for y in S:
        T[y], L[y] = {}, {}
        for k, v in S[y].items():
            v = np.array(v); v = v[v.sum(1) > 0]; t = v.sum(0)
            if len(v) < 5 or t.min() < 20: continue
            n = v.sum(1); T[y][k] = list(t); L[y][k] = math.log((v[:,0]*v[:,3]/n).sum()/(v[:,1]*v[:,2]/n).sum())
    return T, L

if __name__ == '__main__':
    D = districts(); L = {y: {k: logk(t) for k, t in D[y].items()} for y in D}
    R1 = table('[주분석] 구시군 합산 K', D, L, PAIRS)
    T, M = strata()
    print('층화 K>1 구시군', {y: f'{sum(v > 0 for v in M[y].values())}/{len(M[y])}' for y in M}, '중앙값', {y: round(math.exp(np.median(list(M[y].values()))), 3) for y in M})
    R2 = table('[검정 A] 선거일 투표구 층화 K', T, M, ((19,20),(19,21),(20,21)))
    J = holm({**{('주분석',)+q: R1[q][4] for q in R1}, **{('층화',)+q: R2[q][4] for q in R2}})
    print('[참고] 주분석 6개와 층화 3개를 한 묶음으로 본 Holm', {f'{k[0]} {k[1]}-{k[2]}': round(v, 4) for k, v in J.items()})
    table('[검정 B] 같은 자료의 선거일 합산 K', T, {y: {k: logk(t) for k, t in T[y].items()} for y in T}, ((19,20),(19,21),(20,21)))
    table('[검정 D] 19대 빈칸이 있는 투표구를 뺀 층화 K', *strata(True), ((19,20),(19,21)))
    out = {('서울','송파구'),('충북','청주시상당구'),('충북','영동군'),('충북','증평군'),('경북','봉화군'),('충남','계룡시')}
    E = {y: {k: v for k, v in D[y].items() if k not in out} for y in D}
    table('[검정 C] 원자료 불일치 6곳 제외', E, L, PAIRS)
