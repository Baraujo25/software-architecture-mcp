---
name: architecture-quality-attributes
description: Practical guide to quality attributes and architectural tactics (performance, availability, modifiability, integrability and interoperability, security, deployability, testability), covering 6-part quality scenarios, the complete tactic trees, the attribute to category to tactic to pattern to technology chain, trade-offs and what is not a tactic. Use when identifying the dominant quality attributes of a system from its requirements, writing measurable scenarios, choosing tactics and mapping them to technologies, or checking that a tactic, pattern or tool is named and placed correctly.
---

# Architecture Quality Attributes and Tactics

Turn requirements into measurable quality attributes and then into concrete architectural tactics, patterns and technologies, each with its trade-off.

## Overview

A quality attribute (atributo de calidad) is a measurable or testable property of a system, such as performance or security. You prove an attribute matters by writing a 6-part scenario (source, stimulus, artifact, environment, response, measure) grounded in a fact from the requirements. You improve it with tactics (tácticas): book-defined design moves, grouped by category, that are independent of technology.

The central rule of this skill is the mandatory chain:

```
Quality attribute -> Category (-> Sub-category) -> Tactic -> (Pattern) -> Technology
```

Never write a loose tactic, never present a pattern (Gatekeeper, Pub/Sub, CQRS, Circuit Breaker, ESB, federated identity) or a tool (RabbitMQ, Bull, Redis, PM2, JWT, OAuth, Docker) as the tactic, and always state the trade-off.

Relative weight in this guide: modifiability, performance, security and availability are primary; integrability is "very important"; deployability counts "a little" and testability "very little". The five trees to know by heart are performance, availability, modifiability, integrability and security.

This skill covers the design steps "Identify dominant quality attributes + scenarios" and "Apply tactics and map to technologies", and supplies the tactics that every ADR is born from.

## Quick Start

