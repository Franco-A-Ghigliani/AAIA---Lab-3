# Verification evidence and acceptance decision

## Quality gate

| Command | Exit | Concise result |
| --- | ---: | --- |
| `uv run ruff check .` | 0 | All checks passed |
| `uv run ruff format --check .` | 0 | 33 files already formatted |
| `uv run mypy src tests checks` | 0 | Success: no issues found in 26 source files |
| `uv run pytest` | 0 | 15 passed |

Focused suites: sources 2 passed; cache 1 passed; orchestration 5 passed; transport 3 passed. `checks/readiness.py` passed and confirmed the sample manifest has two exact dependencies.

Setup: `uv sync --locked --extra dev` succeeded in a temporary Python 3.12 environment because the existing `.venv\Scripts` directory returned Access denied during replacement. Versions: Python 3.12.16, uv 0.13.12, Aider 0.86.2. Aider's `.aider.chat.history.md` contains the sync and check outputs; the model endpoint returned repeated connection errors during the documentation review request.

## Concurrency evidence

Command or test: `POST /v1/scans` for `slow-alpha==1.0` and `slow-beta==1.0` against the deterministic fixtures.

Observed timing/start-order evidence: Complete response in 2.08 seconds; counters were `pypi=2`, `osv=2`, `deps=2`, `deps_graph=2`.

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
| AC-01 | Initial implementation snapshot (`ba5972a`) | Contract suite passed (15 total) |
| AC-02 | Initial implementation snapshot (`ba5972a`) | Source adapter contract tests passed (2) |
| AC-03 | Initial implementation snapshot (`ba5972a`) | Source start-gate test passed; deterministic timing evidence above |
| AC-04 | Initial implementation snapshot (`ba5972a`) | Package limit/order contract test passed; timing evidence above |
| AC-05 | Initial implementation snapshot (`ba5972a`), hardening (`b6e414e`) | Cache/coalescing tests passed; API cache counters above |
| AC-06 | Initial implementation snapshot (`ba5972a`) | Partial failure contract test passed; API evidence above |
| AC-07 | Initial implementation snapshot (`ba5972a`) | Complete failure API contract test passed |
| AC-08 | Initial implementation snapshot (`ba5972a`) | No dedicated runtime deadline check collected |
| AC-09 | Initial implementation snapshot (`ba5972a`) | Contract path-rejection test passed; tool evidence above |
| AC-10 | — | Ruff lint/format, strict mypy, and all 15 tests passed |

## Human acceptance decision

- Decision: accept with stated limitation
- Evidence supporting the decision: All 15 tests passed, Ruff lint and format passed, and mypy reported no issues in 26 source files. Deterministic API checks showed concurrent source calls, cache reuse without extra upstream calls, an attributed OSV failure with useful data retained, and rejection of a parent-path escape.
- Unresolved production risk: The checks used deterministic fixtures, so differences in live upstream responses or behavior may still surface. I completed the implementation individually. The tests and deterministic runtime checks verify the required behavior, but they do not demonstrate multi-member collaboration.
- Why passing tests alone are or are not sufficient here: Tests alone don’t prove the running API behaves as intended. The fixture checks add runtime evidence for concurrency, caching, partial failure, and the workspace boundary, which supports accepting the implementation with the stated limitations.
