# Quality Attributes and Quality Scenarios

This reference covers the first design step, "Identify dominant quality attributes + scenarios": what a quality attribute is (and is not), the attribute catalog, the 6-part quality scenario, and the method to pick the one or two attributes that will drive the whole architecture.
Every later step (style, ADRs, views, tactics, alternatives) is justified against the attributes chosen here, so get this step right first.
For the tactics of each attribute see [performance.md](performance.md), [availability.md](availability.md), [modifiability.md](modifiability.md) and the sibling files listed in [tactics-overview.md](tactics-overview.md).

## 1. Quality attribute vs functional requirement vs constraint

**Use when**: you are reading a requirements text and need to classify each statement before designing.

### 1.1 What a quality attribute is

- **Formal definition** (SAP 3rd ed., also the most common reading): a quality attribute (atributo de calidad) is a **measurable or testable property of a system that is used to indicate how well the system satisfies the needs of its stakeholders** (interesados).
- **Operational definition**: a measurable characteristic of the software. The mindset shift is from "I write code and it works" to "if it works for me, it has to work for everyone".
- **Why it matters**: functionality says *what* the system does; attributes say *how well* it does it. Almost any architecture can implement any functionality, but not every architecture achieves high availability or high performance. That is why quality attributes, not functions, determine the architecture.
- **When they are visible**:
  - At runtime: availability, performance, usability.
  - At development time: modifiability, testability, portability, deployability.
- **Not all weigh the same and they conflict** ("short blanket", sábanas cortas: covering one side uncovers another). There will always be one or two that are "the top ones".

### 1.2 Functional requirement vs quality attribute

| | Functional requirements (requisitos funcionales) | Quality attributes |
|---|---|---|
| What they define | What the system must do | How well it does it |
| Compliance | Boolean: "there is no middle point" | By degree, measurable |
| Relation to architecture | Do not determine it; they determine the allocation of responsibilities (SOLID, DIP, design patterns: "pure design") | They define it; resolved with tactics and styles |

**Login example**: "As a registered user, I want to log in with my email and password" is a functional requirement (it passes or it fails). Behind it there are questions nobody writes down ("how secure is that? how do I prevent someone else from accessing the account?"): those are the quality attributes.

### 1.3 Constraint vs attribute ("runs in Chrome")

Inside non-functional requirements there are two groups:

| Group | What it is | Examples |
|---|---|---|
| Constraint (restricción) | An imposed, non-negotiable fact. Common wording: "elements that must be accepted and incorporated. They leave the architect no freedom of decision" | "Must run in Chrome", "must be in Docker", "use RabbitMQ", "migrate to the cloud" |
| Quality attribute | A capability or characteristic measured by degree | Availability, performance, modifiability |

Relation to architecture design, in one line each: functional requirements drive responsibilities; quality attributes drive structure and mechanisms; constraints leave no freedom.

## 2. Attribute catalog and relative weight

**Use when**: you need the list of candidate attributes and a quick definition of each before prioritising.

The book (SAP) lists: performance, scalability, modifiability, deployability, testability, integrability, security, availability (some sources also add energy efficiency).

| Attribute | Short definition | How it is measured |
|---|---|---|
| Performance (performance) | A given percentage of requests must complete within X time; meet a metric (e.g. 500 requests per minute) | Latency (time) and throughput (capacity); P95 |
| Scalability (escalabilidad) | Meets that performance up to a certain load and then stops meeting it; change of scale (from 10 to 1,000 users, from one country to a whole region) | Same metrics, across load levels |
| Modifiability (modificabilidad) | Reduce the cost and risk of making changes; depends on cohesion and coupling | Time or cost of a change (person-days), foreign modules touched, modules redeployed |
| Availability (disponibilidad) | Ability to deliver the agreed service within an observation time, with an SLA | Nines, MTBF/MTTR, recovery time |
| Integrability (integrabilidad) | Cost and risk of making separately developed components work together | Time or cost to integrate a new external system |
| Deployability (deployabilidad) | Putting changes into production quickly and safely (minimise downtime, roll back) | Deploy time, downtime, rollback time |
| Testability (testeabilidad) | Ease of testing (mocks, sandbox, simulated clock) | — |
| Security (seguridad) | Protection of data and access across actors | — |

