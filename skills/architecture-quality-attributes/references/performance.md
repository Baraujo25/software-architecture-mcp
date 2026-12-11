# Performance

This reference covers performance (performance) as a driving quality attribute: how to define and measure it, how to write its scenario, its complete tactic tree, and how its tactics map to patterns and technologies (queues, load balancers, PM2, Redis, K6).
Use it in the steps "Identify dominant quality attributes + scenarios", "Record architecture decisions (ADRs)" and "Apply tactics and map to technologies" whenever the requirements talk about peaks, delays or concurrent load.
For choosing between attributes see [attributes-and-scenarios.md](attributes-and-scenarios.md); for the general tactic method see [tactics-overview.md](tactics-overview.md).

## 1. Definition and how it is measured

**Use when**: you need to state precisely what performance means and which metric to put in a scenario.

- **Definition**: performance is the attribute that demands that **a given percentage of requests complete within X time**. "Such percentage of requests must complete in X time. Lovely, that is performance."
- **Metrics**:
  - **Latency** (latencia): time between stimulus and response.
  - **Throughput** (throughput): number of events per unit of time.
  - **Jitter**: variation of latency.
  - Common analogy: "throughput = how many cars per hour"; "latency or jitter = how long it takes on average". Poor latency in a medium between components is also performance.
- **95th percentile (P95)**: the time within which 95% of requests respond. It is used instead of the average because it leaves extreme values out. Example measure: "maximum 500 ms for 95% of requests".
- **Performance vs scalability**: scalability is meeting that performance up to a certain load and ceasing to meet it when the scale changes (from X users to more, from one country to a whole region). **Concurrent, punctual load peaks (harvest, vaccination, peak dates) are performance.** "Scale up and down at peaks" is rather scalability and is only valid if argued well.
- **Efficiency vs scale**: if requests already fail in the first test with a small sample, the problem is efficiency (queries, processing) and is not fixed by scaling: "if it is not efficient for a small data set... it will not be when it has to scale".
- **Synchronous vs asynchronous communication** (established practice): sync = low latency and limited throughput; async = high throughput and higher latency.

## 2. Scenario template and worked scenarios

**Use when**: you have chosen performance and must write its 6-part scenario.

Rules: six parts (source, stimulus, artifact, environment, response, measure with range). Performance is a runtime attribute, so the measure is **P95 latency and/or throughput**, never development time. A range is mandatory even if the requirements give no numbers; mark invented numbers [ASSUMPTION].

```
Attribute:   Performance
Stimulus:    <burst of requests / concurrent queries / event flood>
Artifact:    <the service or module receiving the peak>
Environment: <normal operation at peak, N x usual traffic / N req/s>
Response:    <returns results / confirms / registers, without errors or locks>
Measure:     <P95 <= X ms|s at N req/s; 0 lost items> [ASSUMPTION]
```

**EventHub (reference scenario)**

| Part | Value |
|---|---|
| Source | Users |
| Stimulus | Calls to the event query |
| Artifact | Registration module |
| Environment | Load of 1,000 requests per second |
| Response | Returns the query results |
| Measure | Maximum 500 ms for 95% of requests (P95) |

**MediTurno** (numbers [ASSUMPTION]; the range is mandatory even though the text gives none)

| Part | Value |
|---|---|
| Source | Patients and administrative staff |
| Stimulus | Burst of availability queries and confirmations when a specialist's agenda opens or during a vaccination campaign |
| Artifact | Scheduling and Agenda service |
| Environment | Normal operation at peak: 10x usual traffic |
| Response | Returns availability and confirms the booking without errors or locks; notifications and reports do not compete for the same resources |
| Measure | P95 query <= 1 s and P95 confirmation <= 2 s at 1,000 req/s; 0 lost or duplicated bookings |

**Agrotrack**: the requirements fact is harvest high season, "hundreds of producers could upload information in reduced time windows" and "reception plants could simultaneously query the status of multiple lots", with reports "almost in real time". See the full scenario in [attributes-and-scenarios.md](attributes-and-scenarios.md).

