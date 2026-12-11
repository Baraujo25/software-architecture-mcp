# Concept Q&A for Practitioners

Short, precise answers to the core theory questions of software architecture: quality attributes, the relation between architecture, functional requirements and attributes, architectural decisions, modifiability, intermediaries, CQRS, technologies and views. Each entry gives the question, a model answer and a key takeaway. Use it to check your understanding before a design review, or as a quick reference when a teammate asks "what exactly is X?".

## 1. How to answer a design-review concept question

**Use when**: you must explain a concept briefly (design review, documentation, interview) and want a repeatable structure.

- Brief and precise: "if it is brief and good, it is twice as good". Argue from the theory (the book, established practice), not from authority. Keep the key words of the canonical definitions [ASSUMPTION: keeping the exact words is advice, not a rule].
- Recommended structure of a short answer [ASSUMPTION]:
  1. Definition in one sentence, with the key words.
  2. How it works or what it does, in two or three lines.
  3. Which attribute it favors and which one is affected (the trade-off).
  4. An example.
- Always include the (-) of the trade-off.
- Tactics: always attribute, then category, then tactic, and only after that the technology.
- Questions with a diagram: name the view and its audience, and draw with correct notation; everything you named in the text must appear in the diagram.
- Terse reference answers ("Modifiability - Publish subscriber") exist, but a good answer goes deeper and details what is asked.
- When there is a case, connect the answer to it: a generic definition with no link to the problem statement is the most common weakness.

## 2. Concept map: attribute, category, tactic

**Use when**: you need the full tactic trees at a glance, or must place a pattern or technology under the right attribute.

### 2.1 The five main tactic trees

| Attribute | Category | Tactics |
|---|---|---|
| Performance (Performance) | Control resource demand (Controlar la demanda) | Manage work requests (gestionar solicitudes); Limit event response (limitar la respuesta a eventos, fire and forget); Prioritize events (priorizar eventos); Reduce computational overhead (reducir sobrecarga); Bound execution times (acotar tiempos de ejecución); Increase resource efficiency (aumentar eficiencia) |
| Performance | Manage resources (Manejar / gestionar recursos) | Introduce concurrency (introducir concurrencia); Maintain multiple copies of computation (copias de cómputo); Maintain multiple copies of data (copias de datos); Increase resources (aumentar recursos); Bound queue sizes (acotar colas); Schedule resources (planificar recursos) |
| Availability (Disponibilidad) | Detect faults (Detectar defectos) | Monitor; Ping/echo; Heartbeat; Timestamp; Condition monitoring; Sanity checking; Voting; Exception detection; Self-test |
| Availability | Recover from faults (Recuperarse): Preparation and repair (preparación y reparación) | Redundant spare (active, passive, cold); Rollback; Exception handling; Software upgrade; Retry; Ignore faulty behavior; Graceful degradation; Reconfiguration |
| Availability | Recover from faults: Reintroduction (reintroducción) | Shadow; State resynchronization; Escalating restart; Non-stop forwarding |
| Availability | Prevent faults (Prevenir defectos) | Removal from service; Transactions; Predictive model; Exception prevention; Increase competence set |
| Modifiability (Modificabilidad) | Increase cohesion (Aumentar cohesión) | Split module (dividir módulo); Redistribute responsibilities (redistribuir responsabilidades) |
| Modifiability | Reduce coupling (Reducir acoplamiento) | Encapsulate (encapsular); Use an intermediary (usar intermediario); Abstract common services (abstraer servicios comunes); Restrict dependencies (restringir dependencias) |
| Modifiability | Defer binding (Diferir enlace) | Component replacement; Compile-time parameterization (parametrización); Aspects; Configuration-time binding (archivos de configuración); Resource files (archivos de recursos); Discovery; Interpret parameters (intérpretes); Shared repositories; Polymorphism (polimorfismo). Some summaries also list plug-ins and pub/sub here |
| Integrability (Integrabilidad) | Limit dependencies (Limitar dependencias) | Encapsulate; Use an intermediary; Restrict communication paths (restringir caminos de comunicación); Adhere to standards (adherir a estándares); Abstract common services |
| Integrability | Adapt (Adaptar) | Discover (descubrir); Tailor interface (adaptar a medida); Configure behavior (configurar comportamiento) |
| Integrability | Coordinate (Coordinar) | Orchestrate (orquestar; variant: choreography); Manage resources (gestionar recursos) |
| Security (Seguridad) | Detect attacks (Detectar ataques) | Detect intrusion; Detect service denial; Verify message integrity; Detect message delay |
| Security | Resist attacks (Resistir ataques) | Identify actors; Authenticate actors; Authorize actors; Limit access; Limit exposure; Encrypt data; Separate entities; Change default settings |
| Security | React to attacks (Reaccionar a ataques) | Revoke access; Lock computer; Inform actors |
| Security | Recover from attacks (Recuperarse de ataques) | Maintain audit trail; Restore |

