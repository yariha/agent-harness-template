# 07. 시험: 계약 테스트와 전문가 평가

두 종류를 구분한다.

| | 계약 테스트 | 전문가 평가 |
| --- | --- | --- |
| 묻는 것 | 도구가 계약서대로 JSON을 주고받나 | 데이터 전문가가 일을 잘하나 |
| LLM 필요 | 아니오 | 예 (사내 vLLM) |
| 속도 | 빠름 (수 초~수 분) | 느림 |
| 언제 | 도구·계약서를 바꿀 때마다, CI 매번 | 프롬프트·도구 설명·계약서·전용 지식을 바꿀 때 |
| 위치 | `packages/*/agent_tools/*/examples/` + `ci/contract_test.py` | `evals/data-expert/` |

## 1. 계약 테스트
- 도구마다 `examples/` 폴더에 예시 입력과 기대 결과 모양을 둔다.
  ```
  agent_tools/collect_dataset/examples/
  ├─ basic.input.json
  ├─ basic.expect.json      # 꼭 맞아야 하는 항목만 (예: {"ok": true})
  └─ bad_period.input.json  # 실패 경로도 계약대로인지 ({"ok": false, "error": {...}})
  ```
- `ci/contract_test.py`가 모든 계약서를 찾아 ① 계약서 자체가 `contract.schema.json`에 맞는지 ② 각 예시를 레포 환경에서 실행해 출력이 `output_schema`에 맞는지 ③ `expect`의 항목이 맞는지 확인한다.
- DB가 필요한 도구는 **테스트용 작은 고정 데이터**(파일 또는 사내 테스트 DB)로 돌린다. 운영 DB를 CI에서 부르지 않는다.
- 예시: `templates/contract_test.example.py`

## 2. 전문가 평가 세트
### 케이스 모양
기존 하네스의 평가 케이스 양식(`evals/regression/_TEMPLATE.json`)을 따르되 단계 표시를 더한다.
```json
{
  "id": "DX-0001",
  "suite": "data-expert",
  "stage": "data_selection | collection | quality | modeling | proposal | end_to_end",
  "owner": "@<dev1>",
  "source": { "issue": "ops/issues/… (있으면)", "ki": [] },
  "input": { "problem": "…", "context": { "goal": "…", "scope": "…" }, "fixture": "evals/data-expert/fixtures/…" },
  "expected": {
    "criteria": [
      "선정한 데이터셋에 <테이블>이 포함된다",
      "품질 점검에서 <컬럼>의 결측을 발견한다",
      "개선안에 <변수>가 영향 상위 3개 안에 든다"
    ]
  },
  "grading": "rule | rubric",
  "notes": ""
}
```
- `rule`: 결과 JSON에서 기계적으로 확인할 수 있는 기준 (선정한 테이블, 도구 호출 순서, 결과 형식 등). 가능하면 이쪽을 쓴다.
- `rubric`: 사람이나 판단 모델이 점수를 매겨야 하는 기준. 판단 모델도 **사내 vLLM**만 쓴다.

### 누가 무엇을 만드나
| 단계 | 케이스 작성 |
| --- | --- |
| data_selection, collection, quality | 수집·가공 레포 개발자 |
| modeling, proposal | 분석·리포트 레포 개발자 |
| end_to_end | 본인 |
| holdout | 본인만 (다른 사람·에이전트는 보지 않음) |

### 규칙
- 이슈를 고치기 전에 **먼저 케이스로 등록**한다(하네스 원칙).
- 점수를 맞추려고 기존 케이스를 고치지 않는다. 케이스가 틀렸으면 별도 변경으로 이유를 남기고 고친다.
- 홀드아웃 케이스에서 지식을 뽑거나 프롬프트를 맞추지 않는다.
- R² 통과 기준은 보류(H1). 그 전까지 `modeling` 케이스는 "모델이 돌아가고 결과 형식이 맞는지"와 "알려진 주요 변수를 찾는지"만 본다.

## 3. 명령 하나로 돌리기
세 명이 각자 로컬에서 같은 명령을 쓴다. 사내 하네스의 평가 실행기에 맞춰 이름만 정한다. 예:
```bash
python ci/contract_test.py                         # 계약 테스트 전체
python -m <runtime>.evals run --suite data-expert   # 전문가 평가 전체
python -m <runtime>.evals run --suite data-expert --stage quality   # 단계만 (빠른 확인용, 반영 조건은 아님)
```
반영 조건은 언제나 **전체 통과**다. 단계별 실행은 개발 중 빠른 확인용이다.

## 4. Baseline
- 전문가 평가를 처음 돌린 결과를 `evals/data-expert/baseline.json`에 둔다.
- 이후 변경은 Baseline보다 떨어지면 반영하지 않는다(eval-gate).
- Baseline 갱신은 본인만, 변경 기록과 함께.
