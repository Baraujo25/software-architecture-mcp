# Case Study: AgroTrack (agricultural traceability platform)

A complete, end-to-end worked example of the design method on a new greenfield platform: from the raw requirements to quality attributes, style, ADRs, a UML component view, tactics with technologies and an alternative architecture. It is the reference case for what a good design looks like; parts that go beyond the core reasoning are marked as elaboration.
Read it after [practice-method.md](practice-method.md) if you want to try the case yourself first, or straight through as a model.

## 1. Problem statement

**Use when**: you want to attempt the case yourself (time-boxed, see [practice-method.md](practice-method.md)) or check a detail of the requirements while reading the solution.

AgroTrack, a technology cooperative linked to the agro-industrial sector, wants to build a new platform to monitor and manage the traceability of agricultural products from the field to the distribution centers. The cooperative works with small and medium producers who grow fruit, vegetables and grains, and who must comply with increasingly strict requirements for traceability, certification of origin, quality control and reports for national and international customers.

Today the information is recorded in a scattered way: some producers use spreadsheets, others local systems and others non-integrated mobile apps. This causes errors, duplicated data and difficulty reconstructing the full history of a lot when a customer, auditor or health authority requests information. The new platform must allow recording relevant events of the production cycle, such as sowing, fertilizer application, health checks, harvest, storage, transport, reception at the plant and dispatch.

The main users will be rural producers, agronomists, logistics operators, plant staff, external auditors and cooperative administrators. Many producers work in areas with limited or intermittent connectivity, so certain operations must be recordable from mobile devices even when there is no stable connection. Once connectivity is recovered, the information must be synchronized with the central platform, avoiding serious inconsistencies or data loss.

The cooperative expects that, during the harvest high season, the number of recorded events will increase considerably. In particular, hundreds of producers could upload information in short time windows, and reception plants could simultaneously query the status of multiple lots. In addition, certain international customers require access to traceability reports almost in real time before approving a purchase or authorizing the dispatch of goods.

The platform must also integrate with external systems: IoT temperature and humidity sensors in storage chambers, transport geolocation systems, certification services, customer ERP systems and authentication providers. Some of these systems are reliable and have documented APIs, while others are old, have irregular availability or inconsistent data formats.

The cooperative does not initially have a large operations team, so the solution must not introduce unnecessary complexity. However, management considers that the platform will be strategic and that it must evolve frequently, incorporating new event types, validation rules, integrations and reports as commercial and regulatory requirements change.

An important concern is that not all data has the same treatment. Some events, such as the reception of a lot at the plant or the issuance of a certificate, must be recorded consistently and auditably. Others, such as periodic sensor readings, can tolerate some delay or reprocessing. The system is also expected to keep a complete history of the events associated with each lot, making it possible to reconstruct what happened, when it happened, who recorded it and from which origin.

### What the design must deliver

| Step | Deliverable |
|---|---|
| Identify dominant quality attributes + scenarios | The 2 quality attributes (atributos de calidad) that most strongly condition the architecture, each justified |
| Choose an architectural style | The most suitable architecture among the common styles (monolith, modular monolith, service-based, SOA, microservices), justified from those attributes |
| Record architecture decisions (ADRs) | 3 ADRs for the significant decisions behind the chosen architecture; isolated low-level decisions that do not affect quality attributes or structure are not accepted |
| Document a view (UML component diagram) | The architectural view (vista) that best describes the solution, a detailed UML diagram, and how it satisfies the chosen attributes |
| Apply tactics and map to technologies | 3 tactics: the attribute each favors, how it improves that attribute in this case, and one or more concrete technologies |
| Evaluate an alternative architecture | A different architecture with its trade-offs in terms of the identified attributes |

General rules that come with the statement: state assumptions clearly, answer each step separately, and make every diagram complete, neat and clear.

## 2. Reading the requirements

**Use when**: you are doing active reading of the statement and need to label each clue phrase as an attribute, a constraint or a decision hint before writing anything.

Method: underline clue phrases (frases-pista) and label each one A (attribute), R (restriction/constraint), ADR (decision hint) or T (tactic hint). "They always say some text: this text refers to such quality attribute."