1. **Identify the attributes from the requirements.** Read the problem statement and underline facts that point to an attribute (peaks, many external systems with inconsistent formats, external actors and trust, "must evolve frequently", own outages, deploy pain). Pick the dominant ones and say why one and not another. See [attributes-and-scenarios.md](skill-architecture-quality-attributes://references/attributes-and-scenarios.md) and the "Requirement phrases" section of each attribute reference.
2. **Write a 6-part scenario per attribute.** Source, stimulus, artifact, environment, response, measure, using a fact from the requirements and a measure with a number or range (mark invented values as assumptions). "You do not imagine it, you present it."
3. **Open the attribute's tactic tree.** Use the attribute reference, or the one-page view of all trees in [tactics-overview.md](skill-architecture-quality-attributes://references/tactics-overview.md).
4. **Choose the category, then the tactic, for this case.** The categories exist to guide the choice (for example Control demand vs Manage resources). Name the tactic with its book name and explain in one or two sentences how it improves the attribute in THIS system, anchored on a fact from the requirements.
5. **Only then pick the pattern and technology.** Add the pattern that applies the tactic (if any) and one or more concrete tools at the end of the chain (for example Introduce concurrency -> queue with workers -> RabbitMQ or Bull).
6. **State the trade-off.** Every tactic and every ADR carries a (-): complexity, consistency, extra component or point of failure, latency from indirection, cost of duplicate instances, dependency on a third party.

## Reference Files

### Foundations

- **[attributes-and-scenarios.md](skill-architecture-quality-attributes://references/attributes-and-scenarios.md)**: what a quality attribute is, catalogue of attributes and their weight, the 6-part scenario, how to pick dominant attributes from requirements, prioritisation and conflicts between attributes
- **[tactics-overview.md](skill-architecture-quality-attributes://references/tactics-overview.md)**: definition of tactic, the four levels style/pattern/tactic/technology, the mandatory chain, all five trees on one page (plus deployability and testability), what is NOT a tactic, recipe to apply three tactics to a system, go-to decisions with (+)/(-), tactic-to-ADR template, worked examples, pitfalls, self-check

### Primary attributes

- **[performance.md](skill-architecture-quality-attributes://references/performance.md)**: latency and throughput, Control resource demand and Manage resources trees, concurrency, copies of computations and data, caching, queues, load balancing, measuring with load tests
- **[availability.md](skill-architecture-quality-attributes://references/availability.md)**: Detect, Recover (Preparation and repair, Reintroduction) and Prevent faults trees, ping/echo, heartbeat, redundancy, retry, graceful degradation, Circuit Breaker as a pattern
- **[modifiability.md](skill-architecture-quality-attributes://references/modifiability.md)**: Increase cohesion, Reduce coupling and Defer binding trees, intermediaries, restricting dependencies, configuration and polymorphism, Layers and Pub/Sub
- **[security.md](skill-architecture-quality-attributes://references/security.md)**: Detect, Resist, React and Recover from attacks tree, authenticate vs authorize, JWT (what it is and is not), OAuth 2.0 vs OpenID Connect, Gatekeeper and federated identity patterns, demo response codes, federated identity ADR

### Secondary attributes

- **[integrability-interoperability.md](skill-architecture-quality-attributes://references/integrability-interoperability.md)**: integrability vs interoperability vs modifiability, five distances between components, Limit dependencies, Adapt and Coordinate trees, tailor interface, orchestration vs choreography, SOA and ESB, REST to gRPC example
- **[deployability.md](skill-architecture-quality-attributes://references/deployability.md)**: definition and DORA metrics, managed deployment pipeline and managed deployment system, rollback, rollout, feature flags, blue-green, rolling, canary, Docker, planned outage vs availability, performance vs deployability in a modular monolith
- **[testability.md](skill-architecture-quality-attributes://references/testability.md)**: the single well-established branch (Control and observe state -> Sandboxing with stubs, mocks, dependency injection), the rest of the book tree marked as beyond this guide, how patterns affect testability, K6 is not a testability tactic

## When to Use Each Reference

| Situation | Open |
|---|---|
| You have raw requirements and must decide which attributes dominate, or write scenarios | [attributes-and-scenarios.md](skill-architecture-quality-attributes://references/attributes-and-scenarios.md) |
| You must propose tactics with attribute, effect and technology, or check whether something is a tactic, pattern or tool | [tactics-overview.md](skill-architecture-quality-attributes://references/tactics-overview.md) |
| Peaks, slow responses, saturated compute, frequent identical queries | [performance.md](skill-architecture-quality-attributes://references/performance.md) |
| Own modules going down, transient third-party failures, need for fast reliable response | [availability.md](skill-architecture-quality-attributes://references/availability.md) |
| The system "must evolve frequently", new rules, providers or reports | [modifiability.md](skill-architecture-quality-attributes://references/modifiability.md) |
| External actors, trust, identity providers, tokens, access control | [security.md](skill-architecture-quality-attributes://references/security.md) |
| Many external systems with different formats or APIs you cannot change | [integrability-interoperability.md](skill-architecture-quality-attributes://references/integrability-interoperability.md) |
| Manual or risky deploys, "without interrupting", rollback, feature flags, containers | [deployability.md](skill-architecture-quality-attributes://references/deployability.md) |
| Mocks, simulated external APIs, isolated test environments | [testability.md](skill-architecture-quality-attributes://references/testability.md) |

## Related Skills

- [architecture-build-guide](skill-architecture-build-guide://SKILL.md): the end-to-end step-by-step workflow in which these attributes and tactics are used
- [architecture-fundamentals](skill-architecture-fundamentals://SKILL.md): what architecture is, decisions and trade-offs, glossary
- [architecture-decision-records](skill-architecture-decision-records://SKILL.md): recording each tactic-driven decision as an ADR with (+) and (-)
- [architecture-styles-patterns](skill-architecture-styles-patterns://SKILL.md): styles, patterns and the technology catalogue that realise the tactics
- [architecture-views-uml](skill-architecture-views-uml://SKILL.md): showing tactics in the component-and-connector view
- [architecture-case-studies](skill-architecture-case-studies://SKILL.md): Agrotrack, MediTurno and other worked cases applying these attributes end to end
