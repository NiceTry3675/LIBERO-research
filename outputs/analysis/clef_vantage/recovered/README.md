# 복원한 채점 코드 (앞코 판정 시점)

2026-10-10 재시험 때 임시 폴더에만 있던 스크립트를 2026-12-22에 작업 기록에서 복원했다. 경로만 상대 경로로 바꿨다. 저장된 답(`../answers_*.jsonl`)으로 다시 돌려 [보고서](../../../../reports/앞코_판정_시점_재시험.md)의 표와 맞는지 확인했다(2026-12-22, 모델 호출 없음).

| 파일 | 하는 일 | 확인 |
| --- | --- | --- |
| `release_views.py report` | 놓기 직전 시점(P0~P3) 채점 | 보고서 P 표의 문턱값, 잡음, 잘못 보류, AUC 일치 |
| `carried_eval.py` | 들고 옮기는 중(L1) 채점 | L1 표 일치 |
| `eval_pooled.py`, `verify_vantage.py` | 놓은 직후(R1, R3) 재생+개발 합산 채점 | R 표와 파일럿 칸 일치 |
| `analyze_after_release.py` | 놓은 직후 재생만 채점 | 실행만 확인 |
| `release_views.py ask`, `run_after_release.py`, `run_tr_pooled.py`, `carried_run.py` | Clef에 묻기 | 다시 돌리지 않음. 실행하면 `answers_*.jsonl`을 덮어쓴다 |
