"""분석에 실제로 쓰는 네 칸의 항등식·숫자 형식 점검"""
from common import *
A = load('nec18_newstapa_district.csv')
for h in ('박근혜', '문재인'):
    ok = sum(num(x['계_'+h]) == num(x['수개표_'+h])+num(x['분류_'+h])+num(x['미분류_'+h]) for x in A)
    print(f'18대 {h}: 계=수개표+분류+미분류 {ok}/{len(A)}')
R = [x for x in load('k21_precinct_classified_recheck.csv') if not x['제외 사유'].strip()]
for h in ('이재명', '김문수'):
    print(f'21대 {h}: 최종=분류+재확인', sum(num(x['최종_'+h]) == num(x['분류_'+h])+num(x['재확인_'+h]) for x in R), '/', len(R))
off = official20(); D = districts()
print('20대 네 칸 합이 두 후보 모두 공식과 일치', sum(t[0]+t[2] == off[k][0] and t[1]+t[3] == off[k][1] for k, t in D[20].items()), '/', len(D[20]))
used = {'nec18_newstapa_district.csv': ('미분류_박근혜','미분류_문재인','분류_박근혜','분류_문재인'), 'nec19_classifier_district.csv': ('U홍','U문','C홍','C문'), 'pe20res_corrected.csv': ('Y1','L1','Y2','L2')}
for f, c in used.items(): print(f, '숫자가 아닌 칸', sum(not str(x[k]).replace(',', '').replace('.', '', 1).isdigit() for x in load(f) for k in c))
print('21대 분석 행의 숫자가 아닌 칸', sum(not x[k].replace('.', '', 1).isdigit() for x in R for k in ('재확인_김문수','재확인_이재명','분류_김문수','분류_이재명')))