**Typical relative weights**: integrability "very important", modifiability and security important, deployability "a little" (not core), testability "somewhat". Performance and availability are also central because they dominate most hands-on design exercises [ASSUMPTION: inferred].

**Performance vs scalability heuristic**: if a requirements text can be read as either, name **one**, because the step asks for exactly two attributes. They "go hand in hand a little", but with the book's taxonomy concurrent peaks are performance.

## 3. The quality scenario: 6 parts

**Use when**: you have chosen an attribute and must make it concrete and testable. Every chosen attribute needs at least one scenario.

"All quality attributes have a source, a stimulus, an artifact, a response and a measure. All of them." Well-regarded scenarios also include the environment, so always use **6 parts** (adding the environment never hurts).

### 3.1 The six parts

| Part | What it is | Question it answers |
|---|---|---|
| Source (fuente) | Who or what generates the stimulus (user, attacker, developer, external system) | Who originates it? |
| Stimulus (estímulo) | The event (request peak, failure, change request) | What happens? |
| Artifact (artefacto) | The part of the system affected | On which component? |
| Environment (entorno) | Conditions under which it happens (normal operation, peak, development, production) | When and under what conditions? |
| Response (respuesta) | What the system does | What must it do? |
| Measure (medida) | How the response is measured, **with a range** | How much, by what criterion? |

### 3.2 Template

```
Attribute: <one attribute>
Stimulus:    <the event>
Artifact:    <the affected component/service>
Environment: <normal operation | peak | development | production ...>
Response:    <what the system does, stated as an outcome of THIS attribute>
Measure:     <metric + range tied to who is affected> [ASSUMPTION if the requirements give no numbers]
```

### 3.3 Rules for writing scenarios

1. Each chosen attribute "should at least have a scenario". An attribute without a scenario is only "more or less in the right direction".
2. **Environment and measure go together**:
   - Development environment: measure in time or cost (hours, person-days).
   - Runtime environment: measure in latency or throughput.
3. The measure must be "related to who it affects" and have "some range", even if the requirements give no numbers. Mark invented numbers as [ASSUMPTION].
4. **Do not mix attributes in the response**. "The provider becomes available" is already availability, and about something you do not control; prefer "payment fully processed".
5. At architecture level the *what* matters, not the *how*: "you can configure it in NGINX, but the how does not matter". Do not tie the scenario to a tool.
6. For performance: time and, if there is volume, throughput (req/s).
7. "Present it, do not imagine it": write the scenario out explicitly, do not just say "there are peaks".

### 3.4 Worked scenarios

**Performance, EventHub (reference scenario)**

| Part | Value |
|---|---|
| Source | Users |
| Stimulus | Calls to the event query |
| Artifact | Registration module |
| Environment | Load of 1,000 requests per second |
| Response | Returns the query results |
| Measure | Maximum 500 ms for 95% of requests (P95) |

**Performance, Agrotrack** (numbers are [ASSUMPTION])

| Part | Value |
|---|---|
| Source | Field operators and international clients |
| Stimulus | Burst of event registrations plus concurrent queries over multiple lots |
| Artifact | Event registration and query service |
| Environment | Harvest high season, normal operation |
| Response | Registers the event and replies; returns the lot report |
| Measure | P95 of queries < 1 s with 500 concurrent queries/s; 0 events lost |

**Integrability, new payment provider (EventHub, after review)**

| Part | Value |
|---|---|
| Source | The business |
| Stimulus | Need to add new payment providers |
| Artifact | Payments module |
| Environment | Development |
| Response | Payment fully processed through the new provider (not "the provider becomes available") |
| Measure | Development-time measure tied to who is affected, with a range, e.g. integrate a provider in at most 2 person-days [ASSUMPTION] |

**Availability (reference example)**

| Part | Value |
|---|---|
| Source | Monitor / load balancer health check [ASSUMPTION: inferred] |
| Stimulus | An API instance stops responding |
| Artifact | API instance and load balancer [ASSUMPTION: inferred] |
| Environment | Peak hour |
| Response | The load balancer stops sending it traffic and uses another instance |
| Measure | Recovery in less than 10 seconds ("whatever you want": but put a range) |

More scenarios per attribute: [performance.md](performance.md), [availability.md](availability.md), [modifiability.md](modifiability.md).

## 4. How to pick the 1-2 dominant attributes from a requirements text

