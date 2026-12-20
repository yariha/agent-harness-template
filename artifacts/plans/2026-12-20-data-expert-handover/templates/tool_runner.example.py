"""도구 실행기 예시: <runtime>/tool_runner.py

계약서대로 입력을 검사하고, 도구가 속한 레포의 실행 환경에서 도구 입구를 별도 프로세스로 실행하고,
결과를 검사하고, 실행 기록(span kind=tool)을 남긴다.

레포마다 파이썬 버전이 달라 런타임이 레포 코드를 import하지 않는다 (05번 문서).
"""
from __future__ import annotations

import json
import os
import subprocess
import time
from dataclasses import dataclass
from pathlib import Path

from registry import ContractRegistry  # 같은 런타임 패키지 안

# 도구 프로세스에 항상 넘길 최소 환경 변수 (나머지는 계약서 permissions.env 허용 목록만)
BASE_ENV = ("PATH", "HOME", "LANG", "LC_ALL", "TZ", "UV_OFFLINE", "UV_INDEX_URL", "UV_CACHE_DIR")


@dataclass
class ToolResult:
    ok: bool
    output: dict | None
    error: str | None
    duration_ms: int
    exit_code: int | None


class ToolRunner:
    def __init__(self, root: Path, registry: ContractRegistry, tracer=None, egress_guard: bool = True):
        self.root = root
        self.registry = registry
        self.tracer = tracer  # 실행 기록 작성기 (observability). 없으면 기록 생략
        self.egress_guard = egress_guard

    def _env(self, contract: dict) -> dict:
        allowed = set(BASE_ENV) | set(contract["permissions"].get("env", []))
        env = {k: v for k, v in os.environ.items() if k in allowed}
        env["UV_OFFLINE"] = env.get("UV_OFFLINE", "1")  # 실행 중 패키지 설치 금지
        if self.egress_guard:
            env["EGRESS_GUARD"] = "1"
        return env

    def _command(self, contract: dict) -> list[str]:
        rt = contract["runtime"]
        return ["uv", "run", "--project", str(self.root / rt["package"]), "python", "-m", rt["entry"]]

    def run(self, name: str, args: dict, parent_span=None) -> ToolResult:
        c = self.registry.get(name).data
        span = self.tracer.start_span(kind="tool", name=name, input=args, parent=parent_span,
                                      meta={"contract_version": c["version"]}) if self.tracer else None

        in_errors = [e.message for e in self.registry.validator(c["input_schema"]).iter_errors(args)]
        if in_errors:  # 입력 형식 오류는 다시 시도하지 않는다
            return self._finish(span, ToolResult(False, None, "input: " + "; ".join(in_errors[:3]), 0, None))

        attempts = 1 + int(c["limits"].get("max_retries", 0))
        result = None
        for _ in range(attempts):
            result = self._once(c, args)
            if result.exit_code == 0:
                break
        return self._finish(span, result)

    def _once(self, c: dict, args: dict) -> ToolResult:
        t0 = time.monotonic()
        try:
            proc = subprocess.run(
                self._command(c),
                input=json.dumps(args, ensure_ascii=False),
                capture_output=True, text=True,
                timeout=c["limits"]["timeout_s"],
                env=self._env(c), cwd=self.root / c["runtime"]["package"],
            )
        except subprocess.TimeoutExpired:
            return ToolResult(False, None, f"timeout after {c['limits']['timeout_s']}s", self._ms(t0), None)
        ms = self._ms(t0)
        if proc.returncode != 0:
            return ToolResult(False, None, f"exit {proc.returncode}: {proc.stderr[-2000:]}", ms, proc.returncode)
        try:
            out = json.loads(proc.stdout)
        except json.JSONDecodeError:
            return ToolResult(False, None, "tool wrote non-JSON to stdout (logs must go to stderr)", ms, 0)
        out_errors = [e.message for e in self.registry.validator(c["output_schema"]).iter_errors(out)]
        if out_errors:  # 계약 위반 = 도구 쪽 오류
            return ToolResult(False, out, "output violates contract: " + "; ".join(out_errors[:3]), ms, 0)
        return ToolResult(bool(out.get("ok", True)), out, None if out.get("ok", True) else json.dumps(out.get("error")), ms, 0)

    def _finish(self, span, r: ToolResult) -> ToolResult:
        if span is not None:
            self.tracer.end_span(span, output=r.output, error=r.error,
                                 status="ok" if r.ok else "error",
                                 meta={"duration_ms": r.duration_ms, "exit_code": r.exit_code})
        return r

    @staticmethod
    def _ms(t0: float) -> int:
        return int((time.monotonic() - t0) * 1000)
