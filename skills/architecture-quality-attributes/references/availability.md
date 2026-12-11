# Availability

This reference covers availability (disponibilidad): the definition with SLA, fault/error/failure, how to measure it (nines, MTBF/MTTR, SLI), its scenario, the complete 26-leaf tactic tree, Circuit Breaker vs retry, and the technologies that realise the tactics (load balancer, PM2, Docker restart policy, queues with ACK and dead-letter queue).
Use it in the steps "Identify dominant quality attributes + scenarios", "Record architecture decisions (ADRs)", "Apply tactics and map to technologies" and "Evaluate an alternative architecture" when the requirements describe outages of your own components.
For deciding between availability and other attributes see [attributes-and-scenarios.md](attributes-and-scenarios.md); deployment downtime belongs to [deployability.md](deployability.md).

## 1. Definition and how it is measured

**Use when**: you must define availability precisely, measure it, or decide whether a requirement really is availability.

### 1.1 Definition

- "**The ability to deliver the agreed service within an observation time.** Full stop, nothing more."
- There must be an agreement, an **SLA**, that fixes the commitment.
- It does not mean "it will not fail": "the failure can be detected, it can be masked, it can be repaired".
- Related to reliability (time between failures) and recoverability (how long it takes to come back). Resilience is not developed in this guide.

### 1.2 Fault, error, failure

Three chained concepts; distinguishing them decides **where and when you can intervene**.

| Concept | What it is | Examples |
|---|---|---|
| Fault (defecto) | Potential cause | Broken connection, bug, wrong configuration, damaged disk |
| Error (error) | Wrong internal state | Duplicated balance, outdated replica |
| Failure (falla) | Observable failure | User sees a wrong response or cannot confirm an order (a 500) |

Example: the DB connection is lost (fault) -> the service cannot read the order (error) -> a 500 is returned (failure).

### 1.3 Measurement

- **Nines**: availability = (total time - downtime) / total time x 100.
  - 99.99% = 8.64 s per day, 4.32 min per 30 days, 52 min 33.6 s per year (0.0001 x 86,400 s = 8.64 s; 0.0001 x 525,600 min = 52.56 min).
  - Example: 4 outages of 10 minutes in a year = (525,600 - 40) / 525,600 x 100 = 99.9924%.
- **MTBF and MTTR**: MTBF (mean time between failures) is the average operating time between failures, excluding repair; MTTR (mean time to repair) is the average time to restore the service. **A = MTBF / (MTBF + MTTR)**; with 10,000 h and 1 h it gives 10,000 / 10,001 ≈ 99.99%. You will probably be given the numbers; what matters is defining the concepts.
- **SLA, SLO, SLI**: SLA is the commitment, SLO the objective, SLI the indicator used to measure. **Define the SLI before measuring**: "percentage of available minutes", which requests count as successful, which endpoints matter.
- **What counts as an outage**:
  - Case A: the API answers 200 to the health check but confirming an order fails: "that is considered an outage".
  - Case B: partial degradation (orders are confirmed, mails are not sent): a business decision.

### 1.4 When availability is (and is not) the attribute

- **Justify it with your own outages.** Third-party failures are cited with care: "availability, but we have to refer to third-party systems. It is harder to justify there." A scenario whose response was "the provider becomes available" is already availability "and about something you don't control"; the better response is "payment fully processed". In MediTurno, "partial unavailability of some module" is an own outage; "temporary outages of external providers" are third-party.
- **Planned deploy downtime is not availability.** Established practice: "Availability does NOT apply since the system downtime is planned." When the cause is the deployment itself, the attribute is deployability ("when you talk about deploy, what you try to minimise is downtime"). When the redeploy was caused by an external API change, a common reading attributes it to modifiability. Acceptable variant if argued (a less common reading): availability -> software upgrade (≈ blue-green).

## 2. Scenario template and worked scenarios