| Phrase in the statement | Classification | What it implies for the design |
|---|---|---|
| "hundreds of producers could upload information in short time windows", "plants could simultaneously query the status of multiple lots", "almost in real time" | Attribute: performance | Concurrent peaks are performance: "when there are requirements for things to be concurrent... that is performance" |
| "IoT sensors... geolocation... certification services... customer ERP and authentication providers"; some are "old... inconsistent data formats" | Attribute: integrability (syntactic and semantic distance) | "You cannot expect the other one to adapt... you have to adapt to them" |
| "does not initially have a large operations team... must not introduce unnecessary complexity" | Constraint | Rules out microservices when choosing the style |
| "will be strategic and must evolve frequently, incorporating new event types, validation rules, integrations and reports" | Attribute: modifiability ("evolution, change... minimize the cost of change") | Valid second attribute; drives the coupling ADR |
| "not all data has the same treatment... consistent and auditable... others... can tolerate some delay or reprocessing" | ADR hint | The queue ADR: prioritize demand, introduce concurrency, retry |
| "complete history of events... what happened, when, who recorded it and from which origin" | Tactic hint (elaboration) | Audit trail; Event Sourcing is beyond what is required |
| "irregular availability" of third-party systems | Not an attribute driver | Does not sustain availability: "we would be referring to third-party systems. It is harder to justify" |
| "limited or intermittent connectivity... synchronize" | Not taken as an attribute | "Not everything written there refers to something specific"; handled as a client-side assumption |
| "authentication providers" | Textual anchor for a security tactic | Gatekeeper, JWT, OpenID Connect must be tied to the text; do not add "federated authentication that has nothing to do with it" |

The key paragraph is the one about data with different treatment: it separates critical events (consistent, auditable) from deferrable ones (sensor readings) and is the origin of the queue decision.

## 3. Assumptions

**Use when**: you need to close gaps the statement leaves open before deciding; write them at the top of the design, prefixed "I assume that...".

| # | Assumption | Why it is needed |
|---|---|---|
| A-1 | [ASSUMPTION] The operations team is 2 to 3 people. | Makes the "small operations team" constraint concrete and rules out microservices. |
| A-2 | [ASSUMPTION] One shared relational database with one schema per service. | Defines the service-based variant and its known cost (no fault isolation if the database fails). |
| A-3 | [ASSUMPTION] Intermittent mobile connectivity (local storage and later synchronization) is solved on the client and is not detailed. | Keeps the view focused on the two dominant attributes. |
| A-4 | [ASSUMPTION] External integrations use HTTPS. | Gives a protocol for the external ports. |
| A-5 | [ASSUMPTION] Scenario numbers (P95 < 1 s, 500 queries/s, 5 person-days) are invented. The range of the measure is mandatory even if the statement gives no numbers. | A scenario without a measured response is not a scenario. |

## 4. Dominant quality attributes and scenarios

**Use when**: you must pick the two attributes that condition the architecture and justify each with fact, theory and conclusion plus a 6-part scenario.

Structure of the argument: fact (hecho, from the statement) -> antecedent (antecedente, theory) -> conclusion. "The fact, start from the statement; the antecedent, start from what you know in theory; and then you can elaborate. It justifies itself."

### 4.1 Fact -> theory -> conclusion

| Attribute | Fact (statement) | Theory | Conclusion |
|---|---|---|---|
| Performance (performance) | Event peaks during harvest; uploads in short windows; simultaneous queries of several lots; near-real-time reports | Per SAP, performance is the percentage of requests completed within X time; concurrent peaks are performance | The architecture must manage resources and concurrency at peaks: "I can manage resources, I can introduce concurrency" |
| Integrability (integrabilidad) | IoT sensors, chambers, GPS, certifiers, ERPs and authentication providers; some with documented APIs, others old with inconsistent formats | Integrability = reduce dependencies and minimize syntactic and semantic distance between components | We must adapt to each system: "you cannot expect the other one to adapt" |

"You do not have to imagine it, you have to present it": each attribute carries a 6-part scenario (source, stimulus, artifact, environment, response, response measure with a range). The environment decides the unit of the measure: at runtime, latency or throughput; at development time, time or cost.

### 4.2 Scenarios

