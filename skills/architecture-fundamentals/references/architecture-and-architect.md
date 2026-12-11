# Architecture and the Architect

What software architecture is, what drives it (and what does not), and how the architect role works in practice. Read this before designing anything: every later step (choosing quality attributes, a style, tactics, views and ADRs) depends on the definitions and the requirement classification below.

## 1. What software architecture is

**Use when**: you need a precise, defensible definition of architecture, or you must explain to a team what "doing architecture" means before code exists.

### 1.1 The definition

Software architecture (arquitectura de software), per Bass, Clements and Kazman, *Software Architecture in Practice* (SAP), 4th edition:

> The architecture of a system is the set of structures needed to reason about the system. Those structures comprise software elements, the relations among them, and the properties of both (elements and relations).

This definition is central. When you define architecture, keep its key words:

| Key word | Original (Spanish) | What it means in practice |
|---|---|---|
| Structures | estructuras | Sets of software elements and the relations among them. "Structure: we have the software elements and the relations among them. That is the key." |
| Reason | razonar | Think about the system before and while building it, including deciding how to divide it. |
| Software elements | elementos de software | The parts: modules, components, connectors, nodes. |
| Relations | relaciones | How the elements connect: uses, calls, is deployed on, etc. |
| Properties | propiedades | The measurable characteristics of elements and relations, that is, the quality attributes. |

### 1.2 Consequences of the definition

