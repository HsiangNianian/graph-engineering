# Graph Engineering

A research and learning repository for making multi-agent organization explicit,
portable, and testable.

Graph engineering studies how agent loops are connected, how work moves between
them, what state they share, and where coordination should stop.

> **Status:** experimental foundation, version 0.1.0. GraphSpec, validation, the
> CLI, and the OpenAI Responses adapter work today. There is no graph execution
> runtime yet.

The code is an **executable research/reference prototype**. It turns the
repository's definitions into inspectable models, examples, tests, and commands.
It is not presented as a production orchestration framework.

## Why this repository exists

Agent frameworks make workflows runnable, but their organization may remain
hidden in coordinator code, prompt prose, or framework-specific classes.

This repository separates the organization from its runtime. GraphSpec gives
learners a concrete model and gives researchers a small intermediate
representation for experiments across runtimes.

## Who this is for

- **Agent newcomers** who want a precise mental model after learning prompts,
  tools, and single-agent loops.
- **Agent builders** who need a reviewable workflow contract without choosing a
  framework first.
- **Framework and platform developers** who want a portable target for adapters,
  traces, validators, and conformance tests.
- **Researchers** studying routing, cyclic coordination, state ownership,
  termination, and adaptive multi-agent organization.

You do not need prior graph theory beyond nodes and directed edges. Python and
basic agent concepts are enough for the learning path.

## Choose a path

### Learn