**Use when**: you have chosen availability and must write its 6-part scenario.

Availability is a runtime attribute: measure recovery time, lost items, or nines. Do not tie the scenario to a tool: "it can be configured in any balancer, in NGINX. The how does not matter; we are looking at a quality attribute, architecture level."

```
Attribute:   Availability
Stimulus:    <an instance stops responding / a process crashes mid-task>
Artifact:    <the service instance(s), balancer, queue, DB>
Environment: <peak hour / normal operation>
Response:    <detects and masks/repairs: traffic goes to another instance, message redelivered>
Measure:     <recovery < N s; 0 lost requests/orders> [ASSUMPTION]
```

**Reference scenario** (source and artifact completed by inference, [ASSUMPTION])

| Part | Value |
|---|---|
| Source | Monitor or load balancer health check [ASSUMPTION] |
| Stimulus | An API instance stops responding |
| Artifact | API instance and load balancer [ASSUMPTION] |
| Environment | Peak hour |
| Response | The balancer stops sending it traffic and uses another instance |
| Measure | Recovery in less than 10 seconds ("whatever you want", but put a range) |

Tactics that resolve it: Detect faults -> Ping/echo (or heartbeat) and Recover -> Preparation and repair -> Reconfiguration, over active redundancy (several instances behind a balancer, NGINX).

**MediTurno, if availability is chosen as second attribute** (numbers [ASSUMPTION])

| Part | Value |
|---|---|
| Source | Failure of an instance of the Scheduling service |
| Stimulus | The instance stops responding during a vaccination campaign |
| Artifact | Scheduling service and load balancer |
| Environment | Operation at peak |
| Response | The balancer removes it from rotation and the other instances serve bookings, without losing confirmations |
| Measure | Recovery in less than 10 s; 0 lost bookings |

With service-based and a shared DB there is no failure isolation: the DB is the single point of failure and must be made redundant (passive replica with state resynchronization).

**Pizzeria** (numbers [ASSUMPTION]): source a cook process that crashes; stimulus crashes mid-order without ACK; artifact queue and consumers; environment normal operation; response the broker redelivers the order to another consumer and Docker restarts the process; measure 0 lost orders and redelivery in less than 30 s.

## 3. Complete tactic tree (26 leaves)

**Use when**: you must pick and name an availability tactic in the chain attribute -> category -> (subcategory) -> tactic.

### 3.1 Tree

Three "super clear" families: detect, recover (with two subcategories) and prevent. Choosing the family is "seeing in which phase I am going to solve the availability problem". All 26 leaves appear in the book's tree: this is the best-established tree in this guide.

```
AVAILABILITY
├─ DETECT FAULTS (Detectar defectos / fallas)
│    Monitor · Ping/Echo · Heartbeat · Timestamp · Condition Monitoring
│    · Sanity Checking · Voting · Exception Detection · Self-Test
├─ RECOVER FROM FAULTS (Recuperarse de defectos / fallas)
│  ├─ PREPARATION AND REPAIR (Preparación y reparación)
│  │    Redundant Spare · Rollback · Exception Handling · Software Upgrade
│  │    · Retry · Ignore Faulty Behavior · Graceful Degradation · Reconfiguration
│  └─ REINTRODUCTION (Reintroducción)
│       Shadow · State Resynchronization · Escalating Restart · Nonstop Forwarding
└─ PREVENT FAULTS (Prevenir defectos / fallas)
     Removal from Service · Transactions · Predictive Model
     · Exception Prevention · Increase Competence Set
```

Expected depth: "it is not that you must know them all exactly, but not knowing them will limit you a lot... have a notion of the main ones of each of the three". The prevent branch is important; escalating restart and nonstop forwarding are less central.

### 3.2 Detect faults (9 leaves)

