---
name: architecture-views-uml
description: Guide to documenting a software architecture with structures and views (Views and Beyond) and to drawing a detailed UML component diagram, covering module, component-and-connector and allocation structures, the six elements of a view, which view to show for each quality attribute, deployment and module views, converting informal sketches, component notation (interfaces, ports, protocol stereotypes, internal components, queues, external systems), the coherence rule with ADRs and tactics, and a full Agrotrack worked example. Use when choosing which view to document, drawing a component-and-connector diagram, explaining how a diagram satisfies quality attributes, or reviewing a diagram for notation errors.
---

# Architecture Views and UML Component Diagrams

Practical guide to the design step "Document a view (UML component diagram)": pick the right structure and view for the dominant quality attributes, then draw a detailed, coherent UML component diagram and explain how it satisfies those attributes.

## Overview

An architecture is the set of structures needed to reason about a system: module structures (how the code is organized), component-and-connector structures (what runs and how it communicates), and allocation structures (where it runs). A view communicates one structure to a specific stakeholder; no view shows everything. Views and Beyond documents each view with six elements (Primary Presentation, Element Catalog, Context Diagram, Variability Guide, Rationale, Related Views).

For most designs driven by runtime attributes (performance, availability, integrability, security), the main view is a component-and-connector (C&C) diagram in UML. Reviewers check it element by element: component symbol and stereotype, internal components one level deep, provided and required interfaces with domain names, ports with protocol stereotypes, queues, databases and external systems, and coherence with every ADR and tactic. Below the diagram, one sentence per attribute explains how the diagram satisfies it.

## Quick Start

1. **Pick the view from the attribute**: modifiability goes to module uses (and layers); performance and availability to C&C and deployment; security to deployment (and possibly C&C); interoperability to C&C. See structures-and-views.md, section 4.
2. **State the view and its stakeholders** in one line, with why this view fits the attribute.
3. **List components from your earlier decisions**: services from the chosen style; queue + workers, adapters, load balancer, gatekeeper from the ADRs; cache and others from the tactics; databases and external systems from the requirements.
4. **Draw each component** with the UML component symbol, a type stereotype, one level of internal components, provided (circle) and required (half-circle) interfaces with domain names, and ports with protocol stereotypes (HTTP, AMQP, SQL).
5. **Connect** ports and interfaces with single-headed dependencies from user to provider, and delegate to internal components.
6. **Add a short legend**, declare what is not detailed, then write one sentence per quality attribute explaining how the diagram satisfies it.
7. **Run the 8-item checklist** in uml-component-diagram.md, section 9.

## Reference Files

### Structures and Views
- **[structures-and-views.md](skill-architecture-views-uml://references/structures-and-views.md)**: architecture, structure and view definitions; module, component-and-connector and allocation structures; the six Views and Beyond elements and two view templates; attribute-to-view table; module views (decomposition, uses, layers, bridging); C&C vocabulary; deployment view; where to start; converting an informal sketch to views with two worked examples; writing guidelines; pitfalls; self-check

### UML Component Diagram
- **[uml-component-diagram.md](skill-architecture-views-uml://references/uml-component-diagram.md)**: what the view-documentation step produces; choosing C&C versus deployment; notation table and stereotype catalog (queue, database, cache, gatekeeper, tailor/adapter, worker, external, protocol stereotypes); multiplicity and legend; coherence rule with style, ADRs and tactics; step-by-step drawing procedure; Agrotrack worked example with component and connector tables, ASCII and PlantUML renderings; MediTurno, CQRS, pub/sub and pipes-and-filters examples; explaining attribute satisfaction; 8-item and 17-item checklists; common notation errors; practice drill; self-check

## When to Use Each Reference

- **structures-and-views.md**: when deciding which structure or view answers a question, when documenting a view package (what goes in the Element Catalog, Variability Guide or Rationale), when drawing module views (decomposition, uses, layers) or a deployment view, or when turning a whiteboard sketch into proper views.
- **uml-component-diagram.md**: when drawing or reviewing the C&C diagram of a design, when checking that every ADR and tactic appears in the diagram, when writing the "how the diagram satisfies the attributes" text, or when you need a complete worked example to imitate.

## Related Skills

- [architecture-build-guide](skill-architecture-build-guide://SKILL.md): master step-by-step workflow; this skill implements its "Document a view (UML component diagram)" step
- [architecture-fundamentals](skill-architecture-fundamentals://SKILL.md): definition of architecture, decisions and trade-offs
- [architecture-quality-attributes](skill-architecture-quality-attributes://SKILL.md): attributes, scenarios and tactic trees that the diagram must reflect
- [architecture-decision-records](skill-architecture-decision-records://SKILL.md): ADRs whose components (queues, adapters, gateways) must appear in the diagram
- [architecture-styles-patterns](skill-architecture-styles-patterns://SKILL.md): styles, patterns (Layers, CQRS, Gatekeeper, pipes and filters) and technology mapping
- [architecture-case-studies](skill-architecture-case-studies://SKILL.md): full Agrotrack and MediTurno cases behind the worked examples
