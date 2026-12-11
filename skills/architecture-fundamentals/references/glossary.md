# Glossary

Alphabetical English terms used across the architecture skills, each with its Spanish original and a short definition. It covers quality attributes, tactic categories and leaves, patterns, styles, structures and views, ADRs, scenario parts and requirement types. When a term is a pattern or a tool rather than a tactic, the entry says so.

## A - C

**Use when**: you meet a term starting with A, B or C and need its precise meaning or its Spanish original.

| Term | Spanish original | Definition |
|---|---|---|
| Abstract common services | Abstraer servicios comunes | Modifiability tactic (Reduce coupling) and integrability tactic (Limit dependencies): put shared functionality behind one service. Cost: concentrates risk, since a change there affects every consumer. |
| Active redundancy | Redundancia activa | One of the three forms of redundant spare (active, passive, cold). PM2 cluster and a load balancer with several instances provide it, alongside multiple copies of computation for performance. |
| Adapt | Adaptar | Integrability tactic category: discover, tailor interface, configure behavior. |
| Adhere to standards | Adherir a estándares | Integrability tactic (Limit dependencies): use standard formats and protocols to reduce interface distance. |
| ADR (Architecture Decision Record) | ADR, registro de decisión de arquitectura | Document of one architectural decision: title, status (approved), context, decision as attribute, category and tactic, purpose, one line of considered options, and consequences (+/-). Evidence of analysis and trade-off; "because yes" is not valid. |
| Allocation structure | Estructura de asignación | One of the three high-level structures: maps modules and components to development organization, installation and execution environments (nodes). Main view: deployment. |
| Allowed to use | Permitido usar | The relation of the Layers pattern: a layer may use only layers below it (strict: the one immediately below; relaxed: any lower one). |
| Architect | Arquitecto | A role, "not a demigod" nor the developers' boss. A generalist who relies on specialists, works in the abstract and whose authority comes from how well the analysis is argued; teams decide with the architect. |
| Architectural decision | Decisión de arquitectura | A strategic decision that implies trade-offs among quality attributes, impacts one or more structures and impacts technology selection. Recorded in an ADR and, in V&B, in the Rationale section. |
| Architecturally significant requirement (ASR) | Requerimiento significativo de arquitectura | A requirement (functional or quality attribute) that drives architectural decisions; the first of the five elements the architect uses. |
| Artifact (scenario part) | Artefacto | The part of the system that receives the stimulus in a quality attribute scenario (a service, the whole system, a module). |
| Asynchronous communication | Comunicación asincrónica | The producer leaves a message in an intermediary (queue or broker) and continues without waiting. High throughput, absorbs peaks, higher latency. |
| Audit trail | Traza de auditoría | Security tactic (Recover from attacks): keep a record of actions to reconstruct and attribute what happened. Analogy: cameras. |
| Authenticate actors | Autenticar actores | Security tactic (Resist attacks): verify that the actor is who it claims to be ("you are you"). Gatekeeper is the pattern; JWT and OIDC are tools. |
| Authorize actors | Autorizar actores | Security tactic (Resist attacks): grant an authenticated actor access to a resource. A signed JWT carries the authorization. |
| Availability | Disponibilidad | Ability to deliver the agreed service within an observation time, with an SLA. Measured in "nines" and as MTBF / (MTBF + MTTR). Categories: detect faults, recover from faults, prevent faults. Justified by the system's own failures, not third-party failures or planned deploy downtime. |
| Bound execution times | Acotar tiempos de ejecución | Performance tactic, leaf of Control resource demand. Book only (SAP). |
| Bound queue sizes | Acotar el tamaño de las colas | Performance tactic, leaf of Manage resources. Book only (SAP). |
| Broker | Broker / intermediario de mensajes | The intermediary that routes messages between publishers and subscribers (Pub/Sub) or holds queues (RabbitMQ, Bull on Redis). |
| C&C structure (component and connector) | Estructura de componentes y conectores | One of the three high-level structures: elements with runtime presence and their interactions. Used for performance, availability and interoperability. |
| Change default settings | Cambiar la configuración por defecto | Security tactic, leaf of Resist attacks. |
| Circuit Breaker | Circuit Breaker | A pattern, not a tactic, and not the same as retry. |
| Cohesion | Cohesión | How related the responsibilities inside a module are. Higher cohesion lowers the cost of change. |
| Competing consumers | Consumidores competidores | Several consumers reading the same queue. Tactic: introduce concurrency (primary reading); multiple copies of computation is accepted as a second reading. Costs: ordering lost, idempotency needed. |
| Component (UML) | Componente | A runtime element drawn with the UML component symbol (not a circle) and a stereotype («service», «worker», «queue», «database», «external»). |
| Constraint | Restricción | An imposed fact ("must run in Chrome", "use Rabbit", "must be in Docker"). Accepted and incorporated; leaves the architect no freedom of decision. Not a quality attribute. |
| Context Diagram | Diagrama de contexto | One of the six sections of a documented view in Views and Beyond. |
| Control resource demand | Controlar la demanda | Performance tactic category: manage work requests, limit event response, prioritize events, reduce computational overhead, bound execution times, increase resource efficiency. |
| Coordinate | Coordinar | Integrability tactic category: orchestrate, manage resources. |
| Coupling | Acoplamiento | The probability that a change in one element propagates to others. Reducing it lowers the cost and risk of change. |
| CQRS (Command Query Responsibility Segregation) | CQRS | Pattern that separates the write model (commands) from the read model (queries). Favors performance, maintainability and security; affects consistency (eventual) and adds complexity. A replica alone is not CQRS. Documented in the C&C view. |

