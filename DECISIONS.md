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

- Context: The required Aider harness, `uv`, and the interpreter referenced by the existing virtual environment are unavailable in this workspace session.
- Options considered: Install or switch harnesses, or record the setup failure and continue the source changes without claiming harness verification.
- Decision: Do not install or switch harnesses. Continue implementation in this session and mark all checks requiring Python as unverified.
- Consequences and risk: The required Aider workflow and executable test/evidence gates remain incomplete until the lab environment is repaired.
- Specification or acceptance criteria affected: HANDOUT setup and AC-10 verification.
- Evidence that will verify it: `aider --version`, `uv run ...`, and `.venv\Scripts\python.exe -m pytest` all failed to launch in this environment.
