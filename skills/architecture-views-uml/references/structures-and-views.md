# Structures and Views

How to describe a software architecture as a set of structures, and how to communicate those structures to specific stakeholders through views (Views and Beyond).
Covers the three high-level structures (module, component-and-connector, allocation), what a view document contains, which view to show for each quality attribute, the module and deployment views in detail, how to turn an informal box-and-line sketch into proper views, pitfalls, and a self-check.
For the step-by-step procedure to draw the component-and-connector diagram itself, see [uml-component-diagram.md](uml-component-diagram.md).

## 1. Architecture, structure and view

**Use when**: you need precise definitions before documenting anything, or you must explain the difference between "what exists" (structure) and "how it is communicated" (view).

### Definitions

| Term | Definition | Key point |
|---|---|---|
| Software architecture (arquitectura de software) | (SAP, Bass-Clements-Kazman) "The set of structures needed to reason about the system", comprising software elements, the relations among them, and the properties of both | When defining it in your own words, keep the three parts: elements, relations, properties |
| Structure (estructura) | A set of elements tied together by some kind of relation. "Structure: we have the software elements and the relations among them. That is the key" | A structure is what exists and is reasoned about |
| View (vista) | A representation of a coherent set of elements and their relations, from the perspective of those who write or read it | A view is how a structure is expressed and communicated |

### How the two relate

1. The structure is what exists and what you reason about; the view is the way you express and communicate it. Diagrams (UML) are only the medium: "the diagrams are to express these [...] they are talking about the structures, really".
2. Do not define an element by its drawing. If asked what a module is, "we cannot say it is something like a package or a square".
3. Structures are defined and reasoned about before code exists: "The software does not exist yet. It may not exist, but it will exist."
4. Every view is a model, and every model focuses on something (like a force-vector diagram: you do not draw every force in the universe). In Views and Beyond each view is a "photo" of the "film" that is the software. There is no view that shows everything: "There is no view you can call the view that sees everything."
5. Every view has a purpose and an audience (stakeholder, interlocutor / interesado): "Each view will have a goal, but also an interlocutor." Infrastructure people do not need what designers need; views are used to negotiate and communicate.
6. Therefore, whenever you document a view, state which view it is and who it is for: "the view has the UML, but it also has to say who it is for. Views and Beyond has that, the stakeholder, very important, which 4+1 also has."

## 2. The three high-level structures

**Use when**: deciding which kind of structure answers the question at hand (code organization, runtime behavior, or infrastructure), or when asked to name and describe the structure categories.

| Structure | What it describes | Typical elements | Shown with | Audience / attributes |
|---|---|---|---|---|
| Module (módulos) | Implementation units that provide a cohesive set of responsibilities: "how the code is organized" (grouped "for a reason", not at random). It is "dead" code: organization, no interaction | Packages and modules; decomposition, uses, class, layers | Module views: decomposition, uses, generalization, layers, data model. Classes are already design level | People who work with the code; modifiability and portability |
| Component-and-connector, C&C (componentes y conectores) | Elements with a runtime presence and how they interact: client/server, concurrency, processes. "The most alive element" | Processes, threads, services, etc. | UML component diagram: components, provided/required interfaces, ports, connectors, stereotypes, internal view | Architecture discussion; this is the view you will usually draw for a design |
| Allocation (asignación) | Mapping of the previous structures onto the development organization, installation, and execution environments | Components and hardware | Deployment: nodes and artifacts with a deploy dependency; deployment file structure | Infrastructure. Usually simple to draw |

Short answers:

- "Define the categories of structures": "Modules, components and connectors, allocation." / "Three big structures are described: modules, components and connectors, and allocation."
- "List the views and sub-views with UML": "Modules: decomposition (package diagram of decomposition), uses / layers (package diagrams showing dependencies, class diagram); component-and-connector diagram; deployment diagrams."
- "List the structures and the kind of elements in each": "Modules: decomposition, uses, class, layers / Components and connectors: processes, threads, services, etc. / Allocation: deployment, components and hardware. Work assignment and implementation can also be included but they are not central."

