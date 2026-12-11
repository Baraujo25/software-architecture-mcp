# Decision Catalog: Reusable Architecture Decisions

This catalog lists the reusable ("wildcard", comodín) architecture decisions of this guide, one section per decision: the requirement signals that call for it, the attribute -> category -> tactic chain, the (+) and (-), what to draw in the component diagram, and the technologies to map it to.
A well-built decision pays off three times: in the ADR, in the component view and in the tactics-to-technology mapping. Use the summary table to find a candidate, then read its section before writing the ADR with [adr-format.md](adr-format.md). Worked ADRs for most entries are in [adr-examples.md](adr-examples.md).

Conventions: "(elaboration)" marks a detail added beyond what the requirements state. Reading rule for every entry: Gatekeeper, Pub/Sub, CQRS and Circuit Breaker are patterns; JWT, OAuth, RabbitMQ, Bull, PM2 and Redis are technologies. Write the tactic as a chain attribute -> category -> tactic, and only afterwards the technology.

## Summary table

**Use when**: you have read the requirements and want to match their wording to a known decision.

| Decision | Typical requirement signal | Chain |
|---|---|---|
| Queue with workers | Load peaks; events that "tolerate some delay or reprocessing" next to others that must be consistent and auditable | Performance -> Manage resources -> Introduce concurrency |
| Tailor interface / adapter per external system | Integrates IoT, ERPs, providers with different formats or old APIs | Integrability -> Adapt -> Tailor interface |
| Load balancer + N instances | The peak saturates computation; "grow without oversizing" | Performance -> Manage resources -> Maintain multiple copies of computations |
| Cache | Very frequent query identifiable by key | Performance -> Manage resources -> Maintain multiple copies of data |
| Gatekeeper with JWT / OIDC | External actors; "authentication providers" | Security -> Resist attacks -> Authenticate actors (and Authorize actors) |
| Restrict dependencies / intermediary | The system "must evolve frequently" | Modifiability -> Reduce coupling -> Restrict dependencies |
| Retry + dead letter queue | A consumer fails and requeues; transient third-party failures | Availability -> Recover from faults -> Preparation and repair -> Retry (+ Ignore faulty behavior) |
| CQRS in one part | Heavy reads (reports) block massive writes | Pattern; tactic Maintain multiple copies of data (+ Introduce concurrency) |
| Ping/echo health checks | Unavailability of an own module at the peak | Availability -> Detect faults -> Ping/Echo (+ redundancy) |
| Split into domain services / modules | A change in one area propagates to unrelated areas | Modifiability -> Increase cohesion -> Split module |
| Encapsulate data behind the owner's API | Services share a database; future database per service | Modifiability -> Reduce coupling -> Encapsulate + Restrict dependencies |
| Federated identity | The requirements raise external IdPs, many users, small team | Security -> Resist attacks -> Authenticate actors (pattern: federated identity) |
| Audit trail | "Who recorded it and from what origin" | Security -> Recover from attacks -> Maintain audit trail |
| Blue-green deployment | Manual weekend deployments, need for near-zero downtime and fast rollback | Deployability -> Manage deployment pipeline -> Rollout / rollback |
| Choose an architectural style | Team size, scale, deployment and change requirements | Style decision (modular monolith, service-based, microservices, ...) |

## 1. Message queue with workers

**Use when**: there are load peaks and part of the work does not need a real-time answer.

