# Graph Engineering

Framework-neutral specifications and validation for the explicit organization
of agent loops.

> Status: experimental foundation, version 0.1.0. The data model, validator,
> CLI, and OpenAI Responses adapter are usable. A production graph runtime is
> intentionally not included yet.

## Definition

**Graph engineering is the design, validation, observation, and evolution of
explicit organizations of loops.**

A loop is a unit that can observe state, act, evaluate evidence, and decide
whether to continue or stop. A graph makes the relationships among those loops
explicit:

- typed participants such as agents, tools, humans, routers, and subgraphs;
- directed transitions and named runtime conditions;
- a shared-state contract with declared reads and writes;
- entrypoints, terminal paths, handoffs, and failure boundaries.

This repository uses graph in the workflow and control-flow sense. It is **not**
a knowledge graph library, a GraphRAG implementation, a vector retrieval
system, or a general-purpose graph database.

## Static structure is not static execution

A declared graph can contain conditional routes and cycles. Its structure says
which transitions are permitted; the runtime decides which permitted path is
active for the current state.

| Concern | Meaning here |
| --- | --- |
| Static structure | The reviewed set of nodes, edges, state fields, and authority boundaries |
| Dynamic routing | Runtime selection among declared conditional edges |
| Looping | Re-entering a declared node or cycle until a runtime stop policy fires |
| Dynamic topology | Adding, removing, or rewiring structure itself during execution |

GraphSpec covers the first three without requiring a directed acyclic graph.
Dynamic topology belongs to emergence engineering and should operate through
explicit mutation policies, audit trails, and rollback.

## Why this repository exists

Agent frameworks can make execution convenient while leaving the organization
implicit in framework classes, prompt prose, or coordinator code. GraphSpec
provides a small, portable contract that can be reviewed before a runtime is
chosen and inspected after a model proposes a workflow.

The initial release focuses on three questions:

1. Is every node, route, entrypoint, terminal, and state dependency valid?
2. Can a cyclic or conditional organization be represented without pretending
   it is a DAG?
3. Can a natural-language intent produce the same validated contract through
   the OpenAI Responses API?

## Scope

Included now:

- strict Pydantic models for typed nodes, edges, and shared state;
- reference validation for endpoints, entrypoints, terminals, and state fields;
- semantic inspection for reachability, undeclared dead ends, ambiguous
  terminals, and cycles;
- JSON serialization independent of LangGraph, AutoGen, or another runtime;
- a CLI for validation and LLM-assisted GraphSpec generation;
- environment-backed OpenAI configuration through pydantic-settings.

Planned:

- a runtime adapter protocol and execution-event contract;
- trace replay, graph visualization, and evidence-aware exit semantics;
- adapters for selected orchestration frameworks;
- evaluation suites for reliability, cost, latency, and recovery;
- versioned graph diffs and policy-governed topology mutation handoffs.

## Non-goals

This project does not:

- implement prompts, retrieval, memory, sandboxes, or tool permissions;
- execute arbitrary node code in version 0.1;
- treat an LLM-generated graph as approved or safe by default;
- infer human values, success criteria, or authority from vague intent;
- mutate production topology without an external policy and audit layer;
- claim that every multi-agent task should use multiple agents.

## Boundary with the six neighboring layers

Graph engineering is one layer in a larger agent engineering stack. The
boundaries are deliberate.

| Neighbor | Owns | Graph Engineering owns |
| --- | --- | --- |
| Prompt Engineering | Instructions and examples that shape one model call | Which loop or node receives that call and where its result flows |
| Context Engineering | What a node sees, remembers, retrieves, and forgets | The shared-state fields a node may read or write |
| Harness Engineering | Tools, permissions, sandboxing, checkpoints, retries, and audit | The organizational boundary that invokes a harnessed participant |
| Loop Engineering | Observe-act-verify-recover-stop behavior inside one loop | Coordination and handoff among multiple loops |
| Intent Engineering | Human goals, constraints, trade-offs, authority, and success evidence | An executable organization that operationalizes an accepted intent contract |
| Emergence Engineering | Policy-bounded spawning, pruning, role negotiation, and topology change | The explicit current topology, invariants, and validation substrate being changed |

Prompt, context, harness, and loop sit below or inside graph execution. Intent
constrains it from above. Emergence may adapt it from the side, but should never
bypass intent or harness authority.

## Quickstart

Requirements:

- Python 3.12 or newer
- uv

Install the locked development environment:

~~~console
uv sync
~~~

Validate the included cyclic review workflow:

~~~console
uv run graph-engineering validate examples/review-loop.json
~~~

Expected shape of the output:

~~~text
Valid GraphSpec 'review-loop': 5 nodes, 5 edges.
INFO cycles-present: Cycles are allowed and require runtime budgets or stop conditions. [implementer, reviewer, router]
~~~

The validator returns zero when the document is structurally valid. Add
<code>--strict</code> when semantic warnings should also fail CI, or
<code>--json</code> for machine-readable output.

### Generate a proposal with OpenAI

Copy the local configuration template and add a real API key:

~~~console
cp .env.example .env
~~~

If the model is served through an OpenAI-compatible gateway, set the exact
<code>OPENAI_BASEURL</code> variable in <code>.env</code>. The endpoint must
implement the Responses API, including structured output parsing. Leave it
unset or blank to retain the OpenAI SDK default endpoint.

Then generate a validated proposal:

~~~console
uv run graph-engineering generate \
  "Ship a small, reviewed change to an unfamiliar repository" \
  --constraint "A human must approve publication" \
  --output proposed-graph.json
