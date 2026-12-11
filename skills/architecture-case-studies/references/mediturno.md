# Case Study: MediTurno (clinic network, evolving a legacy monolith)

A complete, end-to-end worked example of the design method on a brownfield problem: an existing single application with a central database that suffers load peaks and risky changes. Same deliverables as [agrotrack.md](agrotrack.md), different case. This is a model solution, checked against established review criteria and against another write-up of the same case whose errors are listed at the end.

## 1. Problem statement

**Use when**: you want to attempt the case yourself (time-boxed, see [practice-method.md](practice-method.md)) or check a requirement detail while reading the solution.

MediTurno, a network of private clinics present in several cities of the country, wants to evolve its digital platform for medical appointment management, remote care and patient communication. Today it has a web application developed several years ago that lets patients register, look up available professionals, book appointments, cancel bookings and receive email reminders. The system was built as a single application, with a centralized relational database and manual deployments done outside working hours.

In recent months MediTurno added new associated clinics and started offering teleconsultation, digital prescriptions and follow-up of chronic patients. As a consequence, the volume of users increased considerably. During vaccination campaigns, the opening of agendas of highly demanded specialists, or the days after long holidays, the system receives request peaks far above the usual. In those periods there have been delays when checking availability, errors when confirming bookings and temporary locks that prevent patients from completing a critical operation.

The new platform will be used by different kinds of users: patients, doctors, administrative staff of each clinic and external systems. Patients must be able to search professionals, book in-person or virtual appointments, receive notifications and consult documentation associated with their consultations. Doctors must be able to manage their agenda, record basic care information and issue digital prescriptions. Administrative staff must be able to configure agendas, schedules, sites, specialties and cancellation rules. In addition, the platform must integrate with payment gateways, external clinical-record systems, identity services and messaging providers for sending emails, SMS or WhatsApp.

MediTurno's management states that the business needs to add new features frequently, since each clinic has particular rules and new commercial agreements appear. However, changes to the current system tend to be slow and risky: a modification in the agenda logic can affect the payments module or the sending of notifications. In addition, deployments require coordinating the whole team, and any error forces rolling back the complete application.

From a technical point of view, the company has a medium-sized development team, which does not want to adopt technologies that require an excessive learning curve, but is willing to improve its infrastructure if that reduces operational risks and allows responding better to growth. The solution is also expected to run initially on cloud infrastructure or virtual servers managed by the company.

The platform must consider situations such as temporary outages of external providers, delays in messaging services, partial unavailability of some module and progressive growth of associated clinics. Not all operations have the same criticality: confirming an appointment or starting a teleconsultation requires a fast and reliable response, while sending a notification or generating certain reports can be done in a deferred way.

A solution must be proposed that sustains the expected growth without needlessly oversizing the system from day one.

### What the design must deliver

| Step | Deliverable |
|---|---|
| Identify dominant quality attributes + scenarios | The 2 quality attributes that most strongly condition the architecture, each justified |
| Choose an architectural style | The most suitable architectural style, justified from those attributes |
| Record architecture decisions (ADRs) | 3 ADRs for significant decisions; no isolated low-level decisions |
| Document a view (UML component diagram) | The view that best describes the solution, a detailed UML diagram, and how it satisfies the attributes |
| Apply tactics and map to technologies | 3 tactics: attribute favored, how it improves it in MediTurno, concrete technologies |
| Evaluate an alternative architecture | A different architecture with trade-offs in terms of the identified attributes |

## 2. Reading the requirements

**Use when**: you are labeling clue phrases of the statement before choosing attributes and style.

