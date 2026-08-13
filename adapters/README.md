# Runtime adapters

This directory is reserved for framework-facing integration packages and
conformance fixtures.

An adapter should translate GraphSpec into a runtime without changing the
domain model. It must document how it maps:

- node kinds and execution contracts;
- conditional predicate names;
- shared-state reads, writes, and reducers;
- entrypoints, terminals, loop budgets, and stop reasons;
- runtime events back into the common trace contract.

The OpenAI adapter in the Python package is different: it proposes GraphSpec
documents through the Responses API and does not execute them.

Candidate runtime adapters are intentionally deferred until the executor and
event protocols in milestone 0.2 are stable.
