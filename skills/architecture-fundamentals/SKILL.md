---
name: architecture-fundamentals
description: Core concepts of software architecture based on Bass, Clements and Kazman (SAP), covering the definition of architecture, architecture versus design, functional requirements versus quality attributes versus constraints, the architect role, architectural versus design decisions, the first law of trade-offs, where decisions are documented, a concept Q&A and a bilingual English-Spanish glossary. Use when you need precise definitions before designing, must classify requirements, decide whether a choice is architectural, justify a trade-off, explain a concept crisply, or look up a term.
---

# Architecture Fundamentals

The vocabulary and reasoning rules that every other architecture step relies on: what architecture is, what drives it, who decides, what counts as an architectural decision, and why every decision is a trade-off.

## Overview

Software architecture is the set of structures needed to reason about a system: software elements, the relations among them, and the properties of both. The properties are the quality attributes, and they, not the functional requirements, shape the architecture. Functional requirements allocate responsibilities (design); constraints are imposed and leave no freedom. The architect is a role that works with the team and earns authority by argument. Architectural decisions are strategic, trade quality attributes against each other, and change structures. Each one is recorded with its (+) and (-), because "everything in software architecture is a trade-off".

This skill gives you the definitions, the classification procedures, a practitioner concept Q&A and a glossary that keeps the original Spanish terms, so Spanish-language sources can be cross-referenced.

## Quick Start

1. **Define the architecture vocabulary**: read the definition and its five key words (structures, reason, elements, relations, properties) in [architecture-and-architect.md](skill-architecture-fundamentals://references/architecture-and-architect.md).
2. **Classify every requirement**: tag each one as a functional requirement, a quality attribute or a constraint using the procedure in the same file. Only attributes drive structure.
3. **Pick one or two top attributes**: apply "short blankets" from [decisions-and-tradeoffs.md](skill-architecture-fundamentals://references/decisions-and-tradeoffs.md). You cannot favor every attribute.
4. **Test each candidate decision**: does it change structure, trade attributes, and trace back to a requirement? If so it is architectural; if it is a tool or design choice, it is not.
5. **Write the chain and the cost**: attribute, category, tactic, then technology, with a real (-). Record it as an ADR, and in the Rationale section if you are using Views and Beyond.
6. **Check your understanding**: answer the questions in [theory-qa.md](skill-architecture-fundamentals://references/theory-qa.md) and look up unfamiliar terms in [glossary.md](skill-architecture-fundamentals://references/glossary.md).

## Reference Files

### Concepts
- **[architecture-and-architect.md](skill-architecture-fundamentals://references/architecture-and-architect.md)**: definition of software architecture and its key words, the three high-level structures, architecture versus design, requirement types (functional, quality attribute, constraint) and how to classify them, the architect role, Kruchten on suboptimal decisions, the five elements the architect uses, explanatory analogies, pitfalls, self-check
- **[decisions-and-tradeoffs.md](skill-architecture-fundamentals://references/decisions-and-tradeoffs.md)**: definition of architectural decision, architectural versus design versus tool classification, decision test, first law of architecture and its corollary, short blankets, worked (+)/(-) pairs, why and where decisions are documented (ADR, V&B Rationale), ADR template and example, attribute-category-tactic-technology chain, pitfalls, self-check

### Practice and lookup
- **[theory-qa.md](skill-architecture-fundamentals://references/theory-qa.md)**: method for short concept answers, full tactic trees and pattern/technology map, concept Q&A on quality attributes, decisions, modifiability, intermediaries, CQRS, technologies, structures and views, tactics, patterns and styles, recurring one-line answers, pitfalls
- **[glossary.md](skill-architecture-fundamentals://references/glossary.md)**: alphabetical English terms with the Spanish original and a short definition: attributes, tactic categories and leaves, patterns, styles, structures and views, V&B sections, ADR, trade-off, scenario parts, constraint versus requirement

## When to Use Each Reference

- **Architecture and architect**: when starting a design, onboarding a team to what architecture means, classifying requirements, or settling who decides and at what level of detail
- **Decisions and trade-offs**: when deciding whether a choice deserves an ADR, stating what a decision gains and costs, or reviewing a proposal that claims no downside
- **Theory Q&A**: when you need a crisp, defensible explanation of a concept (quality attribute, CQRS, modifiability, a view) or want to self-test
- **Glossary**: when a term is unclear, when translating between Spanish-language material and English, or when checking whether something is a tactic, a pattern or a tool

## Related Skills

- [architecture-build-guide](skill-architecture-build-guide://SKILL.md): the master step-by-step workflow that applies these fundamentals
- [architecture-quality-attributes](skill-architecture-quality-attributes://SKILL.md): attributes, scenarios and the complete tactic trees
- [architecture-decision-records](skill-architecture-decision-records://SKILL.md): ADR format, decision catalog and examples
- [architecture-styles-patterns](skill-architecture-styles-patterns://SKILL.md): styles, patterns and the technology mapping
- [architecture-views-uml](skill-architecture-views-uml://SKILL.md): structures, views and UML component diagrams
- [architecture-case-studies](skill-architecture-case-studies://SKILL.md): worked cases that use these concepts end to end