| Phrase in the statement | Classification | What it implies for the design |
|---|---|---|
| "request peaks far above the usual"; "delays when checking availability, errors when confirming bookings and temporary locks" | Attribute: performance (concurrent peaks) | Manage resources at peaks; separate critical from deferrable |
| "each clinic has particular rules"; "a modification in the agenda logic can affect the payments module or the sending of notifications"; changes "slow and risky" | Attribute: modifiability (change propagation across responsibilities) | Increase cohesion, reduce coupling |
| "manual deployments outside working hours"; "any error forces rolling back the complete application" | Attribute: deployability (deployabilidad) | Real, but it is usually treated "only conceptually": not prioritized as dominant without an explicit request |
| "temporary outages of external providers, delays in messaging services, partial unavailability of some module" | Attribute: availability, partly | Only "partial unavailability of some module" is an own outage; provider outages are third parties and "harder to justify" |
| "confirming an appointment or starting a teleconsultation requires a fast and reliable response, while sending a notification or generating reports can be deferred" | ADR hint | The queue ADR: critical path synchronous, deferrable work queued |
| "without needlessly oversizing the system from day one" | Constraint (cost) | Compute copies measured and only where the load is (elaboration) |
| "medium-sized development team... excessive learning curve" | Constraint | Rules out microservices |
| "volume of users increased considerably"; "respond better to growth", "progressive growth of associated clinics", "sustain the expected growth" | Scalability signals | Defensible variant; performance is chosen because the pains are response time at peaks, and growth goes into the scenario environment |
| "payment gateways, external clinical records, identity services and messaging providers" | Integrations | They do not describe a pain, so they are not chosen as dominant |

## 3. Assumptions

**Use when**: you need to write the global assumptions at the top of the design before deciding.

| # | Assumption |
|---|---|
| S-1 | The platform is split into 5 coarse-grained domain services (see section 5) plus a message queue with workers; shared relational database, with one schema per service as a convention. |
| S-2 | At the peak the bottleneck is the computation of the Appointments service and its competition with deferrable tasks; the database holds thanks to the availability cache (tactics step). Otherwise a read replica is added (out of scope). |
| S-3 | Up-front payment is synchronous only when the clinic's rule requires it. |
| S-4 | Infrastructure: cloud or managed VMs; the team knows Node. |
| S-5 | Scenario numbers are assumptions; the range is mandatory even if the statement does not give it. |

All five are [ASSUMPTION].

## 4. Dominant quality attributes and scenarios

**Use when**: you must justify two dominant attributes with fact -> theory -> conclusion and write their scenarios.

### 4.1 Fact -> theory -> conclusion

| Attribute | Fact (statement) | Theory | Conclusion |
|---|---|---|---|
| Performance | "request peaks far above the usual"; "delays when checking availability, errors when confirming bookings and temporary locks"; "confirming an appointment or starting a teleconsultation requires a fast and reliable response" | Performance = percentage of requests completed within X time (P95). Concurrent peaks = performance. The statement also gives growth signals, but the described pains (delays, confirmation errors, locks at peaks) are response time, and with the book taxonomy peaks read as performance | The architecture must manage resources and control demand at the peak, separating the critical (fast) from the deferrable |
| Modifiability | "each clinic has particular rules and new commercial agreements appear"; "a modification in the agenda logic can affect the payments module or the sending of notifications"; changes "slow and risky" | Modifiability = minimize cost and risk of change; it depends on cohesion and coupling (probability that a change propagates) | The problem is change propagation across responsibilities: increase cohesion and reduce coupling. The all-or-nothing deployments are the cost of change of that same cause |

### 4.2 Scenarios

| Part | Performance | Modifiability |
|---|---|---|
| Source | Patients (and administrative staff) using the web or the app | Development team, at a clinic's request or for a new commercial agreement |
| Stimulus | Burst of availability queries and booking confirmations when a highly demanded specialist's agenda opens or during a vaccination campaign | Requests incorporating a particular rule (for example a new cancellation rule) into the agenda logic |
| Artifact | Appointments and Agenda service (availability query and booking confirmation) | Appointments and Agenda service and the clinic rules configured by Administration |
| Environment | Normal operation at peak: 10 times the usual traffic, with more associated clinics than today | Development time, platform in production |
| Response | Returns availability and confirms the booking without errors or locks; notifications and reports do not compete for the same resources | The change is made, tested and deployed without touching or redeploying Payments or Notifications |
| Response measure | P95 availability query <= 1 s and P95 confirmation <= 2 s with 1,000 requests/s; 0 lost or duplicated bookings | <= 3 person-days; 0 foreign modules modified; 1 single service redeployed, with rollback possible |

All numbers are [ASSUMPTION].

### 4.3 Considered and not chosen (saying it shows judgment)

