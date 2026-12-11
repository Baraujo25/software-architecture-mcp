# Tactics Overview: From Quality Attribute to Technology

This reference explains what an architectural tactic is, how it differs from a style, a pattern and a technology, and how to apply tactics to a real system without skipping levels. It puts all five core tactic trees on one page, lists the things people wrongly call tactics, and gives a recipe plus worked examples for the step "Apply tactics and map to technologies".

Read it before opening any single-attribute reference ([performance.md](performance.md), [availability.md](availability.md), [modifiability.md](modifiability.md), [integrability-interoperability.md](integrability-interoperability.md), [security.md](security.md), [deployability.md](deployability.md), [testability.md](testability.md)).

## 1. What a tactic is

**Use when**: you need a precise definition of "tactic" or must explain how it differs from a style, a pattern or a tool.

**Definition used in this guide.** A tactic (táctica) is "a path to favour a quality attribute, inside its category, agnostic of technology". Tactics do not tell you how to implement anything; they orient the design. They are more fine-grained than a pattern. The book definition is: "a design decision that influences the control of a quality attribute response".

**Tactics come from the book, not from your imagination.** "A tactic cannot be invented, nor can it be a technology." For a performance problem you do "the book analysis, the little tree" and say, for example, "here I want to manage resources, I want to maintain multiple copies of data, and with that I build a cache". Using the exact book name of the tactic matters: naming it precisely is worth more than describing it vaguely.

**Four distinct levels.**

| Level | What it is | Example |
|---|---|---|
| Style (estilo) | Family of architectures; the most general level | Layers favours modifiability; monolith, service-based, microservices |
| Pattern (patrón) | Recipe that applies one or several tactics plus a design principle; can touch several attributes | Pipes and Filters: performance (concurrency between filters) and modifiability (encapsulated filters) |
| Tactic (táctica) | A specific path to favour one attribute inside a category | Introduce concurrency, defer binding, ping/echo |
| Technology or tool (tecnología / herramienta) | How it is implemented; always last in the chain | RabbitMQ, Bull, Redis, PM2, NGINX, JWT |

**One tactic can serve several attributes.** Examples:

- Abstract common services (Abstraer servicios comunes) appears in both the modifiability tree and the integrability tree.
- The same mechanism "several running instances" is, in performance, Maintain multiple copies of computations (Mantener múltiples copias de cómputo) and, in availability, active redundancy (redundancia activa, under Redundant spare). The availability tree has no leaf called "multiple copies of computations".

**The tree is a decision tree.** Attribute at the top, categories in the middle, tactics at the leaves. The categories "are not there for aesthetics, they are there for semantics": they tell you which way to go. You never apply every tactic; you pick according to the case and its trade-offs.

**Architecture decision versus design decision.** An architecture decision affects structures, components and relationships, and therefore quality attributes. "I will use Node.js", "I will use Strategy", "I will use Rabbit" are design or tool decisions and do not count as architecture decisions. The correct path is: an attribute worries you, you think of a tactic from that attribute's tree, and that leads to the architecture decision (which you then record as an ADR, see [adr-format.md](skill-architecture-decision-records://references/adr-format.md)).

## 2. The mandatory chain

**Use when**: you write any tactic in a design document, ADR or review; every tactic must be written as this chain.

```
QUALITY ATTRIBUTE (measurable, backed by a 6-part scenario)
 └─ CATEGORY (and sub-category if the tree has one)
     └─ TACTIC (book name)
         └─ (PATTERN or STYLE that applies it, if any)
             └─ TECHNOLOGY or TOOL (only at the end, "if it eventually needs something")
```

One way to phrase it: "Attribute, quality, category, tactic. And then, if it eventually needs something, you can say: with such implementation, with such technology. But never something dangling." Other useful phrasings:

- "Modifiability, comma, reduce coupling, then restrict dependencies."
- "To favour modifiability, what I have to say is that, in pursuit of reducing coupling, we will implement abstract common services. It is a little verse, but I can never lose the hierarchy."
- "If I do not join these three levels, the argument is incomplete."
- "The idea is quality attribute, category, sub-categories if there are any, and inside, explain what the tactic is about. And then, if there is an associated tool, you say: with this I want to use such a thing."

Written examples of the chain:

