# docs/SSOT.md 에 추가할 줄

> SSOT는 60줄 제한이다. 아래 줄만 해당 위치에 넣고, 자세한 내용은 이 패키지 문서로 링크한다.

## Core Principles (도메인 규칙 자리에)
```
- 사외로 정보가 나가는 호출을 만들지 않는다. LLM은 사내 vLLM(`VLLM_BASE_URL`)만, 새 의존성은 텔레메트리·업데이트 확인을 점검해 끈다.
- 에이전트의 DB 접근은 읽기 전용 계정만 쓴다.
- `packages/<레포>/` 본체만 고치는 작업은 그 레포의 `INDEX.md` 규칙만 따른다. 진화 규칙(변경 기록·전후 평가)은 `agent/`, `agent_tools/*/contract.json`·`description.md`, `knowledge/` 변경에 적용한다.
- 데이터 전문가 프롬프트(`agent/subagents/data-expert/`)는 누가 고쳐도 변경 기록 + 전문가 평가 전체 통과 + 담당자 승인 후 반영한다. 한 번에 하나만.
```

## 테스트 실행 규칙
```
- 레포 테스트는 레포 환경에서: `uv run --project packages/<레포> pytest -q`. 루트 파이썬으로 실행하지 않는다.
- 계약 테스트: `python ci/contract_test.py`, 전문가 평가: `<평가 실행 명령> --suite data-expert`, 외부 반출 검사: `python ci/egress_test.py`.
```

## Source Map (행 추가)
```
| 서브에이전트 정의 | `agent/subagents/` |
| 통합 레포(도구 본체) | `packages/` (레포별 `INDEX.md`) |
| 계약서 형식 | `contracts/` |
| 런타임 웹서버·레지스트리·도구 실행기 | `<runtime>/` |
```

## Reference Map (행 추가)
```
| 데이터 전문가·packages 통합 | [../artifacts/plans/2026-12-20-data-expert-handover/README.md](../artifacts/plans/2026-12-20-data-expert-handover/README.md) |
| 계약서 | [agent-contract.md](./agent-contract.md) |
```
