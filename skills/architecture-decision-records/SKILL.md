---
name: architecture-decision-records
description: Guide to recording software architecture decisions as ADRs, covering what counts as an architecture decision, the accepted ADR template, attribute-category-tactic decision chains, writing trade-offs and alternatives, a catalog of reusable decisions (queue with workers, tailor interface, load balancer, cache, gatekeeper, restrict dependencies, retry with dead letter queue, CQRS, health checks and more) and complete worked ADRs. Use when deciding whether a choice is architectural, writing or reviewing ADRs, picking which decisions to record, or mapping requirement signals to a reusable decision with its pros, cons, diagram elements and technologies.
---

# Architecture Decision Records

Step-by-step guide for the design step "Record architecture decisions (ADRs)": turning the dominant quality attributes and the chosen style into a small set of argued, trade-off-aware decisions.

## Overview

An ADR is the document that carries the "why" of an architecture: context, decision, purpose, alternatives and trade-off. In this guide a decision is architectural only if it is strategic, involves trade-offs between quality attributes and changes structures (components and their relationships); "use Node.js", "use Strategy" or "use RabbitMQ" are tools or design, not architecture decisions. Every decision is written as a chain attribute -> category -> tactic, tied to a fact of the requirements, with a real (-) column. This skill covers the format, a catalog of reusable decisions, and a full set of complete worked ADRs.

## Quick Start

1. **Start from earlier steps**: take the dominant quality attributes (with their scenarios) and the chosen architectural style; the ADRs must come from them.
2. **Find the requirement signals**: underline the sentences that force a decision (peaks, delay-tolerant events, heterogeneous external systems, frequent evolution, named external actors).
3. **Match a decision**: look the signal up in the decision catalog and get the chain attribute -> category -> tactic.
4. **Test it is architectural**: it changes components or relations, favors one attribute and costs something, is tied to a fact, and follows from the attributes and style.
5. **Write the ADR with the template**: title (verb + decision), status "Approved", context (quote the requirement), decision (chain + structural change), one-line alternatives, purpose, consequences (+) and (-).
6. **Write a concrete (-)**: new component, point of failure, consistency window, monitoring, complexity, another attribute that drops. No (-) means the ADR is wrong.
7. **Keep technology out of the decision**: name it only when mapping tactics to technologies.
8. **Check coherence**: usually three ADRs; everything they say must appear in the component diagram, and nothing discarded in the style choice may come back as the alternative architecture.

## Reference Files

### Format and method
- **[adr-format.md](skill-architecture-decision-records://references/adr-format.md)**: What an ADR is and why it exists, deciding whether a decision is architectural (counts vs does not count, reasoning path, quick test), ADR formats (extended template, Nygard, minimum format), Views and Beyond rationale, the template and a short example, field-by-field guidance, the attribute -> category -> tactic trees, writing trade-offs and the catalog of named costs, the alternatives line, status, good vs bad ADRs and common mistakes with their fixes, how many and which decisions, pitfalls, self-check

### Reusable decisions
- **[decision-catalog.md](skill-architecture-decision-records://references/decision-catalog.md)**: Summary table of signals and chains, then one section per decision with requirement signals, chain, (+), (-), what to draw and technologies: message queue with workers, tailor interface / adapter, load balancer with N instances, cache, gatekeeper with JWT/OIDC, restrict dependencies / intermediary, retry with dead letter queue, CQRS in one part, ping/echo health checks, split into domain services or modules, encapsulate data behind the owner's API, federated identity, audit trail, blue-green deployment, choosing an architectural style

### Worked examples
- **[adr-examples.md](skill-architecture-decision-records://references/adr-examples.md)**: Agrotrack ADR-1 (adapter per external system), ADR-2 (queue with workers, plus Control demand variant), ADR-3 (reduce coupling) and reserve decisions (gateway authentication, audit trail); MediTurno ADR-1 (split into domain services), ADR-2 (critical path vs deferrable work), ADR-3 (replicate only Booking); AeroCarga ADR-1..3 (modular monolith, queue, read projection); summarized Invoices/Users API ADR; federated identity ADR; CQRS ADR; Biblioteca mini-ADRs (federation, replication and cache, blue-green)

## When to Use Each Reference

- **adr-format.md**: When you need the template, must decide whether something deserves an ADR, are writing the trade-off or alternatives fields, or are reviewing an ADR for pitfalls
- **decision-catalog.md**: When you have the requirements in front of you and want to map their wording to a known decision, or need the (+), (-), diagram elements and technologies of a decision
- **adr-examples.md**: When you want a complete model to imitate for a similar case, or want to compare your ADR set against a worked set of three

## Related Skills

- [architecture-build-guide](skill-architecture-build-guide://SKILL.md): the master step-by-step workflow where this step sits
- [architecture-fundamentals](skill-architecture-fundamentals://SKILL.md): definitions of architecture, the architect and trade-offs
- [architecture-quality-attributes](skill-architecture-quality-attributes://SKILL.md): attributes, scenarios and complete tactic trees used in the decision chain
- [architecture-styles-patterns](skill-architecture-styles-patterns://SKILL.md): styles, patterns and technologies referenced by the decisions
- [architecture-views-uml](skill-architecture-views-uml://SKILL.md): how to draw the decisions in the component view
- [architecture-case-studies](skill-architecture-case-studies://SKILL.md): full Agrotrack, MediTurno and RedObra cases behind the worked ADRs