```
Performance -> Manage resources -> Maintain multiple copies of data -> (cache) -> Redis
Performance -> Manage resources -> Introduce concurrency -> (producer/consumer over a queue) -> RabbitMQ or Bull
Security -> Resist attacks -> Authenticate actors (and Authorize actors) -> (Gatekeeper pattern) -> JWT, OpenID Connect
Integrability -> Adapt -> Tailor interface -> (adapter component) -> REST adapters + schema validation (zod)
Modifiability -> Reduce coupling -> Use an intermediary -> (Publish/Subscribe pattern) -> message broker
Availability -> Recover from faults -> Preparation and repair -> Retry -> Bull or RabbitMQ (ACK and redelivery)
```

## 3. All five trees on one page

**Use when**: you need the full menu of tactics to choose from, or want to check that a tactic name and its category are correct.

There are five core trees: availability, performance, security, modifiability and integrability ("make five little trees to memorise them"). First memorise the tree, then understand each leaf. Deployability and testability have smaller, less established trees and are summarised at the end.

**Category map and weight.**

| Attribute | Categories | Typical weight | Detailed reference |
|---|---|---|---|
| Performance (Performance) | Control resource demand (Controlar la demanda) / Manage resources (Manejar / gestionar recursos) | Primary | [performance.md](performance.md) |
| Availability (Disponibilidad) | Detect faults (Detectar fallas) / Recover from faults (Recuperarse de fallas), with sub-categories Preparation and repair (Preparación y reparación) and Reintroduction (Reintroducción) / Prevent faults (Prevenir fallas) | Primary | [availability.md](availability.md) |
| Modifiability (Modificabilidad) | Increase cohesion (Aumentar cohesión) / Reduce coupling (Reducir acoplamiento) / Defer binding (Diferir enlace) | Primary | [modifiability.md](modifiability.md) |
| Integrability (Integrabilidad) | Limit dependencies (Limitar dependencias) / Adapt (Adaptar) / Coordinate (Coordinar) | "Very important" | [integrability-interoperability.md](integrability-interoperability.md) |
| Security (Seguridad) | Detect attacks (Detectar ataques) / Resist attacks (Resistir ataques) / React to attacks (Reaccionar a ataques) / Recover from attacks (Recuperarse de ataques) | Primary | [security.md](security.md) |
| Deployability (Deployabilidad), conceptual only | Two branches: managed deployment pipeline and managed deployment system; exact leaf names less established | "A little" | [deployability.md](deployability.md) |
| Testability (Testeabilidad) | Control and observe system state (Controlar y observar el estado): sandboxing | "Very little" | [testability.md](testability.md) |

**Marking convention.** Leaves marked (C) are well established; (partial) denotes less common leaves; (book only) denotes leaves found only in SAP. Unmarked leaves come from the book tree with little further development. Security follows the book tree directly, so no security leaf is marked.

### Performance

```
PERFORMANCE
├─ Control resource demand (Controlar la demanda)
│   ├─ Limit event response (Limitar la respuesta a eventos)              (C)
│   ├─ Manage work requests / manage event rate (Gestionar solicitudes)   (C)
│   ├─ Prioritize events (Priorizar eventos)                              (partial)
│   ├─ Reduce computational overhead (Reducir sobrecarga computacional)   (C)
│   ├─ Increase resource efficiency (Aumentar la eficiencia de los recursos) (C)
│   └─ Bound execution times (Acotar tiempos de ejecución)                (book only)
└─ Manage resources (Manejar / gestionar recursos)
    ├─ Introduce concurrency (Introducir concurrencia)                    (C)
    ├─ Maintain multiple copies of computations (Mantener múltiples copias de cómputo) (C)
    ├─ Maintain multiple copies of data (Mantener múltiples copias de datos) (C)
    ├─ Increase resources, vertical (Incrementar recursos)                (partial)
    ├─ Bound queue sizes (Acotar el tamaño de las colas)                  (book only)
    └─ Schedule resources (Planificar recursos)                           (partial)
```

### Availability (all 26 leaves well established)

