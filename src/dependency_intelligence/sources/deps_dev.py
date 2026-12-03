"""deps.dev supply-chain adapter — student implementation seam."""

from __future__ import annotations

import asyncio
from typing import Any
from urllib.parse import quote

from dependency_intelligence.domain import (
    DependencyCoordinate,
    FailureKind,
    ServiceName,
    SupplyChainInformation,
)
from dependency_intelligence.errors import SourceRequestError
from dependency_intelligence.http import JsonHttpClient


class DepsDevClient:
    service_name = ServiceName.DEPS_DEV

    def __init__(self, http: JsonHttpClient, *, base_url: str = "https://api.deps.dev") -> None:
        self._http = http
        self._base_url = base_url.rstrip("/")

    async def fetch_supply_chain(self, coordinate: DependencyCoordinate) -> SupplyChainInformation:
        name = quote(coordinate.name, safe="")
        version = quote(coordinate.version, safe="")
        root = f"{self._base_url}/v3/systems/PYPI/packages/{name}/versions/{version}"
        metadata, graph = await asyncio.gather(
            self._http.request_json(self.service_name, "GET", root),
            self._http.request_json(self.service_name, "GET", f"{root}:dependencies"),
        )
        if not isinstance(metadata, dict):
            raise self._invalid("deps.dev version response must be an object")
        if not isinstance(graph, dict):
            raise self._invalid("deps.dev graph response must be an object")
        if not self._valid_version_key(metadata.get("versionKey")):
            raise self._invalid("deps.dev version response is missing its version key")
        if metadata.get("errors") or graph.get("errors"):
            raise self._invalid("deps.dev reported an error")
        licenses: Any = metadata.get("licenses", [])
        published: Any = metadata.get("publishedAt")
        nodes: Any = graph.get("nodes")
        if not isinstance(licenses, list) or any(not isinstance(item, str) for item in licenses):
            raise self._invalid("deps.dev licenses must be a list of strings")
        if published is not None and not isinstance(published, str):
            raise self._invalid("deps.dev publication timestamp must be a string")
        if not isinstance(nodes, list):
            raise self._invalid("deps.dev graph is missing nodes")
        self_count = 0
        direct_count = 0
        for node in nodes:
            if not isinstance(node, dict):
                raise self._invalid("deps.dev graph node must be an object")
            if node.get("errors"):
                raise self._invalid("deps.dev graph node reported an error")
            relation = node.get("relation")
            if not isinstance(relation, str):
                raise self._invalid("deps.dev graph node is missing its relation")
            if relation == "SELF":
                self_count += 1
                if not self._valid_version_key(node.get("versionKey")):
                    raise self._invalid("deps.dev SELF node is missing its version key")
            elif relation == "DIRECT":
                direct_count += 1
        if self_count != 1:
            raise self._invalid("deps.dev graph must contain exactly one SELF root")
        return SupplyChainInformation(tuple(licenses), direct_count, published)

    @staticmethod
    def _valid_version_key(value: Any) -> bool:
        return isinstance(value, dict) and all(
            isinstance(value.get(field), str) and value[field]
            for field in ("system", "name", "version")
        )

    @staticmethod
    def _invalid(detail: str) -> SourceRequestError:
        return SourceRequestError(
            ServiceName.DEPS_DEV, FailureKind.INVALID_RESPONSE, detail, retryable=False
        )