**Use when**: you have a problem statement and must decide which attributes condition the architecture most strongly.

### 4.1 Procedure

1. Read what you are asked to produce first, then read the requirements text underlining clue phrases.
2. Assign an attribute to each requirement or pain point in the text (use the table in section 5).
3. Keep one or two "top" attributes, not all of them. Everything is a trade-off.
4. Justify each one with text from the requirements using the chain **fact (requirements text) -> antecedent (theory) -> conclusion**.
5. Present the 6-part scenario for each, with a range.
6. Optional, if time allows: one line listing attributes considered and discarded, and why the text does not push them [ASSUMPTION: a useful heuristic]. Two well-justified attributes are enough; brief and precise beats long.
7. Choose what the text actually pushes. Not everything in the text points to an attribute (e.g. intermittent mobile connectivity); keep what clearly points to one.

### 4.2 Justification chain template

```
Attribute: <name>
Fact:        "<literal quote from the requirements>"
Antecedent:  <definition / theory of the attribute>
Conclusion:  <what the architecture must do: category of tactics to apply>
Scenario:    <6 parts, with range>
Cost:        <what attribute is sacrificed by favouring this one>
```

### 4.3 Boundary rules that decide close calls

| Situation | Decision |
|---|---|
| Concurrent, punctual peaks (harvest, vaccination, peak dates) | Performance (book taxonomy). It would be scalability only if the text said "with 10 users it works and with 1,000 it doesn't", or a change of scale |
| Text has both peaks and growth | Name one. Growth can go into the scenario environment |
| Outages of *our own* components | Availability |
| Outages of *third-party* systems | Does not justify availability ("harder to justify") |
| Planned downtime when deploying | Deployability, **not** availability ("Availability does NOT apply since the system downtime is planned") |
| Redeploy forced by an external change (e.g. an external API changed) | A common reading says modifiability |
| "Migrate to the cloud", "runs in Chrome" | Constraint or context, not an attribute |

## 5. Requirement phrase -> attribute mapping

**Use when**: you are underlining the requirements text and need to translate each pain point into an attribute quickly.

