# Integrability and Interoperability

This reference covers integrability (combining your system with other components or external systems at low cost and risk) and its close relative interoperability (exchanging meaningful information through interfaces). It gives the definitions, the five kinds of distance between components, the complete tactic tree with examples and trade-offs, and worked cases such as adapting heterogeneous ERP and IoT formats.

Integrability is usually rated "very important" and is the typical second dominant attribute whenever the requirements list several external systems. See [tactics-overview.md](tactics-overview.md) for how tactics fit into the attribute -> category -> tactic -> technology chain.

## 1. Definition and how it is measured

**Use when**: you must decide whether a requirement is about integrability, interoperability or modifiability, or explain what makes integration expensive.

**Integrability (Integrabilidad)** is the ease and effectiveness with which software components or systems can be combined or integrated into a larger system or application, minimising the technical costs and risks of future integrations (a memorable image: "integrating a Renault 8 with a blender"). This guide treats it as the same topic as interoperability, seen through the lens of integrability.

It is managed by **minimising the number of dependencies and the distance between components**. It depends on what the interface allows: forms, rules and communication protocols.

**Difference from modifiability (Modificabilidad).** Modifiability talks about a component inside your own system; in integrability the systems can be foreign (a provider), and your degrees of freedom to change them are "few or directly none". That is why distance analysis appears. "You cannot expect the other one to adapt; you have to adapt to them."

**Distance between components (distancia entre componentes).** The cost of adapting one component to another. "It is not metric", it is "like a weight the dependency carries". You do not always need to resolve all of them.

| Distance | Agreement needed | Example |
|---|---|---|
| Syntactic (sintáctica) | Type and number of elements (format) | JSON or not, array or text, content type |
| Data semantic (semántica de datos) | Interpret data the same way | Metric vs imperial units; UTC vs local time |
| Behavioural semantic (semántica de comportamiento) | Agree on the state of the parties | The courier sends "Received by the customer" and I expect `delivered` |
| Temporal (semántica temporal) | Frequency, order, latency; how data is obtained (I fetch it, they send it, they notify me, polling) | Reporting a delivery a week later is useless to the seller |
| Resource (de recursos) | Use of shared resources (data, memory, CPU, database) | Applies if there is authority over the elements |

**Interoperability (Interoperabilidad).** "The degree to which two or more systems can exchange meaningful information through interfaces, in a given context." It is evaluated syntactically (the exchange is valid) and semantically (it can be interpreted); the context says with whom or what and under which circumstances. "The ability to integrate is not the same as the ability to interoperate." A service, here, is a set of capabilities accessible through an interface (a Web API can be a service); do not confuse it with "service-oriented". There is no separate interoperability tree: it is studied with the integrability tactics.

**Relationship in common readings.** Established practice pairs "Interoperability and Maintainability" (intermediary plus adapt interfaces, or discover service). SOA has its greatest positive impact on interoperability.

**How it is measured.** If the environment is development time, the measure is time or cost (hours, cost of integrating, person-days, lines changed in the core), tied to who is affected. Always fix a range even if the requirements give no numbers.

## 2. Scenario template and worked scenario

**Use when**: you need to justify integrability as a dominant attribute with a measurable 6-part scenario.

```
Stimulus:    <the integration request or change>
Artifact:    <module/adapter that is affected>
Environment: <development time / production / ...>
Response:    <what the architecture lets you do, inside your control>
Measure:     <time or cost to integrate + impact on the core + data correctness>
```

Lessons from reviewing a typical integrability scenario (a new payment provider):

- If the environment is development, the measure is time or cost (hours, cost of integrating), tied to who is affected.
- Fix a range even if the requirements give no numbers.
- "The provider stays available" is already an availability scenario, and about something you do not control.
- Better response: "payment processed completely".

Worked scenario for Agrotrack built with those corrections (all values are [ASSUMPTION]):

| Part | Value |
|---|---|
| Source | Development team, at the cooperative's request, because a client has a new ERP |
| Stimulus | Incorporate an ERP whose event format differs from the platform's |
| Artifact | Integration module (adapters) |
| Environment | Development time, with the platform in production |
| Response | An adapter (tailor interface) is added that translates the format; neither the ERP nor the platform core is modified |
| Measure | 5 person-days or less; 0 lines changed in the core; ERP events accepted without loss |

## 3. The complete tactic tree

**Use when**: you need to choose an integrability tactic, or check a tactic name and its category.

