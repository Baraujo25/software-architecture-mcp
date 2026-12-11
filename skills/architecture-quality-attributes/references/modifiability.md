# Modifiability

This reference covers modifiability (modificabilidad), the attribute with the most weight in this guide: its definition and associated concepts (cohesion, coupling, module size, binding time), its development-time scenario, the complete tactic tree, the patterns that apply each tactic (Layers, Pipes & Filters, Pub/Sub, adapter, proxy, Strategy) and the trade-offs to declare.
Use it in the steps "Identify dominant quality attributes + scenarios", "Choose an architectural style", "Record architecture decisions (ADRs)", "Document a view" and "Apply tactics" whenever the requirements say the system must evolve frequently or that changes propagate.
For the selection method see [attributes-and-scenarios.md](attributes-and-scenarios.md); the closely related attribute is integrability, see [integrability-interoperability.md](integrability-interoperability.md).

## 1. Definition and how it is measured

**Use when**: you must define modifiability, reason about why a change is expensive, or choose the measure for its scenario.

- **Definition**: the degree to which the system allows changes to be made **minimising the risk and cost of change**; measurable by degree.
- **What counts as a change**: adding, modifying or removing functionality, fixing defects, improving another attribute, or incorporating new technologies or platforms.
- **Four associated concepts** (the tactic categories come from them):

| Concept | Meaning | Direction | Associated category |
|---|---|---|---|
| Cohesion (cohesión) | How related the responsibilities of a module are | Higher is better | Increase cohesion |
| Coupling (acoplamiento) | Probability that a change propagates between modules. Can be syntactic, behavioural or data coupling, at coding time and at runtime | Lower is better | Reduce coupling |
| Module size (tamaño de los módulos) | The bigger, the harder to change | Smaller is better | Split module |
| Moment of the change in the life cycle (compile, deploy/initialisation, runtime) | When the binding is fixed | "The later the better" | Defer binding |

- These are applied **at the level of responsibilities**, not classes or packages: "the same good old principles", applied to the relationships between units with responsibility.
- **How it is measured**: in the development environment, by **time or cost** of the change (person-days), foreign modules touched, modules redeployed, always with a range.
- **It is not free**: "the short blanket, always": investing in modifiability where there is no problem neglects another attribute. It is sometimes called "maintainability" (mantenibilidad).
- **The book's four planning questions** (SAP 4th ed., sometimes quoted verbatim in a problem statement): What can change? What is the likelihood of the change? When is the change made and who makes it? What is the cost of making the change? They turn "I want it flexible" into an evaluable scenario: the response measure is the cost.

## 2. Scenario template and worked scenarios

**Use when**: you have chosen modifiability and must write its 6-part scenario.

The general shape: source a developer; stimulus wants to include a change; environment design/development time; response the change is made; measure time or cost. Because the environment is development, the measure is **time or cost with a range**, never latency.

```
Attribute:   Modifiability
Stimulus:    <request to add/modify a rule, provider, feature>
Artifact:    <module or service that should absorb the change>
Environment: <development time, with the platform in production>
Response:    <change made, tested and deployed without touching modules X, Y>
Measure:     <<= N person-days; 0 foreign modules modified; 1 service redeployed> [ASSUMPTION]
```

**MediTurno** (numbers [ASSUMPTION])

| Part | Value |
|---|---|
| Source | Development team, at the request of a clinic or because of a commercial agreement |
| Stimulus | Request to add a particular rule (e.g. a new cancellation rule) to the scheduling logic |
| Artifact | Scheduling and Agenda service and the clinic rules |
| Environment | Development time, with the platform in production |
| Response | The change is made, tested and deployed without touching or redeploying Payments or Notifications |
| Measure | <= 3 person-days; 0 foreign modules modified; only 1 service redeployed, with rollback possible |

**EventHub**

| Part | Value |
|---|---|
| Source | Business, via the development team |
| Stimulus | Add payment provider B |
| Artifact | Payments module |
| Environment | Development, with the system in production |
| Response | A new IPaymentGateway adapter is added, registered by configuration and deployed without touching Events or Registrations |
| Measure | 0 lines modified in Events and Registrations; maximum 10 person-days [ASSUMPTION] |

