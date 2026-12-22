# Colab에서 RoboTwin 2.0 돌리기

WSL2에는 NVIDIA Vulkan 드라이버가 없어 RoboTwin이 고정한 SAPIEN 3.0.0b1이 렌더링하지 못한다. Colab GPU VM에서는 그대로 돈다. 2026-10-06에 L4 세션에서 확인했다.

## 순서

이 컴퓨터의 프로젝트 루트에서 실행한다.

```bash
bash colab/robotwin/launch.sh
```

L4 세션을 만들고 스크립트와 HF 토큰을 올린 뒤 `bootstrap.sh`를 VM에서 백그라운드로 시작한다. 같은 이름의 세션이 이미 있으면 그 세션을 쓴다. RoboDawn과 비교하는 공식 평가처럼 무작위화 장면이 필요하면 `--textures`를 붙인다. `--session`과 `--gpu`로 세션 이름과 GPU를 바꿀 수 있다.

`/content/bootstrap.log` 끝에 `BOOTSTRAP_DONE`이 나오면 끝난 것이다. 실패하면 `BOOTSTRAP_FAILED`와 실패한 단계가 찍힌다. 각 부분이 걸린 시간은 `TIME` 줄로 남는다. 끝나면 반드시 `bash colab/robotwin/subset.sh stop`(VM의 키 삭제, keep-alive 중지, VM 종료). 키를 올리기 전이면 `colab stop -s robotwin`도 된다.

| 스크립트 | 하는 일 |
| --- | --- |
| `launch.sh` | 이 컴퓨터에서 실행한다. 세션 생성, 스크립트와 토큰 업로드, 설치 시작. |
| `bootstrap.sh` | VM의 진입점. 에셋 내려받기를 백그라운드로 먼저 시작하고, 그동안 환경 설치와 RoboTwin 설치를 차례로 한다. |
| `download_assets.sh` | 에셋 압축 파일을 병렬 전송으로 받아 `/content/assets_stage`에 동시에 푼다. RoboTwin 환경과 따로, 최신 huggingface_hub를 일회용 uv 환경에서 쓴다. |
| `setup_env.sh` | micromamba로 Python 3.10, CUDA 12.1 컴파일러, ffmpeg 환경(`/content/mamba/envs/rt`)을 만들고 torch 2.4.1(cu121)과 SAPIEN 3.0.0b1을 설치한다. |
| `install_rt.sh` | RoboTwin 복제, 의존성, XPolicyLab, sapien·mplib 패치, cuRobo v0.7.8 빌드. 마지막에 에셋을 기다렸다가 `RoboTwin/assets`로 옮긴다. |
| `run_expert.sh` | 전문가 스크립트로 과제를 몇 에피소드 돌려 시간을 잰다. 배경 질감이 없으면 무작위화 장면은 건너뛴다. |
| `prepare_robodawn.sh` | 고정 커밋의 RoboDawn 하네스와 시연을 받고, 수집한 기록과 오프라인으로 비교한다. |

- Colab의 gcc 13은 CUDA 12.1과 맞지 않아 conda-forge의 gcc 12로 cuRobo를 빌드한다.
- cuRobo는 VM GPU의 compute capability(L4 8.9, A100 8.0)로 빌드한다. `install_rt.sh`가 `nvidia-smi`로 읽어 `STEP_ARCH`로 남긴다.
- pytorch3d는 점군 샘플링에만 쓰여 설치하지 않는다.

### 배경 질감

배경 질감 11GB는 기본으로 받지 않는다. RoboTwin은 무작위화 설정에서만 이 질감을 읽고, 깨끗한 장면은 질감 없이 돈다. 개발과 디버깅은 깨끗한 장면으로 하고, RoboDawn과 숫자를 비교하는 평가만 `--textures`로 받는다. RoboDawn의 RoboTwin 성공률은 무작위화 장면에서 잰 값이고, 그 설정은 에피소드의 98%에 무작위 배경을 쓴다. 질감 없이 무작위화 설정을 돌리면 RoboTwin이 멈춘다.

### HF 토큰

