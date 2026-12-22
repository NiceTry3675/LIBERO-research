# RoboDawn 공개 결과 수집본

[RoboDawn 결과 사이트](https://robodawn.top/results)의 RoboTwin 2.0 기록을 옮긴 것이다. 두 가지에 쓴다.

1. **비교 기준:** 우리 실행의 성공 수를 같은 과제, 같은 시드의 사이트 결과와 비교한다.
2. **재현 충실도의 근거:** 우리가 보내는 프롬프트, 시드, 시연이 원 실험과 같은지 확인한다. 결과는 `harness_audit.json`에 있다.

## 요약

| 항목 | 값 | 출처 |
| --- | --- | --- |
| 수집일 | 2026-10-07 (한국 시각) | `collection_report.json` |
| 범위 | 과제 50개, 에피소드 500개 | `episodes.csv` |
| 사이트 성공 | 311/500 (62.2%) | `episodes.csv` |
| 우리 10과제의 사이트 성공 | 56/100 | `episodes.csv` |
| 우리 8과제의 사이트 성공 | 34/80 | `episodes.csv` |
| 45턴 전에 끝난 실패 | 189개 중 66개 | `episodes.csv` |
| 하네스 시드와 다른 에피소드 | 0개 | `episodes.csv` |
| 사이트 표기 모델 | Gemini 3.8 Flash | 에피소드 캡션 |

## 수집 방법

- 사이트는 브라우저가 아닌 접근에 403을 돌려준다. 그래서 브라우저로 Episodes 탭을 열어 과제 목록, 에피소드 카드, 캡션, 펼친 Inspect(한 턴의 프롬프트, 응답, 실행 결과)와 시스템 프롬프트를 옮겼다. 데이터 주소를 직접 부르지 않았다.
- 일부 값은 먼저 PDF에서 옮겼고 모두 브라우저로 다시 확인했다. `note` 열에 남아 있다.
- 점검: 과제별 성공 합이 311이고, 과제마다 에피소드 성공 수가 `tasks.csv`와 같고, 시드 500개가 하네스의 `valid_seeds` 앞 10개와 같다.
- 사이트에 **표시되지 않는 것:** 토큰 사용량, 실제 지연, 재시도 횟수, 요청에 시연 이미지가 들어갔는지. 화면의 리플레이 시간은 초당 300토큰을 가정한 연출이라 옮기지 않았다.
- 실패 에피소드의 턴별 기록은 여기 없다. 10-09에 따로 읽었고 `outputs/analysis/robodawn40/`과 [40과제 실패 분석](../reports/RoboDawn_40과제_실패_분석.md)에 있다.

## 파일

| 파일 | 내용 | 만든 방법 |
| --- | --- | --- |
| `browser_collection.json` | 브라우저에서 읽은 원자료. 과제, 에피소드, 화면 텍스트(`sources`) | 브라우저 수집 |
| `tasks.csv` | 과제 50줄 | 위 원자료에서 |
| `episodes.csv` | 에피소드 500줄. 시드, 턴, 결과, 시연 번호가 원자료와 모두 같다(2026-12-22 대조) | 위 원자료에서 |
| `inspect/*__turn<t>.md` | 에피소드 3개(adjust_bottle 0과 3, handover_block 0)의 10개 턴에서 프롬프트, 응답, 실행 결과 전문 | 브라우저 수집 |
| `inspect/system_prompt*.md` | 시스템 프롬프트 2개. 탁자 높이에서 나온 값만 다르다(74와 71) | 브라우저 수집 |
| `inspect/handover_block__ep0__inspect.png` | Inspect 화면 예시 | 화면 캡처 |
| `collection_report.json` | 수집일, 방법, 합계, Inspect 파일의 해시, 표시되지 않는 항목 | 수집 직후 점검 |
| `harness_audit.json` | 재현 충실도 점검 결과 | `scripts/audit_robodawn.py` |
| `reproduction_manifest.json` | 우리 실행이 읽는 목록. 과제와 에피소드마다 시드, 시연 폴더, 요청 이미지 수, 사이트 턴 수와 결과 | `scripts/audit_robodawn.py` |
| `openrouter_model.json` | 2026-10-07에 조회한 OpenRouter의 모델 정보. 기본 추론 강도는 medium, 제공자 이름에는 `gemini-3.8-flash-20260902`가 보인다 | 공개 API 조회 |

흐름은 `browser_collection.json` → `tasks.csv`, `episodes.csv` → `audit_robodawn.py`(+ `inspect/`, 고정 커밋의 하네스) → `harness_audit.json`, `reproduction_manifest.json`이다. `audit_robodawn.py`를 돌리면 마지막 두 파일을 다시 쓴다.

### `tasks.csv`

| 열 | 뜻 |
| --- | --- |
| `task` / `site_name` | 하네스의 과제 이름(밑줄) / 사이트 표기(공백) |
| `success` / `episodes` | 성공 수 / 에피소드 수(모두 10) |
| `note` | 출처와 확인일 |

### `episodes.csv`

| 열 | 뜻 |
| --- | --- |
| `task`, `episode` | 과제와 번호(0~9) |
| `expected_seed` | 하네스의 `valid_seeds`에서 미리 넣은 시드 |
| `seed` | 사이트 카드에 보인 시드 |
| `turns` | 턴 수(최대 45) |
| `outcome` | `success` / `failure` |
| `demo_entry` | 프롬프트에 들어간 시연 번호. 1이 357개, 2가 143개다. 2는 `<task>+2` 폴더의 시연이다 |
| `note` | 출처와 확인일. 45턴 전에 끝난 실패는 종료 문구 |

## 재현 충실도 점검

`harness_audit.json`이 확인한 것(RoboDawn 커밋 `9247f366`, RoboTwin 커밋 `96c1feab`):

| 항목 | 결과 |
| --- | --- |
| 사용자 프롬프트 10개 | 하네스가 만든 글과 글자까지 같음 |
| 시스템 프롬프트 2개 | 글자까지 같음 |
| 시드 | 500쌍 일치 |
| 시연 번호 | 500개 모두 시연 폴더와 이어짐 |
| 요청 하나의 이미지 수 | 14~48장(명령 예시, 시연, 현재 화면 4장) |

확인하지 못한 것도 파일에 적혀 있다.

- 뒤쪽 턴의 기억과 이미지 설명은 사이트 글을 입력으로 다시 썼다. 전체 기록과 렌더링을 다시 만든 것은 아니다.
- 시연 번호를 시뮬레이터의 물체 위치로 고르는 단계는 GPU 실행에서만 확인된다. 실행마다 `condition_check.json`이 시드와 시연을 다시 점검한다.
- 원 실험이 거친 중계 서비스와 추론 토큰 수는 공개되지 않았다. 우리는 추론 설정을 보내지 않고 모델 기본값을 쓴다.

사이트의 62.2%는 매 요청에 시연을 넣은 조건의 값이다. 논문에서 인용할 때 함께 적는다.

## 쓰는 곳

| 쓰는 쪽 | 읽는 파일 |
| --- | --- |
| `scripts/compare_robodawn.py` | `episodes.csv` |
| `scripts/run_robodawn_baseline.py`, `run_robodawn_relay.py` | `reproduction_manifest.json` |
| `scripts/audit_robodawn.py` | `tasks.csv`, `episodes.csv`, `inspect/`. Inspect 파일이 없으면 VM 준비가 멈춘다 |
| `scripts/package_robodawn.py` | `browser_collection.json`을 뺀 전부(그림 제외)를 VM용 묶음에 넣는다 |
| `tests/` | 실행기와 하네스 점검 테스트의 입력 |

우리 실행과 비교한 결과는 [부분 재현 보고서](../reports/RoboDawn_부분재현_결과.md)(10과제)와 [8과제 기준 실행](../reports/8과제_기준_실행.md)에 있다.

사이트의 글과 그림은 RoboDawn 저자의 것이다. 이 폴더는 비교와 점검에 필요한 부분만 담는다.
