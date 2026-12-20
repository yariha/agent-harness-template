# 핸드오버 패키지: 데이터 전문가 에이전트 통합

2026-12-20 작성. 사내 프로젝트(통합 모노레포)에 그대로 복사해서 사내 Claude Code(사내 vLLM) 세션에 넘기는 작업 지시 묶음이다.
사내 고유 이름(레포명, DB명, 모듈명)은 적지 않았다. `<...>`로 표시된 자리는 사내에서 채운다.

## 한 줄 목표
런타임 에이전트(파이썬 웹서버)가 요청자가 고른 방법에 따라 **Track A(룰 기반 원인 분석)** 또는 **Track B(데이터 전문가 서브에이전트: 데이터 수집·가공 → 회귀 모델 → 개선안)** 로 문제를 풀게 한다.
Track B를 위해 기존 파이썬 레포 2개를 `packages/`로 옮겨 오고, 에이전트 하나가 계약서(contract) 기반 도구로 불러 쓰게 한다. 세 명의 개발자가 각자 코딩 에이전트로 같은 레포에서 개발할 수 있게 구역과 규칙을 나눈다.

## 읽는 순서
| 순서 | 파일 | 내용 |
| --- | --- | --- |
| 1 | [01-decisions.md](./01-decisions.md) | 확정된 결정, 보류, 용어. **먼저 읽는다** |
| 2 | [02-architecture.md](./02-architecture.md) | 전체 구조와 요청 하나의 흐름 |
| 3 | [03-folder-structure.md](./03-folder-structure.md) | 목표 폴더 구조와 각 폴더의 주인 |
| 4 | [04-contracts.md](./04-contracts.md) | 에이전트·도구 계약서, 공통 결과 형식 |
| 5 | [05-tool-runtime.md](./05-tool-runtime.md) | 레포별 실행 환경과 도구 실행 방식 |
| 6 | [06-team-development.md](./06-team-development.md) | 세 명이 함께 개발하는 규칙 |
| 7 | [07-evals.md](./07-evals.md) | 계약 테스트와 전문가 평가 세트 |
| 8 | [08-security.md](./08-security.md) | 사외 반출 금지 장치 |
| 9 | [09-work-plan.md](./09-work-plan.md) | 단계별 작업 순서와 완료 기준 |
| 10 | [10-night-manager.md](./10-night-manager.md) | (나중) 자가 진화 담당 |
| — | [templates/](./templates/) | 바로 복사해 쓰는 파일 양식 |

## 패키지 구성
```
2026-12-20-data-expert-handover/
├─ README.md                      # 이 파일
├─ 01-decisions.md
├─ 02-architecture.md
├─ 03-folder-structure.md
├─ 04-contracts.md
├─ 05-tool-runtime.md
├─ 06-team-development.md
├─ 07-evals.md
├─ 08-security.md
├─ 09-work-plan.md
├─ 10-night-manager.md
└─ templates/
   ├─ contract.schema.json         # 에이전트·도구 계약서의 형식 (JSON Schema)
   ├─ result-envelope.schema.json  # 공통 결과 겉모양 (JSON Schema)
   ├─ subagent-contract.example.json
   ├─ tool-contract.example.json
   ├─ tool_entry.example.py        # 도구 입구 예시 (레포 안에서 실행)
   ├─ tool_runner.example.py       # 런타임 쪽 도구 실행기 예시
   ├─ registry.example.py          # 계약서 자동 발견 레지스트리 예시
   ├─ contract_test.example.py     # 계약 테스트 예시
   ├─ package-INDEX.template.md    # packages/<레포>/INDEX.md 양식
   ├─ SSOT-additions.md            # docs/SSOT.md에 추가할 줄
   └─ CODEOWNERS.example
```
같은 내용을 그림으로 본 문서: `artifacts/reports/2026-12-20-dual-track-understanding-report.html` (템플릿 레포에 있음).

## 사내 Claude Code에 처음 보낼 메시지 (복사용)
```
artifacts/plans/2026-12-20-data-expert-handover/ 의 README.md부터 읽고,
01-decisions.md의 결정을 지키면서 09-work-plan.md의 "단계 0. 현황 파악"부터 시작해줘.
코드는 아직 수정하지 말고, 현재 레포가 이 패키지의 가정과 어디가 다른지 정리해서 보여줘.
사외로 나가는 네트워크 호출은 절대 추가하지 마.
```

## 절대 조건 (모든 단계에 적용)
1. 사외로 정보가 나가지 않는다. 외부 API, 클라우드 SaaS, 원격 텔레메트리 금지.
2. LLM 호출은 사내 vLLM 엔드포인트만 쓴다.
3. 새 라이브러리는 텔레메트리·자동 업데이트 확인 등 외부 요청 여부를 확인하고 끈다.
4. 기존 동작을 깨지 않는다. 단계마다 기존 기능이 그대로 도는지 확인한다.
5. 작업마다 계획을 먼저 보여주고 승인받은 뒤 코드를 고친다. 확신 없는 구조 결정은 질문한다.
