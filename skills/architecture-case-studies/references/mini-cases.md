# Mini-Cases: Focused Design Exercises

Eight short design exercises plus a trade-off reading of a transport platform. Each trains one step of the method in isolation: comparing two integration options, queue consumers and poison messages, federated identity trade-offs, technology -> tactic mapping, a pattern's tactics, scenario writing, Pipes and Filters, and evolving an architecture with views. The ADRs here may be abbreviated (decision and justification only, as their statements asked); the (+)/(-) added is a safe superset.

## 1. Users and invoices: shared database versus API

**Use when**: two services share a database and you must decide how one reads the other's data, considering maintainability, team adoption and a future split into one database per service.

**Problem.** Two services run as independent processes. UsersService handles everything about users (legal name, tax ID, address, etc.). InvoicesService generates and stores invoices and needs user data (legal name, tax ID, country). Both share the same monolithic database. Options: (a) Invoices reads User data directly from the database; (b) UsersService exposes a REST API to query users. Discuss both options for: (1) maintainability, emphasizing coupling and change impact; (2) difficulties for developers to adhere to a communication style; (3) a future where the database is split into one per service. Then write an abbreviated ADR, and recommend how to organize teams (by domain or by technology).

Assumptions [ASSUMPTION]: (i) the user data Invoices uses is small and requested by key (user ID); (ii) there are at least two teams; (iii) strict real time is not required.

Style context: today this is a service-based architecture with a shared database; a known drawback is precisely that, if the database is shared, "all services must keep migrations up to date" and accidental couplings appear. Option (b) is the step toward microservices, where each service owns its database.

| Axis | (a) Direct access to Users' tables | (b) UsersService REST API |
|---|---|---|
| 1. Maintainability: coupling and change impact | Modifiability = cost and risk of change. Invoices depends on Users' schema: data coupling (coupling can be syntactic, behavioral or data coupling). If Users changes the address into several fields or the tax-ID format, Invoices breaks with no contract to warn; the error appears at runtime and both deployments must be coordinated. High change impact; the violated tactic is Reduce coupling -> encapsulate / restrict dependencies. For: performance (no network hop, allows JOIN) | Users encapsulates its schema behind an interface (Modifiability -> Reduce coupling -> Encapsulate); Invoices depends on the contract, not the tables. Internal changes are absorbed by the endpoint; contract changes are versioned (v1/v2) and Invoices migrates at its pace. Bounded, visible impact. Against: network latency and runtime dependency (if Users is down, Invoices gets no data: availability); more initial work |
| 2. Developer adherence | Path of least resistance ("I already have the connection", faster, JOIN). Nothing technically prevents it, so exceptions accumulate and coupling grows silently. "Do not touch foreign tables" is hard to sustain by goodwill | Costs more: write and maintain the endpoint, version it, handle timeouts and network errors, accept latency. Typical resistance: "why, if I have the table". Enforce it: restrict dependencies (Invoices' database user has no permissions on Users' tables), documented contract (OpenAPI; Integrability -> discover), reusable client, ADR communicated |
| 3. Future: one database per service | Blocks the migration: hidden dependencies (JOINs, foreign keys, views) force rewriting every access before splitting. The longer it waits, the costlier | It is already the seam: Users is the only owner; moving its tables is transparent to Invoices. Remaining challenges of distributed data: no JOIN or cross-database transaction, eventual consistency. Mitigation [ASSUMPTION]: Invoices stores a snapshot of legal name and tax ID on each invoice, and may cache repeated data by key (Performance -> Manage resources -> multiple copies of data) |

Conclusion: (b) wins in modifiability and in readiness for database-per-service; (a) wins short-term performance. The trade-off is modifiability versus performance (and availability through runtime dependency): "short blankets".

```text
ADR-1: Invoices obtains user data exclusively through UsersService's REST API; direct access to
       Users' tables is forbidden
Status:    Approved
Context:   Two independent services "share the same monolithic database"; Invoices needs legal
           name, tax ID and country; a database per service is wanted in the future.
Chain:     Modifiability -> Reduce coupling -> Encapsulate (the API hides the schema) and
           Restrict dependencies (database permissions to enforce it).
Decision:  UsersService is the only owner of the user schema and exposes a versioned contract;
           Invoices consumes it and keeps on each invoice a copy of the user's tax data at issue.
Purpose:   A change in Users' model does not propagate to Invoices; the database split is ready.
(+)        Isolated changes, schema free to evolve, path to database-per-service, explicit
           contract.
(-)        More latency than a JOIN; Invoices depends on Users being available (mitigated with a
           cache by key or the copy on the invoice); contract and versioning work; eventual
           consistency after the split.
Discarded: (a) direct access: faster, but couples by data and blocks the migration.
```