```
AVAILABILITY
├─ Detect faults (Detectar defectos / fallas)
│   ├─ Monitor
│   ├─ Ping/Echo
│   ├─ Heartbeat
│   ├─ Timestamp
│   ├─ Condition monitoring
│   ├─ Sanity checking
│   ├─ Voting
│   ├─ Exception detection
│   └─ Self-test
├─ Recover from faults (Recuperarse de defectos / fallas)
│   ├─ Preparation and repair (Preparación y reparación)
│   │   ├─ Redundant spare
│   │   ├─ Rollback
│   │   ├─ Exception handling
│   │   ├─ Software upgrade
│   │   ├─ Retry
│   │   ├─ Ignore faulty behavior
│   │   ├─ Graceful degradation
│   │   └─ Reconfiguration
│   └─ Reintroduction (Reintroducción)
│       ├─ Shadow
│       ├─ State resynchronization
│       ├─ Escalating restart
│       └─ Nonstop forwarding
└─ Prevent faults (Prevenir defectos / fallas)
    ├─ Removal from service
    ├─ Transactions
    ├─ Predictive model
    ├─ Exception prevention
    └─ Increase competence set
```

### Modifiability

```
MODIFIABILITY
├─ Increase cohesion (Aumentar cohesión)
│   ├─ Split module (Dividir módulo)
│   └─ Redistribute responsibilities (Redistribuir responsabilidades)
├─ Reduce coupling (Reducir acoplamiento)
│   ├─ Encapsulate (Encapsular)
│   ├─ Use an intermediary (Usar un intermediario)
│   ├─ Abstract common services (Abstraer servicios comunes)
│   └─ Restrict dependencies (Restringir dependencias)
└─ Defer binding (Diferir enlace)
    ├─ Component replacement (Reemplazo de componentes)
    ├─ Parameterization (Parametrización)
    ├─ Configuration-time binding / configuration files (Archivos de configuración)  (partial)
    ├─ Resource files (Archivos de recursos)
    ├─ Discovery
    ├─ Interpret parameters / interpreters (Interpretar parámetros)                   (partial)
    ├─ Polymorphism (Polimorfismo)
    ├─ Aspects                                                                       (book only)
    └─ Shared repositories                                                           (book only)
```

### Integrability (all 10 leaves well established)

```
INTEGRABILITY
├─ Limit dependencies (Limitar dependencias)        -> reduces the number of dependencies
│   ├─ Encapsulate (Encapsular)
│   ├─ Use an intermediary (Usar un intermediario)
│   ├─ Restrict communication paths (Restringir caminos de comunicación)
│   ├─ Adhere to standards (Adherir a estándares)
│   └─ Abstract common services (Abstraer servicios comunes)
├─ Adapt (Adaptar)                                  -> reduces distance
│   ├─ Discover (Descubrir)
│   ├─ Tailor interface (Adaptar a medida)
│   └─ Configure behavior (Configurar comportamiento)
└─ Coordinate (Coordinar)                           -> reduces distance
    ├─ Orchestrate (Orquestar)   [variant discussed: choreography]
    └─ Manage resources (Gestionar recursos)
```

### Security

```
SECURITY
├─ Detect attacks (Detectar ataques)
│   ├─ Detect intrusion (Detectar intrusión)
│   ├─ Detect service denial (Detectar denegación de servicio)
│   ├─ Verify message integrity (Verificar integridad de mensajes)
│   └─ Detect message delay (Detectar demora de mensajes)
├─ Resist attacks (Resistir ataques)
│   ├─ Identify actors (Identificar actores)
│   ├─ Authenticate actors (Autenticar actores)
│   ├─ Authorize actors (Autorizar actores)
│   ├─ Limit access (Limitar acceso)
│   ├─ Limit exposure (Limitar exposición)
│   ├─ Encrypt data (Cifrar / encriptar datos)
│   ├─ Separate entities (Separar entidades)
│   └─ Change default settings (Cambiar la configuración por defecto)
├─ React to attacks (Reaccionar a ataques)
│   ├─ Revoke access (Revocar acceso)
│   ├─ Lock computer (Bloquear la computadora)
│   └─ Inform actors (Informar a los actores)
└─ Recover from attacks (Recuperarse de ataques)
    ├─ Maintain audit trail (Mantener traza de auditoría)
    └─ Restore (Restaurar)  (see also availability)
```

### Deployability and testability (short trees)

```
DEPLOYABILITY (conceptual; branch names established, some leaf names only described)
├─ Managed deployment pipeline
│   ├─ Scaled / gradual rollouts (Rollout gradual / escalado)
│   ├─ Rollback
│   └─ Script deployment
└─ Managed deployment system
    ├─ Multiple service versions (mediate invocation)
    ├─ Package dependencies with consistent versions
    └─ Switches to disable functionality (feature flags / feature toggle)

TESTABILITY (only branch developed here)
└─ Control and observe system state (Controlar y observar el estado)
    └─ Sandboxing / virtualize resources (stubs, mocks, dependency injection)
```

