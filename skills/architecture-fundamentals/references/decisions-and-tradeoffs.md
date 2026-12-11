# Architectural Decisions and Trade-offs

What makes a decision architectural (and not design or tooling), why every decision is a trade-off, and how to record the reasoning. Use this file when you are about to commit to a structural choice and need to state what you gain, what you give up, and where that reasoning is documented. The full ADR format and catalog live in the architecture-decision-records skill.

## 1. What an architectural decision is

**Use when**: you need to tell whether a choice deserves an ADR or is a design or technology choice.

### 1.1 Definition

An architectural decision (decisión de arquitectura):

> Is strategic, normally implies trade-offs involving different quality attributes, impacts one or more structures, and impacts the selection of technologies.

A complementary formulation: architectural decisions affect structures, components and their relations, and through them the quality attributes. Design decisions (decisiones de diseño) address functionality and the internal responsibilities of components.

Technology is a consequence of the structural decision. "I will use Node.js" as a stand-alone decision is still a tool choice.

Typical questions that justify an ADR: "Why did you build a modular monolith?" or "Why did you make it service-oriented?"

### 1.2 Architectural, design or tool: classification table

| Candidate decision | Kind | Why |
|---|---|---|
| Message queue with workers to absorb peaks | Architectural | Changes structure (new components and connectors) and favors an attribute (performance) at a cost (temporal consistency) |
| Modular monolith versus service-based | Architectural | Choice of style; impacts every structure |
| One adapter component per external system | Architectural | New components that reduce syntactic and semantic distance (integrability) |
| Restrict dependencies between services | Architectural | Changes which element may use which (modifiability) |
| "We will use Node.js" | Tool | Technology, chosen as a consequence of structure |
| "We will use the Strategy pattern" | Design | Allocation of responsibilities inside a component |
| "We will use RabbitMQ" | Tool | Implements a queue decision; goes in the technology mapping, not in the decision |

### 1.3 Decision test (procedure)

1. Does it change elements or relations in at least one structure (modules, C&C, allocation)? If not, it is design or tooling.
2. Can you name the quality attribute it favors and, as a chain, the category and tactic? (attribute, then category, then tactic, then technology).
3. Can you name at least one real cost ((-) consequence), ideally on another attribute? If not, you have not found the trade-off yet.
4. Is it traceable to a fact in the requirements? If the requirements do not push it, do not add it (for example, adding federated authentication when nothing in the case calls for it is a mistake).
5. If all four hold, record it as an ADR.

## 2. Everything is a trade-off

**Use when**: you are justifying a choice, comparing options, or reviewing a proposal that claims to have no downside.

### 2.1 The first law of software architecture

> "Everything in software architecture is a trade-off." (Ford and Richards, *Fundamentals of Software Architecture*)

In plain terms: "Whenever you do something it is a trade-off. You will always have to give something up."

Corollary 1:

> "If an architect thinks they have discovered something that isn't a trade-off, more likely they just haven't identified the trade-off yet."

### 2.2 Consequences for practice

- There are no absolute solutions and no "holy word". Neither the book nor an authority figure counts as an argument: "It is enough that you argue it. Here we talk about trade-offs, not absolute things."
- Every decision and every tactic carries its (+) and (-). An ADR without a (-) is a "happy little story" (cuentito feliz); a well-argued trade-off is what gives a decision its value.
- "Because yes" is not valid: you must say what you gain and what you give up.
- There is no "wrong" decision if it satisfies the ADR format and is argued with theory: "There will be no decisions that are wrong."

### 2.3 Short blankets: favor one or two top attributes

"Short blankets" (sábanas cortas): pulling the blanket toward one attribute uncovers others.

- Something super-performant can work against modifiability.
- Something super-secure can be less usable.

Therefore you favor one or two "top" attributes, not all of them, and you declare what you sacrifice.

| Favoring | Often hurts | Example from the sources |
|---|---|---|
| Performance | Modifiability | An inventory monolith "extremely optimized in resource usage" |
| Security | Modifiability | A payment integration with embedded calls, built by a certified team |
| Performance (queue) | Consistency | "It gave me 200, but it is not there yet" |
| Modifiability (indirection) | Performance | Reducing coupling adds intermediaries and latency |
| Security | Usability | "Something super-secure can be less usable" |

The first two rows are one reading of a problem statement; other readings are possible.

## 3. Worked trade-offs

**Use when**: you need concrete (+)/(-) pairs to write a decision or to evaluate an alternative.

These come from the Agrotrack worked case (an agricultural traceability platform with harvest peaks and heterogeneous external systems). They illustrate "what you gain and what you give up".