In short: "Tactics focus on reducing the number of dependencies, which is the main thing, and minimising the distance between components ... they will limit dependency, adapt and coordinate." Adapt and Coordinate "are about reducing the distance". All ten leaves are well established; choreography is a variant, not a leaf.

```
INTEGRABILITY
├─ LIMIT DEPENDENCIES (Limitar dependencias)   -> reduces the number of dependencies
│   ├─ Encapsulate (Encapsular)
│   ├─ Use an intermediary (Usar un intermediario)
│   ├─ Restrict communication paths (Restringir caminos de comunicación)
│   ├─ Adhere to standards (Adherir a estándares)
│   └─ Abstract common services (Abstraer servicios comunes)
├─ ADAPT (Adaptar)                             -> reduces distance
│   ├─ Discover (Descubrir)
│   ├─ Tailor interface (Adaptar a medida)
│   └─ Configure behavior (Configurar comportamiento)
└─ COORDINATE (Coordinar)                      -> reduces distance
    ├─ Orchestrate (Orquestar)   [variant: choreography / coreografía]
    └─ Manage resources (Gestionar recursos)
```

### 3.1 Limit dependencies

| Tactic | What it does | Example in a system | Technology | Trade-off |
|---|---|---|---|---|
| Encapsulate | Information hiding: define an explicit interface for the element and restrict use to it. "The main way of lowering coupling." | Encapsulate behind a strategy (design level; how is not important) | Not given by the source | Not stated |
| Use an intermediary | A component that resolves the differences between A and B; "the idea is to reduce or eliminate the identity of the adapted one". Can reduce syntactic and semantic distance. Encapsulate is an interface (contract); the intermediary is a component | A small service between your own logistics and Mercado Libre, touching neither | Adapters, proxies, Pub/Sub, data-based integration | Latency from indirection (wrappers and proxies add a hop); one more component |
| Restrict communication paths | Limit who consumes what: expose only a reception endpoint instead of the whole CRUD. "If everybody uses it, I do not know who depends on me." | Payment adapter exposing only two minimal endpoints: payment webhook and read-only query of settlements | Not given by the source | Not stated |
| Adhere to standards | Date formats, units, protocols and styles (REST, SOAP). With third parties you often cannot impose: the criterion is Porter's forces ("how much power I have over a provider or a client"). With power you impose the standard; without it "I will have to adhere to the standard" | Several partner entities with independent credentials (read as integrability): adopt a common standard | REST, SOAP | Not stated |
| Abstract common services | What uses the queue or sends mail goes to one module; applied to integration it means abstracting the services related to integrating, not anything | Code that uses the queue or sends mail is grouped into one module; for integration, the integration-related services are abstracted | Not given by the source | Not stated |

### 3.2 Adapt

| Tactic | What it does | Example in a system | Technology | Trade-off |
|---|---|---|---|---|
| Discover | A catalogue or discovery service with dynamic addresses; lets you defer bindings (as in modifiability) | REST catalogue that, given a name, returns the address (common reading: "intermediary and discover service") | OpenAPI, SwaggerHub, Google APIs Discovery, UDDI, JNDI, registry | Not stated |
| Tailor interface ("the most common") | Adds or hides capabilities of an interface without changing its implementation: validate, sanitise, translate and format. A "translator" component that reduces syntactic and semantic distance by mapping types, codes and date formats. It is what you choose when "I need to adapt two systems" | The courier sends "delivered, to the recipient" and I need `delivered`; a translator between the platform and IoT/ERP systems | REST adapters; schema validation (zod) | New component; "one interface per integration"; extra point of failure |
| Configure behavior | The same API behaves differently per client or provider; configured at compile, initialisation or run time (defer binding). Similar to, but not the same as, translating | On a duplicate order, one seller wants a 409 and another wants a 200 with the order; a configuration file acts as a per-client mapping dictionary (each courier sends different states) | Configuration files | Not stated; a generic configurable API can add latency (see worked example 6.8) |

### 3.3 Coordinate