## 4. What is NOT a tactic

**Use when**: someone proposes a pattern, protocol or product as "the tactic", or you need to find the real tactic behind a familiar tool.

| What people answer | What it actually is | Tactic behind it |
|---|---|---|
| Gatekeeper | Security pattern: entry door that calls authentication and routes to internal services | Security -> Resist attacks -> Authenticate actors (and Authorize actors) |
| Federated identity (identidad federada) | Security pattern; whoever authenticates is different from whoever authorises | Authenticate actors (the pattern focuses on authentication) |
| Publish/Subscribe (Pub/Sub) | Pattern | Modifiability -> Reduce coupling -> Use an intermediary; also helps performance by introducing concurrency |
| CQRS | Pattern that separates read logic from write logic | Favours performance and maintainability; costs eventual consistency and complexity |
| Circuit Breaker | Availability pattern (closed, open, half-open); it is not retry | Availability (the book does not list it as a leaf; it is an associated pattern next to Prevent faults, often compared with retry) |
| ESB (in SOA) | Pattern / architecture that routes and transforms messages; single point of failure | Integrability -> Coordinate -> Orchestrate; SOA favours interoperability |
| JWT | Tool: "JWT is not a tactic, it is a tool for the tactic, which would be authorize" | Authorize actors (also Verify message integrity, because it is signed) |
| OAuth 2.0 | Authorisation protocol, not an authentication protocol | Authorize actors |
| OpenID Connect | Identity protocol (ID token in JWT) | Authenticate actors |
| RabbitMQ, Bull | Queue technologies: "Bull or RabbitMQ is not a tactic" | Introduce concurrency (performance); Retry and a dead-letter queue for availability |
| Cache (Redis) | Implementation of the tactic | Maintain multiple copies of data |
| PM2, NGINX, load balancer | Tools | PM2 cluster = Maintain multiple copies of computations (performance) and active redundancy (availability) |
| K6 | Load-measurement tool | None; it measures performance |
| Webhook | Mechanism | Introduce concurrency (performance); in integrability it is an example of choreography under Coordinate |

Reading rule: Gatekeeper, Pub/Sub, CQRS and Circuit Breaker are patterns; JWT, OAuth, RabbitMQ, Bull, PM2 and Redis are technologies. Write the chain attribute -> category -> tactic first and the technology only afterwards.

## 5. Recipe: apply three tactics to a system

**Use when**: you are at the design step "Apply tactics and map to technologies" and must propose tactics for a concrete system with their attribute, effect and technology.

For each tactic you must state: (a) the quality attribute it favours, (b) how the tactic improves that attribute in THIS system, and (c) one or more concrete technologies. The tactics may repeat the ones in your ADRs or be new ones, and they do not have to belong only to the two dominant attributes you chose earlier. Keep each answer short.

Steps:

1. Pick the attribute and quote the fact from the requirements that makes it matter (for example "in the harvest peak ...").
2. Name the category (and sub-category) from the book tree.
3. Name the tactic with its book name.
4. Write one or two sentences on how it improves the attribute in this case, anchored on a fact from the requirements. Use the pattern "fact -> background -> conclusion": the fact from the requirements, the background from theory, then elaborate.
5. Add the technology (one or more) at the end.
6. State the trade-off (the cost) in a few words.

One-line template per tactic:

```
<Attribute> -> <Category> [-> <Sub-category>] -> <Tactic>
How it improves THIS system: <fact from the requirements> + <what the tactic does about it>
Technology: <tool 1>, <tool 2>
Trade-off: <cost: complexity, consistency, point of failure, latency, ...>
```

**Worked set 1 (Agrotrack: harvest peaks, heterogeneous integrations, external actors).**

| # | Attribute | Category | Tactic | How it improves this system | Technology |
|---|---|---|---|---|---|
| 1 | Security | Resist attacks | Authenticate and authorize actors (entry door with the Gatekeeper pattern) | Many external actors (auditors, producers, logistics) come in through a single point that validates identity before reaching internal services | JWT; OAuth / OpenID Connect |
| 2 | Performance | Manage resources | Introduce concurrency (queue with workers) | Sensor readings tolerate delay: they are queued and workers process them without competing with queries | RabbitMQ, or Bull on Redis |
| 3 | Integrability | Adapt | Tailor interface | A translator validates and converts IoT and ERP formats without touching those systems | REST adapters; schema validation (zod) |