| Decision | Chain (attribute, category, tactic) | (+) | (-) |
|---|---|---|---|
| Tailor interface: one adapter per external system | Integrability (Integrabilidad), Adapt (Adaptar), Tailor interface | Integration complexity stays outside, in an intermediary, without touching either system; reduces syntactic and semantic distance | New component; one interface per integration; extra point of failure |
| Message queue with workers | Performance, Manage resources (Manejar / gestionar recursos), Introduce concurrency (Introducir concurrencia) | Less load at the peak; the system "can take" an enormous number of events | Temporal consistency ("it gave me 200, but it is not there yet"); complexity; queue and workers must be monitored |
| Reduce coupling (restrict dependencies) | Modifiability (Modificabilidad), Reduce coupling (Reducir acoplamiento), Restrict dependencies (Restringir dependencias) | Evolution without chain-reaction impact; changes stay bounded | More complex solution; possible point of failure; possibly worse performance |

More pairs:

| Decision | (+) | (-) |
|---|---|---|
| Load balancer with several instances (Maintain multiple copies of computation) | Capacity grows by instances; if one falls the balancer uses the others | Service must be stateless; the database becomes the bottleneck; the balancer must itself be redundant; PM2 does not autoscale |
| Cache (Maintain multiple copies of data) | Avoids hitting the database on every query | Stale data: invalidate and set a short TTL; critical data is validated against the database, never the cache |
| Gatekeeper with JWT or OIDC (Authenticate actors) | A single entry point centralizes authentication and exposure | Single point of failure and possible bottleneck; mitigated with compute copies |
| Retry with dead-letter queue | Transient faults recover by themselves; failed messages are not deleted and can be reprocessed | A poison message retried forever consumes CPU (limit retries); requires idempotency |
| CQRS on one part of the system | Read and write scale and are optimized separately | Eventual consistency and more complexity; a replica is not CQRS; not applied to the whole system |