| Tactic | What it does | Example in a system | Technology | Trade-off / limit |
|---|---|---|---|---|
| Monitor | Supervises health signals against rules or thresholds and alerts | Errors and latency of the orders API go up: it alerts or removes the server | — | "Detecting and alerting is not the same as fixing... the monitor does not fix" |
| Ping/Echo | The checker asks and the component replies; measures response and time ("are you alive? a question") | Every 5 s call /ready; if it fails, stop sending it requests; light query to the DB | Health endpoint (/ready), NGINX, balancer health check | A 200 can mean "process alive and business unusable" |
| Heartbeat | The component announces "I'm still alive" | A worker consuming from queues publishes a beat every X seconds; seals/devices without fixed IP that cannot receive a ping | Health checks | Only proves the component communicates |
| Timestamp | Time marks to detect delay or disorder | Delivery event arriving 20 min late | — | Care with clocks (UTC vs local time) |
| Sanity checking | Verifies domain invariants | Stock of -3 is rejected; subtotal different from invoiced total goes to review | — | A badly defined rule rejects valid data |
| Condition monitoring | Operating conditions against thresholds | Oldest message in the queue older than 2 min; disk; high DB CPU | — | Bad thresholds give false positives |
| Voting | A third party compares results from several channels | Sensors 22, 22 and 81: 22 is chosen by majority, without averaging | — | "Everything agrees to fail" if all share the same bug |
| Exception detection | Captures an exceptional signal and decides | Postgres connection takes longer than allowed; payments SDK with invalid authentication | — | "Detecting is not solving... not sweeping under the rug" |
| Self-test | The component checks itself at start-up | Write and read a variable in Redis; validate configuration before registering in the balancer | — | A broad self-test in production adds load or side effects |

- **Ping/echo vs heartbeat**: ping/echo is "are you alive?" (a question); heartbeat is "notice: I'm still alive". Use one or the other depending on whether the component's address is known. A monolith can expose a ping/echo; each tactic does not require a separate process.
- **Voting variants**: replication, functional redundancy, analytic redundancy. The difference: "voting varies in the consequences of the mechanism failing: with replication, if there is an error all voters fail; functional redundancy protects against the previous one's fault; analytic is superior but more expensive because it uses several input forms and different implementations".

### 3.3 Recover from faults -> Preparation and repair (8 leaves)

| Tactic | What it does | Example in a system | Technology | Trade-off / limit |
|---|---|---|---|---|
| Redundant spare | "Resources that can take over the primary's work. The spare." Three degrees, from most to least prepared: **active** redundancy (two elements working at the same time), **passive** (the resource is brought in when the failure occurs), **cold spare** (with start-up and synchronisation delay) | Main DB stops responding; failure confirmed; a replica is enabled for writes. Car without a spare tyre = passive redundancy missing | PM2 cluster and balancer (active redundancy); DB replica | "The replica may not have the latest data"; active redundancy occupies duplicated resources; degrees differ "in recovery time and cost" |
| Rollback | Return to a previous consistent state (checkpoint or transaction) | Importing 500 orders with one invalid reverts the batch; a new faulty configuration reverts to the previous one | — | "Not everything is reversible": a local change does not undo mails already sent |
| Exception handling | Policy for an exception | Order with incomplete address answers 400, not 500; on a payment processor timeout the state is saved as pending "without assuming rejection" | — | — |
| Software upgrade | Deploy without noticeable outage: "a new element, the upgrade, is introduced without killing the previous one... when the new one is ready, requests are redirected to it", so rollback is possible | Blue-green style deployment | — | Bridge with deployability; only a secondary reading for deploy problems |
| Retry | Repeat an operation on transient failures, with **exponential backoff and jitter**, guarding **idempotency**. "The book does not handle resilience as a quality attribute, but we do have the retry tactic" | Consumer with retries; quote service answering 503 is retried | Bull or RabbitMQ (ACK and redelivery); dead-letter queue (DLQ) | A poison message is retried forever and consumes CPU (limit retries); requires idempotency. Retry is availability, **not** performance |
| Ignore faulty behavior | Discard messages from a source identified as faulty | "A message carrying invalid data is set aside in a problematic-message queue to report it later" (DLQ) | DLQ | The DLQ must be monitored and reprocessed |
| Graceful degradation | Keep running with fewer functions | If recommendations fall, the shop keeps catalog and cart; with no ETA engine, an approximate window is shown | — | Fewer functions offered |
| Reconfiguration | Redistribute load among healthy nodes | Balancer sends new calls to healthy instances; when a consumer dies, its work passes to others; on repeated 503, invoke another provider | NGINX / balancer; queue with ACK | — |

