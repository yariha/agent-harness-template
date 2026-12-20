# packages/<레포> — <한 줄 소개>

> 출처: `<원래 레포 URL 또는 이름>` @ `<마지막 커밋 해시>` (YYYY-MM-DD 복사, 원래 레포 동결)
> 주인: @<레포 개발자>. 도구 계약서(`agent_tools/*/contract.json`)는 @<lead>와 공동.
> 60줄 이내로 유지한다. 길어지면 레포 안 문서로 나누고 여기서 링크한다.

## 하는 일
- <이 레포가 하는 일 2~3줄>

## 실행 환경
- 파이썬: `<버전>` (`.python-version`)
- 환경 만들기: `uv sync --project packages/<레포> --frozen`
- 테스트: `uv run --project packages/<레포> pytest -q`
- 개발 에이전트는 **반드시 위 명령으로** 실행한다. 루트(런타임) 파이썬으로 실행하지 않는다.
- 끄는 텔레메트리 환경 변수: `<있으면 적는다>`

## 구조
| 경로 | 내용 |
| --- | --- |
| `<src>/` | <본체 코드> |
| `tests/` | 레포 테스트 |
| `agent_tools/` | 에이전트용 도구 입구 (계약서 + entry.py + description.md + examples/) |

## 도구 입구
| 도구 | 하는 일 | 부르는 본체 함수 |
| --- | --- | --- |
| `<tool_name>` | <설명> | `<module.function>` |

## 바꾸면 안 되는 것 / 바꿀 때 절차
- `agent_tools/*/contract.json`의 입력·출력: 버전 규칙(04번 문서 3절) + 공동 승인 + 계약 테스트 + 전문가 평가.
- `agent_tools/*/entry.py`에는 업무 로직을 넣지 않는다.
- DB 접근은 읽기 전용 계정(`DB_USER_RO`)만.

## 원래 레포 문서
- <기존 README·CLAUDE.md 링크>
