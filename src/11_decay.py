"""연속한 선거 쌍(18-19, 19-20, 20-21)과 건너뛴 쌍(18-20, 18-21, 19-21)의 통제 상관 차이. 결과를 본 뒤 추가한 탐색 분석"""
from common import *
import importlib
R = importlib.import_module('07_robust')
D = districts(); L = {y: {k: logk(t) for k, t in D[y].items()} for y in D}
ks = sorted(set.intersection(*(set(D[y]) for y in D))); Y = {y: np.array([L[y][k] for k in ks]) for y in D}
M = {q: R.design(D, ks, *q) for q in R.PAIRS}; NEAR = ((18,19),(19,20),(20,21))
def pair_r(j): return {q: wcorr(R.res(Y[q[0]][j], M[q][j]), R.res(Y[q[1]][j], M[q][j])) for q in R.PAIRS}
def gap(c): return np.mean([c[q] for q in NEAR]) - np.mean([c[q] for q in c if q not in NEAR])
rng = np.random.default_rng(20270101); c = pair_r(np.arange(len(ks)))
bs = np.array([gap(pair_r(rng.integers(0, len(ks), len(ks)))) for _ in range(1000)])
print(f'네 선거 모두 있는 구시군 {len(ks)}', {f'{a}-{b}': round(v, 2) for (a, b), v in c.items()})
print(f'연속 쌍 평균 - 건너뛴 쌍 평균 = {gap(c):.3f} [{np.percentile(bs,2.5):.3f},{np.percentile(bs,97.5):.3f}]')