| Part | Performance | Integrability |
|---|---|---|
| Source | Field operators, reception plants and international customers | Development team, at the cooperative's request |
| Stimulus | Burst of event registrations and concurrent queries of multiple lots | Incorporate a new external system (for example, a customer ERP with its own format) |
| Artifact | Event registration and query services | Integration layer |
| Environment | Harvest high season, normal operation | Development time, platform in production |
| Response | Records the event and responds; returns the lot report | An adapter is added that translates the format to the internal model, without changing the external system or the core |
| Response measure | P95 of queries < 1 s with 500 concurrent queries/s; 0 lost events [ASSUMPTION] | Integration operational in <= 5 person-days; 0 core modules modified [ASSUMPTION] |

### 4.3 Attributes considered and not chosen

- Which weighs more: performance. "I think performance is stronger here"; the two "go a bit hand in hand".
- Valid alternative: modifiability (modificabilidad), from "the platform will be strategic and must evolve frequently". If you choose it, the scenario is at development time and the measure is time or cost.
- Discarded: availability (disponibilidad), because the irregularity belongs to third-party systems.
- Performance versus scalability (escalabilidad): name only one (a useful heuristic). Performance is the choice with the book taxonomy. It would be scalability if the statement said "with 10 users it works and with 1,000 it does not", or "we go from one country to a whole region". "Scale up and down at peaks" is a common proposal and reads as scalability: "well argued, it could be so".

## 5. Chosen architectural style

**Use when**: you must pick one style, state the sacrifice, and record why each other style was discarded (you will reuse this for the ADRs and the alternative).

**Chosen: service-based architecture (arquitectura basada en servicios).**

- Fact: small operations team and "must not introduce unnecessary complexity". Introduce an assumption about the team and microservices are already eliminated; service-based fits because there are many clearly different modules. The clearly different modules are: production-cycle events, integrations (IoT, certifiers, ERP), reports and access.
- Theory: service-based is a "pragmatic" variant between SOA and microservices: small reusable services without total domain isolation, sometimes with a shared database; less complexity than microservices, reuse, moderate scalability and modularity.
- Declared assumption: team of 2 to 3 operators and a shared database with one schema per service (A-1, A-2).
- Sacrifice (say it explicitly): with a shared database there is no fault isolation and no 100 % independent deployment.

Keep the pros and cons of every option: the ADRs and the alternative architecture need them.

| Option | For, in AgroTrack | Against, in AgroTrack | Verdict |
|---|---|---|---|
| Monolith (monolito) | Minimum operational complexity | Unstable integrations live in the same process as event registration; everything scales together | Discarded |
| Modular monolith (monolito modular) | Maintainability, one deployment unit | Scales everything together; single point of failure | Second option (used as the alternative) |
| Service-based | Clearly distinct modules; moderate scalability; bounded complexity for a small team | Accidental couplings; with a shared database evolution gets harder (migrations up to date in every service); partial deployment independence; no fault isolation if the database fails | Chosen |
| SOA with ESB | Interoperability | The ESB is a point of failure and of latency; less simple | Discarded |
| Microservices (microservicios) | Scalability and independent deployment | Operational complexity, observability, distributed data, automation culture; exceeds a small team | Discarded (never propose it again as the alternative) |

## 6. Architecture Decision Records

**Use when**: you need three full ADRs that change structure and affect attributes, each with context, decision as an attribute -> category -> tactic chain, alternatives, (+) and (-).

Format: "The ADR is free. It is enough that you can say the context, what the decision is, what you did it for and the trade-off you took." Status "approved". One line of options considered ("between this, this and this, we consider this"), not a separate "discarded" ADR for each option. Decisions must be architectural: they affect "structures, components, relations" and attributes; "I will use Node.js", "I will use Strategy", "I will use Rabbit" are not valid. Technologies go in the tactics step.

### ADR-1: Put one adapter in front of each external system (integrability)

```text
Status:       Approved
Context:      Integration with IoT sensors, chambers, GPS, certifiers, ERPs and authentication
              providers; some with documented APIs, others old, with irregular availability
              and inconsistent formats.
Options:      Require a standard from the external systems | a central ESB | one adapter per
              system -> one adapter per system (elaboration).
Decision:     Integrability -> Adapt (Adaptar) -> Tailor interface.
              One adapter component per integration translates each format to the internal
              model, "without changing the implementation of either" system.
Purpose:      Reduce syntactic and semantic distance ("all that adds a lot of distance"); the
              cooperative cannot expect the customer's ERP to adapt.
(+)           The integration complexity stays outside, in an intermediary, and touches no
              system.
(-)           "Increases complexity": one interface per integration; the adapter is a new
              component and an extra point of failure.
```