**Degrade vs reconfigure**: degrading offers fewer functions; reconfiguring changes **who** executes them.

### 3.4 Recover from faults -> Reintroduction (4 leaves)

| Tactic | What it does | Example in a system | Technology | Trade-off / limit |
|---|---|---|---|---|
| Shadow | A node processes replicated traffic without affecting real responses | Calculates prices without charging | — | Avoid side effects |
| State resynchronization | Catch up with snapshots or other servers; "return criterion: only serve traffic again when healthy and consistent" | Yesterday's stock plus today's movements; a DB replica that is constantly synchronised and receives no requests (common reading) | DB replica; PM2 / Docker restart | — |
| Escalating restart | Restart from smaller to larger scope (first a worker or task, then the service, finally the node), respecting dependencies: "one will depend on another" | Docker Compose depends_on: DB, then services, then the app | Docker restart policy, depends_on | — |
| Nonstop forwarding | Separate data plane and control plane; the router keeps forwarding with its table while the control process restarts | Router restart | — | — |

Tools for reintroduction: PM2 (restarts and reintroduces crashed instances) or the Docker restart policy ("reintroduction... state resynchronization or shadow... PM2 or something like Docker").

### 3.5 Prevent faults (5 leaves) ("retire, transact and predict")

| Tactic | What it does | Example in a system | Technology | Trade-off / limit |
|---|---|---|---|---|
| Removal from service | Take a node out before it fails: stop sending it work and wait for it to finish what it is serving | Node with a degraded disk | — | — |
| Transactions | Group changes with ACID | Order and pending notice in the same transaction | — | Covers only the DB: does not undo calls to other services. An "outbound transaction" can call several services and undo backwards if the last fails; Saga and Outbox are not named in this tree |
| Predictive model | Trends trigger preventive action | Trend of disk read errors triggers a preventive replacement | — | — |
| Exception prevention | Validate range, limits and memory beforehand | — | — | — |
| Increase competence set | Widen the cases the component handles | During an update it accepts the old and the new date format | — | External validations do not replace internal invariants |

**General trade-off**: more defences mean more complexity, latency and cost.

### 3.6 Established classification: voting vs redundancy

"Voting tactics belong to Detect faults; redundancy tactics to Recover from faults / Preparation and repair." Voting: replication, functional redundancy, analytic redundancy. Redundancy: active, passive, spare.

## 4. Requirement phrases that signal availability

**Use when**: deciding whether the requirements push availability (and avoiding false positives).

| Phrase in the requirements | Reading |
|---|---|
| "Partial unavailability of some module", "one of our components goes down" | Availability (own outage) |
| "Errors when confirming" caused by our component failing | Availability (if not explained by saturation, which is performance) |
| "The application stopped working for hours and nobody was notified" | Availability -> monitor plus ping/echo or heartbeat; the monitor must notify |
| "Algorithms that cannot have defects", several versions computing the same | Availability -> voting (functional redundancy) |
| "If the service answers 503, retry and then use another provider" | Availability -> retry and reconfiguration |
| A consumer that requeues the failed message; poison messages must not be deleted | Availability -> retry with limit; DLQ = ignore faulty behavior |
| Replica that receives no requests and syncs constantly | Availability -> state resynchronization |
| "Identify potential failures that bring the system down" | Availability; structures: deployment and C&C |
| Confirming requires a "fast and reliable" response | Can support availability, but check whether the pain is saturation (performance) |
| External systems with "irregular availability" | **Not** a good justification (third party) |
| "Out of service while deploying", "planned maintenance" | **Not** availability: deployability (or modifiability if caused by an external change) |

