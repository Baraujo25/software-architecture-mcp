# Architectural Patterns

The main architectural patterns, each with the problem it solves, the solution, the tactic chain it applies (attribute, category, tactic), the attributes it favors and hurts, when not to use it, what to draw, the technologies that implement it, and pitfalls.
Rule of thumb: a pattern packages tactics; it is neither a tactic nor a technology. Answer tactics as a chain "attribute, category, tactic" and only then name the technology (see [technologies.md](technologies.md)).

## 1. What an architectural pattern is

**Use when**: you need to decide whether something is a pattern, a tactic or a technology before writing it in an ADR or a tactics answer.

- A pattern packages recurring design decisions: it is reusable, describes a type of architecture and fixes a common vocabulary. It is "a recipe" (tactics plus a design principle), and there is always an attribute it arises from.
- It decomposes into a problem (generalization, variants and forces, including quality attributes) and an abstract solution (topology, semantic constraints, behavior and interaction, benefits and drawbacks with respect to the attributes).
- Architectural pattern vs design pattern: the architectural one is "much higher up", says what you want to achieve and is drawn as a component diagram; the design pattern says "how it is done" and is drawn as a class diagram. "It is not seen as a class, but as when it can be applied, what it solves and what its trade-offs are."
- Tactic, pattern and technology are different things: the tactic comes from the book's tree; the pattern packages tactics; the technology is the tool. Gatekeeper, Pub/Sub, CQRS, Circuit Breaker, ESB and Federated Identity are patterns; JWT, OAuth, RabbitMQ, Bull and PM2 are technologies.
- Catalog used here: Layered, Pipes and Filters, Publish/Subscribe, CQRS, Gatekeeper, Federated Identity, Service-based, SOA. Monolith and modular monolith "are more in the book". Service-based and SOA are covered as styles in [styles.md](styles.md).

## 2. Summary table: pattern to attribute to tactic

**Use when**: you need the tactic chain or the main trade-off of a pattern at a glance.

| Pattern or mechanism | Favors | Chain: attribute, category, tactic | Hurts / caution |
|---|---|---|---|
| Layers / Clean Architecture | Modifiability, portability, reuse, maintainability | Modifiability, Reduce coupling (Reducir acoplamiento), Restrict dependencies (Restringir dependencias: allowed to use) | Indirection penalizes performance; useless layers; bridging |
| Pipes and Filters | Modifiability and performance | Performance, Manage resources (Manejar / gestionar recursos), Introduce concurrency (Introducir concurrencia); Modifiability: encapsulated filters / Split module (Dividir el módulo) | Complexity; asynchronous, not interactive; error handling; latency between queues |
| Pub/Sub | Modifiability, performance (parallel consumers), scalability | Performance, Introduce concurrency; Modifiability, Reduce coupling, Use an intermediary (Usar intermediario) | Increases latency; cannot guarantee latency; hard to test |
| Fire and forget (mechanism) | Performance | Performance, Control resource demand (Controlar la demanda), Limit event response (Limitar la respuesta a eventos); "manage work requests" (gestionar solicitud) also accepted | A 200 response does not mean it was processed |
| Competing consumers (messaging pattern) | Performance | Performance, Manage resources, Introduce concurrency (or Maintain multiple copies of computations) | Order not guaranteed; idempotency |
| DLQ / retry (mechanism, not a pattern) | Availability | Availability, Recover from faults (Recuperarse de fallas), Preparation and repair (Preparación y reparación), Retry and Ignore faulty behavior | Complexity; another queue to monitor |
| CQRS | Performance, maintainability | Separates read and write logic; no exact tree branch is well established | Eventual consistency, complexity, points of failure; only in parts |
| Event Sourcing | Chronology / audit | None | Complexity; outside the required scope |
| Circuit Breaker | Availability | Communication pattern A to B with states; no exact tree branch is well established | Not a retry; holds state; library |
| Gatekeeper | Security | Security, Resist attacks (Resistir ataques), Authenticate actors (Autenticar actores) / Authorize actors (Autorizar actores) | Critical entry point [BEYOND THIS GUIDE] |
| Orchestration (integrability tactic) | Integrability | Integrability, Reduce distance (Reducir distancia), Coordinate (Coordinar), Orchestrate (Orquestar) | Active central control |
| ESB (SOA) | Interoperability | Coordinate, Orchestrate; routing and transformation | Single point of failure, latency |