- **Requirement signals**: load peaks; events that "tolerate some delay or reprocessing" alongside others that must be "consistent and auditable"; "confirming X requires a fast and reliable response, while sending a notification or generating some reports can be deferred".
- **Chain**: Performance -> Manage resources (Manejar / gestionar recursos) -> Introduce concurrency (Introducir concurrencia). Several consumers on one queue is introduce concurrency.
- **Accepted variant**: Performance -> Control resource demand (Controlar la demanda) -> Limit event response (Limitar la respuesta a eventos, fire and forget) / Prioritize events (Priorizar eventos). A common alternative reading answers the queue this way for "data that cannot be lost". The main branch here is Manage resources because demand "is not something you control" (the harvest decides the volume).
- **(+)**: the system "can take it" with a huge number of events; nothing processes in the moment what does not need real time; the queue allows configuring retries.
- **(-)**: temporal consistency ("it gave me 200, but it isn't there yet"); more complexity; the queue and the workers must be monitorable (the queue is one more component and can be a point of failure). With the prioritization variant, you also must define priority criteria, and a bad classification degrades the service.
- **What to draw**: producer, the queue with the protocol stereotype (AMQP) and the workers; critical events go along the direct path.
- **Technologies**: RabbitMQ or Bull (on Redis). The ADR decision says "message queue", without naming the tool.
- **Note**: "scale up and down in peaks" is rather scalability; a queue does not need the system to control demand.

## 2. Tailor interface / adapter per external system

**Use when**: the system must integrate external systems whose formats, protocols or reliability you do not control.

- **Requirement signals**: integration with IoT, ERPs, certifiers, providers with different formats or old APIs; "some with documented APIs, others old, with irregular availability and inconsistent formats"; "I need to adapt two systems"; "you cannot expect the other side to adapt".
- **Chain**: Integrability (Integrabilidad) -> Adapt (Adaptar) -> Tailor interface (adaptar a medida).
- **(+)**: the integration complexity stays outside, in an intermediary, without touching either of the two systems; it reduces the syntactic and semantic distance (say it explicitly).
- **(-)**: one interface per integration; the adapter is a new component and an extra point of failure; "it increases complexity".
- **What to draw**: one adapter component per external system, with a port toward the external system and the domain interface toward the inside (stereotype «adapter»).
- **Technologies**: adapters plus zod (format validation and mapping). The adapter also validates, sanitizes and translates (elaboration).
- **Alternatives line used**: require a standard from the external systems, a central ESB, or one adapter per system.

## 3. Load balancer with N instances

**Use when**: the peak saturates computation of one service and the requirements ask to grow without oversizing.

- **Requirement signals**: the peak saturates computation; "grow without oversizing the system unnecessarily from day one"; peaks that hit one specific operation (e.g. checking availability and confirming a booking).
- **Chain**: Performance -> Manage resources -> Maintain multiple copies of computations (Mantener múltiples copias de cómputo). PM2 cluster also adds active redundancy (availability) as a side effect, and relaunching a dead instance is escalating restart.
- **(+)**: capacity grows by instances of the service receiving the peak, with bounded cost; if one instance falls, the balancer uses the others.
- **(-)**: the service must be stateless (state goes to the database or Redis); the database becomes the bottleneck (replicating computation does not scale the database); the balancer is a new component that must itself be redundant; PM2 does not autoscale; more infrastructure cost as it grows.
- **What to draw**: the balancer and N identical instances (multiplicity 2..N) over the same database.
- **Technologies**: PM2 cluster, or PM2 fork plus NGINX (reverse proxy); the number of instances is measured with K6 (load test).
- **Scope rule**: replicate only the hot service; the others start with one instance and are replicated when measurement justifies it. A fixed instance count measured by load test is not autoscaling.

## 4. Cache

**Use when**: one query is very frequent and can be identified by a key.

- **Requirement signals**: a very frequent query identifiable by key ("availability by professional, site and date"); catalog or metadata consulted constantly.
- **Chain**: Performance -> Manage resources -> Maintain multiple copies of data (Mantener múltiples copias de datos). The cache implements the tactic.
- **(+)**: avoids going to the database for each query; offloads the database (and mitigates the database bottleneck created by replicating computation).
- **(-)**: stale data: you must invalidate and set a short TTL; critical data is validated against the database, never against the cache; memory is expensive; never cache credentials.
- **What to draw**: a «cache» component with a TCP port, connected to the service that uses it.
- **Technologies**: Redis. Not everything is cached: a report with different filters per user is not. Heavy digital content can be served from a cache close to the user (reverse proxy with cache or CDN); another accepted reading treats a proxy close to the user as copies of data.
- **Caution**: a cache alone is not CQRS.