`launch.sh`는 프로젝트 `.env`의 `HUGGINGFACE_API_KEY`만 꺼내 VM의 `/content/.hf_token`에 파일로 올린다. 실행하는 코드에는 토큰을 넣지 않는다. Colab CLI가 실행한 코드를 세션 기록에 남기기 때문이다. `launch.sh`는 `.env`의 다른 키를 보내지 않는다. 다만 `subset.sh setup`은 서비스 계정 키와 함께 `.env`의 `OPENROUTER_API_KEY`, `CLOUDFLARE_ACCOUNT_ID`, `CLOUDFLARE_AUTH_TOKEN`도 있으면 VM에 올린다. `subset.sh stop`이 지운다. 토큰이 없으면 익명으로 받는다. 토큰은 요청 횟수 제한을 넉넉하게 할 뿐 대역폭은 그대로다. 내려받기에는 읽기 전용 토큰이면 충분하다.

## 확인 결과 (L4)

| 과제 | 장면 | 에피소드 | 시간 |
| --- | --- | --- | --- |
| beat_block_hammer | 깨끗함 | 3/3 | 113초 |
| place_empty_cup | 깨끗함 | 3/3 | 122초 |
| place_empty_cup | 무작위화 | 2/2 | 115초 |

시간은 시드 탐색과 데이터 수집을 합친 값이다. 렌더링은 GPU로 하며 단순한 장면에서 프레임당 약 1ms였다. L4 세션은 시간당 약 1.54 컴퓨트 단위를 쓴다.

첫 설치는 모든 단계를 차례로 돌려 약 40분 걸렸다. 에셋 내려받기와 cuRobo 빌드가 대부분이었다. 병렬화한 지금 스크립트로는 아직 재지 않았다.

## RoboDawn 기준선 재현 준비

`install_rt.sh`는 RoboTwin을 `96c1feab536306b50c26af200044fcdf126e8904`로 고정한다.
XPolicyLab도 해당 커밋의 gitlink를 유지한다. 기존 설치를 최신 커밋에서 그대로 재사용하면 같은 평가 조건이 아니다.

2026-10-07에 수집한 과제 50개·에피소드 500개는 `robodawn_site/`에 있다.
`scripts/audit_robodawn.py`는 공개 RoboDawn 커밋 `9247f366cd31f278e10f2fbe5fe8469b5f1b5b94`에서
500개 seed와 시연 entry, 실제 시연 이미지 파일을 점검하고 실행 manifest를 만든다.
저장한 사용자 프롬프트 10개와 시스템 프롬프트 2개는 공개 하네스의 생성 결과와 문자 단위로 일치한다.
중간 턴의 기억과 카메라 설명은 수집한 텍스트를 입력으로 재사용했다. 전체 에피소드 기록이나 렌더링을 재생한 검증은 아니다.

Colab CLI가 없는 컴퓨터에서는 다음 묶음을 만든 뒤, `reproduce_robodawn.ipynb`를 Colab에서 연다.
L4 GPU 런타임에서 첫 셀에 zip을 업로드하고 위에서부터 실행한다.

```bash
python scripts/package_robodawn.py
```

묶음은 `outputs/robodawn_reproduction.zip`에 생긴다. 설치 스크립트·실행기·수집 기록이 들어가며
서비스 계정 키, `.env`, GPU 에셋은 포함하지 않는다. 노트북은 공개 코드와 에셋을 GPU VM에서 받고,
키는 실행 셀에서 따로 업로드한다.

설치가 끝난 GPU VM에서 직접 실행할 때:

```bash
cd /content/branchlab
bash colab/robotwin/prepare_robodawn.sh
# Vertex AI 서비스 계정 키는 GOOGLE_APPLICATION_CREDENTIALS로 지정하거나 --credentials로 전달한다.
/content/mamba/envs/rt/bin/python scripts/run_robodawn_baseline.py --task adjust_bottle --dry-run
/content/mamba/envs/rt/bin/python scripts/run_robodawn_baseline.py --task adjust_bottle --episodes 1
/content/mamba/envs/rt/bin/python scripts/run_robodawn_baseline.py --task place_empty_cup --episodes 1
# 턴 지연 비교용: 대기열이 없는 standard로 따로 잰다
/content/mamba/envs/rt/bin/python scripts/run_robodawn_baseline.py --task adjust_bottle --episodes 1 --tier standard
```

