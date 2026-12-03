"""Dependency scan orchestration — student implementation seam."""

from __future__ import annotations

import asyncio
from collections.abc import Awaitable, Callable
from typing import TypeVar

from .domain import (
    CacheStatus,
    DependencyCoordinate,
    DependencyScanResult,
    FailureKind,
    PackageAssessment,
    ProjectScanReport,
    ServiceName,
    SourceFailure,
)
from .errors import SourceRequestError
from .ports import AssessmentCache, PackageMetadataSource, SupplyChainSource, VulnerabilitySource
from .singleflight import SingleFlight

T = TypeVar("T")


class DependencyScanner:
    def __init__(
        self,
        *,
        metadata_source: PackageMetadataSource,
        vulnerability_source: VulnerabilitySource,
        supply_chain_source: SupplyChainSource,
        cache: AssessmentCache,
        max_concurrent_packages: int = 8,
    ) -> None:
        if max_concurrent_packages <= 0:
            raise ValueError("max_concurrent_packages must be positive")
        self._metadata_source = metadata_source
        self._vulnerability_source = vulnerability_source
        self._supply_chain_source = supply_chain_source
        self._cache = cache
        self._max_concurrent_packages = max_concurrent_packages
        self._singleflight: SingleFlight[str, DependencyScanResult] = SingleFlight()

    async def scan(
        self, dependencies: tuple[DependencyCoordinate, ...] | list[DependencyCoordinate]
    ) -> ProjectScanReport:
        semaphore = asyncio.Semaphore(self._max_concurrent_packages)

        async def assess_bounded(coordinate: DependencyCoordinate) -> DependencyScanResult:
            async with semaphore:
                return await self.assess(coordinate)

        tasks = [asyncio.create_task(assess_bounded(item)) for item in dependencies]
        try:
            results = await asyncio.gather(*tasks)
        except BaseException:
            for task in tasks:
                if not task.done():
                    task.cancel()
            await asyncio.gather(*tasks, return_exceptions=True)
            raise
        return ProjectScanReport(tuple(results))

    async def assess(self, coordinate: DependencyCoordinate) -> DependencyScanResult:
        cached = await self._cache.get(coordinate.cache_key)
        if cached is not None and cached.complete:
            return DependencyScanResult(coordinate, cached, (), CacheStatus.HIT)
        result, shared = await self._singleflight.run(
            coordinate.cache_key, lambda: self._load_assessment(coordinate)
        )
        return DependencyScanResult(
            coordinate,
            result.assessment,
            result.failures,
            CacheStatus.COALESCED if shared else result.cache_status,
        )

    async def _load_assessment(self, coordinate: DependencyCoordinate) -> DependencyScanResult:
        cached = await self._cache.get(coordinate.cache_key)
        if cached is not None and cached.complete:
            return DependencyScanResult(coordinate, cached, (), CacheStatus.HIT)
        outcomes = await asyncio.gather(
            self._source_result(
                ServiceName.PYPI,
                lambda: self._metadata_source.fetch_metadata(coordinate),
            ),
            self._source_result(
                ServiceName.OSV,
                lambda: self._vulnerability_source.fetch_vulnerabilities(coordinate),
            ),
            self._source_result(
                ServiceName.DEPS_DEV,
                lambda: self._supply_chain_source.fetch_supply_chain(coordinate),
            ),
        )
        metadata, metadata_failure = outcomes[0]
        vulnerabilities, vulnerability_failure = outcomes[1]
        supply_chain, supply_chain_failure = outcomes[2]
        failures = tuple(
            failure
            for failure in (metadata_failure, vulnerability_failure, supply_chain_failure)
            if failure is not None
        )
        assessment = (
            PackageAssessment(coordinate, metadata, vulnerabilities, supply_chain)
            if any(value is not None for value in (metadata, vulnerabilities, supply_chain))
            else None
        )
        if assessment is not None and assessment.complete:
            await self._cache.put(coordinate.cache_key, assessment)
        return DependencyScanResult(coordinate, assessment, failures, CacheStatus.MISS)

    @staticmethod
    async def _source_result(
        service: ServiceName,
        operation: Callable[[], Awaitable[T]],
    ) -> tuple[T | None, SourceFailure | None]:
        try:
            result = await operation()
        except SourceRequestError as error:
            return None, error.failure
        except asyncio.CancelledError:
            raise
        except Exception:
            return None, SourceFailure(
                service,
                kind=FailureKind.UNEXPECTED,
                retryable=False,
                detail="source operation failed unexpectedly",
            )
        return result, None