## 3. Complete tactic tree

**Use when**: you must pick and name a performance tactic in the chain attribute -> category -> tactic.

### 3.1 Tree

Category names used in this guide: **Control resource demand** (Controlar la demanda) and **Manage resources** (Manejar recursos; also said "administrar recursos" and "gestionar recursos"). Write the canonical name once with the alias, e.g. "Manage resources (Manejar / gestionar recursos)".

```
PERFORMANCE
├─ CONTROL RESOURCE DEMAND (Controlar la demanda)
│  ├─ Limit event response (Limitar la respuesta a eventos)
│  ├─ Manage work requests / manage event rate (Gestionar solicitudes / manejar la tasa de eventos)
│  ├─ Prioritize events (Priorizar eventos)
│  ├─ Reduce computational overhead (Reducir sobrecarga computacional)
│  ├─ Increase resource efficiency (Aumentar la eficiencia de los recursos)
│  └─ Bound execution times (Acotar tiempos de ejecución)            [book only]
└─ MANAGE RESOURCES (Manejar / gestionar recursos)
   ├─ Introduce concurrency (Introducir concurrencia)
   ├─ Maintain multiple copies of computations (Mantener múltiples copias de cómputo)
   ├─ Maintain multiple copies of data (Mantener múltiples copias de datos)
   ├─ Increase resources, vertical (Incrementar recursos)
   ├─ Bound queue sizes (Acotar el tamaño de las colas)               [book only]
   └─ Schedule resources (Planificar recursos)                         [less common]
```

### 3.2 Tactic table

| Category | Tactic | What it does | Example in a system | Technology | Trade-off |
|---|---|---|---|---|---|
| Manage resources | Maintain multiple copies of computations | Adds instances of the same computation (horizontal scaling; does not enlarge CPU/memory/disk of one machine). Needs a load balancer (round robin, "least traffic") and a stateless service: "the service stores nothing, no sticky session" | Backend that returns 500 errors as requests grow: put a router and two or more instances against a single database (assuming the DB is not the bottleneck). Supermarket analogy: on Dec 24 at noon all checkouts are open | PM2 cluster mode (several instances on one machine, sharing the port) or PM2 fork + NGINX reverse proxy (different hosts); number of instances decided with K6 | Service must be stateless (state goes to the DB or Redis); the DB becomes the bottleneck; the balancer is a new component that must also be redundant; PM2 does not autoscale; do not oversize ("10 instances just in case" costs and complicates) |
| Manage resources | Maintain multiple copies of data | Keeps copies of data close to who needs it: cache and replicas. Cache only data that is needed very often and identifiable by a key; "not every query is for cache: some simply need to be optimised in the database" | EventHub event catalog cache; "availability by professional, site and date"; quotes loaded into memory at start of day; proxy near the user with frequent pages | Redis (the cache implements the tactic); CDN; a read replica of the DB is this tactic, not CQRS | Stale data: invalidate and set a short TTL; critical data is validated against the DB, never against the cache; more memory; not everything is cacheable (a report with per-user filters is not) |
| Manage resources | Introduce concurrency | Makes one task not block another: "if you write events into a queue, you leave room for the queries" | (a) Queue with workers; (b) payment gateway webhook ("a webhook, remember this too, would be introducing concurrency"); several consumers on the same queue (competing consumers) | RabbitMQ, Bull (Redis); Node clustering (async in Node has "a similar effect, but it is not concurrency") | Temporal consistency ("it gave me 200 but it isn't there yet"); more complexity; queue and workers must be monitored; with competing consumers order is lost, idempotency is needed and the bottleneck moves to the DB |
| Manage resources | Increase resources (vertical) | Bigger machine (more CPU, memory) | Common reading: "scale the server vertically"; car with insufficient power -> "Performance (increase resources), multiple copies of computations" | — | Must say which attribute it serves (performance or scalability); in the typical backend-under-load case the expected tactic is copies of computation |
| Manage resources | Bound queue sizes | Book-only leaf; no further description here | — | — | — |
| Manage resources | Schedule resources | Less common: rarely developed; in similar problems copies of computation is also an accepted reading | — | — | — |
| Control demand | Limit event response | Fire and forget: reply 200 on receipt and stop there. "You do not limit the number of requests, you limit the response... it is like limiting how long a request lasts" | Sensor data exceeding capacity that cannot be lost; third-party payment gateway performance limits (combined with manage event arrival) | Async connector with Bull ("Bull, not Redis alone") | Same as any queue: temporal consistency, monitoring |
| Control demand | Manage work requests / manage event rate | Regulates the arrival of events ("manage event arrival"; also called "manage request"). The description "process fewer events (rate limiting)" is from the book [BEYOND THIS GUIDE] | Highway entrance ramp traffic lights (common reading: "Manage Event Rate (limit event response)") | — | — |
| Control demand | Prioritize events | Critical work first | Agrotrack: lot reception and certificate issuing must be consistent and auditable, sensor readings tolerate delay; ambulances and public-transport lanes (common reading: "Prioritize events") | — | — |
| Control demand | Reduce computational overhead | Established practice places it here, following the book; "fewer intermediaries and less work per request" is the book's description [BEYOND THIS GUIDE] | Overweight car -> "increase resource efficiency or reduce overhead" | — | Fights modifiability: the intermediary adds latency by indirection; layers "favour maintainability, may hurt performance" |
| Control demand | Increase resource efficiency | Less common; mostly seen in alternative readings | Overweight car (same reading) | — | — |
| Control demand | Bound execution times | Book-only leaf; no further description here | — | — | — |

