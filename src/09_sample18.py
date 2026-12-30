"""18대 원본 표본: 개표상황표 파일만 모은 전국 목록에서 무작위 20장 + 울릉군 전체"""
from common import *
import random, re, urllib.request, urllib.error
from urllib.parse import unquote, quote
from concurrent.futures import ThreadPoolExecutor
B = 'https://storage.googleapis.com/k18-archive/originals/'
OUT = os.path.join(RAW, '..', 'sheets18'); os.makedirs(OUT, exist_ok=True)
REG = 'seoul busan daegu incheon gwangju daejeon ulsan sejong gyeonggi gangwon chungbuk chungnam jeonbuk jeonnam gyeongbuk gyeongnam jeju'.split()
def text(u): return urllib.request.urlopen(B+u, timeout=40).read().decode('utf-8')
def dirs(r): return [f'{r}/{d}' for d in re.findall(r"href='([^'./:]+)/index\.html'", text(f'{r}/index.html'))]
BAD = []
def files(d):
    try: h = text(f'{d}/index.html')
    except urllib.error.HTTPError as e:
        BAD.append((unquote(d), e.code)); return []
    return [f'{d}/{f}' for f in re.findall(r"href='([^']+\.jpg)'", h) if '개표상황표' in unquote(f)]
with ThreadPoolExecutor(16) as ex:
    D = sorted(sum(ex.map(dirs, REG), [])); F = sorted(sum(ex.map(files, D), []))
print('구시군 폴더', len(D), '개표상황표 파일', len(F), '열리지 않은 폴더', BAD)
random.seed(20261231); pick = random.sample(F, 20); ul = [f for f in F if '울릉군' in unquote(f)]
print('울릉군', len(ul))
jobs = [(f'r{i:02d}.jpg', u) for i, u in enumerate(pick, 1)] + [(f'u{i:02d}.jpg', u) for i, u in enumerate(ul, 1)]
def get(j): urllib.request.urlretrieve(B+j[1], os.path.join(OUT, j[0]))
with ThreadPoolExecutor(12) as ex: list(ex.map(get, jobs))
with open(os.path.join(RAW, '..', 'verify', 'sample18_files.csv'), 'w', encoding='utf-8-sig', newline='') as f:
    w = csv.writer(f); w.writerow(['id', 'path']); w.writerows((a[:-4], unquote(b)) for a, b in jobs)
for a, b in jobs: print(a, unquote(b))
