---
name: architecture-styles-patterns
description: Guide to choosing architectural styles (monolith, modular monolith, service-based, SOA with ESB, microservices), applying architectural patterns (Layers, Pipes and Filters, Pub/Sub, competing consumers, retry and DLQ, CQRS, Circuit Breaker, Gatekeeper, federated identity, orchestration) and mapping common technologies (Node.js, PM2, NGINX, K6, Bull, RabbitMQ, Redis, ORMs, MongoDB, Docker, ELK, JWT, OAuth, OIDC) to attribute, category and tactic. Use when choosing a style from dominant quality attributes, justifying discarded styles, proposing an alternative architecture with trade-offs, introducing a pattern in an ADR or view, or naming the tactic a technology implements.
---

# Architectural Styles, Patterns and Technologies

Choose the overall shape of a system, apply the patterns that package tactics, and map every tool to the tactic it implements.

## Overview

This skill covers three levels of design, from general to concrete:

- **Styles**: the five styles compared in this guide (monolith, modular monolith, service-based, SOA with an ESB, microservices). There is no winning style; each favors some quality attributes and hurts others. The skill gives a decision procedure from dominant attributes and constraints to a style, how to justify the discarded ones, and how to propose a valid alternative architecture with its trade-offs per attribute.
- **Patterns**: recipes that package tactics and arise from an attribute (Layers, Pipes and Filters, Pub/Sub, CQRS, Circuit Breaker, Gatekeeper, federated identity, ESB, orchestration), plus messaging mechanisms (fire and forget, competing consumers, retry with DLQ). Each comes with problem, solution, tactic chain, attributes favored and hurt, when not to use it, what to draw and technologies.
- **Technologies**: the common tools and the chain "attribute, category, tactic" each one implements, with how to use it and its limits. A technology is never a tactic and never the decision of an ADR.

## Quick Start

1. Identify the two dominant quality attributes and the constraints (team size, learning curve, "no unnecessary complexity") from the requirements.
2. Run the five styles through the comparison table and the attribute-to-style tree in [styles.md](skill-architecture-styles-patterns://references/styles.md); shortlist, choose one, justify each attribute with "fact from the requirements, theoretical antecedent, conclusion", and write one discard line per rejected style.
3. Keep the pros and cons of the chosen style for its ADR, and note the second option and the style you would never choose.
4. For each specific problem (peaks, deferrable work, read/write contention, unstable dependencies, entry security), pick the pattern from [patterns.md](skill-architecture-styles-patterns://references/patterns.md) and state its tactic chain and its cost.
5. Map each tactic to a concrete tool with [technologies.md](skill-architecture-styles-patterns://references/technologies.md), always writing the chain first and the tool last.
6. Propose the alternative architecture: different from the chosen one and not one you discarded (usually the second option), with gains and losses for each dominant attribute.

## Reference Files

### Styles
- **[styles.md](skill-architecture-styles-patterns://references/styles.md)**: style vs pattern vs tactic; monolith, modular monolith, service-based, SOA with ESB, microservices (structure, favors, hurts, when to choose, when not, team size); comparison table; layer vs tier and strict vs relaxed communication; teams by domain vs technology; attribute-to-style decision tree and procedure; justifying discarded styles; worked cases (Agrotrack, MediTurno); how each style is deployed; choosing an alternative architecture and its trade-offs; pitfalls; self-check

### Patterns
- **[patterns.md](skill-architecture-styles-patterns://references/patterns.md)**: what a pattern is; pattern-to-tactic summary table; Layers and Clean Architecture; Pipes and Filters; Pub/Sub forms and Pub/Sub vs Observer; fire and forget; competing consumers; retry, poison messages and DLQ; CQRS; Event Sourcing; Circuit Breaker states; Gatekeeper and federated identity; orchestration vs choreography and the ESB; MVC; pitfalls; self-check

### Technologies
- **[technologies.md](skill-architecture-styles-patterns://references/technologies.md)**: tactic-first rule; technology-to-attribute-to-category-to-tactic lookup table with evidence level; quick answers per attribute; Node.js event loop; Express and Zod; PM2 cluster vs fork with NGINX; load balancer and K6; Bull, RabbitMQ and IQueue; Redis cache and shared state; ORM vs driver; MongoDB vs SQL; Docker; ELK logging; JWT, OAuth, OIDC; pitfalls; self-check

## When to Use Each Reference

- **Styles**: when choosing or justifying the overall architecture, discarding alternatives, organizing teams, or proposing an alternative architecture with trade-offs
- **Patterns**: when a specific problem needs a known solution, when writing an ADR that introduces a pattern, when drawing a view that shows a pattern, or when you must say which tactic a pattern applies and what it costs
- **Technologies**: when asked to name a concrete tool for a tactic, to say which attribute and tactic a tool implements, or to state a tool's limits and trade-offs

## Related Skills

- [architecture-build-guide](skill-architecture-build-guide://SKILL.md): the master step-by-step workflow in which style choice, tactics and alternative architecture are steps
- [architecture-fundamentals](skill-architecture-fundamentals://SKILL.md): architecture, decisions and trade-offs; glossary
- [architecture-quality-attributes](skill-architecture-quality-attributes://SKILL.md): scenarios and the complete tactic trees per attribute
- [architecture-decision-records](skill-architecture-decision-records://SKILL.md): ADR format for recording the chosen style and introduced patterns
- [architecture-views-uml](skill-architecture-views-uml://SKILL.md): structures, views and UML component diagrams for drawing styles and patterns
- [architecture-case-studies](skill-architecture-case-studies://SKILL.md): Agrotrack, MediTurno and other end-to-end worked cases