## 5. Gatekeeper with JWT or OIDC

**Use when**: external actors access the system and the requirements name authentication providers.

- **Requirement signals**: external actors (auditors, clients, producers); "authentication providers"; actors of different organizations.
- **Chain**: Security (Seguridad) -> Resist attacks (Resistir ataques) -> Authenticate actors (Autenticar actores) (and Authorize actors, Autorizar actores). Gatekeeper is the pattern; JWT, OAuth and OIDC are tools.
- **(+)**: a single entry point centralizes authentication and exposure.
- **(-)**: single point of failure and possible bottleneck; mitigated with copies of computation.
- **What to draw**: a «gatekeeper» gateway (token validator and router) as the door; the client talks only to it; the identity provider as an external system.
- **Technologies**: JWT (authorize), OpenID Connect (Auth0, Keycloak, Google, Okta). A token without a valid signature gets 403, and a failed login 401.
- **Caution**: only write this ADR if the requirements push for identity; otherwise put it in the tactics step or show the IdP only as an external system.

## 6. Restrict dependencies / use an intermediary

**Use when**: the requirements say the system will evolve often and changes must not cascade.

- **Requirement signals**: "must evolve frequently, incorporating new event types, validation rules, integrations and reports"; "without breaking the rest of the system".
- **Chain**: Modifiability (Modificabilidad) -> Reduce coupling (Reducir acoplamiento) -> Restrict dependencies (Restringir dependencias). Alternatives: Use an intermediary (Usar un intermediario), Abstract common services (Abstraer servicios comunes), or, in another category, Defer binding (Diferir enlace) with polymorphism. Restrict dependencies is the preferred choice, with the warning "it has to be well argued".
- **(+)**: a change in one service affects the rest minimally; areas can grow autonomously.
- **(-)**: more components in the middle and a more complex solution; a possible point of failure; it can touch performance (indirection). With abstract common services everything sits inside one module and, if it changes, "I will affect all components".
- **What to draw**: services that expose only their domain interface and call each other through it; no direct access to another service's data.
- **Technologies**: layers or modules with interfaces; the Layers pattern applies this tactic.

## 7. Retry with a dead letter queue

**Use when**: consumers fail transiently (usually because of third parties) and failed work must not be lost.

- **Requirement signals**: a consumer fails and requeues the message; transient failures of third parties; "tolerate reprocessing".
- **Chain**: Availability (Disponibilidad) -> Recover from faults (Recuperarse de defectos) -> Preparation and repair (Preparación y reparación) -> Retry. Setting the poisoned message aside in the dead letter queue is Ignore faulty behavior.
- **(+)**: transient failures recover by themselves; the failed message is not deleted and can be reprocessed.
- **(-)**: a poisoned message retried forever consumes CPU (limit the retries); requires idempotency.
- **What to draw**: the queue with its dead letter queue (the "problematic messages queue") next to the workers.
- **Technologies**: Bull or RabbitMQ (ACK and redelivery); exponential backoff and jitter.
- **Combination**: usually part of the queue-with-workers ADR ("messages that keep failing after retries go to a dead letter queue, without being deleted" (elaboration)).

## 8. CQRS in one part of the system

**Use when**: heavy reads compete with massive writes on the same data, in a specific part of the system.

- **Requirement signals**: heavy reads (reports) block massive writes; heavy queries compete with inserts on the same database; data arrives much more often than it is queried; tracking queries multiply in peaks and saturate the transactional database.
- **Chain**: CQRS is a pattern; it favors performance and maintainability (scale and optimize reads and writes separately). Tactic: Performance -> Manage resources -> Maintain multiple copies of data (read projection) and Introduce concurrency.
- **(+)**: reads with indexes and materialized views; write-side changes do not touch the read side; scale reads and writes separately; optimized schemas; different permissions (security); maintainability.
- **(-)**: eventual consistency and more complexity; many points of failure; synchronization and data freshness. A database replica is not CQRS (it is only copies of data), and CQRS is not applied to the whole system.
- **What to draw**: command model, event, materialized view and query model, only in the affected part.
- **Technologies**: message broker plus a projection (for example in MongoDB).
- **"Light CQRS" variant**: a read projection that a worker updates with each domain event, while writes stay on the transactional database. It is valid only if the projection is fed by events; a replica or a cache alone is not CQRS.