| Tactic | What it does | Example in a system | Technology | Trade-off |
|---|---|---|---|---|
| Orchestrate | A control mechanism that manages and coordinates invocation of different services without them knowing each other. Like an intermediary "only more active": it takes the initiative to fetch, transform and send, whereas the intermediary receives, adapts and delivers | Incomplete data arrives, it is enriched in one system and another, the full JSON is assembled and sent to the final service | ESB (in SOA) | When realised with an ESB: point of failure; adding a service means touching the ESB |
| (variant) Choreography | A calls B, B calls C, and C returns information "at hook level": "they call each other". The difference from orchestration "is rather topological": a central component vs a sequence of calls | Payment gateway that receives your endpoint URL so it can notify you (webhook) | Webhooks | Not stated |
| Manage resources | An intermediary that manages access to compute resources (operating system, database). Do not confuse with the performance category "Manage resources" | An intermediary that controls access to the operating system or database resources | Not given by the source | Not stated |

"Everything looks alike if you stare at it, but there is a small difference": place each tactic by its criterion (limit dependency, adapt, or coordinate). Orchestration and choreography are perspectives for reasoning ("I have to favour integrability; how? It is about coordinating. From there I can orchestrate or do a choreography"); naming the tactic (Coordinate -> Orchestrate) makes the argument stronger.

### 3.4 Relationship with modifiability

Reducing dependencies is another way of reducing coupling: at an abstract level both trees share Encapsulate, Use an intermediary, Restrict (dependencies / communication paths) and Abstract common services; Discover and Configure behavior rely on deferred binding. Relating the integrability tactics to the modifiability tactics is a useful exercise. One way to phrase it: "abstract common services ... seeks to limit dependency to favour integrability."

## 4. Requirement phrases that signal this attribute

**Use when**: reading requirements to decide whether integrability or interoperability is a dominant attribute.

| Phrase in the requirements | Reading |
|---|---|
| Lists IoT, geolocation, certifiers, client ERPs, authentication providers that "have irregular availability or inconsistent data formats" | Integrability; "you cannot expect the other to adapt" |
| Lists "payment gateways, external clinical-history systems, identity services and messaging providers" | Integrations present; choose integrability only if the pain is described, otherwise another attribute may dominate |
| "I need to adapt two systems" | Integrability -> Adapt -> Tailor interface |
| "Define the best communication mechanisms between parts of the system or with external systems" | Interoperability (component-and-connector view) |
| "Be able to identify at run time which services are available" | Interoperability; Discover |
| "Integration should be as decoupled as possible, to allow changing provider or implementing our own hardware handler" | Integrability (and modifiability): Limit dependencies -> Encapsulate and Use an intermediary (one adapter per provider), Restrict communication paths [ASSUMPTION: no established reading] |
| "A generic API to integrate new external services quickly with many parameters and headers ... adds overhead and hurts latency" | Trade-off: integrability/interoperability favoured, performance sacrificed |
| Partner entities manage credentials independently and users are replicated by hand | Security (authentication) with an integrability reading; if integrability: Limit dependencies -> Adhere to standards |
| A provider versions its API and calls are scattered across the system | Modifiability, Use an intermediary (adapter) |

## 5. Patterns and technologies that realise these tactics

**Use when**: choosing the pattern or tool that implements an integrability tactic (always after naming the tactic).

| Pattern / technology | Tactic it realises | Notes and trade-off |
|---|---|---|
| Adapter component per external system | Adapt -> Tailor interface; Limit dependencies -> Use an intermediary | "Adapter" is the design pattern name; in this guide the leaf is Tailor interface. "Adapt interfaces" is also accepted |
| SOA with ESB | Coordinate -> Orchestrate | ESB is a service layer, "single window" or façade that decides which service to call; it routes and transforms. Not microservices (centralises requests, shared corporate DB). (+) service reuse, cross-platform interoperability, legacy integration. (-) point of failure; adding a service means touching the ESB. Transformations could be done with Pipes and Filters |
| Publish/Subscribe | Use an intermediary | Pattern, not a tactic |
| Webhook | Coordinate (choreography) | From performance it reads as introduce concurrency |
| Proxy, Bridge (design patterns) | Proxy controls access to the real object and "could act as a translator" | Take them "only as an anecdote" |
| OpenAPI, SwaggerHub, Google APIs Discovery, UDDI, JNDI | Adapt -> Discover | Typical technologies |
| zod, REST adapters | Tailor interface | Validation and format mapping |
| Bull (asynchronous messaging connector) | Intermediary when communication is asynchronous | Common mapping: "asynchronous message-based connectors = Bull" |

## 6. Worked examples

**Use when**: you want a model of how an integrability decision is argued for a concrete system.