Compact variant of the alternatives line: an ESB orchestrating the integration was discarded as a point of failure and latency; each service talking directly to the external system was discarded because it couples them.

### ADR-2: Message queue with workers for delay-tolerant events (performance)

```text
Status:       Approved
Context:      Harvest peaks. The statement separates events that "must be recorded
              consistently and auditably" (lot reception, certificate issuance) from sensor
              readings that "can tolerate some delay or reprocessing".
Options:      Process everything synchronously | scale instances | queue what can be deferred
              -> queue (elaboration).
Decision:     Performance -> Manage resources (Manejar / gestionar recursos) ->
              Introduce concurrency (Introducir concurrencia).
              Delay-tolerant events are queued (fire and forget) and a worker processes them on
              the other side of the queue. The queue is described "at a higher level", without
              naming RabbitMQ. Critical events keep the consistent, auditable path (they are not
              queued without guarantees) (elaboration). Messages that keep failing after retries
              go to a dead-letter queue (the "problem queue" in the diagram) and are not deleted
              (elaboration).
Purpose:      No server processes on the spot what does not need real time; the queue allows
              scheduling a retry, which fits the tolerance to reprocessing.
(+)           The system "can take it" even with an enormous number of events.
(-)           Temporal consistency: "it gave me 200, but it is not there yet".
(-)           More complexity.
(-)           The queue and the workers must be monitorable ("do not go into observability,
              but I must be able to do it": mention it, do not develop it).
```

Why Manage resources and not Control resource demand: the demand "you will not control it" (the harvest decides the volume of events). Accepted variant: Performance -> Control resource demand (Controlar la demanda) -> Prioritize events (Priorizar eventos) / Limit event response (Limitar la respuesta a eventos); it is another accepted reading ("you can prioritize the demand... queues"). A common alternative reading answers a queue this way for "data that cannot be lost". "Scale up and down at peaks" is rather scalability.

### ADR-3: Reduce coupling between services so they evolve independently (modifiability)

```text
Status:       Approved
Context:      "Must evolve frequently, incorporating new event types, validation rules,
              integrations and reports."
Options:      Abstract common services | defer binding with polymorphism | restrict
              dependencies -> restrict dependencies.
Decision:     Modifiability -> Reduce coupling (Reducir acoplamiento) ->
              Restrict dependencies (Restringir dependencias).
              Each service exposes only its interface and who may consume what is limited
              (elaboration). "For me, restrict dependencies... it must be well argued."
Purpose:      "That different areas can grow autonomously": a change in one service affects
              the rest as little as possible.
(+)           The change stays bounded.
(-)           More components in between and a more complex solution.
(-)           There may be a point of failure and, depending on the case, it may "touch
              performance".
```

Why not the alternatives: with Abstract common services (Abstraer servicios comunes) everything would sit inside one module and, if it changes, "I will affect all the components". Defer binding with polymorphism was discarded as a design decision. "Trade-offs are what a review weighs most. Very often this is what fails."

Architecture-versus-design check: the three ADRs change components and relations (adapters, queue with workers, dependency limits) and affect attributes. None is "use Node", "use Strategy" or "use Rabbit".

### Reserve ADRs (elaboration), if a different combination is requested

| Reserve ADR | Chain | Anchor in the statement | Trade-off |
|---|---|---|---|
| Gateway as the single entry point | Security (seguridad) -> Resist attacks (Resistir ataques) -> Authenticate and authorize actors (Autenticar / Autorizar actores), with the Gatekeeper pattern | Actors: external auditors, international customers, producers; "authentication providers" | Single point of failure and possible bottleneck; mitigated with compute copies |
| Audit trail | Security -> Recover from attacks (Recuperarse de ataques) -> Maintain audit trail (Mantener registro de auditoría) | "who recorded it and from which origin" | More storage and a write on every operation; technology: a log library (Winston) or an event log in the database |

Event Sourcing (event history as source of truth) is beyond what is required.

## 7. Component view (UML)

**Use when**: you must name a view and its stakeholders, draw a detailed UML component diagram coherent with the ADRs, and explain how it satisfies the attributes.

### 7.1 Which view and for whom