## 9. Ping/echo health checks

**Use when**: your own module or instance can go down during the peak and the system must keep answering.

- **Requirement signals**: unavailability of an own module at the peak, with "fast and reliable response"; "partial unavailability of some module". Justify it only with your own failures: third-party outages alone do not justify availability.
- **Chain**: Availability -> Detect faults (Detectar defectos) -> Ping/Echo; with active redundancy (Recover from faults -> Preparation and repair -> Redundant spare) or Reconfiguration.
- **(+)**: the balancer takes the fallen instance out of rotation and uses another.
- **(-)**: a 200 can mean "process alive and business unusable"; a shared database is still a single point of failure (it must be made redundant, e.g. a passive replica with state resynchronization).
- **What to draw**: the balancer's health check toward each instance; redundant database.
- **Technologies**: a health endpoint (/ready), NGINX, PM2, Docker restart policy.
- **Example scenario** [ASSUMPTION]: source, internal fault; stimulus, an instance stops responding at the peak; artifact, the booking service; environment, normal operation at peak; response, the balancer takes it out of rotation and uses another, without losing bookings; measure, recovery in under 10 s and 0 lost bookings.

## 10. Split into domain services or modules

**Use when**: a change in one business area propagates to unrelated areas, and deployments or reverts affect the whole application.

- **Requirement signals**: "a change in the scheduling logic can affect the payments module or notifications"; "each clinic has particular rules"; changes are "slow and risky"; "any error forces reverting the whole application"; new rules and agreements must be added "without breaking the rest".
- **Chain**: Modifiability -> Increase cohesion (Aumentar cohesión) -> Split module (Dividir módulo), complemented with Modifiability -> Reduce coupling -> Restrict dependencies (a module or service is used only through its published interface, never through its data or code).
- **(+)**: less change propagation and less risk per change; each service has one owner and one reason to change; with services, deployment and rollback per service.
- **(-)** for coarse-grained services: more complexity than the monolith (network calls between services, a bit more latency in what crosses services, several processes to operate); a shared database leaves schema-level coupling, deployment is only partially independent, and there is no fault isolation if the database falls.
- **(-)** for a modular monolith: everything scales together (the whole process is replicated); without a physical boundary, decoupling depends on discipline; a defect in one module can bring down the process.
- **What to draw**: one component per domain, related only through interfaces with domain names; no interface from one domain to another's data.
- **Technologies**: none required in the decision; the style decision (service-based or modular monolith) follows from it.

## 11. Encapsulate data behind the owner's API

**Use when**: independent services share one database and you want to stop schema changes from breaking consumers (and prepare a database per service).

- **Requirement signals**: two independent services "share the same monolithic database"; one needs the other's data; "in the future we want one database per service".
- **Chain**: Modifiability -> Reduce coupling -> Encapsulate (Encapsular; the API hides the schema) and Restrict dependencies (database permissions so that it is enforced).
- **(+)**: isolated changes; the schema is free to evolve; explicit contract; path to a database per service.
- **(-)**: more latency than a JOIN; the consumer depends on the owner being available (mitigable with a cache by key or a snapshot copy); initial contract and versioning work; eventual consistency once databases are split.
- **What to draw**: the owning service exposing its interface; the consumer connected only to that interface, with no connector to the owner's tables.
- **Technologies**: REST API with a documented contract (OpenAPI, Integrability -> Discover); a database user without permissions on foreign tables to enforce the boundary.
- **Trade-off summary**: the API wins on modifiability; direct database access wins on short-term performance.

## 12. Federated identity