## 5. Patterns and technologies that realise these tactics

**Use when**: moving from tactic to design element and tool.

### 5.1 Circuit Breaker vs retry

Circuit Breaker is a **pattern** ("thermal switch"), **not** retry:

| | Retry (tactic) | Circuit Breaker (pattern) |
|---|---|---|
| Assumption | The failure is transient | Failure is too frequent |
| Behaviour | Repeats a few times (backoff, jitter) | Temporarily stops calling the service |
| States | — | Closed (normal calls), Open (divert to a fallback), Half-open (lets limited test calls through to return to closed) |

They can be combined, with care: you lose the state of which retry you were on.

### 5.2 Technology map

| Technology / pattern | Tactic(s) | Notes |
|---|---|---|
| PM2 cluster | Redundant spare (active redundancy); Reintroduction (restarts crashed Node instances) | Also performance (copies of computation); does not autoscale |
| NGINX / load balancer | Ping/echo (health check), Reconfiguration | Balancer is itself a component that must be redundant |
| Queue with ACK and redelivery (RabbitMQ, Bull) | Reconfiguration (the un-ACKed order goes to another consumer) + Retry | Prevents losing work |
| Dead-letter queue | Ignore faulty behavior | Limit retries; monitor and reprocess the DLQ |
| Docker restart policy, depends_on | Reintroduction -> Escalating restart / State resynchronization | — |
| Health checks (/ready) | Heartbeat, Ping/echo | Justify only with own outages |
| DB replica | Redundant spare, State resynchronization | Replica may lag |
| Cluster, availability zones, multi-region (e.g. one server in Virginia and one in São Paulo) | Another way to realise redundancy tactics | — |

### 5.3 Ready-made decisions

- **Detect own outages (ping/echo)**: Availability -> Detect faults -> Ping/Echo, with active redundancy (Recover -> Preparation and repair). (+) The balancer takes the fallen instance out of rotation and uses another. (-) A 200 can be "process alive, business unusable"; a shared DB is still a single point. Draw a health check from the balancer to each instance and a redundant DB.
- **Retry with dead-letter queue**: Availability -> Recover -> Preparation and repair -> Retry; the poison message set aside = Ignore faulty behavior. (+) Transient failures recover on their own; the failed message is not deleted and can be reprocessed. (-) Unbounded retries burn CPU (limit them); requires idempotency. Draw the queue with its DLQ ("problematic queue") next to the workers. Tools: Bull or RabbitMQ (ACK and redelivery); exponential backoff and jitter.

**Views**: availability decisions (e.g. active redundancy) are justified in the C&C view and the allocation (deployment) view. Service-based with a shared DB does not isolate failures: "if the DB fails, you're done".

## 6. Worked examples

**Use when**: you want a reference solution to imitate.

- **Orders platform**: a payments API that takes 20 seconds and a notifications service that goes down, used to discuss what an outage is and how to measure it.
- **Available pizzeria**: API, RabbitMQ, two cooks (workers), PostgreSQL and Docker Compose.
  - (a) One cook falls: the other consumer continues on the same queue.
  - (b) Both fall: the API keeps accepting and the queue keeps the orders.
  - (c) A cook falls mid-order: without ACK, RabbitMQ redelivers and Docker restarts the process.
  - Tactic mapping: the queue with ACK avoids losing work; the restart policy reintroduces; health checks are heartbeat or ping/echo; the second cook is active redundancy and reconfiguration.
