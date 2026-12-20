# 04. 계약서와 결과 형식

> 형식 표현: **JSON Schema (draft 2020-12)** 로 정한다. 파이썬 쪽 검증은 `jsonschema` 라이브러리를 쓴다(외부 요청 없음, 도입 시 08번 문서 절차로 재확인).
> 실제 파일 양식: `templates/contract.schema.json`, `templates/result-envelope.schema.json`, `templates/*-contract.example.json`

## 1. 계약서가 하는 일
- 모든 에이전트·도구가 **같은 모양**으로 자기소개를 한다. 레지스트리는 이 파일만 읽고 목록을 만든다.
- 런타임은 계약서의 `input_schema`로 호출 전에 입력을, `output_schema`로 호출 후에 결과를 검사한다. 형식이 틀리면 실행하지 않거나 오류로 기록한다.
- `permissions`와 `limits`는 문서가 아니라 **실행기가 강제**한다. (예: 제한 시간 넘으면 중단, 허용 폴더 밖 쓰기 금지)

## 2. 항목
| 항목 | 필수 | 뜻 | 예 |
| --- | --- | --- | --- |
| `name` | ✔ | 고유 이름. 소문자·숫자·`_`·`-` | `collect_dataset`, `data-expert` |
| `version` | ✔ | 계약서 버전. 입력·출력이 바뀌면 올린다 | `1.0.0` |
| `kind` | ✔ | `tool` 또는 `agent` | `tool` |
| `description` | ✔ | 오케스트레이터·전문가가 고를 때 읽는 소개글. 무엇을 하고 언제 쓰는지 | |
| `input_schema` | ✔ | 입력 형식 (JSON Schema) | |
| `output_schema` | ✔ | 출력 형식 (JSON Schema) | |
| `tools` | agent만 | 이 에이전트가 쓸 수 있는 도구 이름 목록 | `["list_datasets", ...]` |
| `prompt` | agent만 | 프롬프트 파일 경로 | `agent/subagents/data-expert/prompt.md` |
| `knowledge` | 선택 | 참조할 지식 위치와 태그 | `["knowledge/expert/data-expert", "knowledge/domain"]` |
| `runtime` | tool만 | 실행 방법: 레포 경로, 입구 모듈 | `{"package": "packages/<data-prep>", "entry": "agent_tools.collect_dataset.entry"}` |
| `permissions` | ✔ | `db`: none/read/write, `fs_read`/`fs_write`: 허용 경로, `network`: none/internal | |
| `limits` | ✔ | `timeout_s`, `max_retries`, (agent) `max_steps`, `max_tokens` | |
| `owner_package` | ✔ | 소속 | `packages/<data-prep>` |
| `owners` | ✔ | 승인자 목록 (CODEOWNERS와 일치) | `["@<dev1>", "@<lead>"]` |

## 3. 버전 규칙
| 바뀐 것 | 버전 | 필요한 것 |
| --- | --- | --- |
| 설명문·한도만 | 패치 (1.0.**1**) | 전문가 평가 |
| 출력에 선택 항목 추가 | 마이너 (1.**1**.0) | 계약 테스트 + 전문가 평가 |
| 입력 필수 항목 추가·삭제, 출력 항목 삭제·의미 변경 | 메이저 (**2**.0.0) | 공동 승인 + 계약 테스트 + 전문가 평가 + 변경 기록 |

## 4. 서브에이전트 계약서 (런타임 ↔ 데이터 전문가)
입력(요약):
```json
{
  "problem_id": "문제 식별자",
  "problem": "요청자가 쓴 문제 설명",
  "context": { "goal": "목표", "constraints": ["제약"], "scope": "대상 범위(기간·라인 등)" },
  "run_dir": "<WORK_DIR>/<run_id>  (도구들이 파일을 쓰는 사내 작업 폴더)"
}
```
출력: 아래 5절의 공통 결과 겉모양(`track = "B"`). 전체 예: `templates/subagent-contract.example.json`

## 5. 공통 결과 겉모양 (제안 P1)
두 Track의 개선안 내용은 다르지만, 겉모양을 맞춰 응답 화면·기록·비교를 한 방식으로 처리한다.

```json
{
  "problem_id": "…",
  "track": "A | B",
  "status": "ok | partial | error",
  "summary": "요청자가 읽을 한 문단 요약",
  "cause": "원인 요약",
  "proposals": [ { "title": "개선안 제목", "detail": "내용", "expected_effect": "기대 효과" } ],
  "evidence": [ { "kind": "rule | data | model | knowledge", "ref": "근거 위치", "note": "설명" } ],
  "sources": { "data": ["사용한 테이블/데이터셋"], "rules": ["적용한 룰 ID"], "knowledge": ["KI ID"] },
  "attachments": [ { "kind": "report", "path": "<WORK_DIR>/…/report.html", "title": "분석 리포트" } ],
  "detail": { "…Track별 내용…" },
  "trace_id": "실행 기록 ID",
  "change": "운영 중인 CHG ID"
}
```

`detail` — Track A:
```json
{
  "hypotheses": [ { "statement": "원인 가설", "rules": ["R-012"], "confidence": "high | medium | low" } ],
  "parameter_changes": [
    { "module": "<모듈>", "parameter": "<인자>", "current": "현재 값", "proposed": "제안 값 또는 방향", "reason": "이유" }
  ]
}
```

`detail` — Track B:
```json
{
  "drivers": [ { "variable": "<변수>", "effect": 0.42, "unit": "단위", "direction": "+ | -" } ],
  "actions": [ { "variable": "<변수>", "action": "추천 조치", "expected_effect": "기대 효과" } ],
  "r2": { "before": 0.31, "after": 0.58, "note": "검증 기준은 보류(H1)" },
  "model": { "type": "<회귀 종류>", "features": ["…"], "n_rows": 12345, "dataset": "<경로>" }
}
```

## 6. 도구 계약서 (데이터 전문가 ↔ 도구 입구)
- 위치: `packages/<레포>/agent_tools/<도구>/contract.json`
- 출력은 항상 `{"ok": true, ...}` 또는 `{"ok": false, "error": {"code": "...", "message": "..."}}` 모양을 지킨다. 실패도 정상 JSON으로 돌려줘야 에이전트가 이유를 읽고 다음 행동을 정한다.
- 큰 데이터는 경로 + 요약만 돌려준다(02번 문서).
- 전체 예: `templates/tool-contract.example.json`

## 7. 기존 서브에이전트 옮기기 (핸드오버 원문 작업 1과 연결)
기존 런타임에 하드코딩된 서브에이전트가 있으면, 하나를 골라 이 계약서 형식으로 옮겨 보고 형식이 맞는지 먼저 검증한다. 그 다음 데이터 전문가 계약서를 쓴다.
