"""OSV vulnerability adapter — student implementation seam."""

from __future__ import annotations

from typing import Any

from dependency_intelligence.advisories import merge_advisories
from dependency_intelligence.domain import (
    DependencyCoordinate,
    FailureKind,
    ServiceName,
    Vulnerability,
)
from dependency_intelligence.errors import SourceRequestError
from dependency_intelligence.http import JsonHttpClient


class OSVClient:
    service_name = ServiceName.OSV

    def __init__(self, http: JsonHttpClient, *, base_url: str = "https://api.osv.dev") -> None:
        self._http = http
        self._base_url = base_url.rstrip("/")

    async def fetch_vulnerabilities(
        self, coordinate: DependencyCoordinate
    ) -> tuple[Vulnerability, ...]:
        value = await self._http.request_json(
            self.service_name,
            "POST",
            f"{self._base_url}/v1/query",
            json={
                "package": {"name": coordinate.name, "ecosystem": "PyPI"},
                "version": coordinate.version,
            },
        )
        if not isinstance(value, dict):
            raise self._invalid("OSV response must be an object")
        advisories: Any = value.get("vulns", [])
        if not isinstance(advisories, list):
            raise self._invalid("OSV vulns field must be a list")
        parsed: list[Vulnerability] = []
        for advisory in advisories:
            if not isinstance(advisory, dict):
                raise self._invalid("OSV advisory must be an object")
            identifier = advisory.get("id")
            aliases = advisory.get("aliases", [])
            summary = advisory.get("summary")
            if not isinstance(identifier, str) or not identifier:
                raise self._invalid("OSV advisory is missing its identifier")
            if not isinstance(aliases, list) or any(not isinstance(item, str) for item in aliases):
                raise self._invalid("OSV advisory aliases must be strings")
            if summary is not None and not isinstance(summary, str):
                raise self._invalid("OSV advisory summary must be a string")
            parsed.append(Vulnerability(identifier, tuple(aliases), summary))
        return merge_advisories(parsed)

    @staticmethod
    def _invalid(detail: str) -> SourceRequestError:
        return SourceRequestError(
            ServiceName.OSV, FailureKind.INVALID_RESPONSE, detail, retryable=False
        )
