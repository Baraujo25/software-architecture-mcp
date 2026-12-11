# Step-by-Step Walkthrough

The full method, one step at a time. Each step lists its **inputs**, the **actions** to take, the **output** it must produce, a **done when** check, and a worked illustration on the same running system (Agrotrack, an agricultural traceability platform), so you can watch one design evolve from requirements to review.

The complete Agrotrack solution, together with two more solved systems, is in [architecture-case-studies](skill-architecture-case-studies://SKILL.md).

---

## The Running Example: Agrotrack

**Use when**: You want to follow the walkthrough against concrete requirements.

AgroTrack, a technology cooperative in the agro-industrial sector, wants a new platform to monitor and manage the traceability of agricultural products from the field to distribution centres. Key facts from the requirements:

- Information today is scattered (spreadsheets, local systems, non-integrated mobile apps). This causes errors, duplicated data and trouble rebuilding a lot's history when a client, auditor or health authority asks.
- The platform records production-cycle events: sowing, fertiliser application, sanitary controls, harvest, storage, transport, plant reception and dispatch.
- Users: rural producers, agronomists, logistics operators, plant staff, external auditors, cooperative administrators.
- Many producers have **limited or intermittent connectivity**; some operations must be recorded offline on mobile and synchronised later without serious inconsistencies or data loss.
- In harvest season **"hundreds of producers could upload information in short time windows, and reception plants could simultaneously query the state of multiple lots"**. Some international clients need traceability reports almost in real time before approving a purchase.
- It must **integrate with external systems**: IoT temperature and humidity sensors, vehicle geolocation, certification services, client ERPs and **authentication providers**. Some are reliable with documented APIs; **others are old, have irregular availability or inconsistent data formats**.
- The cooperative **has no large operations team**, so the solution **must not introduce unnecessary complexity**. Yet the platform is strategic and **"must evolve frequently"**, adding new event types, validation rules, integrations and reports.
- Not all data is treated equally: some events (lot reception at the plant, certificate issuance) **must be recorded consistently and auditably**; others (periodic sensor readings) **can tolerate some delay or reprocessing**. A complete history per lot is required: what happened, when, who recorded it and from where.

---

## Step 0 - Ground Yourself in the Vocabulary

**Use when**: Before reading any requirements, so you classify each sentence correctly.

**Inputs**: none.

**Actions**
1. Keep these three categories separate:

| | Functional requirements | Quality attributes | Constraints |
|---|---|---|---|
| Define | What the system must do | How well it does it | Imposed facts |
| Compliance | Boolean, met or not | By degree, measurable | Must be accepted |
| Effect on architecture | Assign responsibilities (pure design: SOLID, design patterns) | Define the structure; achieved through tactics and styles | Leave no freedom of decision |

2. Remember the definition: **architecture is the set of structures needed to reason about the system, made of elements, relations and properties.** Structures are defined before the code and communicated through views.
3. Remember that the architect is a **role**: a generalist who works at an abstract level, does not go down to language or classes, and whose authority comes from how well they argue.

**Output**: a mental filter for reading requirements.

**Done when**: you can say why "a registered user can log in with email and password" is a functional requirement, while "how secure is that? how do we stop someone else accessing the account?" points to a quality attribute.

Deep dive: [architecture-and-architect.md](skill-architecture-fundamentals://references/architecture-and-architect.md), [decisions-and-tradeoffs.md](skill-architecture-fundamentals://references/decisions-and-tradeoffs.md).

---

## Step 1 - Read the Requirements Actively

**Use when**: You receive a requirements document, a problem statement or a client brief.

**Inputs**: the requirements text, and what you are asked to deliver.

**Actions**
1. **Read what is being asked first.** Know what you must deliver (attributes, style, decisions, a view, tactics, an alternative) before reading the text, so you read with purpose.
2. **Underline clue phrases** and label each in the margin:
   - **A**: points to a quality attribute
   - **R**: a constraint (restriction)
   - **ADR**: hints at an architecture decision
   - **T**: hints at a tactic
3. **Write the assumptions** for anything the text leaves open (volume, SLA, team size). Mark invented numbers as [ASSUMPTION]. Stated assumptions make the design reviewable; missing ones lose credibility.
4. Not every sentence points to an attribute. Keep only what clearly does (for example, intermittent mobile connectivity does not clearly point to one of the core attributes).

**Output**: a labelled requirements text and a numbered list of assumptions.

**Agrotrack illustration**

| Phrase | Label | Why |
|---|---|---|
| "hundreds of producers ... short time windows", "plants query simultaneously" | A | Concurrent peaks point to performance |
| IoT, ERP, certification, auth providers; "inconsistent data formats" | A, T | Integrability; hints at the Tailor interface tactic |
| "must evolve frequently" | A | Modifiability |
| "no large operations team", "no unnecessary complexity" | R | Constraint that rules out heavy styles |
| Consistent/auditable events vs delay-tolerant readings | ADR, T | Hints at splitting the critical path from a deferred queue |
| "authentication providers", external auditors and clients | T | Security: authenticate actors |
| Third-party systems with "irregular availability" | (not A) | Third-party outages do not justify availability as a top attribute |

Assumptions: operations team of 2 to 3 people [ASSUMPTION]; a shared database with one schema per service [ASSUMPTION].

**Done when**: every important sentence carries a label, and every open number is an explicit assumption.

---

## Step 2 - Identify the Dominant Quality Attributes

**Use when**: You must decide which non-functional attributes drive the architecture.

**Inputs**: labelled requirements, assumptions.

**Actions**
1. Use the **phrase -> attribute** map to assign an attribute to each "A" label:

| The requirements say... | Attribute | Nuance |
|---|---|---|
| Peaks or delays, concurrent queries, "fast response" | Performance | Concurrent peaks are performance in the book's taxonomy |
| Change of scale, "don't oversize", 10 to 1,000 users | Scalability | Name one: performance or scalability, not both |
| "Evolve frequently", a change breaks another module, slow risky changes | Modifiability | |
| Many external systems, heterogeneous formats, new providers | Integrability | |
| Our own outages | Availability | Third-party outages "are harder to justify" |
| Downtime from deployment, manual deploys, reverting everything | Deployability | Planned downtime is not availability |
| Env variables or flags enabling code in production | Deployability (feature toggle) | |
| Mocks, sandbox, simulated clock | Testability | |
| Sensitive data, many actors, who accesses | Security | |

2. **Keep one or two "top" attributes.** Attributes compete ("short blankets"); there are always one or two that matter most. Do not list every attribute you can think of.
3. **Justify each one with fact -> theory -> conclusion** (see [argumentation-method.md](argumentation-method.md)).
4. **Write a 6-part scenario** for each: source, stimulus, artifact, environment, response, response measure.
   - Environment and measure go together: at development time measure in time or cost (hours, person-days); at runtime measure latency or throughput.
   - The measure is "related to who it affects" and has **a range**, even if the requirements give no number (mark it [ASSUMPTION]).
   - Do not mix attributes inside a scenario ("the provider stays available" is availability, and about something you do not control).
5. Optionally, list in one line the attributes you considered and rejected, and why.

**Output**: one or two attributes, each with a fact, theory, conclusion and a 6-part scenario.

**Agrotrack illustration**

*Performance*
- **Fact**: "hundreds of producers could upload information in short time windows" and plants "simultaneously query the state of multiple lots".
- **Theory**: performance is the percentage of requests completed within X time; concurrent peaks are performance.
- **Conclusion**: performance dominates. The architecture must manage resources and concurrency at harvest time.
- **Scenario** [ASSUMPTION for the numbers]:

| Part | Value |
|---|---|
| Source | Plants and operators |
| Stimulus | Burst of events and queries |
| Artifact | Registration and query services |
| Environment | High (harvest) season |
| Response | Records the events and answers the queries |
| Measure | P95 < 1 s at 500 queries/s, 0 events lost |

*Integrability*
- **Fact**: the platform integrates with "IoT temperature and humidity sensors", and other systems have "inconsistent data formats".
- **Theory**: integrability is minimising the syntactic and semantic distance between separately developed components.
- **Conclusion**: we must adapt to each external system, because they will not adapt to us.
- **Scenario** [ASSUMPTION]: the team adds a new client ERP, at development time, through an adapter, in at most 5 person-days and without modifying the core.

*Considered and rejected*: modifiability ("must evolve frequently") is a valid alternative choice. Availability is hard to justify because the irregular availability belongs to third parties.

**Done when**: each attribute has a quote from the requirements, a theory link, a conclusion and a scenario with a ranged measure.

Deep dive: [attributes-and-scenarios.md](skill-architecture-quality-attributes://references/attributes-and-scenarios.md), plus one file per attribute in [architecture-quality-attributes](skill-architecture-quality-attributes://SKILL.md).

---

## Step 3 - Choose an Architectural Style

**Use when**: The dominant attributes are fixed and you must pick the overall structure.

**Inputs**: dominant attributes and scenarios, constraints, assumptions.

**Actions**
1. **Attributes first**: which styles favour them (see the table in [styles.md](skill-architecture-styles-patterns://references/styles.md)).
2. **Constraints next**: team size, operational capacity, "no unnecessary complexity", technology impositions.
3. **Compare** the five styles (monolith, modular monolith, SOA with ESB, microservices, service-based) against the attributes. There is no winner, only "favours / does not favour".
4. **Choose and justify** with fact -> theory -> conclusion.
5. **Say what you sacrifice** with the chosen style.
6. **Write down why you discard each other style.** You will reuse these reasons in the ADRs (Step 5) and in the alternative (Step 8).

Key facts to avoid mistakes:
- **Modular monolith**: one deployment unit with modules and internal interfaces.
- **Service-based**: partially independent services, often sharing a database. **No fault isolation and no 100% independent deploy** when the database is shared.
- **SOA**: reusable services over an ESB. Favours interoperability; the ESB is a single point of failure and adds latency.
- **Microservices**: own deployment and own database per service. Requires CI/CD and observability.
- A **layer** is code; a **tier** is physical.

**Output**: chosen style, its pros and cons, discarded styles with reasons.

**Agrotrack illustration**
- **Chosen**: service-based. The cooperative "has no large operations team" and the solution "must not introduce unnecessary complexity". Modules are clearly distinct (production events, integrations, reports, access). Service-based is a pragmatic middle ground between SOA and microservices: less complexity, moderate scalability and modularity.
- **Discarded**: microservices, because their operational complexity exceeds the team; monolith, because the unstable integrations would live in the same process as event registration.
- **Accepted cost**: with a shared database there is no fault isolation and no fully independent deploy.

**Done when**: one style is chosen with its cost stated, and every other style has a one-line discard reason.

---

## Step 4 - Select Tactics from the Attribute Trees

**Use when**: You know the attributes and the style and must decide *how* to achieve each attribute.

**Inputs**: dominant attributes and scenarios, style, "T" labels from Step 1.

**Actions**
1. For each dominant attribute, open its **tactic tree** (attribute -> category -> tactic). The categories "are not there for aesthetics, they are there for semantics": they tell you which way to go.
2. **Pick the category** that addresses the stimulus of the scenario (for example, for a performance peak: control the demand, or manage the resources?).
3. **Pick the tactic** inside it that fits the case. You do not apply every tactic; choose by the case and its trade-offs.
4. Write each choice as a full chain, with a sentence on how it improves *this* system:

```
<Attribute> -> <Category> (-> <Subcategory>) -> <Tactic>: <how it improves the case>
```

5. Do not stop at the dominant attributes: a supporting tactic for another attribute the requirements push (for example, security for external actors) is valid.
6. One mechanism can realise tactics of several attributes. PM2 cluster is *multiple copies of computations* (performance) and *active redundancy* (availability).

**Output**: three or more tactic chains, each tied to a fact.

**Agrotrack illustration**

| Attribute | Category | Tactic | How it improves Agrotrack |
|---|---|---|---|
| Performance | Manage resources (Manejar / gestionar recursos) | Introduce concurrency (Introducir concurrencia) | Deferrable events are processed separately and in parallel and do not block registration |
| Integrability | Adapt (Adaptar) | Tailor interface | Translates and validates IoT and ERP formats without touching those systems |
| Modifiability | Reduce coupling (Reducir acoplamiento) | Restrict dependencies (Restringir dependencias) | A change in one service affects the rest as little as possible |
| Security | Resist attacks (Resistir ataques) | Authenticate and authorize actors | Auditors, producers and clients enter through one gateway that controls access |

**Done when**: every chain has three levels (attribute, category, tactic) and a case-specific sentence. No technology has been named yet.

Deep dive: [tactics-overview.md](skill-architecture-quality-attributes://references/tactics-overview.md).

---

## Step 5 - Record the Significant Decisions as ADRs

**Use when**: You must document the decisions that shape the architecture.

**Inputs**: tactic chains, chosen style and its discarded alternatives.

**Actions**
1. Select about **three significant decisions**. Each comes from a dominant attribute's tactic and from the style, and is tied to a fact of the requirements.
2. Check each one is **architectural**: it changes structures, components or relations, and therefore attributes. "Use Node.js", "use Strategy" and "use Rabbit" are design or tool decisions and do not qualify. A decision unrelated to the chosen attributes (for example federated authentication when nothing calls for it) does not belong either.
3. Fill the template:

```
ADR-N · <verb + architecture decision>
Status: approved
Context: <phrase from the requirements that forces the decision>
Decision: <Attribute> -> <Category> -> <Tactic>: <what changes in components and relations>
Purpose: <what it is for, tied to the case>
Alternatives considered: between <A>, <B> and <C>, we choose <X> because <one line>
Consequences:
  (+) <gain on the attribute, tied to the case>
  (-) <real cost>
```

4. **Never omit the (-).** Typical costs: Tailor interface adds a new component and a point of failure; a queue brings temporal consistency issues and monitoring; reducing coupling adds complexity and can hurt performance.
5. Keep the technology out of the ADR. "Message queue" is the decision; RabbitMQ belongs in Step 6.

**Output**: about three ADRs.

**Agrotrack illustration (ADR-2)**

```
ADR-2 · Take delay-tolerant events off the critical path with a message queue and workers
Status: approved
Context: the requirements separate events that "must be recorded consistently and
  auditably" (lot reception, certificate issuance) from sensor readings that "can
  tolerate some delay or reprocessing".
Decision: Performance -> Manage resources -> Introduce concurrency: deferrable events
  are queued and several workers process them; critical events keep a direct,
  consistent and auditable path. Messages that fail after retries go to a
  problem (dead letter) queue.
Purpose: no server processes immediately what does not need real time; the volume
  set by the harvest is absorbed.
Alternatives considered: process everything inline, scale the whole service, or
  queue only what can be deferred; we queue the deferrable because the harvest sets
  the volume and none of it needs real time.
Consequences:
  (+) The system handles an enormous number of events.
  (-) Temporal consistency: the call returns OK but the data is not there yet.
  (-) More complexity; the queue and the workers must be monitored.
```

The other two: ADR-1, one adapter per external system (Integrability -> Adapt -> Tailor interface), and ADR-3, restrict dependencies between services (Modifiability -> Reduce coupling -> Restrict dependencies). Both are written out in full in [adr-examples.md](skill-architecture-decision-records://references/adr-examples.md).

**Done when**: each ADR is architectural, follows the template, names alternatives in one line and has a real (-).

---

## Step 6 - Map Tactics to Patterns and Technologies

**Use when**: The tactics are decided and you need concrete implementations.

**Inputs**: tactic chains and ADRs.

**Actions**
1. For each tactic, name the **pattern** that applies it (if any) and then the **technology**.
2. Keep the levels distinct:

| Level | What it is | Examples |
|---|---|---|
| Style | Family of architectures (most general) | Monolith, modular monolith, service-based, SOA, microservices |
| Pattern | Recipe that applies one or more tactics; may touch several attributes | Gatekeeper, Pub/Sub, CQRS, Circuit Breaker, ESB, federated identity, Layers, Pipes and Filters |
| Tactic | Specific way to favour one attribute within a category | Introduce concurrency, defer binding, ping/echo |
| Technology | How it is implemented; the last link | RabbitMQ, Bull, Redis, PM2, NGINX, JWT, OAuth, OIDC, Docker |

3. Common mappings: a cache (Redis) implements *multiple copies of data*; a queue (RabbitMQ, Bull) implements *introduce concurrency*, or *limit event response* if it is fire-and-forget; a webhook is also *introduce concurrency*; PM2 cluster and NGINX implement *multiple copies of computations*; JWT is a tool for *authorize actors*; OIDC for *authenticate actors*; Docker for deployability (*package dependencies*); K6 measures performance and is not a tactic.
4. State the conditions each technology needs: PM2 cluster requires stateless services and does not autoscale; a Redis cache needs a TTL against stale data and a clear statement of what is cached.

**Output**: an attribute -> category -> tactic -> pattern -> technology table.

**Agrotrack illustration**

| Attribute | Category -> Tactic | Pattern | Technology |
|---|---|---|---|
| Security | Resist attacks -> Authenticate and authorize actors | Gatekeeper | JWT, OpenID Connect |
| Performance | Manage resources -> Introduce concurrency | Producer / competing consumers on a queue | RabbitMQ, or Bull on Redis |
| Integrability | Adapt -> Tailor interface | Adapter | REST adapters with schema validation (zod) |

**Done when**: every technology sits at the end of a chain, and none appears where a tactic is expected.

Deep dive: [technologies.md](skill-architecture-styles-patterns://references/technologies.md), [patterns.md](skill-architecture-styles-patterns://references/patterns.md).

---

## Step 7 - Document a View (UML Component Diagram)

**Use when**: You must communicate the architecture to a stakeholder.

**Inputs**: style, ADRs, tactics and technologies.

**Actions**
1. **Choose the view by attribute and stakeholder.** Modifiability calls for module views (uses, layers); performance for C&C and deployment; availability for C&C and allocation; security for deployment (and possibly C&C); integrability for C&C. No single view shows everything.
2. **Name the view and its stakeholders** (Views and Beyond: a view includes who it is for).
3. **Draw the UML component diagram** with correct notation:
   - Component symbol plus stereotype (for example «gatekeeper», «worker», «tailor»).
   - At least one level of **internal components**.
   - **Interfaces with domain names**: a circle (lollipop) is a provided interface, a semicircle (socket) a required one.
   - **Ports** on the component boundary carrying the **protocol in a stereotype** («HTTPS», «HTTP», «AMQP», «SQL», «TCP»). A UML port is not an OS port (8080, 5672).
   - Database, queue (and dead letter queue), cache, balancer, drawn explicitly.
   - External systems with an «external» stereotype.
4. **Check coherence**: everything named in the style, the ADRs and the tactics (queue, balancer, cache, adapter, gatekeeper) appears in the drawing.
5. **Explain** in one sentence per attribute how the diagram satisfies it.
6. Do not use sequence or class diagrams for this.

**Output**: named view, stakeholders, UML diagram, one explanation sentence per attribute.

**Agrotrack illustration**
- **View**: component-and-connector (runtime). **Stakeholders**: architects and the development and operations team.
- **Components**: Access gateway «gatekeeper», Events service, Reports service, Integrations with three «tailor» adapters, Event processor «worker», each with one level of internal components.
- **Interfaces**: IEventRegistration (IRegistroEvento), ILotQuery (IConsultaLote), IDeferrableEvent (IEventoDiferible), ILotHistory (IHistorialLote), IIdentity (IIdentidad).
- **Ports**: «HTTPS», «HTTP», «AMQP», «SQL».
- **Infrastructure**: message broker with the event queue and the problem (dead letter) queue; events and history database.
- **Externals**: mobile and web app, auditors and clients, authentication provider, sensors, certification services, ERP.
- **How it satisfies the attributes**: the queue and the processor absorb the peaks (performance); the «tailor» adapters isolate third-party formats (integrability).

```
[Mobile/Web «external»] --HTTPS--> (IEventRegistration, ILotQuery) [Access Gateway «gatekeeper»] --> [Auth provider «external»] (IIdentity)
[Access Gateway] --HTTP--> [Events service] --SQL--> [(Events & history DB)]
[Events service] --AMQP--> [[Broker: event queue | dead letter queue]] --AMQP--> [Event processor «worker»] --SQL--> [(DB)]
[Access Gateway] --HTTP--> [Reports service] --SQL--> [(DB)]
[Integrations: IoT adapter «tailor» | ERP adapter «tailor» | Certification adapter «tailor»] --> [Sensors / ERP / Certifiers «external»]
[Integrations] --AMQP--> [Broker]  (IDeferrableEvent)
```

**Done when**: the view is named, stakeholders are stated, the notation is complete, it is coherent with the ADRs and tactics, and each attribute has an explanation sentence.

Deep dive: [uml-component-diagram.md](skill-architecture-views-uml://references/uml-component-diagram.md), [structures-and-views.md](skill-architecture-views-uml://references/structures-and-views.md).

---

## Step 8 - Evaluate an Alternative Architecture

**Use when**: You must show the design was a choice, not a default, or prepare a fallback.

**Inputs**: dominant attributes, chosen style, discarded styles.

**Actions**
1. Pick a style that is **different from the chosen one** and **not one you discarded** in Step 3. If you discarded microservices for team size, they cannot come back as the alternative.
2. Justify it with fact -> theory -> conclusion.
3. State the **trade-offs per dominant attribute**, comparing it with the chosen style. You need neither the best style nor the opposite one, only a coherent one.

**Output**: an alternative style with trade-offs per attribute.

**Agrotrack illustration**: modular monolith.
- **Fact**: the cooperative "has no large operations team" and wants to avoid "unnecessary complexity".
- **Theory**: a modular monolith is one deployment unit with separated internal modules; simpler to operate and more maintainable than a plain monolith.
- **Trade-offs versus service-based**:
  - *Performance*: modules scale together, so absorbing the harvest means replicating the whole process; the queue and worker can remain as internal pieces, and in-process calls lower latency.
  - *Integrability*: adapters become internal modules, but each new integration forces redeploying everything, and a faulty adapter shares a process with everything else (which also hurts availability).
  - *Modifiability*: the single deployment affects all modules.

**Done when**: the alternative is distinct, coherent with Step 3, and each dominant attribute has a stated trade-off.

---

## Step 9 - Review the Design

**Use when**: Before handing over or presenting the architecture.

**Inputs**: everything produced so far.

**Actions**: run [review-checklist.md](review-checklist.md) item by item, reviewing the diagram first because it is the most error-prone, then scan [pitfalls.md](pitfalls.md).

**Output**: a design where attributes, style, ADRs, tactics, view and alternative all tell the same story.

**Done when**: every checklist item passes or carries a stated assumption.
