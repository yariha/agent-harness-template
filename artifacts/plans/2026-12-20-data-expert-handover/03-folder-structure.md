# 03. 목표 폴더 구조

> 기존 하네스 템플릿 구조 위에 추가되는 부분만 표시했다. `[신규]`는 새로 만드는 것, `[기존]`은 이미 있는 것, `[이동]`은 옮겨 오는 것이다.
> 실제 사내 레포가 이 가정과 다르면(런타임 코드 위치 등) **실제 구조를 기준으로** 바꾸고, 바꾼 내용을 이 문서에 반영한다.

```
<repo>/
├─ CLAUDE.md                          [기존] → @docs/SSOT.md
├─ CODEOWNERS                         [신규] 구역별 주인 (templates/CODEOWNERS.example)
├─ docs/
│  ├─ SSOT.md                         [기존] Source Map·구역 규칙 추가 (templates/SSOT-additions.md)
│  ├─ agent-contract.md               [신규] 계약서 설명 (04번 문서를 요약)
│  └─ adaptation/AUTONOMY_LEVELS.md   [기존]
│
├─ contracts/                         [신규] 공용 계약서 형식
│  ├─ contract.schema.json            #   에이전트·도구 계약서의 형식
│  └─ result-envelope.schema.json     #   공통 결과 겉모양
│
├─ <runtime>/                         [기존] 런타임 에이전트 웹서버 (파이썬)
│  ├─ registry.py                     [신규] 계약서 자동 발견
│  ├─ tool_runner.py                  [신규] 레포 환경에서 도구 입구 실행
│  └─ ...                             #   기존 오케스트레이터는 레지스트리에서 찾아 쓰도록만 수정
│
├─ agent/                             [기존] 진화 대상 (변경 기록 + 전후 평가)
│  ├─ prompts/                        #   런타임 에이전트 프롬프트
│  ├─ skills/                         #   Track A 룰 절차 (기존 위치가 있으면 유지)
│  ├─ MODELS.md                       #   사내 vLLM만. 단계→모델 표
│  └─ subagents/                      [신규]
│     └─ data-expert/
│        ├─ contract.json             #   서브에이전트 계약서 (runtime ↔ 전문가)
│        ├─ prompt.md                 #   판단·단계 순서. 세 명 공동 관리 (D14)
│        └─ INDEX.md                  #   이 에이전트의 지도: 단계, 쓰는 도구, 평가 위치
│
├─ packages/                          [신규]
│  ├─ <data-prep>/                    [이동] 수집·가공 레포 (자체 파이썬 버전·환경)
│  │  ├─ INDEX.md                     [신규] 레포 지도 (templates/package-INDEX.template.md)
│  │  ├─ pyproject.toml / uv.lock     #   레포 고유 의존성 (기존 그대로)
│  │  ├─ .python-version              #   레포 고유 파이썬 버전
│  │  ├─ <기존 소스>/                  #   레포 개발자의 코드 (기존 그대로)
│  │  ├─ tests/                       #   기존 테스트
│  │  └─ agent_tools/                 [신규] 도구 입구 모음
│  │     ├─ list_datasets/
│  │     │  ├─ contract.json          #   도구 계약서 (입력·출력·권한·한도)
│  │     │  ├─ entry.py               #   JSON in → 기존 함수 호출 → JSON out
│  │     │  ├─ description.md         #   에이전트가 읽는 도구 설명문 (레포 개발자 담당)
│  │     │  └─ examples/              #   계약 테스트용 예시 입력·기대 출력
│  │     ├─ collect_dataset/ ...
│  │     └─ check_quality/ ...
│  └─ <data-analysis>/                [이동] 분석·리포트 레포 (자체 파이썬 버전·환경)
│     ├─ INDEX.md
│     ├─ ...
│     └─ agent_tools/
│        ├─ fit_regression/ ...
│        └─ make_report/ ...
│
├─ knowledge/                         [기존]
│  └─ expert/                         [신규]
│     └─ data-expert/                 #   전용 지식 (D5)
│        ├─ INDEX.md
│        ├─ caveats/                  #   데이터 주의사항 (테이블별 결측·지연 등)
│        ├─ methods/                  #   모델링 방법론, 변수 선택 원칙
│        └─ glossary/                 #   업무 용어 ↔ 컬럼 대응
│
├─ evals/                             [기존]
│  ├─ contracts/                      [신규] 계약 테스트 실행 설정 (예시는 각 도구 examples/)
│  └─ data-expert/                    [신규] 전문가 평가 세트
│     ├─ cases/                       #   단계별 케이스 (각 개발자가 자기 단계 추가)
│     ├─ holdout/                     #   비공개 케이스. 지식 추출·튜닝에 쓰지 않음
│     └─ baseline.json
│
├─ ci/                                [기존]
│  ├─ check-harness.*                 [기존]
│  ├─ eval-gate.*                     [기존] 전문가 평가 세트도 대상에 추가
│  ├─ contract_test.py                [신규] 모든 도구 입구 × 예시 입력 실행 (templates/contract_test.example.py)
│  └─ egress_test.py                  [신규] 테스트 중 사외 요청 0건 확인 (08번 문서)
│
├─ traces/                            [기존] 실행 기록 (git 제외)
├─ ops/changes/                       [기존] 변경 기록 (CHG-####)
└─ evolution/proposals/               [기존] 자가 개선 제안
```

## 폴더별 주인과 규칙 (요약, 상세는 06번 문서)
| 경로 | 주인 | 바꾸면 필요한 것 |
| --- | --- | --- |
| `packages/<data-prep>/` (agent_tools 제외) | 레포 개발자 1 | 레포 테스트 통과 |
| `packages/<data-analysis>/` (agent_tools 제외) | 레포 개발자 2 | 레포 테스트 통과 |
| `packages/*/agent_tools/*/entry.py` | 해당 레포 개발자 | 레포 테스트 + 계약 테스트 |
| `packages/*/agent_tools/*/contract.json` | 레포 개발자 + 본인 **공동** | 두 사람 승인 + 계약 테스트 + 전문가 평가 |
| `packages/*/agent_tools/*/description.md` | 해당 레포 개발자 | 전문가 평가 |
| `agent/subagents/data-expert/` | 세 명 공동, 본인 승인 | 변경 기록 + 전문가 평가 전체 |
| `agent/` (그 외), `<runtime>/` | 본인 | 변경 기록 + 전후 평가 |
| `knowledge/expert/data-expert/` | 레포 개발자가 쓰고 본인 승인 | 지식 규칙 (초안 → 근거 → 검증됨) |
| `contracts/`, `ci/`, `docs/SSOT.md`, `CODEOWNERS` | 본인 | 작은 단위 변경, `check-harness` |
| `evals/data-expert/cases/` | 각 개발자가 추가, 본인 승인 | 기존 케이스를 점수 맞추려고 고치지 않음 |
| `evals/data-expert/holdout/` | 본인만 | 에이전트·개발 에이전트가 읽지 않게 |

## 왜 이렇게 나눴나
- **에이전트 정의는 `agent/`, 레포 코드는 `packages/`**: 에이전트의 판단 방식은 진화 규칙으로 추적하고, 레포 코드는 평소 개발 규칙으로 가볍게 관리하기 위해서다.
- **도구 입구는 레포 안(`agent_tools/`)**: 입구는 레포의 파이썬 버전과 라이브러리로 실행되어야 하고, 도구를 가장 잘 아는 사람이 레포 개발자이기 때문이다.
- **계약서는 공동 소유**: 계약서가 바뀌면 양쪽(레포와 에이전트)이 모두 영향을 받는다.
