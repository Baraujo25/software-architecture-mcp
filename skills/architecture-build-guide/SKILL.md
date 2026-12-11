---
name: architecture-build-guide
description: Step-by-step master guide to architect a software system from a requirements text, going from dominant quality attributes and 6-part scenarios to architectural style, tactics, ADRs with trade-offs, patterns and technologies, a UML component view, an alternative architecture and a final design review. Use when starting the design of a new system, when asked which non-functional attributes matter and which tactics achieve them, when writing ADRs, when choosing a style, or whenever you need the overall method and the order of the steps.
---

# Software Architecture Build Guide

The entry point of the guide. It gives you the full method, in order, for turning a requirements text into a justified architecture. Every step names its inputs, what you do, what you produce and how you know the step is done, and it links to the skill with the full detail.

## Overview

The method is built on Bass, Clements and Kazman's *Software Architecture in Practice* (SAP), *Views and Beyond*, and the common catalogue of architectural styles. Its core ideas:

- **Architecture is the set of structures needed to reason about a system**: elements, relations among them, and their properties. The measurable properties are the **quality attributes**.
- **Functional requirements do not determine the architecture**; they assign responsibilities (that is design). **Quality attributes define the structure** and are achieved with **tactics**, **patterns** and **styles**. **Constraints** are imposed facts that leave no freedom.
- **Everything is a trade-off.** You pick one or two dominant attributes ("short blankets": covering one uncovers another), you say what you give up, and you record it in an **ADR**.
- **The chain is mandatory**: quality attribute -> category -> tactic -> (pattern) -> technology. Never a loose tactic, and never a technology where a tactic belongs.
- **Argue every claim as fact -> theory -> conclusion**: a short quote from the requirements, the concept that connects it, and the decision tied to the case. "No hay que imaginárselo, hay que presentarlo": don't imagine it, present it.

## Quick Start

The ten steps, in order. Each step's output is the input of the next.