## 3. Complete tactic tree

**Use when**: you must pick and name a modifiability tactic in the chain attribute -> category -> tactic.

### 3.1 Tree

"Increase cohesion is a category, where there will be tactics that minimise the side effects of change. Reduce coupling tries to reduce the module's dependency. And the other, defer binding, tries to make modifications as late as possible... **this is a decision tree. I don't have to apply all of them.**"

```
MODIFIABILITY
├─ INCREASE COHESION (Aumentar cohesión) -> minimise side effects of change
│  ├─ Split module (Dividir módulo)
│  └─ Redistribute responsibilities (Redistribuir responsabilidades)
├─ REDUCE COUPLING (Reducir acoplamiento) -> reduce dependency between modules
│  ├─ Encapsulate (Encapsular)
│  ├─ Use an intermediary (Usar un intermediario)
│  ├─ Abstract common services (Abstraer servicios comunes)
│  └─ Restrict dependencies (Restringir dependencias)
└─ DEFER BINDING (Diferir enlace) -> make the change as late as possible
   ├─ Component replacement (Reemplazo de componentes)
   ├─ Compile-time parameterization (Parametrización)
   ├─ Aspects                                              [book only (SAP)]
   ├─ Configuration-time binding (Archivos de configuración)
   ├─ Resource files (Archivos de recursos)
   ├─ Discovery
   ├─ Interpret parameters (Intérpretes, scripting)
   ├─ Shared repositories                                  [book only (SAP)]
   └─ Polymorphism (Polimorfismo, e.g. Strategy)
```

### 3.2 Tactic table

| Category | Tactic | What it does | Example in a system | Technology / pattern | Trade-off |
|---|---|---|---|---|---|
| Increase cohesion | Split module | "Refactor the module to increase cohesion"; "splitting a module, something as simple as that, can be a tactic" | A class with too many responsibilities is split into three (established reading) | Pipes & Filters; MVC (model, view, controller) [ASSUMPTION: no established reading for MVC] | More modules to manage |
| Increase cohesion | Redistribute responsibilities | "I group responsibilities instead of splitting... I can do the inverse process"; "create two modules where one module does one thing". SAP 3rd ed. alias: increase semantic coherence | Regrouping misplaced responsibilities | MVC | — |
| Reduce coupling | Encapsulate | "Introduce an interface in a generic sense to remove the dependency between implementations" (an explicit contract) | IPaymentGateway interface | Dependency injection, Strategy; each Pipes & Filters filter "does not know where it comes from or where it goes" | — |
| Reduce coupling | Use an intermediary | "Similar, but not the same... I add some intermediary responsibility" (a component with its own responsibility that resolves differences between A and B; "similar to what we used with DIP") | Adapter between the system and a payment provider absorbs the provider's API changes; Adapter class between A() and C() because C() changes often; adapter that captures duplicated errors of a library and throws a single exception | Adapter, proxy, wrapper; Pub/Sub (the pattern is Pub/Sub, the tactic is use an intermediary); gateway/facade | Latency by indirection; one more component; possible point of failure |
| Reduce coupling | Abstract common services | "Create a new abstraction that hides the implementation of modules with similar responsibilities... queues, cache, logs; validating the JWT" | Common module for queues, cache, logs, JWT validation; "a microservice can be that common service" | Common module / microservice | **Concentrates risk**: "if one of these things changes, I affect all components" |
| Reduce coupling | Restrict dependencies | "Reduce visibility, restrict access, authorisation to services. It is defensive" | Each layer uses only the one immediately below; services exposing only their domain interface, with no direct access to other services' data | Layers ("pure modifiability"); modules with interfaces | Layer bridging reduces modularity; more components in the middle, more complex; possible point of failure; may hurt performance (indirection) |
| Defer binding | Component replacement | "Component replacement... at deploy time, before starting the system" (replace a DLL, copy a TypeScript file). Can also happen at compile time | Angular production vs development build | — | — |
| Defer binding | Compile-time parameterization | "I can parameterise"; "it reads a parameter... loads a given strategy". The English name appears only in the book's tree | Clinic rules read from parameters; adapter registry configured at start-up | — | Configuration errors appear only at start-up |
| Defer binding | Aspects | Book only (SAP); rarely used in practice | — | — | — |
| Defer binding | Configuration-time binding | "Change configurations"; "take a configuration from the environment" | Per-clinic rules read from configuration rather than code | Configuration files, environment variables | — |
| Defer binding | Resource files | "Resource file" | — | — | — |
| Defer binding | Discovery | "Doing discovery"; in integrability "it precisely allows deferring bindings" | Choose the destination at runtime | — | — |
| Defer binding | Interpret parameters | "Some interpreter, scripting type"; "it can have interpreters" | — | Interpreters, scripting | — |
| Defer binding | Shared repositories | Book only (SAP); rarely used in practice | — | — | — |
| Defer binding | Polymorphism | "Polymorphism, for example... Strategy, where I can change the behaviour" | Proxy with in-memory or on-disk DB chosen polymorphically (established reading) | Strategy, dependency injection | — |

