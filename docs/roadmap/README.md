# Roadmap

The roadmap is organized around externally testable capabilities rather than
framework adoption.

## 0.1 — Contract foundation

Status: implemented in the initial repository.

Acceptance:

- GraphSpec represents typed nodes, edges, shared state, entrypoints, and
  terminals.
- Cycles and conditional routes validate.
- Invalid references fail with actionable errors.
- A local CLI validates JSON documents.
- The OpenAI Responses API can propose structured GraphSpec output.
- Unit tests and linting run from the uv lockfile.

## 0.2 — Runtime boundary

Status: planned.

Acceptance:

- Define node executor and predicate resolver protocols.
- Emit versioned start, transition, state-change, stop, and failure events.
- Require explicit budgets and stop reasons for cyclic execution.
- Supply an in-memory reference executor without framework dependencies.

## 0.3 — Evidence and replay

Status: planned.

Acceptance:

- Persist deterministic trace fixtures.
- Replay routing decisions without invoking models or tools.
- Attach evidence requirements to terminal outcomes.
- Render a trace against the declared topology.

## 0.4 — Framework adapters

Status: planned.

Acceptance:

- Publish an adapter conformance suite.
- Implement at least two independent runtime mappings.
- Document semantic gaps instead of silently weakening GraphSpec.

## 0.5 — Evaluation lab

Status: planned.

Acceptance:

- Measure task success, cost, latency, recovery time, and constraint violations.
- Compare organizations using common tasks and fixed budgets.
- Preserve raw traces and configuration for reproduction.

## 0.6 — Adaptive handoff

Status: planned.

Acceptance:

- Define versioned topology diffs and immutable mutation history.
- Validate mutations before activation.
- Require policy decisions and rollback metadata.
- Integrate with emergence engineering without moving goal authority into the
  graph layer.