- Scalability (defensible variant): growth signals exist. Performance is chosen because the pains are response time at transient peaks (vaccination, holidays); clinic growth goes into the scenario Environment, and "without oversizing" is a cost constraint that limits the tactics. If a reviewer reads growth as scalability, the tactics are the same (compute copies) and only the name changes; that is why you name one attribute.
- Availability (second attribute equally defensible; modifiability is preferred because it has the most literal quote and is the one that decides the style). For: "partial unavailability of some module" is an own outage and "confirming... requires a fast and reliable response". Against: provider outages and messaging delays are third parties and alone do not justify it; "errors/locks" at the peak are explained as saturation (performance). If you choose availability: scenario = one Appointments instance stops responding at the peak -> the load balancer removes it and uses another in < 10 s; tactics Detect faults -> ping/echo and Recover -> reconfiguration / active redundancy; and in the style step you must say that service-based with a shared database does not isolate faults: the database is the single point and must be made redundant (passive replica + state resynchronization). The style (-) and ADR-3 change (from "side effect" to an availability decision).
- Deployability: real, but it is usually treated "only conceptually" and does not prioritize it as top without explicit request; it is covered by the same decision as modifiability (deploy per service).
- Integrability (payments, clinical records, identity, messaging) and security (identity, clinical data): they appear as integrations, not as a described pain. Making them dominant adds something the statement does not push.

## 5. Chosen architectural style

**Use when**: you must justify the chosen style per attribute, state the sacrifice and record the verdict on every other style.

**Chosen: coarse-grained service-based architecture.**

Five domain services: Appointments and Agenda (Turnos y Agenda), Clinical Care (teleconsultation, prescriptions, follow-up, documentation), Payments, Notifications (queue consumer) and Administration (agendas, sites, specialties, per-clinic rules). An API Gateway in front and a message queue for deferrable work. Relational, shared database with a schema per service (S-1).

Justification per attribute (fact -> theory -> conclusion):

- Performance. Fact: peaks hit availability queries and confirmation, and "without oversizing". Theory: service-based gives moderate scalability per service. Conclusion: only Appointments, the service that receives the peak, is replicated, not the whole application as a monolith would force. Also, being distinct services, deferrable work (notifications, reports) runs off the critical path.
- Modifiability. Fact: "a modification in the agenda logic can affect the payments module". Theory: service-based favors modularity, reusability and maintenance; modifiability depends on cohesion and coupling. Conclusion: each domain sits in its service and talks only through its interface; a change in Agenda does not touch Payments.
- Constraints. "Medium-sized team", "no excessive learning curve", cloud or VMs. With 5 services and a queue the team operates with what it already knows, without the observability, mature CI/CD and distributed data that microservices demand.

What is sacrificed (without it, it is a "happy little story"): service-based does not favor total deployment independence or fault isolation ("if the database fails, you are done"), because of the shared database. So deployment is partially independent (a schema change still requires coordination) and a database outage affects everyone. More operational complexity than a monolith (network between services, several processes to monitor).

| Style | For, in MediTurno | Against, in MediTurno | Verdict |
|---|---|---|---|
| Monolith (the current one) | Minimum complexity; no latency between calls | Scales everything together (oversized for an Appointments peak); agenda changes propagate; total deployment and rollback | Discarded: it is the problem the statement describes |
| Modular monolith | Maintainability, internal evolution, single deployment, simple for a medium team | No per-module scaling; no deployment independence; fragile isolation; single point of failure | Second option (developed as the alternative); not discarded outright |
| Service-based | Moderate scalability per service; modularity; bounded complexity | Partial deployment independence; no fault isolation; schema coupling | Chosen |
| SOA with ESB | Interoperability with many external systems | ESB = single point of failure and latency (against performance); adding a service requires touching the ESB | Discarded |
| Microservices | Scalability and per-service deployment, resilience | Operational complexity, observability, distributed data; clashes with "medium team" and "no excessive curve" | Discarded (so it does not go in the alternative) |

## 6. Architecture Decision Records

**Use when**: you need three full ADRs for this case, each structural and attribute-driven.

Free format: context, decision (attribute -> category -> tactic), purpose, trade-off (+/-), status approved. No technologies inside the ADRs: they go in the tactics step. Architecture-versus-design check: all three affect structure (services, queue, instances) and attributes.

### ADR-1: Decompose the monolith into coarse-grained domain services related only through interfaces

