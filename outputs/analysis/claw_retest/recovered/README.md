# 복원한 채점 코드 (빈 집기 직전 캡처)

`empty_eval.py`는 2026-10-11에 임시 폴더에만 있던 스크립트를 2026-12-22에 작업 기록에서 복원한 것이다. 경로만 상대 경로로 바꿨다. `../empty_items.json`, `../empty_clef.jsonl`로 다시 돌리면 [보고서](../../../../reports/인형뽑기_재시험_결과.md) 8절의 AUC 0.79~0.82가 나온다(모델 호출 없음). 뒷부분은 재생 폴더 `outputs/robodawn_colab/rt8d/replay`가 있어야 돈다. 마지막 블록(Gemini 교정)은 `rt8a`~`rt8c`의 `trace.json`도 필요하다. 없으면 오류 없이 틀린 값이 나온다.