- **PM2**: serves performance (cluster) and availability (reintroducing crashed instances).
- **Mapping what you already built**: "exception handling, yes, you can attribute it", but verify it is really solved that way and not a side effect; monitor, ping/echo, heartbeat and self-test "are easy to implement".

Practice problems (Problem -> chain):

| Problem | Correct chain |
|---|---|
| Component sends messages to critical components and expects the same message back | Availability -> Detect -> Ping/echo and monitor |
| Five versions of an algorithm; the most frequent value is taken | Availability -> Detect -> Voting with functional redundancy |
| On 503 it retries, then calls another provider | Availability -> Recover -> Preparation and repair -> Retry and Reconfiguration |
| App stopped for hours and nobody was notified | "Use a monitor and some form of heartbeat or echo; the monitor should notify on failure" |
| Algorithms that cannot have defects | "Use voting" |
| Replica that receives no requests and syncs constantly | State resynchronization |
| Group voting (replication, functional, analytic) and redundancy (active, passive, spare) | Voting in Detect; redundancy in Recover / Preparation and repair; redundancy variants differ in recovery time and cost |
| Car without spare tyre / periodic tyre-pressure checks | Availability (passive redundancy) / Availability (monitor and ping) |
| Which tool implements reintroduction? | PM2 (restarts crashed processes) or the Docker restart policy; name a leaf (state resynchronization, escalating restart) |
| Node with PM2 | Multiple copies of computation and active redundancy: "improves performance and availability" |
| System taken offline for planned redeploy | "Availability does NOT apply since the downtime is planned" |

## 7. Pitfalls

**Use when**: reviewing an availability answer, ADR or tactic list.

- Not distinguishing the three branches (detect, recover, prevent): choosing the branch is choosing the phase in which you attack the problem.
- Answering only "a retry" or only a technology: "a piece is missing". Correct format: attribute -> category (and subcategory) -> explained tactic -> associated tool.
- Justifying availability with the irregular availability of third parties.
- Treating planned deploy downtime as availability: it is deployability.
- Believing the health check 200 means the service is available: define the SLI.
- Confusing degrade with reconfigure (fewer functions vs changing who executes them), and retry with Circuit Breaker.
- Confusing a monitor with a solution: "detecting and alerting is not the same as fixing".
- Claiming service-based with a shared DB isolates failures: "if the DB fails, you're done".
- Putting the queue retry under performance.
- Forgetting the trade-off: more defences, more complexity, latency and cost; active redundancy occupies duplicated resources.
- Citing Saga or Outbox as if they were availability tactics: they are not leaves of this tree.
- Flattening the tree: reintroduction is a subcategory with four leaves; prevent has five leaves; active, passive and spare live inside redundant spare. For a provider switch the established reading is reconfiguration, not "failover".
- If a requirement asks for "the reintroduction tactic", answer Recover -> Reintroduction, naming a leaf and a tool.
- Good explanation pattern for poison messages: name the attribute, the category, the tactic (retry with limit and backoff; DLQ as ignore faulty behavior), the problem it avoids (retry loop saturating consumers) and the cost (DLQ must be monitored and reprocessed).

## 8. Self-check

**Use when**: verifying you can produce availability answers without notes.

**Q1. Define availability and compute it for a system with 4 outages of 10 minutes per year.**
The ability to deliver the agreed service within an observation time, with an SLA. (525,600 - 40) / 525,600 x 100 = 99.9924%. With MTBF = 10,000 h and MTTR = 1 h, A = MTBF / (MTBF + MTTR) ≈ 99.99%.

**Q2. The API answers 200 on /health but confirming an order returns 500. Is it down?**
Yes, it counts as an outage; the ping/echo 200 only proves the process is alive. Define the SLI (percentage of successful requests, which endpoints matter).

**Q3. Differentiate ping/echo from heartbeat and say when to use each.**
In ping/echo the checker asks and the component replies (e.g. /ready every 5 s); in heartbeat the component periodically announces "I'm alive". Use heartbeat when the address is unknown (devices without fixed IP) or for a worker nobody queries.