```text
Status:     Approved
Context:    "A modification in the agenda logic can affect the payments module or the
            sending of notifications"; "each clinic has particular rules"; changes "slow and
            risky"; "any error forces rolling back the complete application". Medium team,
            no excessive learning curve.
Options:    Keep the monolith | modular monolith | coarse-grained services -> coarse-grained
            services (the modular monolith stays as second option) (elaboration).
Decision:   Modifiability -> Increase cohesion (Aumentar cohesión) -> Split module (Dividir
            módulo): each domain (Appointments and Agenda, Clinical Care, Payments,
            Notifications, Administration) becomes a service with its responsibilities.
            Complemented by Modifiability -> Reduce coupling -> Restrict dependencies: a service
            uses another only through its published interface, never its data or its code.
            The particular rules of each clinic are concentrated in Administration.
            Resulting style: service-based.
Purpose:    A change in the agenda logic does not propagate to payments or notifications, and
            only the affected service is deployed.
(+)         Less change propagation and less risk per change; deployment and rollback per
            service.
(+)         Each service has an owner and one reason to change.
(-)         More complexity than the monolith: network calls between services (somewhat more
            latency in what crosses services) and several processes to operate.
(-)         The shared database leaves schema-level coupling; deployment is partially (not
            totally) independent and there is no fault isolation if the database fails.
```

### ADR-2: Separate the synchronous critical path from deferrable work with a message queue and consumers

```text
Status:     Approved
Context:    "Not all operations have the same criticality: confirming an appointment or
            starting a teleconsultation requires a fast and reliable response, while sending a
            notification or generating certain reports can be deferred"; "delays in messaging
            services" and peaks.
Options:    Respond everything synchronously | scale more instances | queue the deferrable
            -> queue (elaboration).
Decision:   Performance -> Manage resources -> Introduce concurrency: confirming appointments
            and starting teleconsultations stay synchronous; notifications and reports are
            published as messages to a queue, and independent consumers process them in
            parallel. Accepted variant: Performance -> Control resource demand -> Limit event
            response (fire and forget); in book terms routing the critical directly and
            queuing the deferrable is also prioritize events.
Purpose:    No server processes on the spot what needs no immediate answer, and the patient
            does not wait for the messaging provider or the report generator.
(+)         Less load on the critical path at the peak; notifications and reports absorb the
            peak on their own.
(+)         Availability side effect (not the chosen attribute): if the messaging provider is
            down, messages wait in the queue and are retried.
(-)         Temporal consistency: the appointment is confirmed but the notice arrives late
            ("it gave me 200, but it is not there yet").
(-)         More complexity and one more component to monitor (queue and consumers), which is
            also an extra point of failure.
(-)         You must define what is critical and what is deferrable; a misclassification
            degrades the service.
```

### ADR-3: Replicate only the Appointments service, with several stateless instances behind a load balancer

```text
Status:     Approved
Context:    Peaks (vaccination, opening of highly demanded agendas, holidays) hit availability
            queries and confirmation; management asks to grow "without needlessly oversizing
            the system from day one".
Options:    Replicate the whole application | autoscaling | replicate only Appointments with a
            fixed number of instances -> replicate only Appointments (elaboration).
Decision:   Performance -> Manage resources -> Maintain multiple copies of computations
            (Mantener múltiples copias de cómputo): the Appointments service is deployed with N
            instances (minimum 2) without session state, behind a load balancer. The other
            services start with one instance and are replicated when measurement justifies it.
Purpose:    Absorb the peak by adding capacity only where the load is, without paying for
            extra instances of Payments or Administration.
(+)         Capacity grows by instances of the service that gets the peak; bounded cost.
(+)         Availability side effect: it is active redundancy; if an instance fails, the load
            balancer uses the others (availability is not chosen as an attribute).
(-)         Appointments must be stateless; booking state lives in the database.
(-)         The shared database becomes the new bottleneck: replicating computation does not
            scale the database. Mitigated with the data cache of the tactics step.
(-)         New component (the load balancer), which must be redundant to avoid a single point
            of failure; more infrastructure cost as it grows.
```

Clarification: "scale up and down automatically at peaks" would be scalability; here the number of instances is fixed by load testing, and this is not autoscaling.

## 7. Component view (UML)

**Use when**: you must name the view and stakeholders, draw the detailed component diagram and explain how it satisfies the attributes.

### 7.1 Which view and for whom

Component-and-connector view (runtime), in UML components. Stakeholders: architects and development team (to evaluate change propagation between services) and operations team (to size instances, queue and cache). C&C is chosen because it shows multiple instances, synchronous (HTTP) versus asynchronous (AMQP) communication, the queue and the cache: what decides performance. Established practice associates performance with "C&C and deployment". No single view shows everything: to reason about change impact between services, the module view (uses) complements it; declare that it is not drawn.

