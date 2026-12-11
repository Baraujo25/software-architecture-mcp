# Case Study: AeroCarga (urgent parcel network) [BEYOND THIS GUIDE]

A full five-step case from a separate practice source, reviewed against this guide's method. Use it as a final timed run on a case you have not seen, and as a lesson in reviewing someone else's design: section 10 lists fifteen corrections applied to the original solution. Unlike AgroTrack and MediTurno, the chosen style here is the modular monolith, with service-based as the alternative.

## 1. Problem statement

**Use when**: you want to attempt the case under the clock before reading the solution.

AeroCarga operates a network of warehouses and regional urgent-parcel shipments. Today it has a monolithic web application developed 8 years ago, with a single centralized relational database and manual weekend deployments.

In recent months AeroCarga added 40 new corporate customers and launched live parcel tracking and dynamic rate calculation. During commercial dates (Black Friday, Christmas, Cyber Monday) traffic multiplies by 10, causing severe delays when checking shipment status, temporary outages of the billing module and locks when confirming dispatches.

The new platform will be used by corporate customers (create shipments and check tracking), drivers with a mobile app (report deliveries from areas with variable connectivity), warehouse operators and external systems (payment gateways, customs and SMS/email providers for notifications).

The business needs to frequently add new rate rules and new agreements with external carriers without breaking the rest of the system. The technical team is medium-sized (8 developers), with good experience in Node.js and SQL/NoSQL, but without a dedicated complex-infrastructure team; the aim is to start on cloud/managed VMs without oversizing from day one. Not all operations have equal criticality: confirming a dispatch requires a fast and reliable response, while sending emails/SMS or generating monthly reports can be deferred.

Deliverables (the same five steps): two dominant attributes, justified; the most suitable architectural style; three significant ADRs; a Views and Beyond view with a detailed UML diagram and how it satisfies the attributes; three tactics (attribute favored, how it improves the case, concrete technology); an alternative architecture with trade-offs.

## 2. Reading the requirements

**Use when**: you are labeling clue phrases before deciding.

| Phrase | Classification | Implication |
|---|---|---|
| "traffic multiplies by 10... severe delays checking status... locks when confirming dispatches" | Attribute: performance (peaks) | Manage resources; separate critical from deferrable |
| "new rate rules and new agreements with external carriers without breaking the rest of the system" | Attribute: modifiability | Increase cohesion, reduce coupling |
| "temporary outages of the billing module" | Own availability (alternative) | Partly explained by peak saturation |
| "manual weekend deployments" | Deployability | Usually a minor attribute; covered by modularity |
| "8 developers... no dedicated complex-infrastructure team... without oversizing" | Constraint | Rules out microservices |
| "confirming a dispatch requires fast response... emails/SMS or reports... deferred" | ADR hint | The queue ADR |
| "drivers... variable connectivity" | Not an attribute | Not taken as attribute |

## 3. Assumptions

**Use when**: you need the assumptions that close the case.

- [ASSUMPTION] Basic automated deployment and one database with a schema per module.
- [ASSUMPTION] Scenario numbers (2,000 requests/s, P95 targets, 3 person-days) are invented; the range is mandatory.

## 4. Dominant quality attributes and scenarios

**Use when**: you must justify performance and modifiability for this case.

| Attribute | Fact | Theory | Conclusion |
|---|---|---|---|
| Performance | Traffic x10 on commercial dates, delays checking status and locks confirming dispatches | Percentage of requests completed within X time; concurrent peaks are performance | Manage resources and separate the critical from the deferrable |
| Modifiability | New rate rules and agreements "without breaking the rest" | Cost and risk of change; depends on cohesion and coupling | Isolate responsibilities so a change does not propagate |

| Part | Performance | Modifiability |
|---|---|---|
| Source | Corporate customers | Development team at the business's request |
| Stimulus | 10 times the usual traffic on Black Friday | Add a new rate rule |
| Artifact | Tracking query and dispatch confirmation | Rates module |
| Environment | Normal operation at peak | Development |
| Response | Returns status and confirms without locks | Implemented, tested and deployed without touching other modules |
| Measure | P95 tracking <= 1 s and confirmation <= 2 s at 2,000 requests/s; 0 dispatches lost | <= 3 person-days and 0 foreign modules modified |

Numbers [ASSUMPTION]. Availability is a defensible alternative here because the billing outages are own outages; driver connectivity is not an attribute.

## 5. Chosen architectural style

**Use when**: you must justify a modular monolith and record the discarded styles.

**Chosen: modular monolith.**

- Fact: 8 developers "without a dedicated complex-infrastructure team" and "without oversizing".
- Theory: the modular monolith gives maintainability with a single deployment unit and less complexity than services.
- Sacrificed: no per-module scaling; absorbing the peak requires replicating the whole process; a defect in one module can affect the entire process.
- Discarded: current monolith (it is the problem), SOA with ESB (point of failure and latency), microservices (team and complexity).
- Second option: service-based (used as the alternative).