**Plugins, reflection and publish/subscribe** are also runtime binding techniques; they are not leaves in the book's tree.

### 3.3 How established each leaf is

| Leaves | Status |
|---|---|
| Split module, redistribute responsibilities, encapsulate, use an intermediary, abstract common services, restrict dependencies, component replacement, parameterization, resource files, discovery, polymorphism | Well established |
| Configuration-time binding, interpret parameters | Less common (usually said as "configuration files", "interpreters"); English name from the book |
| Aspects, shared repositories | Book only (SAP) |

Some versions of the tree read "Couple-Time Parameterization", almost certainly a typo for Compile-Time.

### 3.4 Defer binding: three moments

Choose this category when the requirements ask for configurability as late as possible: "it asked for the system to be configurable... as much at runtime as possible... I would choose defer binding among the modifiability tactics; then I have to look inside."

| Moment | Examples |
|---|---|
| Compile time | Angular with production and development environments: the build generates one configuration or the other; component replacement and parameterization can also happen at compile time |
| Deploy / initialisation | Component replacement (replace a DLL, copy a TypeScript file), parameterization, configuration and resource files; "take a configuration from the environment" |
| Runtime | Plugins, reflection, publish/subscribe, polymorphism (Strategy), interpreters, discovery; configure behaviour at runtime |

A common mislabel in diagrams of the tree: "This that says compile time is actually component replacement... component replacement is the tactic." Component replacement applies at compile time and also at deploy/initialisation.

Runtime example: a system with internal and external users where an internal user "impersonates" a client to reproduce a report the client cannot see.

### 3.5 Name equivalences

Common usage mixes SAP 4th ed. names with 3rd ed. aliases: in the 3rd edition "reduce module size" is the category that contains split module (split module is associated with size), and "increase semantic coherence" is the equivalent of redistribute responsibilities. If a problem uses those names, write "redistribute responsibilities (increase semantic coherence)". The 3rd edition category structure beyond these aliases is [BEYOND THIS GUIDE].

**Encapsulate vs intermediary**: encapsulate defines an explicit interface (a contract); the intermediary is a component with its own responsibility that resolves differences between A and B.

## 4. Requirement phrases that signal modifiability

**Use when**: underlining the requirements text to decide whether modifiability is dominant.

| Phrase in the requirements | Reading |
|---|---|
| "Must evolve frequently, adding new event types, validation rules, integrations and reports" | Modifiability -> reduce coupling |
| "Needs to add new functionality frequently" | Modifiability |
| "A change in the scheduling logic can affect the payments module or notifications"; a change propagates to several entities, functions and layers | Modifiability (change propagation): increase cohesion and reduce coupling |
| Changes are "slow and risky" | Modifiability |
| "Each clinic has particular rules and new commercial agreements appear" | Modifiability -> defer binding (parameterization, configuration) |
| "Configurable as late as possible, at runtime" | Modifiability -> defer binding |
| "Change provider", integration "as decoupled as possible" | Modifiability (and integrability) -> use an intermediary |
| The provider versions its API and calls are scattered | Modifiability -> use an intermediary (adapter) |
| Control visibility between modules so a change has the least impact | Modifiability -> restrict dependencies |
| Old and new implementations must coexist and be selectable at runtime without clients noticing | Modifiability -> intermediary + defer binding |
| Redeploy caused by an external API change | A common reading is modifiability |