Team organization: teams by domain (Users, Invoices), each with front end, back end and knowledge of its service's data. The contract between two owners matches team boundaries (team autonomy is the advantage commonly linked to independent services with their own database). By technology, a change in Users crosses three teams and the database team ends up owning the shared database, the very coupling you want to undo. General principle: system structure tends to mirror the organization's communication structure (Conway's law) [BEYOND THIS GUIDE]. Cost: duplicated practices and scattered knowledge; mitigate with a community of practice and common standards. In a very small organization, one team with domain-owned modules [ASSUMPTION].

Review: evaluates modifiability as cost and risk of change, data coupling, and the database-split reasoning. Typical errors: choosing (b) without its cost; mixing both options when asked "for each item, each option"; answering "use microservices". Calling modifiability "maintainability" is also accepted.

## 2. Order queue: competing consumers, retry and poison messages

**Use when**: you have several consumer instances on one queue and must name the attribute and tactic, then design retries without losing poison messages.

**Problem.** A logistics company processes orders through a message queue, PedidoProcesamientoQueue. The web sales system enqueues each order; two consumers (instance 1 and instance 2) process messages from the queue identically. (1) Which attribute benefits from several consumer instances, and what is the tactic called? (2) When a consumer fails, it re-enqueues the message to retry: (a) which other attribute does retry relate to? (b) what problem can this retry bring, and how do you handle poison messages without deleting them permanently and while keeping them recoverable?

**Attribute and tactic.**

- Performance (throughput: more orders per unit of time, less waiting in queue). Fact: "several consumer services that process orders from the queue".
- Scenario [ASSUMPTION]: source, web sales system; stimulus, burst of orders at campaign close; artifact, queue and consumers; environment, normal operation with high load; response, orders processed in parallel; measure, 95 % processed in under 30 s and no sustained queue growth.
- Chain: Performance -> Manage resources -> Introduce concurrency on the consumer side: the competing consumers pattern (more than one consumer on the same queue). Also valid: maintain multiple copies of computations (they are replicated consumer instances); ideally name both and justify.
- How: two instances read different messages at once; each message goes to one instance only (point-to-point, not pub/sub). Consumption throughput can approach double until the bottleneck moves (for example, to the database).
- Do not confuse: for several backend instances behind a router/load balancer, the exact tactic is compute copies ("introduce concurrency" was only "almost" there); multiple copies of data does not apply (that is cache/replica); "increase resources" is scaling one machine.
- Availability side effect: if one instance fails, the other keeps consuming (active redundancy / reconfiguration).
- (-): order is lost across instances; a delivery may repeat, so processing must be idempotent [BEYOND THIS GUIDE: the definition]; the bottleneck moves to the database; instance cost ("do not oversize"); stateless consumers required.
- Technology: RabbitMQ or Bull with several workers on the same queue; PM2 cluster mode or containers for Node consumers.

**Retry.** Availability -> Recover from faults -> Preparation and repair -> Retry, for transient faults (timeout to an external service, busy database). With a queue, the ACK prevents losing work if the consumer dies mid-order: without ACK the broker redelivers. Retry is availability, not performance.

**Poison messages.**

- Problem: a malformed or always-failing message returns to the queue and is retried forever: infinite loop, wasted consumer CPU, healthy messages delayed (lower throughput, against the attribute you gained), filled logs, a queue that moves without progress. Blind retries can also run side effects twice (hence idempotency).
- Solution, in chain:
  1. Limit retries: an attempt counter per message, with exponential backoff and jitter.
  2. Past the maximum, move the message to a dead-letter queue (DLQ): not deleted, stored with its cause. Tactic: Availability -> preparation and repair -> Ignore faulty behavior ("invalid message to a problem queue").
  3. Detect and alert: monitor DLQ depth and the age of the oldest message (Detect -> monitor).
  4. Recover: after fixing the consumer or the data, reprocess from the DLQ.
- Technology: RabbitMQ dead-letter exchange and retry limit; in Bull, attempts + backoff and the failed jobs list [BEYOND THIS GUIDE: configuration detail].
- (-): more complexity (one more queue, retry policies) and operational work reviewing the DLQ; late or out-of-order messages; without monitoring, the DLQ is a graveyard.

Review: evaluates naming the exact tactic and separating performance (compute copies, concurrency) from availability (retry, ignore faulty behavior). Errors: answering "RabbitMQ" as the tactic; retry as performance; proposing to delete the message (forbidden by the statement). A common alternative reading answers a Bull queue as limit event response, and PM2/cluster as compute copies + active redundancy.

## 3. Federated identity for field workers

**Use when**: someone proposes outsourcing authentication to external identity providers and you must list the attributes in play, the trade-offs, and record the decision.

**Problem.** TecnoLogística SA has a web application used by more than 2,000 employees in several countries, who use mobiles to report deliveries, register claims and read technical manuals. Most use personal phones, with intermittent connection; in many areas the connection drops frequently, so they must authenticate several times a day in low-connectivity contexts. IT is considering replacing internal credentials with external providers (Google, Microsoft) using the federated identity pattern. The company is migrating to the cloud, the development team is small, and outsourcing authentication would reduce effort. Usability in the field is a top priority, as is accessing the system at any time despite lack of connection. Evaluate whether the pattern contributes to the overall goals: (a) list the attributes present; (b) the trade-offs and the pattern's impact on each; (c) an abbreviated ADR.

**Attributes present** (fact -> why):

| Attribute | Phrase | Why |
|---|---|---|
| Usability | "field user experience (Usability) is one of the main priorities"; "must authenticate several times a day" | Stated; re-authenticating with bad signal is the user's pain |
| Availability (of access) | "access the system at any time without problems due to lack of connection" | Ability to deliver service over the observation time. Assumption: read as access despite poor connectivity |
| Security | Authentication of 2,000 employees on personal phones; replacing internal credentials with external providers | A decision about who authenticates and whom we trust: Resist attacks -> authenticate actors |
| Cost and effort constraint (read as modifiability only in the trade-off [ASSUMPTION]) | "small team"; "outsourcing authentication would reduce effort" | Less own code to change and maintain |
| Integrability (secondary) | External providers "(e.g. Google or Microsoft)" | Integrate heterogeneous externals -> adhere to standards (OIDC) |

Not attributes: "migrating to the cloud" is context/constraint; performance and scalability are not in the statement (2,000 users is not a change of scale).

**Trade-offs.** The pattern externalizes authentication: a third party says "yes, it is you" and our application trusts it; the client talks to both. Who authenticates differs from who authorizes.

| Attribute | (+) | (-) |
|---|---|---|
| Usability | Single sign-on with the account already on the phone; no new passwords | Each new login needs to reach the provider (redirect); worse with intermittent connection |
| Availability | We do not operate (or fail with) our own authentication component; a large IdP is highly available | Dependency on a third party: if the IdP or the connection fails, no new login. An external point of failure |
| Security | Delegate to specialists; no password custody; smaller own attack surface | Trust relationship with a third party; personal accounts: joiners and leavers must be controlled on our side with own authorization; longer tokens (for usability) widen the window if a phone is stolen |
| Modifiability | Less authentication code for a small team; adding another IdP is configuration (defer binding) | Provider changes or deprecations affect us; some lock-in |
| Integrability | Standards (OpenID Connect) = adhere to standards | Each provider brings different claims: adapt (tailor interface) |

Central trade-offs: usability and modifiability (+) versus availability (-): comfort and effort are paid with third-party dependency on already-poor connectivity, and federation does not improve connectivity. Security versus usability in session/token duration. Outsourcing reduces effort but creates trust to govern.

```text
ADR-1: Authenticate with federated identity (OpenID Connect with Google/Microsoft) and keep
       authorization and session in our system
Status:    Approved
Context:   2,000+ employees with personal phones and "intermittent connection" who "must
           authenticate several times a day"; "small" team; priorities: usability and access "at
           any time"; cloud migration.
Chain:     Security -> Resist attacks -> Authenticate actors (implemented with federated
           identity) and Authorize actors (own roles). Availability -> Recover -> Preparation and
           repair -> Graceful degradation (if the IdP does not respond, valid sessions keep
           working).
Decision:  Authentication delegated to the external IdP via OIDC; our backend validates the ID
           token (signed JWT) locally, without asking the provider on every request (with a
           JWT the receiver verifies and reads the claims itself; with an opaque OAuth token it
           would have to ask the provider); authorization (delivery, claims, manuals roles)
           stays ours; only corporate-domain accounts; session expiry tuned to field work.
Purpose:   Lower the small team's effort, let users use an account they already have, and keep a
           dropped signal from forcing extra re-authentication.
(+)        Less own security code, better usability (SSO), no password custody, valid sessions
           survive IdP outages.
(-)        New login impossible without reaching the IdP (availability); dependency and trust
           with a third party; longer sessions mean more risk if a phone is stolen; joiner and
           leaver management with the IdP.
Discarded: Keep internal credentials (full control and no third party, but the small team
           sustains them, poor usability, and it does not solve connectivity by itself).
```

Honesty note: "intermittent connection" contradicts the obvious solution; neither federation nor internal credentials fix connectivity. What reduces re-logins is session design, which is why the ADR decides it explicitly. The ADR is legitimate because the statement itself raises federation (the anti-example is adding federated authentication unrelated to the case).

Review: evaluates reading the statement (intermittent connection, small team, usability priority), declaring the availability trade-off of depending on a third party, and separating authenticate from authorize. Errors: "OAuth authenticates" (OAuth 2.0 is authorization, OIDC is identity); ADR without (-); approving federation as "more secure" without the dependency. Also acceptable: keep internal credentials with long sessions, if justified by availability and with the team cost declared.

Self-check: **write the alternative ADR (keep internal credentials).** "Keep internal credentials with session duration tuned to field work." Chain: Security -> Resist attacks -> Authenticate actors (own). Purpose: full control and new logins without a third party. (+) no IdP dependency, no external trust relationship. (-) the small team sustains authentication, worse usability, long sessions widen the stolen-phone window, and it does not solve connectivity alone. Valid if argued.

## 4. Technology to tactic: Docker, a security pattern, PM2

**Use when**: you must map a technology to the attribute and tactic it implements, instead of naming the technology alone.

**Problem.** (1) Which attribute benefits most from Docker? Justify and show how it helps implement a tactic. (2) Name and describe an architecture pattern that improves security, and a common technology that uses it. (3) Describe a scenario where PM2 applies; argue two attributes it benefits and one tactic for each.

**Docker.**

- Attribute: deployability (deploy predictably in time and with reasonable effort, and undo it). Established reading: "containers for new requirements -> deployability".
- Why: the image packages the application with its dependencies and versions; the same artifact runs in development, staging and production and only configuration changes (environment variables). Shorter deployment cycles, fewer "works on my machine".
- Tactic: Deployability -> Manage the deployed system -> Package dependencies with consistent versions. Example: a Dockerfile fixes Node, libraries and build; the image is tagged per version. With versioned images, rollback (go back to the previous tag) and blue-green (start the new version in parallel and switch routing) are also implemented; how they are implemented does not matter, knowing they exist is enough.
- (-): more pieces to operate (images, registry, orchestration); learning curve; misuse (huge images, secrets in the image). Keep the Docker answer conceptual.
- Defensible variant (availability): Docker's restart policy brings a failed process back -> Recover -> reintroduction -> escalating restart; health checks are ping/echo or heartbeat. Justify with that example if you choose it.

**Security pattern: Gatekeeper.**

- Context: internal services that must not be exposed. Solution: the client talks only to the gatekeeper, which calls the authentication service and forwards requests to the internal services. A pattern, not a tactic.
- Chain: Security -> Resist attacks -> Authenticate actors (and authorize actors; also limit exposure, since internal services are not visible) -> Gatekeeper pattern -> JWT technology.
- JWT: an open standard to transmit information compactly with an electronic signature (a "seal"): if the content is altered, it is invalid. Three parts: header, payload (claims: user, roles, expiry) and signature. Not encryption: the content is base64 and anyone can read it. Flow: client sends credentials, the security server returns a signed token (401 if invalid), the client presents it on each request, the protected server verifies signature and expiry with a middleware (403 if it fails) and trusts the claims. A valid signature also covers verify message integrity (Detect).
- JWT is not a tactic: it is the tool that implements authenticate/authorize. OAuth 2.0 is authorization; OpenID Connect is identity and uses standardized JWT.
- (-) of Gatekeeper: single point of failure and possible bottleneck (mitigate with compute copies); one more component. Argue its pros and cons from availability and performance.
- Valid variant: the other common security pattern is federated identity.

**PM2.**

- Scenario [ASSUMPTION]: source, employees reporting deliveries from mobiles; stimulus, request peaks at shift end; artifact, Node.js REST API (single thread) on a multi-core server; environment, high load at peak; response, the API serves in parallel and self-recovers if a process dies; measure, P95 < 500 ms at 1,000 requests/s and no service outage from one process failing.
- What PM2 is: a production process manager for Node; cluster mode: "this application is N instances", all sharing the same port (ecosystem.config.js: name, script, mode, instances, memory restart).
- Attribute 1, performance: Performance -> Manage resources -> Maintain multiple copies of computations. Node uses one thread per process; PM2 launches one instance per core and spreads load. Stateless service required (no sticky session).
- Attribute 2, availability: Availability -> Recover from faults -> preparation and repair -> Active redundancy: while one instance fails, the others keep serving. PM2 also relaunches the failed instance and restarts on memory limit: Recover -> reintroduction -> escalating restart. Established reading: "multiple copies of computation and active redundancy".
- Optional third (deployability): pm2 reload updates without downtime.
- Limits to state: no autoscaling (fixed instances); mostly several processes on one machine, so it does not cover that machine's failure (for that, several machines behind NGINX/load balancer); writes logs to disk (configure rotation).

Review: technology -> attribute -> tactic as a chain, not a loose technology. Errors: "PM2 improves performance" without the tactic; Gatekeeper or JWT as tactics; Docker improves "performance"; PM2 as autoscaling.

## 5. MVC: structure, attribute and tactics

**Use when**: you must classify a pattern's elements into a structure category and derive the tactics it implements.

**Problem.** MVC divides the functionality of a system (or part of it) into Model (state/data and business logic or an interface to it), View (a user interface that represents the model and/or takes input) and Controller (manages interaction between model and view, translating user interactions into changes in model or views). (a) Which structure category do these elements belong to? (b) Which main attribute does the pattern favor? (c) Describe at least two tactics of that attribute the pattern implements.

Note: the statement gives MVC's definition. The book's pattern catalog describes patterns by problem, solution and favored/inhibited attributes. There is no single reference solution for this exercise.

- Structure category: modules [ASSUMPTION] (alternative reading exists). Model, View and Controller are implementation units with a cohesive set of responsibilities ("how the code is organized"); the pattern assigns one responsibility to each, and the relation is uses. Alternative reading: C&C, if you take runtime instances of model, view and controller notifying each other. Pick one and justify with the structure definition.
- Main attribute: modifiability (cost and risk of change). Fact: three elements with separate responsibilities and a mediating controller. Theory: modifiability depends on cohesion and coupling. Conclusion: a UI change stays in the view, a logic change in the model, without propagating. Established wording: modifiability "is favored because it supports changes to the user interface without affecting the rest of the system", and may be inhibited by "the high cost of orchestrating the collaborations"; testability is also favored because "the M-V-C elements are strongly decoupled".

| # | Attribute -> category -> tactic | How MVC implements it | Anchor in the statement |
|---|---|---|---|
| 1 | Modifiability -> Increase cohesion -> Split module | The functionality is split into three modules, each with one responsibility | "divide the system's functionality... into 3 elements" |
| 2 | Modifiability -> Reduce coupling -> Use an intermediary | The controller sits between view and model; neither knows the other's details | "a controller (that mediates between model and view)" |
| 3 | Modifiability -> Reduce coupling -> Encapsulate | The model hides how it stores state and exposes an interface to its logic | "contains (or provides an interface to) the business logic" |

Cost: the intermediary's indirection can impact latency ("could impact latency because there is indirection") and adds pieces. Error: naming "MVC" as a tactic (it is a pattern) or giving tactics of another attribute.

## 6. Scenarios for modifiability and deployability

**Use when**: you must write complete scenarios from given definitions and relate two attributes.

**Problem.** Given: modifiability = the degree to which the system allows changes while minimizing the risk and cost of change (add, modify, remove features; fix defects; improve other attributes; adopt new technologies). Deployability = the software can be deployed predictably in time and with reasonable effort, and changes can be undone with reasonable effort and time. (a) Define a scenario for each. (b) Relate both attributes.

| Part | Modifiability | Deployability |
|---|---|---|
| Source | Product owner or development team | Operations team (deployment pipeline) |
| Stimulus | Requests a new feature (e.g. a payment method) | Deploys a new version |
| Artifact | Payments module and its interface | The system in production |
| Environment | Development time | Production, during usage hours |
| Response | Implemented, tested and integrated without modifying other modules | Enters service predictably and, on a defect, returns to the previous version |
| Measure | <= 3 person-days; 0 foreign modules modified | Deployment <= 15 min with downtime <= 1 min; rollback <= 10 min |

Numbers [ASSUMPTION]; the environment decides the unit.

Relation (elaboration):

- Same goal: both reduce the cost and risk of changing the system. Modifiability covers making the change; deployability covers putting it in production and undoing it with predictable time and effort, the final stretch of a change's life.
- The style affects both: in a monolith any change forces deploying everything (one deployment unit); with services the deployment units are smaller, and gradual rollout and rollback become more viable.
- Shared tactics: switches (feature toggles) and gradual rollout separate deploying from enabling a feature and reduce the risk of a change; blue-green enables rollback.
- Trade-off: more services improve change isolation and deployment independence but demand automation culture, CI/CD and observability. Deployability is usually treated as a minor, conceptual attribute.

Error: scenarios without a measure, or with the measure misplaced (development -> time or cost; production -> downtime).

## 7. IoT data pipeline: Pipes and Filters

**Use when**: data goes through sequential transformation stages that will grow, and you must name the pattern, its attributes, technologies and a component view.

**Problem.** A platform processes large volumes of real-time data from geographically distributed IoT sensors. It must transform data sequentially in multiple stages (validation, enrichment, normalization), and new transformation steps are expected. (a) Name a tactic or pattern; (b) two attributes it benefits here and how; (c) common tools to implement it, its important parts and a component view.

- Pattern: Pipes and Filters. It transforms lots of data through several transformations in a fixed order, without one slow item holding up the rest. Filters: validation, enrichment, normalization; pipes: channels between them; pipeline: the ordered set. Associated tactic: introduce concurrency (Performance -> Manage resources).
- Modifiability: each filter is encapsulated ("does not know where it comes from or where it goes") and splits the module. "New steps are expected": adding a step is adding a filter and telling the pipeline which follows, without modifying the others.
- Performance: each filter takes from its queue and leaves in another, all working at once (introduce concurrency); with large volumes the pattern always accepts data.
- Costs: complexity to justify, latency between filters, error handling with a discard output, not suitable for interactive use. "Real time" is read as continuous flow with tolerable latency [ASSUMPTION]; an immediate response to the sensor would need another approach.
- Technologies: Node with TypeScript; queues outside the instance with Redis (Bull) or RabbitMQ (if queues live in Node's memory and the instance fails, everything is lost); a web server as ingestion door (Express). Mention technology, do not go deep.
- Important parts: ingestion, filters, pipeline deciding the next filter, discard output, storage.

```text
«external» [IoT sensors] --«HTTP» IMeasurement--> [«component» Ingestion]
   --IMeasurement «pipe»--> [«filter» Validation] --IMeasurement «pipe»--> [«filter» Enrichment]
   --IMeasurement «pipe»--> [«filter» Normalization] --IMeasurement «pipe»--> [«component» Storage] --«SQL»--> «database»
   Pipeline «Pipes and Filters»: decides the order and the error flow
   [«filter» Validation] --discard (IDiscardedMeasurement)--> [«component» Discard log]
```

Filters receive and return the same data type; pipes are drawn without the queues. Domain interface IMeasurement and ports with protocol in the stereotypes. Errors: Pipes and Filters for interactive use; drawing with "circles" and no interfaces or ports.

## 8. Pick-To-Light: evolving an architecture with views

**Use when**: you must diagram the current architecture, identify attributes, and show the evolution needed to integrate a replaceable hardware vendor.

**Problem.** TecnoLogística SA wants a Pick-To-Light (PTL) system in its warehouses: lights guide employees to the shelves where they deposit or pick goods. Today there is a monolithic central system (TecnoLogisticaApp) in the cloud, used from computers at headquarters. In warehouses, employees use tablets (a UI also served by the central system) to see stock status and location. Each warehouse has several hubs that give connectivity to the tablets and communicate with the central system; hubs can also run the company's own software. The PTL vendor allows flexible integrations. The integration must be as decoupled as possible, to allow changing vendor or implementing an own hardware handler (lights and controllers). Communication need not be real time, but once the PTL is asked to light a shelf it must not take more than 5 minutes. (a) Diagram the current architecture with the most relevant views (central system, clients, hubs). (b) Identify the main attributes. (c) Diagram the evolution to support PTL, justifying decisions (tactics and/or patterns).

**Current architecture.** Views: C&C (what talks to what at runtime) and deployment (where each thing runs: cloud, headquarters, warehouse). Module view is not needed: no change problem in the current-state question.

```text
 +--------------- Headquarters ---------------+   +--------------------- Warehouse (n) ---------------------+
 | «device» PC                                 |   | «device» Tablet              «device» Hub (several)     |
 |   [Browser]--+                              |   |   [Browser] --«HTTPS»--> [Communication relay]          |
 +--------------|------------------------------+   |   (central UI)               (can run own software)    |
                | «HTTPS»                          +--------------------------------|------------------------+
                |                                                                   | «HTTPS»
                v                                                                   v
 +------------------------------ Cloud -----------------------------------------------+
 | «node» [TecnoLogisticaApp] monolith: web UI + business logic + data                |
 +-------------------------------------------------------------------------------------+
```

Label: component symbols (not circles); ports with protocol; «device»/«node» stereotypes; the hub as intermediary between tablets and central; multiplicity (n warehouses, several hubs).

**Attributes.**

| Attribute | Phrase | Why |
|---|---|---|
| Modifiability | "allow changing vendor or eventually implementing its own hardware handler" | Cost and risk of change; the expected change is the PTL vendor |
| Integrability | "integration as decoupled as possible"; "the vendor allows flexible integrations" | Integration with an external system; adapt and limit dependencies |
| Performance (latency constraint, secondary) | "must not take more than 5 minutes" | A time measure, but loose: "not real time". A ceiling, not the driver: justifies asynchronous communication |

Main scenario (modifiability): source, development team; stimulus, replace the PTL vendor (or add an own handler); artifact, the PTL integration; environment, development/deployment time; response, the handler implementation changes without touching TecnoLogisticaApp; measure, 0 lines changed in the central system and under 5 person-days [ASSUMPTION]. Availability is not taken (the statement says nothing about failures); declared assumption: if the hub loses connection, the request stays queued and is retried.

**Evolution.**

Decision 1: put a PTL adapter in the hubs, behind an own domain interface.

- Chain: Integrability -> Adapt -> Tailor interface; Integrability -> Limit dependencies -> use an intermediary (and encapsulate); Modifiability -> Reduce coupling -> Encapsulate; Modifiability -> Defer binding (polymorphism / configuration: the concrete handler is chosen at deployment).
- The central system asks LightShelf(shelf, operator) through a domain interface; the PTL adapter in the hub (which "can run own software") translates to the vendor API. Changing vendor or building an own handler = another implementation of the same interface, without touching TecnoLogisticaApp.
- (+) vendor isolation; the central system does not change. (-) new component, one implementation per vendor, software to deploy and update on every hub (several per warehouse), extra point of failure.

Decision 2: asynchronous communication through a queue between the central system and the hubs.

- Chain: Performance -> Control resource demand -> Limit event response (fire and forget: the central system answers "request received" without waiting for the light) and Performance -> Manage resources -> Introduce concurrency (queue + consumer); Availability -> Retry on hub connection loss.
- Fits "not real time" and the 5-minute ceiling: the queue absorbs short outages and retries. (+) temporal decoupling; the central system does not block. (-) temporal consistency (the central system does not know immediately whether the light turned on: a confirmation event ShelfLit/LightingError is needed); queue and adapters must be monitored; more complexity.
- Pattern: message queue / publish-subscribe (pattern, not tactic).

Decision 3 (optional): keep TecnoLogisticaApp as a monolith. No scale or independent-deployment pressure; decomposing would oversize. Discarded: microservices.

```text
 EVOLVED C&C (deployment in notes)
 [PC Browser / Tablet] --«HTTPS»--> [TecnoLogisticaApp] (cloud)
        | port «AMQP» pub: LightCommand            ^ port «AMQP» sub: LightingStatus
        v                                          |
   ((ptl-commands queue))                     ((ptl-events queue))
        | «AMQP»                                   ^ «AMQP»
 Hub (warehouse) ------v-------------------------------------------|---
   [PTL adapter] --(IPTLHandler interface: lightShelf)--> [Vendor X driver] --«vendor protocol»--> [PTL controller + lights]
                                                          [Own driver] (future, same interface; chosen by configuration)
```

Deployment view: Cloud node (TecnoLogisticaApp, broker/queue); a Hub node per warehouse (PTL adapter + driver); the vendor's PTL controller node in the warehouse; tablets and PCs as clients. Assumption: the hub opens the connection toward the cloud (consumes from the queue); the broker can be a managed service.

Review: choosing the right views to show the evolution, justifying with tactics/patterns, and reading the statement: "hubs can run own software" points to placing the adapter in the hub; "not real time" points to asynchronous. Errors: circles and boxes without ports/protocols; no queue or domain interfaces; "DTO" interfaces; PTL wired directly into the monolith; availability or performance as main attribute without basis; RabbitMQ as the tactic. Also accepted: Adapter/intermediary as Modifiability -> intermediary and "adapt interfaces" / "discover service" for integrability.

Self-check: **Does the PTL adapter go in the hub or in the cloud?** In the hub: close to the hardware, uses the hubs' ability to run own software, tolerates cloud outages; (-) software to deploy and update on every hub. In the cloud: one place to operate; (-) the vendor protocol travels from the central system and isolation depends on connectivity. Both are defensible; the cost of each must be stated.

## 9. Transport platform: reading trade-offs in an existing design

**Use when**: you must find, in a description of an existing system, which attributes each component traded off and which one drove the decision, then recommend an architecture-level fix.

**Problem.** A passenger transport services platform lets users manage routes, book and pay, generally with good response times, and stands out for high availability: key functions work even under partial failures. Three central components:

- **Route management.** Designed to minimize coupling between its modules; routes can be added or modified without affecting other parts, often through configuration file values. However, every route calculation affects overall response time, because the algorithm calls many other modules and reads many configuration parameters introduced to minimize coupling.
- **User authentication.** Built to be extremely robust; the system rarely failed because of it. But its many robustness mechanisms make it hard to adapt to new features and to the company's other systems. For example, different credentials are needed for different functions per profile (supervisor and seller credentials differ even if the person has both roles). Users pick easy passwords and rarely change them; that carelessness got the system hacked more than once. Every hire or departure means creating or deleting several credentials.
- **External platform integration.** Talks to geolocation, traffic data and payment services through a generic API that integrates new services quickly using many parameters and headers. But it adds overhead, is not optimized for large volumes, and hurts the latency of some functions, especially at peak hours when real-time information is needed.

Deliverables: (1) all attributes mentioned, with reasons; (2) for each component, the attributes in the trade-off and which one guided the decision; (3) assuming the company will expand its user base and wants credential integrity, what to do at architecture level about the authentication problems.

**Attributes mentioned.**

| Attribute | Phrase |
|---|---|
| Availability | "high availability stands out"; authentication "extremely robust, the system rarely failed" (robustness/reliability) |
| Performance | "good response times"; "affects response time"; "latency" at peak hours |
| Modifiability | "minimize coupling"; "add new routes... without affecting other parts"; "values in configuration files" |
| Integrability | "generic API that allows quickly integrating new external services"; difficulty adapting authentication to "the company's other systems" |
| Security | "hacked more than once"; easy, never-changed passwords |
| Usability / administrability (secondary) | "diversity of credentials is an inconvenience"; hires and departures "require creating or deleting several credentials" |

**Trade-off per component.**

| Component | Attributes that gain | Attributes that pay | Which guided the decision |
|---|---|---|---|
| Routes | Modifiability (low coupling, defer binding by configuration) | Performance (more calls between modules and parameter reads: indirection) | Modifiability |
| Authentication | Availability / robustness (many mechanisms) | Modifiability and integrability (hard to adapt); side effects on security and usability (credentials per profile, weak passwords) | Availability (robustness) |
| External integration | Integrability / modifiability (generic API, fast integration) | Performance (overhead and latency, not optimized for peak volumes) | Integrability |

Theory: layers/intermediaries gain modifiability and lose performance through indirection; a generic API is the opposite of tailor interface.

**Recommendation for authentication.**

- Pattern: federated identity (a corporate identity provider, e.g. OIDC) with a single record per person, or a Gatekeeper in front of the services. One person = one credential; supervisor and seller become roles (authorization), not separate credentials.
- Tactics: Security -> Resist attacks -> Authenticate actors, Authorize actors (roles via claims), Limit access, Encrypt data (credentials and tokens protected in transit with HTTPS); Security -> React to attacks -> Revoke access (an employee leaves in one place); Security -> Detect attacks -> Verify message integrity (signed token).
- Technology: OpenID Connect + signed JWT; the service validates the signature locally and reads the roles.
- How it meets the statement: centralized joiners and leavers (one operation instead of "creating or deleting several credentials"); fewer weak passwords (one, with IdP policies); growth in users without multiplying own components; credential integrity: services never store them, and the signed token detects tampering.
- (-): the IdP becomes a single point of failure and can degrade the availability that today "stands out" (mitigate with active redundancy / compute copies of the IdP and local token validation); some own control is lost; migrating current clients costs; longer token = wider risk window.
- Recommend at architecture level (pattern/tactic), not a library change.

Review: find in each paragraph "gains X, loses Y" and say which guided the decision; then propose architecture mechanisms for security. Errors: listing only good attributes (trade-offs are what "is paid"); saying authentication is only security when the statement stresses robustness (availability) as the driver; proposing encryption or loose libraries without pattern/tactic. Maintainability and modifiability are often used interchangeably, and federated identity focused on authentication is accepted.