## 6. Architecture Decision Records

**Use when**: you need the three ADRs for this case.

### ADR-1: Structure the core as a modular monolith with domain modules that communicate only through interfaces

```text
Status:    Approved
Context:   New rate rules and agreements; team of 8 without complex infrastructure.
Options:   Keep the monolith | modular monolith | microservices -> modular monolith
           (elaboration).
Decision:  Modifiability -> Increase cohesion -> Split module (Dispatches, Rates, Tracking,
           Billing, Notifications) and Modifiability -> Reduce coupling -> Restrict dependencies
           (each module is used only through its interface).
Purpose:   A rate change does not propagate to billing or dispatches.
(+)        Bounded change, single deployment, no network between modules.
(-)        Scales everything together (replicate the whole process); without a physical
           boundary, coupling depends on discipline; a module defect can bring the process down.
```

### ADR-2: Take notifications, reports and provider calls off the critical path with a message queue and workers

```text
Status:    Approved
Context:   "Confirming a dispatch requires a fast and reliable response"; SMS, emails and
           reports can be deferred.
Options:   Call providers inline | scale instances | queue the deferrable -> queue
           (elaboration).
Decision:  Performance -> Manage resources -> Introduce concurrency (queue + workers).
           Variant: Control resource demand -> Limit event response.
Purpose:   Protect dispatch latency; a slow provider does not block the user.
(+)        Less load on the critical path; messages wait if the provider is down.
(-)        Temporal consistency of notices ("it gave me 200, but it is not there yet"); more
           complexity; the queue must be monitored and retries and poison messages handled with
           a dead-letter queue.
```

### ADR-3: Serve tracking from a read copy fed by events

```text
Status:    Approved
Context:   On peak dates tracking queries multiply by 10 and saturate the database where
           dispatches are confirmed.
Options:   More database instances | a simple cache | a read projection fed by events ->
           the projection (elaboration).
Decision:  Performance -> Manage resources -> Maintain multiple copies of data: a read
           projection (light CQRS pattern) that a worker updates with each dispatch event;
           writes stay in the transactional database.
Purpose:   Avoid contention in the transactional database and give low latency to mass reads.
(+)        Reads do not compete with writes.
(-)        Eventual consistency: tracking may lag a few seconds; the projection must be synced
           and monitored; more pieces.
```

## 7. Component view (UML)

**Use when**: you need the C&C diagram for this case.

C&C view for architects and the development and operations team: it shows load balancing, critical versus deferred flow, cache and queue (what decides performance).

```text
«external» [Web customers, Drivers app]          «external» [Gateways, Customs, SMS/email providers]
        | C1 «HTTPS» IShipmentAccess                     ^ C8 «HTTPS» IExternalProvider
        v                                                |
+----------------------------+                           |
| «component» Load balancer  |  C2 «HTTP»                |
+--------------+-------------+                           |
               v (2..N identical instances)              |
+-----------------------------------------------------------+------------+
| «component» Core API (2..N)                                            |
| [Dispatches] [Rates] [Tracking (read)] [Billing] [Adapters]            |
+----+----------------+----------------------+---------------------------+
     | C3 «SQL»       | C4 «TCP»             | C5 «AMQP» IDispatchEvent
     v                v                      v
«database» [Transactional DB]  «cache» [Read projection]  ===== «message broker» «queue» Event queue =====
                                     ^                                  | C6 «AMQP»
                                     | C7 «TCP»                         v
                                     +---------------- [«worker» Tracking projection]
                                                       [«worker» Notifications and reports] --C8--> providers
```

| # | Connector | Interface (domain) | Protocol |
|---|---|---|---|
| C1 | Customers -> Load balancer | IShipmentAccess | «HTTPS» |
| C2 | Load balancer -> Core API | IShipmentAccess | «HTTP» |
| C3 | Core API -> Transactional DB | IDispatchData | «SQL» |
| C4 | Core API -> Read projection | ITrackingQuery | «TCP» |
| C5 | Core API -> Queue | IDispatchEvent | «AMQP» |
| C6 | Queue -> Workers | IDispatchEvent | «AMQP» |
| C7 | Projection worker -> Projection | ITrackingUpdate | «TCP» |
| C8 | Adapters and notifications worker -> externals | IExternalProvider | «HTTPS» |

| Component | Internals | Provided | Required |
|---|---|---|---|
| «component» Core API (2..N) | Dispatches, Rates, Tracking (read), Billing, Adapters | IShipmentAccess | IDispatchData, ITrackingQuery, IDispatchEvent, IExternalProvider |
| «message broker» with «queue» Event queue | the queue drawn | IDispatchEvent | (none) |
| «worker» Tracking projection | Consumer | (none) | IDispatchEvent, ITrackingUpdate |
| «worker» Notifications and reports | Consumer, Retries | (none) | IDispatchEvent, IExternalProvider |
| «cache» Read projection | (none) | ITrackingQuery, ITrackingUpdate | (none) |
| «database» Transactional DB | (none) | IDispatchData | (none) |