## 3. Layers and Clean Architecture

**Use when**: the code must be segmented so parts evolve independently (for example a data layer that changes per client), or you must judge whether a layered design is used correctly.

**Problem.** Segment the software so it can be developed and evolved independently. Example: a data layer that changes per client (NoSQL for one, SQL Server for another). Group what changes into a layer; the logic uses it, not the other way around.

**Solution.** Groups of modules (layers) that offer a cohesive set of services and are related by "allowed to use" (puede usar): "when a layer can use the other, the other cannot. There is not much more mystery than that." Each layer has one abstraction level, is cohesive, and has well-defined interfaces ("without boundaries it would not be a layer"). Typical web layers: presentation (controllers), business logic, persistence (repositories), database.

- Strict communication: only with the layer immediately below. Relaxed: with any lower layer. Bridging (puenteo) must be avoided.

**Tactic chain.** Modifiability, Reduce coupling, Restrict dependencies (allowed to use).

| Favors | Hurts |
|---|---|
| Modifiability ("pure modifiability", attacks coupling), portability, reuse, maintainability, testability; suits teams organized by technology. A cautious reading: "in principle it favors, but it may also not; keep in mind that DIP is fine" | Performance (indirection penalizes; relevant for low-level software, less for typical web); "useless layers" if layers are not cohesive; bridging stops it from being modular |

**Portability.** The pattern for portability is Layers with a platform abstraction layer.

**Clean Architecture (R. C. Martin).** Rings: entities at the center, use cases around them, then controllers / gateways / presenters, and outside web, DB and UI. It groups by abstraction level, not by folders. In an example (pets CRUD, Node + TypeScript + Inversify): `domain` (entities and repository interfaces: "tells you what you can do, not how"), `application` (use cases, a single `execute`), `infrastructure` (concrete repositories, IoC container) and `presentation` (routes, PetController). It favors modifiability; it costs more lines and more pieces to inject. The use-case / DDD approach is not required as such: what matters is the separation of layers and justifying the style used.

**Worked case: Controllers / DomainEntities / DAL.** A community library system with Controllers (expose the API), DomainEntities (business classes) and DAL (database access). Reading: the pattern is Layers (SAP 3rd ed., chapter 13); it favors testability and modifiability ("keep in mind DIP is fine"); "it may disfavor performance because there is indirection"; and "layer bridging is being done and that already makes it not very modular".

