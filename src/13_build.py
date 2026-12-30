import os
R = os.path.join(os.path.dirname(__file__), '..')
def rd(p): return open(os.path.join(R, p), encoding='utf-8').read()
data = rd('dashboard/data.json').replace('<', '\\u003c')
os.makedirs(os.path.join(R, 'docs'), exist_ok=True)
for src, name in (('dashboard/template.html', 'index.html'), ('dashboard/report.html', 'report.html')):
    h = rd(src); assert h.count('__DATA__') == 1, src
    out = os.path.join(R, 'docs', name)
    open(out, 'w', encoding='utf-8', newline='\n').write(h.replace('__DATA__', data))
    print('docs/' + name, os.path.getsize(out))