How it satisfies the attributes: performance: API copies spread the load, the projection absorbs the x10 reads and the queue takes notices off the critical path; modifiability: modules call each other only through interfaces and adapters isolate each provider and agreement. Legend: ball = provided, socket = required, port with the protocol in the stereotype. Everything in the ADRs and tactics is drawn.

## 8. Tactics and technologies

**Use when**: you need three tactics in chain for this case.

| # | Attribute | Category | Tactic | How it improves AeroCarga | Technology |
|---|---|---|---|---|---|
| 1 | Performance | Manage resources | Maintain multiple copies of data | Repeated tracking queries come from memory, not from the transactional database, at peak | Redis |
| 2 | Modifiability | Reduce coupling | Use an intermediary (adapters) | Carriers, customs and providers sit behind interfaces; changing an agreement does not touch Dispatches | Interfaces and adapters in TypeScript on Node |
| 3 | Performance | Manage resources | Maintain multiple copies of computations | Several API (and worker) instances absorb the peak; if one fails, the others continue (active redundancy) and PM2 relaunches it (escalating restart) | PM2 in cluster mode with NGINX as load balancer |

## 9. Alternative architecture and trade-offs

**Use when**: you need the alternative for a case whose chosen style is the modular monolith.

**Alternative: service-based.** Not microservices (discarded in the style step). Coarse services for Dispatches, Rates, Tracking, Billing and Notifications, with a shared database and a schema per service.

| Attribute | Gains | Loses |
|---|---|---|
| Performance | Scale only the loaded service (Tracking on Black Friday) | Network calls between services: more latency |
| Modifiability | Each domain deploys separately (partially independent deployment) | Accidental couplings and migrations kept up to date in all services because of the shared database |
| Availability (side effect) | Separate processes: a code defect in one service leaves the other processes up; no real isolation | With a shared database, if it fails "you are done": no fault isolation |

General cost: more operational and deployment complexity for a team of 8 without dedicated infrastructure.

## 10. Review notes: corrections to the original solution

**Use when**: you want to practice reviewing a design against the design-review checklist, or check your own answer for the same mistakes.

| # | What the original solution said | Correction and why |
|---|---|---|
| C1 | Style step over-developed relative to the other steps | Balance the effort across the six steps |
| C2 | Attribute 1: "Performance (and scalability)" | Name one; traffic peaks = performance; scalability only if the statement spoke of change of scale |
| C3 | Availability relevant "because of external outages" | Third-party outages do not justify availability. Here "temporary outages of the billing module" are own outages: availability is a defensible alternative; driver connectivity is not an attribute |
| C4 | No scenarios or assumptions | Each attribute has a 6-part scenario with measure and range, and assumptions go at the top |
| C5 | Style: "Modular monolith + event-driven asynchronous communication (with light CQRS)" | Choose one architectural style (modular monolith); Pub/Sub and CQRS are patterns inside it, not extra styles |
| C6 | ADRs name technology in the decision (RabbitMQ, Redis/MongoDB, PostgreSQL) | "Use Rabbit" is a tool: it goes to tactics. The ADR says message queue and cache at high level |
| C7 | ADRs without the attribute -> category -> tactic chain | Each ADR names attribute, category and tactic |
| C8 | ADRs with "alternatives" and "justification" | Alternatives go in one line ("between this, this and this, we consider this"); no "discarded" ADR per option; status "approved" |
| C9 | ADR-03 "light CQRS" with cache and projection | Valid if the read projection is fed by events (the pattern); the tactic is multiple copies of data. A replica or a cache alone is not CQRS |
| C10 | Diagram without interfaces, ports or internal components; RabbitMQ and Redis as "components" with no role | Detailed UML: component symbol, domain interfaces, internals, ports with protocol, drawn queue and stakeholders |
| C11 | Tactic 3 mixes "compute copies + reintroduction" for two attributes | One tactic per row with its attribute and category; PM2 cluster = compute copies (performance) and, as an effect, active redundancy (availability) and, when relaunching, escalating restart (reintroduction is the subcategory) |
| C12 | Tactics without category; "API Gateway as Nginx/Kong" | Category added. Kong is [BEYOND THIS GUIDE]; NGINX is used |
| C13 | Alternative = pure microservices, after discarding them "for the team" | Contradicts the style step ("we do not contradict that I must not go to microservices"). The alternative is service-based |
| C14 | Alternative mentions Kubernetes/ECS and Sagas | [BEYOND THIS GUIDE]; say only "orchestration, observability and distributed data" |
| C15 | No stakeholders or timings | Name the view and its audience |

Criteria are the same as for AgroTrack: two attributes with quote and scenario; an architecture coherent with the team; three architecture ADRs with real (-); UML with interfaces, ports, protocols and internals; book tactics with technology last; an alternative different from the chosen style. When the original solution and this guide's method clash, the method wins.
