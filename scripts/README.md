# 스크립트 색인

`scripts/`의 모든 파일과 `src/branchlab/`의 모듈이 무엇을 하고, 무엇이 있어야 도는지 적는다. 결과 파일의 위치와 다시 만드는 비용은 [데이터_목록.md](../docs/데이터_목록.md), 실험의 결론은 [실험_목록.md](../docs/실험_목록.md)에 있다.

**돌리기 전에:** `report` 명령도 대부분 저장된 보고서를 다시 쓴다. [덮어쓰기 주의](../docs/데이터_목록.md#5-덮어쓰기-주의)를 먼저 본다.

저장소 맨 위에서 `uv run python scripts/<이름>.py`로 돌린다. 설치는 `./scripts/setup.sh`다. `uv sync`가 `branchlab`을 설치하므로 설명문에 적힌 `PYTHONPATH=src:scripts`는 붙이지 않아도 된다(2026-12-22에 `robodawn_relay.py`를 뺀 모든 파이썬 스크립트의 `--help`를 확인했다).

## 필요한 것 표시

| 표시 | 뜻 |
| --- | --- |
| 없음 | git에 있는 파일만으로 돈다 |
| trace | 로컬에만 있는 `outputs/robodawn_colab/**/trace.json` |
| 재생 | 로컬에만 있는 재생 캡처 `outputs/robodawn_colab/rt8d/replay` |
| 크롭 | 로컬에만 있는 `outputs/analysis/<실험>/img/` 등 |
| Clef | `.env`의 `CLOUDFLARE_ACCOUNT_ID`, `CLOUDFLARE_AUTH_TOKEN`. 유료 호출 |
| Gemini | Vertex 서비스 계정 키. `GOOGLE_APPLICATION_CREDENTIALS`로 경로를 준다. 유료 호출 |
| VM | Colab GPU와 RoboTwin 설치([colab/robotwin/README.md](../colab/robotwin/README.md)) |
| 10과제 재생 | 로컬에만 있는 `outputs/replay_local`([받은 자료](../docs/데이터_목록.md#4-다른-컴퓨터에서-가져온-것)) |

필요한 것은 코드를 읽어 정했다. `--help` 외의 명령은 이 색인을 만들 때 돌리지 않았다.

## 1. 설치와 로봇 실행

| 파일 | 하는 일 | 필요한 것 | 주 명령 |
| --- | --- | --- | --- |
| `setup.sh` | RoboDawn 하네스를 고정 커밋으로 받고 `uv sync`를 한다 | 인터넷 | `./scripts/setup.sh` |
| `audit_robodawn.py` | 사이트에서 옮긴 프롬프트, 시드, 시연을 하네스와 대조하고 실행 목록을 만든다. 커밋, 모델 등 공용 상수도 여기 있다 | `third_party/robodawn` | `audit_robodawn.py` |
| `run_robodawn_baseline.py` | 하네스를 바꾸지 않고 Vertex의 Gemini로 평가 에피소드 0~9를 돈다. Vertex 호출 코드를 다른 스크립트가 가져다 쓴다 | VM, Gemini(`--dry-run`은 `third_party/robodawn`만) | `--task T --episodes 1 --tier standard` |
| `run_robodawn_relay.py` | 중계, 객체 모니터(`--monitor`), 앞코 확인(`--gate`), 프롬프트 캐시(`--prompt-cache`) 변형을 돈다. 개발 에피소드 24~49도 이것으로 돈다 | VM, Gemini. 모니터와 앞코 확인은 Clef도 | `--task T --variant baseline --monitor both --dry-run` |
| `robodawn_relay.py` | 위 실행기가 쓰는 에이전트 반복문. 직접 실행하지 않는다 | 하네스 | 없음 |
| `package_robodawn.py` | VM에 올릴 zip을 만든다. 넣을 파일 이름이 코드에 적혀 있으므로 파일을 옮기면 함께 고친다 | 없음 | `package_robodawn.py` |
| `replay_capture.py` | `manifest`는 기록된 에피소드와 명령을 모으고, `replay`는 VM에서 다시 실행해 깊이, 분할, 참값을 저장한다 | trace / VM | `manifest`, `replay --keys K` |
| `oauth_experiments.py` | OAuth로 다른 모델을 부를 때의 인자. `run_robodawn_relay.py`가 항상 불러오므로 지우면 안 된다 | 없음 | 없음 |
| `oauth_model.py` | OAuth 요청 하나를 시험한다. 기본은 보내지 않는다. 이 경로로 돌린 실험 결과는 이 컴퓨터에 없다 | OAuth 토큰(`--execute`) | `--backend B --model M` |

## 2. 실행 결과 분석

| 파일 | 하는 일 | 실험과 보고서 | 필요한 것 | 주 명령 |
| --- | --- | --- | --- | --- |
| `compare_robodawn.py` | 우리 성공 수, 턴, 토큰, 비용을 사이트와 비교한다 | [10과제](../reports/RoboDawn_부분재현_결과.md), [8과제](../reports/8과제_기준_실행.md) | 없음 | `--tier flex --runs outputs/robodawn_colab/robotwin/robodawn outputs/robodawn_colab/robotwin2/robodawn` |
| `compare_relay.py` | 같은 에피소드를 끝낸 변형끼리 짝지어 비교한다 | [객체 모니터](../reports/Clef_객체_모니터_결과.md), 중계, `rt9a`와 `rt9b` | 없음(`--empty-grasp-limit`은 trace) | `--dev --tier standard` |
| `latency_table.py` | Gemini 턴과 Clef 호출의 지연 표 | 논문의 지연 수치 | 없음 | `latency_table.py` |
| `analyze_robodawn_traces.py` | 턴 구성, 단계, 판단이 유지되는 길이, 위치 추정 오차 | [하네스 분석](../reports/RoboDawn_하네스_분석.md) | trace(`robotwin`, `robotwin2`) | `analyze_robodawn_traces.py` |
| `failure_ceiling.py` | 에피소드 요약을 만들고, LLM 에이전트가 코딩한 실패 원인을 집계한다. 코딩 단계는 여기 없고 프롬프트가 `outputs/analysis/failure_ceiling/coding_prompt.js`에 있다 | [실패 상한](../reports/실패_상한_재코딩.md) | `digests`는 trace와 재생, `report`는 없음 | `report` |
| `shadow_relay_audit.py` | Gemini가 남긴 다음 턴 묶음을 코드가 대신 실행해도 되는지 센다 | [그림자 시험](../reports/그림자_시험_결과.md) | trace, 재생. `query`는 Gemini | `windows`, `query`, `gate`, `report` |

## 3. Clef 오프라인 시험

| 파일 | 하는 일 | 보고서 | 필요한 것 | 주 명령 |
| --- | --- | --- | --- | --- |
| `claw_retest_offline.py` | 정렬: 목표를 그리지 않은 크롭에서 2 cm 걸음의 방향을 고른다 | [인형뽑기 재시험](../reports/인형뽑기_재시험_결과.md) | `items`, `depth`는 trace와 재생. `clef`는 재생+Clef, `gemini`는 재생+Gemini. `choose`, `report`는 없음 | `items`, `clef --split dev`, `choose`, `report` |
| `claw_center_offline.py` | 위와 같되 목표가 물체 중심이고 문항이 넓다 | 위와 같음 | 위와 같음(Gemini 없음) | `items`, `clef`, `report` |
| `claw_marked_offline.py` | 정렬: 참값 파지 지점을 원으로 그린 크롭 | [표시된 목표 정렬](../reports/표시된_목표_정렬_결과.md) | `render`는 재생, `clef`와 `gemini`는 재생+키, `report`는 없음 | `render`, `clef`, `gemini`, `report` |
| `clef_semantic_offline.py` | 앞코, QR 면, 재식별 문항을 만들고 묻는다 | 앞코와 재식별은 아래 세 실험이 이어받음. QR은 따로 쓴 보고서가 없음 | `build`는 trace와 재생, `ask`는 크롭+Clef, `report`는 없음 | `build`, `ask`, `report` |
| `clef_one_vs_many.py` | 같은 내용을 여러 장과 한 장으로 보여 비교한다(재식별, 넘어짐) | [한 장 대 여러 장](../reports/Clef_한장_대_여러장.md) | `--build`는 재생, 묻기는 크롭+Clef, `--report`는 없음 | `reid --report`, `topple --report` |
| `clef_vantage_offline.py` | 앞코를 어느 순간, 어느 카메라에서 물을지 문항을 만든다. 묻고 채점하는 코드는 `outputs/analysis/clef_vantage/recovered/`에 있다 | [앞코 판정 시점](../reports/앞코_판정_시점_재시험.md) | 재생, `rt9a`, `rt9b`, `rt8b`의 trace와 이미지 | `build` |
| `toe_armclear_offline.py` | 팔이 신발을 가리지 않은 장면에서 앞코를 묻고, 놓을 때의 방향으로 이어 붙인다 | [팔이 비킨 앞코](../reports/팔이_비킨_앞코_결과.md) | `items`는 재생, `clef`와 `gemini`는 크롭+키, `report`는 없음 | `items`, `clef`, `gemini`, `report` |
| `reid_tracker_rescore.py` | 저장된 재식별 답을 실행 중 추적기의 위치로 다시 채점한다. 새 모델 호출은 없다 | [재식별 재채점](../reports/재식별_추적기_재채점.md) | 재생(저장된 `scenes.pkl`이 있어도 문항과 추적에 쓰임) | `reid_tracker_rescore.py` |

`toe_armclear_offline.py`와 `reid_tracker_rescore.py`는 `outputs/analysis/next_exp_2026-10-12/next_exp/`의 `scene.py`, `units.json`, `toe_code_rows.json`을 읽는다. 이 폴더를 지우거나 옮기면 두 실험이 돌지 않는다.

## 4. 깊이 장면 파서와 객체 모니터

`report`는 보고서의 값을 그대로 낸다. J1과 모니터는 git에 있는 파일만으로 돌고, J2와 `clef_iface`는 이 컴퓨터에만 있는 `images/`도 필요하다(그림의 해시로 답을 찾는다). `build`나 `run`은 10과제 재생에 `rt8d`의 8과제까지 섞어 계산하므로 보고서와 다른 값이 나오고 저장된 결과를 덮어쓴다.

| 파일 | 하는 일 | 필요한 것 | 주 명령 |
| --- | --- | --- | --- |
| `rtscene_j1.py` | J1: 물체가 넘어졌는지를 깊이 모양만으로 판정한다(깊이 규칙 0.99) | `report`는 없음 | `report` |
| `rtscene_j2.py` | J2: 지시문이 가리키는 물체 고르기. `--models clef`는 OpenRouter를 거쳐 이미지가 전달되지 않는다. `clefw`(Workers AI)만 쓴다. 결과를 적은 보고서가 없다 | `report`는 `j2/images/`(이 컴퓨터에만), `build`는 10과제 재생, `ask`는 Clef, Gemini | `report`, `ask --models clefw` |
| `rtscene_j3.py` | J3: 지금 닫으면 무엇이 잡히는지를 깊이 기하로 판정한다. `report`가 따로 없고 돌리면 계산과 저장을 함께 한다 | 재생 | `--out <새 파일>` |
| `rtscene_clef_iface.py` | 재식별, 넘어짐, 집기 직전 판단에서 Clef에 줄 화면과 문구를 비교한다. 논문의 넘어짐 AUC 0.97이 여기서 나왔다 | `report`는 `clef_iface/images/`(이 컴퓨터에만) | `report` |
| `rtscene_monitor_replay.py` | 객체 모니터를 재생된 에피소드 위에서 돌린다 | `report`는 없음 | `report`, `report --no-clef` |

보고서는 모두 [Clef_객체_모니터_결과.md](../reports/Clef_객체_모니터_결과.md)다.

## 5. `src/branchlab/`

| 모듈 | 하는 일 | 쓰는 곳 |
| --- | --- | --- |
| `__init__.py` | 저장소 경로 상수 | 전체 |
| `clef.py` | Clef 호출기. 기본은 Workers AI이고, 첫 이미지 호출 전에 빨강과 파랑 그림으로 이미지가 전달되는지 확인한다. 답, 시각, 모델, 질문과 이미지의 해시를 캐시에 남긴다 | 3절과 4절, VM의 모니터 |
| `vlm.py` | 생성형 VLM에 Clef와 같은 질문을 던지는 호출기(OpenRouter 또는 Vertex) | `rtscene_j2.py`, 태그에 남은 옛 스크립트 |
| `oauth.py` | OpenAI와 Anthropic OAuth 직접 호출 | `run_robodawn_relay.py`, `oauth_model.py`, `vlm.py` |
| `rtscene/` | 깊이로 탁자 위 물체를 찾는 장면 파서. `labels.py`만 시뮬레이터 참값을 읽고, [test_rtscene.py](../tests/test_rtscene.py)가 이를 검사한다 | 3절, 4절, VM의 모니터 |

`rtscene/` 안의 모듈:

| 파일 | 하는 일 |
| --- | --- |
| `geometry.py` | 카메라 기하: 깊이 → 세계 좌표 → 픽셀 |
| `heightmap.py` | 로봇을 지운 탁자 높이 지도 |
| `blobs.py` | 높이 지도에서 솟은 덩어리(물체 후보)와 크기, 모양 변화 점수 |
| `colour.py` | 색 이름, 납작한 물체(매트) 찾기 |
| `robot_model.py`, `robot_boxes.json` | 링크 자세로 깊이 영상에서 로봇을 지우는 상자 |
| `capture.py` / `live.py` | 재생 캡처 / 실행 중인 환경에서 같은 형식의 관측을 읽는다 |
| `phrases.py` | 측정값을 모델에 줄 문장으로 바꾼다 |
| `render.py` | 모델에 줄 크롭과 번호 타일 |
| `monitor.py` | 객체 모니터: Gemini가 적은 좌표에 물체를 묶고, 추적하고, 넘어짐을 판정한다 |
| `release_gate.py` | 신발을 놓기 직전 앞코 확인과 공용 크롭 함수 |
| `labels.py` | 채점 전용 참값(분할, 물체 자세) |

## 6. 다른 폴더의 코드

| 위치 | 내용 |
| --- | --- |
| [colab/robotwin/](../colab/robotwin/README.md) | VM 설치, 실행, 재생, 결과 받기 |
| `tests/` | `uv run python -m unittest discover -s tests`. 모델 호출은 없고 `third_party/robodawn`이 필요하다 |
| `paper/2026_추계학술대회/` | `make_docx.py`, `make_kdss_docx.py`, `figures/make_figures.py`. 돌리면 docx와 그림을 다시 쓴다 |
| `outputs/analysis/*/verify/` | 따로 짠 검산 코드(정렬, 앞코, 재식별) |
| 태그 `archive/정리전-2026-12-22` | LIBERO 파일럿, 이미지가 전달되지 않은 옛 Clef 시험(`clef_offline.py`, `clef_servo_*.py`, `judgment_forms_offline.py`) |
