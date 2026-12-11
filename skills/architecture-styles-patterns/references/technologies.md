# Technologies Mapped to Attribute, Category and Tactic

Common technologies (Node.js, Express, PM2, NGINX, K6, Bull, RabbitMQ, Redis, ORMs, MongoDB, Docker, ELK, JWT / OAuth / OIDC) and which tactic of which category of which quality attribute each one implements, how to use it, its limits and its trade-offs.
Use it in the design step "Apply tactics and map to technologies": always write the chain attribute, category, tactic first, and only then the technology.

## 1. The golden rule: tactic first, technology second

**Use when**: you are about to name a tool in a tactics answer, an ADR or a view.

- Write attribute, category, tactic, and only then the technology: "Attribute, quality, category, tactic. And then, if it eventually requires something, you can say: with such implementation, with such technology. But never something disconnected. What you must not do is answer RabbitMQ when asked about tactics. RabbitMQ would not be a tactic."
- A tactic is "a path to favor a quality attribute, within its category, technology-agnostic". "A tactic cannot be invented, nor can it be a technology. For example, Bull or RabbitMQ is not a tactic. A tactic could be multiplying compute instances." A right tree still carries the argument, but writing "tactic: Bull, RMQ" shows the designer does not know what a tactic is.
- Useful format per tactic: attribute, how it improves things in this context, and one or more concrete technologies.
- Useful technical depth: Node, Redis, RabbitMQ, non-relational data such as Mongo; naming the technologies is enough, without going into implementation; message queues may appear in an example. The CAP theorem is not needed.
- A technology decision is not an architecture decision. "We do not have to say: I will use Node.js for this. No. I will use Strategy. Or I will use Rabbit. It is a tool." Technology goes in the tactics mapping, not as the decision of an ADR (see [adr-format.md](skill-architecture-decision-records://references/adr-format.md)).

## 2. Lookup table: technology to attribute to category to tactic

**Use when**: you need the mapping for one tool quickly, with how well established the mapping is.

Evidence legend: **W** = well established; **L** = less common (inferred, not firmly established); **Ext** = from other sources, not adopted by this guide.

| Technology | Attribute | Category | Tactic or pattern | How to phrase it | Evidence |
|---|---|---|---|---|---|
| Node.js (V8 + libuv + event loop) | Performance for I/O | Manage resources (Manejar / gestionar recursos) | Concurrency without multiple threads; naming it "Introduce concurrency" (Introducir concurrencia) for Node is not well established | "Node solves I/O with one thread and an event loop; for more compute, multiple copies of computations with PM2" | L; another accepted reading is "asynchronous programming" |
| Express | No attribute fixed (HTTP presentation layer) | None | None | Presentation-layer technology; not a tactic | W |
| PM2, cluster mode | Performance and availability | Performance: Manage resources. Availability: Recover from faults (Recuperarse de fallas: reintroduction; active redundancy) | Maintain multiple copies of computations (Mantener múltiples copias de cómputo); Reintroduction (Reintroducción); Active redundancy (Redundancia activa) | "Performance and availability would be the PM2 thing" | W |
| PM2 fork + NGINX | Performance, availability | Manage resources | Multiple copies of computations with a load balancer | Same; instances on different hosts | W |
| NGINX / load balancer | Performance (and availability) | Manage resources | Multiple copies of computations (round robin is the distribution); removes an instance that already failed | "Load balancer and multiple copies of computations" | W |
| Redis as cache | Performance | Manage resources | Maintain multiple copies of data (Mantener múltiples copias de datos) | "Cache = an implementation of multiple copies of data" | W |
| Redis, shared state | Enables performance and availability | None | Stateless service with the state outside the instance | "Compute copies must not keep state; state goes to a common store" | W |
| Bull (Redis as a queue) | Performance; availability with retries | Manage resources; Control resource demand (Controlar la demanda); Recover from faults | Introduce concurrency (queue + workers); alternative: Limit event response (Limitar la respuesta a eventos, fire and forget); Retry | Queue: Introduce concurrency; "asynchronous connector = Bull... limit event response" | W; Bull `attempts` is Ext |
| RabbitMQ (exchange = broker) | Performance, decoupling, availability | Same as Bull; with Pub/Sub, Modifiability, Reduce coupling (Reducir acoplamiento), Use an intermediary (Usar intermediario) | Introduce concurrency; Retry; Pub/Sub pattern; ACK and redelivery placed under "recovery", exact tactic not well established | A technology, never a tactic | W/L |
| IQueue + queue factory + `QUEUE_TYPE` | Modifiability | Defer binding (Diferir enlace) | Defer binding (switch Bull and Rabbit without touching the pipeline) | "Defer binding in configuration" | W |
| `.env` + dotenv | Modifiability | Defer binding | Defer binding (configuration without recompiling) | Same | W |
| ORM (Sequelize, TypeORM, Prisma) | Modifiability / portability; security | None | No specific tactic; decision recorded in an ADR | "Decision documented in an ADR with pros and cons" | W/L |
| Direct driver (`pg`) | Performance (little overhead) | None | None | Trade-off of the data-access ADR | L |
| MongoDB / Mongoose | Modifiability (schema and validations in the application, change without migrations), with write performance second: working reading [ASSUMPTION], not firmly established | None | No tactic assigned | Trade-off of the database ADR | W for the facts (schema freedom, fast inserts); L for the attribute |
| K6 | Performance (verifies, does not improve) | None | Not a tactic: load tests with P95 thresholds | "Performance evidence" | W |
| Docker (images, Compose) | Deployability; availability (restart, health checks) | Deployability: Managed deployment system. Availability: Recover / Detect faults | Package dependencies with consistent versions (Empaquetar dependencias); Reintroduction; Ping/echo | "Docker, deployability, package dependencies" | W for the attribute; L for "package dependencies", for health check as ping/echo and for restart policy as reintroduction |
| Elasticsearch + Kibana (logs, metrics) | Observability | Mapping to "monitor": not well established | Logs outside the instance; "it is an excuse", any distributed logging tool works | Advice, not a requirement | W (concept) / L (tactic) |
| JWT, OAuth 2.0, OIDC | Security | Resist attacks (Resistir ataques) | Authenticate actors (Autenticar actores) / Authorize actors (Autorizar actores), as tools; the JWT signature also covers Verify message integrity (Verificar integridad de mensajes, under Detect attacks) | See [security.md](skill-architecture-quality-attributes://references/security.md) | W |

## 3. Quick answer: "name a technology that solves X"

**Use when**: the requirements ask for a technology for a given attribute; answer always in chain form.

| X | Answer (attribute, category, tactic, tool) |
|---|---|
| Availability | Recover from faults, Reintroduction: PM2 or Docker restart policy. Detect faults: Ping/echo, Heartbeat: health checks. Queue with ACK and Retry. Load balancer |
| Performance | Manage resources, Multiple copies of computations: PM2 cluster / NGINX. Multiple copies of data: Redis. Introduce concurrency: queue (RabbitMQ / Bull), webhook |
| Modifiability | Defer binding: `.env`, IQueue |
| Security | Authenticate / Authorize actors: JWT, OIDC |

## 4. Node.js: event loop, one thread, concurrency without threads

**Use when**: you justify Node for an I/O-heavy service or must explain how a single thread serves many concurrent requests.

**What it is.** A server-side JavaScript runtime (2009, Ryan Dahl, on V8), event-based, asynchronous with non-blocking I/O, single-threaded. Parts: V8, libuv, native modules, npm, EventEmitter.

**How it works.**

1. "JavaScript is single thread. It works on one thread... but it has asynchronous behavior." Single thread means one task at a time; two tasks cannot run in parallel.
2. Concurrency does not need multiple threads: "you can send one with a single thread, and while it loads send another". Several users hitting an endpoint are several tasks at once, with or without threads. Asynchrony = not waiting for another task; concurrency = several tasks in progress in machine time.
3. V8 processes the code (TypeScript transpiled to JS) and decides whether to run each instruction now. libuv handles asynchrony; its core is the event loop, "a big clock": Node decides "do I process this right away or send it to the freezer?" until there is something to answer.
4. Blocking work (file system, network, process) goes to internal worker threads that Node manages itself: "we have no way to start a thread from JavaScript".
5. Synchronous code runs first; a `setTimeout` callback of 0 ms waits in the callback queue until the synchronous code ends.
6. `await` does not block the main thread: the wait is resolved in libuv and the event loop resumes when the database answers. JavaScript's mechanisms for asynchronous code: promises and async/await.

**Architectural consequences.**

- One instance per process: for more compute, use PM2.
- Stateless service.
- Queues outside the instance: a pipeline with an in-memory queue loses everything if Node dies.
- A long synchronous CPU-bound operation blocks the event loop: this follows from "the callback queue is only consumed when synchronous code finishes", but it is not stated here as a rule [BEYOND THIS GUIDE].

**Attribute and tactic.** Performance for I/O workloads. The literal mapping of "Node" to Introduce concurrency is not well established. Established readings agree that the proper mechanism for concurrency is clustering, and that asynchronous programming gives a similar effect: one accepts "it cannot be done because they use asynchronous programming"; another clarifies "the effect is similar, but it is not concurrency"; a third says "it is not the common mechanism, a similar effect can be achieved with async/await; other languages allow threading". This is in tension with the statement above that concurrency does not require multiple threads. Working conclusion: name non-blocking I/O, and for the tactic mention clustering or PM2.

**How to phrase it.** "Node.js offers non-blocking I/O with one thread, event loop and libuv; for more compute, processes are added with PM2 (multiple copies of computations)."

**What to draw (if asked for Node's architecture).** A C&C view with event loop, callback queue, libuv and worker threads, and the operating system, with connectors for I/O delegation and callbacks. Which pattern abstracts each OS's native implementation is not settled; working answer [ASSUMPTION]: Adapter / intermediary (modifiability and portability), whose elements belong to the module structure. Some sources call libuv an Adapter / OS abstraction layer; this guide describes it as the asynchrony manager with the event loop and internal worker threads. Declare the assumption.

## 5. Express (and Zod validation)

**Use when**: you place the HTTP entry point of a Node service in a view or describe request validation.

- Provides the HTTP connection and endpoints; the web server lives inside the program (unlike IIS or Tomcat). In production it runs under PM2 or Docker, not with `npm start` or `ts-node`.
- In the livestock fair registration case, the Express server validates with Zod: if invalid, 400 with the errors; if valid, it enqueues and responds 200 immediately (fire and forget).
- An Express middleware (`req, res, next`) is where the JWT demo verifies the token.
- Attribute: none fixed; it is the presentation layer. A technology, not a tactic.

## 6. PM2

**Use when**: a Node service must use several cores or keep serving when a process dies.

**What it is.** "PM2, which is for Node.js processes in production." A configuration file declares "this Node.js application has three instances, cluster mode"; those instances share the same port. It starts, stops, restarts and lists processes, offers `pm2 logs`, and restarts on a memory limit with `ecosystem.config.js`.

**Attributes and tactics.**

- "PM2 will let us work on performance with load balancing, horizontal scaling or introducing multiple compute instances, and also work on availability. Performance and availability would be the PM2 thing."
- Performance: Manage resources, Maintain multiple copies of computations.
- Availability: Recover from faults, Reintroduction ("if an instance goes down, being able to reintroduce it"), and Active redundancy. An established reading: "Multiple copies of computations and Active redundancy (load balancer)"; "Performance and availability".
- Mapping PM2 only to performance is incomplete; omitting the tactic name ("PM2 improves performance") weakens the argument.

**Cluster vs fork + NGINX.**

| | PM2 cluster | PM2 fork + NGINX |
|---|---|---|
| Ports | The same port | Different ports |
| Who balances | PM2 ("if we go with cluster mode, yes") | NGINX ("PM2 there only starts the instances") |
| When | Same machine or VM | Different, independent hosts |

Neither is "the correct one"; for the scope of this guide "PM2 will be more than enough".

**Limits to state.**

1. No autoscaling: "PM2 will not do autoscaling. Something can be configured, but it does not do that autoscaling." Fix a number of instances to show the service can scale.
2. Stateless service: "it can be handled by a load balancer and follows the REST principle... no sticky session, it does not store information in the session".
3. One machine: "PM2 is really useful when I have to start several processes on a single machine."
4. Logs always go to disk: configure a cap so the disk does not fill.

**Deployment.** PM2 "allows keeping applications always active and reloading them without any downtime, and makes common administration tasks easier". It reduces deployment downtime; no deployability tactic is assigned to it here. Some sources attribute the tactic Monitor to PM2; this guide says reintroduction.

**Evidence.** Show the PM2 Monitor and the K6 metric.

## 7. Load balancer, NGINX and K6

**Use when**: you replicate a backend behind a balancer and need to justify how many instances.

**Load balancer.** With two or more instances the question "which one gets each request?" appears: "I need a load balancer". Many algorithms; the simplest is round robin ("one, two, one, two"). If you add an instance, tell the balancer and rerun K6. A balancer can remove a failing instance from the rotation, but it has to fail first. Condition: stateless service. Do not oversize: "10 instances just in case" costs and complicates.

**NGINX.** "It is a reverse proxy": routes from outside to inside (a normal proxy manages outgoing traffic). In a blue-green anecdote, "the NGINX pointer" was switched to the new copy.

**Chain.** Performance, Manage resources, Multiple copies of computations; shared with availability (reconfiguration). Adding instances of a backend with a single database is Multiple copies of computations.

**K6.** A load testing tool: thresholds (P95: "95 % of my requests must respond within so many ms, otherwise it errors"), scenarios with virtual users (VUs) that ramp up or down, and reports. P95 instead of average because it leaves out outliers. Use it to decide how many instances, and to justify that scaling was not worth it. Efficiency vs scaling: if it already fails with a small sample, the problem is efficiency and scaling will not fix it. K6 is not a tactic; it verifies performance.

**Pitfalls.** Calling K6 a tactic; confusing P95 with the average; oversizing without measuring.

## 8. Bull, RabbitMQ and IQueue

**Use when**: work can be deferred to background workers, consumers must be decoupled from producers, or the queue implementation must stay swappable.

**Bull.** Redis used as a queue: `queue.add(...)` publishes and `queue.process(...)` consumes ("a disguised listener"). "Not industrial like Rabbit"; a smaller-scale option, justifiable if a Redis is already deployed. Bull retries (`attempts: 3`) come from other sources [BEYOND THIS GUIDE].

**RabbitMQ.** A message broker; in Pub/Sub the broker is the exchange, which routes by routing key or broadcasts. With a durable queue bound to the consumer, "even if the consumer is down, there will always be" messages waiting; the "radio" model loses messages if you are not subscribed. In the pizzeria example: six containers in Docker Compose, the order is confirmed with ACK; if the cook dies without ACK, the order is redelivered; "the process went down and Docker ran it again".

**IQueue and queue factory.** A queue factory (factory method) creates queues and returns an `IQueue`, "not a Rabbit queue and not a Bull queue either": the pipeline does not depend on the implementation; the type is chosen with `QUEUE_TYPE` in `.env`. Tactic: Modifiability, Defer binding.

**Tactics a queue implements (with the chain).**

| Use of the queue | Chain |
|---|---|
| Background consumption; several consumers on one queue (competing consumers) | Performance, Manage resources, Introduce concurrency |
| Webhook | "A webhook, remember this too, would be Introduce concurrency"; another accepted reading classifies it as the Pub/Sub pattern (maintainability, modifiability or performance). Mention both readings |
| Fire and forget ("I give you 200 and I receive, I cut there") | Performance, Control resource demand, Limit event response (Manage work requests also accepted; see [performance.md](skill-architecture-quality-attributes://references/performance.md)) |
| Retries | Availability, Recover from faults, Retry: "a retry can be programmed. From the queue or whatever. But we do not have to talk about Rabbit." Unlimited re-enqueuing creates poison messages: limit retries and move to a DLQ (see [patterns.md](patterns.md)) |
| Pub/Sub with the broker in the middle | Modifiability, Reduce coupling, Use an intermediary |

**Established technology choices.** For asynchronous communication between Node applications: "BULL or Rabbit". To implement Pub/Sub: "bull and redis".

**Costs for the (-) of the ADR.** Temporal consistency ("it gave me 200 but it is not there yet"), complexity, monitoring the queue and the workers.

**Pitfalls.** Answering the technology as the tactic; saying retry is performance. For several consumers on one queue, Introduce concurrency is the accepted answer and Multiple copies of computations also counts; for a backend replicated behind a balancer, it is Multiple copies of computations.

## 9. Redis: cache and shared state

**Use when**: a recurring, heavy query hits the database for many users, or replicated instances need shared state.

**What it is.** An in-memory, key-value, non-relational store (lack of ACID was stated for Mongo; for Redis it is an [ASSUMPTION]). No complex queries or joins between tables; "its strength is working distributed". Commands to know exist: `set`, `setex`, `get`, `del`, `keys`.

**Read pattern.**

1. Look in the cache.
2. If missing, go to the relational database.
3. Before returning the JSON, store it in the cache for next time.

**When to cache.** For a recurring and heavy query (a complex join, a slow query) with many users: "the need really has to arise"; first try other measures such as optimizing the queries. Not because the database is slow: caching is "one of the solutions" to stop hitting the database with the same thing. What to store: highly requested data, stable values, results of heavy queries; the key identifies the data; never passwords. Say what is cached and that it is identifiable by key.

**Risk: stale data.** Controlled with TTL (time to live), set when writing the value; after that time the value is invalidated and must be refreshed. Memory is expensive.

**Shared state between instances.** If another instance starts, the memory of one is useless to the other; if the instance dies, everything is lost: "we must not keep state in the instance's own memory". Redis is one option, "not only Redis". If compute copies keep their own state, "it impacts negatively"; the solution is "a commonly accessed database, e.g. MongoDB or Redis".

**Chain.** Performance, Manage resources, Maintain multiple copies of data (the cache is an implementation, not the tactic). A variant in another accepted reading: Redis persisting to disk. For read-heavy access to complex objects by a unique key with relatively small data: "Redis for being key-value and in memory. It could be a NoSQL."

**Pitfalls.** Putting Redis as the tactic; caching without need; caching without saying what. Some sources give Redis a Pub/Sub role; that is not covered here (Bull on Redis and RabbitMQ are the established choices for Pub/Sub).

## 10. ORM vs direct driver

**Use when**: you write the data-access ADR.

| Option | Advantages | Disadvantages |
|---|---|---|
| Direct driver (`pg`): embedded SQL over a pool, no mapping or migrations | Performance | Repetitive SQL, manual mapping, coupled to Postgres, injection risk if parameters are concatenated |
| ORM (Sequelize, TypeORM, Prisma): object-relational mapping, migrations, abstracts SQL | More modifiable (DBMS-agnostic, never 100 % transparent); prevents injection | "The simpler the ORM, the more it does behind the scenes and the less control you have"; "never give the ORM the authority": controlled, versioned migrations in production |

- Decide ORM, direct connection or non-relational database with an ADR; expect to do something directly on the database without ORM; do not mix ORMs.
- Attribute: modifiability / portability and security; "not a specific tactic: decision with ADR". As a decision it belongs in an architecture ADR only if it affects attributes and structure; "I will use an ORM" alone is a design decision [ASSUMPTION about its framing in an ADR].
- The N+1 performance cost is [BEYOND THIS GUIDE].
- Structure to document the use: modules (uses or layers), because data access is a code element [ASSUMPTION].

## 11. MongoDB vs SQL; populate vs join

**Use when**: you write the database ADR (relational vs document store).

**MongoDB and Mongoose.** A document database whose only constraints are indexes; "the constraints we establish are with Mongoose". Mongoose is an ODM, not an ORM; its validations run at runtime in the application, not in the database. A raw endpoint can insert a document without a country and the database accepts it; repeating the email fails because of the unique index.

| | Non-relational (MongoDB) | Relational (SQL) |
|---|---|---|
| Advantages | Schema freedom (no migrations), faster inserts, lower cost, good for MVP or uncertain structure | Fixed structure, transactionality, ACID, many relations ("it will get the most out of it") |
| Disadvantages | No ACID or transactions (referential integrity is up to the application); inefficient filters and searches | Migrations when the schema changes |

- Decide with an ADR; a single database is not mandatory.
- `populate` vs join: populate triggers several queries (estimated three, with doubt whether Mongoose fetches them at once); a relational join is one query; `aggregate` (group, lookup, project) filters in memory without a query planner. Mitigations: indexes, denormalization, precomputation.
- Using a non-relational database as if it were relational "out of laziness" is doing things wrong.
- Attribute favored by Mongoose: modifiability (schema changes without migrations) is a working reading [ASSUMPTION], not firmly established. No tactic assigned. CAP is not needed.

**Pitfall.** "Mongoose guarantees the database has no invalid documents" is false: it validates only at runtime in the application.

## 12. Docker

**Use when**: you need consistent environments and dependencies for deployment, or automatic restart and health checks.

**Scope.** Not in depth: Compose to start Redis, Mongo, RabbitMQ and the API; a Dockerfile from Alpine; restart policy and health checks in the pizzeria. "It runs with Docker without problem, it can be deployed with Docker." In the pizzeria: six containers, each with its process; health checks query each service; when a cook dies, "Docker ran it again" and RabbitMQ redelivered the order.

**Attribute and tactic.**

- Deployability, Managed deployment system, Package dependencies with consistent versions: the established reading for "containers to respond quickly to new requirements and minimize dependency problems" is deployability. With versioned images: rollback and blue-green. See [deployability.md](skill-architecture-quality-attributes://references/deployability.md).
- Availability (defensible variant): restart policy as Reintroduction ("a restart policy that tells the Docker engine to run again a process that went down"); health checks as Ping/echo or Heartbeat. Classifying the restart policy as reintroduction is a less common reading (L).
- Autoscaling is not required.

## 13. ELK: logs outside the instance

**Use when**: the system runs several instances and you need logs, metrics and alerts that survive an instance.

- Why not in the instance: if the server dies, access to the log is lost; with several instances behind a balancer, "where do I have the logs? Is it convenient to have them in each one?"; storing them there "is like managing state": instances are disposable, and logs "should be somewhere else".
- What to store: timestamp ("if there is no time there, forget it"), description of the flow and where it was generated, input and output, detail level and severity (info, warning, error). In microservices, traceability per request.
- Metrics, dashboards and alerts: named numbers and their evolution (peak hour, queue worker lag); "the system has to speak for itself".
- Elasticsearch handles documents (indexes) over HTTP and is partition tolerant; Kibana visualizes logs and dashboards. "Kibana is an excuse, Elasticsearch is an excuse. What we want is to invite you" to use any distributed logging tool. It runs with Docker Compose.
- Attribute: observability (an addition to the long list of attributes). The mapping to the detection tactic Monitor is not well established [BEYOND THIS GUIDE on the tactic]. Advice, not a requirement.
- Pitfall: leaving logs in the instance or relying on `console.log`.

## 14. JWT, OAuth 2.0 and OIDC

**Use when**: you implement the security tactics of authenticating and authorizing actors, for example behind a Gatekeeper or with a federated identity provider.

- Attribute: security. Category: Resist attacks. Tactics: Authenticate actors / Authorize actors; they are tools, not tactics: "JWT is not a tactic [...] it is a tool".
- The JWT signature also covers Verify message integrity (under Detect attacks).
- JWT is verified in an Express middleware in the demo; both Gatekeeper and federated identity can use JWT as the token mechanism (see [patterns.md](patterns.md)).
- Some sources map JWT to scalability; here it is security. Details in [security.md](skill-architecture-quality-attributes://references/security.md).

## 15. Pitfalls

**Use when**: reviewing a tactics-to-technology mapping.

| Pitfall | Correct reading |
|---|---|
| Answering the technology as the tactic | "RabbitMQ would not be a tactic" |
| Mapping PM2 only to performance | Performance and availability |
| Proposing PM2 as autoscaling | "PM2 will not do autoscaling" |
| Forgetting the stateless condition | With sticky sessions or in-memory state you cannot balance or reintroduce; state goes to a common store |
| Oversizing instances "just in case" without measuring with K6 | Measure, then decide |
| Putting Redis as the tactic; caching without saying what | Redis implements Multiple copies of data; say what is cached and its key |
| Caching without need | "The need really has to arise"; optimize queries first |
| "Mongoose guarantees no invalid documents in the database" | It validates only at runtime in the application |
| Using a non-relational database as relational | Done "out of laziness" |
| Logs in the instance or only `console.log` | Logs go outside the instance |
| Calling K6 a tactic or confusing P95 with the average | K6 verifies; P95 excludes outliers |
| Saying retry is performance | Retry is availability; the deferrable-work queue is Introduce concurrency |
| Choosing technologies inside the ADR | "I will use Node.js, Strategy, Rabbit" are design decisions |

**How to explain well.** Each technology answer carries attribute, tactic, how it improves this case, and the trade-off ("in-memory state is not shared", "eventual consistency"); never a generic definition disconnected from the requirements. "Not suitable for CPU-bound" is [BEYOND THIS GUIDE].

## 16. Self-check

**Use when**: you want to verify you can map technologies to tactics without looking.

1. **A backend returns 500 errors when requests grow. Answer with attribute, category, tactic and technology.** Performance, Manage resources, Maintain multiple copies of computations; PM2 in cluster mode, or PM2 fork with NGINX as balancer. The service must be stateless and the number of instances decided with K6, without oversizing.
2. **Describe a scenario where PM2 applies; two attributes and one tactic each.** [ASSUMPTION for the values] A stateless Node API receiving delivery reports from mobiles, with peaks at shift close, on a multi-core server, that must not stay down if a process dies. Performance, Manage resources, Multiple copies of computations (PM2 cluster: N instances on the same port). Availability, Recover from faults, Reintroduction (PM2 restarts the dead instance; the others keep serving: active redundancy). Limits: no autoscaling, one machine, stateless required.
3. **Which tool implements a cache? When to cache with Redis, which tactic, which risk?** For recurring heavy queries with many users, once the need arises and after optimizing queries. Performance, Manage resources, Maintain multiple copies of data. Risk: stale data, bounded with TTL (`setex`); memory is expensive; never passwords.
4. **Is RabbitMQ a tactic? Which tactics does a queue implement?** No, it is the implementation. A queue with workers applies Introduce concurrency (or Limit event response for fire and forget); with retries, Availability, Recover from faults, Retry; the Pub/Sub pattern adds Modifiability, Reduce coupling, Use an intermediary.
5. **Two instances consume the same queue; on failure a consumer re-enqueues. Attributes, tactics, poison messages.** Performance (throughput), Manage resources, Introduce concurrency (competing consumers); Multiple copies of computations also valid; side effect active redundancy. Costs: order lost, idempotency needed, bottleneck moves to the database. Retry: Availability, Recover from faults, Retry. Poison messages loop forever; limit retries and move to a DLQ to recover them without deleting.
6. **ORM or ODM: advantages, Node package, attribute favored by Mongoose, what to document.** Sequelize, TypeORM or Prisma (ORM); Mongoose (ODM). Mongoose: schema, validations and simple relations in the application at runtime, without ACID; favors modifiability (working answer). The driver performs better but has repetitive SQL, manual mapping, injection risk and DBMS coupling; the ORM maps, migrates, abstracts and prevents injection at the cost of control. Document with an ADR; do not mix ORMs.
7. **When MongoDB and when SQL? populate vs join?** Mongo: changing schema, fast inserts, small relations, MVP. SQL: fixed structure, ACID, many relations. populate triggers several queries, a join is one; aggregate filters in memory; mitigate with indexes, denormalization, precomputation.
8. **Synchronous vs asynchronous producer-consumer communication, one technology each, and three scenarios: low latency with result; large volumes over certainty of response; hard deadlines (a boiler valve).** Synchronous: the producer waits for the answer in the same call (temporal coupling); HTTP with Express. Asynchronous: the producer leaves the message in an intermediary and continues; RabbitMQ (exchange, durable queue, ACK) or Bull on Redis. Low latency: synchronous, no hop through a broker. Large volumes: asynchronous queue (Introduce concurrency or Limit event response), at the cost of temporal consistency. Hard deadlines: neither as a guarantee, since a queue does not ensure when a message is consumed and Pub/Sub raises latency without guaranteeing it (the "not for real time" reading is an [ASSUMPTION]).
9. **Which tool already solves the availability tactic Reintroduction? Name technologies for availability in chain form.** Recover from faults, Reintroduction: PM2 or Docker restart policy. Detect faults: Ping/echo, Heartbeat: health checks. Queue with ACK and Retry. A balancer that removes the failed instance (reconfiguration, with active redundancy).
10. **How can Node have one thread and be good at asynchronous I/O?** V8 runs the JS; libuv and its event loop delegate blocking work to internal worker threads and return results via the callback queue, which runs when synchronous code ends; await does not block the main thread. For more compute, add processes with PM2.