### 3.3 How well established each leaf is

Leaf-to-category assignment rests on the book and established practice.

| Leaf | Status |
|---|---|
| Copies of computation, copies of data, introduce concurrency, limit event response, manage work requests | Well established |
| Prioritize events, increase resources, schedule resources | Less common |
| Reduce overhead, increase resource efficiency | Less common (alternative readings) |
| Bound execution times, bound queue sizes | Book only |

### 3.4 A queue for deferrable work: two valid readings

The same queue admits two readings:

1. **Primary reading**: Performance -> Manage resources -> Introduce concurrency ("yes, but the tactic is introduce concurrency"; "using a message queue is an architecture decision... resource management... working with the concurrency of events").
2. **Another accepted reading**: Performance -> Control demand -> Limit event response, when there is overload and data cannot be lost (an async connector with Bull reads as "limit event response").

Recommended answer: state introduce concurrency and add in one line "and it limits the event response (control demand)". **The retry of the workers is availability, not performance** (see [availability.md](availability.md)).

### 3.5 PM2 cluster, load balancer and K6

- **PM2 cluster** = multiple copies of computation (performance) **and** active redundancy (availability): "performance and availability would be the PM2 thing". It reintroduces crashed instances. It does not autoscale; the number of instances is fixed.
- **Load balancer** (NGINX, reverse proxy): "resolves routing from outside to inside". The tactic is multiple copies of computation.
- **K6**: load test with thresholds (P95), virtual users and scenarios. **It is not a tactic**; it measures.

## 4. Requirement phrases that signal performance

**Use when**: underlining the requirements text to decide whether performance is a dominant attribute.

| Phrase in the requirements | Reading |
|---|---|
| "Peaks of requests far above the usual", "harvest season", "vaccination campaign", "specific dates and times" | Performance (concurrent punctual peaks) |
| "Delays when querying", "big delays", "slow search with many concurrent users" | Performance |
| "Fast response", "almost real time" reports | Performance (latency) |
| "Errors when confirming", "temporary locks" at peak | Performance (saturation under load) |
| Events that "tolerate some delay or reprocessing" next to others that "must be consistent and auditable" | Performance -> queue for the deferrable, direct path for the critical |
| Frequently consulted data, identifiable by key | Performance -> copies of data (cache) |
| Heavy reads (reports) blocking massive writes | Performance -> CQRS in that part only |
| Bursts of thousands of requests on a synchronous channel, "cannot deny requests" | Performance -> manage resources (+ control demand) |
| Synchronous notifications with a slow mail provider | Performance (notification blocks the path): introduce concurrency or limit event response |
| "With 10 users it works and with 1,000 it doesn't", "from one country to a whole region" | Scalability rather than performance |