처음에는 두 과제에서 에피소드 0 하나씩 돌린다. 조건 점검이 통과하면 `--episodes 10`으로 이어서 실행한다.
`--start-episode`로 시작 인덱스를 바꿀 수 있으며 범위는 수집한 0~9 안으로 제한된다.
과제마다 완료된 에피소드는 같은 결과 폴더에서 건너뛴다.

실행기는 공개 하네스의 시뮬레이터·프롬프트·시연 선택·종료 조건과 요청 본문을 그대로 사용한다.
OpenRouter를 거치지 않고 서비스 계정 키로 Vertex AI의 기본 API(`generateContent`, `global`)를 직접 부른다.
Flex PayGo는 OpenAI 호환 엔드포인트에서 지원되지 않기 때문이다(`Flex API is not supported with chatCompletions API`).
하네스가 만든 OpenAI 형식 요청을 기본 형식으로 옮기고 응답을 되돌리며, 텍스트와 이미지는 바꾸지 않는다.
액세스 토큰은 한 시간마다 만료되므로 요청마다 필요하면 새로 받는다.

`--tier`는 두 가지다.

| tier | 용도 | 요금 | 제한 시간 |
| --- | --- | --- | --- |
| `flex` (기본) | 성공률 재현 | standard의 절반 | 900초 |
| `standard` | 턴 지연 측정 | 정가 | 300초(공개 하네스 기본값) |

flex 요청은 우선순위가 낮은 대기열을 거쳐 지연이 길고 들쭉날쭉하다. flex 결과의 시간은 지연 비교에 쓰지 않는다.
하네스의 정지 감시(watchdog)는 요청 하나를 한 단계로 보므로, flex에서는 감시 시간을 요청 제한보다 긴 1200초로 둔다.
Batch 예측도 반값이지만 결과가 최대 24시간 뒤에 오는 비동기 방식이라, 턴마다 응답을 기다리는 폐루프 실행에 쓸 수 없다.
공개 하네스처럼 Gemini에는 추론 필드를 보내지 않으며, 모델 기본 추론을 쓴다.
`src/branchlab/vlm.py`는 Clef 오프라인 비교용이므로 이 기준선 실행에는 쓰지 않는다.

| 조건 | 값 |
| --- | --- |
| 장면 / seed base | `demo_randomized` / `0` |
| 지시문 | `unseen`, 공개 하네스의 seed별 생성 방식 |
| 턴 / 명령 / 응답 토큰 한도 | `45` / `4` / `8000` |
| 시연 | 명령 primer 6장 + 초기 물체 좌우에 따라 고른 과제 시연 1개 |
| 현재 관측 | `agent_camera`, `top_camera`, `left_camera`, `right_camera` |
| 모델 / 엔드포인트 | `google/gemini-3.8-flash` / Vertex AI `generateContent`, `global`, 서비스 계정 키 |
| 요금 tier | `flex`(성공률) / `standard`(지연 측정) |
| 추론 | 필드 없음(모델 기본값). 실제 사용량은 실행 후 점검 |
| temperature | 보내지 않음. Gemini 3.8 Flash는 temperature를 무시하므로 공개 하네스의 `0`을 뺐다 |

실제 시연을 읽어 센 요청 이미지 수는 수집한 500개 에피소드에서 14~48장이다.
시연 entry 매핑과 시연 원본 seed는 `robodawn_site/reproduction_manifest.json`에 남겼다.
entry 선택이 사이트와 같은지는 GPU 실행 후 첫 턴의 `trace.json`에서 확인한다.

결과는 `outputs/robodawn/gemini_flash_<tier>/<task>/shard_0/`에 저장된다.
공개 하네스의 `results.json`, `trace.json`, `llm_calls.jsonl`, 이미지·영상 외에 다음 기록을 남긴다.