## 5. Patterns and technologies that realise these tactics

**Use when**: moving from tactic to pattern, view and design element.

| Pattern / mechanism | Modifiability tactic | Notes |
|---|---|---|
| Layers | Restrict dependencies (each layer uses the one immediately below) | "Pure modifiability"; indirection penalises performance; layer bridging reduces modularity; strict vs relaxed; useful for teams specialised by technology. Always draw the direction of use between layers |
| Pipes & Filters | Encapsulate (each filter knows nothing of source or destination) and split module | Also performance through concurrency between filters |
| Pub/Sub | Use an intermediary | The pattern is Pub/Sub; the tactic is use an intermediary. Pub/sub beats point-to-point for new consumers of the same information "because it has no impact on maintainability"; point-to-point when each consumer gets different information |
| Adapter, proxy, wrapper | Use an intermediary | — |
| Dependency injection, Strategy | Encapsulate; defer binding (polymorphism) | — |
| Feature flags | Deployability (related to defer binding) | Established practice classifies flags under deployability |
| MVC | Increase cohesion (split module / redistribute responsibilities) and use an intermediary (the controller) | [ASSUMPTION: no established reading] |

**Webhooks and Pub/Sub, split criterion**: some readings label webhooks "Modifiability – Publish subscriber", another "Performance, publisher-subscriber pattern", and another treats a webhook as introduce concurrency (performance). Name the Publish/Subscribe pattern and justify with the attribute of the case: modifiability if the point is adding consumers without touching the producer (intermediary); performance if the point is not blocking.

**View to reason about modifiability**: the module view (decomposition, uses, layers), because it shows which module depends on which and lets you assess the impact of a change. UML: packages for the layers with `<<allowed to use>>`, and the adapter as a marked intermediate package.

**Ready-made decision (restrict dependencies / intermediary)**: when the solution "must evolve frequently": Modifiability -> Reduce coupling -> Restrict dependencies (alternatives: use an intermediary, abstract common services, or defer binding with polymorphism). (+) A change in one service affects the rest minimally; areas grow autonomously. (-) More components in the middle and a more complex solution; possible point of failure; may affect performance (indirection). Draw services exposing only their domain interface and calling each other through it, with no direct access to another's data.

## 6. Worked examples

**Use when**: you want a reference solution to imitate.

- **How to phrase it**: "modifiability, comma, reduce coupling, then restrict dependencies. And with that we would do it in such and such a way"; "in favour of reducing coupling, we will implement abstract common service".
- **Agrotrack ADR-3**: the requirements say "the platform must evolve frequently". Decision: reduce coupling so areas evolve independently; "for me, restrict dependencies; doing something with a common service can also work; you have to justify it well... someone else could say defer binding, using polymorphism". Costs: "always increasing complexity... a possible point of failure... it can hit performance"; abstract common services concentrates everything in one module and "if one of these things changes I affect all components". Well-argued trade-offs carry a lot of weight in a design review. There is no single solution.
- **EventHub, new payment methods** (one possible answer): Modifiability -> Reduce coupling -> Encapsulate and Use an intermediary (IPaymentGateway interface and one adapter per provider); Modifiability -> Defer binding -> Parameterization (adapter registry by configuration at start-up); use an intermediary with Pub/Sub between the Core and Notifications. Costs: one more layer, the common model may not cover a provider's exclusives, configuration errors appear only at start-up, latency and duplicates.
- **MediTurno tactics**: Defer binding -> Parameterization or configuration files (per-clinic rules read from configuration, not code) and Reduce coupling -> Restrict dependencies.
- **Pipes & Filters**: apply encapsulate to each filter and split the module.
- **Layers**: layer A may use layer B (`allowed to use`); strict vs relaxed.
- **Abstract common services**: queues, cache, logs, JWT validation in a common module.
- **Modifiability vs integrability**: reducing dependencies is another way of reducing coupling; they share encapsulate, intermediary, restrict and abstract common services.