| The requirements say... | Attribute | Nuance |
|---|---|---|
| Peaks or delays, concurrent queries, "fast response" | Performance | Concurrent peaks = performance under the book's taxonomy |
| Growing in scale, "do not oversize", from 10 to 1,000 users | Scalability | "Do not oversize" pushes scalability or is a cost constraint depending on the case; name one |
| "Evolve frequently", a change breaks another module, slow and risky changes | Modifiability | |
| Many external systems, heterogeneous formats, new providers | Integrability | |
| Own outages (errors when confirming, one of our components goes down) | Availability | Third-party outages do not justify it |
| Downtime on deploy, manual deploy, reverting everything | Deployability (or modifiability if the cause is someone else's change) | Planned downtime is not availability |
| Environment variables or flags that enable code in production | Deployability (feature toggle) | |
| Mocks, sandbox, simulated clock | Testability | |
| Sensitive data, many actors, who can access | Security | |
| Users on mobile phones, field experience | Usability (if the text names it as a priority) | |

## 6. From the chosen attribute to its tactic tree

**Use when**: you have the attributes and need to know which branch of tactics to go down next.

Categories are not tactics: they are the intermediate "decision tree". Golden rule: **attribute -> category -> tactic, and only after that the technology**.

| Chosen attribute | Categories to choose among | Reference |
|---|---|---|
| Performance | Control resource demand (Controlar la demanda) · Manage resources (Manejar / gestionar recursos) | [performance.md](performance.md) |
| Availability | Detect faults (Detectar) · Recover from faults (Recuperarse: preparation and repair; reintroduction) · Prevent faults (Prevenir) | [availability.md](availability.md) |
| Modifiability | Increase cohesion (Aumentar cohesión) · Reduce coupling (Reducir acoplamiento) · Defer binding (Diferir enlace) | [modifiability.md](modifiability.md) |
| Integrability | Limit dependencies (Limitar dependencias) · Adapt (Adaptar) · Coordinate (Coordinar) | [integrability-interoperability.md](integrability-interoperability.md) |
| Security | Detect attacks · Resist attacks · React to attacks · Recover from attacks | [security.md](security.md) |
| Deployability (conceptual only) / Testability (sandboxing) | No developed tree in this guide | [deployability.md](deployability.md), [testability.md](testability.md) |

## 7. Worked examples

**Use when**: you want to see the selection method applied end to end on real requirements texts.

### 7.1 Agrotrack: performance and integrability

| Attribute | Fact (requirements) | Antecedent (theory) | Conclusion |
|---|---|---|---|
| Performance | "hundreds of producers could upload information in reduced time windows, and the reception plants could simultaneously query the status of multiple lots"; reports "almost in real time" | Performance = % of requests completed within X time; concurrent peaks are performance, not scalability | Manage resources and introduce concurrency |
| Integrability | IoT sensors, geolocation, certifiers, client ERPs; "others are old... inconsistent data formats" | Integrability = reduce dependencies and minimise the syntactic and semantic distance between components | Adapt to each system: "you cannot expect the other to adapt" |

- Valid alternative: modifiability ("the platform will be strategic and must evolve frequently").
- Discarded: availability, because the irregular availability belongs to third-party systems.
- Performance vs scalability: "with the book's taxonomy it is performance, because it is not saying 'with 10 users it goes well and with 1,000 it doesn't'".

### 7.2 MediTurno: performance and modifiability

| Attribute | Fact (requirements) | Antecedent | Conclusion |
|---|---|---|---|
| Performance | "the system receives request peaks far above the usual"; "delays when checking availability, errors when confirming bookings and temporary locks"; confirming an appointment "requires a fast and reliable response" | Performance = percentage of requests in X time (P95). The text also has scalability signals (more clinics and users, progressive growth), which "go hand in hand" | Manage resources and control demand, separating the critical (fast) from the deferrable |
| Modifiability | "each clinic has particular rules and new commercial agreements appear"; "a change in the scheduling logic can affect the payments module"; changes are "slow and risky" | Modifiability = minimise cost and risk of change; depends on cohesion and coupling | The problem is change propagation: increase cohesion and reduce coupling |

Considered and not chosen:

- **Scalability**: the text has both signals (peaks, and growth of users and clinics, "without oversizing"). Performance is chosen because the described pains (slow queries, confirmation errors, locks at peak) are response time under concurrent load; growth goes into the scenario environment and is handled with copies of computation, and "without oversizing" limits the tactics. Choosing scalability instead is also defensible; name one.
- **Availability**: equally defensible as second attribute ("partial unavailability of some module" is an own outage), but "temporary outages of external providers" and "delays in messaging services" belong to third parties. If chosen, the scenario is "a Scheduling instance stops responding at peak and the load balancer uses another in less than 10 s", and when choosing the style you must say that service-based with a shared database does not isolate failures.
- **Deployability**: real ("revert the whole application") but conceptual in this guide; the same decision that serves modifiability covers it.
- **Integrability and security**: appear as integrations, not as a described pain.

### 7.3 Library system: one attribute per concern

| # | Fact | Attribute |
|---|---|---|
| 1 | "concurrent access... very high load, causing big delays" at "specific times and dates" | Performance (punctual peaks, not a change of scale) |
| 2 | Entities that "manage their credentials independently"; "each user must be replicated manually" | Security (authentication), with an integrability reading (cost of adding an entity) |
| 3 | When deploying new versions "it is out of service for a long period" | Deployability (not availability: the downtime is planned) |

### 7.4 TecnoLogística and PTL

- **TecnoLogística** (over 2,000 employees on personal phones, intermittent connection, small team): usability ("field user experience is one of the main priorities"), availability of access ("be able to access the system at any time despite lack of connection"), security, modifiability (maintenance effort), integrability (secondary). "Migrate to the cloud" is context or constraint, not an attribute; performance and scalability are not in the text.
- **PTL**: modifiability ("change provider"), integrability ("as decoupled as possible") and performance as a loose cap ("must not take more than 5 minutes"). Availability is not taken because the text does not talk about failures.

### 7.5 EventHub prioritisation

A priori, deployability was the attribute least likely to be a problem; performance was unanimous; the second attribute (integrability, modifiability or deployability) varies by scenario and is defended with an argument: "you always have to choose one".

### 7.6 Patterns in established practice

- Reference solutions usually give an **attribute + tactic pair**, often without a 6-part scenario and with little justification. Naming the right attribute and the book's tactic is what matters; several solutions are valid ("there are several options") and coherence with the theory is what counts. They mix "maintainability" and "modifiability".
- In cases with several problems: **one attribute per problem**, and read the "other data" of the text. Example: an environmental monitor with five problems reads as "a- performance; b- performance; c- modifiability; d- availability; e- availability"; when the text said sensor data arrives far more often than queries, the best reading was "there are several, but the best would be CQRS (take other data into account)".
- Analogy questions: cars per hour = throughput; travel time = latency or jitter.
- Classic trade-offs: modifiability vs performance (indirection, configuration); security vs performance and usability; microservices vs operational simplicity. CAP is beyond the scope of this guide.

## 8. Pitfalls

**Use when**: reviewing your attribute selection and scenarios before moving on to the style and the decisions.

- Choosing every attribute that comes to mind: keep one or two "top" ones.
- Choosing an attribute without a scenario, or without a quote from the requirements.
- Imprecision: "any imprecision starts dragging down the whole answer".
- Justifying availability with third-party outages (irregular APIs, messaging providers).
- Calling planned deploy downtime availability: it is deployability.
- Writing "performance/scalability" together, or "scale up and down at peaks" as a performance solution: name one; scaling up and down is scalability, "well argued it could be".
- Scenario with development environment and runtime measure (or vice versa): environment and measure go together.
- Scenario without a range, even if the text gives no numbers.
- Mixing attributes in the scenario response ("the provider becomes available" is availability).
- Treating a constraint as an attribute ("migrate to the cloud", "runs in Chrome"): it is not measured by degree.
- Adding attributes the text does not push: "you do not invent" (PTL without availability; TecnoLogística without performance).
- Putting a technology inside the scenario ("NGINX"): advice rather than an error, but the scenario describes the *what*.
- Confusing quality attribute with functional requirement: "log in" is functional; "how secure" is the attribute.
- Generic definitions not tied to the case: always fact -> antecedent -> conclusion (peaks, external providers, team size).
- Not naming the cost: each favoured attribute comes with what is sacrificed (e.g. modifiability wins and performance pays for indirection).
- Not declaring assumptions when volume, SLA or team numbers are missing.

## 9. Self-check

**Use when**: you want to verify you can apply this step without notes.

**Q1. Define quality attribute and differentiate it from a functional requirement.**
A measurable or testable property of a system that indicates how well it satisfies stakeholders' needs. A functional requirement says what the system does and is met or not (boolean); an attribute says how well, by degree. Attributes define the architecture; functional requirements determine the allocation of responsibilities (design).

**Q2. "As a registered user, I want to log in with email and password": functional or attribute? And "it must run in Chrome"?**
The login is functional (pass/fail); the attributes are the unwritten questions (how secure, how do I prevent someone else from accessing). "Run in Chrome" is a constraint: imposed, non-negotiable.

**Q3. "In high season, hundreds of producers upload data in short windows and plants query multiple lots at once." Performance or scalability?**
Performance. Fact: concurrent load and query peaks. Antecedent: a percentage of requests must complete within X time; with the book's taxonomy peaks are performance, and it would be scalability if the text said it works with 10 users and not with 1,000, or a change of scale. Conclusion: manage resources and introduce concurrency.

**Q4. Write the 6-part performance scenario for a medical appointment system with peaks.**

**Q5. Fix this integrability scenario: environment "development", response "the provider becomes available", measure "fast".**
Environment and measure go together: development measures time or cost (hours) tied to who is affected; "the provider becomes available" is availability over something you do not control, use "payment fully processed"; the measure needs a range (e.g. integrate a provider in <= 2 person-days [ASSUMPTION]).

**Q6. "When deploying new versions the system is out of service for a long period." Which attribute is it, and which is it not?**
Deployability. Not availability: the downtime is planned. If the cause of the redeploy is someone else's change (an external API changed), a common reading says modifiability. Blue-green and software upgrade are the same mechanism and the attribute to name is deployability. Only if the text demands deploying with no noticeable outage is availability -> software upgrade (preparation and repair) an arguable second reading, never the main one.

**Q7. Map each pain to an attribute: (a) a change in scheduling breaks payments, (b) integrating a provider with another format, (c) a deploy brings everything down and must be reverted, (d) a flag enables code in production, (e) a mock replaces the provider in tests.**
(a) Modifiability; (b) integrability; (c) deployability; (d) deployability (feature toggle); (e) testability (sandboxing).

**Q8. Why choose only one or two attributes, and what do you do with the rest?**
Because everything is a trade-off ("short blanket") and there are always one or two "top" ones. The rest are named as considered and discarded, explaining why the text does not push them.

**Q9. What is the typical measure of performance and of modifiability?**
Performance: latency with a percentile (P95) and, for volume, throughput (req/s). Modifiability (development environment): time or cost of the change (person-days), foreign modules touched, modules redeployed (numbers as [ASSUMPTION]).

**Q10. Write 6-part scenarios for modifiability and deployability in an e-commerce system, and relate the two attributes.**
Modifiability: source development team; stimulus add a new payment gateway provider; artifact Payments module; environment development; response a new adapter is implemented over the existing payment interface without touching the orders core; measure done, tested and integrated in <= 3 person-days with no regressions in other modules [ASSUMPTION]. Deployability: source DevOps team; stimulus new version of the Payments service ready; artifact Payments pipeline and production environment; environment production with live traffic; response automated deploy with rollback if the health check fails; measure deploy in < 5 min with 0 s of downtime and rollback in < 1 min [ASSUMPTION]. Relation (no established reading): highly modifiable code is of little use if putting it into production is manual and risky; conversely, small decoupled modules can be deployed separately and lower the cost and risk of rollback. Both reduce the cost and risk of change.

**Q11. Identify the trade-off per component: (a) routes with low coupling and configuration, but slow calculation; (b) very robust but rigid authentication with per-profile credentials and hacks; (c) generic integration API that degrades latency at peak.**
(a) Modifiability vs performance; modifiability guided it (low coupling and defer binding by configuration) and performance pays for indirection and parameter reading. (b) Robustness vs modifiability and integrability; side effect on usability and security (weak passwords, hacks). Architectural improvement: federated identity or gatekeeper with one credential per person, roles as authorisation (signed JWT), revoke access in one place; cost: an external point of failure. (c) Integrability/modifiability vs performance; integrability guided it and latency pays for the overhead.

**Q12. According to SAP, what four questions does the architect ask to plan modifiability, and how does modifiability relate to the definition of quality attribute?**
What can change; what is the likelihood of the change; when is the change made and who makes it; what is the cost of making it. A quality attribute is a measurable property; modifiability becomes measurable through the cost (time, effort, money) and risk of each change, and the four questions turn "I want it flexible" into an evaluable scenario (the response measure is the cost).

**Q13. A small team with 2,000 field workers on personal phones and intermittent connectivity evaluates federated identity. Impact on each attribute?**
Usability: (+) a single login with an account they already have; (-) each new login must reach the provider, worse with intermittent connectivity. Modifiability and team effort: (+) less authentication code to maintain. Security: (+) delegated to specialists, no passwords stored; (-) trust relationship with a third party and joiners/leavers to govern; long sessions mean fewer re-logins but more risk if a phone is stolen. Availability of access: (-) every new login depends on the provider and the network. Federation does not fix connectivity.

## 10. Summary in 10 lines

**Use when**: you need a one-glance refresher of this step.

1. Quality attribute = measurable or testable property indicating how well the system satisfies stakeholders; it defines the architecture.
2. Functional requirement = what it does (boolean); constraint = imposed fact ("runs in Chrome"); attribute = how well (measurable).
3. The scenario has 6 parts: source, stimulus, artifact, environment, response and measure with a range.
4. Environment and measure go together: development measures time or cost; runtime measures latency or throughput; mark numbers as [ASSUMPTION].
5. Choose one or two "top" attributes, each with fact (requirements) -> antecedent (theory) -> conclusion.
6. Concurrent peaks = performance under the book; change of scale = scalability; they "go hand in hand", name one.
7. Own outages = availability; third-party outages do not justify it; planned deploy downtime is not availability.
8. "Evolve frequently" or propagating changes = modifiability; heterogeneous external systems = integrability; flags = deployability; mocks = testability.
9. Agrotrack: performance and integrability; MediTurno: performance and modifiability; both quote the text and name the discarded attributes.
10. Costly mistakes: scenario without range, attribute without a quote, technology tied to the scenario, or attributes the text does not push.