Two lighter trees:

| Attribute | Category | Tactics |
|---|---|---|
| Deployability (Deployabilidad) | Managed deployment pipeline | Gradual rollout / scaled rollouts; Rollback; Script deployment |
| Deployability | Managed deployment system | Multiple service versions; Package dependencies with consistent versions; Switches to disable functionality (feature flags). The English category names are [BEYOND THIS GUIDE] |
| Testability (Testeabilidad) | Control and observe system state | Sandboxing / virtualize resources (stubs, mocks, dependency injection). The rest of the book's tree is [BEYOND THIS GUIDE] |

### 2.2 Pattern or technology to attribute (these are not tactics)

| Pattern or technology | Attribute and associated tactic |
|---|---|
| Queue, RabbitMQ, Bull | Performance, Manage resources, Introduce concurrency; accepted variant: Control resource demand, Limit event response. The queue's retry is availability |
| Load balancer, NGINX, PM2 cluster | Performance, Maintain multiple copies of computation; and availability, active redundancy. PM2 restarting processes is reintroduction |
| Redis as cache | Performance, Maintain multiple copies of data |
| Docker | Deployability (package dependencies); its restart policy is reintroduction |
| Pub/Sub (pattern) | Modifiability, Reduce coupling, Use an intermediary; also defer binding (listed in the tree and in another accepted reading); performance, Introduce concurrency, depending on the focus |
| CQRS (pattern) | Favors performance, maintainability and security (separate read and write permissions); affects consistency (eventual) |
| Pipes and Filters (pattern) | Performance (concurrency) and modifiability; not suitable for interactive use |
| Layers (pattern) | Modifiability, testability, portability; hurts performance through indirection |
| Gatekeeper (pattern) | Tactic: authenticate actors |
| JWT, OAuth/OIDC (tools) | A signed JWT covers verify message integrity and carries authorization; OAuth is authorization, OIDC is identity |