| # | Step | Output | Detail |
|---|------|--------|--------|
| 0 | Ground yourself in the vocabulary | Clear separation of functional requirement, quality attribute and constraint | [architecture-fundamentals](skill-architecture-fundamentals://SKILL.md) |
| 1 | Read the requirements actively | Phrases labelled A / R / ADR / T, plus written assumptions | [step-by-step-walkthrough.md](skill-architecture-build-guide://references/step-by-step-walkthrough.md) |
| 2 | Identify the 1-2 dominant quality attributes | Each attribute with fact -> theory -> conclusion and a 6-part scenario with a range | [attributes-and-scenarios.md](skill-architecture-quality-attributes://references/attributes-and-scenarios.md) |
| 3 | Choose an architectural style | One style, its pros and cons, and why the others were discarded | [styles.md](skill-architecture-styles-patterns://references/styles.md) |
| 4 | Select tactics from the attribute trees | Attribute -> category -> tactic chains, each tied to a fact of the case | [tactics-overview.md](skill-architecture-quality-attributes://references/tactics-overview.md) |
| 5 | Record the significant decisions as ADRs | About three ADRs, each with context, decision, alternatives, (+) and (-) | [adr-format.md](skill-architecture-decision-records://references/adr-format.md) |
| 6 | Map tactics to patterns and technologies | Tactic -> pattern -> technology table | [technologies.md](skill-architecture-styles-patterns://references/technologies.md) |
| 7 | Document a view (UML component diagram) | Named view + stakeholders + detailed UML + one sentence per attribute | [uml-component-diagram.md](skill-architecture-views-uml://references/uml-component-diagram.md) |
| 8 | Evaluate an alternative architecture | A different, coherent style with trade-offs per chosen attribute | [styles.md](skill-architecture-styles-patterns://references/styles.md) |
| 9 | Review the design | Checklist passed: coherence, trade-offs, notation | [review-checklist.md](skill-architecture-build-guide://references/review-checklist.md) |

## The Method in One Page

### Step 0 - Ground yourself in the vocabulary
- **Functional requirement**: what the system does; met or not met ("no hay punto medio": there is no middle ground). It assigns responsibilities.
- **Quality attribute**: a measurable or testable property that indicates how well the system satisfies its stakeholders. It is met by degree and defines the architecture.
- **Constraint (restricción)**: an imposed, non-negotiable fact ("must run in Chrome", "must be in Docker"). It leaves the architect no freedom.
- **Architectural vs design decision**: architectural decisions are strategic, trade attributes against each other and change structures, components and relations. "Use Node.js", "use Strategy", "use RabbitMQ" are design or tool decisions.

### Step 1 - Read the requirements actively
1. Read what is being asked first, then the requirements.
2. Underline clue phrases and label them in the margin: **A** (quality attribute), **R** (constraint), **ADR** (hint of a decision), **T** (hint of a tactic).
3. Write down the **assumptions** for whatever the text leaves open (volume, SLA, team size). Mark invented numbers as [ASSUMPTION].

### Step 2 - Identify the dominant quality attributes
1. Map each pain or requirement to an attribute (table below), then keep the one or two "top" ones, not all of them.
2. Justify each with **fact -> theory -> conclusion**.
3. Write a **6-part scenario** for each: source, stimulus, artifact, environment, response, response measure (with a range).

| The requirements say... | Attribute |
|---|---|
| Peaks or delays, concurrent queries, "fast response" | Performance (concurrent peaks are performance in the book's taxonomy) |
| Change of scale, from 10 to 1,000 users, "don't oversize" | Scalability (name only one of performance/scalability) |
| "Must evolve frequently", a change breaks another module, slow and risky changes | Modifiability |
| Many external systems, heterogeneous formats, new providers | Integrability |
| Our own outages (errors when confirming, one of our components fails) | Availability (third-party outages do not justify it) |
| Downtime due to deployment, manual deploys, reverting everything | Deployability (planned downtime is not availability) |
| Environment variables or flags that enable code in production | Deployability (feature toggle) |
| Mocks, sandbox, simulated clock | Testability |
| Sensitive data, many actors, who can access what | Security |

### Step 3 - Choose an architectural style
Work through: attributes -> constraints -> comparison table -> choose with justification -> say what you sacrifice. The guide covers five styles: **monolith**, **modular monolith**, **SOA with ESB**, **microservices** and **service-based**. None wins everywhere. Keep the pros, the cons and the discarded styles, because Steps 5 and 8 reuse them.

| Dominant attribute | Styles that favour it |
|---|---|
| Performance | Service-based or microservices (scale per part), or a replicated modular monolith |
| Modifiability | Modular monolith (one team) or service-based / microservices (separate domains) |
| Integrability | SOA (ESB) or service-based with adapters |
| Deployability | Microservices |
| Availability with fault isolation | Microservices |

Warning: service-based with a shared database gives neither fault isolation nor fully independent deployment.

### Step 4 - Select tactics from the attribute trees
A tactic is a book-defined way to favour one quality attribute within a category, independent of any technology. Open the tree of each dominant attribute, choose the category first and then the tactic that fits the case. You do not apply every tactic.

```
QUALITY ATTRIBUTE (measurable, with a 6-part scenario)
 └─ CATEGORY (and subcategory if the tree has one)
     └─ TACTIC (book name)
         └─ (PATTERN or STYLE that applies it, if any)
             └─ TECHNOLOGY (only at the end)
```

| Attribute | Categories |
|---|---|
| Performance | Control resource demand; Manage resources |
| Availability | Detect faults; Recover from faults (Preparation and repair; Reintroduction); Prevent faults |
| Modifiability | Increase cohesion; Reduce coupling; Defer binding |
| Integrability | Limit dependencies; Adapt; Coordinate |
| Security | Detect attacks; Resist attacks; React to attacks; Recover from attacks |
| Deployability | Managed deployment pipeline; Managed deployment system (conceptual only) |
| Testability | Control and observe state (sandboxing, virtualising resources) |

### Step 5 - Record the significant decisions as ADRs
Each ADR comes from a tactic of a dominant attribute and from the chosen style, and is tied to a fact in the requirements. It changes structure, never just a tool. The (-) is never omitted. An ADR with no downside is a "cuentito feliz" (a happy little story) and does not count.

```
ADR-N · <verb + architecture decision>
Status: approved
Context: <phrase from the requirements that forces the decision>
Decision: <Attribute> -> <Category> -> <Tactic>: <what changes in components and relations>
Alternatives considered: between <A>, <B> and <C>, we choose <X> because <one-line reason>
Consequences:
  (+) <gain on the attribute, tied to the case>
  (-) <real cost: complexity, consistency, single point of failure, ...>
```

### Step 6 - Map tactics to patterns and technologies
Only now name tools. **Patterns**: Gatekeeper, Pub/Sub, CQRS, Circuit Breaker, ESB, federated identity, Layers, Pipes and Filters. **Technologies**: RabbitMQ, Bull, Redis, PM2, NGINX, JWT, OAuth, OIDC, Docker, K6. Neither patterns nor technologies are tactics.

### Step 7 - Document a view
Name the view and its stakeholders, draw a detailed UML component diagram (components, internal components, provided and required interfaces with domain names, ports carrying protocol stereotypes such as HTTP or AMQP, the database, queue, cache and external systems), and explain in one sentence per attribute how the diagram satisfies it. Everything named in the ADRs and tactics must appear in the drawing.

| Attribute | View to show |
|---|---|
| Modifiability | Module views: uses (and layers) |
| Performance | Component-and-connector (C&C) and deployment |
| Availability | C&C and allocation (deployment) |
| Security | Deployment (and possibly C&C) |
| Interoperability / integrability | C&C |
| Organising the code | Module decomposition |

### Step 8 - Evaluate an alternative architecture
Propose a style that differs from the chosen one **and** is not one you discarded in Step 3, and state its trade-offs in terms of the dominant attributes. For example, if you chose service-based and discarded microservices, the alternative is the modular monolith.

### Step 9 - Review
Run the [review-checklist.md](skill-architecture-build-guide://references/review-checklist.md) and scan the [pitfalls.md](skill-architecture-build-guide://references/pitfalls.md).

## Reusable Decisions at a Glance

Common requirement signals and the decision each one usually calls for. Each row is expanded in [decision-catalog.md](skill-architecture-decision-records://references/decision-catalog.md).

| Signal in the requirements | Chain | (+) | (-) | Technology |
|---|---|---|---|---|
| Load peaks; events that "tolerate some delay or reprocessing" | Performance -> Manage resources -> Introduce concurrency (queue + workers) | Absorbs huge event volumes; nothing processes immediately what doesn't need real time | Temporal consistency ("got 200 but it's not there yet"); complexity; queue and workers must be monitored | RabbitMQ, Bull (Redis) |
| Integrating IoT, ERP or providers with different formats | Integrability -> Adapt -> Tailor interface | Integration complexity stays outside, in an intermediary; reduces syntactic and semantic distance | One interface per integration; new component and extra point of failure | Adapters, zod |
| A peak saturates compute; "grow without oversizing" | Performance -> Manage resources -> Maintain multiple copies of computations | Capacity grows with instances; if one fails the balancer uses the others | Service must be stateless; DB becomes the bottleneck; balancer must also be redundant | PM2 cluster, NGINX; measure with K6 |
| Very frequent query identifiable by a key | Performance -> Manage resources -> Maintain multiple copies of data (cache) | Avoids hitting the DB on every query | Stale data: invalidate, short TTL; critical data validated against the DB | Redis |
| External actors; "authentication providers" | Security -> Resist attacks -> Authenticate (and authorize) actors; Gatekeeper pattern | Single entry point centralises authentication and exposure | Single point of failure and possible bottleneck | JWT, OpenID Connect |
| "Must evolve frequently" | Modifiability -> Reduce coupling -> Restrict dependencies (or Use an intermediary) | A change in one service minimally affects the rest | More components in between; complexity; possible performance cost | Layers or modules with interfaces |
| Transient third-party failures; consumer fails | Availability -> Recover -> Preparation and repair -> Retry (+ dead letter queue = Ignore faulty behavior) | Transient faults self-heal; failed messages can be reprocessed | Poison messages retry forever unless limited; requires idempotency | Bull or RabbitMQ (ACK, redelivery), backoff and jitter |
| Heavy reads (reports) block massive writes | CQRS pattern, in one part only (performance, maintainability) | Read side optimised separately | Eventual consistency; complexity; a DB replica is not CQRS | Broker + projection (e.g. MongoDB) |
| Our own module goes down at the peak | Availability -> Detect faults -> Ping/Echo, with active redundancy | Balancer removes the failed instance | A 200 can mean "process alive, business unusable"; shared DB is still a single point | Health endpoint (/ready), NGINX, PM2, Docker restart policy |

## Reference Files

### The Method
- **[argumentation-method.md](skill-architecture-build-guide://references/argumentation-method.md)**: Fact -> theory -> conclusion, writing style rules, scenario minimums, assumptions
- **[step-by-step-walkthrough.md](skill-architecture-build-guide://references/step-by-step-walkthrough.md)**: Every step in depth with inputs, actions, outputs and done-criteria, illustrated end to end on one system

### Quality Control
- **[review-checklist.md](skill-architecture-build-guide://references/review-checklist.md)**: Final design review checklist per step
- **[pitfalls.md](skill-architecture-build-guide://references/pitfalls.md)**: The mistakes that most often invalidate an architecture argument, and how to fix each

## When to Use Each Reference

- **Argumentation method**: Before writing any justification (attribute, style, ADR, tactic)
- **Walkthrough**: The first time you apply the method, or when unsure what a step must produce
- **Review checklist**: Before handing over the design
- **Pitfalls**: When a justification "feels weak", or when reviewing someone else's design

## Related Skills

- [architecture-fundamentals](skill-architecture-fundamentals://SKILL.md): What architecture is, the architect's role, decisions and trade-offs, theory Q&A, glossary
- [architecture-quality-attributes](skill-architecture-quality-attributes://SKILL.md): Attributes, scenarios and the full tactic tree of each attribute
- [architecture-decision-records](skill-architecture-decision-records://SKILL.md): ADR format, catalogue of reusable decisions, complete ADR examples
- [architecture-styles-patterns](skill-architecture-styles-patterns://SKILL.md): Styles, patterns and the technology -> tactic mapping
- [architecture-views-uml](skill-architecture-views-uml://SKILL.md): Structures, views, Views and Beyond, UML component diagrams
- [architecture-case-studies](skill-architecture-case-studies://SKILL.md): Agrotrack, MediTurno and RedObra solved end to end, plus Biblioteca, AeroCarga and short mini-cases
