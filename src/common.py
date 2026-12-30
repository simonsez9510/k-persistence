import csv, math, os, re, sys
import numpy as np
sys.stdout.reconfigure(encoding='utf-8')
RAW = os.path.join(os.path.dirname(__file__), '..', 'data', 'raw')
SIDO = {'서울특별시':'서울','부산광역시':'부산','대구광역시':'대구','인천광역시':'인천','광주광역시':'광주','대전광역시':'대전','울산광역시':'울산','세종특별자치시':'세종','경기도':'경기','강원도':'강원','강원특별자치도':'강원','충청북도':'충북','충청남도':'충남','전라북도':'전북','전북특별자치도':'전북','전라남도':'전남','경상북도':'경북','경상남도':'경남','제주특별자치도':'제주'}
# 명칭·관할 변경: 인천 남구 -> 미추홀구(2018), 군위군 경북 -> 대구(2023)
RENAME = {('인천','남구'):('인천','미추홀구'), ('경북','군위군'):('대구','군위군'), ('경기','여주군'):('경기','여주시'),
          ('부산','진구'):('부산','부산진구'), ('충남','세종시'):('세종','세종'),
          **{('울산', '울산'+g): ('울산', g) for g in ('중구','남구','동구','북구','울주군')}}
NOT_DAY = re.compile('재외|사전|거소|선상|잘못|위원회')
MAX_GAP = 0.02  # 20대 파일에서 공식 득표와의 허용 차이

def load(name):
    with open(os.path.join(RAW, name), encoding='utf-8-sig') as f:
        return list(csv.DictReader(f))

def num(v):
    try: return float(str(v).replace(',', ''))
    except ValueError: return 0.0

def key(sido, gu):
    s = SIDO.get(sido.strip(), sido.strip()); g = gu.replace(' ', '')
    if s == '세종': g = '세종'
    return RENAME.get((s, g), (s, g))

def official20():
    return {key(x['시도'], x['구시군']): (num(x['윤석열']), num(x['이재명'])) for x in load('r20.csv') if x['읍면동'].strip() == '합계'}

def districts():
    """선거별 {구시군: (미분류 보수계, 미분류 민주계, 분류 보수계, 분류 민주계)}"""
    D = {18: {}, 19: {}, 20: {}, 21: {}}
    for x in load('nec18_newstapa_district.csv'):
        k = key(x['시도명'], x['구시군명'])
        if k[1] in ('청주시상당구', '청주시흥덕구'): k = (k[0], k[1]+'(통합 전)')
        D[18][k] = [num(x[c]) for c in ('미분류_박근혜','미분류_문재인','분류_박근혜','분류_문재인')]
    for x in load('nec19_classifier_district.csv'):
        D[19][key(x['시도'], x['구'])] = [num(x[c]) for c in ('U홍','U문','C홍','C문')]
    off = official20()
    for x in load('pe20res_corrected.csv'):
        k = key(x['시도'], x['district']); t = [num(x[c]) for c in ('Y2','L2','Y1','L1')]
        if '제외' in x['보정'] or k not in off: continue
        if max(abs(t[0]+t[2]-off[k][0])/off[k][0], abs(t[1]+t[3]-off[k][1])/off[k][1]) >= MAX_GAP: continue
        D[20][k] = t
    for x in load('k21_precinct_classified_recheck.csv'):
        if x['제외 사유'].strip(): continue
        k = key(x['시도명'], x['구시군명']); a = D[21].setdefault(k, [0]*4)
        for i, c in enumerate(('재확인_김문수','재확인_이재명','분류_김문수','분류_이재명')): a[i] += num(x[c])
    return D

def logk(t):
    a, b, c, d = t
    return math.log((a/b)/(c/d))

def var(t): return sum(1/v for v in t)
def wcorr(x, y): return float(np.corrcoef(x, y)[0, 1])
def rho(x, y):
    from scipy.stats import spearmanr
    return float(spearmanr(x, y)[0])