~~~

Generation uses the OpenAI **Responses API** with Pydantic structured output.
The result is a proposal, not an authorization decision. Validate and review it
before connecting it to a runtime.

### Use the domain model from Python

~~~python
from graph_engineering import GraphSpec, inspect_graph

graph = GraphSpec.from_json(open("examples/review-loop.json", encoding="utf-8").read())
report = inspect_graph(graph)

print(graph.name)
print(report.is_valid)
for issue in report.issues:
    print(issue.severity, issue.code, issue.nodes)
~~~

## Configuration

Settings are read from process environment variables first and a local
<code>.env</code> file second.

| Variable | Required | Default | Purpose |
| --- | --- | --- | --- |
| <code>OPENAI_API_KEY</code> | Only for generation | none | Authenticates the OpenAI client |
| <code>OPENAI_MODEL</code> | No | <code>gpt-5.6</code> | Model used by the Responses API adapter |
| <code>OPENAI_BASEURL</code> | No | OpenAI SDK default | Overrides the Responses API base URL for a compatible endpoint |

Validation is fully local and never requires credentials. The API key is stored
as a Pydantic SecretStr and is only required when the OpenAI client is created.
An empty or whitespace-only <code>OPENAI_BASEURL</code> is treated as unset, so
the adapter does not override the SDK endpoint. The <code>.env</code> file is
ignored by Git.

## GraphSpec semantics

### Nodes

Every node has a stable identifier, one portable kind, a description, and
declared shared-state reads and writes. A small configuration map can carry
adapter hints, but it must not contain secrets or executable code.

Supported kinds are agent, tool, human, router, subgraph, and terminal. These
are organizational roles, not framework base classes.

### Edges

A transition edge is unconditional. A conditional edge names a symbolic
predicate that a runtime adapter must resolve. Conditions are names rather than
embedded code so that specifications remain portable and reviewable.

Parallel routes are permitted when their condition or priority differs. Exact
duplicate routes are rejected.

### Shared state

Every read or write must refer to a declared field. GraphSpec records the
contract and ownership surface; it does not prescribe a storage engine,
serialization protocol, reducer, or context-window strategy.

### Cycles and stopping

Cycles are valid. The semantic inspector reports them as informational because
every runtime still needs a budget, terminal condition, or external stop
policy. GraphSpec does not equate graph with DAG.

### Structural validation versus semantic inspection

Construction rejects contradictions such as unknown endpoints, duplicate node
IDs, undeclared state access, and malformed conditional edges. Inspection keeps
reviewable concerns such as unreachable nodes or missing terminals as warnings.
This distinction lets experimental graphs remain representable without hiding
risk.

## Architecture

~~~text
Natural-language intent
        |
        v
OpenAI Responses adapter ---- optional, proposal only
        |
        v
GraphSpec (Pydantic) -------- framework-neutral contract
        |
        +---- structural validation: references and invariants
        |
        +---- semantic inspection: reachability, exits, cycles
        |
        v
Runtime adapter ------------- planned execution boundary
        |
        v
Events, evidence, traces ---- planned evaluation boundary
~~~

The domain package has no dependency on a graph runtime. Integrations should
translate GraphSpec at the edge rather than importing framework types into the
model.

## Repository tree

~~~text
.
├── adapters/                     # Runtime-integration design notes and future adapters
├── docs/
│   ├── concepts/                 # Definitions and GraphSpec semantics
│   └── roadmap/                  # Milestones and acceptance criteria
├── evals/                        # Evaluation fixtures and scoring plans
├── examples/                     # Reviewable GraphSpec documents
├── experiments/                  # Reproducible research questions
├── src/graph_engineering/
│   ├── adapters/
│   │   └── openai_responses.py   # Intent-to-GraphSpec proposal adapter
│   ├── cli.py                    # validate and generate commands
│   ├── config.py                 # .env-backed settings
│   ├── models.py                 # Framework-neutral domain contract
│   └── validation.py             # Semantic graph inspection
└── tests/                        # Domain, CLI, settings, and adapter tests
~~~

Every roadmap directory contains a README so the intended structure remains in
Git before implementation files arrive.

## Development

~~~console
uv sync
uv run ruff format .
uv run ruff check .
uv run pytest
~~~

To inspect the console surface:

~~~console
uv run graph-engineering --help
uv run graph-engineering validate examples/review-loop.json --json
~~~

## Roadmap

| Milestone | Outcome | Status |
| --- | --- | --- |
| 0.1 — Contract foundation | GraphSpec, structural validation, semantic inspection, CLI, OpenAI proposal adapter | Implemented |
| 0.2 — Runtime boundary | Framework-neutral node executor and event protocol with budgets and stop reasons | Planned |
| 0.3 — Evidence and replay | Durable traces, replay fixtures, exit evidence, and graph visualization | Planned |
| 0.4 — Framework adapters | Compatibility adapters proven against the same conformance suite | Planned |
| 0.5 — Evaluation lab | Reliability, cost, latency, recovery, and topology comparison benchmarks | Planned |
| 0.6 — Adaptive handoff | Versioned mutations and policy checks for emergence-engineering integrations | Planned |

Detailed acceptance criteria live in
[docs/roadmap/README.md](docs/roadmap/README.md).

## Security and governance

A graph specification is not a permission grant. Runtime adapters must enforce
tool permissions, data boundaries, budgets, and human approvals in the harness.
Never place secrets in node configuration or generated documents. Treat model
output as untrusted input even when it passes the JSON schema.

## License

MIT. See [LICENSE](LICENSE).