**Worked set 2 (MediTurno: appointment booking with peaks).** You need not limit yourself to the two dominant attributes ("we could pick another one").

| # | Chain | How it improves this system | Technology |
|---|---|---|---|
| 1 | Performance -> Manage resources -> Maintain multiple copies of computations | The peak saturates compute; capacity grows by adding instances of the service that receives the peak | Load balancer + PM2 cluster |
| 2 | Performance -> Manage resources -> Introduce concurrency | Notifications do not block the booking confirmation: they go through a queue to workers | Queue + workers (RabbitMQ or Bull) |
| 3 | Modifiability -> Reduce coupling -> Restrict dependencies | Scheduling rules do not touch Payments or Notifications, so the second dominant attribute also gets a tactic | Layers or modules with interfaces |
| Alt. | Availability -> Recover from faults -> Preparation and repair -> Retry | Retry when sending notices to messaging providers | Bull or RabbitMQ with backoff |

## 6. Go-to decisions (cue phrase to full chain)

**Use when**: you recognise a typical phrase in the requirements and want the ready-made chain, its (+)/(-), what to draw in the component view and which technology to propose.

| Cue in the requirements | Chain | (+) | (-) | What to draw | Technology |
|---|---|---|---|---|---|
| Load peaks; events that "tolerate some delay or reprocessing" next to others that must be consistent and auditable | Performance -> Manage resources -> Introduce concurrency (variant: Control demand -> Limit event response / Prioritize events). Several consumers of one queue = introduce concurrency | The system copes with a huge number of events; nothing that does not need real time is processed on the spot | Temporal consistency ("it returned 200 but it is not there yet"); more complexity; queue and workers must be monitored | Producer, queue with protocol stereotype (AMQP) and workers; critical events take the direct path | RabbitMQ or Bull (Redis). The ADR says "message queue", not the tool |
| Integrates IoT, ERP, providers with different formats or old APIs; "I need to adapt two systems" | Integrability -> Adapt -> Tailor interface | Integration complexity stays outside, in an intermediary, without touching either system; reduces syntactic and semantic distance | One interface per integration; the adapter is a new component and an extra point of failure | One adapter component per external system, with a port toward the external and the domain interface inward | Adapters and zod (validation and format mapping) |
| The peak saturates compute; "grow without oversizing" | Performance -> Manage resources -> Maintain multiple copies of computations. PM2 cluster adds active redundancy (availability) | Capacity grows by instances; if one falls, the balancer uses the others | Service must be stateless (state goes to DB or Redis); DB becomes the bottleneck; the balancer is a new component that must also be redundant; PM2 does not autoscale | Balancer and N identical instances (multiplicity 2..N) over the same DB | PM2 cluster, or PM2 fork plus NGINX reverse proxy; number of instances measured with K6 |
| Very frequent query, identifiable by key ("availability by professional, site and date") | Performance -> Manage resources -> Maintain multiple copies of data (the cache implements the tactic) | Avoids going to the DB for each query; offloads the DB | Stale data: invalidate and set a short TTL; critical data is validated against the DB, never the cache | `<<cache>>` component with TCP port, connected to the service that uses it | Redis; not everything is cached (a report with per-user filters is not) |
| External actors (auditors, clients, producers); "authentication providers" | Security -> Resist attacks -> Authenticate actors (and Authorize actors). Gatekeeper is the pattern | A single entry point centralises authentication and exposure | Single point of failure and possible bottleneck; mitigated with copies of computation | `<<gatekeeper>>` gateway (token validator and router); client talks only to it; identity provider as external | JWT (authorize), OpenID Connect (Auth0, Keycloak, Google, Okta); invalid signature gives 403, failed login 401 |
| The solution "must evolve frequently" (new events, rules, integrations, reports) | Modifiability -> Reduce coupling -> Restrict dependencies (alternatives: Use an intermediary, Abstract common services, Defer binding with polymorphism) | A change in one service affects the rest minimally; areas grow autonomously | More components in between; more complex; possible point of failure; indirection may hurt performance | Services exposing only their domain interface and calling each other through it; no direct access to another's data | Layers or modules with interfaces; the Layers pattern applies this tactic |
| A consumer fails and requeues; transient third-party failures | Availability -> Recover from faults -> Preparation and repair -> Retry; the poisoned message moved to a dead-letter queue = Ignore faulty behavior | Transient failures recover on their own; the failed message is not lost and can be reprocessed | A poisoned message retried forever burns CPU (limit retries); requires idempotency | Queue with its dead-letter queue ("problem queue") next to the workers | Bull or RabbitMQ (ACK and redelivery); exponential backoff and jitter |
| Heavy reads (reports) block massive writes | CQRS pattern (only in one part); favours performance and maintainability | Reads with indexes and materialised views; write changes do not touch reads | Eventual consistency and more complexity; a DB replica is not CQRS; do not apply it to the whole system | Command model, event, materialised view and query model, only in the affected part | Message broker plus a projection (for example in MongoDB) |
| Own module down during the peak, with "fast and reliable response" | Availability -> Detect faults -> Ping/Echo, with active redundancy (Recover -> Preparation and repair) | The balancer takes the fallen instance out of rotation and uses another | A 200 may mean "process alive, business unusable"; the shared DB is still a single point | Balancer health check toward each instance; redundant DB | Health endpoint (/ready), NGINX, PM2, Docker restart policy; justify only with your own outages |

