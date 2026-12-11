# Pitfalls

The mistakes that most often weaken or invalidate an architecture argument, grouped by step, each with its fix.

---

## Quality Attributes

**Use when**: Choosing or justifying attributes.

| Pitfall | Why it is wrong | Fix |
|---|---|---|
| Attribute with no scenario or no evidence in the requirements | "Any imprecision drags down the rest" | Quote the requirements and write a 6-part scenario with a range |
| Justifying "there are peaks, so performance" in one line | You imagined it instead of presenting it | Fact -> theory -> conclusion plus a scenario |
| Choosing every attribute, or ones the requirements don't push | Attributes compete; only one or two dominate | Keep one or two and list the rejected ones in a line |
| Treating a constraint as an attribute ("migrate to the cloud", "run in Chrome") | Constraints leave no freedom; they are not measurable qualities | Put it under constraints |
| Availability justified by third-party outages | You don't control them; "harder to justify" | Justify with your own outages, or treat third parties under integrability or retry |
| Availability justified by planned deploy downtime | Planned downtime is not availability | That is deployability (or modifiability if the cause is a change) |
| Writing "performance/scalability" | Concurrent peaks are performance in the book's taxonomy | Name one |
| Proposing "scale up and down at peaks" as a performance solution | That is scalability; valid only if well argued | Use performance tactics (concurrency, copies of computation) |
| Scenario mixing attributes ("the provider stays available") | That is availability, about something you don't control | Phrase the response in the attribute's own terms ("payment fully processed") |
| Entering environment and measure inconsistently | Development measures are time or cost; runtime ones are latency or throughput | Align the measure with the environment |

---

## Style

**Use when**: Choosing the style or the alternative.

| Pitfall | Why it is wrong | Fix |
|---|---|---|
| Crediting service-based with fault isolation or independent deploy while it shares a database | The shared database couples failures and deployments | State the cost explicitly |
| Not keeping the pros and cons of the chosen style | You will need them for the ADRs and the alternative | Write them in Step 3 |
| Ignoring the constraints (team size, "no unnecessary complexity") | The style must fit the organisation too | Run constraints after attributes |
| Proposing as the alternative a style you discarded | "It can't be what you just dropped" | Pick a style that is distinct and not discarded |
| Choosing microservices for a small team | Microservices need CI/CD, observability and operations capacity | Prefer service-based or a modular monolith |

---

## ADRs

**Use when**: Writing decisions.

| Pitfall | Why it is wrong | Fix |
|---|---|---|
| "Happy little story" ADR with no (-) | Trade-offs "are checked and pay well"; this is where most designs fall down | Always write a real cost |
| Design or low-level decision ("use Node.js", "use Strategy", "use Rabbit") | Not architectural: it changes no structure | Start from the attribute, pick a tactic, derive the structural decision |
| A decision unrelated to the chosen attributes and style | It doesn't belong to this case | Only decide what the requirements push |
| Technology inside the decision | The technology goes in the tactic-to-technology mapping | Write "message queue", not "RabbitMQ" |

---

## Tactics

**Use when**: Selecting tactics or mapping technologies.

| Pitfall | Why it is wrong | Fix |
|---|---|---|
| Answering a technology ("RabbitMQ") where a tactic is expected | "The tactic cannot be invented, nor can it be a technology" | Performance -> Manage resources -> Introduce concurrency, *then* RabbitMQ |
| Answering a pattern (Pub/Sub, Gatekeeper, CQRS, Circuit Breaker, ESB, federated identity) as a tactic | Patterns package tactics | Pub/Sub -> Use an intermediary; Gatekeeper -> Authenticate actors |
| A loose tactic with no attribute and category | Without all three levels the reader cannot tell why the tactic fits or which attribute it serves | Always write the three levels |
| Confusing the category with the tactic | "Manage resources" is the category | Name the leaf: introduce concurrency, multiple copies of data... |
| Caching without saying what or why | A cache implements multiple copies of data only for frequent, key-identifiable data | Say what is cached, the TTL and what is never cached |
| Retry as performance | Retry is availability (preparation and repair) | Move it to availability |
| JWT as a tactic, or "JWT encrypts" | JWT is a tool for authorize; its signature verifies integrity, it does not encrypt | Security -> Resist attacks -> Authorize actors -> JWT |
| "OAuth authenticates" | OAuth 2.0 is authorization; OIDC is identity | Authenticate -> OIDC; authorize -> OAuth/JWT |
| PM2 as autoscaling or performance only | PM2 cluster gives copies of computation (performance) and active redundancy (availability); it does not autoscale; services must be stateless | State both tactics and the stateless condition |
| K6 as a tactic | K6 measures performance | Use it to verify the scenario measure |

---

## View and Diagram

**Use when**: Drawing the architecture.

| Pitfall | Why it is wrong | Fix |
|---|---|---|
| Plain circle instead of the component symbol; no interfaces, ports or protocol | The notation is the content | Component symbol plus stereotype, domain interfaces, ports with protocol |
| Diagram inconsistent with the decisions (you named a queue and it isn't drawn) | The diagram "must be coherent" | Tick every ADR and tactic element on the drawing |
| View without stakeholders | In Views and Beyond a view includes who it is for | Name the view and its audience |
| Mixing views (layers and execution flow), or Layers without the direction of use | Each view answers one concern | One view per diagram; show "allowed to use" direction |
| UML port confused with OS port (8080, 5672) | A UML port is a boundary interaction point | Put the protocol in the port stereotype |
| Sequence or class diagrams for the architectural view | Not the architectural level | Use component-and-connector, module or deployment views |
| Leaving the diagram to the end | It is the heaviest, most detailed artefact | Budget the most time for it |

---

## Process

**Use when**: Planning the work.

| Pitfall | Fix |
|---|---|
| Copying the pattern of previous designs without reading the requirements ("don't get coupled to that") | Read everything; derive each decision from facts |
| Not stating assumptions, mixing sections, incomplete diagrams | Numbered assumptions, separate sections, complete diagrams |
| Getting stuck on one step | Leave the minimum defensible answer and move on, then come back |
