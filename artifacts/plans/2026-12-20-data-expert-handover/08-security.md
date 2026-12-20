# 08. 사외 반출 금지 장치

> 절대 조건: 사외로 정보가 나가지 않는다. LLM은 사내 vLLM만. 이 문서는 그 조건을 **문서가 아니라 코드와 테스트로** 지키는 방법이다.

## 1. 주소 검사 함수 (공용)
모든 바깥 연결(LLM, Langfuse 같은 기록 전송, 기타 HTTP)은 이 함수를 먼저 통과해야 한다.
- 허용: `localhost`, `127.0.0.0/8`, `::1`, 사설 IP(`10/8`, `172.16/12`, `192.168/16`), `.local`·`.internal` 등 사내 도메인, `.env`의 `INTERNAL_HOSTS`에 적은 호스트.
- 그 외: 연결하지 않고 오류. 기록 전송 같은 선택 기능이면 **기능을 끄고 경고**(에이전트는 멈추지 않음).
- 위치 예: `<runtime>/egress.py`. LLM 클라이언트, 기록 전송, 도구 실행기가 모두 이것을 쓴다.

## 2. 설정 고정
| 대상 | 설정 |
| --- | --- |
| LLM | 엔드포인트는 `.env`의 `VLLM_BASE_URL` 하나. 코드에 다른 주소 금지. 시작 시 주소 검사 |
| 기록 전송(선택) | `LANGFUSE_HOST` 등이 사외 주소면 전송 기능 꺼짐 |
| 파이썬 패키지 설치 | 사내 PyPI 미러만 (`UV_INDEX_URL` / `pip.conf`). 운영 실행 시 `UV_OFFLINE=1` |
| 라이브러리 텔레메트리 | 아래 3절 점검 후 끄는 환경 변수를 `.env.example`에 기록 |
| 개발 에이전트 | 사내 vLLM만 쓰도록 설정. 사외 모델 엔드포인트가 설정에 없는지 확인 |

## 3. 새 라이브러리 도입 점검표
1. 문서·소스에서 telemetry, analytics, usage stats, update check, phone home, sentry, posthog 등을 검색한다.
2. 있으면 끄는 방법(환경 변수, 설정)을 찾아 `.env.example`과 해당 레포 INDEX에 적는다.
3. 외부 반출 검사 테스트(4절)를 그 라이브러리를 쓰는 테스트와 함께 돌려 0건인지 확인한다.
4. 결과를 변경 기록 또는 PR 설명에 남긴다.
자주 보이는 예(사내에서 버전별로 재확인): Hugging Face 계열 `HF_HUB_OFFLINE=1`, `HF_HUB_DISABLE_TELEMETRY=1` / Gradio `GRADIO_ANALYTICS_ENABLED=False` / Streamlit `browser.gatherUsageStats=false` / LangChain 계열 `LANGCHAIN_TRACING_V2=false` / `DO_NOT_TRACK=1`(지원하는 도구에 한해).

## 4. 외부 반출 검사 테스트 (`ci/egress_test.py`)
- 테스트 실행 중 소켓 연결을 가로채서, 사내 주소가 아닌 곳으로의 연결 시도를 **전부 기록하고 실패**시킨다.
- 파이썬이면 `socket.socket.connect`를 감싸는 pytest 픽스처로 만들 수 있다(예: 전체 테스트에 자동 적용되는 `conftest.py`).
- 도구 입구는 별도 프로세스로 돌므로, 계약 테스트 실행 시에도 같은 검사가 걸리도록 도구 실행기에 `EGRESS_GUARD=1` 환경 변수를 넘기고 입구 쪽 공용 부트스트랩에서 같은 가로채기를 켠다.
- 완료 기준: 레포 테스트 + 계약 테스트 + 런타임 테스트 전체에서 사외 연결 시도 0건.

## 5. 데이터 취급
- 도구가 만드는 파일(수집 데이터, 리포트)은 사내 작업 폴더(`<WORK_DIR>`)에만 쓴다. 보관 기간을 정해 정리 작업을 둔다.
- 실행 기록(`traces/`)에는 입력·출력이 4000자까지 남는다. 개인정보가 담길 수 있는 필드는 기록 전에 가린다.
- 평가 고정 데이터(`evals/data-expert/fixtures/`)는 운영 데이터 원본이 아니라 가공·축소한 사본을 쓰고, 담당자 승인 후 넣는다.
