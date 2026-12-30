import hashlib, json, os, sys, urllib.request
from concurrent.futures import ThreadPoolExecutor
sys.stdout.reconfigure(encoding='utf-8')
ROOT = os.path.join(os.path.dirname(__file__), '..'); RAW = os.path.join(ROOT, 'data', 'raw'); os.makedirs(RAW, exist_ok=True)
MAN = json.load(open(os.path.join(ROOT, 'data', 'manifest.json'), encoding='utf-8'))
def sha(p): return hashlib.sha256(open(p, 'rb').read().replace(b'\r\n', b'\n')).hexdigest()
def get(name):
    p = os.path.join(RAW, name); m = MAN[name]
    if os.path.exists(p) and sha(p) == m['sha256']: return name, '일치'
    if os.path.exists(p): return name, '기존 파일의 해시가 다름: 덮어쓰지 않음'
    t = p + '.part'
    try: urllib.request.urlretrieve(m['url'], t)
    except OSError as e: return name, f'내려받기 실패: {e}'
    if sha(t) != m['sha256']: return name, '해시 불일치: 원본이 바뀌었을 수 있어 .part로만 남김'
    os.replace(t, p)
    return name, '내려받음, 일치'
if __name__ == '__main__':
    with ThreadPoolExecutor(6) as ex: R = list(ex.map(get, MAN))
    for r in R: print(*r)
    sys.exit(any(not r[1].endswith('일치') or '불일치' in r[1] for r in R))
