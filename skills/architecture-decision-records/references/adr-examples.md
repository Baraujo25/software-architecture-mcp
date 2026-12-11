# ADR Examples: Complete Worked Decision Records

This reference collects a set of complete ADRs, written in the template from [adr-format.md](adr-format.md): the three Agrotrack ADRs and its reserve decisions, the three MediTurno ADRs, the three AeroCarga ADRs, the summarized Invoices/Users ADR, the federated-identity ADR, the CQRS ADR and the Biblioteca mini-ADRs.
Use them as models: read the context, notice how each decision is a chain attribute -> category -> tactic tied to a quoted fact, and how the (-) column is concrete. They are models, not the only valid designs: "there is no single solution", and what matters is coherence with the theory.

Conventions: "(elaboration)" marks details added beyond what is written in the problem statement. [ASSUMPTION] marks a declared assumption. No technology appears inside a decision; technologies are mapped in the tactics step. Full case texts and resolutions are in [agrotrack.md](skill-architecture-case-studies://references/agrotrack.md) and [mediturno.md](skill-architecture-case-studies://references/mediturno.md).

## 1. Agrotrack: context shared by its ADRs

**Use when**: you read any Agrotrack ADR and need the facts it rests on.

Agricultural traceability platform with integration to IoT temperature and humidity sensors in storage chambers, geolocation, certifiers, customer ERPs and authentication providers (some with documented APIs, others old, with irregular availability and inconsistent formats); event peaks during harvest; a small operations team; a platform that "must evolve frequently"; some events must be consistent and auditable, others tolerate delay or reprocessing. Dominant attributes chosen: performance and integrability (modifiability also drives one ADR). Style chosen: service-based (microservices discarded because of the small team and complexity; modular monolith kept as the alternative architecture).

| ADR | Attribute -> category -> tactic | Decision | (+) | (-) |
|---|---|---|---|---|
| 1 | Integrability -> Adapt -> Tailor interface | Adapted interface (intermediary) between the platform and each external system, without changing either implementation | Complexity stays outside, in an intermediary | New component, one interface per integration, extra point of failure |
| 2 | Performance -> Manage resources -> Introduce concurrency | Message queue (high level) with workers for what tolerates delay; configurable retry | Less load at the peak; retries | Temporal consistency, more complexity, monitor queue and workers |
| 3 | Modifiability -> Reduce coupling -> Restrict dependencies (or encapsulate, or abstract common services; in another category, defer binding) | A change in one service affects the rest as little as possible | Frequent evolution without chain impact | More complexity, possible point of failure, possible worse performance; abstracting concentrates everything in one module |

## 2. Agrotrack ADR-1: one adapter per external system

**Use when**: you need a model for an integrability ADR with heterogeneous external systems.

```
ADR-1 . Interpose one adapter for each external system
Status: Approved
Context: integration with IoT, storage chambers, GPS, certifiers, ERPs and authentication
  providers; some with documented APIs, others old, with irregular availability and
  inconsistent formats.
Decision: Integrability -> Adapt -> Tailor interface: one adapter component per integration
  translates each format to the internal model, "without changing the implementation of either
  of the two" systems.
Alternatives considered: between requiring a standard from the external systems, a central ESB
  and one adapter per system, the adapter per system is chosen (elaboration).
Purpose: reduce the syntactic and semantic distance; the cooperative cannot expect the client's
  ERP to adapt.
Consequences:
  (+) The integration complexity stays outside, in an intermediary, and touches no system.
  (-) "It increases complexity": there is one interface for each integration.
  (-) The adapter is a new component and an extra point of failure.
```

Why it works: the context quotes the heterogeneity; the chain is complete; the purpose uses the "syntactic and semantic distance" wording, which makes the goal explicit; the (-) is tied to this decision.

## 3. Agrotrack ADR-2: message queue with workers

**Use when**: you need a model for a performance ADR that separates critical from deferrable work.

```
ADR-2 . Delay-tolerant events are queued and processed by workers
Status: Approved
Context: during harvest, hundreds of producers load information in narrow windows and plants
  query many lots at once. The requirements distinguish events that must be recorded
  "consistently and auditably" (lot reception, certificate) from others, such as sensor
  readings, that "can tolerate some delay or reprocessing".
Decision: Performance -> Manage resources -> Introduce concurrency: a message queue (at a high
  level, not tied to a product) between the service that receives the events and the workers
  that process them. Critical events keep the consistent and auditable path (elaboration); the
  delay-tolerant ones are queued (fire and forget) and a worker processes them. The queue allows
  configuring retries. Messages that keep failing after the retries go to a dead letter queue
  (the "problematic messages queue" of the diagram) without being deleted (elaboration).
  Control demand is set aside as the main branch because demand "is not something you control"
  (the harvest decides the volume).
Alternatives considered: processing everything synchronously, adding instances at the peak
  (that would already be scalability), or queuing the deferrable work; the queue is chosen
  because the requirements say part of the events tolerate delay (elaboration).
Purpose: no server processes in the moment what does not need real time; the peak is absorbed
  by the queue, and retries fit the tolerance to reprocessing.
Consequences:
  (+) Less load on the critical path during the peak; the system "can take it" even with a huge
      number of events; configurable retries.
  (-) Temporal consistency: the event happened but is not yet recorded ("it gave me 200, but it
      isn't there yet").
  (-) More complexity.
  (-) The queue and the workers must be monitored (the queue is one more component and can be a
      point of failure). Observability is mentioned, not developed.
```

Notes:

- Another accepted reading: Performance -> Control demand -> Prioritize events / Limit event response ("you can prioritize the demand... queues"); a common alternative reading treats a queue this way for "data that cannot be lost".
- "Scaling up and down in peaks" is rather scalability; "but well argued it could be".
- The technology is never the decision: if named, it goes at the end, after the chain; here it is left for the tactics-to-technology step.

### 3.1 Rewritten with the Control demand variant

```
Decision: Performance -> Control demand -> Prioritize events / Limit event response: the server
  stores the minimum, queues and answers "received" (fire and forget); critical events (lot
  reception, certificate) are prioritized over sensor readings.
Consequences:
  (-) Temporal consistency ("it gave me 200, but it isn't there yet") remains.
  (-) Priority criteria must be defined; a bad classification degrades the service.
```

## 4. Agrotrack ADR-3: reduce coupling between services

**Use when**: you need a model for a modifiability ADR driven by "must evolve frequently".

```
ADR-3 . Reduce coupling between services so they evolve independently
Status: Approved
Context: the platform "must evolve frequently, incorporating new event types, validation rules,
  integrations and reports".
Decision: Modifiability -> Reduce coupling -> Restrict dependencies (the preferred choice, with
  the caveat "it has to be well argued"): each service exposes only its interface
  and who may consume what is limited (elaboration).
Alternatives considered: abstract common services, and defer binding with polymorphism;
  restrict dependencies is chosen.
Purpose: "that different areas can grow autonomously"; a change in one service affects the rest
  as little as possible.
Consequences:
  (+) The change stays bounded.
  (-) More components in the middle and a more complex solution.
  (-) There can be a point of failure and, depending on the case, it can "touch performance".
  Note: with "abstract common services" everything would sit inside one module and, if it
  changes, "I will affect all components".
```

The trade-off is where an ADR earns its value; very often this is what fails.

Architecture vs design check for the three Agrotrack ADRs: all three modify components and relationships (adapters, queue with workers, dependency boundaries) and affect attributes. None is "use Node", "use Strategy" or "use Rabbit".

## 5. Agrotrack reserve decisions

**Use when**: the requirements ask for a different combination and you need a fourth Agrotrack decision.

These are elaborations, prepared in case another combination is requested.

```
ADR-R1 . Authenticate and authorize all actors at a single gateway
Status: Approved
Context: the requirements name external actors (external auditors, international clients,
  producers) and "authentication providers".
Decision: Security -> Resist attacks -> Authenticate actors and Authorize actors, with a gateway
  as the entry door (the Gatekeeper pattern).
Purpose: a single entry point that centralizes authentication and exposure.
Consequences:
  (+) Authentication and exposure are centralized in one place.
  (-) Single point of failure and possible bottleneck; mitigated with copies of computation.
Technology (tactics step only): JWT, OpenID Connect.
```

```
ADR-R2 . Keep an audit trail of who recorded each event and from where
Status: Approved
Context: the requirements ask "who recorded it and from what origin".
Decision: Security -> Recover from attacks -> Maintain audit trail.
Consequences:
  (+) Every critical event can be traced to its author and origin.
  (-) More storage and a write on every operation.
Technology (tactics step only): a logging library (for example Winston) or an event log in
  the database.
```

Event Sourcing (event history as source of truth) is beyond what is required. The gateway also works well as a tactics-step example, which is why it is a reserve and not one of the three main ADRs.

## 6. MediTurno: three ADRs

**Use when**: you need a full set of three ADRs for a monolith with peaks, per-tenant rules and risky deployments.

Context of the case: a medical appointment platform (monolith) with domains Booking and Schedule, Clinical Care, Payments, Notifications and Administration; peaks (vaccination campaigns, opening of highly demanded schedules, holidays); medium team "without excessive learning curve"; growth "without oversizing the system unnecessarily from day one". Dominant attributes: performance and modifiability. Style: coarse-grained service-based (modular monolith as the alternative). No technology inside the ADRs; the "architecture vs design" check: all three affect structure (services, queue, instances) and attributes.

### 6.1 ADR-1: split into coarse-grained domain services

```
ADR-1 . Decompose the monolith into coarse-grained domain services related only through interfaces
Status: Approved
Context: "a change in the scheduling logic can affect the payments module or the sending of
  notifications"; "each clinic has particular rules"; changes are "slow and risky"; "any error
  forces reverting the whole application". Medium team, without excessive learning curve.
Decision: Modifiability -> Increase cohesion -> Split module: each domain (Booking and Schedule,
  Clinical Care, Payments, Notifications, Administration) becomes a service with its own
  responsibilities. Complemented with Modifiability -> Reduce coupling -> Restrict dependencies:
  a service uses another only through its published interface, never through its data or code.
  Each clinic's particular rules are concentrated in Administration. Resulting style:
  service-based.
Alternatives considered: between keeping the monolith, a modular monolith and coarse-grained
  services, coarse-grained services are chosen (the modular monolith remains the second option
  and becomes the alternative architecture) (elaboration).
Purpose: a change in scheduling logic does not propagate to payments or notifications, and only
  the affected service is deployed.
Consequences:
  (+) Less change propagation and less risk per change; deploy and rollback per service.
  (+) Each service has one owner and one reason to change.
  (-) More complexity than the monolith: network calls between services (somewhat more latency
      in what crosses services) and several processes to operate.
  (-) The shared database leaves schema-level coupling; deployment is only partially
      independent, and there is no fault isolation if the database falls.
```

### 6.2 ADR-2: separate the synchronous critical path from deferrable work

```
ADR-2 . Separate the synchronous critical path from deferrable work with a message queue and consumers
Status: Approved
Context: "Not all operations have the same criticality: confirming an appointment or starting a
  teleconsultation requires a fast and reliable response, while sending a notification or
  generating some reports can be done later"; there are "delays in messaging services" and
  peaks.
Decision: Performance -> Manage resources -> Introduce concurrency: confirming an appointment and
  starting a teleconsultation stay synchronous; notices and reports are published as messages to
  a queue, and independent consumers process them in parallel. Accepted variant: Performance ->
  Control demand -> Limit event response (fire and forget). Critical work goes direct and
  deferrable work is queued, which in book terms is also Prioritize events.
Alternatives considered: between answering everything synchronously, scaling more instances and
  queuing the deferrable work, queuing is chosen (elaboration).
Purpose: no server processes in the moment what does not need an immediate answer, and the
  patient does not wait for the messaging provider or the report generator.
Consequences:
  (+) Less load on the critical path at the peak; notices and reports absorb the peak on their
      own.
  (+) Side effect on availability (not the chosen attribute): if the messaging provider is
      down, messages wait in the queue and are retried.
  (-) Temporal consistency: the appointment is confirmed but the notice arrives late ("it gave
      me 200, but it isn't there yet").
  (-) More complexity and one more component to monitor (queue and consumers), which is also an
      extra point of failure.
  (-) What is critical and what is deferrable must be defined (the requirements name confirming
      an appointment and starting a teleconsultation as critical); a classification error
      degrades the service.
```

### 6.3 ADR-3: replicate only the Booking service

```
ADR-3 . Replicate only the Booking service, with several stateless instances behind a load balancer
Status: Approved
Context: peaks (vaccination, opening of highly demanded schedules, holidays) hit the availability
  query and the confirmation; management asks to grow "without oversizing the system
  unnecessarily from day one".
Decision: Performance -> Manage resources -> Maintain multiple copies of computations: the Booking
  service is deployed with N instances (minimum 2) without session state, behind a load
  balancer. The other services start with one instance and are replicated when measurement
  justifies it.
Alternatives considered: between replicating the whole application, autoscaling and replicating
  only Booking with a fixed number of instances, replicating only Booking is chosen
  (elaboration).
Purpose: absorb the peak by adding capacity only where the load is, without paying for extra
  instances of Payments or Administration.
Consequences:
  (+) Capacity grows by instances of the service receiving the peak; bounded cost.
  (+) Side effect on availability: it is active redundancy, and if one instance falls the
      balancer uses the others (availability is not the chosen attribute).
  (-) Booking must be stateless; the booking state lives in the database.
  (-) The shared database becomes the new bottleneck: replicating computation does not scale the
      database. Mitigated with the data cache of the tactics step.
  (-) New component (the balancer), which must be redundant so it is not a single point of
      failure; more infrastructure cost as it grows.
Note: "scaling up and down automatically in peaks" would be scalability; here the number of
  instances is fixed and measured by load test, which is not autoscaling.
```

If availability is chosen as the second attribute instead of modifiability, ADR-3 stops being a side effect and becomes an availability decision (Detect faults -> Ping/Echo through the balancer's health check, and Recover -> Preparation and repair -> active redundancy or reconfiguration), and the shared database must be made redundant (passive replica with state resynchronization).

## 7. AeroCarga: three ADRs (logistics platform, revised set)

**Use when**: you need a set of ADRs where the chosen style is a modular monolith and one decision is a read projection.

Context of the case: logistics platform; traffic multiplies by 10 on commercial dates, with serious delays when checking status and blocks when confirming dispatches; new tariff rules and agreements with external carriers must be added "without breaking the rest"; 8 developers "without a dedicated complex infrastructure team" and "without oversizing". Dominant attributes: performance and modifiability. Style: modular monolith (service-based as second option). These ADRs revise a third-party resolution that named technologies in the decisions and lacked the chain.

```
ADR-1 . Structure the core as a modular monolith with domain modules that communicate only through interfaces
Status: Approved
Context: new tariff rules and agreements; team of 8 without complex infrastructure.
Decision: Modifiability -> Increase cohesion -> Split module (Dispatches, Tariffs, Tracking,
  Billing, Notifications) and Modifiability -> Reduce coupling -> Restrict dependencies (each
  module is used only through its interface).
Alternatives considered: between keeping the monolith, a modular monolith and microservices, the
  modular monolith is chosen (elaboration).
Purpose: a tariff change does not propagate to billing or dispatches.
Consequences:
  (+) Bounded change, a single deploy, no network between modules.
  (-) Everything scales together (the whole process is replicated).
  (-) Without a physical boundary, decoupling depends on discipline.
  (-) A defect in one module can bring the process down.
```

```
ADR-2 . Take notifications, reports and provider calls off the critical path with a message queue and workers
Status: Approved
Context: "confirming a dispatch requires a fast and reliable response"; SMS, emails and reports
  can be deferred.
Decision: Performance -> Manage resources -> Introduce concurrency (queue + workers). Variant:
  Control demand -> Limit event response.
Alternatives considered: between calling the providers inline, scaling instances and queuing the
  deferrable work, queuing is chosen (elaboration).
Purpose: protect dispatch latency, and keep a slow provider from blocking the user.
Consequences:
  (+) Less load on the critical path; messages wait if the provider is down.
  (-) Temporal consistency of notices ("it gave me 200, but it isn't there yet").
  (-) More complexity; the queue must be monitored, and retries and poisoned messages must be
      handled with a dead letter queue.
```

```
ADR-3 . Serve tracking from a read copy fed by events
Status: Approved
Context: on peak dates tracking queries multiply by 10 and saturate the database where dispatches
  are confirmed.
Decision: Performance -> Manage resources -> Maintain multiple copies of data: a read projection
  ("light CQRS" pattern) that a worker updates with each dispatch event; writes stay on the
  transactional database.
Alternatives considered: between more database instances, a simple cache and a read projection
  fed by events, the projection is chosen (elaboration).
Purpose: avoid contention on the transactional database and give low latency to massive reads.
Consequences:
  (+) Reads do not compete with writes.
  (-) Eventual consistency: tracking can lag a few seconds behind.
  (-) The projection must be synchronized and monitored; more pieces.
```

## 8. Summarized ADR: Invoices reads user data only through the Users API

**Use when**: the requirements ask for a "summarized ADR (only decision and justification)" about shared database vs API between services.

Case: UsersService and InvoicesService are independent processes that share a monolithic database; Invoices needs user data (legal name, tax id, country); in the future a database per service is wanted.

### 8.1 Full reference version

```
ADR-1 . Invoices obtains user data exclusively through the UsersService REST API; direct access to the Users tables is forbidden
Status: Approved
Context: two independent services "share the same monolithic database"; Invoices needs the user's
  legal name, tax id and country; in the future one database per service is wanted.
Decision: Modifiability -> Reduce coupling -> Encapsulate (the API hides the schema) and Restrict
  dependencies (database permissions so it is enforced). UsersService is the only owner of the
  users schema and exposes a versioned contract; Invoices consumes that contract. Invoices keeps
  in each invoice a copy of the user's tax data at issue time.
Alternatives considered: (a) direct database access: faster, but couples through data and blocks
  the migration (discarded); (b) the UsersService REST API (chosen).
Purpose: a change in the Users model does not propagate to Invoices (lower cost and risk of
  change), and the split into one database per service is prepared.
Consequences:
  (+) Isolated changes, schema free to evolve, path to a database per service, explicit contract.
  (-) More latency than a JOIN.
  (-) Invoices depends on Users being available (mitigable with a cache by key or with the copy in
      the invoice).
  (-) Initial contract and versioning work.
  (-) Eventual consistency once databases are split.
```

Four elements are elaborations and do not appear in the problem statement: the versioned contract, the copy of tax data in the invoice, the database permissions and the cache by key.

### 8.2 Short version (what "decision and justification" asks for)

```
Decision: Invoices consumes user data only through the UsersService REST API
  (Modifiability -> Reduce coupling -> Encapsulate and Restrict dependencies).
Justification: with the shared database a schema change in Users breaks Invoices without notice;
  with the API the contract absorbs the change, developers are forced to respect the boundary,
  and the database per service is prepared.
(-): more latency, dependency on Users being available, and eventual consistency when the
  database is split.
Status: approved. Options: direct access (discarded) or API (chosen).
```

Typical error: choosing the API without showing its cost (latency, runtime dependency). An ADR without (-) is a happy little story.

## 9. Abbreviated ADR: federated identity for field workers

**Use when**: the requirements themselves raise how to authenticate many users with personal phones, poor connectivity and a small team.

```
ADR-1 . Authenticate with federated identity (OpenID Connect with Google/Microsoft) and keep authorization and session in our system
Status: Approved
Context: more than 2000 employees with personal phones and "intermittent connection" who "must
  authenticate several times a day"; a "small" development team; priorities: usability and
  access "at any time"; migration to the cloud.
Decision: Security -> Resist attacks -> Authenticate actors (implemented with the federated
  identity pattern) and Authorize actors (own roles). Availability -> Recover from faults ->
  Preparation and repair -> Graceful degradation (if the IdP does not answer, current sessions
  keep working). Authentication is delegated to the external IdP via OIDC; our backend validates
  the ID token (a signed JWT) locally, without asking the provider on each request (with JWT the
  receiver verifies and reads the claims itself; with an opaque OAuth token it would have to ask
  the provider). Authorization (delivery, claims and manuals roles) stays ours; only corporate
  domain accounts; session expiration adjusted to field work.
Alternatives considered: keep internal credentials (full control and no third party, but the small
  team must maintain them, poor usability, and it does not solve connectivity by itself).
Purpose: reduce the effort of the small team, let users use an account they already have, and
  avoid a dropped signal forcing excessive re-authentication.
Consequences:
  (+) Less own security code, better usability (SSO), no password custody, current sessions
      survive IdP outages.
  (-) A new login is impossible without connection to the IdP (availability).
  (-) Dependency and trust relationship with a third party.
  (-) The longer the session, the bigger the risk window if a phone is stolen.
  (-) User onboarding and offboarding must be managed with the IdP.
```

Honesty note: "intermittent connection" contradicts the obvious solution; neither federation nor internal credentials fix connectivity. What reduces re-logins is session design, which is why the ADR decides it explicitly. Some sources propose refresh tokens and secure local storage (offline-first) as mitigation; take that as a declared [ASSUMPTION]. The ADR is legitimate because the problem statement itself raises federation; the classic anti-example is adding federated authentication unrelated to the case. Also acceptable: keep internal credentials with long sessions, if justified by availability and with the cost for the team declared. Do not say "OAuth authenticates": OAuth 2.0 is authorization, OIDC is identity.

## 10. CQRS in the query side

**Use when**: you need an ADR that introduces CQRS only where heavy reads compete with frequent writes.

```
ADR-N . Separate the write model from the read model in the query-heavy part
Status: Approved
Context: heavy queries compete with inserts on the same database, and data arrives much more
  often than it is queried.
Decision: Performance -> Manage resources -> Maintain multiple copies of data (read projection) and
  Introduce concurrency; the pattern is CQRS. Separate the write model (commands) from the read
  model (queries) and synchronize them through a broker.
Alternatives considered: a simple read replica (not CQRS, only copies of data) versus CQRS.
Consequences:
  (+) Scale reads and writes separately; optimized schemas; different permissions (security);
      maintainability.
  (-) Complexity; many points of failure; applied only to parts.
  (-) Synchronization and data freshness (eventual consistency).
```

## 11. Biblioteca: three mini-ADRs

**Use when**: you need compact decisions for a library platform shared by several entities with their own identity providers, access peaks and deployment risk.

The case resolution lists decisions with trade-off in a compact form; here each is laid out in the template. The chains come from the same resolution's tactics table.

```
ADR-1 . Federate identity with each entity's IdP
Status: Approved
Decision: Security -> Resist attacks -> Authenticate actors (federated identity pattern); a
  claims adapter per entity (Integrability -> Adapt -> Tailor interface) translates the IdP
  attributes to the library's internal profile.
Alternatives considered: between replicating users by hand, a synchronization service and
  federation, federation is chosen.
Consequences:
  (+) Manual replication disappears; adding an entity becomes configuring a trust relationship.
  (-) The library depends on each entity's IdP: if an entity's IdP falls, its users cannot log
      in (third-party availability).
  (-) The trust relationship and the claims mapping per entity must be managed; the client talks
      to two actors (IdP and library).
```

```
ADR-2 . Replicate the application and add a data cache
Status: Approved
Decision: Performance -> Manage resources -> Maintain multiple copies of computations (N stateless
  instances behind a balancer) and Maintain multiple copies of data (cache of frequent,
  key-identifiable catalog queries).
Alternatives considered: between one bigger instance, replicating, and replicating with a cache,
  replicating with a cache is chosen.
Consequences:
  (+) Absorbs the peak with bounded cost.
  (-) The application must be stateless; the cache can return stale data (TTL).
  (-) The shared database becomes the bottleneck and is still a single point of failure.
```

```
ADR-3 . Blue-green deployment
Status: Approved
Decision: Deployability -> Manage deployment pipeline -> Rollout and rollback (blue-green): two
  application environments; the new version is deployed to the inactive one and the balancer's
  routing switches; rollback is pointing back.
Alternatives considered: between keeping the current deployment, rolling and blue-green,
  blue-green is chosen.
Consequences:
  (+) Almost zero downtime and immediate rollback.
  (-) Two environments active at the same time (more infrastructure cost).
  (-) Database schema changes must be backward compatible because both versions share the
      database; more pipeline complexity.
```

Note: one ADR should hold one decision. ADR-2 here joins two tactics because the source presents them as one compact decision; in a strict set, split them (copies of computation in the ADR, the cache in the tactics step), as the MediTurno set does.

## 12. Anti-examples to compare against

**Use when**: you want to see what the examples above avoid.

Two illustrative anti-examples (technology as decision; unrelated decision with a broken chain) and a table of common mistakes with their fixes are in [adr-format.md](adr-format.md), section "Good vs bad ADRs". The short version: no product in the decision, always the three-level chain, always tied to a quoted fact, always a concrete (-).
