from common import *
def official(f, cols):
    T = {}
    for x in load(f):
        T.setdefault(key(x['시도'], x['구시군']), {}).setdefault((x['읍면동'].strip(), x['투표구'].strip()), [num(x[c]) for c in cols])
    return T
def total(o):
    for k in (('합계',''),('소계',''),('계',''),('','')):
        if k in o: return o[k]
    return None
O = {18: official('r18.csv', ['새누리당 박근혜','민주통합당 문재인']), 19: official('r19.csv', ['자유한국당 홍준표','더불어민주당 문재인']),
     20: official('r20.csv', ['윤석열','이재명']), 21: official('r21.csv', ['국민의힘 김문수','더불어민주당 이재명'])}
D = districts()
full18 = {key(x['시도명'], x['구시군명']): [num(x['계_박근혜']), num(x['계_문재인'])] for x in load('nec18_newstapa_district.csv')}
fin21 = {}
for x in load('k21_precinct_classified_recheck.csv'):
    a = fin21.setdefault(key(x['시도명'], x['구시군명']), [0, 0]); a[0] += num(x['최종_김문수']); a[1] += num(x['최종_이재명'])
for y in D:
    got = full18 if y == 18 else fin21 if y == 21 else {k: [v[0]+v[2], v[1]+v[3]] for k, v in D[y].items()}
    exact = near = n = 0; miss = []; worst = []
    for k, g in got.items():
        k = (k[0], k[1].replace('(통합 전)', ''))
        t = total(O[y].get(k, {}))
        if t is None: miss.append(k); continue
        n += 1; dif = [g[0]-t[0], g[1]-t[1]]; exact += dif == [0, 0]
        r = max(abs(dif[0])/t[0], abs(dif[1])/t[1]); near += r < .02; worst.append((r, k, g, t))
    worst.sort(reverse=True)
    print(f'{y}대: 구시군 {len(got)}, 공식 매칭 {n}, 완전 일치 {exact}, 차이 2% 미만 {near}, 미매칭 {miss[:8]}')
    for w in worst[:5]: print('   ', w)
print('20대 파일 인구열 점검')
p = {y: {key(x['시도'], x['district']): x for x in load(f'pe{y}res_corrected.csv')} for y in (18, 19, 20)}
same18 = sum(p[20][k]['over60'] == p[18][k]['over60'] for k in p[20] if k in p[18])
same19 = sum(p[20][k]['under50'] == p[19][k]['under50'] for k in p[20] if k in p[19])
for y in p:
    s = [num(x['under50'])+num(x['r50s'])+num(x['over60']) for x in p[y].values()]
    print(y, '연령 3열 합 범위 %.3f~%.3f' % (min(s), max(s)))
print('over60(20)=over60(18):', same18, ' under50(20)=under50(19):', same19, ' 전체', len(p[20]))