## 7. From tactic to ADR

**Use when**: a tactic has been chosen and you must record it as an architecture decision.

Accepted free format: context, decision, purpose, trade-off and one line of options considered; status "approved". The (-) is never cut. The decision is an architecture decision (structures, components, relationships); the technology goes in the tactics-to-technology step, not in the ADR. Full guidance is in [adr-format.md](skill-architecture-decision-records://references/adr-format.md).

```
ADR-N · <verb + architecture decision>
Status: approved
Context: <phrase from the requirements that forces the decision>
Decision: <Attribute> -> <Category> -> <Tactic>: <what changes in components and relationships>
Alternatives considered: among <A>, <B> and <C>, <X> is chosen because <one-line reason>
Consequences:
  (+) <gain on the attribute, tied to the case>
  (-) <real cost: complexity, consistency, point of failure, ...>
```

Worked example (Agrotrack ADR-2):

- **ADR-2 · Take delay-tolerant events off the main line with a message queue and workers.** Status: approved.
- **Context**: in harvest peaks the requirements separate events that "must be recorded consistently and auditably" (lot reception, certificate issuance) from sensor readings that "can tolerate some delay or reprocessing".
- **Decision**: Performance -> Manage resources -> Introduce concurrency: delay-tolerant events are queued and a worker processes them on the other side of the queue; critical events keep the consistent, auditable path.
- **Alternatives considered**: among processing everything inline, scaling the whole service, and queueing only what can be deferred, queueing the deferrable is chosen because the harvest decides the volume and none of it needs real time. Accepted variant: Control demand -> Prioritize events / Limit event response.
- (+) The system copes even with an enormous number of events.
- (-) Temporal consistency ("it returned 200 but it is not there yet"); more complexity; queue and workers must be monitored.

## 8. Worked examples

**Use when**: you want to see how the chain is phrased in practice or how familiar mechanisms map to tactics.

**Phrasing examples.**

- Performance with cache: Performance -> Manage resources -> Maintain multiple copies of data -> hence a cache. The key review question is "what will be cached?": the cache implements the tactic and is not the tactic.
- Queue: "Then you will say: yes, but we will use a queue. Yes, but the tactic is introduce concurrency." In the Agrotrack queue ADR: "Using a message queue is an architecture decision ... but we do not have to talk about Rabbit."
- Webhook: "A webhook, remember this too, would be introduce concurrency."
- Pub/Sub: proposing Pub/Sub as a modifiability tactic gets the reply: "that is a pattern, not a tactic. The tactic is use an intermediary."
- JWT: "JWT is not a tactic ... it is a tool for the tactic that would be authorize. Do not mix tactic with technology."
- Gatekeeper: "We can say we will use a gatekeeper to act as the entry door for credentials and control access to internal services. That is a pattern, but the tactic would be authentication."
- "This tool solves such tactic of such category": PM2 in cluster mode "lets me manage resources, introduce several compute instances, and I can also reintroduce instances that have fallen"; Pipes and Filters introduces concurrency between filters (performance) and encapsulates (modifiability); CQRS separates reading and writing (performance; "it will not come for free").
- In a real project you can map a tactic that is already implemented, after checking it is truly solved that way and is not a side effect.

**Recognising tactics in everyday analogies (common readings).**

| Analogy | Attribute -> category -> tactic |
|---|---|
| Exclusive lane for ambulances and buses | Performance -> Control demand -> Prioritize events |
| Police redirecting traffic to parallel streets | Performance -> Manage resources -> Maintain multiple copies of computations, with a balancer |
| Traffic lights on motorway on-ramps | Performance -> Control demand -> Manage event rate (also read as "limit event response") |
| Several lanes on a road | Performance -> Maintain multiple copies of computations |
| Guards patrolling | Security -> Detect attacks -> Detect intrusion |
| Cameras that record licence plates, checked at month end | Security -> Recover from attacks -> Maintain audit trail |
| Display cases locked with a key and electrochromic glass | Security -> Resist attacks -> Limit access and Limit exposure |
| Environment variables that switch features on | Deployability -> Feature flags |
| Webhooks | Performance -> publisher-subscriber pattern (common reading) |

**Recognising tactics in technical mechanisms.**

| Mechanism | Attribute -> category -> tactic |
|---|---|
| A component sends messages to critical components and expects the same message back within a deadline | Availability -> Detect faults -> Ping/Echo and Monitor |
| Quotes of the last business day loaded into memory at start of day | Performance -> Manage resources -> Maintain multiple copies of data (Redis) |
| On a 503 from a provider, retry and then call another provider | Availability -> Recover -> Preparation and repair -> Retry and Reconfiguration |
| Mocks required in tests | Testability -> Control and observe state -> Sandboxing |
| Passwords stored as a hash | Security -> Resist attacks -> Encrypt data [ASSUMPTION: no established reading; hashing is one-way and is not classified here; Encrypt data is the nearest leaf] |
| Container introduced to respond fast and minimise dependency problems | Deployability |
| Compact objects signed with asymmetric keys | Security -> Detect attacks -> Verify message integrity (JWT) |
| Trunk-based development with environment variables controlling which code runs in production | Deployability -> Feature flags |

When a requirement asks for "the reintroduction tactic of availability", answer Recover -> Reintroduction, name one leaf (State resynchronization or Escalating restart) and one tool (PM2, Docker restart policy).

**Alternative readings that are accepted.**

- Pub/Sub and performance: one common reading says Pub/Sub does not benefit performance "because there is an intermediary". The defensible answer: latency goes up and throughput improves because consumers work in parallel.
- CQRS: canon is performance and maintainability with eventual consistency as the cost. Security (different permissions for reading and writing) was mentioned once as a possible extra reading.

## 9. Pitfalls

**Use when**: reviewing a tactic list, ADR or design document before you consider it done.

- Answering "RabbitMQ" or "Bull" as the tactic: it shows you do not know what a tactic is. "Do not confuse tactic with tool. The tactic must be the little tree, it must come out of the category, of the attribute."
- Writing a pattern as a tactic: Gatekeeper, Pub/Sub, CQRS, Circuit Breaker, ESB, federated identity.
- Calling JWT a tactic, or saying OAuth does authentication.
- A loose tactic with no attribute and no category: it weakens the design.
- Confusing the category with the tactic: "manage resources" is the category, not the tactic.
- Putting a technology or a design pattern in an ADR ("Node.js", "Strategy", "Rabbit"): those are design decisions.
- Writing "increase resources" without stating the attribute (it may be performance or scalability), or "scale up and down in peaks" as if it were performance.
- Justifying an attribute with "there are peaks" without presenting the scenario: "You do not imagine it, you present it."
- An ADR or tactic without trade-off: it is not "the happy story"; trade-offs are what make the argument.
- Adding a tactic unrelated to the case (for example federated authentication when the requirements do not ask for it).
- Inventing tactic names, or listing "graceful degradation" and "reintroduction" as flat availability leaves, or "reduce module size" as a modifiability category. In the book tree, Reintroduction is a sub-category with four leaves and modifiability has three categories.
- Writing "Cache / Maintain multiple copies of data" as if they were one thing: the tactic is the multiple copies; the cache implements it.
- Claiming a tactic controls only one attribute: the trees share tactics (Abstract common services).
- CAP and sequence diagrams are beyond the scope of this guide.
- Good explanations connect every tactic to a fact in the requirements, state assumptions first, name the cost of each decision, and do not mix answers to different problems.

## 10. Self-check

**Use when**: you want to verify you can produce correct chains without looking at the trees.

1. **What is a tactic and how does it differ from a pattern and a technology?** A tactic is a book path to favour a quality attribute inside a category, independent of technology. A pattern is a bigger recipe that can apply several tactics and touch several attributes (Pipes and Filters: performance and modifiability). A technology is the concrete implementation (RabbitMQ, Redis, PM2) and goes at the end of the chain.
2. **Write the full chain for "we use RabbitMQ so notices do not slow down appointment confirmation".** Performance -> Manage resources -> Introduce concurrency -> (producer/consumer pattern over a queue) -> RabbitMQ or Bull. Also acceptable: Control demand -> Limit event response ("asynchronous connector = Bull ... limit event response").
3. **Which attribute, category and tactic sit behind a Gatekeeper with JWT?** Security -> Resist attacks -> Authenticate (and Authorize) actors. Gatekeeper is the pattern; JWT is the tool.
4. **A team answers "Pub/Sub" for a modifiability tactic. What do you correct?** Pub/Sub is a pattern. The tactic is Use an intermediary (Modifiability -> Reduce coupling); the pattern also helps performance through consumer concurrency.
5. **Why is "cache" not the tactic?** Because the cache implements Maintain multiple copies of data (Performance -> Manage resources). You must also say what is cached: highly queried data identifiable by key.
6. **Can "use Node.js" be an architecture decision?** No; it is a design or tool decision. An architecture decision affects structures and attributes; you reach it by starting from the worrying attribute and a tactic of its tree, for example "separate the critical path from the deferrable one with a queue".
7. **Which two tactics does PM2 in cluster mode cover?** Maintain multiple copies of computations (Performance -> Manage resources) and active redundancy (Availability -> Recover -> Preparation and repair); it also reintroduces Node instances that have fallen.
8. **Give three tactics for a system with load peaks, heterogeneous integrations and external actors.** Security (Authenticate/Authorize with Gatekeeper; JWT or OAuth/OIDC), Performance (Introduce concurrency with queue and workers; RabbitMQ or Bull), Integrability (Tailor interface; adapters and zod), each with a "how it improves this system" sentence.
9. **Analogies: (a) exclusive bus lane; (b) police redirecting to parallel streets; (c) on-ramp traffic lights; (d) locked display cases with electrochromic glass.** (a) Performance -> Control demand -> Prioritize events; (b) Performance -> Manage resources -> Multiple copies of computations with balancer; (c) Performance -> Control demand -> Manage event rate; (d) Security -> Resist attacks -> Limit access and Limit exposure.
10. **Five mechanisms: ping/echo between components; in-memory quotes; retry after 503 then another provider; mandatory mocks; hashed passwords.** Availability -> Detect -> Ping/Echo and Monitor; Performance -> Manage resources -> Multiple copies of data; Availability -> Preparation and repair -> Retry and Reconfiguration; Testability -> Control and observe state -> Sandboxing; Security -> Resist -> Encrypt data [ASSUMPTION, no established reading].

## 11. Summary in 10 lines

**Use when**: you need a final reminder before applying tactics.

1. A tactic is a book path to favour an attribute inside a category, independent of technology.
2. Mandatory chain: attribute -> category (and sub-category) -> tactic -> (pattern) -> technology; never a loose tactic.
3. Style is the family, pattern the recipe that applies several tactics, tactic the specific step, technology the last level.
4. Gatekeeper, Pub/Sub, CQRS, Circuit Breaker, ESB and federated identity are patterns; JWT, OAuth, RabbitMQ, Bull, Redis and PM2 are tools or protocols.
5. Tactics are taken from the book and named as the book names them.
6. Five core trees: availability, performance, security, modifiability, integrability; deployability and testability are minor.
7. For each applied tactic state: attribute, how it improves THIS system (with a fact from the requirements), technology, trade-off.
8. Cache implements multiple copies of data; a queue implements introduce concurrency; a webhook is also introduce concurrency.
9. An architecture decision is born from a tactic and affects structures; Node, Strategy or Rabbit are design or tool choices.
10. Every ADR and every tactic carries a trade-off.