The complete catalog with "what to draw" and technology mapping is in [skill-architecture-decision-records://references/decision-catalog.md](skill-architecture-decision-records://references/decision-catalog.md).

## 4. Documenting decisions

**Use when**: you have made a decision and need to record it so the "why" survives.

### 4.1 Why document

- "Because yes" is not valid here; without an ADR there is no way to transmit the "why".
- An Architecture Decision Record (ADR, registro de decisión de arquitectura) is evidence of analysis, argument and trade-off.

### 4.2 Where

| Framework | Where the decision lives |
|---|---|
| General practice | An ADR per decision |
| Views and Beyond (V&B) | The Rationale section ("Fundamentos o justificación / Design Rationale") of the view the decision affects |

Which view holds the rationale depends on the attribute. By established practice: performance decisions in C&C and deployment; availability in C&C and allocation (deployment); modifiability in the module uses view.

### 4.3 Fields

An ADR carries: title, status, context, decision (stated as attribute, category, tactic, and what changes in components and relations), purpose ("para qué"), considered options, and consequences with trade-offs (+/-).

Considered alternatives are not optional. Each ADR carries one line with the options considered ("between this and this and this, we will consider this"); you do not need a separate rejected ADR for each. Status is "approved".

### 4.4 Template

```text
ADR-N . <verb + architectural decision>
Status: approved
Context: <fact from the requirements that forces a decision>
Decision: <Attribute> -> <Category> -> <Tactic>: <what changes in components and relations>
Considered alternatives: between <A>, <B> and <C>, we choose <X> because <reason in one line>
Consequences:
  (+) <gain on the attribute, tied to the case>
  (-) <real cost: complexity, consistency, point of failure, ...>
```

Rules: the decision is architectural (structures, components, relations); the technology goes in the technology mapping step, not in the decision. The (-) is never cut.

### 4.5 Example

```text
ADR-2 . Take events that tolerate delay off the main path with a message queue and workers
Status: approved
Context: during harvest peaks, the requirements separate events that "must be recorded
  consistently and auditably" (lot reception, certificate issuance) from sensor readings
  that "can tolerate some delay or reprocessing".
Decision: Performance -> Manage resources -> Introduce concurrency: delay-tolerant events
  are enqueued and a worker processes them on the other side of the queue; critical
  events keep the consistent, auditable path.
Considered alternatives: between processing everything inline, scaling the whole service
  and enqueuing only what can be deferred, we enqueue only what can be deferred because
  the harvest sets the volume and none of it needs real time. Accepted variant:
  Control resource demand -> Prioritize events / Limit event response.
Consequences:
  (+) The system can absorb an enormous number of events.
  (-) Temporal consistency ("it gave me 200, but it is not there yet").
  (-) More complexity; queue and workers must be monitored.
```

More examples: [skill-architecture-decision-records://references/adr-examples.md](skill-architecture-decision-records://references/adr-examples.md).

## 5. From attribute to technology: the decision chain

**Use when**: you are writing a decision or a tactic and must avoid naming a tool or a pattern where a tactic is expected.

Always reason in this order:

```text
Quality attribute -> Category (and subcategory) -> Tactic -> (Pattern) -> Technology
Example: Performance -> Manage resources -> Introduce concurrency -> (competing consumers) -> RabbitMQ or Bull
```

| Level | Definition | Examples |
|---|---|---|
| Style (estilo) | A family of architectures with common characteristics | Layers, monolith, modular monolith, service-based, SOA, microservices |
| Pattern (patrón) | A recipe that combines one or several tactics plus a design principle and affects several attributes | Pipes and Filters, Pub/Sub, CQRS, Gatekeeper, Circuit Breaker, ESB, federated identity |
| Tactic (táctica) | The most specific step, inside a category of an attribute; technology-agnostic | Defer binding, introduce concurrency, tailor interface |
| Technology (tecnología) | The last level: a tool | RabbitMQ, Bull, Redis, PM2, NGINX, JWT, OAuth, Docker |

Reading rules: Gatekeeper, Pub/Sub, CQRS and Circuit Breaker are patterns; JWT, OAuth, RabbitMQ, Bull, PM2 and Redis are technologies. "RabbitMQ would not be a tactic."

Tactic trees are in [skill-architecture-quality-attributes://references/tactics-overview.md](skill-architecture-quality-attributes://references/tactics-overview.md); technology mapping in [skill-architecture-styles-patterns://references/technologies.md](skill-architecture-styles-patterns://references/technologies.md).

## 6. Pitfalls

**Use when**: reviewing decisions before they are recorded or presented.

| Pitfall | Correction |
|---|---|
| A design or low-level ADR ("use Node, Strategy, Rabbit") | Record only decisions that change structure and trade attributes |
| A "happy little story" ADR without (-) | Every decision has a real cost; name it |
| A loose tactic without attribute and category | Write the full chain: attribute, category, tactic |
| A pattern or tool given as the tactic (Pub/Sub, Gatekeeper, CQRS, JWT, RabbitMQ) | Name the tactic first, then the pattern, then the tool |
| A decision unrelated to the chosen attributes and style | Each ADR comes from a top attribute or the chosen style and is tied to a fact in the requirements |
| Confusing the category "manage resources" with the tactic "introduce concurrency" | "Manage resources" is the performance category; "manage resources" is also a separate integrability tactic under Coordinate |
| Calling a decision "costly to reverse" as its definition | Some sources use that phrasing; this guide defines it by being strategic, trading attributes and impacting structures. "Costly to reverse" is [BEYOND THIS GUIDE] |
| Choosing all attributes | One or two top attributes; declare what is sacrificed |

## 7. Self-check

**Use when**: you want to confirm you can classify, justify and document decisions without notes.

1. **State the first law of architecture and two consequences.**
   "Everything in software architecture is a trade-off" (Ford and Richards). No absolute solutions or "holy word"; you must argue and document what you gain and give up (hence the ADR). An ADR without (-) is a "happy little story".

2. **What is an architectural decision, and which of these are not: (a) message queue with workers, (b) "I will use Node.js", (c) "I will use Strategy"?**
   A strategic decision that implies trade-offs among quality attributes and impacts one or more structures (components and relations). (a) is architectural: it changes the structure and favors an attribute. (b) and (c) are tool and design decisions; they do not qualify as architectural ADRs.

3. **Explain "short blankets" with an example and what you do in a project.**
   An attribute that pulls harder takes part of the others: super-performant can hurt modifiability; super-secure can be less usable. Pick one or two top attributes and declare what is sacrificed.

4. **Where are architectural decisions documented in Views and Beyond and in general practice?**
   In V&B, in the Rationale section ("Fundamentos o justificación"). In general, in ADRs (context, decision, consequences and trade-offs).

5. **Which fields does an ADR have?**
   Title, status (approved), context, decision as attribute, category, tactic and its structural effect, purpose, one line of considered options, and consequences (+/-).

6. **What do you gain and lose with a tailor interface adapter?**
   (+) Integration complexity stays in an intermediary without changing either system; reduces syntactic and semantic distance. (-) A new component, one interface per integration, an extra point of failure.

7. **What does a message queue cost you?**
   Temporal consistency ("it gave me 200, but it is not there yet"), more complexity, and the need to monitor the queue and workers.

8. **Why is "because the book says so" not a valid justification?**
   There are no absolute truths in architecture; authority is not an argument. You must argue from the facts of the requirements and the theory, stating the trade-off.
