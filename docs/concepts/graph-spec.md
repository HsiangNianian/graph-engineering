# GraphSpec

GraphSpec is the framework-neutral intermediate representation of an explicit
organization of loops.

## Contract

A valid document declares:

1. one or more typed nodes;
2. a shared-state schema;
3. every permitted directed transition;
4. at least one entrypoint;
5. zero or more terminals;
6. stable condition identifiers for conditional routes.

The model validates references, not business truth. A predicate such as
<code>review_needs_revision</code> remains the runtime adapter's responsibility.

## Invariants

- Node IDs are unique and stable within a version.
- Entry, terminal, and edge references resolve to declared nodes.
- Every node read and write resolves to a declared shared-state field.
- Conditional edges have a non-empty predicate identifier.
- Unconditional transitions do not smuggle in conditions.
- Exact duplicate routes are rejected.
- Cycles are accepted.

## Warnings

The semantic inspector warns about unreachable nodes, undeclared dead ends,
missing terminals, and terminals with outgoing routes. It reports cycles as
information, because a cycle is an organizational choice rather than a schema
error.

## Runtime obligations

A conforming future runtime adapter must define predicate resolution, state
merge semantics, node execution, budgets, cancellation, stop reasons, evidence,
and event emission. Those behaviors are deliberately absent from the data
contract.