1. **Agrotrack, choosing the attribute.** "Integrability because of everything that has to connect to all the external systems": IoT, geolocation, certification, client ERPs, authentication providers, with inconsistent formats. "There are integrability problems to solve, certain distances, certain formats ... and lots of things you have to adapt to. You cannot expect the other to adapt."
2. **Agrotrack ADR: tailor interface.** Style matters: "careful, I cannot say 'it is a Taylor interface, here you go'. Since we detected integrability as a relevant attribute, we chose the category Adapt and, inside Adapt, tailor interface ... without changing the implementation of either ... this reduces syntactic and semantic distance; all that adds up." (+) the complexity stays in an intermediary and touches neither system. (-) a new component, "one interface per integration", and an extra point of failure.

   ```
   Context:  requirements list ERP, IoT and certifiers with inconsistent formats; they will not adapt to us
   Decision: Integrability -> Adapt -> Tailor interface: one translator component per integration
   Purpose:  reduce syntactic and semantic distance without touching the external systems
   (+) integration complexity isolated in an intermediary
   (-) new component, one interface per integration, extra point of failure
   Status:   approved
   ```
3. **Last-mile logistics.** A Mercado Libre seller and a logistics company must integrate without loading orders by hand; Temu, Shopify or WooCommerce have different fields and formats; you need a generic template and to adapt each case.
4. **Health insurer and Ministry of Health.** If the system you depend on changes without notice, "you try to send and it bounces, because they took down the old API".
5. **Payment gateway (model for the EventHub integrator).** Tailor interface inside each payment and access-control adapter resolves syntactic distance (JSON or XML), data-semantic distance (cents, UTC vs local time) and behavioural distance (`approved`, `PAID`, `Pagada`); Restrict communication paths with two minimal endpoints (payment webhook and read-only settlement query).
6. **REST to gRPC converter.** A component receives REST requests and converts them to gRPC so two incompatible services can exchange requests. A common reading: "Interoperability and Maintainability / intermediary and adapt interfaces". In this guide's vocabulary: Integrability -> Limit dependencies -> Use an intermediary; Integrability -> Adapt -> Tailor interface; and Modifiability -> Reduce coupling -> Use an intermediary.
7. **REST service catalogue.** Given a name it returns the address: "Interoperability and Maintainability / intermediary and discover service".
8. **Generic integration API vs latency.** An external-integration component uses a generic API with dynamic parameters and headers to connect new providers fast, but that overhead degrades latency at peak. Favoured: integrability (and interoperability); sacrificed: performance (parsing and translation latency at peak). Elaboration: the tactic would be Adapt -> Configure behavior (same API, behaviour per provider; relies on deferred binding), with Tailor interface to translate formats. View to reason about it: component-and-connector, which shows run-time communication mechanisms.
9. **Live orchestration diagram.** A client, a component that orchestrates, and A, B, C behind it: "orchestrating A, B and C".
10. **Integrability tactic in the tactics-to-technology step.** Integrability -> Adapt -> Tailor interface: a translator between the platform and IoT or ERP systems validates and converts formats without touching them; technology: REST adapters and schema validation (zod). Variant: Integrability -> Limit dependencies -> Restrict communication paths (minimal endpoints).

## 7. Pitfalls

**Use when**: reviewing an integrability scenario, ADR or tactic list.

- Expecting the other system to adapt: "you cannot expect the other to adapt".
- Answering "Taylor interface" alone: state attribute -> category (Adapt) -> tactic and explain the reasoning.
- An ADR for tailor interface with only the pro and no con (new component, one interface per integration, extra point of failure).
- Not separating integrability from modifiability, or not arguing why one and not the other.
- Choosing integrability without a scenario ("the requirements mention a future problem but do not say what kind").
- Scenario with a wrong measure (in development the measure is time or cost) or with a response from another attribute ("the provider stays available" is availability).
- Confusing intermediary (a component) with encapsulate (an interface).
- Confusing the Coordinate tactic "Manage resources" with the performance category "Manage resources".
- Writing "adapter" as the tactic: adapter is the design pattern; the leaf is Adapt -> Tailor interface ("adapt interfaces" is also accepted).
- Going deep into design patterns (proxy, bridge): anecdote only.
- Adding federated authentication or security into the integration with no link to the case.
- Explain well: start from a fact in the requirements (ERP, IoT, carriers with different formats), name the distance being reduced (syntactic, data-semantic or behavioural) and the tactic with its category, and finish with the cost.
- Defining interoperability loosely as "exchanging information reliably" or merging "modifiability / interoperability" into one attribute: this guide separates integrability (cost of integrating) from interoperability (meaningful exchange through interfaces in a context).