- Properties are the measurable ones: the quality attributes (atributos de calidad), defined as a measurable or testable property that indicates how well the system satisfies the needs of its stakeholders.
- Structures can be defined before any code exists. "Reasoning" includes deciding how to split the system.
- Structures are communicated through views (vistas). A structure is what you reason about; a view is how you communicate it to a given stakeholder. No single view shows everything. See [skill-architecture-views-uml://references/structures-and-views.md](skill-architecture-views-uml://references/structures-and-views.md).

### 1.3 The three high-level structures

| Structure | Original | Elements | Typical use |
|---|---|---|---|
| Module structure | Módulos | Implementation units with a cohesive set of responsibilities (code, static) | Reason about modifiability: decomposition (cohesion), uses (impact of change), layers |
| Component-and-connector (C&C) structure | Componentes y conectores | Elements with runtime presence and their interactions | Reason about performance, availability, interoperability |
| Allocation structure | Asignación | Mapping of the above to development organization, installation and execution environments (infrastructure) | Reason about deployment, availability, security |

## 2. Architecture versus design

**Use when**: you must decide whether a concern belongs in the architecture (and in an ADR) or is a design or implementation detail.

- A common first approximation is that architecture is "one step above design". It is acceptable as a start, but the precise distinction is about what drives each.
- Functional requirements do not determine the architecture. They determine the allocation of responsibilities to software elements: SOLID principles, DIP, design patterns. "That is pure design, but it does not determine the architecture."
- The architecture is defined by the quality attributes: the architect "makes decisions based on the non-functional requirements, not on the functional ones".
- Architecture never goes down to implementation: "Presenting a language and counting classes, that, never." An architecture answer talks about elements, relations and their properties, not about classes or programming languages.

| Concern | Belongs to | Example |
|---|---|---|
| Which element does which job | Design | Applying Strategy, SOLID, DIP inside a component |
| How the system is split and how parts communicate, driven by a quality attribute | Architecture | A queue with workers and compute copies to absorb load peaks (changes components and relations) |
| Which product or library implements a decision | Technology (a consequence of the architectural decision) | "We will use Node.js", "use RabbitMQ" |

## 3. Requirements that influence the architecture

**Use when**: you are reading a problem statement and need to classify each requirement before choosing quality attributes and a style.

SAP distinguishes three kinds of requirements (tipos de requerimientos). In short:

> Functional: assign responsibilities. Quality attributes: define the structure and the main mechanisms of the architecture. Constraints: elements that must be accepted and incorporated; they leave the architect no freedom of decision.

| Type | Original | What it is | Effect on the architecture |
|---|---|---|---|
| Functional requirement | Requerimiento funcional (RF) | What the system must do. Boolean: it passes or it does not ("there is no middle ground"). | Assigns responsibilities (design). Almost any architecture can satisfy it. |
| Quality attribute | Atributo de calidad | A measurable or testable characteristic: "how well" the system does it. | Defines the structure and main mechanisms, through tactics and styles. |
| Constraint | Restricción | An imposed fact: "must run in Chrome", "must be in Docker", "use Rabbit". | Accepted and incorporated; no freedom of decision. |

Practical notes:

- Architecturally significant requirements (requerimientos significativos de arquitectura, ASR) come from functional requirements and from quality attributes; the characteristics are what the architect ends up working with.
- There are always some constraints, "more or less".
- Do not treat a constraint as a quality attribute. "Migrate to the cloud" or "must use RabbitMQ" is imposed; you do not favor it with tactics, you just accept it.
- Quality attributes are what make architectures differ: almost any architecture implements any functionality, but not every architecture achieves high availability or performance.

### Classifying a requirement: procedure

1. Ask "is this a yes/no capability?" If yes, it is functional: record it as a responsibility to allocate.
2. Ask "is this something I can measure or test as how well?" (latency, throughput, cost of change, recovery time). If yes, it is a quality attribute: write it as a scenario and plan tactics. See [skill-architecture-quality-attributes://references/attributes-and-scenarios.md](skill-architecture-quality-attributes://references/attributes-and-scenarios.md).
3. Ask "is this imposed, with no room to decide?" (platform, product, technology, deadline). If yes, it is a constraint: list it and design around it.
4. Look for unwritten quality attributes behind functional statements (see the login example in section 6).

Example (a design exercise): "register a sale" is functional; it defines a responsibility and can be implemented with very different architectures. "Support 5,000 sales per minute with latency under 200 ms" is a quality attribute (performance, measurable) and forces tactics and patterns (queue with workers, cache, compute copies) that change the structure. The architect balances both and declares the trade-off (for example, eventual consistency because of the queue). The numbers are [ASSUMPTION].

## 4. The architect role

**Use when**: you are setting expectations about who decides, how authority works in an architecture discussion, or what level of detail an architect works at.

| Statement | Position |
|---|---|
| The architect is a role or position (rol o cargo) | True, "but not a demigod. Not the developers' boss." |
| The architect decides alone | False. "In modern organizations there is no architect who decides; it is the teams together with the architect. That is what is expected: the debate." |
| Where authority comes from | From how the architect solves and argues the analysis, not from rank. |
| Generalist or specialist | A generalist who relies on specialists. "Not a know-it-all"; need not know more about infrastructure than the DBA. |
| Gives orders or helps reason | Helps reason. Defines components and how they communicate; the internal implementation is resolved by someone else. |
| Level of abstraction | Works in the abstract, almost without code; the diagram is the tool to interact with the team. |
| Kind of decisions | Strategic decisions, which require reasoning. |

### Kruchten on the architect's life

> "The life of a software architect is a long and sometimes painful succession of suboptimal decisions taken partly in the dark." (Philippe Kruchten; "an old definition, but essentially still valid")

Interpretation: decisions are made by imagining scenarios; then comes the debate, but sometimes the architect "simply has to stay calm and make decisions". Decisions are about trade-offs, so none is perfect. Use the quote to explain why decisions are suboptimal and why there is always a trade-off, not to shut down discussion.

## 5. The five elements the architect uses

**Use when**: you want a checklist of the instruments an architecture effort should produce or use.

| # | Element | Original | Purpose | Where to go deeper |
|---|---|---|---|---|
| 1 | Architecturally significant requirements (ASR) | Requerimientos significativos de arquitectura | What drives the decisions | [attributes-and-scenarios.md](skill-architecture-quality-attributes://references/attributes-and-scenarios.md) |
| 2 | Structures and views | Estructuras y vistas | Reason, communicate and negotiate | [structures-and-views.md](skill-architecture-views-uml://references/structures-and-views.md) |
| 3 | Tactics and mechanisms | Tácticas y mecanismos | The "tricks" to favor attributes | [tactics-overview.md](skill-architecture-quality-attributes://references/tactics-overview.md) |
| 4 | Architectural styles or patterns | Estilos o patrones de arquitectura | Proven families and recipes, for example layers | [styles.md](skill-architecture-styles-patterns://references/styles.md), [patterns.md](skill-architecture-styles-patterns://references/patterns.md) |
| 5 | Decision documentation (ADR) | Documentación de decisiones (ADR) | Transmit the "why" | [adr-format.md](skill-architecture-decision-records://references/adr-format.md) |

## 6. Examples that explain the concepts

**Use when**: you need an analogy to explain to stakeholders why the same functionality can lead to different architectures.

- Kitchens, boats, houses, a small footbridge versus the Golden Gate: same function, different characteristics depending on the scenario. A notebook or phone with a case or a screen protector: "you are evaluating scenarios... there is the trade-off."
- The bridge: it fulfils the same functionality over a stream or over a canyon. When you ask how much weight it holds or how safe it is, "I start measuring": that is where quality attributes appear.
- Login: "As a registered user, I want to log in using my email and password" is a functional requirement (it passes or it does not). Behind it there are unwritten questions ("how do I prevent someone else from accessing the account?") that are quality attributes (security).
- Constraints: "must run in Chrome", "must be in Docker", "use Rabbit".
- Distribution of a deployment such as two API instances behind nginx and N workers with RabbitMQ responds to performance and availability, not to the functional requirements [ASSUMPTION: illustrative example].

## 7. Pitfalls

**Use when**: reviewing an architecture write-up, a definition or a requirements analysis before sharing it.

| Pitfall | Why it is wrong | Do instead |
|---|---|---|
| "The architect is the boss" | It is a role; teams decide with the architect; authority comes from argument | Present analysis and trade-offs, invite debate |
| "Functional requirements determine the architecture" | They determine allocation of responsibilities (design) | Drive structure from quality attributes |
| Confusing a constraint with an attribute | A constraint is an imposed fact and is not negotiated; an attribute is measurable and favored with tactics | Classify each requirement with the procedure in section 3 |
| Defining architecture without "structures" or "reason" | The definition is central; key words carry the meaning | Keep: structures, reason, elements, relations, properties [ASSUMPTION: the advice to keep the exact key words] |
| "Because yes" justifications | Not valid; there is no reasoning to transmit | Say what you gain and what you give up |
| Choosing every attribute you can think of | "Short blankets": you cannot favor all | Pick one or two top attributes |
| Using yourself, the book or any authority figure as the argument | "Authority is not an argument. It is enough that you argue it." | Argue from facts and theory |
| Talking about language and classes | Below the architecture level | Talk about elements, relations, properties |
| Treating Kruchten as a reason not to discuss | The quote explains suboptimal decisions; it does not forbid debate | Use it to justify why trade-offs are unavoidable |
| Defining a quality attribute as "measurable and verifiable" | Some sources use that wording; the definition used here is "measurable or testable" | Use "measurable or testable" |

Explain well: a definition alone is not enough. Connect it to an example from the case and close with the trade-off.

## 8. Self-check

**Use when**: you want to verify you can explain these fundamentals without notes.

1. **Define software architecture and explain each key word.**
   The set of structures needed to reason about the system. Structures comprise software elements, the relations among them and the properties of both; the measurable properties are quality attributes. "Reason" includes deciding how to divide the system; structures can be defined before code exists and are communicated with views.

2. **What is the difference between architecture and design? Give an example.**
   Functional requirements drive allocation of responsibilities (SOLID, DIP, design patterns): design. Quality attributes drive the architecture: for example, load peaks lead to a queue with workers and compute copies, which changes components and relations.

3. **A requirement says "must run in Chrome". What type is it and what effect does it have?**
   A non-functional requirement of type constraint: an imposed fact the architect accepts and incorporates; it leaves no freedom of decision.

4. **Comment: "The architect is the developers' boss."**
   False. It is a role, "not a demigod". Teams decide together with the architect, who is a generalist relying on specialists; authority depends on how well the analysis is argued.

5. **What does Kruchten mean by "a long and sometimes painful succession of suboptimal decisions"?**
   Many decisions are made by imagining scenarios; then there is debate, but sometimes the architect must calmly decide. Since everything is a trade-off, no decision is perfect.

6. **Name the five elements the architect uses.**
   Architecturally significant requirements; structures and views; tactics and mechanisms; architectural styles or patterns; decision documentation (ADR).

7. **Name and describe the three high-level structures.**
   Modules: implementation units with a cohesive set of responsibilities. Components and connectors: elements with runtime presence and their interaction. Allocation: mapping of the above to development organization, installation and execution environments.

8. **A problem statement requires "register a sale" and "support 5,000 sales per minute with latency under 200 ms". What does each determine?**
   The first is functional: a responsibility to allocate (design). The second is a performance quality attribute: it forces tactics and patterns (queue with workers, cache, compute copies) that change the structure, with a declared trade-off such as eventual consistency. Numbers are [ASSUMPTION].
