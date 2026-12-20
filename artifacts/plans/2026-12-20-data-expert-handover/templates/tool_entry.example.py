"""도구 입구 예시: packages/<data-prep>/agent_tools/collect_dataset/entry.py

이 파일은 레포의 실행 환경(레포 고유 파이썬 버전)에서 실행된다.
    uv run --project packages/<data-prep> python -m agent_tools.collect_dataset.entry < input.json

규칙 (05번 문서):
  1. 표준입력으로 JSON 하나를 받고, 표준출력으로 JSON 하나를 쓴다.
  2. 업무 로직은 넣지 않는다. 레포 본체의 기존 함수를 부르고 결과를 번역만 한다.
  3. 로그는 표준오류로만 쓴다.
  4. 예상한 실패는 {"ok": false, "error": {...}} + 종료 코드 0. 예상 못 한 예외만 종료 코드 1.
  5. 큰 데이터는 run_dir 아래 파일로 쓰고 경로와 요약만 돌려준다.
"""
from __future__ import annotations

import json
import logging
import os
import sys
from pathlib import Path

log = logging.getLogger("agent_tools.collect_dataset")
logging.basicConfig(stream=sys.stderr, level=logging.INFO)

# 레포 본체의 기존 함수 (예시 이름. 실제 레포의 함수로 바꾼다)
# from <data_prep_pkg>.collect import fetch_dataset
# from <data_prep_pkg>.clean import clean_dataset


class ToolError(Exception):
    def __init__(self, code: str, message: str):
        super().__init__(message)
        self.code = code
        self.message = message


def run(args: dict) -> dict:
    run_dir = Path(args["run_dir"])
    work_root = Path(os.environ["WORK_DIR"]).resolve()
    if work_root not in run_dir.resolve().parents and run_dir.resolve() != work_root:
        raise ToolError("RUN_DIR_OUTSIDE_WORKDIR", f"run_dir must be under WORK_DIR: {run_dir}")
    run_dir.mkdir(parents=True, exist_ok=True)

    start, end = args["period"]["start"], args["period"]["end"]
    if start > end:
        raise ToolError("BAD_PERIOD", f"start({start}) is after end({end})")

    # df = fetch_dataset(args["dataset"], start, end, **args.get("filters", {}))   # 읽기 전용 DB 계정
    # df = clean_dataset(df)
    # out = run_dir / f"{args['dataset']}_{start}_{end}.parquet"
    # df.to_parquet(out)
    # return {
    #     "ok": True,
    #     "path": str(out),
    #     "summary": {
    #         "rows": int(len(df)),
    #         "columns": list(map(str, df.columns)),
    #         "null_ratio": {str(c): float(df[c].isna().mean()) for c in df.columns},
    #     },
    # }
    raise NotImplementedError("레포의 기존 함수로 연결한다")


def main() -> int:
    if os.environ.get("EGRESS_GUARD") == "1":
        # 공용 부트스트랩: 사내가 아닌 주소로의 소켓 연결을 막는다 (08번 문서 4절)
        # from agent_tools._guard import install_egress_guard; install_egress_guard()
        pass
    try:
        args = json.load(sys.stdin)
    except json.JSONDecodeError as e:
        print(json.dumps({"ok": False, "error": {"code": "BAD_INPUT_JSON", "message": str(e)}}))
        return 0
    try:
        result = run(args)
    except ToolError as e:
        result = {"ok": False, "error": {"code": e.code, "message": e.message}}
    except Exception:  # 예상 못 한 실패: 표준오류에 자세히, 종료 코드 1
        log.exception("unexpected failure")
        return 1
    json.dump(result, sys.stdout, ensure_ascii=False)
    return 0


if __name__ == "__main__":
    sys.exit(main())
