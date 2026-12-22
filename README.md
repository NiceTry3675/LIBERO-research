# 결정 모델은 로봇 제어의 빠른 계층이 될 수 있는가

RoboTwin 2.0 기반 시뮬레이션 적용 한계 분석

- **논문:** [PDF 보기](https://drive.google.com/file/d/17rAaHIS8fLFlL1_F_QG7kDGMuf7IQVud/view?usp=sharing) (임준현, 성낙준)
- **수상:** 2026 한국데이터사이언스학회 추계 종합학술대회 우수논문상
- **한 줄 요약:** 로봇의 다음 동작을 정하는 크고 느린 AI의 판단 일부를 작고 빠른 결정 모델에 맡겨 보았다. 응답은 빠르고 호출 비용도 훨씬 낮았지만([비교 기준](docs/논문_수치_근거.md)), 기존 제어나 규칙 기반 방법보다 뚜렷이 낫지는 않았다. 논문에서 그 이유를 분석했다.

## 어디서 시작하나

| 하려는 일 | 문서 |
| --- | --- |
| 지금 무엇을 하는지 알기 | [docs/연구_방향.md](docs/연구_방향.md) |
| 어떤 실험을 했고 결과가 무엇인지 찾기 | [docs/실험_목록.md](docs/실험_목록.md) |
| 논문에 쓴 숫자의 출처 찾기 | [docs/논문_수치_근거.md](docs/논문_수치_근거.md) |
| 원자료가 어디 있는지, 다시 만들 수 있는지 | [docs/데이터_목록.md](docs/데이터_목록.md) |
| 새 실험 시작하기 | [docs/새_실험_절차.md](docs/새_실험_절차.md) |
| 논문지용 원고 쓰기 | [paper/논문지/개요.md](paper/논문지/개요.md) |
| 스크립트 찾기 | [scripts/README.md](scripts/README.md) |
| GPU VM에서 로봇 실행 돌리기 | [colab/robotwin/README.md](colab/robotwin/README.md) |

## 폴더

| 폴더 | 내용 |
| --- | --- |
| `docs/` | 여러 실험에 걸친 문서와 색인 |
| `reports/` | 실험별 보고서. 맨 위의 정정 문구를 먼저 읽는다 |
| `paper/2026_추계학술대회/` | 최종 논문(`논문_최종.pdf`, `논문_최종.docx`), 참고문헌 16편이 있는 긴 초안, 그림과 변환 스크립트 |
| `paper/논문지/` | 논문지용 8쪽 원고 준비 |
| `scripts/`, `src/branchlab/`, `tests/` | 실행기, 오프라인 실험, 분석, 공용 코드, 테스트 |
| `colab/robotwin/` | Colab GPU VM에 RoboTwin 2.0을 설치하고 돌리는 스크립트 |
| `robodawn_site/` | RoboDawn 공개 기록 수집본과 재현 조건 점검 |
| `outputs/` | 실행과 분석 결과. 작은 텍스트 파일만 git에 있고 영상, trace, 캡처는 실험한 컴퓨터에만 있다 |
| `third_party/robodawn` | RoboDawn 하네스와 시연(git 제외, 설치 스크립트가 받음) |

초기 자료(LIBERO 파일럿, 구상서 v5·v6, 무효가 된 스크립트, 논문 중간본)는 태그 `archive/정리전-2026-12-22`에 있다.

## 설치와 확인

[uv](https://docs.astral.sh/uv/)가 필요하다. RoboDawn을 고정 커밋으로 받고 `.venv`에 의존성을 설치한다.

```bash
./scripts/setup.sh
```

```bash
uv run python -m unittest discover -s tests
```

저장된 결과로 10과제 재현 성공률(57/100)을 다시 계산한다. 모델 호출은 없다. 8과제(33/80)는 두 등급이 섞여 있어 [8과제_기준_실행.md](reports/8과제_기준_실행.md)의 방법을 따른다.

```bash
uv run python scripts/compare_robodawn.py --runs outputs/robodawn_colab/robotwin/robodawn outputs/robodawn_colab/robotwin2/robodawn
```

모델을 부르려면 키가 필요하다. 키 파일은 git에서 제외되어 있다.

- **Gemini(Vertex AI):** 서비스 계정 키 경로를 `GOOGLE_APPLICATION_CREDENTIALS`로 지정한다. VM 스크립트는 `--key`로도 받는다. 저장소 맨 위의 `gemini*.json`을 스스로 찾는 것은 정렬, 앞코, 그림자 시험 스크립트뿐이다.
- **Clef(Cloudflare Workers AI):** 저장소 맨 위 `.env`에 `CLOUDFLARE_ACCOUNT_ID`, `CLOUDFLARE_AUTH_TOKEN`을 둔다.