## 5. Patterns and technologies that realise these tactics

**Use when**: moving from tactic to concrete design element and technology.

Reading rule: Pub/Sub, CQRS, Pipes & Filters and Gatekeeper are patterns; RabbitMQ, Bull, PM2, Redis, NGINX are technologies. Write the tactic chain first, then the technology.

| Pattern / mechanism | Tactic it realises | Notes and trade-off |
|---|---|---|
| Queue with workers | Introduce concurrency (alt.: limit event response / prioritize events) | Technology: RabbitMQ or Bull (Redis). The ADR says "message queue" without naming the tool. Draw producer, queue with the protocol stereotype (AMQP) and workers; critical events go by the direct path |
| Competing consumers (several consumers on one queue) | Introduce concurrency on the consumer side; also accepted: copies of computation | Side effect: active redundancy (availability). Order lost, idempotency needed |
| Load balancer + N stateless instances | Maintain multiple copies of computation | PM2 cluster or PM2 fork + NGINX; draw balancer and N identical instances (multiplicity 2..N) over the same DB; size with K6 |
| Cache | Maintain multiple copies of data | Redis; component «cache» with a TCP port connected to the service that uses it |
| Webhook | Introduce concurrency | Payment gateway notifies asynchronously |
| Pub/Sub | Raises throughput (consumers in parallel) but **raises latency** due to the intermediary: "increases latency but favours performance because it works at the same time"; a common reading counts the intermediary as a performance cost | Delivery is assured, latency is not. Not appropriate when the client is HTTP against a backend |
| CQRS (only in one part) | Separates reads from writes to scale and optimise each (performance and maintainability) | Eventual consistency and more complexity; a DB replica is not CQRS; never applied to the whole system. Broker + projection (e.g. MongoDB) |
| Pipes & Filters | Concurrency between filters | — |
| Async connector vs sync | Async = high throughput, higher latency; sync = low latency, limited throughput | — |

**Where to justify it in views**: performance decisions (e.g. multiple copies of computation) are justified in the component-and-connector (C&C) view and the deployment view.

## 6. Worked examples

**Use when**: you want a reference solution to imitate.

### 6.1 Reference cases

- **Backend returning 500 as it grows**: attribute performance (or scalability if the focus is that it stops meeting the target); Performance -> Manage resources -> Multiple copies of computation; router or balancer plus two or more instances; Pub/Sub discarded because the client is HTTP against a backend.
- **Veterinary API under load**: measure with K6 (1, 5 and 10 users; P95, req/s, CPU, memory), scale with PM2 (cluster or fork + NGINX) and compare; the comparison can justify that scaling was not worth it.
- **EventHub**: copies of data (catalog cache; you must justify what is cached), copies of computation, and concurrency with a queue and the payment webhook.
- **Pizzeria**: the API replies when the queue confirms; two cooks on the same queue (introduce concurrency on the consumer side, also copies of computation); if a cook dies without ACK, RabbitMQ redelivers.

### 6.2 Agrotrack ADR-2 (queue for deferrable events)

```
ADR-2 · Take delay-tolerant events off the main path with a message queue and workers
Status: approved
Context: at harvest peaks the requirements separate events that "must be recorded
  consistently and auditably" (lot reception, certificate issuing) from sensor
  readings that "can tolerate some delay or reprocessing".
Decision: Performance -> Manage resources -> Introduce concurrency: delay-tolerant
  events are queued and a worker processes them on the other side; critical events
  keep the consistent, auditable path.
Alternatives considered: process everything inline, scale the whole service, or queue
  only the deferrable; queue the deferrable because volume is set by the harvest and
  none of it needs real time. Accepted variant: Control demand -> Prioritize events /
  Limit event response.
Consequences:
 (+) The system "can take it" even with a huge number of events.
 (-) Temporal consistency ("it gave me 200, but it isn't there yet"); more complexity;
     queue and workers must be monitored.
```