## D - H

**Use when**: you meet a term starting with D through H.

| Term | Spanish original | Definition |
|---|---|---|
| Dead-letter queue (DLQ) | Cola de mensajes muertos / cola de problemáticos | A queue where messages that exceeded the retry limit are moved, so they are not lost and can be reprocessed. Implements ignore faulty behavior. |
| Decomposition view | Vista de descomposición | Module view showing the hierarchical organization of modules (nested packages); evaluates cohesion. |
| Defer binding | Diferir enlace | Modifiability tactic category: decide later (configuration, parameterization, polymorphism, discovery, plug-ins, resource files, component replacement). Later binding makes change cheaper but the mechanism has a cost. Example: .env files, an IQueue interface. |
| Deployability | Deployabilidad | The software can be deployed predictably in time and effort, and a change can be undone. Tactics: managed deployment pipeline (gradual rollout, rollback, script deployment) and managed deployment system (multiple versions, package dependencies, feature switches). Planned downtime for a deploy belongs here. |
| Deployment view | Vista de despliegue | Allocation view relating platforms (nodes) to components or artifacts, with deploy dependencies. |
| Design decision | Decisión de diseño | A decision about functionality and the internal responsibilities of components (SOLID, Strategy). Not architectural; not an ADR. |
| Detect attacks | Detectar ataques | Security tactic category: detect intrusion, detect service denial, verify message integrity, detect message delay. |
| Detect faults | Detectar defectos (fallas) | Availability tactic category: monitor, ping/echo, heartbeat, timestamp, condition monitoring, sanity checking, voting, exception detection, self-test. |
| Discover / Discovery | Descubrir | Integrability tactic (Adapt) and modifiability tactic (Defer binding). |
| Distance (integration) | Distancia | How far apart two interfaces are: syntactic, data semantic, behavioral semantic, temporal, resource. Integrability tactics reduce it; not all must always be resolved. |
| Element Catalog | Catálogo de elementos | One of the six sections of a documented view in Views and Beyond: the catalog of the elements in the diagram. |
| Encapsulate | Encapsular | Modifiability (Reduce coupling) and integrability (Limit dependencies) tactic: hide an element behind an explicit interface. Encapsulate is an interface; use an intermediary is a component. |
| Encrypt data | Cifrar datos | Security tactic (Resist attacks). Storing hashed passwords is read as this tactic. |
| Environment (scenario part) | Entorno | The conditions under which the stimulus arrives (normal operation, peak season, development time). Goes together with the response measure. |
| Error | Error | An incorrect internal state caused by a fault; not yet visible to the user. |
| ESB (Enterprise Service Bus) | ESB | Pattern used by SOA: routes and transforms messages. Favors interoperability; single point of failure and latency. Accepted substitute: Pipes and Filters. |
| Escalating restart | Reinicio escalonado | Availability tactic, leaf of Recover from faults, Reintroduction. Listed in the tree without further development. |
| Eventual consistency | Consistencia eventual / temporal | The data becomes consistent after a delay ("it gave me 200, but it is not there yet"). The typical cost of queues and CQRS. |
| Failure | Falla (failure) | A deviation observable by the user. Availability tactics aim to keep faults from becoming failures. |
| Fault | Defecto (fault) | The cause of an error. Chain: fault, error, failure. |
| Feature flag | Feature flag / toggle | Deployability mechanism: a switch (for example an environment variable) that enables code in production. Different from a .env configuration value, which is defer binding. |
| Federated identity | Identidad federada | Pattern: a third party (IdP) authenticates and the application trusts it; the client talks to both, the application still authorizes. Focus: authenticate. Cost: dependency on an external IdP. |
| Fire and forget | Fire and forget | Sending without waiting for a response; read as limit event response (Control resource demand). |
| First law of software architecture | Primera ley de la arquitectura | "Everything in software architecture is a trade-off" (Ford and Richards). Corollary: if you think something is not a trade-off, you have not found it yet. |
| Functional requirement | Requerimiento funcional | What the system must do; boolean (met or not). Assigns responsibilities (design); does not determine the architecture. |
| Gatekeeper | Gatekeeper | Pattern: a single entry point that authenticates and forwards; the client talks only to it. Tactic: authenticate actors. Cost: single point of failure, possible bottleneck. |
| Graceful degradation | Degradación | Availability tactic, leaf of Recover from faults, Preparation and repair. Distinct from reconfiguration: do not confuse degrading with reconfiguring. |
| Heartbeat | Heartbeat | Availability tactic, leaf of Detect faults; with ping/echo, one of the detection tactics to know first. |