### 7.2 Sketch

C1 to C16 are the connectors listed after the drawing.

```text
 «external» [Browser / Mobile app]                     «external» [Identity service (IdP)]
        | C1 «HTTPS»                                          ^ C2 «HTTPS/OIDC»
        v                                                     |
 +----------------------------------------------------------------------+
 | «component» API Gateway  [Authenticator] [Router]                    |
 +-------+-----------------------+----------------------+--------------+
         | C3 «HTTP»             | C5 «HTTP»            | C6 «HTTP»
         v                       v                      v
 +---------------+     +-------------------+    +----------------------+
 | «component»   |     | «component»       |    | «component»          |
 | Load balancer |     | Clinical Care     |    | Administration       |
 +-------+-------+     | [Teleconsultation]|    | [Agenda config]      |
         | C4 «HTTP»   | [Prescriptions]   |    | [Clinic rules]       |
         v             +----+--------------+    +-----------+----------+
 +---------------+          | C15 «HTTPS»                   ^ C8 «HTTP» (IClinicRules)
 | «component»   |          v                               |
 | Appointments  |   «external» [Clinical records]          |
 | and Agenda xN |------------------------------------------+
 | [Availability]|
 | [Bookings]    |--C7 «HTTP» ICharge--> +-------------+ --C14 «HTTPS»--> «external» [Payment gateway]
 +--+----+-------+                       | «component» |
    |    |                               | Payments    |
    |    | C9 «TCP»                      +-------------+
    |    +--------> «cache» [Availability cache]
    | C11 «AMQP» (Appointments, Clinical Care and Administration publish)
    v
 +============================ «message broker» ==============================+
 ||  «queue» Notifications queue        |   «queue» Reports queue           ||
 +============================================================================+
          | C12 «AMQP»                              | C13 «AMQP»
          v                                         v
 [«worker» Notifications worker]           [«worker» Reports worker]
          | C16 «HTTPS»                             | C13b «SQL»
          v                                         v
 «external» [Messaging providers]       «database» [Relational DB: one schema per service]
                                             ^ C10 «SQL» from each service, to its schema
```

### 7.3 Connectors

| # | From -> to | Interface (domain name) | Port protocol |
|---|---|---|---|
| C1 | Browser or app -> API Gateway | IPlatformAccess | «HTTPS» |
| C2 | API Gateway -> Identity service (external) | IIdentity (required) | «HTTPS/OIDC» |
| C3 | API Gateway -> Load balancer | IAvailability, IBooking | «HTTP» |
| C4 | Load balancer -> Appointments instances (2..N) | IAvailability, IBooking | «HTTP» |
| C5 | API Gateway -> Clinical Care | IRemoteConsultation, IPrescription | «HTTP» |
| C6 | API Gateway -> Administration | IClinicConfiguration | «HTTP» |
| C7 | Appointments -> Payments (only if the clinic rule requires up-front payment, S-3) | ICharge | «HTTP» |
| C8 | Appointments -> Administration | IClinicRules | «HTTP» |
| C9 | Appointments -> Availability cache | ICachedAvailability | «TCP» |
| C10 | Each service -> DB, to its own schema | IAgendaData, ICareData, IPaymentsData, IAdministrationData | «SQL» |
| C11 | Appointments, Clinical Care and Administration -> Broker | IAppointmentEvent, IPrescriptionEvent (to Notifications queue); IReportRequest (to Reports queue) | «AMQP» |
| C12 | Notifications queue -> Notifications worker | IAppointmentEvent, IPrescriptionEvent | «AMQP» |
| C13, C13b | Reports queue -> Reports worker; Reports worker -> DB | IReportRequest; IReportsData | «AMQP»; «SQL» |
| C14 | Payments -> Payment gateway (external) | IPaymentGateway | «HTTPS» |
| C15 | Clinical Care -> Clinical-record system (external) | IClinicalRecord | «HTTPS» |
| C16 | Notifications worker -> Messaging providers (external) | IMessageDelivery | «HTTPS» |

### 7.4 Components (what gets drawn and reviewed)