"You are not going to control the demand yourself, are you?" -> so the category is manage resources; the retry is configurable (and is availability).

### 6.3 MediTurno decisions

- Balancer with several instances: Performance -> Manage resources -> Multiple copies of computation; (+) capacity grows by instances of the service that receives the peak, and if one instance falls the balancer uses the others; (-) stateless service, DB becomes the bottleneck, balancer must be redundant, PM2 does not autoscale.
- Cache of availability by professional, site and date: Performance -> Manage resources -> Multiple copies of data (Redis); (-) stale data, short TTL, the confirmation validates against the DB.

### 6.4 Practice problems (Problem -> chain)

| Problem | Correct chain |
|---|---|
| Two consumers on one order queue: which attribute and tactic? | Performance -> Manage resources -> Introduce concurrency (consumer side); also copies of computation; side effect availability |
| Bursts of thousands of requests on a synchronous channel, cannot deny requests | Common reading: "several options: scale the server vertically, introduce concurrency, keep several copies of computation"; control demand: limit event response (respond on receipt and queue) |
| Sensor data exceeding capacity, cannot be lost / complex queries slow while inserting | a) limit event response; b) "several, but the best would be CQRS (take other data into account)" |
| Latency, contention and processing capacity | Queue (MQ) = introduce concurrency; pub/sub = "concurrency is introduced"; move the DB engine to another tier |
| Quotes loaded in memory at start of day | Performance, multiple copies of data (Redis) |
| Several instances with load-based routing | Performance, multiple copies of computation (clustering or PM2) |
| Components that could block others; frequently consulted data in fast storage | Performance |
| Proxy near the user with frequent pages | Performance -> multiple copies of data (CDN); a proxy with memory and disk also gives modifiability (intermediary, defer binding) |
| Node + PM2 for performance and scalability | Clustering answers introduce concurrency; PM2 answers multiple copies of computation |
| Highway analogies: ambulance lane / ramp lights / police redirecting to parallel streets | Prioritize events / manage event rate / multiple copies of computation (balancer); measures throughput and latency or jitter |

## 7. Pitfalls

**Use when**: reviewing a performance answer, ADR or tactic list.

- Saying "increase resources" without specifying the attribute (performance or scalability?).
- Answering "manage resources" as if it were the tactic: it is the **category**.
- Writing Pub/Sub or "a queue" as the tactic, or Pub/Sub when the client is HTTP against a backend.
- Caching without saying what, or whether the data is repeated and identifiable by key.
- Scaling when the problem is efficiency.
- Justifying performance with "there are peaks" without presenting the scenario: "you don't imagine it, you present it".
- Using the average instead of P95.
- Writing "scale up and down at peaks" as a performance tactic.
- Oversizing ("10 instances just in case") without a cost and complexity trade-off.
- Forgetting the cost of the queue: temporal consistency, complexity, monitoring of queue and workers.
- Forgetting that adding instances requires a stateless service and does not help if the bottleneck is the DB.
- Mixing category names: write the canonical name with the alias in parentheses.
- Putting the queue retry as a performance tactic: it is availability.
- CAP is beyond the scope of this guide.
- Good explanation pattern: tie the tactic to the requirements fact (10x peaks, tracking, dispatch confirmation), say which part of latency it attacks (the causal model "latency = processing time + blocked time" is from the book), and close with the cost.
- Where some sources disagree, the reading here is: "limit event response" is not rate limiting (that is closer to manage work requests); competing consumers are introduce concurrency first; async is "similar in effect but not concurrency".

## 8. Self-check

**Use when**: verifying you can produce performance answers without notes.

**Q1. An API works with few users and returns 500 as requests grow. Attribute, category, tactic and technology?**
Performance (scalability if the focus is that it stops meeting the target as it grows) -> Manage resources -> Multiple copies of computation; router/balancer plus two or more identical instances against one DB; PM2 cluster or PM2 fork with NGINX; stateless service; measured with K6. For transient peaks the book's taxonomy says performance.