- View: component-and-connector (C&C) view (vista de componentes y conectores), at runtime.
- Stakeholders: architects and the development and operations team (the cooperative has a small operations team). "Here you must say which view serves you... and who are the stakeholders I imagine will consume that view"; in Views and Beyond the view includes the stakeholder, as in 4+1.
- Why C&C: it shows the queue, the workers, the instances and the communication with external systems, which is what decides performance and integrability. Established practice associates performance with "C&C and deployment".

What a reviewer checks: components with the correct symbol ("it cannot be a circle"); domain-level interfaces (not "DTO"); internal components at least one level deep; ports separating inside from outside, with the protocol stereotype (HTTP, AMQP); the queue drawn; database and external services. The view carries a lot of weight in the design.

### 7.2 Sketch

```text
«external» [Mobile app / Web]   «external» [Auditors and customers]   «external» [Authentication provider]
        | C1 «HTTPS»                    | C2 «HTTPS»                         ^ C3 «HTTPS» IIdentity
        v                               v                                    |
+-----------------------------------------------------------------------------------+
| «gatekeeper» Access Gateway: [Token validator] [Router]                           |
+--------------+-----------------------------------+--------------------------------+
               | C4 «HTTP»                         | C5 «HTTP»
               v                                   v
+------------------------------+       +------------------------------+
| «component» Events Service   |       | «component» Reports Service  |
| [Rule validator] [Publisher] |       | [Report builder]             |
+------+--------------+--------+       +---------------+--------------+
       |              | C6 «AMQP»                      | C10 «SQL» (read)
       |              v                                |
       |   ===== «message broker» =================    |
       |   ||  «queue» Event queue              ||     |
       |   ||  «queue» Problem queue (DLQ)      ||     |
       |   =================+=====================     |
       |                    | C7 «AMQP»                |
       |                    v                          |
       |   [«worker» Event processor: Consumer, Retries]
       | C8 «SQL»           | C9 «SQL»                 |
       v (critical)         v                          v
+-----------------------------------------------------------------------------------+
| «database» Events and history DB (RDBMS)                                          |
+-----------------------------------------------------------------------------------+

+-----------------------------------------------------------------------------------+
| «component» Integrations: [IoT adapter «adapter»] [Certifiers adapter «adapter»]   |
|                           [ERP adapter «adapter»]                                 |
+-------^------------------------^--------------------------^-----------------------+
        | C11 «HTTPS»            | C12 «HTTPS»              | C13 «HTTPS»
«external» [Sensors, chambers, GPS]  «external» [Certifiers]  «external» [Customer ERPs]

Integrations publishes readings to the queue (C14 «AMQP») and records critical events
in the Events Service (C15 «HTTP»).
```

### 7.3 Connectors

| # | From -> to | Interface (domain name) | Port protocol |
|---|---|---|---|
| C1, C2 | Mobile app / Web and Auditors and customers -> Gateway | IPlatformAccess | «HTTPS» |
| C3 | Gateway -> Authentication provider (external) | IIdentity (required) | «HTTPS» |
| C4 | Gateway -> Events Service | IEventRegistration | «HTTP» |
| C5 | Gateway -> Reports Service | ILotQuery | «HTTP» |
| C6 | Events Service (Publisher) -> Event queue | IDeferrableEvent | «AMQP» |
| C7 | Event queue -> Event processor | IDeferrableEvent | «AMQP» |
| C8 | Events Service -> DB (critical, consistent and auditable events) | ILotHistory | «SQL» |
| C9 | Event processor -> DB (deferred events) | ILotHistory | «SQL» |
| C10 | Reports Service -> DB (read) | ILotHistory | «SQL» |
| C11-C13 | Sensors/chambers/GPS, certifiers, ERP <-> Integrations adapters | ISensors, ICertification, ICustomerERP (provided by the externals) | «HTTPS» [ASSUMPTION] |
| C14 | Integrations -> Event queue (readings) | IDeferrableEvent | «AMQP» |
| C15 | Integrations -> Events Service (critical events, e.g. certificates) | IEventRegistration | «HTTP» |

### 7.4 Components