Practice problems (problem -> chain):

| Problem | Correct chain |
|---|---|
| Class with too many responsibilities split into three | Modifiability -> Increase cohesion -> Split module |
| Adapter class between A() and C() because C() changes often | Modifiability -> Reduce coupling -> Use an intermediary |
| Device uses library Port with duplicated error handling | "Introduce an Adapter (intermediary) of Port that captures the exceptions... and throws a single exception" (attribute modifiability by inference) |
| Provider versions its API, calls scattered | Modifiability -> Use an intermediary (adapter) |
| Group tactics by attribute | Modifiability -> Reduce coupling -> Restrict dependencies, Intermediary |
| Proxy with in-memory and on-disk DB | Modifiability (maintainability) -> intermediary (the proxy) and defer binding with polymorphism |
| How do "use an intermediary" and "restrict dependencies" make a system more maintainable? Which view? | Adapter absorbs provider API changes (cost: indirection, latency); layers restrict use to the layer below (cost: layer bridging); module view (uses or layers); UML packages with `<<allowed to use>>` and the adapter |
| Two services sharing a DB: direct DB access vs REST API | Discuss from maintainability, coupling and change impact, with an ADR |
| Attribute closely related to modifiability | Integrability (reducing dependencies is reducing coupling); also relate it to deployability |
| Structure to reason about modifiability | Module (uses) structure |

## 7. Pitfalls

**Use when**: reviewing a modifiability answer, ADR or diagram.

- Throwing a loose tactic without attribute and category.
- Writing the ADR without a trade-off: more complexity, possible point of failure, possible performance impact; abstract common services concentrates risk.
- Saying "Pub/Sub" as the tactic: it is a pattern; the tactic is use an intermediary.
- Confusing a diagram label with the tactic name: some diagrams label a leaf "compile time" and the tactic is component replacement, applicable at compile or deploy time.
- Investing in modifiability where there is no problem ("short blanket").
- Confusing modifiability with integrability: give the argument for one and not the other.
- Confusing encapsulate (interface) with intermediary (component).
- Talking about programming languages or counting classes: "never".
- Mixing "maintainability" and "modifiability" without saying so: this guide uses modifiability.
- Layers diagram without the direction of use between layers.
- Forgetting that an intermediary costs latency by indirection.
- Inventing categories: there are three (increase cohesion, reduce coupling, defer binding); "refactor" and "feature flags / dependency injection" are not leaves.
- Good explanation pattern: chain attribute -> category -> tactic, then say which concrete change becomes cheap (new provider, new tariff rule) and what is paid (indirection, complexity). Model sentence: "the intermediary encapsulates external carriers; adding an agreement does not modify the Dispatch logic".

## 8. Self-check

**Use when**: verifying you can produce modifiability answers without notes.

**Q1. Define modifiability and name its associated concepts.**
The degree to which the system allows changes minimising their risk and cost. Concepts: cohesion (higher is better), coupling (lower is better), module size (bigger is harder to change) and moment of the change ("the later the better"), applied to responsibilities.

**Q2. Draw the modifiability tree with its three categories and leaves.**
Increase cohesion (split module, redistribute responsibilities); reduce coupling (encapsulate, use an intermediary, abstract common services, restrict dependencies); defer binding (component replacement, parameterization, aspects, configuration-time binding, resource files, discovery, interpret parameters, shared repositories, polymorphism).

**Q3. (a) A class with too many responsibilities is split into three; (b) an Adapter class is added between A() and C() because C() changes often. Attribute, category and tactic?**
(a) Modifiability -> Increase cohesion -> Split module; (b) Modifiability -> Reduce coupling -> Use an intermediary (adapter): the intermediary is a component with its own responsibility; encapsulate is an interface.