**Q2. Two consumers read from the same order queue. Which attribute improves and what is the tactic?**
Performance (throughput). Performance -> Manage resources -> Introduce concurrency on the consumer side (competing consumers); copies of computation is also accepted. Side effect: active redundancy (availability). Costs: order is lost, idempotency is needed and the bottleneck moves to the DB.

**Q3. Is a fire-and-forget queue introduce concurrency or limit event response?**
Both readings exist. The primary reading is introduce concurrency (manage resources); another accepted reading is limit event response (control demand). Answer the first and add the other in one line.

**Q4. When is a cache appropriate and which tactic is it?**
Maintain multiple copies of data (performance -> manage resources). Cache data that is consulted very often and identified by key; reports with variable filters are not cached; the cache implements the tactic. Cost: stale data and more memory; confirmations validate against the DB.

**Q5. Why is "scale up and down at peaks" not the performance answer?**
It is scalability (change of scale); concurrent punctual peaks are performance. It can be defended if argued, but the performance tactic is manage resources (copies of computation, concurrency).

**Q6. What does PM2 in cluster mode do, and which attributes and tactics does it serve?**
It starts several instances of the Node app sharing the port and spreads connections. Performance -> Manage resources -> Multiple copies of computation; Availability -> Recover -> Preparation and repair -> Active redundancy; it also reintroduces crashed Node instances (Recover -> Reintroduction). It does not autoscale.

**Q7. A system receives bursts of thousands of requests on a synchronous channel and cannot deny requests. Which tactics?**
Performance. Manage resources: scale vertically (increase resources), introduce concurrency, keep several copies of computation (the common reading lists exactly these three). Control demand: limit event response (respond on receipt and queue). One sentence per tactic.

**Q8. A model answer for 10x tracking peaks proposes Redis cache, PM2 cluster with Docker and a balancer ("copies of computation plus reintroduction"), and an intermediary for carriers. What do you adjust?**
Cache and copies of computation are correct (Redis and PM2 are technologies, not tactics). Add the requirements fact and the cost to each (cache: stale data, only repeated key-addressable data; copies: stateless service, does not help if the DB is the bottleneck, do not oversize). "Reintroduction" is an availability subcategory (shadow, state resynchronization, escalating restart, nonstop forwarding), not a generic restart. The intermediary is modifiability. With transient peaks the attribute is performance, not "performance / scalability".

**Q9. Highway analogies: (a) exclusive ambulance lane; (b) traffic lights on entrance ramps; (c) police redirecting to parallel streets. Category, tactic and measure?**
(a) Control demand -> Prioritize events; (b) Control demand -> Manage event rate (an alternative reading annotates it "limit event response"); (c) Manage resources -> Multiple copies of computation (balancer). Measures: throughput (cars per hour) and latency or jitter (travel time).

**Q10. In which views do you justify multiple copies of computation?**
Component-and-connector and deployment.

## 9. Summary in 10 lines

**Use when**: you need a one-glance refresher.

1. Performance = percentage of requests completed within X time (P95, throughput, latency); scalability = keeping it when the scale changes.
2. Categories: Control resource demand and Manage resources (also "administrar" / "gestionar" recursos).
3. Manage resources: introduce concurrency, multiple copies of computation, multiple copies of data, increase resources (plus book-only bound queue sizes and less common schedule resources).
4. Control demand: limit event response, manage work requests, prioritize events (well established); reduce overhead and increase efficiency (less common); bound execution times (book only).
5. Multiple copies of computation = more instances of the same stateless service behind a balancer (PM2 cluster or NGINX); useless if the DB is the bottleneck.
6. Several consumers of one queue = introduce concurrency (competing consumers); a webhook too; the queue is the implementation.
7. A cache implements multiple copies of data: data consulted often and identifiable by key; say what is cached.
8. A fire-and-forget queue also admits the alternative reading "limit event response"; worker retry is availability.
9. PM2 cluster gives performance (copies of computation) and availability (active redundancy); no autoscaling; K6 measures, it is not a tactic.
10. Every performance ADR carries a trade-off: temporal consistency, complexity, instance cost, stale cache data.