| Component (UML symbol + stereotype) | Internals (1 level) | Provided (ball) | Required (socket) |
|---|---|---|---|
| «gatekeeper» Access Gateway | Token validator, Router | IPlatformAccess | IIdentity, IEventRegistration, ILotQuery |
| «component» Events Service | Rule validator, Publisher | IEventRegistration | IDeferrableEvent, ILotHistory |
| «component» Reports Service | Report builder | ILotQuery | ILotHistory |
| «component» Integrations | IoT adapter, Certifiers adapter, ERP adapter (all «adapter») | (none inward) | ISensors, ICertification, ICustomerERP, IDeferrableEvent, IEventRegistration |
| «message broker» with «queue» Event queue and «queue» Problem queue | both queues drawn | IDeferrableEvent | (none) |
| «worker» Event processor | Consumer, Retries | (none) | IDeferrableEvent, ILotHistory |
| «database» Events and history DB | (none) | ILotHistory | (none) |

Legend (in a corner of the sheet): ball = provided interface; socket = required interface; small square on the border = port, with the protocol in the stereotype; «external» = system outside the team's control; «queue» = drawn queue. Intermittent mobile connectivity is declared as a client-side assumption and not detailed.

### 7.5 How the diagram satisfies the attributes

- Performance: the event queue and the processor absorb harvest peaks (ADR-2); critical events take the direct, consistent path; reports read without competing with the mass writes.
- Integrability: the three «adapter» components isolate third-party formats and failures; the internal model does not change when an external system changes (ADR-1).
- Modifiability: each service exposes only its domain interface and is called through it (ADR-3); adding an integration or an event type affects one component.

Coherence check: everything the ADRs and tactics mention is drawn (adapters, queue with its DLQ, workers, gateway, database, externals).

## 8. Tactics and technologies

**Use when**: you must state three tactics as attribute -> category -> tactic -> how it improves this case -> technology, with the technology last.

They may repeat the ADR tactics or be others, and may belong to attributes different from the two dominant ones. "When they ask for tactics, be brief." "Which tactics? The book's, the ones in the little tree. And then: what technology? Those are technologies."

| # | Attribute | Category | Tactic | How it improves AgroTrack | Technology |
|---|---|---|---|---|---|
| 1 | Security (the reference example) | Resist attacks | Authenticate actors (and authorize actors), implemented with the Gatekeeper pattern | Many external actors (auditors, producers, logistics, customers) and authentication providers: the gateway "takes the credentials as the entry door and controls access to the internal services" | JWT, OpenID Connect (identity) or OAuth (authorization) |
| 2 | Performance | Manage resources | Introduce concurrency (queue + workers) | Delay-tolerant events are processed apart and no server processes them on the spot | RabbitMQ, or Bull on Redis |
| 3 | Integrability | Adapt | Tailor interface | Validates, cleans and translates IoT and ERP formats without touching those systems; reduces syntactic and semantic distance | REST adapters with schema validation (for example zod) |

Variants to cover more ground:

- Modifiability -> Reduce coupling -> Restrict dependencies.
- Availability -> Recover from faults -> Retry: the queue allows configuring retries; retry is availability, not performance.
- Security -> Recover from attacks -> Maintain audit trail (Winston).
- Gatekeeper is not a tactic but a pattern; JWT is not a tactic but a tool.

## 9. Alternative architecture and trade-offs

**Use when**: you must propose a different, coherent architecture and compare it per dominant attribute.

**Alternative: modular monolith.**

- Condition: different from the chosen one and coherent. "It does not say: a totally opposite one... Neither better nor worse." "You can go one step down and make a single modular... Perfect."
- Not microservices: "we do not contradict that I must not go to microservices"; having discarded them when choosing the style, proposing them now contradicts your own argument. "It cannot be what you just left."
- Second option and the one you would never pick: second = modular monolith; never = microservices (small team, unnecessary complexity) (elaboration).

| Attribute | Modular monolith versus service-based |
|---|---|
| Performance | Modules scale together ("they all go together"): to absorb the harvest you must replicate the whole process. The queue and the worker can stay as internal pieces. Gains latency: internal calls are in-process. |
| Integrability | The adapters stay as internal modules. Loses: each new or changed integration forces redeploying everything, and a faulty adapter shares the process with the rest (this impacts availability: name it as such). |
| Modifiability and complexity | Better maintainability than the monolith and simpler to operate for a small team; the single deployment affects everyone. |

## 10. Review notes, checklist and common mistakes

**Use when**: you have a draft design for this case and want to review it against what a senior reviewer checks.

### 10.1 Summary of the reference solution

