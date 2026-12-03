# Lab 3 slide script

This file mirrors `Week 3 - Dependency intelligence lab.pptx`. The PowerPoint
contains the same speaker notes.

## Slide 1 — Concurrent dependency intelligence

Build a production-grade Python scanner from a shared specification using one
harness, Aider or Pi.

Speaker notes:

- Frame this as a production engineering exercise, not a prompt-writing
  contest.
- Teams keep one harness for the full lab.
- The deliverable is evidence that the implementation satisfies the shared
  specification.

## Slide 2 — Your mission

Three upstream adapters—PyPI, OSV, and deps.dev—feed one dependency-scanning
service. The FastAPI endpoint and agent tool reuse that same service.

Speaker notes:

- The public services are not the architecture. Adapters isolate response
  formats and failure modes.
- Duplicating business logic in the HTTP and tool transports is a defect.

## Slide 3 — The contract is observable

The implementation must be concurrent, cached, resilient, and safe. Reports
use the explicit states `complete`, `partial`, and `failed`.

Speaker notes:

- Translate each quality word into evidence: overlap, request counters,
  controlled failure, and path rejection.
- Do not invent alternative status vocabulary during implementation.

## Slide 4 — Lab workflow

The workflow moves through readiness, work selection, implementation, integration,
and evidence plus explanation.

Speaker notes:

- Begin with independently owned tickets derived from the specification.
- Integrate once independently owned work is ready. A working shared slice is
  more valuable than a nearly complete private branch.

## Slide 5 — First task

Ask the harness to read `SPEC.md`, `AGENTS.md`, the public interfaces,
and protected contract tests, then split the specification into independent
tickets without implementing code.

Speaker notes:

- Require owned files, acceptance criteria, dependencies, tests, and merge
  order for every ticket.
- Assign each ticket one owner before implementation starts.

## Slide 6 — Evidence beats confidence

The proof set contains the protected test baseline, cache counters, a partial
OSV failure, a parent-path rejection, and the complete static quality gate.

Speaker notes:

- Direct teams to `EVIDENCE.md` and ask for commands plus concise observed
  results.
- Identical output alone does not prove caching; upstream counters must remain
  unchanged.
- A partial failure keeps successful data and attributes the failed service.

## Slide 7 — Group video

The group explains the contract, design, evidence, and one human judgment. The
submission also includes repository history, `DECISIONS.md`, and `EVIDENCE.md`.

Speaker notes:

- Demonstrate behavior and judgment rather than narrating every file.
- Every member explains their contribution.
- Identify one AI proposal the team revised and connect the decision to the
  specification or evidence.

## Slide 8 — Debrief the process

Compare interaction traces across Aider and Pi while holding the specification
and evidence standard constant.

Speaker notes:

- Do not ask which harness is universally better.
- Ground claims in commits, `DECISIONS.md`, and `EVIDENCE.md`.
- Close by distinguishing reusable repository instructions from one-off
  conversational prompting.