**Q4. Define 6-part scenarios for modifiability and deployability in MediTurno and relate the two attributes.**
Modifiability: source development team; stimulus new cancellation rule; artifact Scheduling service; environment development with the platform in production; response change made without touching Payments or Notifications; measure <= 3 person-days [ASSUMPTION]. Deployability: source the team; stimulus deploys a new version; artifact the service in production; environment hours of use; response goes into service without cutting users off and can roll back; measure downtime <= 1 min and rollback <= 5 min [ASSUMPTION]. Relation (a useful criterion): both lower the cost of change; deploying per service reduces the cost and risk of putting a change into production, and the common cause of expensive change is coupling.

**Q5. How do "use an intermediary" and "restrict dependencies" make a system more maintainable? Example and view.**
(1) Use an intermediary: an adapter between the system and the payment provider absorbs the provider's API changes and modules are untouched; cost: indirection and latency. (2) Restrict dependencies: in layers each layer only uses the one immediately below (`<<allowed to use>>`), so a change in one layer does not propagate upward; cost: layer bridging reduces modularity. (3) View: modules, uses or layers style, showing who depends on whom. (4) Diagram: packages for the layers with `<<allowed to use>>` and the adapter as an intermediate package.

**Q6. The requirements ask for behaviour to be configured "as late as possible, at runtime". Category and tactics?**
Modifiability -> Defer binding; at runtime: polymorphism (Strategy), plugins, reflection, interpreters, discovery, runtime configuration. Choose the category first, then the tactic.

**Q7. In Agrotrack ADR-3 you chose "restrict dependencies". Which trade-offs do you declare?**
More complexity (more elements), a possible point of failure and a possible hit on performance; if you choose abstract common services instead, it concentrates everything in one module and a change there affects all its users.

**Q8. Why does one common reading say "Modifiability – Publish subscriber" while another treats a webhook as introduce concurrency?**
Because the pattern favours both attributes. Name the pattern and justify with the attribute of the case: modifiability if what matters is adding consumers without touching the producer (intermediary); performance if what matters is that one task does not block another.

**Q9. What is the difference between modifiability and integrability in tactics?**
Modifiability is about a component inside a system; integrability can involve foreign systems with zero degrees of freedom. They share encapsulate, intermediary, restrict and abstract common services (limit dependencies is reduce coupling); discover and configure behaviour rely on defer binding.

**Q10. A legacy Inventory component with a heavily used REST API is rewritten in another technology; old and new must coexist without clients noticing, and which one serves must be selectable at runtime. Tactics, view?**
Modifiability -> Reduce coupling -> Use an intermediary (gateway, proxy or facade that keeps the endpoint contract); Modifiability -> Defer binding -> runtime binding (discovery, polymorphism or runtime configuration deciding the destination). If you mention a feature flag, note that established practice classifies it under deployability. View: C&C (client, intermediary, Inventory v1 and v2, DB) with protocols on the connectors. Costs: one more component, possible latency by indirection, the intermediary as a point of failure. "Strangler Fig" and "canary routing" are [BEYOND THIS GUIDE].

## 9. Summary in 10 lines

**Use when**: you need a one-glance refresher.

1. Modifiability = minimise the cost and risk of change; reasoned with cohesion, coupling, module size and moment of change.
2. Three categories: increase cohesion, reduce coupling, defer binding; it is a decision tree, you do not apply every tactic.
3. Increase cohesion: split module and redistribute responsibilities (SAP 3 aliases: reduce module size, increase semantic coherence).
4. Reduce coupling: encapsulate (interface), use an intermediary (component), abstract common services, restrict dependencies.
5. Defer binding: component replacement, parameterization, configuration and resource files, discovery, interpreters, polymorphism; at compile, deploy or runtime.
6. Aspects and shared repositories are book only (SAP); "Compile-Time Parameterization" is the book's name and is less common in practice.
7. Pub/Sub, Layers, Pipes & Filters, adapter and proxy are patterns or mechanisms that apply these tactics; Pub/Sub's tactic is use an intermediary.
8. Always attribute -> category -> tactic: "modifiability, reduce coupling, restrict dependencies".
9. Every modifiability ADR carries a trade-off: complexity, point of failure, possible performance cost, concentrated risk.
10. Reason with the module view (uses, layers) and a 6-part scenario measured in time or cost.
