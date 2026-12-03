# Engineering decisions

Record only decisions that affect behavior, interfaces, failure semantics, or
verification. “The AI suggested it” is not a rationale.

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

- Context: Aider and `uv` are unavailable; the original virtual-environment interpreter target was initially missing, and Windows Smart App Control blocked mypy binaries.
- Options considered: Install or switch harnesses, leave mypy unverified, or use the repaired Python environment and run checks directly after the owner disabled Smart App Control.
- Decision: Do not install or switch harnesses. Use Python 3.15.2 (accepted by the owner), install the declared project/dev dependencies into `.venv` with pip, and run checks directly.
- Consequences and risk: Aider workflow and locked `uv sync` remain unverified; the owner disabled Smart App Control system-wide to run mypy.
- Specification or acceptance criteria affected: HANDOUT setup and AC-10 verification.
- Evidence that will verify it: Aider and `uv` are still not found on PATH; readiness, Ruff, mypy, and pytest pass under Python 3.15.2.
