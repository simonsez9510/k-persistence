"""대시보드용 자료: 구시군별 K와 쌍별 통제 전후 값을 계산하고, 검정 결과는 out/07_robust.txt에서 그대로 읽는다"""
from common import *
import importlib, json, re
R = importlib.import_module('07_robust')
ROOT = os.path.join(os.path.dirname(__file__), '..')
D = districts(); L = {y: {k: logk(t) for k, t in D[y].items()} for y in D}
keys = sorted(set().union(*(D[y] for y in D))); ix = {k: i for i, k in enumerate(keys)}
dist = [{'s': k[0], 'g': k[1], 'k': {y: round(math.exp(L[y][k]), 7) if k in L[y] else None for y in D},
         't': {y: [int(v) for v in D[y][k]] if k in D[y] else None for y in D}} for k in keys]
pairs, now = {}, {}
for a, b in R.PAIRS:
    ks = sorted(set(D[a]) & set(D[b])); M = R.design(D, ks, a, b); x, z = (np.array([L[y][k] for k in ks]) for y in (a, b))
    pairs[f'{a}-{b}'] = {'i': [ix[k] for k in ks], 'x': [round(float(v), 7) for v in R.res(x, M)], 'y': [round(float(v), 7) for v in R.res(z, M)]}
    now[f'{a}-{b}'] = (len(ks), round(wcorr(x, z), 2), round(wcorr(R.res(x, M), R.res(z, M)), 2))
res, sec = {}, None
NAME = {'주분석': 'main', '검정 A': 'strat', '검정 B': 'day', '검정 C': 'drop6', '검정 D': 'blank'}
for line in open(os.path.join(ROOT, 'out', '07_robust.txt'), encoding='utf-8'):
    h = re.match(r'\[(주분석|검정 [ABCD])\]', line)
    if h: sec = NAME[h[1]]; res[sec] = {}
    m = re.match(r'\s+(\d+-\d+) n=(\d+) 단순 (-?[\d.]+) \| 전체 통제 (-?[\d.]+) \[(-?[\d.]+),(-?[\d.]+)\] \| 양측 p=([\d.]+) Holm=([\d.]+)', line)
    if m: res[sec][m[1]] = {'n': int(m[2]), **dict(zip(('raw', 'r', 'lo', 'hi', 'p', 'holm'), map(float, m.groups()[2:])))}
assert [len(res[k]) for k in ('main', 'strat', 'day', 'drop6')] == [6, 3, 3, 6]
for q, v in now.items():
    if v != tuple(res['main'][q][k] for k in ('n', 'raw', 'r')): sys.exit(f'{q}: 현재 계산 {v}과 out/07_robust.txt가 다름. 07_robust.py를 다시 실행')
nat = {}
for y in D:
    t = np.array(list(D[y].values())).sum(0); v = np.array(list(L[y].values()))
    nat[y] = {'n': len(v), 'pooled': round(math.exp(logk(t)), 3), 'median': round(float(np.median(np.exp(v))), 3), 'over1': int((v > 0).sum())}
json.dump({'dist': dist, 'pairs': pairs, 'res': res, 'nat': nat}, open(os.path.join(ROOT, 'dashboard', 'data.json'), 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
print('구시군', len(dist), nat)