Full trees with explanations: [skill-architecture-quality-attributes://references/tactics-overview.md](skill-architecture-quality-attributes://references/tactics-overview.md).

## 3. Core concepts: quality attribute, decisions, modifiability, CQRS

**Use when**: you need the canonical answers to nine core theory questions (pure theory: no case, short items).

### Q1. Define, in your own words, a quality attribute.

**Model answer**: A measurable or testable property of a system that indicates how well it satisfies the needs of its stakeholders, beyond basic functionality. Functionality says what the system does; attributes say how well (availability, performance, modifiability, security, deployability, integrability, testability, scalability). Attributes are specified with a scenario and favored with tactics. They are what determine the architecture: almost any architecture implements any functionality, but not every architecture achieves high availability or performance.

**Key takeaway**: "measurable or testable" + "how well" + "stakeholders". Attributes, not functions, shape the architecture.

### Q2. Explain the relation between architecture design, functional requirements and quality attributes. How does each influence the design?

**Model answer**: Functional requirements define what the system must do and are either met or not; they do not determine the architecture but the allocation of responsibilities to elements (SOLID, design patterns: design). Quality attributes are measurable and determine the structure and main mechanisms (tactics and styles): for example, load peaks lead to a queue with workers and compute copies. Constraints (runs in Chrome, use Rabbit) are accepted and incorporated with no freedom of decision. Example [ASSUMPTION]: a deployment of two API instances behind nginx and N workers with RabbitMQ responds to performance and availability, not to the functional requirements.

**Key takeaway**: functional requirements allocate responsibilities; attributes define structure and mechanisms; constraints leave no freedom.

### Q3. Define architectural decision and explain how it is documented.

**Model answer**: A strategic decision that implies trade-offs involving different quality attributes, impacts one or more structures (components and relations) and impacts the selection of technologies. "I will use Node" or "Strategy" on its own is design or tooling. It is documented with an ADR: title, status, context, decision, considered options (one line is enough) and consequences with trade-offs (+/-), plus the purpose. In Views and Beyond it is documented in the Rationale section ("Fundamentos o justificación") of the view.

**Key takeaway**: strategic + trades attributes + impacts structures. ADR in general; Rationale section in V&B.

### Q4. Define modifiability in the context of software architecture.

**Model answer**: The ability of the system to make changes while minimizing the cost and risk of each change (add, modify or remove functionality; fix defects; improve other attributes; adopt technologies). It depends on cohesion (how related a module's responsibilities are) and coupling (probability that a change propagates). It is measured by the cost (time, effort, money) and risk of the change. Tactic categories: increase cohesion, reduce coupling, defer binding.

**Key takeaway**: modifiability = cost and risk of change; levers are cohesion, coupling and binding time.

### Q5. Discuss how "use an intermediary" and "restrict dependencies" make a system more maintainable. Give examples.

**Model answer**: Both are modifiability tactics in the Reduce coupling category. Use an intermediary: A does not depend directly on B but on something in between (adapter, facade, broker, API gateway) that absorbs B's changes. Accepted examples: an Adapter that catches a third party's exceptions and throws a single one, or an abstraction layer over the payment provider. Cost: indirection (latency) and one more component. Restrict dependencies: limit who may use whom (layers with "allowed to use" in one direction, visibility). Example: the Invoices service only uses the Users API, and its database user has no permissions on the Users tables. Result: change stays bounded and impact is visible.

**Key takeaway**: both reduce coupling; the intermediary absorbs change at the cost of indirection; restricting dependencies bounds the blast radius.

### Q6. Which Views and Beyond view(s) would you use to reason about modifiability, and why? Sketch a UML diagram with the tactics above.

**Model answer**: The module structure, especially the uses view (and the layers view if there are layers): it shows the dependencies between modules and therefore the impact of change and the coupling; the decomposition view evaluates cohesion. Audience: developers and architects. Draw a UML package diagram with «use» dependencies in one direction only and the facade or interface in the middle. The Mermaid block below sketches the content [ASSUMPTION]; in practice draw it with UML package notation.

```mermaid
flowchart LR
  subgraph Presentation
    Controller
  end
  subgraph Domain
    PaymentProvider["«interface» PaymentProvider"]
    Service
  end
  subgraph Infrastructure
    ProviderAdapter["ProviderXAdapter"]
  end
  Controller -- "«use»" --> Service
  Service -- "«use»" --> PaymentProvider
  ProviderAdapter -- "implements" --> PaymentProvider
```

The intermediary is PaymentProvider plus its adapter; "restrict dependencies" is the one-way use arrows (presentation uses domain; infrastructure implements domain interfaces). Always draw the direction of use: "the direction of dependencies is not visible" is a common review finding.

**Key takeaway**: modifiability is reasoned in the module uses view; one-way «use» arrows make restricted dependencies visible.

### Q7. Describe CQRS, which attribute it mainly favors and which one is affected.

**Model answer**: CQRS (Command Query Responsibility Segregation) separates the write model (commands) from the read model (queries). It favors performance (scale reads and writes separately, optimize each side's schema, avoid reads and writes fighting over the same table), maintainability (write changes do not touch reads) and security (different permissions for reading and writing). It affects consistency (eventual: the two models must be synchronized and the read data can be stale); in catalog terms (own elaboration), more points of failure (availability) and more parts to maintain and deploy. It adds complexity and applies to parts of the system, not all of it. A replica alone is not CQRS. CQRS with Event Sourcing is out of scope.

**Key takeaway**: CQRS buys read/write independence (performance, maintainability, security) at the price of eventual consistency and complexity.

### Q8. Which common technologies implement CQRS? Justify and describe.

**Model answer**: Justify each technology by its role in the pattern and describe it in two lines:

| Technology | Role in CQRS | Note |
|---|---|---|
| PostgreSQL | Write side: normalized command model | Relational with transactions |
| MongoDB with Mongoose | Read projection with ready-made documents | Mongoose validates only in the application |
| RabbitMQ or Bull on Redis | Broker that synchronizes the projection asynchronously, with retries | Cost: eventual consistency and one more component |
| Redis as cache | Repeated reads by key (multiple copies of data) | Risk of stale data, bounded with TTL |
| Express | Command API and Query API | |

Justification: the broker takes synchronization off the write path (performance) and reads come from an optimized schema, at the cost of eventual consistency. Merely naming the technology is not enough; justify and describe each one.

**Key takeaway**: map each tool to a CQRS role (write store, read projection, sync broker, APIs) and state the consistency cost.

### Q9. Which view(s) would you use to document CQRS? Sketch a UML diagram.

**Model answer**: The component-and-connector (C&C) view, because CQRS is a runtime structure (which components exist at runtime and how they communicate); to show where each runs, also the deployment view (allocation). Audience: developers and operations. Draw a UML component diagram with provided and required interfaces, ports with protocol, and the queue drawn. The Mermaid block sketches the content [ASSUMPTION]; in practice use the component symbol, lollipop and socket.

```mermaid
flowchart LR
  Client -- "«HTTP» commands" --> CommandAPI
  Client -- "«HTTP» queries" --> QueryAPI
  CommandAPI -- "writes" --> WriteDB[("Write DB")]
  CommandAPI -- "«AMQP» event" --> Broker{{"Broker / queue"}}
  Broker -- "«AMQP»" --> Projector
  Projector -- "updates" --> ReadDB[("Read DB")]
  QueryAPI -- "reads" --> ReadDB
```

Required notation: component symbol (not a circle), internal components at least one level deep, interfaces with domain names, «HTTP» and «AMQP» ports, the queue drawn, and the databases.

**Key takeaway**: CQRS is documented in C&C (plus deployment if needed): Command API, Query API, broker, projector and two databases.

## 4. Fundamentals, structures and views

**Use when**: you need to explain the vocabulary of structures and views or pick the right view for an attribute.

### Q10. What is the first law of architecture and what follows from it?

**Model answer**: "Everything in software architecture is a trade-off" (Ford and Richards). There are no absolute solutions or "holy word", and you must argue and document what you gain and what you give up (ADR).

**Key takeaway**: no decision without a declared cost.

### Q11. What is a structure and what is a view? Why are there several views?

**Model answer**: A structure is a set of software elements and their relations; a view is a representation of a coherent set of elements and relations from the perspective of those who write or read it. No single view shows everything: every view is a model that focuses on something; each view is a "photo" of the "movie" that the software is.

**Key takeaway**: you reason with structures and communicate with views; several views are needed because each one focuses.

### Q12. Which view or structure fits modifiability, performance, availability, security and interoperability?

**Model answer**:

| Attribute | View / structure |
|---|---|
| Modifiability | Modules: uses and decomposition (dependencies and impact of change) |
| Performance | C&C and deployment (runtime, replicas, queues, nodes) |
| Availability | C&C and deployment (allocation) |
| Security | Deployment, and eventually C&C |
| Interoperability | C&C |
| Organizing code | Modules: decomposition |

**Key takeaway**: static concerns go to module views; runtime concerns to C&C; infrastructure concerns to allocation.

### Q13. Which elements does a documented view have in Views and Beyond?

**Model answer**: Primary Presentation (the diagram), Element Catalog, Context Diagram, Variability Guide, Rationale and Related Views; plus a legend and the stakeholders it addresses.

**Key takeaway**: six sections; decisions go in Rationale, variation points in the Variability Guide.

### Q14. What does each view communicate: decomposition, uses, C&C and deployment?

**Model answer**: Decomposition: hierarchical organization of modules; evaluates cohesion. Uses: dependencies between modules (not at runtime); evaluates impact of change. C&C: runtime elements and communication mechanisms. Deployment: relation between platforms (nodes) and components or artifacts.

**Key takeaway**: decomposition = cohesion, uses = change impact, C&C = runtime, deployment = where it runs.

### Q15. You get an informal box-and-arrow diagram and are asked to "convert it to Views and Beyond". What do you deliver?

**Model answer**: Modules-decomposition (nested packages), modules-uses («use» dependencies), C&C (components, interfaces, connectors with protocol) and, only if there is infrastructure information, allocation-deployment; if there is none, say "allocation: no information". Always UML notation and never sequence diagrams. Class diagrams may appear among module-view elements (uses, layers) per another accepted reading, but packages and components are enough to convert an informal diagram.

**Key takeaway**: one diagram per structure you have information for; declare what you cannot document.

### Q16. For each category of structures, which V&B views and which UML elements do you use?

**Model answer**: Modules: decomposition (nested packages), uses and layers (packages with one-way «use» dependencies; for layers, also a class diagram per another accepted reading). C&C: component diagram with provided and required interfaces, ports and connectors. Allocation: deployment (nodes and artifacts, deploy dependency).

**Key takeaway**: packages for modules, components for C&C, nodes and artifacts for allocation.

### Q17. Portability and extensibility in one system: a portal with database access and infrastructure services that must be portable, and a Logger that must be extended to other destinations. Which views, and where do you document how to extend the Logger?

**Model answer**: Portability: module structure, layers view (Layers is the pattern associated with portability) or uses view, with an abstraction layer or interface over the operating system (tactic: use an intermediary); the diagram is a package diagram with one-way «use». Impact of change: the uses view, showing who uses whom. View documentation elements: the six V&B sections. Logger extension: the Variability Guide, the V&B section for variation points [ASSUMPTION: the reading consistent with the V&B section list; no established source ties it to the logger].

**Key takeaway**: portability is reasoned in layers or uses views; extension points are documented in the Variability Guide.

## 5. Attributes and tactics

**Use when**: you must distinguish tactics, patterns and styles, or name the right tactic for a mechanism.

### Q18. Differentiate tactic, pattern and style with an example of each.

**Model answer**: Style: a family of architectures with common characteristics (layers favors modifiability). Pattern: a recipe that combines one or several tactics plus a design principle and affects several attributes (Pipes and Filters: performance and modifiability). Tactic: the most specific, inside a category of an attribute (defer binding). Tactics are technology-agnostic.

**Key takeaway**: style is the family, pattern the recipe, tactic the step, technology the tool.

### Q19. Is RabbitMQ a tactic? And Pub/Sub?

**Model answer**: No. RabbitMQ is a technology; Pub/Sub is a pattern. The tactic behind a queue is introduce concurrency (performance, manage resources). For Pub/Sub: modifiability, reduce coupling, use an intermediary; per the tree and another accepted reading, also defer binding; if the focus is not blocking, performance, introduce concurrency. Order: attribute, category, tactic, then the tool.

**Key takeaway**: never answer a tool or a pattern where a tactic is asked.

### Q20. Define availability and explain fault, error and failure. How is it measured?

**Model answer**: The ability to deliver the agreed service within an observation time, with an SLA. Fault (the cause, a defect), error (incorrect internal state), failure (externally observable failure); tactics aim to keep a fault from becoming a failure. Measured as a percentage ("nines"; 99.9% is about 8.7 hours down per year) and with MTBF and MTTR: availability = MTBF / (MTBF + MTTR). Formulas are looked up, not memorized.

**Key takeaway**: tactics intervene between fault and failure; measure with nines or MTBF/MTTR.

### Q21. Name the three branches of the availability tree and two tactics of each.

**Model answer**: Detect: ping/echo, heartbeat (also monitor, timestamp, voting). Recover (preparation and repair: redundant spare, retry, rollback, reconfiguration, graceful degradation; reintroduction: shadow, state resync, escalating restart). Prevent: removal from service, transactions (also predictive model). These three are the core of the tree.

**Key takeaway**: detect, recover (prepare and repair, reintroduce), prevent. Reintroduction is a subcategory, not a tactic: name the leaf.

### Q22. Name the two performance categories and four tactics. Which tactic is adding an instance behind a load balancer?

**Model answer**: Control resource demand: manage work requests, limit event response, prioritize events, reduce overhead. Manage resources: introduce concurrency, multiple copies of computation, multiple copies of data, increase resources. Adding an instance behind a load balancer is maintain multiple copies of computation (also active redundancy for availability).

**Key takeaway**: "manage resources" is the category; the tactic is the leaf (for example, copies of computation).

### Q23. Two consumers process the same order queue: which attribute benefits and what is the tactic? And if a consumer requeues a failing message?

**Model answer**: Performance (throughput): manage resources, introduce concurrency on the consumer side (competing consumers pattern); multiple copies of computation is also accepted; state both. The retry is availability, recover, preparation and repair, retry (with backoff and jitter); the ACK avoids losing work. Costs: ordering is lost, idempotency is required, and the bottleneck moves to the database.

**Key takeaway**: competing consumers = introduce concurrency (primary reading); requeue = retry (availability).

### Q24. What is a poison message, what problem does it cause and how do you handle it without losing it?

**Model answer**: A message that always fails and goes back to the queue: it is retried forever, occupies consumers and lowers throughput. Limit retries (counter and backoff) and, once exceeded, move it to a dead-letter queue (DLQ) = ignore faulty behavior; monitor DLQ depth and reprocess after fixing. Nothing is deleted. Cost: more complexity and operations.

**Key takeaway**: bounded retries + DLQ (ignore faulty behavior) + reprocessing.

### Q25. Modifiability tactics: which categories, and what does each do?

**Model answer**: Increase cohesion (split module, redistribute responsibilities; SAP 3rd edition calls it "increase semantic coherence"); reduce coupling (encapsulate, use an intermediary, abstract common services, restrict dependencies); defer binding (parameterization, configuration, plug-ins, polymorphism, pub/sub, discovery). The later a decision is bound, the more flexible and cheaper the change, but the mechanism costs and may affect performance. The four SAP questions behind modifiability: what can change, the likelihood of the change, when it is made and who makes it, and its cost (cost is the response measure in a scenario).

**Key takeaway**: cohesion, coupling, binding time; later binding = cheaper change but costlier mechanism.

### Q26. Define integrability and explain tailor interface and the distances.

**Model answer**: The cost and risk of making separately developed components (including external systems) work together; it depends on the "distance" between interfaces (syntactic, data semantic, behavioral semantic, temporal, resource). Tailor interface (Adapt): add or hide capabilities of an interface or translate formats without changing the implementation; "it reduces syntactic and semantic distance". Other categories: limit dependencies (encapsulate, intermediary, adhere to standards) and coordinate (orchestrate).

**Key takeaway**: integrability is managed by reducing dependencies and distance; tailor interface is the most common tactic.

### Q27. Map to a security tactic: a doorman asking for ID; entry by ticket type; registered people only; safes; guards; cameras.

**Model answer**: Authenticate actors; authorize actors; limit access; limit exposure; detect intrusion; maintain audit trail. The first four are resist attacks; the last two are detect and recover.

**Key takeaway**: authenticate = "you are you"; authorize = access to a resource.

### Q28. Which attribute and tactic: (a) environment variables that enable code in production, (b) a test environment that manipulates the clock, (c) five algorithms and the most frequent value wins, (d) a synchronized replica that receives no traffic?

**Model answer**: (a) Deployability, feature flags or toggles; (b) testability, sandboxing (mocks, virtualize resources); (c) availability, detect, voting (functional redundancy); (d) availability, reintroduction, state resynchronization (passive redundancy).

**Key takeaway**: identify the attribute from the goal of the mechanism, then the leaf.

### Q29. Analogies: (1) biometric access for employees only; (2) a special highway lane for buses and emergency services; (3) traffic police redirecting traffic to parallel streets; (4) locked display cases with electrochromic glass; (5) traffic lights at on-ramps to regulate entry.

**Model answer**: (1) Security, resist attacks, authenticate and authorize actors, and limit access ([ASSUMPTION]: no established reading). (2) Performance, control resource demand, prioritize events. (3) Performance, manage resources, multiple copies of computation with a load balancer. (4) Security, resist attacks, limit access and limit exposure. (5) Performance, control resource demand, limit event response ("Manage Event Rate (limit event response)"). A variant of the exercise: guards = detect intrusion; several lanes = multiple copies of computation; security cameras = audit trail.

**Key takeaway**: physical analogies map cleanly to the trees if you start from the goal (prioritize, spread load, restrict, regulate rate).

### Q30. Attribute and tactic: (A) periodic messages to critical components expecting the same message back; (B) quotes loaded into memory at start of day; (C) on 503, retry and then call a second provider; (D) mocks required in tests; (E) passwords stored hashed.

**Model answer**: (A) Availability, detect, ping/echo (and monitor). (B) Performance, manage resources, multiple copies of data (cache). (C) Availability, recover, retry and reconfiguration (switch provider); the intermediary encapsulating the provider is also modifiability, use an intermediary. (D) Testability, control and observe state, sandboxing. (E) Security, resist attacks, encrypt data; salt and bcrypt details are [BEYOND THIS GUIDE].

**Key takeaway**: one mechanism can carry two tactics of different attributes; name both when they apply.

### Q31. A legacy inventory with a heavily used REST API is rewritten in another technology; both implementations must coexist transparently to clients and be selected at runtime. Which tactics?

**Model answer**: Modifiability, reduce coupling, use an intermediary (gateway, proxy or facade keeping the endpoint contract) and modifiability, defer binding (select the implementation at runtime by configuration or feature flag). C&C view: client, intermediary with the routing rule, inventory v1, inventory v2, database. (-): the intermediary adds latency, one more component, and a point of failure.

**Key takeaway**: intermediary + deferred binding enable side-by-side migration, at the cost of a new point of failure.

## 6. Patterns and styles

**Use when**: you must explain a pattern's mechanics, what it favors and what it costs, or pick a style.

### Q32. What is Pub/Sub, how does it differ from a queue and from Observer, and what is its effect on latency?

**Model answer**: The publisher emits an event without knowing who listens and a broker routes it. Three forms: list-based (the publisher keeps the subscriber list, "like radio"; simple, more coupled), broadcast-based (sent to all, each filters; very inefficient if most ignore it), content-based or by topics (the broker routes by topic or routing key, like a RabbitMQ exchange; flexible, heavier broker). Components: publishers, subscribers, broker. A point-to-point queue delivers each message to a single consumer (several on one queue are competing consumers). Observer is object-oriented design, with no queue and no attributes; Pub/Sub is architecture for distributed, asynchronous components. Favors modifiability (add subscribers without touching the publisher); does not favor testability (implicit flow, hard to debug); delivery is ensured but latency rises, though parallel consumers can improve throughput. Same data to more consumers: pub/sub; different messages or risk of double charging: point-to-point.

**Key takeaway**: Pub/Sub decouples producers from consumers (modifiability) at the cost of latency and testability; it is not Observer.

### Q33. Is Pipes and Filters suitable for an interactive requirement? Which attributes does it favor?

**Model answer**: No: being asynchronous, it is meant for large volumes and premeditated processing; an interactive request would wait without knowing how long. It favors modifiability (encapsulate, split module; add or reorder filters) and performance (concurrency between filters). Cons: complexity, error handling, latency between queues. Reference implementation: one queue per filter (Bull on Redis or RabbitMQ behind an IQueue interface), not node:stream.

**Key takeaway**: batch and pipeline processing yes; interactive flows no.

### Q34. Layers: what is it, what does it favor and hurt? Layer versus tier?

**Model answer**: Layers divides the system into layers where each uses only those below (allowed to use; strict: only the one immediately below; relaxed: any lower one; avoid layer bridging). Favors modifiability, testability and portability; hurts performance through indirection. Layer = code organization; tier = physical separation.

**Key takeaway**: one-way "allowed to use"; indirection is the price.

### Q35. Differentiate Gatekeeper from federated identity.

**Model answer**: Gatekeeper: the client talks only to the gatekeeper, which authenticates and forwards (pattern; the tactic is authenticate actors). Federated identity: a third party (IdP) authenticates, the application server trusts it (trust relationship) and the client talks to both; the focus is authentication and the application still authorizes. Neither is a tactic; the tools are JWT or OAuth/OIDC.

**Key takeaway**: Gatekeeper is a single front door; federated identity delegates authentication to a trusted IdP.

### Q36. What is a JWT, what parts does it have and does it authenticate by itself? OAuth or OIDC?

**Model answer**: JSON Web Token: header (type and algorithm), payload (claims: sub, roles, exp) and signature; stateless. Base64URL does not encrypt: the signature gives integrity, not confidentiality, so no sensitive data goes in it. It does not authenticate by itself: it carries authorization and its signature verifies message integrity (security, detect). OAuth 2.0 is authorization (opaque token validated with the provider); OpenID Connect is identity (ID token, usually a JWT). In a typical demo, the protected server returns 403 with no token or an invalid signature, and the security service returns 401 for invalid credentials.

**Key takeaway**: JWT is a tool for authorization and integrity; OAuth authorizes, OIDC identifies.

### Q37. Compare monolith, modular monolith, service-based, SOA and microservices. Which do you pick for a mid-size team that must not over-engineer?

**Model answer**:

| Style | Strength | Weakness |
|---|---|---|
| Monolith | Simple, fast | Everything scales together |
| Modular monolith | Domain modules, one deploy, maintainable | Single point of failure |
| Service-based | A few large domain services, moderate scalability | Often a shared database: no fault isolation, no fully independent deploy |
| SOA | Reusable services with an ESB (interoperability) | ESB is a single point of failure and adds latency |
| Microservices | Independent scaling and deployment, own database | Operational complexity, large team |

For a mid-size team that must not over-engineer: service-based or modular monolith; microservices discarded (and therefore not proposed later as the alternative either).

**Key takeaway**: no style wins; match it to team size and attributes, and keep discarded styles out of your alternative.

### Q38. Which attribute does SOA favor and what does the ESB do? Synchronous or asynchronous?

**Model answer**: SOA favors interoperability; the ESB routes and transforms messages and is a single point of failure (Pipes and Filters is an accepted substitute). Synchronous: the producer blocks waiting for a response (REST with Express); low latency, limited throughput, needed when certainty is required. Asynchronous: the producer continues without waiting and an intermediary (queue or broker: Bull, Rabbit) decouples in time; high throughput, higher latency. For hard real time, neither guarantees timing; a real-time system is needed.

**Key takeaway**: sync = low latency and certainty; async = throughput and peak absorption.

### Q39. Given MVC: which structure category, which attribute, and which two tactics?

**Model answer**: Module structure [ASSUMPTION: a common reading; the code is divided into Model, View and Controller with static dependencies, and established sources only refer to the book]. Favors modifiability: change the interface without touching business rules. Tactics: split module / increase cohesion (separated responsibilities) and use an intermediary (the Controller between View and Model reduces coupling).

**Key takeaway**: MVC reads as a module-level modifiability pattern.

## 7. Technologies

**Use when**: you need to place a common technology under an attribute and tactic.

### Q40. How does Node.js achieve non-blocking I/O with one thread? What are PM2, Redis, Bull, an ORM and Docker in attribute terms?

**Model answer**: V8 runs the JavaScript; libuv and its event loop delegate blocking work (files, network, processes) to internal worker threads; the callback returns through the callback queue when the call stack is free. Concurrency does not require multiple threads; Node is weak at CPU-intensive tasks.

| Technology | Attribute and tactic |
|---|---|
| PM2 cluster mode | Multiple copies of computation (performance) and active redundancy (availability); automatic restart = reintroduction; zero-downtime reload = deployability; no autoscaling; requires stateless services |
| Redis | In-memory key-value store; as a cache = multiple copies of data (risk: stale data, bounded with TTL) |
| Bull | Job queues on Redis with retries |
| ORM (Mongoose is an ODM) | Modifiability and portability; may cost performance |
| Docker | Deployability (package dependencies, rollback); restart policy = reintroduction; several replicas of one image = copies of computation |

**Key takeaway**: each tool maps to one or more tactics; say the tactic first.

### Q41. When relational, when non-relational? What does Mongoose add?

**Model answer**: Relational (Postgres with an ORM): fixed structure, relations and ACID transactions. Non-relational (Mongo with Mongoose, Redis): flexible schemas, fast reads and horizontal scaling; strong multi-document consistency is lost. Mongoose is an ODM: it validates only at runtime in the application and favors modifiability; referential integrity is guaranteed by the application. ORM versus driver and MongoDB versus SQL are ADR trade-offs without an assigned tactic.

**Key takeaway**: choose the store by structure and consistency needs, and record it as a trade-off.

### Q42. A platform's authentication is robust but rigid, with shared credentials per profile, and it was hacked. What do you recommend at the architecture level?

**Model answer**: Federated identity (OpenID Connect) or a gatekeeper with one credential per person; profiles (supervisor, seller) become authorization roles (claims in a signed JWT). Tactics: security, resist attacks, authenticate and authorize actors; react to attacks, revoke access (deactivation in one place). (-): the identity provider is an external point of failure that may degrade availability; migration of existing clients. OAuth 2.0 is authorization; identity comes from OpenID Connect.

**Key takeaway**: one identity per person, roles as claims, and declare the IdP dependency as the cost.

## 8. Recurring short-answer facts

**Use when**: you need the standard one-line answer to a recurring theory item.

| Question | Short answer |
|---|---|
| Definition of software architecture | "The set of structures needed to reason about the system... software elements, the relations among them, and the properties of both" |
| Main structures | Modules, components and connectors, allocation |
| Quality attribute | "A measurable or testable property... how well it satisfies the needs of the stakeholders" |
| Requirement types | Functional (assign responsibilities), attributes (define structure and mechanisms), constraints (no freedom) |
| Modifiability | "Cost and risk of making changes"; increase cohesion, reduce coupling, defer binding; module view to reason about impact |
| Elements of a V&B view | Primary Presentation, Element Catalog, Context Diagram, Variability Guide, Rationale, Related Views |
| View per attribute | Availability: deployment and C&C. Modifiability: uses. Interoperability: C&C. Performance: C&C and deployment. Security: deployment and eventually C&C |
| Layers | "Allowed to use" in one direction; favors maintainability, portability, testability; hurts performance; avoid layer bridging |
| CQRS | Short references point to the documentation; the one common link to an attribute: "performance - there are several but the best would be to use CQRS" |
| Federated identity | Focus on authentication; trust relationship between Service and IdP |
| Pub/Sub | Producers and consumers that do not know each other; event bus; favors modifiability; does not favor testability or performance |
| Pipes and Filters | Favors modifiability and reuse; not interactive |
| SOA | Interoperability; ESB routes and transforms; ESB substitute: Pipes and Filters |
| Sync versus async | Sync: low latency, limited throughput. Async: high throughput, higher latency |
| Point-to-point versus pub/sub | Same data to more consumers: pub/sub; different messages: point-to-point; risk of double charge: point-to-point |
| Which tactic is... | Feature flags: deployability; mocks: testability (sandboxing); five algorithms and most frequent value: availability (voting); 503 and another provider: retry and reconfiguration; synchronized replica without traffic: state resync |
| Node cluster / Bull or Rabbit | Cluster or PM2 cluster mode (processes, not threads); async between apps: Bull or Rabbit |
| Planned downtime for a deploy | Deployability (primary). If zero perceptible outage is required, availability via software upgrade is an arguable second reading, never the main one |

Pub/Sub and performance: readings disagree; the position taken here is that it can favor performance through parallelism.

## 9. Pitfalls

**Use when**: proofreading a short theory answer.

- Defining architecture or quality attribute without the key words (structures, reason, measurable or testable, stakeholders).
- Answering only the technology when a tactic is asked: "RabbitMQ" is not a tactic.
- Confusing pattern with tactic: Pub/Sub, CQRS, Gatekeeper, Circuit Breaker and ESB are patterns.
- Forgetting the trade-off: a question about a pattern always asks what it favors and what is affected (CQRS: eventual consistency and complexity).
- Saying a replica is CQRS: a replica is only copies of data.
- OAuth as authentication: OAuth 2.0 is authorization; identity comes from OpenID Connect.
- JWT as a tactic or "JWT authenticates by itself": it is a tool that carries authorization; its signature verifies integrity.
- Pipes and Filters for an interactive flow.
- "Manage resources" as a performance tactic: it is the category; "manage resources" is also an integrability tactic (Coordinate), a different thing.
- Including CAP theorem or sequence diagrams: not part of this guide's scope.
- Code and classes in an architecture answer: "that, never".
- Service-based with a shared database sold as fault isolation or fully independent deploy.
- Discrepancies with some sources (this guide's reading applies): competing consumers are primarily introduce concurrency (copies of computation accepted; say both); Pub/Sub has three forms (list, broadcast, content/topic-based), not four; "at-least-once" delivery is [BEYOND THIS GUIDE] (DLQ and retry are in, idempotency as a cost); node:stream for Pipes and Filters is [BEYOND THIS GUIDE]; CAP is out.
