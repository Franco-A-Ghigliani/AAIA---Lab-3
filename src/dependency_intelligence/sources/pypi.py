"""PyPI package-metadata adapter — student implementation seam."""

from __future__ import annotations

from typing import Any

from packaging.version import InvalidVersion, Version

from dependency_intelligence.domain import (
    DependencyCoordinate,
    FailureKind,
    PackageMetadata,
    ServiceName,
)
from dependency_intelligence.errors import SourceRequestError
from dependency_intelligence.http import JsonHttpClient


class PyPIClient:
    service_name = ServiceName.PYPI

    def __init__(self, http: JsonHttpClient, *, base_url: str = "https://pypi.org") -> None:
        self._http = http
        self._base_url = base_url.rstrip("/")

    async def fetch_metadata(self, coordinate: DependencyCoordinate) -> PackageMetadata:
        value = await self._http.request_json(
            self.service_name,
            "GET",
            f"{self._base_url}/pypi/{coordinate.name}/json",
        )
        if not isinstance(value, dict):
            raise self._invalid("PyPI response must be an object")
        info = value.get("info")
        if not isinstance(info, dict):
            raise self._invalid("PyPI response is missing package info")
        latest = info.get("version")
        if not isinstance(latest, str) or not latest:
            raise self._invalid("PyPI response is missing the latest version")
        try:
            Version(latest)
        except InvalidVersion as error:
            raise self._invalid("PyPI returned an invalid version") from error
        requires_python: Any = info.get("requires_python")
        if requires_python is not None and not isinstance(requires_python, str):
            raise self._invalid("PyPI returned an invalid Python requirement")
        return PackageMetadata(latest, requires_python)

    @staticmethod
    def _invalid(detail: str) -> SourceRequestError:
        return SourceRequestError(
            ServiceName.PYPI, FailureKind.INVALID_RESPONSE, detail, retryable=False
        )