- `reproduction_config.json`: 고정 커밋, seed와 예상 시연, 요청 조건
- `transport.jsonl`: 시도별 지연, tier, 보낸 추론 필드(비어 있어야 함), 반환 모델, 트래픽 종류, 종료 이유, 토큰·캐시 usage
- `condition_check.json`: seed·시연 일치, 반환 모델, 트래픽 종류(flex는 `ON_DEMAND_FLEX`, standard는 `ON_DEMAND`), 양수 reasoning 토큰 확인. 조건이 어긋나면 실행기가 실패로 끝난다.

양수 reasoning 토큰은 추론이 동작했다는 근거이며 원 실험의 추론 강도가 같다는 증거는 아니다.
원 게이트웨이의 강도와 실제 토큰 사용량은 공개 사이트에 없었다. 모델 기본 추론을 쓴 요청임을 기록하고 결과를 해석한다.

2026-10-07 로컬 점검: 추론 필드 없이 두 tier 모두 reasoning 토큰이 나왔고, 트래픽 종류가 tier대로 찍혔다.
adjust_bottle 첫 턴과 같은 요청(프라이머·시연·현재 관측 이미지 16장, 입력 21,396토큰)은
standard 53초(reasoning 6,446), flex 47초(reasoning 3,759)였고 둘 다 명령 JSON을 냈다.
reasoning이 응답 예산 8000토큰의 대부분을 쓰는 턴이 있으므로 `finish_reason`이 `max_tokens`인 턴을 점검한다.
매 턴 앞부분(시스템·프라이머·시연)이 같아 Vertex 자동 캐싱이 걸리며, `transport.jsonl`의 `cached_tokens`로 확인한다.
스모크 실행이나 조건 점검만으로 성공률 재현을 완료했다고 표시하지 않는다.

### CLI로 부분 재현 돌리기

이 컴퓨터에서 Colab CLI로 VM을 다룬다. CLI는 uv 도구 `google-colab-cli`(확인한 판 0.7.4, 명령 이름 `colab`)이고, 구글 계정으로 로그인돼 있어야 한다. `launch.sh --textures`로 설치가 끝난 세션에서 순서대로 실행한다.