[BEYOND THIS GUIDE] Some sources add "implementation" and "work assignment (Conway's law)" under allocation. Both are admitted as "not central"; this guide develops only deployment, and Conway's law is out of scope.

## 3. What a view document contains (Views and Beyond)

**Use when**: writing the documentation package for a view, or deciding in which section a given piece of information (a decision, an extension point) belongs.

### The six elements of a view

Always list all six. (Some sources list five and omit Related Views; the standard list has six.) The one-line meanings below come from common use of the model; those beyond this guide's core are marked.

| Element | What it is | Note |
|---|---|---|
| Primary Presentation | The main diagram of the view (UML), with its notation | Meaning [BEYOND THIS GUIDE], minimal |
| Element Catalog | Textual description of the elements in the diagram (a dictionary): what each module/component does, its interfaces | Same concept appears in the view templates below |
| Context Diagram | How what is documented sits inside its environment (what is outside and what connects to it) | Meaning [BEYOND THIS GUIDE] |
| Variability Guide (guía de variabilidad) | Variation points: how what is documented is configured or changed. Example: how to change the logger so it supports another persistence mechanism is documented here, consistent with the list | |
| Rationale (fundamentos o justificación, design rationale) | Justification. Architecture decisions are documented here: "In Views and Beyond, architecture decisions are documented in the 'Design Rationale' section" | Link your ADRs from here |
| Related Views | Parent, child, or related views (refinement) | The template calls it "Related views" |

### Two templates with similar but different names (do not mix them)

- **Merson view template**: title and short description; primary presentation (structural diagram); Element Catalog; Behavior (behavior diagrams, optional); Related ADRs; Related views. Its "seven tips":
  1. Include a notation key (legend).
  2. Use different symbols for different element types.
  3. Keep symbols consistent.
  4. State the style or pattern used.
  5. Do not use double-headed arrows in call-return.
  6. Update or delete old diagrams.
  7. Use refinement to avoid huge diagrams.
- **SADP 2.0 template** (a software architecture document template for a full project): context diagram; module views (decomposition, uses, layers); C&C view; allocation views (deployment, installation). Each with primary presentation, element catalog, and design decisions.

### Minimum for a single design step

When you document one view as part of a design (see [uml-component-diagram.md](uml-component-diagram.md)), the minimum is: view name + stakeholders + diagram + one line of rationale (which quality attribute it shows). [BEYOND THIS GUIDE] The "Beyond" part of Views and Beyond (context, mapping between views) is not developed here; some sources say every view carries a legend and that "Beyond" means context, mapping and rationale. The list that matters is the six elements above.

## 4. Which view to show for which quality attribute