## I - O

**Use when**: you meet a term starting with I through O.

| Term | Spanish original | Definition |
|---|---|---|
| Identify actors | Identificar actores | Security tactic, leaf of Resist attacks. |
| Ignore faulty behavior | Ignorar comportamiento defectuoso | Availability tactic (Recover, Preparation and repair): set aside a misbehaving input, for example a poison message moved to a DLQ. |
| Increase cohesion | Aumentar cohesión | Modifiability tactic category: split module, redistribute responsibilities. SAP 3rd edition: "increase semantic coherence". |
| Increase resources | Incrementar recursos | Performance tactic (Manage resources): more or faster hardware (vertical). Always state the attribute when using it. |
| Integrability | Integrabilidad | Combining separately developed components or systems into a larger one while minimizing cost and risk; managed by reducing dependencies and distance. Categories: limit dependencies, adapt, coordinate. |
| Interface (provided / required) | Interfaz provista / requerida | UML: a provided interface is drawn as a circle (lollipop), a required one as a semicircle (socket). Named after domain data, not DTOs. |
| Interoperability | Interoperabilidad | Exchanging meaningful information through interfaces in a context, valid syntactically and semantically. Integrating is not the same as interoperating. Reasoned in the C&C view; favored by SOA. |
| Introduce concurrency | Introducir concurrencia | Performance tactic (Manage resources): process in parallel. The tactic behind a queue with workers, competing consumers and webhooks. |
| JWT (JSON Web Token) | JWT | Tool, not a tactic: header, payload (claims) and signature, Base64URL-encoded (not encrypted). Carries authorization; the signature verifies integrity. Does not authenticate by itself; no sensitive data inside. |
| Layer bridging | Layer bridging | Skipping layers in a Layers architecture; to be avoided. |
| Layer versus tier | Capa frente a tier | A layer is code organization; a tier is a physical separation. |
| Layers | Capas (Layers) | Pattern (also treated as a style) with one-way "allowed to use". Favors modifiability, testability, portability; hurts performance through indirection. Applies the restrict dependencies tactic. |
| Limit access | Limitar acceso | Security tactic (Resist attacks): restrict who can reach a resource. |
| Limit dependencies | Limitar dependencias | Integrability tactic category: encapsulate, use an intermediary, restrict communication paths, adhere to standards, abstract common services. |
| Limit event response | Limitar la respuesta a eventos | Performance tactic (Control resource demand), also "manage event rate": regulate the rate at which events are processed. Fire and forget is read as this tactic. |
| Limit exposure | Limitar exposición | Security tactic (Resist attacks): reduce the attack surface. Analogy: safes. |
| Maintain multiple copies of computation | Mantener múltiples copias de cómputo | Performance tactic (Manage resources): more instances of the same stateless service behind a load balancer (PM2 cluster, NGINX). Does not help if the bottleneck is the database. |
| Maintain multiple copies of data | Mantener múltiples copias de datos | Performance tactic (Manage resources): replicas or caches (Redis). Risk: stale data, bounded with TTL. |
| Manage resources (integrability) | Gestionar recursos | Integrability tactic under Coordinate. Not the same as the performance category of the same name. |
| Manage resources (performance) | Manejar (gestionar) recursos | Performance tactic category: introduce concurrency, copies of computation, copies of data, increase resources, bound queue sizes, schedule resources. A category, not a tactic. |
| Manage work requests | Gestionar solicitudes | Performance tactic, leaf of Control resource demand (also rendered as "manage event rate" in some answers). |
| Microservices | Microservicios | Style: independent deployment and scaling, each with its own database. Requires CI/CD and observability; operational complexity, large team. |
| Modifiability | Modificabilidad | Ability to make changes minimizing their cost and risk. Depends on cohesion, coupling, module size and when the change is made. Categories: increase cohesion, reduce coupling, defer binding. Reasoned in module views (uses, layers). |
| Module structure | Estructura de módulos | One of the three high-level structures: implementation units with a cohesive set of responsibilities (code, static). Views: decomposition, uses, layers. |
| Modular monolith | Monolito modular | Style: one deployment unit with domain modules and internal interfaces. Maintainable and simpler to operate; single point of failure; everything is redeployed together. |
| Monitor | Monitor | Availability tactic, leaf of Detect faults; named together with ping/echo for periodic health checking of critical components. |
| Monolith | Monolito | Style: simple and fast; everything scales together. |
| OAuth 2.0 / OpenID Connect (OIDC) | OAuth / OIDC | Tools, not tactics. OAuth 2.0 is authorization (opaque token); OIDC is identity (ID token, usually a JWT). OAuth is not Auth0. |
| Observer | Observer | Object-oriented design pattern, with no queue and no quality attributes. Not the same as Pub/Sub. |
| Orchestrate | Orquestar | Integrability tactic, leaf of Coordinate (variant: choreography). An ESB orchestrating integrations is an example, at the cost of a point of failure and latency. |