> **새 실행은 꼭 새 세션 이름으로 한다.** 이름의 기본값 `robotwin`은 10과제 기준 실행(57/100)의 결과 폴더이기도 하다. 이름을 주지 않고 `fetch`하면 그 위에 풀리고, git에 없는 `trace.json`과 영상은 되돌릴 수 없다. `launch.sh --textures --session <새 이름>`으로 설치하고, 아래 명령마다 `subset.sh --session <새 이름> ...`을 붙인다. 다른 명령의 주의점은 [데이터_목록.md 5절](../../docs/데이터_목록.md#5-덮어쓰기-주의)에 있다.

```bash
bash colab/robotwin/subset.sh setup --key <서비스 계정 키>   # 묶음·키 업로드, RoboDawn 준비 (ROBODAWN_READY까지 대기)
bash colab/robotwin/subset.sh smoke                        # flex로 두 과제 에피소드 0
bash colab/robotwin/subset.sh smoke --tier standard        # 같은 에피소드, 턴 지연 기준
bash colab/robotwin/subset.sh run                          # 10개 과제 × 10 에피소드 (A100 80GB면 run --jobs 9)
bash colab/robotwin/subset.sh status                       # 로그, 진행, 지금까지의 비교
bash colab/robotwin/subset.sh fetch                        # 결과를 outputs/robodawn_colab/<세션>으로 (--full: 이미지·영상 포함)
bash colab/robotwin/subset.sh stop                         # VM의 키 삭제, keep-alive 중지, VM 종료
```

명령은 모두 VM에서 백그라운드로 돌고, 로그는 `/content/{prepare,smoke_<tier>,subset}.log`에 남는다.
Colab CLI는 커널이 활동하는 동안만 VM을 유지해, 작업을 백그라운드로 띄우고 손을 놓으면 약 15분 뒤 VM이 회수된다(2026-10-08).
그래서 `launch.sh`와 `subset.sh`의 각 명령이 이 컴퓨터에서 `keepalive.sh`를 띄워 4분마다 짧은 exec를 보낸다. 기록은 `outputs/colab_keepalive/<세션>.log`에 남고, `subset.sh stop`이 끄며, 세션이 사라지면 저절로 끝난다.
이 컴퓨터가 잠들면 keep-alive도 멈추므로 밤새 돌릴 때는 잠자기를 막아 둔다.
`colab exec`가 가끔 끝나지 않으므로 스크립트의 CLI 호출은 시간 제한을 두고 세 번까지 다시 시도한다. VM에 보내는 코드는 두 번 실행돼도 안전하게 짰다.
`run`은 VM의 `run_subset.sh`를 시작한다. 같은 tier의 두 과제 시험 에피소드가 조건 점검을 통과해야 시작하며, 끊겨도 다시 실행하면 완료된 에피소드는 건너뛴다.
과제마다 에피소드를 `--shard-size`(기본 5)개씩 나눠 샤드 하나를 프로세스 하나로 돌리고, 동시에 `--jobs`개까지 돌린다. 프로세스는 GPU 메모리를 약 8GB씩 쓰므로 L4는 3, A100 80GB는 약 9다.
프로세스의 GPU 메모리는 에피소드마다 늘어(4.6→8.4GB), L4에서 셋을 동시에 돌리면 대개 세 번째 에피소드 시작에서 `cannot create buffer`로 죽는다.
그래서 샤드 프로세스가 죽으면 한 에피소드라도 더 끝낸 동안은 같은 샤드를 새 프로세스로 다시 띄운다(`status.tsv`에 `restart` 줄). 끝난 에피소드는 건너뛰므로 이어서 도는 것과 같다. 진척 없이 죽으면(조건 오류 등) 다시 띄우지 않고 `failed`로 남긴다.
나누지 않으면 가장 느린 과제(handover_block, lift_pot: 에피소드당 36~39턴)가 10개를 연달아 돌려 전체가 그만큼 늘어진다. 사이트 턴 수가 많은 샤드부터 시작한다.
결과는 `gemini_flash_<tier>/<task>/shard_<시작 에피소드>/`에 쌓이고, 비교는 샤드를 합쳐서 낸다.

L4 두 대로 나눠 돌릴 때는 두 번째 세션을 `launch.sh --textures --session robotwin2`로 따로 설치하고 다음처럼 한다.

```bash
bash colab/robotwin/subset.sh setup --key <키> && bash colab/robotwin/subset.sh smoke   # robotwin에서만
bash colab/robotwin/subset.sh --session robotwin2 setup --key <키>
bash colab/robotwin/subset.sh fetch                                                   # smoke 결과를 이 컴퓨터로
bash colab/robotwin/subset.sh run --part 1/2
bash colab/robotwin/subset.sh --session robotwin2 run --part 2/2
```

`--part K/N`은 과제를 통째로 나누며 사이트 턴 수로 균형을 맞추고, 시험 에피소드를 돌린 두 과제는 1번 몫에 둔다(같은 에피소드를 두 VM이 돌리지 않는다).
두 번째 VM은 자기 시험 결과가 없으므로, 다른 세션에서 받아 둔 시험 점검이 통과했을 때만 `--force`로 시작한다. 각 샤드는 끝날 때 자기 조건 점검을 다시 한다.
진행 기록은 세션별로 `subset_<tier>_<세션>/`에 남고, `fetch`는 세션마다 `outputs/robodawn_colab/<세션>/`에 풀어 모든 세션을 합쳐 비교한다.
기본 과제는 사이트 성공 수가 0~10으로 퍼지고 시연 entry 1·2가 섞이도록 고른 10개다(사이트 합계 56/100).

| 사이트 성공 | 과제 |
| --- | --- |
| 10 / 9 / 8 | click_bell, place_a2b_right, move_can_pot |
| 7 / 7 / 6 | adjust_bottle, place_empty_cup, place_object_stand |
| 4 / 3 / 2 / 0 | place_fan, open_laptop, handover_block, lift_pot |

`scripts/compare_robodawn.py`가 끝에 비교표를 낸다(`status`와 `fetch`도 출력한다).
과제별 성공 수, 에피소드 일치율, 턴 수, 종료 이유, 전체 성공률 차이와 95% 구간, 토큰(캐시 비율 포함), 응답 예산에 잘린 응답 수, 호출 시간, 대략의 비용이다.
100개 에피소드에서 구간은 약 ±14%p다. 과제당 10개로는 과제별 판정을 하지 않는다.

### 밤새 무인으로 돌릴 때

2026-10-08 부분 재현을 무인으로 돌리며 쓴 규칙이다. 당시 지시서 전문은 태그 `archive/정리전-2026-12-22`의 `colab/robotwin/핸드오프_부분재현.md`에 있다.

지킬 것:

1. **실험 조건을 바꾸지 않는다.** `third_party/robodawn`, `robodawn_site/`, 실행기의 요청 조건(모델, 추론 기본값, 토큰·턴 한도, 카메라, tier)은 그대로 둔다. 설치 스크립트의 환경 문제를 고치는 것은 되지만 무엇을 고쳤는지 보고에 적는다.
2. **키를 보호한다.** 키와 `.env`의 값을 출력, 로그, 커밋, 실행 코드에 넣지 않는다. `colab exec`로 보내는 코드는 세션 기록에 남는다.
3. **VM을 반드시 끈다.** 정상 종료든 중단이든 세션마다 `subset.sh stop`을 실행하고 `colab sessions`가 비었는지 확인한다.
4. **예산 한도를 미리 정한다.** 한도를 넘으면 `fetch`한 뒤 `stop`한다. (10-08에는 80 컴퓨트 단위 또는 $50이었다.)
5. 시험 실행(`smoke`)의 조건 점검이 모두 `ok`가 아니면 본 실행으로 가지 않는다.

30~45분마다 `status`를 보고, 2~3시간마다 `fetch`한다. VM이 사라져도 마지막 `fetch`까지는 남는다. 이미지와 영상은 끝나고 `fetch --full`로 받는다.

| 상황 | 할 일 |
| --- | --- |
| `status.tsv`에 `failed` 샤드 | 샤드 로그 끝을 본다(VM: `/content/branchlab/outputs/robodawn/subset_<tier>_<세션>/`, 받은 뒤: `outputs/robodawn_colab/<세션>/robodawn/subset_<tier>_<세션>/`). 일시적 오류(네트워크, 429, watchdog)면 `subset.log`에 `SUBSET_DONE`이 나온 뒤 같은 `run`을 다시 실행한다. 같은 샤드가 두 번 실패하면 기록만 한다. |
| 조건 점검이 seed·시연·모델·트래픽 종류에서 어긋남 | 실행 조건이 깨진 것이다. 다른 샤드는 그대로 두고 보고 맨 위에 적는다. |
| 429/5xx 재시도가 계속됨 | 하네스가 최대 15분까지 재시도한다. 한 시간 넘게 진척이 없으면 VM 하나를 `fetch` 후 끈다. |
| VM이 사라짐 | 받아 둔 `outputs/robodawn_colab/<세션>/`을 먼저 다른 이름으로 복사한다(다음 `fetch`가 같은 경로에 덮어쓴다). 남은 시간이 충분하면 `launch.sh --textures` → `setup` → 같은 `run --part` 순서로 다시 한다. `smoke`를 돌린 세션이 사라졌으면 `run` 전에 `smoke`도 다시 통과해야 한다. 겹친 에피소드는 비교에서 한 번만 센다. |

공개 코드와 API 설정 근거:
[RoboDawn](https://github.com/Hugo-AGI/RoboDawn/tree/9247f366cd31f278e10f2fbe5fe8469b5f1b5b94),
[Vertex AI Flex PayGo](https://docs.cloud.google.com/vertex-ai/generative-ai/docs/flex-paygo).