**Use when**: the requirements themselves raise external identity providers (other organizations' IdPs, corporate accounts) and a small team should not build authentication.

- **Requirement signals**: users from several entities with their own IdP; thousands of users who "must authenticate several times a day"; small development team; usability priority; manual user replication.
- **Chain**: Security -> Resist attacks -> Authenticate actors (implemented with the federated identity pattern) and Authorize actors (own roles). Optional availability support: Availability -> Recover from faults -> Preparation and repair -> Graceful degradation (current sessions keep working if the IdP does not answer). Integrability variants: Limit dependencies -> Adhere to standards (OIDC), and Adapt -> Tailor interface (a claims adapter per entity).
- **(+)**: less own security code; better usability (single sign-on); no password custody; manual replication disappears and adding an entity becomes configuring a trust relationship.
- **(-)**: no new login without reaching the IdP (availability depends on a third party); a trust relationship to govern; claims mapping per entity; the longer the session, the bigger the risk window if a phone is stolen; user lifecycle management with the IdP.
- **What to draw**: the IdP as an external system with an identity interface; an access component that validates the token and maps claims.
- **Technologies**: OpenID Connect with JWT (the backend validates the signed ID token locally; the signature also covers message integrity). OAuth 2.0 is authorization, OIDC is identity: do not say "OAuth authenticates".
- **Caution**: federation does not fix poor connectivity; session design does.

## 13. Audit trail

**Use when**: the requirements need to know who did what and from where.

- **Requirement signals**: "who recorded it and from what origin"; events that must be "consistent and auditable".
- **Chain**: Security -> Recover from attacks (Recuperarse de ataques) -> Maintain audit trail (Mantener traza de auditoría).
- **(+)**: answers who registered each event and from which origin.
- **(-)**: more storage and a write on every operation.
- **Technologies**: a logging library (for example Winston) or an event log in the database.
- **Caution**: Event Sourcing (the event history as source of truth) is beyond the scope of this guide.

## 14. Blue-green deployment

**Use when**: deployments must have near-zero downtime and an immediate rollback.

- **Requirement signals**: risky manual deployments; need for immediate rollback; downtime during releases.
- **Chain**: Deployability (Deployabilidad) -> Manage deployment pipeline (Gestionar el pipeline de despliegue) -> Rollout and rollback (Rollout gradual y rollback; replacement pattern: blue-green; alternative: rolling). Second reading: Availability -> Software upgrade (same mechanism).
- **(+)**: almost zero downtime and immediate rollback.
- **(-)**: two environments running at the same time (more infrastructure cost); database schema changes must be backward compatible because both versions share the database; more pipeline complexity.
- **What to draw**: two application environments behind the balancer; the new version is deployed to the inactive one and routing switches; rollback is pointing back.
- **Technologies**: NGINX as the pointer; PM2 reload without downtime in each environment.
- **Alternatives line used**: keep the current deployment, rolling, or blue-green.

## 15. Choosing an architectural style

**Use when**: the decision is the style itself (why modular monolith, why service-based), which is a legitimate ADR.

- **Requirement signals**: team size and skills ("medium team, without excessive learning curve", "8 developers without a dedicated infrastructure team"), "without oversizing", partial scaling needs, change frequency.
- **Chain**: the style follows from the tactics (typically Modifiability -> Increase cohesion -> Split module plus Restrict dependencies); name the style as the result.
- **Costs to put in the (-)**:

| Style | Named costs |
|---|---|
| Modular monolith | A single deployment affects everyone; fragile isolation; single point of failure |
| Service-based | Accidental couplings; migrations if the database is shared; less autonomy; no fault isolation nor fully independent deploy with a shared database |
| Microservices | Observability, operational complexity, distributed data, costly communication; requires an automation culture; exceeds a small team |
| SOA with ESB | Single point of failure; latency; heavy standards |
| Pipes and Filters | Complexity; asynchrony (not for interactive use); error handling; latency between queues |

- **Coherence**: the style you discard here must not reappear as the alternative architecture. Details in [styles.md](skill-architecture-styles-patterns://references/styles.md).