## P - R

**Use when**: you meet a term starting with P through R.

| Term | Spanish original | Definition |
|---|---|---|
| Pattern | Patrón | A recipe that packages one or more tactics plus a design principle and affects several attributes. Gatekeeper, Pub/Sub, CQRS, Circuit Breaker, ESB, federated identity, Pipes and Filters, Layers. |
| Performance | Performance | The percentage of requests completed within X time (P95, throughput, latency). Categories: control resource demand, manage resources. Load peaks are performance. |
| Ping/echo | Ping/echo | Availability tactic (Detect faults): send a message and expect it back; a health check from a load balancer is an example. A 200 may mean "process alive, business unusable". |
| Pipes and Filters | Pipes and Filters | Pattern: processing in stages (filters) connected by pipes (one queue per filter in the reference implementation). Favors modifiability and performance (concurrency); not suitable for interactive use. |
| Poison message | Mensaje envenenado | A message that always fails and returns to the queue, consuming workers. Handled with bounded retries and a DLQ. |
| Polymorphism | Polimorfismo | Modifiability tactic (Defer binding). Example: an IQueue interface behind which Bull or RabbitMQ can be plugged. |
| Port (UML) | Puerto | Small square on a component's border with the protocol in its stereotype («HTTP», «AMQP», «SQL»). Not the operating system port number. |
| Prevent faults | Prevenir defectos (fallas) | Availability tactic category: removal from service, transactions, predictive model, exception prevention, increase competence set. |
| Primary Presentation | Presentación primaria | V&B view section: the main diagram, with a legend. |
| Prioritize events | Priorizar eventos | Performance tactic (Control resource demand): serve important events first. Analogy: a bus and emergency lane. |
| Property | Propiedad | In the architecture definition, the measurable characteristics of elements and relations, that is, the quality attributes. |
| Pub/Sub (Publish-Subscribe) | Publicar-suscribir | Pattern: publishers emit events without knowing subscribers; a broker routes them. Forms: list-based, broadcast-based, content-based (topics). Tactic: use an intermediary (modifiability); also defer binding. Raises latency; does not favor testability. |
| Quality attribute | Atributo de calidad | A measurable or testable property of a system that indicates how well it satisfies the needs of its stakeholders. Defines the structure and main mechanisms of the architecture. |
| Quality attribute scenario | Escenario de calidad | Specification of an attribute in six parts: source, stimulus, artifact, environment, response and response measure (with a range). Numbers not given by the requirements are marked as assumptions. |
| Rationale | Fundamentos o justificación (Design Rationale) | V&B view section where architectural decisions and their justification are documented. |
| React to attacks | Reaccionar a ataques | Security tactic category: revoke access, lock computer, inform actors. |
| Reconfiguration | Reconfiguración | Availability tactic (Recover, Preparation and repair). Example: on repeated 503 errors, switch to a second provider (after retry). |
| Recover from attacks | Recuperarse de ataques | Security tactic category: maintain audit trail, restore. |
| Recover from faults | Recuperarse de defectos (fallas) | Availability tactic category with two subcategories: preparation and repair, and reintroduction. |
| Redundant spare | Redundancia (repuesto redundante) | Availability tactic (Recover, Preparation and repair): keep spare copies; active, passive or cold. |
| Reduce coupling | Reducir acoplamiento | Modifiability tactic category: encapsulate, use an intermediary, abstract common services, restrict dependencies. |
| Reintroduction | Reintroducción | Availability subcategory (under Recover): shadow, state resynchronization, escalating restart, non-stop forwarding. A subcategory, not a tactic: name the leaf. PM2 or Docker restart policies fall here. |
| Related Views | Vistas relacionadas | One of the six sections of a documented view in Views and Beyond. |
| Requirement types | Tipos de requerimientos | Functional (assign responsibilities), quality attributes (define structure and mechanisms), constraints (accepted, no freedom). |
| Resist attacks | Resistir ataques | Security tactic category: identify, authenticate and authorize actors, limit access, limit exposure, encrypt data, separate entities, change default settings. |
| Response / response measure (scenario parts) | Respuesta / medida de la respuesta | What the system does after the stimulus, and how it is measured with a range (development: time or cost; runtime: latency or throughput). |
| Restrict communication paths | Restringir caminos de comunicación | Integrability tactic (Limit dependencies): limit which elements may talk to which. |
| Restrict dependencies | Restringir dependencias | Modifiability tactic (Reduce coupling): limit who may use whom (one-way layers, visibility, per-service database permissions). |
| Retry | Reintento (retry) | Availability tactic (Recover, Preparation and repair), with backoff, jitter and idempotency. Never performance. Not the same as Circuit Breaker. |
| Revoke access | Revocar acceso | Security tactic (React to attacks). |
| Rollback | Rollback | Availability tactic (Recover, Preparation and repair) and deployability tactic (managed deployment pipeline). Versioned Docker images enable fast rollback. |