1. Read [What graph engineering means](#what-graph-engineering-means).
2. Compare [static structure and dynamic routing](#static-structure-is-not-static-execution).
3. Inspect [the cyclic review example](examples/review-loop.json).
4. Run the validator, then read the reported cycle.
5. Continue with the [GraphSpec concept note](docs/concepts/graph-spec.md).

This path builds vocabulary from a runnable artifact. It does not require an API
key or an orchestration framework.

### Build

1. Install the locked environment with <code>uv sync</code>.
2. Model an organization as GraphSpec JSON or Pydantic objects.
3. Validate references and inspect lifecycle warnings.
4. Translate the contract at your runtime boundary.
5. Keep execution permissions and stop policies outside the specification.

The current package helps define and inspect a graph. Runtime execution,
framework adapters, durable events, and replay are roadmap work.

### Research

1. Start from one question in [Open research questions](#open-research-questions).
2. Pin a GraphSpec, models, tools, budgets, inputs, and scoring policy.
3. Put the hypothesis and protocol under <code>experiments/</code>.
4. Put tasks, fixtures, scorers, and raw trace conventions under
   <code>evals/</code>.
5. Compare organizations, not just model outputs.

The experiment and evaluation directories currently define contribution
conventions. No benchmark result is claimed in version 0.1.0.

## What graph engineering means

**Graph engineering is the design, validation, observation, and evolution of
explicit organizations of loops.**

A loop can observe state, act, evaluate evidence, and decide whether to continue
or stop. A graph exposes the relationships among multiple loops.

GraphSpec makes four things explicit:

- typed participants such as agents, tools, humans, routers, and subgraphs;
- directed transitions and stable names for runtime conditions;
- shared-state fields with declared readers and writers;
- entrypoints, terminal nodes, and handoffs expressed as edges.

Failure handling and authority boundaries belong to planned runtime contracts and Harness
integration. They are not fields in the current GraphSpec schema.

Here, graph means workflow and control flow. This is **not** a knowledge graph
library, GraphRAG implementation, vector retrieval system, or graph database.

## Static structure is not static execution

A declared graph lists permitted relationships. A runtime may choose different
permitted paths as state changes, so a reviewed structure can still produce
dynamic execution.

| Concern | Meaning here |
| --- | --- |
| Static structure | Reviewed nodes, edges, state fields, entrypoints, and terminals |
| Dynamic routing | Runtime selection among declared conditional edges |
| Looping | Re-entering declared nodes until a stop policy fires |
| Dynamic topology | Adding, removing, or rewiring structure during execution |

GraphSpec supports conditional routes and cycles. It does not require a directed
acyclic graph.

Dynamic topology belongs to emergence engineering. It should change GraphSpec
through explicit mutation policies, audit trails, validation, and rollback.

## Current implementation

Implemented in version 0.1.0:

- strict Pydantic models for typed nodes, edges, and shared state;
- validation of endpoints, entrypoints, terminals, and state references;
- inspection of reachability, undeclared dead ends, terminal ambiguity, and
  cycles;
- framework-neutral JSON serialization;
- a CLI for local validation and LLM-assisted GraphSpec generation;
- <code>.env</code> settings through pydantic-settings;
- structured proposals through the OpenAI Responses API.

Not implemented yet:

- node execution or predicate evaluation;
- step, time, or cost budgets for running cycles;
- execution events, traces, replay, or visualizations;
- production adapters for orchestration frameworks;
- topology mutation or self-organizing roles.

An LLM-generated GraphSpec is a proposal. Schema validity does not establish
safety, authority, goal alignment, or execution quality.

## Quickstart

Requirements:

- Python 3.12 or newer
- uv

Install the locked development environment:

~~~console
uv sync
~~~

Validate the included cyclic review organization:

~~~console
uv run graph-engineering validate examples/review-loop.json
~~~

Expected output:

~~~text
Valid GraphSpec 'review-loop': 5 nodes, 5 edges.
INFO cycles-present: Cycles are allowed and require runtime budgets or stop conditions. [implementer, reviewer, router]
~~~

The validator returns zero for a structurally valid document. Add
<code>--strict</code> to fail on semantic warnings, or <code>--json</code> for
a machine-readable report.

### Generate a GraphSpec proposal

Copy the local environment template and add a real API key:

~~~console
cp .env.example .env
~~~

Generate a structured proposal:

~~~console
uv run graph-engineering generate \
  "Ship a small, reviewed change to an unfamiliar repository" \
  --constraint "A human must approve publication" \
  --output proposed-graph.json
~~~

Generation uses Pydantic structured output through the OpenAI Responses API.
Review and validate the result before connecting it to any runtime.

For an OpenAI-compatible gateway, set the exact <code>OPENAI_BASEURL</code>
variable. The endpoint must implement the Responses API and structured output
parsing. Leave the variable unset or blank to keep the OpenAI SDK default.

### Use the Python model

~~~python
from graph_engineering import GraphSpec, inspect_graph

with open("examples/review-loop.json", encoding="utf-8") as source:
    graph = GraphSpec.from_json(source.read())

report = inspect_graph(graph)
print(graph.name, report.is_valid)

for issue in report.issues:
    print(issue.severity, issue.code, issue.nodes)
~~~

## Configuration

Settings read process environment variables first and a local <code>.env</code>
file second. Local validation needs no credentials.

| Variable | Required | Default | Purpose |
| --- | --- | --- | --- |
| <code>OPENAI_API_KEY</code> | Only for generation | none | Authenticates the OpenAI client |
| <code>OPENAI_MODEL</code> | No | <code>gpt-5.6</code> | Selects the model used for proposals |
| <code>OPENAI_BASEURL</code> | No | OpenAI SDK default | Selects a compatible Responses API root |

The key is stored as a Pydantic <code>SecretStr</code> and is required only when
the client is created. Blank <code>OPENAI_BASEURL</code> values become unset.
The <code>.env</code> file is ignored by Git.

## GraphSpec semantics

### Nodes

A node has a stable ID, a portable kind, a description, and declared state reads
and writes. Supported kinds are agent, tool, human, router, subgraph, and
terminal.

Node configuration may carry simple adapter hints. It must not contain secrets
or executable code.

### Edges

A transition edge is unconditional. A conditional edge names a symbolic
predicate that a runtime adapter must resolve.

Predicate names keep the specification portable and reviewable. Parallel routes
may differ by condition or priority; exact duplicates are rejected.

### Shared state

Every read or write must resolve to a declared field. GraphSpec records the
contract, but does not choose storage, serialization, reducers, or context
window policy.

### Cycles and stopping

Cycles are valid and reported as information. A future runtime must still impose
a budget, terminal condition, or external stop policy.

GraphSpec represents where a loop may continue. It does not decide when
continued work remains useful.

### Validation and inspection

Construction rejects contradictions such as unknown endpoints, duplicate node
IDs, undeclared state access, and malformed conditional edges.

Inspection preserves experimental graphs while surfacing concerns such as
unreachable nodes, missing terminals, and terminal nodes with outgoing routes.

## Boundary with neighboring layers

Graph engineering is one layer in a larger agent engineering stack.

| Neighbor | Owns | Graph Engineering owns |
| --- | --- | --- |
| Prompt Engineering | Instructions for one model call | Which loop receives the call and where output flows |
| Context Engineering | What a node sees, retrieves, remembers, and forgets | Declared shared-state access across nodes |
| Harness Engineering | Tools, permissions, sandboxing, recovery, and audit | The organizational boundary that invokes a participant |
| Loop Engineering | Observe, act, verify, recover, and stop within one loop | Coordination and handoff among loops |
| Intent Engineering | Goals, constraints, trade-offs, authority, and evidence | An organization for an accepted intent contract |
| Emergence Engineering | Policy-bounded role and topology change | The explicit topology and invariants being changed |

Prompt, context, harness, and loop live below or inside graph execution. Intent
constrains the graph. Emergence may adapt it, but must not bypass intent or
harness authority.

## Architecture

~~~text
Natural-language intent
        |
        v
OpenAI Responses adapter ---- optional proposal generator
        |
        v
GraphSpec (Pydantic) -------- framework-neutral contract
        |
        +---- structural validation: references and invariants
        |
        +---- semantic inspection: reachability, exits, cycles
        |
        v
Runtime boundary ------------ planned
        |
        v
Events, evidence, traces ---- planned
~~~

The domain package does not depend on a graph runtime. An integration should
translate GraphSpec at the edge instead of importing framework types into the
model.

## Open research questions

These questions are specific to the engineering of explicit agent
organizations. Each can be studied with competing GraphSpecs under fixed
models, tools, tasks, and budgets.

### 1. When is a topology causally useful?

How can an evaluation attribute improvement to an added node or edge rather than
extra tokens, retries, or model diversity? What is the smallest graph that
preserves outcome quality?

### 2. When does a cycle become oscillation?

Which observable signals separate productive revision from repeated failure?
Can stop policies bound cost without ending a loop just before useful
convergence?

### 3. How should parallel nodes share state?

What ownership, reducer, and provenance rules prevent lost updates or stale
decisions while keeping parallel execution useful? Which conflicts should force
a human or serial path?

### 4. What makes a graph portable across runtimes?

Which semantics must GraphSpec standardize so two adapters preserve routing,
state, termination, and evidence? Which runtime differences must remain visible
instead of being normalized away?

### 5. What evidence justifies changing topology?

Which trace signals warrant spawning, pruning, or rewiring nodes? How can a
system test a proposed mutation without causing role churn, reward hacking, or
loss of rollback state?

## Repository map

~~~text
.
├── adapters/                     # Runtime adapter obligations and future integrations
├── docs/
│   ├── concepts/                 # Definitions and GraphSpec semantics
│   └── roadmap/                  # Planned capabilities and acceptance criteria
├── evals/                        # Evaluation conventions; no published benchmark yet
├── examples/                     # Reviewable GraphSpec documents
├── experiments/                  # Experiment conventions; protocols planned
├── src/graph_engineering/
│   ├── adapters/
│   │   └── openai_responses.py   # Intent-to-GraphSpec proposal adapter
│   ├── cli.py                    # validate and generate commands
│   ├── config.py                 # Environment-backed settings
│   ├── models.py                 # Framework-neutral GraphSpec contract
│   └── validation.py             # Semantic inspection
└── tests/                        # Domain, CLI, settings, and adapter tests
~~~

The placeholder directories contain READMEs so proposed research surfaces and
their contribution contracts remain visible before implementations arrive.

## Development

~~~console
uv sync
uv run ruff format .
uv run ruff check .
uv run pytest
uv build
~~~

Inspect the CLI:

~~~console
uv run graph-engineering --help
uv run graph-engineering validate examples/review-loop.json --json
~~~

## Roadmap

| Milestone | Outcome | Status |
| --- | --- | --- |
| 0.1 — Contract foundation | GraphSpec, validation, CLI, and proposal adapter | Implemented |
| 0.2 — Runtime boundary | Node executors, predicates, events, budgets, and stop reasons | Planned |
| 0.3 — Evidence and replay | Durable traces, replay fixtures, and terminal evidence | Planned |
| 0.4 — Framework adapters | Multiple adapters against one conformance suite | Planned |
| 0.5 — Evaluation lab | Comparable reliability, cost, latency, and recovery studies | Planned |
| 0.6 — Adaptive handoff | Versioned, policy-checked topology mutations | Planned |

Detailed acceptance criteria live in
[docs/roadmap/README.md](docs/roadmap/README.md).

## Security and governance

A graph specification is not a permission grant. A runtime must enforce tool
permissions, data boundaries, budgets, and human approvals through its harness.

Never put secrets in node configuration or generated documents. Treat model
output as untrusted even when it passes the schema.

## License

MIT. See [LICENSE](LICENSE).
