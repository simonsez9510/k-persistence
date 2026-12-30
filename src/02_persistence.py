from common import *
rng = np.random.default_rng(20261231)
D = districts(); Y = [18, 19, 20, 21]
print('구시군 수', {y: len(D[y]) for y in Y})
for a, b in ((18, 19), (19, 20), (20, 21)):
    print(a, '에만', sorted(set(D[a])-set(D[b])), '|', b, '에만', sorted(set(D[b])-set(D[a])))
for y in Y:
    lk = np.array([logk(t) for t in D[y].values()]); v = np.array([var(t) for t in D[y].values()])
    s = np.sum(list(D[y].values()), axis=0)
    print(f'{y}: 합산K {(s[0]/s[1])/(s[2]/s[3]):.3f} 중앙값K {np.exp(np.median(lk)):.3f} K>1 {int((lk>0).sum())}/{len(lk)} 로그K 분산 {lk.var(ddof=1):.4f} 표본오차 {v.mean():.4f} 신뢰도 {1-v.mean()/lk.var(ddof=1):.2f}')
age = {key(x['시도'], x['district']): num(x['over60']) for x in load('pe19res_corrected.csv')}
common = sorted(set(D[18]) & set(D[19]) & set(D[20]) & set(D[21]) & set(age))
print('네 선거 공통', len(common)); sd = [k[0] for k in common]
LK = {y: np.array([logk(D[y][k]) for k in common]) for y in Y}
R1 = {y: np.array([math.log(D[y][k][2]/D[y][k][3]) for k in common]) for y in Y}
UR = {y: np.array([math.log((D[y][k][0]+D[y][k][1])/(D[y][k][2]+D[y][k][3])) for k in common]) for y in Y}
N = np.array([math.log(sum(D[21][k])) for k in common]); A = np.array([age[k] for k in common])
S = np.array([[float(s == t) for t in sorted(set(sd))[1:]] for s in sd])
def resid(y, X):
    X = np.column_stack([np.ones(len(y)), X]); return y - X @ np.linalg.lstsq(X, y, rcond=None)[0]
def cols(y): return np.column_stack([R1[y], R1[y]**2, UR[y], A, N])
print('쌍 | 원상관 rho | 구도통제 | +미분류율·연령·규모 | +시도고정 | 순열p(시도내)')
idx = {s: np.array([i for i, t in enumerate(sd) if t == s]) for s in sorted(set(sd))}
for i, a in enumerate(Y):
    for b in Y[i+1:]:
        x, z = LK[a], LK[b]; q = lambda y: np.column_stack([R1[y], R1[y]**2])
        r1 = wcorr(resid(x, q(a)), resid(z, q(b))); r2 = wcorr(resid(x, cols(a)), resid(z, cols(b)))
        e1, e2 = resid(x, np.column_stack([cols(a), S])), resid(z, np.column_stack([cols(b), S])); r3 = wcorr(e1, e2)
        c = 0
        for _ in range(5000):
            p = np.arange(len(e2))
            for g in idx.values(): p[g] = rng.permutation(g)
            c += wcorr(e1, e2[p]) >= r3
        bs = [];
        for _ in range(2000):
            j = rng.integers(0, len(e1), len(e1)); bs.append(wcorr(e1[j], e2[j]))
        print(f'{a}-{b} r {wcorr(x,z):.2f} rho {rho(x,z):.2f} | {r1:.2f} | {r2:.2f} | {r3:.2f} [{np.percentile(bs,2.5):.2f},{np.percentile(bs,97.5):.2f}] | p={(c+1)/5001:.4f}')
print('K와 구도(R1) 상관', {y: round(wcorr(LK[y], R1[y]), 2) for y in Y})
