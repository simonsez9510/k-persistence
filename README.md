# K값은 같은 지역에서 반복되는가

18~21대 대통령선거에서 구시군별 K값이 선거마다 반복되는지 분석한 저장소입니다. 지방자치혁신연구원이 18~21대 대선 데이터 분석 컴피티션에 내기 위해 만들었습니다.

- 대시보드: https://simonsez9510.github.io/k-persistence/ (파일은 `docs/index.html`)
- 보고서 슬라이드: https://simonsez9510.github.io/k-persistence/report.html (14장. → 다음, ← 이전, S 발표자 노트, F 전체 화면)
- 보고서: [REPORT.md](REPORT.md)

**결과.** 득표 구도, 재확인표 비율, 규모, 시도를 통제한 로그 K 상관은 연속한 선거에서 0.32~0.37, 건너뛴 선거에서 0.11~0.18입니다. 원인은 이 자료로 알 수 없고, 개표의 정확성이나 부정 여부를 보여주는 결과가 아닙니다.

## 다시 계산하기

Python 3.12, `pip install -r requirements.txt`. 원자료는 저장소에 넣지 않았으며 아래 첫 명령이 주최 측 공개 주소에서 받아 SHA-256을 확인합니다.

```bash
python src/00_fetch.py
python src/01_reconcile.py > out/01_reconcile.txt    # 선관위 공식 득표와 합계 대조
python src/06_verify.py > out/06_verify.txt       # 20·21대 원본 이미지 판독값 대조
python src/10_verify18.py > out/10_verify18.txt     # 18대 원본 이미지 판독값 대조
python src/08_integrity.py > out/08_integrity.txt    # 분류+재확인=최종 확인
python src/07_robust.py > out/07_robust.txt   # 주분석과 층화 K
python src/14_exclusions.py > out/14_exclusions.txt   # 제외 기준을 바꾼 결과
python src/11_decay.py > out/11_decay.txt        # 연속한 쌍과 건너뛴 쌍 비교
python src/04_null_predict.py > out/04_null_predict.txt # 모의실험과 예측 오차
python src/03_dong.py > out/03_dong.txt         # 읍면동 단위
python src/12_export.py && python src/13_build.py   # 대시보드와 보고서 슬라이드
```

bash 기준 명령입니다. 난수 시드를 고정했습니다. 2026. 12. 31. 빈 폴더에서 원자료를 새로 받아 실행한 결과가 `out/`과 `docs/`에 있는 파일과 같았습니다.

## 폴더

| 경로 | 내용 |
|---|---|
| `src/` | 분석 코드. 공통 정의는 `common.py` |
| `out/` | 실행 결과 원문 |
| `data/manifest.json` | 원자료 주소와 SHA-256 |
| `data/verify/` | 원본 이미지에서 읽은 값과 표본 목록 |
| `figures/` | 보고서 그림. 대시보드 그림 1의 화면 캡처 |

`src/02_persistence.py`는 통제 변수가 적은 1차 모형입니다. 결론에는 `07_robust.py`를 썼고, 1차 결과도 `out/02_persistence.txt`에 남겨 두었습니다. `05_sample.py`와 `09_sample18.py`는 표본을 뽑아 원본 이미지를 내려받는 코드입니다.
