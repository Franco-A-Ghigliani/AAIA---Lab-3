# Engineering decisions

## Decision 1

- Context: A source adapter can raise an unexpected exception outside the supplied HTTP error path.
- Options considered: Let the exception abort the whole scan, or return an attributed source failure.
- Decision: Convert unexpected adapter exceptions into a safe, non-retryable `unexpected` failure attributed to that source.
- Consequences and risk: The report retains successful data from other sources; programming errors are summarized rather than exposed in the response.
- Specification or acceptance criteria affected: SPEC 7; AC-06 and AC-07.
- Evidence that will verify it: `uv run pytest -m orchestration` and the deterministic partial/complete failure evidence.

## Decision 2

- Context: Complete cache entries must expire at insertion time and obey LRU capacity.
- Options considered: Refresh TTL on reads, or preserve the insertion expiry; unbounded or bounded entries.
- Decision: Use a lock-protected ordered map with fixed insertion expiry and least-recently-used eviction.
- Consequences and risk: Cache operations serialize briefly within the process; expired entries are removed during reads and size checks.
- Specification or acceptance criteria affected: SPEC 6; AC-05.
- Evidence that will verify it: `uv run pytest -m cache` and repeat-scan fixture counters.

## Decision 3

- Context: The existing `.venv\Scripts` directory could not be replaced because Windows returned Access denied during locked dependency sync.
- Options considered: Replace the existing environment in place, or create a separate environment using the locked dependencies.
- Decision: Set `UV_PROJECT_ENVIRONMENT` to a temporary directory and run `uv sync --locked --extra dev` there.
- Consequences and risk: The locked checks run in the temporary environment; the original `.venv` remains untouched.
- Specification or acceptance criteria affected: HANDOUT setup and AC-10 verification.
- Evidence that will verify it: `uv sync --locked --extra dev`, readiness, Ruff, mypy, and pytest passed with Python 3.12.16; Aider reports version 0.86.2.
