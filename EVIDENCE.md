# Verification evidence and acceptance decision

## Quality gate

| Command | Exit | Concise result |
| --- | ---: | --- |
| `.venv\Scripts\ruff.exe check .` | 0 | All checks passed |
| `.venv\Scripts\ruff.exe format --check .` | 0 | 33 files already formatted |
| `.venv\Scripts\python.exe -m mypy src tests checks` | 0 | Success: no issues found in 26 source files |
| `.venv\Scripts\python.exe -m pytest` | 0 | 15 passed |

Focused suites: sources 2 passed; cache 1 passed; orchestration 5 passed; transport 3 passed. `checks/readiness.py` passed and confirmed the sample manifest has two exact dependencies.

Setup note: Aider and `uv` are not installed on PATH, so the declared project and dev dependencies were installed into `.venv` with pip and checks were run directly. Python 3.15.2 was accepted by the user. Windows Smart App Control was turned off to allow mypy's launcher and native extension to run.

## Concurrency evidence

Command or test: `POST /v1/scans` for `slow-alpha==1.0` and `slow-beta==1.0` against the deterministic fixtures.

Observed timing/start-order evidence: Complete response in 2.06 seconds; counters were `pypi=2`, `osv=2`, `deps=2`, `deps_graph=2`.

Why this proves overlap rather than only fast execution: Every upstream fixture delays `slow-` packages by two seconds. Six sequential source calls would take about twelve seconds; the two-package request completed in about two seconds with all six calls recorded.

## Cache evidence

Run the same API request twice, then inspect `GET http://127.0.0.1:8090/_admin/calls`.

First response cache state: `miss` for `cache-demo==1.0`.

Second response cache state: `hit` for the identical request.

Upstream counters before/after the second request: `{"osv":1,"deps":1,"deps_graph":1,"pypi":1}` both before and after the second request.

## Partial-failure evidence

Scan `unavailable-osv-demo==1.0.0` against the fixtures.

Successful fields retained: `latest_version: "2.0.0"`, `licenses: ["MIT"]`, and supply-chain metadata.

Attributed failure: OSV `unavailable`, retryable `true`, status `503`, safe detail `service returned HTTP 503`; fixture counter recorded two OSV attempts.

Why `vulnerabilities: null` is different from `vulnerabilities: []`: This report had no trustworthy OSV answer, so it returned `null`; an empty list would mean OSV succeeded and found no advisories.

## Agent-tool boundary evidence

Attempt `../requirements.lock` through the tool adapter.

Observed result: Tool returned `{"status":"invalid_manifest_path","message":"hidden and parent path components are not allowed"}` for `../requirements.lock`.

Boundary being enforced: The workspace path resolver rejects parent components before reading the manifest.

## Specification trace

| Acceptance criterion | Implementing commit(s) | Test or runtime evidence |
| --- | --- | --- |
| AC-01 | Initial implementation snapshot (`201f4b2`) | Contract suite passed (15 total) |
| AC-02 | Initial implementation snapshot (`201f4b2`) | Source adapter contract tests passed (2) |
| AC-03 | Initial implementation snapshot (`201f4b2`) | Source start-gate test passed; deterministic timing evidence above |
| AC-04 | Initial implementation snapshot (`201f4b2`) | Package limit/order contract test passed; timing evidence above |
| AC-05 | Initial implementation snapshot (`201f4b2`), hardening (`b7c815b`) | Cache/coalescing tests passed; API cache counters above |
| AC-06 | Initial implementation snapshot (`201f4b2`) | Partial failure contract test passed; API evidence above |
| AC-07 | Initial implementation snapshot (`201f4b2`) | Complete failure API contract test passed |
| AC-08 | Supplied API and tool implementation | No dedicated runtime deadline check collected |
| AC-09 | Supplied manifest/tool implementation | Contract path-rejection test passed; tool evidence above |
| AC-10 | — | Ruff lint/format, strict mypy, and all 15 tests passed |

## Human acceptance decision

- Decision: Pending human review
- Evidence supporting the decision: All 15 tests, Ruff lint/format, and the required deterministic runtime checks passed.
- Unresolved production risk: The group video or approved solo alternative remains outstanding.
- Why passing tests alone are or are not sufficient here: Tests, all quality checks, and deterministic runtime evidence are complete; the owner still needs to make the acceptance decision and resolve the video requirement.
