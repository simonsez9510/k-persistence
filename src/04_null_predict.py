"""(가) 지속성이 없다고 가정한 모의실험 (나) 이전 선거 K의 표본 밖 예측력"""
from common import *
rng = np.random.default_rng(7); D = districts()
def X(t):
    r = np.array([math.log(v[2]/v[3]) for v in t]); return np.column_stack([np.ones(len(r)), r, r**2])
def res(y, M): return y - M @ np.linalg.lstsq(M, y, rcond=None)[0]
for a, b in ((18,19),(18,20),(18,21),(19,20),(19,21),(20,21)):
    ks = sorted(set(D[a]) & set(D[b])); T = {y: [D[y][k] for k in ks] for y in (a, b)}
    L = {y: np.array([logk(t) for t in T[y]]) for y in (a, b)}
    obs = wcorr(res(L[a], X(T[a])), res(L[b], X(T[b]))); sim, P = [], {}
    for y in (a, b):
        M = X(T[y]); e = res(L[y], M); extra = max(e.var()*len(e)/(len(e)-M.shape[1]) - np.mean([1/t[0]+1/t[1] for t in T[y]]), 0)
        P[y] = (M, L[y]-e, extra, np.array([math.log(t[2]/t[3]) for t in T[y]]), np.array([int(t[0]+t[1]) for t in T[y]]))
    for _ in range(1000):
        q = []
        for y in (a, b):
            M, fit, ex, r, n = P[y]
            u = rng.binomial(n, 1/(1+np.exp(-(fit + r + rng.normal(0, math.sqrt(ex), len(n)))))).clip(1, n-1)
            q.append(res(np.log(u/(n-u)) - r, M))
        sim.append(wcorr(*q))
    M0 = X(T[b]); M2 = np.column_stack([M0, X(T[a])[:, 1:]]); M1 = np.column_stack([M2, L[a]])
    def loo(M):
        h = np.einsum('ij,jk,ik->i', M, np.linalg.inv(M.T@M), M); return math.sqrt(np.mean((res(L[b], M)/(1-h))**2))
    print(f'{a}->{b} n={len(ks)} 구도통제 상관 {obs:.2f}, 무지속 모의 95% [{np.percentile(sim,2.5):.2f},{np.percentile(sim,97.5):.2f}] | LOO 오차: 평균만 {loo(np.ones((len(ks),1))):.4f} 구도 {loo(M0):.4f} +이전구도 {loo(M2):.4f} +이전K {loo(M1):.4f}')
