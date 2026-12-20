"""레지스트리 예시: <runtime>/registry.py

계약서를 자동으로 찾아 검사하고 목록을 만든다. 오케스트레이터는 이 목록에서 찾아 쓴다.
새 도구·에이전트를 추가해도 오케스트레이터 코드는 바뀌지 않는다.

의존성: jsonschema (>=4.18, referencing 포함). 원격 $ref를 가져오지 않도록
로컬 파일만 담은 Registry를 직접 만든다(사외 요청 0건).
"""
from __future__ import annotations

import json
import logging
from dataclasses import dataclass
from pathlib import Path

from jsonschema import Draft202012Validator
from referencing import Registry, Resource

log = logging.getLogger("registry")

CONTRACT_GLOBS = (
    "agent/subagents/*/contract.json",
    "packages/*/agent_tools/*/contract.json",
)


@dataclass(frozen=True)
class Contract:
    name: str
    kind: str
    version: str
    path: Path
    data: dict


def _local_schema_registry(root: Path) -> Registry:
    """contracts/*.schema.json 을 $id 이름으로 등록. 원격 조회는 하지 않는다."""
    resources = []
    for p in sorted((root / "contracts").glob("*.schema.json")):
        schema = json.loads(p.read_text(encoding="utf-8"))
        resources.append((schema["$id"], Resource.from_contents(schema)))
    return Registry().with_resources(resources)


class ContractRegistry:
    def __init__(self, root: Path):
        self.root = root
        self.schemas = _local_schema_registry(root)
        meta = self.schemas.contents("contracts/contract.schema.json")
        self._meta_validator = Draft202012Validator(meta, registry=self.schemas)
        self._items: dict[str, Contract] = {}

    def load(self) -> "ContractRegistry":
        for pattern in CONTRACT_GLOBS:
            for path in sorted(self.root.glob(pattern)):
                self._add(path)
        log.info("registry: %d contracts (%s)", len(self._items), ", ".join(sorted(self._items)))
        return self

    def _add(self, path: Path) -> None:
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
        except json.JSONDecodeError as e:
            log.warning("skip %s: invalid JSON (%s)", path, e)
            return
        errors = sorted(self._meta_validator.iter_errors(data), key=lambda e: list(e.path))
        if errors:
            log.warning("skip %s: %s", path, "; ".join(e.message for e in errors[:3]))
            return
        name = data["name"]
        if name in self._items:  # 조용히 덮어쓰지 않는다
            raise RuntimeError(f"duplicate contract name '{name}': {self._items[name].path} and {path}")
        self._items[name] = Contract(name, data["kind"], data["version"], path, data)

    def get(self, name: str) -> Contract:
        return self._items[name]

    def list(self, kind: str | None = None) -> list[Contract]:
        return [c for c in self._items.values() if kind is None or c.kind == kind]

    def validator(self, schema: dict) -> Draft202012Validator:
        """input_schema / output_schema 검사기. contracts/ 안의 $ref만 풀린다."""
        return Draft202012Validator(schema, registry=self.schemas)

    def tools_for(self, agent_name: str) -> list[Contract]:
        agent = self.get(agent_name)
        missing = [t for t in agent.data.get("tools", []) if t not in self._items]
        if missing:
            raise KeyError(f"agent '{agent_name}' refers to unknown tools: {missing}")
        return [self._items[t] for t in agent.data.get("tools", [])]
