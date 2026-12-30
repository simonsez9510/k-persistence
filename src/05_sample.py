"""원본 대조용 무작위 표본: 전사값은 key 파일에만 두고, 이미지를 먼저 읽은 뒤 대조한다"""
from common import *
import random, urllib.request, urllib.error
from concurrent.futures import ThreadPoolExecutor
random.seed(20261231)
OUT = os.path.join(RAW, '..', 'sheets'); os.makedirs(OUT, exist_ok=True)
slug = {}
for x in load('d21.csv'):
    s = x['page_id'].split('_'); slug.setdefault((x['region'], x['district'].replace(' ', '')), set()).add(s[2])
REG = {'서울':'seoul','부산':'busan','대구':'daegu','인천':'incheon','광주':'gwangju','대전':'daejeon','울산':'ulsan','세종':'sejong','경기':'gyeonggi','강원':'gangwon','충북':'chungbuk','충남':'chungnam','전북':'jeonbuk','전남':'jeonnam','경북':'gyeongbuk','경남':'gyeongnam','제주':'jeju'}
R = [x for x in load('k21_precinct_classified_recheck.csv') if not x['제외 사유'].strip() and num(x['PDF쪽'])]
def sl(x): return slug.get((REG[SIDO[x['시도명']]], x['구시군명'].replace(' ', '')), set())
one = [x for x in R if len(sl(x)) == 1]
print('21대 분석 행', len(R), '원본 파일이 하나로 특정되는 행', len(one))
jobs, rows = [], []
for i, x in enumerate(random.sample(one, 40), 1):
    p = int(num(x['PDF쪽'])); u = f"k21-tally-archive/{REG[SIDO[x['시도명']]]}/{next(iter(sl(x)))}/p-{p:03d}.jpg"
    jobs.append((f'21_{i:02d}.jpg', u)); rows.append([f'21_{i:02d}', u, x['시도명'], x['구시군명'], x['읍면동명'], x['투표구명']] + [x[a+b] for a in ('분류_','재확인_','최종_') for b in ('이재명','김문수')])
D20 = [x for x in load('d20.csv') if x['nec_agree'] == '1' and x['constraint_pass'] == '1']
for i, x in enumerate(random.sample(D20, 20), 1):
    _, reg, s, p = x['page_id'].split('_'); u = f'k20-tally-archive/{reg}/{s}/{p[0]}-{p[1:]}.jpg'
    jobs.append((f'20_{i:02d}.jpg', u)); rows.append([f'20_{i:02d}', u, reg, x['district'], x['precinct'], ''] + [x[a+b] for a in ('g_cl_','g_rc_','g_fn_') for b in ('이재명','윤석열')])
def get(j):
    base, pg = j[1].rsplit('p-', 1); n = int(pg[:-4])
    for w in (3, 2, 1):
        try: urllib.request.urlretrieve(f'https://storage.googleapis.com/{base}p-{n:0{w}d}.jpg', os.path.join(OUT, j[0])); return None
        except urllib.error.HTTPError as e:
            if e.code != 404: return j, str(e)
    return j, '404'
with ThreadPoolExecutor(12) as ex: print('실패', [r for r in ex.map(get, jobs) if r])
with open(os.path.join(OUT, 'key.csv'), 'w', encoding='utf-8-sig', newline='') as f:
    w = csv.writer(f); w.writerow('id url 시도 구시군 읍면동 투표구 분류_이 분류_상대 재확인_이 재확인_상대 최종_이 최종_상대'.split()); w.writerows(rows)