**Use when**: you have chosen your dominant quality attributes (see skill-architecture-quality-attributes://references/attributes-and-scenarios.md) and must decide which view will best show how the design satisfies them.

| If the problem or attribute is... | Show this view | What you reason about there |
|---|---|---|
| Modifiability (modificabilidad) / impact of change / maintainability | Module: uses (and layers) | Who depends on whom; what breaks if a module changes. "Module decomposition, hierarchical structure of modules / Module uses / layers: impact of change" |
| Organizing code into namespaces | Module: decomposition (nested packages or nesting notation) | Module hierarchy; cohesion |
| Code reuse | Module (layers or uses) and C&C | |
| Performance | C&C and deployment | Runtime elements, communication, copies, queue, cache; which node runs what |
| Availability (disponibilidad) | C&C and allocation (deployment) | Visible redundancy and replicas |
| Security (seguridad) | Deployment, and possibly C&C | Where each node/zone is; who authenticates and what the token crosses |
| Interoperability (interoperabilidad) | C&C | Elements and communication mechanisms |
| Impact of synchronous vs asynchronous communication | C&C, marking the type on the connector when it is not synchronous | Communication mechanism |
| Virtual machines and containers in production | Allocation (deployment) | Nodes and artifacts |
| Deployability (deployabilidad) | Allocation (deployment) | Which artifact runs on which node; how many environments. [ASSUMPTION] the common references give no view for deployability; this is an elaboration |

One-line rule: Modifiability goes to module uses (and layers); Performance to C&C and deployment; Availability to C&C and allocation (deployment); Security to deployment (and possibly C&C); Interoperability to C&C; Organizing the code to module decomposition. This is "only a guide, but it really depends on what you want to show".

### What each view communicates (standard wording)

- **Decomposition**: "hierarchical organization of modules; it communicates the module structure and lets you evaluate cohesion."
- **Uses**: "dependencies at module level (not at runtime); lets you evaluate the impact of change."
- **C&C**: "runtime elements and the communication mechanisms."
- **Deployment**: "the relation between platforms and the components and artifacts deployed on them."

### Typical tactic-to-view placements

- Where to justify the active redundancy tactic for availability: C&C and deployment.
- Where to justify the multiple copies of computation tactic for performance: C&C and deployment.
- Where to reason about the Layers pattern: module view.
- Where to document a CQRS decision: C&C (command API, query API, broker with queue, two databases, ports with HTTP and AMQP). See [uml-component-diagram.md](uml-component-diagram.md).

## 5. Module views in detail

**Use when**: the attribute is resolved in the code (modifiability, portability, code organization) and you need to draw decomposition, uses, or layers.

A module view looks like a package diagram, but "there may not even be source code yet": you think in modules and responsibilities (presentation, application, repositories, business logic), "the language does not matter". Typical representations: decomposition, uses, generalization, logical layers, and data model. It "could include classes. It is not necessary [...] that could already be design level".

| Sub-view | What it shows | How to draw it | What it does NOT show |
|---|---|---|---|
| Decomposition (descomposición) | Hierarchy: which module is composed of other modules; cohesion | Packages inside packages, or UML nesting notation (circle with a cross, the containment connector on the container side). Established practice draws the nesting connector | Who uses whom: there are no use arrows |
| Uses (uso) | "A dependency view that shows the usage, the direction of dependency between modules" | Packages with dashed open-arrow dependencies; stereotype usually `use`, but any stereotype works as long as dependency and direction are shown. Arrow goes from user to used | Runtime interaction |
| Layers (capas) | Special case of uses: "it is like a layer diagram" | Packages (optionally stereotyped as layer) joined by `allowed to use`, always in one direction | Runtime flow |

Layers rules:

1. "Elements in a layer communicate with their peers and with elements of lower layers. Strict means only the immediately lower layer. Relaxed means any lower layer, and the idea is to avoid entanglement."
2. Layer bridging (puenteo, skipping a layer) "is what you must try to avoid".
3. Always draw the direction of `allowed to use`. A layers diagram without the direction of dependencies is missing information and "could be confused with a component diagram".
4. Example of misuse: three packages Controllers, DomainEntities, and DAL, where a dashed arrow goes from Controllers around DomainEntities straight to DAL. That is layer bridging: "it is doing layer bridging and that makes it not very modular". DAL depending on domain entities is fine (dependency inversion is OK); the layered style "in principle favors [testability and modifiability], but it may not".

Modules versus packages: "Why don't we talk about packages here? Because when you design structures and communicate the view, there may not even be source code yet. So we are at an architecture level, not at a namespace level." A module is a structure reasoned about by responsibilities; a UML package is only one way to draw it. A code folder is not necessarily a component.

For a monolith or modular monolith, "the deployment diagram adds little because there is a single deployment unit"; the module view and the C&C view add more: "two different photos".

For the Layers pattern itself see skill-architecture-styles-patterns://references/patterns.md.

## 6. Component-and-connector view in brief

**Use when**: the attribute is resolved at runtime (performance, availability, integration, security) and you need the vocabulary of a C&C view. The full drawing procedure is in [uml-component-diagram.md](uml-component-diagram.md).

| Element | Meaning |
|---|---|
| Required interface (interfaz requerida) | "It is like the mouth. [...] it means I will not accept just anything. I will accept something of a certain format." Drawn as a half-circle (socket) |
| Provided interface (interfaz provista) | What the component exposes. Drawn as a full circle (lollipop) |
| Port (puerto) | "These little squares [...] are called ports; they may have nothing explicit, no stereotype, but they are used to separate, like a membrane, the component from another external one." Not an operating-system port or a Docker port |
| Connector (conector) | Dependency or delegation (stereotype `delegate` toward an internal component) |
| Stereotype (estereotipo) | Extends UML; any stereotype can be used |
| Internal view | "Double click" on a component shows its internal components |

Example: a vaccination scheduling system, discussed first "with an architect's head" as a C&C diagram (a component that receives bookings, another that processes them, the interface as the contract), and only then refined into classes ("sometimes it is the other way around").

The exact drawing of provided (circle) and required (half-circle) is the standard UML notation, as in worked example A, where a `webapp` component requires (socket) the interface that `negocio` provides (lollipop).

## 7. Allocation and deployment view

**Use when**: the question is about infrastructure: nodes, environments, virtual machines, containers, replicas across machines, network zones.

1. Node (nodo): "anything that has speed, memory, or processing power"; a physical runtime element with memory and sometimes processing.
2. Typical example: an Internet user PC node, an Application server node containing an execution environment, and a Database server node; artifacts linked to nodes with a `deploy` dependency.
3. Deployment file structure: the deployable files (for example `.ear`, `.jar`, `.war`) are artifacts.
4. Notation: node box; artifact joined to its node by a `deploy` dependency; `executionEnvironment` stereotype for runtimes inside a node.
5. When to prefer it: VMs and containers, deployability, security zones, physical redundancy. When it adds little: a monolith with a single deployment unit.
6. A deployment view is an admissible alternative to C&C for the design's main view, but choose it as the main view only when the case justifies it; the usual main view for service-style designs is C&C.

## 8. Where to start: modules or components

**Use when**: you are beginning a design and do not know which view to draw first.

There is no fixed order.

- One argument is to start with modules because they are "more global". The reverse argument: "I honestly don't know which architectural style I will use yet; the only thing I know is that data comes in here and has to end up there. Wouldn't a component diagram be right?"
- "If we think in detailed design, first comes the code and then the components. If we think in architecture, it is the other way round."
- You can think top-down or bottom-up. It depends on the attribute: "to favor a quality attribute I must apply such a tactic, and that tactic determines the players, it determines the components. But there may also be cases where the module view is the most adequate."

Practical rule [ASSUMPTION, derived from the above]:

| Attribute is resolved... | Start with |
|---|---|
| At runtime (performance, availability, integration, security) | C&C |
| In the code (modifiability, portability) | Module (uses) |

## 9. Converting an informal diagram into Views and Beyond views

**Use when**: you inherit a box-and-line sketch (from a whiteboard, a wiki, a legacy document) and must document it properly with UML views.

### Procedure

The step wording is an [ASSUMPTION] derived from worked solutions; the results follow established practice. The output always contains module decomposition, module uses, C&C and, only if infrastructure data exists, allocation (deployment). Never sequence or class diagrams.

1. **Read the legend of the sketch.** Map each symbol to a structure. Example legend: oval = Module, arrow = Dependency, rectangle = Service, dashed arrow = https. Ovals are modules; rectangles are services (runtime elements); https arrows are runtime connectors.
2. **Decomposition (module)**: what contains what. Draw packages with the nesting connector.
3. **Uses (module)**: the dependency arrows between modules, with their direction of use.
4. **C&C**: the services and runtime connectors with their protocol (for example `https`), using the component symbol and a `service` stereotype.
5. **Allocation**: only if the sketch shows nodes, servers, containers. Otherwise write explicitly "no information for allocation".
6. **What each view communicates**: one sentence per view (see section 4).

### Worked example A: webapp and business layer

Sketch: two rounded components, `webapp` (packages `com.app.web.ui`, `.pages`, `.ctrl`, `.util`) and `negocio` (business: `com.app.negocio.fachada` with a circular interface, and `fachadaImpl`). Legend: component, provided interface (circle), package, dependency.

| View | Result |
|---|---|
| Decomposition | Root `com.app` (stereotype `orgroot`); `com.app::negocio` contains `fachada` and `fachadaImpl`; `com.app::Web` contains `Web::ui`, which contains `ctrl` and `util`. Containment drawn with the nesting connector; no use arrows |
| Uses | `pages` to `ctrl` to `util` (dashed open-arrow dependencies); `ctrl` and `util` use the interface (circle) of `fachada`; `fachadaImpl` points to `fachada` with a dashed closed-head arrow (reading of the image: realization of the interface [ASSUMPTION]). The web UI knows the facade, not the implementation, which protects modifiability |
| C&C | Two components, `webapp` and `negocio`, joined by the interface: socket on `webapp`, lollipop on `negocio`, dashed dependency from `webapp` to `negocio` |
| Allocation | "No information available" |

Uncertain point in the source: the sketch contains `com.app.ui.pages` (and the uses view includes it), but the reference decomposition draws only `ctrl` and `util` under `Web::ui`. Include `pages` in the decomposition.

### Worked example B: App, Features, API

Sketch: App contains Features, which contains Catalog, Customer, Sales; APIImplementation holds the API module; dashed https arrows go from APIImplementation to each service.

| View | Result |
|---|---|
| Decomposition | App nests API; App nests Features; Features nests Catalog, Customer, Sales (all packages) |
| Uses | API uses Catalog, API uses Customer, Customer uses Sales (dashed open arrows between packages) |
| C&C | Four components stereotyped `service` with the component icon (APIImplement, Catalog, Sales, Customer), joined by dashed `https` connectors |
| Allocation | No nodes in the sketch, so none |

Uncertain point in the source: the sketch also has a dependency arrow from API to Sales, which the reference uses view does not draw (it draws Customer to Sales). In a case like this, draw the dependencies the sketch shows and state the assumption.

## 10. Writing a view well

**Use when**: reviewing any view before you hand it over.

1. **Tie every claim to the requirements**: fact from the problem statement, theoretical background, conclusion.
2. **State assumptions first** (volume, SLA, team size). It also makes the documentation easier to review.
3. **Name the cost**: every decision favors some attributes and complicates others; the trade-off is where much of the design's value lies.
4. **One stereotype per element and a protocol on every line**: element type (`component`, `queue`, `database`) and protocol or connector type on each connection (HTTPS, AMQP, TCP/SQL).
5. **Do not mix views in one diagram**: a module view has no servers or load balancers; a C&C view has runtime components and connectors, no classes or inheritance (and no physical nodes unless a second diagram is labelled as another view). If you use two views, keep them separate and titled.
6. **Legend**: include a notation key; use distinct symbols per element type, consistently.
7. **Partial detail is fine if declared**: "This has a lot of detail. I will do one part."

## 11. Pitfalls

**Use when**: double-checking a view or a set of views for the mistakes reviewers flag most.

| Pitfall | Why it is wrong / what to do instead |
|---|---|
| Choosing a view out of habit, without saying which view and for whom | State the view, the stakeholders, and why it serves the attribute |
| Believing one view shows everything | "There is no view that sees everything." Declare what part you detail |
| Confusing a module with a package or folder | A module is a structure of responsibilities; a code folder is not necessarily a component |
| Mixing views (layers and execution flow in the same drawing) | Static code structure and runtime dynamics are different views |
| Putting programming language, classes, or paradigm in an architecture diagram | "Presenting the language and counting classes, no, never." A component diagram can be made "without the code existing, without having defined the language or the paradigm" |
| Drawing sequence diagrams as the architecture view | "Sequence, no." Component diagrams are the expectation. (A full project document may include sequence diagrams of main flows, but they do not replace the view) |
| Drawing Layers without the direction of use | Missing information; always draw `allowed to use` one way, no bridging |
| Confusing tactics, technologies, and the view | The view documents decisions; it does not replace the chain attribute, category, tactic |
| Interface as a "bare arrow" | "Is this diagram missing an interface?" If there is a special format between components, there is an interface |
| Leaving the diagram for the end | Budget real time for it; a diagram rushed at the end loses most of its value |
| Messy or incomplete diagrams, unstated assumptions | Diagrams must be "complete, tidy and clear" and assumptions must be stated |

## 12. Self-check

**Use when**: verifying that you can apply this material without notes.

1. **Define architecture per SAP and describe the three structures with their element types.**
   Architecture is the set of structures needed to reason about the system: software elements, their relations, and the properties of both. Modules: implementation units with cohesive responsibilities (decomposition, uses, classes, layers: packages and modules). C&C: elements with runtime presence and their interaction (processes, threads, services). Allocation: mapping to development organization, installation and execution environments (deployment: components and hardware; work assignment and implementation can be named "but are not central").

2. **What is the difference between structure and view?**
   The structure is the set of elements and relations; the view is the representation of a coherent set of them from the perspective of whoever writes or reads it. A module is a structure, not a package or a square.

3. **Which view would an architect use to reason about modifiability? Draw something that shows the tactics "use an intermediary" and "restrict dependencies".**
   Module uses (with layers), because it shows static dependencies between modules and lets you evaluate the impact of change. Drawing: packages presentation, business, and data with dashed open-arrow dependencies in one direction only (restrict dependencies: each package uses only the one below, no arrow skipping a layer); between the controller and the business package, a facade as intermediary with a provided interface (circle) that hides its implementation, like `fachada` / `fachadaImpl` in worked example A (use an intermediary). Closing sentence: a change in the implementation does not reach the controller because it depends on the interface. Add a legend.

4. **Name the elements of a view in Views and Beyond.**
   Primary Presentation, Element Catalog, Context Diagram, Variability Guide, Rationale, Related Views. When documenting a design view, also name the stakeholders.

5. **Which views for performance, availability, security, and interoperability?**
   Performance: C&C and deployment (runtime elements, communication, copies, queue, cache, which node runs what). Availability: C&C and deployment (visible redundancy and replicas). Security: deployment and possibly C&C (node location, who authenticates, what the token crosses). Interoperability: C&C (communication mechanisms).

6. **You get a sketch with ovals labelled Module, rectangles labelled Service, and https arrows. What do you deliver?**
   Decomposition (packages with nesting), uses (dependencies with direction), C&C (`service` components with `https` connectors) and, because there are no nodes, "Allocation: no information".

7. **Do you start a design with modules or with components and connectors?**
   No fixed order. In architecture you usually start with runtime behavior (C&C), because the tactic that favors the attribute determines the components; if the attribute is resolved in the code (modifiability), start with modules.

8. **System W has WAdmin and WPortal. WPortal accesses a database and infrastructure services that must be portable across operating systems, and its Logging module writes to a file but must be extensible to other destinations. (a) Which view for portability? (b) For the impact of changes to WPortal? (c) Where do you document how to extend the logger?**
   (a) Module structure, layers view: a platform-abstraction layer isolates domain code from the operating system; draw it with packages stereotyped as layer and `allowed to use` in one direction, not with classes. (b) Module uses: shows which module depends on which and how change propagates. (c) In the view's Variability Guide, which explains the extension points.

9. **Traffic peaks of 10x on tracking, deferred notifications, and external providers. Which view, and what must the diagram contain?**
   C&C, for development and operations stakeholders, because performance is reasoned at runtime. Include the component symbol, interfaces with domain names, ports with protocol, internal components one level deep, the queue drawn as `queue`, and one sentence per attribute. A flowchart with load balancer, two instances, cache, broker and workers is only a starting point.

10. **In which views would you justify "active redundancy" for availability, or "multiple copies of computation" for performance?**
    C&C and deployment in both cases: they show the runtime replicas and where they run.

11. **What is missing from a Layers diagram that only shows stacked boxes?**
    The direction of dependencies (`allowed to use`); without it, it could be confused with a component diagram and bridging cannot be detected.
