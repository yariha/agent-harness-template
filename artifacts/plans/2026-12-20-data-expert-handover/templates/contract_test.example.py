"""계약 테스트 예시: ci/contract_test.py

  python ci/contract_test.py            # 전체
  python ci/contract_test.py collect_dataset

모든 계약서를 찾아
  1) 계약서 자체가 contracts/contract.schema.json에 맞는지 (레지스트리 로드)
  2) tool이면 examples/*.input.json을 레포 환경에서 실행해 출력이 output_schema에 맞는지
  3) 같은 이름의 *.expect.json에 적은 항목이 결과와 같은지
확인한다. LLM은 부르지 않는다. DB가 필요한 도구는 테스트용 고정 데이터로 돌린다.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "<runtime>"))  # registry.py, tool_runner.py 위치로 바꾼다

from registry import ContractRegistry  # noqa: E402
from tool_runner import ToolRunner  # noqa: E402


def subset_matches(expect, actual) -> bool:
    """expect에 적은 항목만 비교한다 (나머지는 자유)."""
    if isinstance(expect, dict):
        return isinstance(actual, dict) and all(k in actual and subset_matches(v, actual[k]) for k, v in expect.items())
    return expect == actual


def main(only: list[str]) -> int:
    reg = ContractRegistry(ROOT).load()
    runner = ToolRunner(ROOT, reg, tracer=None, egress_guard=True)
    failures, checked = [], 0
    for c in reg.list(kind="tool"):
        if only and c.name not in only:
            continue
        ex_dir = c.path.parent / "examples"
        inputs = sorted(ex_dir.glob("*.input.json"))
        if not inputs:
            failures.append(f"{c.name}: no examples/ (최소 1개 성공 예시와 1개 실패 예시 필요)")
            continue
        for inp in inputs:
            checked += 1
            args = json.loads(inp.read_text(encoding="utf-8"))
            r = runner.run(c.name, args)
            if r.output is None or (r.error and r.error.startswith(("input:", "output violates", "timeout", "exit", "tool wrote"))):
                failures.append(f"{c.name}/{inp.name}: {r.error}")
                continue
            exp = inp.with_name(inp.name.replace(".input.json", ".expect.json"))
            if exp.exists() and not subset_matches(json.loads(exp.read_text(encoding="utf-8")), r.output):
                failures.append(f"{c.name}/{inp.name}: output does not match {exp.name}")
    for f in failures:
        print("FAIL", f)
    print(f"contract test: {checked} examples, {len(failures)} failures")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