**What to draw.** A module view (uses / layered) with the allowed-to-use direction explicit. A known critique of a Layers diagram: "information is missing in the diagram, the direction of dependencies is not visible". See [uml-component-diagram.md](skill-architecture-views-uml://references/uml-component-diagram.md).

**Technologies.** Inversify (IoC container) in the pets example; Express as the presentation layer (see [technologies.md](technologies.md)).

**Pitfalls.** Mixing layer and tier; leaving bridging uncommented; non-cohesive layers.

## 4. Pipes and Filters

**Use when**: a large volume of data must pass through several transformations in a fixed order, and the process can be asynchronous.

**Problem.** Transform large amounts of data (videos, photos, documents) with several transformations in a fixed order, the same for all; some data may be discarded without stopping the rest; each step takes as long as it takes, and you do not want to wait for one item to finish all steps before processing the next. Antecedent: batch processing (adding a step forces modifying the program). Pipes and Filters is "something evolutionary", like Lego.

**Solution.**

| Element | Role |
|---|---|
| Filter | Each step, encapsulated; it "does not know where data comes from or where it goes" |
| Pipe | Connects filters; abstractly it is a queue (called pipe to stay technology-agnostic) |
| Pipeline | The ordered set; decides the next filter or the error flow |

- A chain of producers and consumers, asynchronous, preserving order.
- The filter does not decide which queue to send to (that would couple filters): it reports "succeeded" or "failed", and the pipeline decides the next step or the error flow.
- Error exit: the item leaves the flow, the others continue.
- Queues live outside the instance (RabbitMQ, Redis as a queue): with an in-memory queue, if Node dies everything is lost.

**Tactic chain.** Performance, Manage resources, Introduce concurrency (filters work at the same time). Modifiability: encapsulated filters / Split module.

| Favors | Hurts |
|---|---|
| Modifiability (adding a filter touches no other class); performance (it always accepts information because it is queued; filters work simultaneously) | Complexity that must be justified; latency between stages (queues); error handling (discard exit); not directly associated with availability (though external queues give some resilience) |

**When not to use: interactive use.** Is it suitable for an interactive requirement? No, because of its asynchronous nature: it is meant for lots of data and premeditated work; in an interactive flow the request stays held without knowing how long it will take: "it is like adding complexity to something that does not need it". Questions to decide:

1. Are there stages?
2. Is there a lot of volume or a need to scale?
3. Are there modifiability requirements per stage?
4. Is it interactive, or can it be asynchronous?

**Examples.** IoT platform enriching sensor data in stages during ingestion; the ESB in SOA can delegate its transformations to Pipes and Filters; a pharmacy flow (ID check, cashier, dispatch, each with its own queue: "so one filter does not block another filter"); Livestock fair registration: `POST /inscripciones` validated with Zod, responds 200 immediately and enqueues; pipeline of 8 filters (ID number, department, photo checked with AI, image, track according to weather, LLM jury, PDF sheet, persist); discarding means the item does not advance and the pipeline continues.

**What to draw.** C&C view: components stereotyped `«filter»` with in/out ports, connectors `«pipe»` that are queues in an external broker, the pipeline that decides routing, a discard exit, the ingestion point and the destination.

**Technologies.** Pipes as queues outside the instance: RabbitMQ or Bull on Redis. An `IQueue` with a queue factory lets you switch between them (Defer binding). Node streams, proposed by some sources, are [BEYOND THIS GUIDE].

**Pitfalls.** Saying it fits interactive requirements; letting the filter decide the next queue; using in-memory queues; going into technology and implementation unless asked.

## 5. Publish/Subscribe and messaging

**Use when**: distributed components share event-based information and the sender must be decoupled from whoever consumes.

**Context and problem.** Distributed components sharing event-based information. One queue per consumer would force repeating publisher-queue-consumer; avoid the "dumb queue" and route (only some receive, or all subscribers receive).

**Solution.** Publishers (send to a topic or to everyone), subscribers (register and receive what is relevant) and a message broker (in RabbitMQ, the exchange). Asynchronous; the key idea is to decouple the sender from the consumer. Think of it abstractly, without Rabbit, Kafka, SNS or SQS.

**Three forms.**

| Form | How it works | Trade-off |
|---|---|---|
| List-based | Each publisher keeps the list of registered subscribers, "like the radio": if not subscribed, you do not hear | The publisher knows its subscribers and is coupled to them (elaboration) |
| Broadcast-based | The event is transmitted to all; each decides if it cares | "Can be very inefficient [...] those events could be ignored" |
| Content-based (topics) | Events categorized by topic; a component subscribes to a topic and receives only that | Filtering happens in the broker; example: Rabbit with routing key or pattern |

**Durable vs "radio".** If messages must persist while a subscriber is down, the queue is durable; otherwise whatever was emitted while it was inactive is lost.

**Pub/Sub is not Observer.** "This is an architecture decision and the other is a design decision. Observer only shares the name; the only thing equal is the subscriber idea." Observer notifies a change of an observable class, without a queue, object-oriented, and does not address performance. Pub/Sub is technology-agnostic, for distributed components (publisher in the cloud, subscriber in a mobile app), and addresses performance, modifiability and scalability. Explain it with a component diagram, without TypeScript or Rabbit: "from Mount Olympus, not from the foot of the valley".

**Tactic chain.** Modifiability, Reduce coupling, Use an intermediary (the broker in the middle). Performance, Manage resources, Introduce concurrency (consumers in parallel).

| Favors | Hurts |
|---|---|
| Modifiability (add subscribers without touching the publisher), performance (parallel consumers), scalability | Usually increases latency (intermediary); delivery can be ensured (durable queues, dead-letter queue) but latency cannot; ruled out for real-time, transactional work and state queries |

**Conflicting readings on performance.** One reading says it benefits maintainability and does not benefit testability or performance; another says "performance would be lower because there is an intermediary"; another lists Pub/Sub as a performance pattern. A more precise reading: "Actually, it favors performance [...] because it works at the same time. It is not latency, but it is performance." Practical rule: name modifiability as the favored attribute (all sources agree); for performance, separate latency (goes up due to the intermediary) from consumer parallelism (favors); as a not-favored attribute use testability or latency.

**When not to use.** When an immediate synchronous response is required, for real-time or guaranteed latency, transactional operations or state queries.

**Examples.** Sensors in houses of a real-estate company, each message processed differently (security, administration, maintenance): Pub/Sub with routing. Payments and Notifications: a pending sale, a durable `SolicitudesPago` queue consumed by a worker, a `ResultadoPago` topic with three subscribers. SmartParking: fanout exchange with two subscribers idempotent by `eventId`. Webhooks are read both as Pub/Sub (modifiability or performance depending on the case) and as Introduce concurrency; mention both readings.

**What to draw.** C&C / component diagram with publisher, broker (exchange), queues (stereotype `«queue»`, durable where needed), topic and subscribers; label connectors with their protocol (`AMQP`). Do not mix views. See [uml-component-diagram.md](skill-architecture-views-uml://references/uml-component-diagram.md).

**Technologies.** RabbitMQ (exchange with routing key or fanout); Bull and Redis (an established way to implement Pub/Sub).

**Pitfalls.** Saying Pub/Sub is Observer; claiming availability for it (some sources say it "absorbs peaks"; here it favors modifiability, performance and scalability and raises latency); listing four variants (there are three).

## 6. Fire and forget

**Use when**: a request can be accepted immediately and processed later at the consumer's own pace.

**Problem and solution.** "Enqueue the event when it arrives, respond to the user as soon as it is in the queue, and let another component process it at its own pace."

**Tactic chain.** Performance, Control resource demand, Limit event response: "I give you 200 and I receive, I cut there", without limiting the number of events. Manage work requests is also arguable. Another accepted reading treats a Bull queue as Limit event response.

**Hurts.** The 200 does not mean the work was processed (temporal consistency: "it gave me 200 but it is not there yet").

**Example.** Livestock fair registration: Express validates with Zod, enqueues, responds 200 immediately.

## 7. Competing consumers

**Use when**: consumers cannot keep up with the rate at which messages are produced.

**Problem.** "When consuming messages in a publish and subscribe system, it may happen that consumers cannot keep up with the rate at which they are produced. That problem is usually solved with a pattern known as competing consumers."

**Solution.** More than one consumer on the same queue: "introducing concurrency favors the platform [...] Here I have more than one consumer for the same queue."

**Tactic chain.** Performance, Manage resources, Introduce concurrency (the accepted answer); Maintain multiple copies of computations (Mantener múltiples copias de cómputo) is also valid because the instances are replicated: say both. Side effect: active redundancy (availability). A backend replicated behind a load balancer, by contrast, is Maintain multiple copies of computations.

**Hurts.** Order is lost (elaboration); a delivery can repeat, which raises idempotency (mentioned, not developed here). The definition of idempotent (processing twice gives the same result) is [BEYOND THIS GUIDE]. The bottleneck may move to the database.

**Example.** Pizzeria: an API enqueues orders in RabbitMQ, two workers on the same queue with ACK; if one dies without ACK the order is redelivered; Docker restarts the process.

## 8. Retry, poison messages and the dead-letter queue (DLQ)

**Use when**: a consumer fails and re-enqueues messages to retry, and you must handle messages that always fail without losing them.

**Problem.** A consumer that fails re-enqueues the message to retry. Which attribute does the retry serve, what can go wrong, and how do you handle poison messages without deleting them permanently?

**Solution and chain.**

1. Attribute of the retry: Availability, Recover from faults, Preparation and repair, Retry (with exponential backoff and jitter, caring about idempotency). The retry is never performance.
2. Problem: a poison message (malformed or always failing) returns to the queue and is retried indefinitely: infinite loop, consumes CPU and consumer time, takes the place of healthy messages and lowers throughput.
3. Fix: limit retries; after the maximum, move the message to a dead-letter / problematic-messages queue (cola de mensajes muertos, DLQ). It is not deleted; it is stored with its cause. Tactic: Availability, Ignore faulty behavior ("a message with invalid data is set aside in a problematic-messages queue to handle later").
4. Detect with monitoring of the DLQ depth; reprocess from the DLQ after fixing.

**Related.** "It can create that dead queue" for delivery; ACK with redelivery (without ACK, the broker redelivers). Configuration details of DLQ in RabbitMQ or Bull are [BEYOND THIS GUIDE]; this guide only names "queues with retries and DLQ".

**Hurts.** Complexity; one more queue to monitor.

**Pitfall.** Writing that retry is performance; confusing retry with Circuit Breaker.

## 9. CQRS (Command Query Responsibility Segregation)

**Use when**: reads and writes against the same store conflict (asymmetric load, locks, reports blocking transactions, different permissions) in a specific part of the system.

**Problem.** Reads and writes against the same repository: asymmetry between what is written (many transactional movements) and what is read (reports, aggregated queries), locks and stuck queries, or the need for different permissions. Motivating anecdote: an "Orders" table in a monolith with unoptimized queries that locked it ("Do not run reports, they block the system").

**Solution.** The client sends commands to the command model, which writes; an event updates a materialized view; the query model reads from there. The "other store" can be views, tables, collections or two databases: "what matters is separating the write logic from the read logic". "It is applied when it fits; when not, not."

**Synchronization.** Recommended: a message broker (Pub/Sub). A trigger only if both tables are in the same database. Discarded options: synchronizing directly in each command, automatic replication, and polling with a daemon. Define a freshness SLA.

**Tactic chain.** The exact branch of the tree is not well established; describe it as separating read and write logic, and name the attributes.

| Favors | Hurts |
|---|---|
| Performance (scale reads and writes separately: "allows scaling reads independently of writes"; optimize schemas: read side with indexes, write side with few); maintainability (write changes do not touch reads; separates teams); different permissions | Consistency (eventual, needs a freshness SLA); more complexity, "many parts, many points of failure"; synchronization of both models |

**Rules.**

- Valid reason for physically different models: performance and scalability.
- Queries use materialized views: "reading from the command model breaks CQRS".
- A database replica is not CQRS.
- Apply it to parts of the system ("it is not saying: my style will be CQRS"); using it for the whole system is wrong.
- Do not use it for simple CRUD.
- In an ADR introducing CQRS, the advantages and disadvantages must be clear.

**What to draw.** C&C view with Command API, Query API, the broker, two stores (write store and read projection), ports labeled `«HTTP»` and `«AMQP»`.

**Technologies.** Write database (PostgreSQL), read projection (MongoDB or a view), RabbitMQ or Bull to synchronize. SmartParking used a projection in MongoDB.

**Pitfalls.** Calling a replica CQRS; not naming eventual consistency; applying it everywhere. Some sources accept "two logical models on the same database", which this guide does not develop.

## 10. Event Sourcing

**Use when**: chronology of changes matters (accounting movements, stock, race conditions) and you accept extra complexity. It is outside the required scope.

**Solution.** Instead of saving the object, save a chronological log of events as they arrived (name, date/time, JSON); asynchronously they are converted into the read model. It is sometimes called "event driven".

**Hydration (hidratación).** When synchronizing, the entity is refreshed by applying the events chronologically (for example "create payment" at 19:18, "payment accepted" at 20:30; the query side keeps the last state). Written once, never modified.

**Hurts.** "Sometimes they are unnecessary complexities." Do not use it as filler.

## 11. Circuit Breaker

**Use when**: service A calls service B and repeated failures of B must stop A from continuing to call it for a while.

**Problem and solution.** An availability pattern (not a tactic) for communication between service A and service B. "The Circuit Breaker is a thermal breaker": if there are too many failures, it temporarily stops calling the service.

**States.**

```
            failures > threshold
 CLOSED ───────────────────────► OPEN ──(every so often)──► HALF-OPEN
 (normal calls)                  (diverted to fallback)      limited test calls
    ▲                                                            │
    └──────────────── tests OK ──────────────────────────────────┤
                      OPEN ◄────────────── tests fail ───────────┘
```

| State | Behavior |
|---|---|
| Closed (cerrado) | Normal calls; everything works |
| Open (abierto) | Calls are diverted to a fallback: "it cannot continue the normal flow [...] Open goes to the detour" |
| Half-open (semiabierto) | Lets limited test calls through to decide whether to return to closed or stay open |

**It is not a retry.** Retry assumes the problem is transient and repeats a few times; the Circuit Breaker stops calling for a time. They can be combined with care: the breaker holds state and, if something goes down, you may lose track of which retry you were on. There are configurable libraries.

**Tactic chain.** Exact tree branch not well established. Relating the fallback flow to graceful degradation or an alternative response is an [ASSUMPTION].

**Favors / hurts.** Favors availability; holds state; adds a library dependency.

**What to draw.** Service A, the breaker between A and B, service B, and the fallback path; optionally the state machine above.

## 12. Gatekeeper and Federated Identity

**Use when**: you need a pattern that improves security by controlling who enters and how actors are authenticated and authorized.

**Gatekeeper ("the doorman", el portero).** Linear scheme: the client talks only to the gatekeeper, which calls the authentication services and forwards requests to the internal services.

**Federated identity (identidad federada).** Whoever authenticates is different from whoever authorizes, and the client talks to both. There is a trust relationship between the Service and the IdP (identity provider); focus on authenticating: the service trusts what the third party issued.

| | Gatekeeper | Federated identity |
|---|---|---|
| Client talks to | Only the gatekeeper | Both the IdP and the service |
| Who authenticates | Auth service behind the gatekeeper | External IdP |
| Token mechanism | JWT can be used | JWT can be used |

**Tactic chain.** Security, Resist attacks, Authenticate actors (and Authorize actors): "it is a pattern, but the tactic would be authentication. You would have authorization too." JWT, OAuth and OIDC are tools: "JWT is not a tactic [...] it is a tool."

**Favors / hurts.** Gatekeeper "has its pros and cons". As an own reading: a single entry point centralizes authentication and exposure, but concentrates latency and is a critical point [BEYOND THIS GUIDE]. Federating identity with an intermittent connection: in favor, security, usability and modifiability (less own authentication code); against, availability, because it depends on a third party with poor connectivity.

**What to draw.** Gatekeeper: client, gatekeeper, authentication service, internal services, with the client connected only to the gatekeeper. Federated identity: client, IdP and service, with the trust relationship between service and IdP.

**Technologies.** JWT (signed token that the service verifies, checked in an Express middleware), OAuth 2.0, OIDC. See [security.md](skill-architecture-quality-attributes://references/security.md).

## 13. Orchestration vs choreography (and the ESB)

**Use when**: several services must be coordinated and you must decide whether a central controller or a chain of calls drives the flow.

Orchestrate is an integrability tactic inside the category Coordinate; it is treated here because of its relation to the ESB and to Pub/Sub.

| | Orchestration (orquestar) | Choreography (coreografía) |
|---|---|---|
| Control | A central control mechanism coordinates the invocation of services without them knowing each other | A sequence of calls where each component calls the next (A calls B, B calls C) |
| Example | Incomplete data arrives; query A, B and C; assemble the JSON | Payment gateway with a callback URL |

- Orchestration is more active than an intermediary, which only receives, adapts and delivers.
- The difference "is rather topological", not a matter of sender or receiver side.
- A pipeline is more specific (interchangeable filters, defined order).
- The ESB in SOA is an orchestrator, with routing and transformation responsibilities; it favors interoperability; it is a single point of failure and adds latency (see [styles.md](styles.md)).

Chain: Integrability, Reduce distance, Coordinate, Orchestrate. See [integrability-interoperability.md](skill-architecture-quality-attributes://references/integrability-interoperability.md).

## 14. MVC

**Use when**: the requirements ask you to classify Model, View and Controller and name the attribute and tactics they implement.

MVC is not in the catalog used here, but it comes up in design exercises. A compatible reading from some sources, less established:

- Structure category: module structures (they split code into responsibilities with static dependencies).
- Attribute: modifiability.
- Tactics from the modifiability tree: Increase cohesion (Incrementar la cohesión: Split module / Semantic coherence, coherencia semántica) and Reduce coupling (Use an intermediary: the Controller mediates between View and Model).

## 15. Pitfalls

**Use when**: reviewing an ADR, view or tactics answer that involves a pattern.

| Pitfall | Correct reading |
|---|---|
| Answering "RabbitMQ" when asked for a tactic | Attribute, category, tactic, then technology |
| Saying Pub/Sub is the Observer pattern | Pub/Sub is distributed, asynchronous architecture; Observer is OO design without a queue |
| Saying Pipes and Filters fits interactive requirements | No: asynchronous nature |
| Letting the filter decide the next queue | The pipeline decides |
| Calling a database replica CQRS, or using it everywhere | "A replica is not CQRS"; apply to parts |
| Not naming what CQRS hurts | Eventual consistency and complexity |
| Pattern ADR without trade-offs or alternatives considered | Pub/Sub raises latency; CQRS adds synchronization; Layers adds indirection; list alternatives as "discarded" |
| Writing that retry is performance | It is availability |
| Confusing Circuit Breaker with retry | The breaker stops calls; retry repeats |
| Listing Gatekeeper, Pub/Sub, CQRS or Circuit Breaker as tactics | They are patterns |
| Mixing layer and tier, or leaving bridging uncommented | Layer is code, tier is physical |
| Competing consumers without idempotency or order | Order is lost and deliveries can repeat |
| Using Event Sourcing as filler | Outside the required scope |
| Using Mermaid / flowchart as UML | Does not meet the component notation (see [uml-component-diagram.md](skill-architecture-views-uml://references/uml-component-diagram.md)) |

**How to explain well.** Tie each claim to the requirements (fact, theoretical antecedent, conclusion); declare assumptions; name the cost; in UML use stereotypes and connector protocols (`«queue»`, AMQP, TCP/SQL) and do not mix views; for every pattern say when not to use it (Pipes and Filters: interactive use; Pub/Sub: immediate synchronous response; CQRS: simple CRUD).

## 16. Self-check

**Use when**: you want to verify you can apply the patterns material without looking.

1. **IoT platform processes sensor data in stages (validation, enrichment, normalization) and more steps will be added. Which pattern, which attributes, which technologies and view? Why not for interactive use?** Pipes and Filters. Modifiability (encapsulated filters can be added or reordered without touching the others) and performance (Introduce concurrency: queued filters work at the same time). Pipes as queues outside the instance: RabbitMQ or Bull on Redis. C&C view with `«filter»` components (Validation, Enrichment, Normalization) with in/out ports, `«pipe»` connectors in an external broker, the pipeline deciding routing, a discard exit, ingestion and destination. Not interactive: the request would wait without knowing how long.
2. **List the Pub/Sub variants with pros and cons.** List-based (publisher keeps the subscriber list; couples publisher to subscribers); broadcast-based (sent to all; inefficient if most ignore it); content-based by topic (filtered in the broker; Rabbit with routing key).
3. **Which tactic is fire and forget?** Performance, Control resource demand, Limit event response; Manage work requests also accepted.
4. **Several consumers on one queue: attribute and tactic.** Performance, Manage resources, Introduce concurrency (also Multiple copies of computations). Trade-off: order lost; tolerate repetitions (idempotency).
5. **A consumer re-enqueues on failure. Attribute of the retry, the problem, and how to keep poison messages.** Availability, Recover from faults, Preparation and repair, Retry. Poison messages loop forever, consuming CPU and blocking healthy messages. Limit retries (with backoff and jitter), move to a DLQ (Ignore faulty behavior), monitor its depth and reprocess after fixing.
6. **Describe CQRS: attribute favored, attribute affected, technologies, view.** Command writes, query reads from a materialized view, synchronized by a broker. Favors performance (scale reads and writes independently) and maintainability. Affects consistency (eventual); adds complexity and points of failure. PostgreSQL for writes, MongoDB or a view for reads, RabbitMQ or Bull to synchronize. C&C with Command API, Query API, broker, two stores, `«HTTP»` and `«AMQP»` ports. A replica alone is not CQRS.
7. **What is hydration in Event Sourcing?** Refreshing the entity by applying the event log chronologically; the query side keeps the last state. Outside the required scope.
8. **States of the Circuit Breaker.** Closed (normal calls), open (diverted to fallback), half-open (limited tests to return to closed or stay open). It is not a retry.
9. **Name a security pattern, its tactic and a technology; contrast Gatekeeper and federated identity.** Gatekeeper: the client talks only to the doorman, which calls authentication and forwards to internal services. Federated identity: an IdP authenticates, the service trusts it, the client talks to both. Security, Resist attacks, Authenticate actors (and Authorize). JWT, OAuth/OIDC as tools. Federating with intermittent connectivity gains security, usability and modifiability, and loses availability.
10. **Controllers / DomainEntities / DAL with controllers calling the DAL directly: pattern, attributes, is it used well?** Layers. Favors testability and modifiability; may hurt performance through indirection. Not used well: layer bridging makes it not very modular.
11. **MVC: structure, attribute, two tactics.** Module structure; modifiability; Increase cohesion (Split module) and Reduce coupling (Use an intermediary: the Controller).