## S - Z

**Use when**: you meet a term starting with S through Z.

| Term | Spanish original | Definition |
|---|---|---|
| Sandboxing | Sandboxing / virtualizar recursos | The one testability tactic developed in this guide (Control and observe system state): isolate the system with stubs, mocks or dependency injection. |
| Scalability | Escalabilidad | Maintaining performance as scale changes. For transient concurrent peaks, name performance rather than "performance/scalability". |
| Schedule resources | Planificar recursos | Performance tactic, leaf of Manage resources (less common). An accepted reading for a load-balancer scenario, alongside copies of computation. |
| Separate entities | Separar entidades | Security tactic, leaf of Resist attacks. Listed in the tree without further development. |
| Service-based architecture | Arquitectura basada en servicios | Style: a few coarse-grained domain services, often with a shared database. Less complexity, moderate scalability; with a shared database there is no fault isolation and no fully independent deploy. |
| Shadow | Shadow | Availability tactic, leaf of Recover from faults, Reintroduction. Listed in the tree without further development. |
| Short blankets | Sábanas cortas | Metaphor for trade-offs between attributes: favoring one uncovers others, so you pick one or two top attributes and declare what you give up. |
| SLA | SLA | The agreed service level that availability is measured against. |
| SOA (Service-Oriented Architecture) | SOA | Style: reusable services communicating through an ESB. Favors interoperability; the ESB is a single point of failure and adds latency. |
| Software architecture | Arquitectura de software | The set of structures needed to reason about the system, comprising software elements, the relations among them and the properties of both (SAP 4th edition). |
| Source of stimulus (scenario part) | Fuente | Who or what generates the stimulus in a scenario (users, operators, a developer, an external system). |
| Split module | Dividir módulo | Modifiability tactic (Increase cohesion): break a module into smaller, more cohesive ones. |
| Stakeholder | Interesado | Anyone with needs the system must satisfy; each view is addressed to specific stakeholders. |
| State resynchronization | Resincronización de estado | Availability tactic (Recover, Reintroduction): bring a recovered or passive copy up to date. Example: a synchronized replica that receives no traffic. |
| Stimulus (scenario part) | Estímulo | The event that arrives at the system in a scenario (a burst of requests, a change request, a fault). |
| Structure | Estructura | A set of software elements and the relations among them. What you reason about; views communicate it. Three kinds: module, C&C, allocation. |
| Style | Estilo arquitectónico | A family of architectures with common characteristics. Styles covered: monolith, modular monolith, service-based, SOA, microservices. No style wins; each favors and hurts attributes. |
| Synchronous communication | Comunicación sincrónica | The producer blocks waiting for the response (REST with Express). Low latency, limited throughput, certainty. |
| Tactic | Táctica | A design option from the book that favors one attribute, inside a category, independent of technology. Always written as attribute, category, tactic, then technology. |
| Tailor interface | Adaptar a medida (tailor interface) | Integrability tactic (Adapt): add or hide capabilities of an interface or translate formats without changing the implementation; "reduces syntactic and semantic distance". Cost: a new component, one interface per integration, a point of failure. |
| Technology | Tecnología / herramienta | The last level of the chain: RabbitMQ, Bull, Redis, PM2, NGINX, Docker, JWT, OAuth. Never a tactic; a consequence of the architectural decision. |
| Testability | Testeabilidad | Covered only lightly here; only sandboxing (virtualize resources) is developed. Pub/Sub does not favor it; Layers favors it "in principle". |
| Trade-off | Trade-off / compromiso | What you gain and what you give up with a decision. Every decision and tactic has one, written as (+) and (-). |
| Transactions | Transacciones | Availability tactic, leaf of Prevent faults; one of the prevention tactics to know (with removal from service and predictive model). |
| Use an intermediary | Usar un intermediario | Modifiability (Reduce coupling) and integrability (Limit dependencies) tactic: put a component (adapter, facade, broker, gateway) between two elements to absorb change. Cost: indirection and one more component. The tactic behind Pub/Sub. |
| Uses view | Vista de uso | Module view showing dependencies between modules (static, not runtime); evaluates impact of change. Drawn with one-way «use» arrows. |
| Variability Guide | Guía de variabilidad | V&B view section documenting variation and extension points (for example, how to add a new logger destination). |
| View | Vista | A representation of a coherent set of elements and relations from the perspective of a stakeholder. No single view shows everything. |
| Views and Beyond (V&B) | Views and Beyond | The documentation approach used in this guide; each view has Primary Presentation, Element Catalog, Context Diagram, Variability Guide, Rationale and Related Views. |
| Voting | Votación (voting) | Availability tactic (Detect faults): several components compute the same result and the most frequent value wins (functional redundancy). |
| Worker | Worker | A component that consumes a queue and processes work asynchronously; drawn with the «worker» stereotype. |