| Component (UML symbol + stereotype) | Internals (1 level) | Provided (ball) | Required (socket) | Ports and protocol |
|---|---|---|---|---|
| «component» API Gateway | Authenticator, Router | IPlatformAccess | IIdentity (from IdP), IAvailability, IBooking, IRemoteConsultation, IPrescription, IClinicConfiguration | in «HTTPS»; out «HTTP» (to services); out «HTTPS/OIDC» (to IdP) |
| «component» Load balancer | (none) | IAvailability, IBooking | IAvailability, IBooking (of the Appointments instances) | in «HTTP»; out «HTTP» |
| «component» Appointments and Agenda service (multiplicity 2..N, identical stateless instances) | Availability manager, Booking manager | IAvailability, IBooking | ICharge, IClinicRules, ICachedAvailability, IAgendaData | in «HTTP» (delegates to internals); out «HTTP» (to Payments and Administration); out «TCP» (to cache); out «SQL»; out «AMQP» (publishes IAppointmentEvent) |
| «component» Clinical Care service | Teleconsultation, Prescriptions and follow-up | IRemoteConsultation, IPrescription | IClinicalRecord (external), ICareData | in «HTTP»; out «HTTPS»; out «SQL»; out «AMQP» (publishes IPrescriptionEvent) |
| «component» Payments service | Charge manager | ICharge | IPaymentGateway (external), IPaymentsData | in «HTTP»; out «HTTPS»; out «SQL» |
| «component» Administration service | Agenda and site configuration, Clinic rules | IClinicConfiguration, IClinicRules | IAdministrationData | in «HTTP»; out «SQL»; out «AMQP» (publishes IReportRequest) |
| «message broker» with «queue» Notifications queue and «queue» Reports queue | both queues drawn as their own elements | IAppointmentEvent, IPrescriptionEvent, IReportRequest | (none) | «AMQP» in and out |
| «worker» Notifications worker | Event consumer, Channel dispatcher | (none) | IAppointmentEvent / IPrescriptionEvent (from the queue), IMessageDelivery (external) | in «AMQP»; out «HTTPS» |
| «worker» Reports worker | (none) | (none) | IReportRequest (from the queue), IReportsData | in «AMQP»; out «SQL» |
| «cache» Availability cache | (none) | ICachedAvailability | (none) | in «TCP» |
| «database» Relational DB | schemas per service | IAgendaData, ICareData, IPaymentsData, IAdministrationData, IReportsData | (none) | in «SQL» |
| «external» Browser / Mobile app, Identity service, Payment gateway, Clinical-record system, Messaging providers | | (each external's provided interfaces are the required ones above) | | «HTTPS» (OIDC at the IdP) |

Legend: ball = provided interface; socket = required interface; small square on the border = port, with protocol stereotype (HTTP, HTTPS, AMQP, SQL, TCP); «external» = system outside the team's control; «queue» = drawn queue; multiplicity "2..N" = instances of the same component.

### 7.5 How the diagram satisfies each attribute

- Performance: the load balancer spreads load across Appointments instances (ADR-3), the cache avoids hitting the database on every availability query (tactics step) and the queue with its workers takes notifications and reports off the critical path (ADR-2), so confirming an appointment competes only with other confirmations.
- Modifiability: each domain is a component related only through domain-named interfaces (ADR-1); Appointments has no interface to Payments' data, and clinic rules live only in Administration, so an agenda change does not cross into Payments or Notifications.

Coherence check: queue and workers (ADR-2), load balancer and N instances (ADR-3), the 5 services and their interfaces (ADR-1) and the cache (tactics) are drawn; externals and the database too.

## 8. Tactics and technologies

**Use when**: you need three tactics in the chain attribute -> category -> tactic -> how it improves MediTurno -> technology.

| # | Attribute | Category | Tactic | How it improves MediTurno | Technology |
|---|---|---|---|---|---|
| 1 | Modifiability | Defer binding (Diferir enlace) | Parameterization (rules in configuration) | Cancellation rules and agreements of each clinic are read from configuration, not code: adding a rule or a clinic is loading data, without touching Appointments or Payments and without redeploying; covers "each clinic has particular rules" | Per-clinic configuration table in the Administration DB and environment variables per environment |
| 2 | Performance | Manage resources | Introduce concurrency (queue + workers) | Notifications (email, SMS, WhatsApp) and reports are queued and processed by workers in parallel; confirming an appointment does not wait for the messaging provider nor compete for CPU with reports | RabbitMQ (queue with ACK, redelivery and DLQ) or Bull on Redis (smaller scale) |
| 3 | Performance | Manage resources | Maintain multiple copies of data (Mantener múltiples copias de datos) | Availability per professional, site and date is queried heavily at the peak and identified by key: served from an in-memory copy without going to the database. Invalidated on book or cancel, with a short TTL; confirmation always validates against the database transactionally, never against the cache | Redis as a cache (read cache, on miss read DB and re-cache) |

Other accepted readings:

- Compute copies with PM2 (the ADR-3 tactic; it can replace any of the three): PM2 in cluster mode is compute copies (performance) and active redundancy (availability). Say "improves performance and, as a bonus, availability: if one instance fails, the others continue". PM2 also relaunches failed instances (escalating restart); it does not autoscale.
- Tactic 2, queue: the same queue is Control resource demand -> Limit event response (fire and forget). The common reading is introduce concurrency; mention the other in one line. The workers' retry is availability, not performance.
- Tactic 3, cache: a cache is the implementation; the tactic is called multiple copies of data. A database read replica is also copies of data, not CQRS.

Reserve bank:

- Modifiability -> Reduce coupling -> Restrict dependencies (already in ADR-1).
- Availability -> Detect faults -> Ping/echo (load balancer health check) and Recover -> Reconfiguration. They are two tactics from different branches: if used together, name the category of each.

## 9. Alternative architecture and trade-offs

**Use when**: you must propose the alternative and compare it per dominant attribute.

**Alternative: modular monolith** (the second option from the style step). Not one of the discarded ones (current monolith, SOA with ESB, microservices). Not microservices: discarded for medium team and complexity, and proposing them here contradicts your own argument.

Description: one application with the same five modules (Appointments and Agenda, Clinical Care, Payments, Notifications, Administration), explicit internal interfaces and dependency rules between modules; one deployment and one database. It runs as N instances behind a load balancer; the queue with workers can be kept.

| Attribute | What it gains versus service-based | What it loses versus service-based |
|---|---|---|
| Performance | Lower internal latency: calls between modules are in-process, no network. Queue, workers and cache are kept | Scales everything together: absorbing an Appointments peak requires replicating the whole application, against "without oversizing". If the workers share the process with confirmation, they compete for resources |
| Modifiability | Clear improvement over the current monolith (modules, interfaces, restrict dependencies). Simpler to operate for a medium team: lower learning curve, local transactions | No physical boundary: accidental coupling depends on discipline (nothing prevents Agenda from calling Payments directly). Single deployment: an agenda change redeploys everything and "rolling back the complete application" remains the cost of any error |
| Availability (side effect; name it as such) | Fewer pieces that can fail | Single point of failure: a defect in one module (e.g. Notifications) can bring the whole process down |

Conclusion: reasonable with few clinics and moderate peaks. With strong peaks, per-clinic rules and risky deployments, it loses to service-based on exactly the two chosen attributes. It is also an intermediate step that leaves the door open to splitting into services later.

## 10. Review notes, checklist and common mistakes

**Use when**: you have a draft design for this case and want to review it, or you want to know which mistakes another write-up made on it.

### 10.1 Summary of the reference solution

Dominant attributes: performance + modifiability. Style: coarse-grained service-based. ADRs: decompose into domain services, queue with workers, replicate only Appointments. Tactics: parameterization, introduce concurrency, multiple copies of data. Alternative: modular monolith.

### 10.2 Design-review checklist for this case

| Step | What is expected |
|---|---|
| Dominant attributes | Two attributes with a literal phrase, antecedent and conclusion; scenario with measure and range; one between performance and scalability. The second attribute admits two defensible readings (modifiability or availability); what a review checks is coherence with theory: "several options to solve it", "there is no single solution" |
| Style | A style coherent with "medium-sized team" and "no excessive learning curve"; say what is sacrificed (service-based with shared database gives no fault isolation and no 100 % independent deployment); keep pros and cons of the other options |
| ADRs | Three architecture ADRs (decompose into services, separate critical from deferrable with a queue, replicate only Appointments); each with context, decision (attribute -> category -> tactic), purpose and real (-); no technologies in the decision |
| View | C&C with domain interfaces, ports with protocol, internal components, queue and workers drawn, load balancer with xN instances, cache, database and externals; stakeholders declared; one sentence per attribute |
| Tactics | Three tactics in chain; technology last; PM2 answered as compute copies (performance) and active redundancy (availability); workers' retry is availability |
| Alternative | Modular monolith (second option); not microservices; trade-offs per dominant attribute, including availability as a side effect with that name |

### 10.3 Errors found in another write-up of this case (do not repeat them)

Another write-up solved MediTurno with known errors. Kept from it: the step structure, a queue for deferrable work, an alternative with explicit trade-offs.

| # | What the write-up said | Problem | How it was fixed |
|---|---|---|---|
| 1 | "Performance / scalability" as one attribute | Name one; with concurrent peaks the reading is performance | Performance, with the variant in one line |
| 2 | Availability justified with "external provider outages" | Third parties are not controlled; marked as hard to justify | Availability is a valid variant only via the own "some module" outage; second attribute: modifiability |
| 3 | No scenario | "You do not have to imagine it, you have to present it" | 6-part scenario per attribute, with measure and range |
| 4 | Service-based justified with "fault isolation" and "independent deployment" ("if Notifications or Payments fails, booking continues") | Service-based gives neither total deployment independence nor fault isolation (shared database) | Justified with moderate scalability and modularity; sacrifice written |
| 5 | ADR-001: "(+) availability, because failures are isolated per service" | Same error | ADR-1 sustains modifiability; its (-) says "no isolation if the database fails" |
| 6 | ADR-002 names "Bull on Redis, or RabbitMQ" in the decision | "Use Rabbit" is not an architecture decision; queues are discussed at high level | Technology moved to the tactics step |
| 7 | ADR-002 without attribute -> category -> tactic | The three levels together, or the chain is incomplete | Introduce concurrency (Manage resources), with the Limit event response variant |
| 8 | ADR-003 bundles three decisions (instances, cache, replica) plus "autoscaling" | One decision per ADR; "scale up and down at peaks" is scalability and PM2 does not autoscale | ADR-3 is only compute copies; cache moves to tactics; autoscaling discarded with a note |
| 9 | "Other valid ADRs: central IdP with OIDC" | Adding federated authentication unrelated to the case weakens the design | No identity ADR; the IdP appears only as an external system |
| 10 | Deployment view (nodes) as the main view | The expected view models components with interfaces, ports, protocols, internals, and requires stakeholders | Detailed C&C with interface and port tables, legend and stakeholders |
| 11 | Tactic 1: "active redundancy + ping/echo" together, no category | Two tactics from different branches (Recover and Detect) | Separated; ping/echo in the reserve bank with its category |
| 12 | Tactic 3: "Use an intermediary: asynchronous queue" and "circuit breaker" | "Use an intermediary" is modifiability or integrability; the queue is introduce concurrency or limit event response; retry is availability; circuit breaker is a pattern | Tactic 2 = introduce concurrency, with the variant; retry clarified as availability |
| 13 | Tactic 2: "multiple copies of data (cache)" plus read replica | Correct tactic; missing that cache is implementation and replica is not CQRS | Clarified in the variants of tactic 3 |
| 14 | Alternative: microservices, with database per service and Kubernetes | The write-up's own style step discarded them "as complex"; proposing them contradicts the argument | Alternative = modular monolith, with trade-offs per attribute |
| 15 | "Gains fault isolation" for microservices as if it were service-based | Mixing strengths between styles | Style table uses "favors / does not favor" per style |

### 10.4 What-if questions (self-check)

1. **If you choose availability as the second attribute, what scenario, which two tactics, and what changes in the style?**
   Scenario [ASSUMPTION]: source, internal fault; stimulus, one Appointments instance stops responding at the peak; artifact, Appointments service; environment, normal operation at peak; response, the load balancer removes it from rotation and uses another, without losing bookings; measure, recovery in under 10 s and 0 bookings lost. Tactics: Availability -> Detect faults -> ping/echo (load balancer health check) and Availability -> Recover -> preparation and repair -> active redundancy (or reconfiguration). The style stays service-based, but the central (-) is that the shared database does not isolate faults: make it redundant (passive replica with state resynchronization). ADR-3 stops being a side effect and becomes an availability decision.

2. **If you had chosen modular monolith as the style, which alternative and with which trade-offs?**
   Service-based (the next in complexity); neither the current monolith nor microservices if discarded for "medium team". Gains: moderate per-service scalability (replicate only Appointments, "without oversizing") and partially independent deployment. Loses: operational simplicity and latency (network calls); with a shared database it gains neither fault isolation nor total deployment independence.
