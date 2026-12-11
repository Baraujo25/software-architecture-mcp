---
name: architecture-case-studies
description: Complete end-to-end worked architecture cases (Agrotrack, MediTurno, RedObra, Biblioteca, AeroCarga and shorter mini-cases) showing every design step from reading the requirements to quality attributes and scenarios, style choice, three ADRs, the UML component view, tactics mapped to technologies and an alternative architecture with trade-offs, plus a time-boxed practice method and design-review checklist. Use when you want a full model solution to imitate, need to check your own design of a similar problem against a worked one, or want to practice the design method on a new problem under time limits.
---

# Architecture Case Studies

Worked examples of the full design method applied to concrete problem statements, plus the method for practicing it on a new problem and reviewing the result.

## Overview

Each core case file walks one problem statement through the same ten parts, in order: the translated problem statement, a reading table that maps requirement phrases to attributes, constraints and decision hints, assumptions, dominant quality attributes argued as fact -> theory -> conclusion with six-part scenarios, the chosen architectural style and why the others were discarded, three complete ADRs, the component view (C&C, UML component diagram as ASCII), three tactics mapped to technologies, an alternative architecture with trade-offs per attribute, and review notes with common mistakes. Agrotrack is driven by performance and integrability, MediTurno by performance and modifiability, and RedObra by availability and security. Additional files cover the Biblioteca case, short solved exercises and the AeroCarga case [BEYOND THIS GUIDE]. The practice method gives the step order, a time box, model answer sizes and a design-review checklist.

## Quick Start

1. **Pick the closest case**: compare the dominant signals of your problem (load peaks, heterogeneous external systems, frequent change, outages of a central system, sensitive data) with the case index in practice-method.md.
2. **Read the problem statement and reading table first**: try to fill the reading table yourself before looking at the case's version.
3. **Do each design step on your own, then compare**: identify dominant quality attributes and scenarios, choose an architectural style, record architecture decisions (ADRs), document a view (UML component diagram), apply tactics and map to technologies, evaluate an alternative architecture and its trade-offs.
4. **Check against the review notes**: each case ends with a review checklist and the common mistakes reviewers flag; go through them line by line.
5. **Practice under time limits**: follow the time-boxed walkthrough and model answer sizes in practice-method.md on a fresh statement.
6. **Self-review**: apply the design-review checklist to your answer and fix the weakest step before the next attempt.

## Reference Files

### Core worked cases
- **[agrotrack.md](skill-architecture-case-studies://references/agrotrack.md)**: Agricultural tracking platform with sensor and external-system integration; performance and integrability; service-based style; ADRs for tailor interface (adapter per external system), queue with workers (introduce concurrency, control demand variant) and restrict dependencies; reserve ADRs; component view; tactics with Gatekeeper/JWT-OIDC, RabbitMQ/Bull and schema validation; modular monolith alternative; review checklist, mistakes and what-if questions
- **[mediturno.md](skill-architecture-case-studies://references/mediturno.md)**: Medical appointment booking; performance and modifiability; five coarse-grained services; ADRs for splitting into domain services with restricted dependencies, a queue for deferrable work and replicating only the appointments service; component view; tactics parameterization, introduce concurrency and multiple copies of data (Redis); modular monolith alternative; table of frequent errors; what-if questions
- **[redobra.md](skill-architecture-case-studies://references/redobra.md)**: Construction-order platform depending on a central directory; availability and security over performance (with load arithmetic); Access, Order Management and Dashboard services; ADRs for a local read model with graceful degradation and state resynchronization, directory authenticates while RedObra authorizes, and a single order-management service using transactions; component view; time-ordered walkthrough; modular monolith alternative; mistakes

### Additional cases
- **[biblioteca.md](skill-architecture-case-studies://references/biblioteca.md)**: Library system in two variants (three concerns, and four problems with a module diagram); attribute per concern table; replicated modular monolith; tactics and mini-ADRs (federation, replication and cache, blue-green); C&C view and deployment view; layered second variant; theory exercises (Node, microservices, ORM/ODM, structures, PM2, Pub/Sub)
- **[mini-cases.md](skill-architecture-case-studies://references/mini-cases.md)**: Short solved exercises: Users/Invoices API, order queue and poison messages, federated identity, Docker/Gatekeeper/PM2, MVC, modifiability and deployability scenarios, Pipes and Filters for IoT, Pick-To-Light, transport platform trade-offs
- **[aerocarga.md](skill-architecture-case-studies://references/aerocarga.md)**: [BEYOND THIS GUIDE] Air cargo case with the same ten-part structure: modular monolith chosen, three ADRs (modular monolith, queue, read projection), component view, tactics, service-based alternative and a list of corrections

### Method
- **[practice-method.md](skill-architecture-case-studies://references/practice-method.md)**: Case index, the ten-step order with templates (argument, scenario, tactic chain), time-boxed walkthrough, model answer sizes with sample blocks, design-review checklist with established yardsticks, tactic tree used across the cases, pitfalls table, self-check

## When to Use Each Reference

- **agrotrack.md**: When the problem has load peaks from devices or events plus several heterogeneous external systems to integrate
- **mediturno.md**: When the problem combines demand peaks on one critical path with frequent business-rule changes
- **redobra.md**: When the system depends on an external central system that can fail, handles sensitive data, or when the statement tempts you to pick performance without the numbers to back it
- **biblioteca.md**: When you want a second view type (deployment) or a layered alternative, or need answers to short theory questions
- **mini-cases.md**: When you need a quick solved example of one specific decision, pattern or scenario rather than a full case
- **aerocarga.md**: When you want an extra full case where a modular monolith wins over services, keeping in mind it comes from a different source and was reviewed against this guide's method
- **practice-method.md**: Before an attempt (step order, time box, answer sizes) and after it (design-review checklist, pitfalls, self-check)

## Related Skills

- [architecture-build-guide](skill-architecture-build-guide://SKILL.md): the master step-by-step workflow these cases apply
- [architecture-fundamentals](skill-architecture-fundamentals://SKILL.md): definitions of architecture, the architect and trade-offs
- [architecture-quality-attributes](skill-architecture-quality-attributes://SKILL.md): attributes, six-part scenarios and complete tactic trees used in every case
- [architecture-decision-records](skill-architecture-decision-records://SKILL.md): ADR template and decision catalog behind the case ADRs
- [architecture-styles-patterns](skill-architecture-styles-patterns://SKILL.md): styles, patterns and technologies compared in the style choice and alternatives
- [architecture-views-uml](skill-architecture-views-uml://SKILL.md): notation rules for the component views drawn in the cases