Dominant attributes: performance + integrability. Style: service-based (no microservices). ADR-1 tailor interface; ADR-2 queue with workers; ADR-3 restrict dependencies. View: C&C components with interfaces, ports, queue and workers. Tactics: security with Gatekeeper + JWT/OIDC, plus the ADR tactics. Alternative: modular monolith.

### 10.2 Design-review checklist for this case

| Step | What is expected |
|---|---|
| Dominant attributes | Two attributes, each with a quote from the statement, theoretical antecedent and conclusion; a scenario or at least a measure with a range; name one attribute between performance and scalability; do not justify availability with third-party outages; "brief and precise" |
| Style | Choose freely; declare a team assumption; keep pros and cons for the ADRs and the alternative |
| ADRs | Three architecture (not design) decisions with context, decision (attribute -> category -> tactic), purpose and a real trade-off; status approved; one line of options considered; no federated authentication unrelated to the case |
| View | Named view with its stakeholders; component symbol; domain interfaces; internal components; ports with protocol; queue drawn; database and externals; explanation of how it covers the attributes; coherence with everything written before |
| Tactics | Book tactic, with attribute and category; technology last; short answer; "do not confuse tactic with tool" |
| Alternative | Different from the chosen one and from the discarded ones, with trade-offs measured against the dominant attributes |
| Form | Use the whole time box; separate the answers; declare assumptions; "do not trust" patterns copied from earlier solutions |

### 10.3 Common mistakes in this case

| Mistake | Why it costs | Do instead |
|---|---|---|
| Answering "RabbitMQ", "Bull" or "JWT" where a tactic is asked | "What you must not do, please, is answer RabbitMQ" | Attribute -> category -> tactic, technology at the end |
| Calling Gatekeeper a tactic | "It is a pattern, but the tactic would be authentication" | Authenticate actors, implemented with Gatekeeper |
| Choosing availability because externals have "irregular availability" | Third parties are outside your control | Use performance + integrability (or modifiability) |
| Justifying service-based with "fault isolation" or "independent deployment" | With a shared database it gives neither | Justify with clearly distinct modules, moderate scalability, bounded complexity |
| Proposing microservices as the alternative after discarding them | Contradicts your own style argument | Modular monolith |
| ADR without (-) | "Happy little story"; trade-offs are what a review weighs most | At least one real (-) per ADR |
| UML with circles, no interfaces, no ports, queue not drawn | The view weighs as much as a whole step | Use the component checklist in section 7.1 |
| Diagram that does not show the DLQ or workers named in ADR-2 | Incoherence between steps | Everything named is drawn, everything drawn has a decision |
| Adding a "federated identity" ADR not anchored in the statement | It does not count as a decision of this case | Tie security to "authentication providers" and the external actors |

### 10.4 What-if questions (self-check)

1. **The statement adds "the cooperative has a 30-person platform team with CI/CD and observability experience". What changes in the style, the alternative and ADR-3?**
   The constraint that ruled out microservices disappears: automation culture, CI/CD and observability are exactly what they require. Choose microservices (scalability and per-service deployment, own database) with their (-): operational complexity, distributed data, costlier communication. The alternative can no longer be microservices; it becomes service-based (less complexity, but shared database, accidental couplings, no fault isolation). In ADR-3 the (-) becomes eventual consistency between databases (elaboration).

2. **Rewrite ADR-2 with the Control resource demand variant. What changes?**
   Chain: Performance -> Control resource demand -> Prioritize events / Limit event response. Decision: the server stores the minimum, queues and answers "received" (fire and forget), and critical events (lot reception, certificate) are prioritized over sensor readings. The trade-off is still temporal consistency, plus a new one: you must define priority criteria, and a misclassification degrades the service.

3. **Your view draws a queue that no ADR mentions, and ADR-2 talks about workers the diagram does not show. What does a review flag?**
   Incoherence: what is named must be visible ("show me the component... it must be reflected"), and what is drawn must have its decision ("if there is a queue, there is a queue and workers"). Add the ADR or tactic that justifies the queue, or draw the workers, with «AMQP» on the ports.

### 10.5 Compact write-up reference

The same solution written by hand fits in about 1,060 words plus the diagram: dominant attributes ~160, style ~120, three ADRs ~390 (~130 each), view text ~150, tactics ~90, alternative ~145 [ASSUMPTION: sizes are an estimate]. See [practice-method.md](practice-method.md) for the time box.