## 8. Self-check

**Use when**: verifying you can reason about integrability without the notes.

1. **Define integrability and differentiate it from modifiability.** Ease and effectiveness of combining components or systems into a larger one, minimising technical costs and risks of future integrations; managed by minimising dependencies and distance. In modifiability the change is inside one system; in integrability the systems can be foreign, with zero degrees of freedom.
2. **What is distance between components? Name the five.** The cost of adapting one component to another. Syntactic (JSON or not), data-semantic (UTC vs local time), behavioural-semantic ("Received by the customer" vs `delivered`), temporal (frequency, latency, polling vs notification), resource (shared DB or CPU).
3. **Draw the integrability tree.** Limit dependencies (encapsulate, use an intermediary, restrict communication paths, adhere to standards, abstract common services); Adapt (discover, tailor interface, configure behavior); Coordinate (orchestrate, manage resources). Adapt and Coordinate reduce distance.
4. **A component converts REST to gRPC so two incompatible services can communicate. Attribute and tactic?** Interoperability (integrability) and modifiability: Limit dependencies -> Use an intermediary; Adapt -> Tailor interface; Modifiability -> Reduce coupling -> Use an intermediary.
5. **Intermediary vs tailor interface vs orchestrator?** The intermediary (Limit dependencies) is a component resolving differences between A and B; tailor interface (Adapt) adds, hides, validates or translates without changing the implementation; the orchestrator (Coordinate) is more active: it takes the initiative to fetch, transform and send, invoking services that do not know each other.
6. **Orchestration vs choreography?** Both are Coordinate. Orchestration: a central component invokes the services. Choreography: A calls B, B calls C (for example the payment gateway webhook). The difference is topological.
7. **Write an integrability ADR with tailor interface for an external ERP.** Context: ERP, IoT and certifiers with inconsistent formats that will not adapt; decision: Integrability -> Adapt -> Tailor interface, one translator per integration; purpose: reduce syntactic and semantic distance without touching those systems; (+) complexity in an intermediary; (-) new component, one interface per integration, extra point of failure; status: approved.
8. **Which attribute does SOA favour and what does the ESB do?** Interoperability; the ESB routes and transforms messages (single window that orchestrates services). Services from different platforms are consumed through interfaces while the ESB routes and transforms, so they exchange useful information without knowing each other. Costs: single point of failure and touching the ESB for every new service; transformations could use Pipes and Filters.
9. **A scenario says "response: the payment provider stays available; measure: 99.9%; environment: development". What do you fix?** That is availability, about something you do not control; the response should be "payment processed completely"; in development the measure is time or cost of integrating (for example person-hours) with a range.
10. **Generic API with dynamic parameters is slow at peak. Which attributes conflict, which tactic, which view?** Integrability/interoperability favoured, performance sacrificed; Adapt -> Configure behavior (plus Tailor interface); component-and-connector view.

## 9. Summary in 10 lines

**Use when**: you need a final reminder of integrability and interoperability.

1. Integrability: combine components or systems into a larger one minimising cost and risk; managed by reducing dependencies and distance.
2. Interoperability: exchange meaningful information through interfaces in a context, syntactically and semantically valid; integrating is not interoperating.
3. Five distances: syntactic, data-semantic, behavioural-semantic, temporal, resource; you do not always resolve them all.
4. Tree: Limit dependencies (encapsulate, intermediary, restrict communication paths, adhere to standards, abstract common services), Adapt (discover, tailor interface, configure behavior), Coordinate (orchestrate, manage resources).
5. All ten leaves are well established; choreography is a variant of Coordinate.
6. Tailor interface is the most common: translates, validates and sanitises without changing the implementation; costs a new component, one interface per integration, a point of failure.
7. The intermediary is a component, encapsulate is an interface, the orchestrator is more active than the intermediary.
8. Shares Encapsulate, Intermediary, Restrict and Abstract common services with modifiability; Discover and Configure behavior rely on deferred binding.
9. SOA with ESB favours interoperability; the ESB routes and transforms and is a point of failure; REST to gRPC is intermediary plus tailor interface.
10. In development-time scenarios the measure is time or cost; "provider available" is availability; never expect the other side to adapt.