**Q4. A consumer fails to process a message and requeues it. Attribute and tactic? What problem does it bring and how is it handled?**
Availability -> Recover -> Preparation and repair -> Retry (exponential backoff and jitter; idempotency). Problem: a poison message retried forever. Handle with a maximum number of retries and a dead-letter queue (ignore faulty behavior); in the DLQ the message is not deleted, it is kept for inspection and reprocessing once the cause is fixed.

**Q5. In which branch are voting and redundant spare, and how do the variants differ?**
Voting in Detect faults (replication, functional redundancy, analytic redundancy); active, passive and spare in Recover -> Preparation and repair. Redundancy variants differ in recovery time and cost; voting variants in the consequences of the mechanism failing.

**Q6. Difference between graceful degradation and reconfiguration?**
Degrading offers fewer functions (recommendations fall, the cart remains); reconfiguring changes who executes them (the balancer sends to healthy instances).

**Q7. (A) A component sends messages to critical components and expects the same message back within a deadline. (C) An intermediary calls a quote service: on 503 it retries several times and, if it keeps failing, calls another provider. Attribute, category, tactic? Is Circuit Breaker a tactic?**
A) Availability -> Detect faults -> Ping/echo (and monitor). C) Availability -> Recover -> Preparation and repair -> Retry (transient failure) and Reconfiguration (changes who executes); the intermediary is also modifiability. Circuit Breaker is a pattern: retry expects a transient failure and repeats a few times; the circuit breaker, on too many failures, stops calling the service (closed, open with fallback, half-open with limited tests).

**Q8. A system goes offline for an hour every time a new version is deployed. Is it availability?**
It is planned downtime; the attribute is deployability (minimise downtime and be able to roll back). If the requirements demand deploying with no noticeable outage, Availability -> Recover (preparation and repair) -> Software upgrade is an arguable second reading, never the main one.

**Q9. Write the 6-part scenario and two tactics for "an API instance stops responding at peak hour".**

**Q10. Which technology supports which availability tactic?**
PM2 (restarts and reintroduces crashed instances; cluster = active redundancy); NGINX or balancer (reconfiguration, ping/echo); queue with ACK and redelivery (reconfiguration: the un-ACKed order goes to another consumer, plus retry); Docker restart policy or PM2 (reintroduction -> escalating restart with depends_on, or state resynchronization); health checks (heartbeat, ping/echo); DB replica (redundant spare, state resynchronization).

## 9. Summary in 10 lines

**Use when**: you need a one-glance refresher.

1. Availability = ability to deliver the agreed service within an observation time, with an SLA; it does not mean "never fails".
2. Fault (cause) -> error (wrong internal state) -> failure (observable): decides where to intervene.
3. Measured in nines and with A = MTBF / (MTBF + MTTR); 99.99% = 52 min 33.6 s per year; define the SLI before measuring.
4. Three branches: detect, recover (preparation and repair; reintroduction) and prevent; 26 leaves.
5. Detect: monitor, ping/echo, heartbeat, timestamp, sanity checking, condition monitoring, voting, exception detection, self-test.
6. Preparation and repair: redundant spare (active, passive, spare), rollback, exception handling, software upgrade, retry, ignore faulty behavior, graceful degradation, reconfiguration.
7. Reintroduction: shadow, state resynchronization, escalating restart, nonstop forwarding; prevent: removal from service, transactions, predictive model, exception prevention, increase competence set.
8. Retry is availability (backoff, jitter, idempotency); Circuit Breaker is a pattern, not retry; degrade and reconfigure differ.
9. Justify with own outages; third-party failures and planned deploy downtime do not justify it (deployability).
10. PM2 cluster and a balancer give availability (active redundancy, reintroduction) besides performance; service-based with a shared DB does not isolate failures.
