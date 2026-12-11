# ADR Format: What an Architecture Decision Is and How to Record It

This reference explains what an Architecture Decision Record (ADR) is, how to tell an architecture decision from a design or tool choice, and how to write one that holds up: the accepted template, field-by-field guidance, trade-offs, alternatives, status, good and bad examples, pitfalls and a self-check.
Use it in the design step "Record architecture decisions (ADRs)", right after you have identified the dominant quality attributes and chosen an architectural style. Reusable decisions are in [decision-catalog.md](decision-catalog.md); complete worked ADRs are in [adr-examples.md](adr-examples.md).

Conventions: "(elaboration)" marks a detail added on top of the requirements; it is not part of the problem statement. [ASSUMPTION] marks a declared assumption; [BEYOND THIS GUIDE] marks content that goes beyond the method described here.

## 1. What an ADR is and why it exists

**Use when**: you need to explain to a team (or a reviewer) why the architecture is the way it is, not just what it is.

- An ADR is an Architecture (or Architectural) Decision Record, an "architecture decision document" (documento de decisión de arquitectura). It states the goal, the state of what is being analyzed, and the pros and cons, so that the author is forced to ask: "if I do this, what trade-off am I making? What really improves and what hurts me?"
- Why it exists: there is no other way to transmit the "why". "Because I said so" ("el porque sí") is not valid in architecture. If there is an ADR, there is analysis, an argument and a trade-off.
- Correctness criterion: there is no "wrong" decision as long as the ADR is complete and argued with the theory. Different teams can reach different, equally valid decisions; what is judged is the coherence of the argument.
- It is the evidence that a team actually made a decision (as opposed to drifting into one).
- Common practice (not a strict rule): ADRs are stored numbered in an ADR folder in the git repository next to the code, usually in Markdown. Other delivery formats are acceptable if requested.
- The architect's role makes this necessary: the architect is a role, not "the boss of the developers"; in modern organizations teams decide together with the architect, and the architect's authority comes from how well the analysis is argued. Neither a book nor a senior person is a valid argument from authority: "It is enough to argue it."
- First law of software architecture (Ford and Richards, *Fundamentals of Software Architecture*): "Everything in software architecture is a trade-off." Corollary: "If an architect thinks they have discovered something that isn't a trade-off, more likely they just haven't identified the trade-off yet." This is why every ADR must state what is given up.
- Kruchten: "The life of a software architect is a long and sometimes painful succession of suboptimal decisions taken partly in the dark." Decisions are taken by imagining scenarios; after the debate, sometimes the architect simply has to decide. The quote explains why decisions are suboptimal and must carry trade-offs; it is not a reason to avoid debate.
- "Short blankets" (sábanas cortas): pulling one attribute up uncovers another. Something very performant can conspire against modifiability; something very secure can be less usable. So you favor one or two "top" attributes and declare what you sacrifice, and the ADR is where that sacrifice is written down.
- ADRs are one of the five elements the architect uses: architecturally significant requirements (ASR), structures and views, tactics and mechanisms, architectural styles or patterns, and decision documentation (ADR).

## 2. Deciding whether a decision is architectural

**Use when**: you have a candidate decision and must check it deserves an ADR (and is not a design detail, a tool choice or something unrelated to the problem).

### 2.1 Definitions

- Architecture decision (decisión de arquitectura): a strategic decision that normally involves trade-offs between quality attributes, impacts one or more structures, and impacts the selection of technologies. The technology is a consequence of the structural decision; "I will use Node.js" on its own is still a tool. Typical questions that justify an ADR: "why a modular monolith?", "why service-oriented?".
- Second formulation: architecture decisions affect structures, components and their relationships, and through them the quality attributes. Design decisions (decisiones de diseño) address functionality and the internal responsibilities of components.
- Functional requirements do not determine the architecture: they determine the assignment of responsibilities (SOLID, DIP, design patterns), which is "pure design". Quality attributes define the structure and the main mechanisms. Constraints (restricciones), such as "must run in Chrome", "must run in Docker" or "use Rabbit", are imposed facts: you accept and incorporate them, they leave no decision freedom, so they do not need an ADR of their own.
- Architecture never goes down to implementation: "presenting the language and counting classes, never."
- Typical wording of a problem statement that asks for ADRs: "Write 3 ADRs for the significant architecture decisions behind the proposed architecture. Isolated low-level decisions that do not affect quality attributes or the structure of the system do not qualify."

### 2.2 Counts vs does not count

| Counts as an architecture decision | Does not count (design, tool, isolated, or unrelated to the case) |
|---|---|
| Choosing a tactic for an attribute and its structural consequence: tailor interface, a message queue with workers, reducing coupling | "I will use Node.js", "I will use Strategy", "I will use Rabbit" |
| Choosing or discarding a style (modular monolith, service-based, SOA, microservices) with its trade-off | Something unrelated to the dominant attributes and chosen style. A typical example: federated authentication "that has nothing to do with it". An identity ADR is valid only if the requirements push for it (for example, a statement that names "authentication providers") |
| A decision the architect communicates to the team: "I have to solve this problem, and that is why we will take this kind of decision" | A technology detached from the tactic tree: "RabbitMQ would not be a tactic" |
| The queue at a high level ("a message queue"), not the product | A low-level decision that affects neither attributes nor structure |
| Synchronous vs asynchronous; shared database vs one database per service; modular monolith vs microservices | Trivial choices such as "use TypeScript" or "name variables in English" |

### 2.3 The reasoning path

```
fact in the requirements  ->  worries an attribute
attribute                 ->  pick a tactic of that attribute (attribute -> category -> tactic)
tactic                    ->  architecture decision communicated to the team (what changes in components and relations)
decision                  ->  trade-off (+ / -)
only afterwards, if needed -> "with such implementation, with such technology" -- never detached
```

### 2.4 Apparent tension: ORM or database choice

In a real project, choosing ORM vs direct driver, or the database engine, does require an ADR, while "I will use Node/Rabbit" does not. There is no contradiction: the line is whether the decision affects attributes or structure. The ORM choice is tied to modifiability, so it qualifies; a bare product name does not.

### 2.5 Quick test

Ask these four questions; a "no" to any of them means it is not an architecture ADR:

1. Does it change components, connectors or their relationships (a structure)?
2. Can you name the quality attribute it favors and the one (or the cost) it hurts?
3. Is it tied to a concrete fact of the requirements / problem statement?
4. Does it follow from the dominant attributes and the chosen style (not a free-floating idea)?

## 3. ADR formats

**Use when**: you must choose which ADR layout to use, or reconcile a team template with the minimum format used here.

| Format | Fields | Notes |
|---|---|---|
| A. Extended template | Title, Status, Decision, Context, Options considered, Consequences, Advice | "Options considered: this is important, nobody pays attention to it, but you have to take options, not force one" |
| B. Michael Nygard's template | Title, Status (proposed, accepted, rejected, ...), Context (understandable without prior knowledge), Decision, Consequences (trade-offs) | What matters most: context, decision and consequences |
| C. Minimum format (the working format of this guide) | Context, decision, what it is for, and the trade-off taken, plus one line of options considered ("between this, this and this, we will consider this"). Free format; no separate "discarded" ADR per option; status can just be "approved" | The format used throughout this skill |

Principles behind format C:

- "The ADR is free-form. It is enough that you can state the context, what the decision is, what you did it for, and the trade-off you took."
- On alternatives: one line is enough ("between this and this and this, we will consider this"); you do not need a separate ADR with status discarded for each option. The status can say approved, and that's it.
- Some problem statements ask for a "summarized ADR (only the decision and the justification)" or an "abbreviated ADR (decision and justification)"; others just ask for "3 ADRs". None formally requires status, alternatives or (+/-); keeping them is a safe superset. Never cut the (-), not even in a summarized ADR; the alternatives line costs seconds, so keep it too.
- Useful convention (found in some sources): write the title as verb + concrete decision, e.g. "Decouple communication between services through a REST API". The same sources treat alternatives as part of the ADR, which matches format C. Their characterization of an architecture decision as "costly to reverse" is [BEYOND THIS GUIDE]; this guide defines it as strategic, with trade-offs between attributes, impacting structures.

### 3.1 Where decisions live in Views and Beyond

In the Views and Beyond (V&B) documentation model, architecture decisions are documented in the "Rationale" section (Fundamentos o justificación / Design Rationale) of each view. The elements of a V&B view are: Primary Presentation, Element Catalog, Context Diagram, Variability Guide, Rationale and Related Views. See [structures-and-views.md](skill-architecture-views-uml://references/structures-and-views.md).

## 4. The template

**Use when**: you are about to write an ADR and want the exact layout.

```
ADR-N . <verb + architecture decision>
Status: Approved
Context: <the sentence(s) of the requirements that force the decision>
Decision: <Attribute> -> <Category> -> <Tactic>: <what changes in components and relationships>
Alternatives considered: between <A>, <B> and <C>, <X> is chosen because <one-line reason>
Purpose: <what it is for, tied to the case>
Consequences:
  (+) <gain on the attribute, tied to the case>
  (-) <real cost: complexity, consistency, point of failure, ...>
```

A compact variant of the template folds "Purpose" (para qué) into the decision line; the modelled ADRs list it separately. Both work. The technology does not belong in the decision; if you name it at all, it goes at the very end, after the chain, and is normally deferred to the step "Apply tactics and map to technologies".

### 4.1 Short worked example

```
ADR-2 . Take events that tolerate delay off the critical path with a message queue and workers
Status: Approved
Context: during harvest peaks the requirements separate events that "must be recorded in a
  consistent and auditable way" (lot reception, certificate issuance) from sensor readings that
  "can tolerate some delay or reprocessing".
Decision: Performance -> Manage resources -> Introduce concurrency: delay-tolerant events are
  queued and a worker processes them on the other side of the queue; critical events keep the
  consistent and auditable path.
Alternatives considered: between processing everything inline, scaling the whole service and
  queuing only the deferrable work, queuing the deferrable work is chosen because the harvest
  decides the volume and none of it needs real time. Accepted variant: Control demand ->
  Prioritize events / Limit event response.
Consequences:
  (+) The system "can take it" even with a huge number of events.
  (-) Temporal consistency ("it gave me 200, but it isn't there yet"); more complexity; the
      queue and the workers must be monitorable.
```

## 5. Field-by-field guidance

**Use when**: you have the template but are unsure what good content looks like in each field.

| Field | What to write | What to avoid |
|---|---|---|
| Number and title | `ADR-N`, then verb + concrete architecture decision ("Interpose one adapter per external system", "Replicate only the Booking service behind a load balancer") | A product name as the title ("Use RabbitMQ") |
| Status | "Approved" is enough. Nygard's states (proposed, accepted, rejected) exist, but you do not need a "discarded" ADR for each option | Leaving it out when the format asks for it |
| Context | The fact from the requirements / problem statement that forces the decision, ideally quoted. It must be understandable without prior knowledge. Fact, antecedent, conclusion, briefly | Generic context ("we need to handle the sensors", "we want to improve security") |
| Decision | The chain attribute -> category -> tactic, then what changes in components and relations (which component is added, what sits between whom, what is synchronous and what is queued). Tell the reasoning: "I need to adapt two systems; how? with this; what is it about? this" | A loose tactic with no attribute or category; a pattern or technology in place of a tactic; just naming the tactic |
| Alternatives considered | One line: "between A, B and C, X is chosen because ..." | A separate ADR per rejected option; reintroducing an option you discarded earlier when choosing the style |
| Purpose (para qué) | The goal in terms of the case ("no server processes in the moment what does not need real time") | Restating the tactic name |
| Consequences | Two columns: (+) and (-), each tied to this decision and this case | An empty (-) column; generic costs |

Rules for the decision field:

- Always join the three levels (attribute, category, tactic). A decision missing one of them is incomplete.
- Categories are not tactics. "Manage resources" (Manejar / gestionar recursos; alias "administrar recursos") is the performance category; "Introduce concurrency" (Introducir concurrencia) is the tactic. Inside Integrability -> Coordinate there is also a tactic called "manage resources" (gestionar recursos), which is a different thing.
- Patterns are not tactics: Gatekeeper, Pub/Sub, CQRS and Circuit Breaker are patterns. Technologies are not tactics: JWT, OAuth, RabbitMQ, Bull, PM2, Redis. The tactic goes in the chain, and only afterwards the pattern or technology.
- When using tailor interface, say it "reduces the syntactic and semantic distance": naming the effect makes the purpose explicit.
- One decision per ADR. Do not bundle instances, cache, replica and autoscaling into one ADR.

## 6. The attribute -> category -> tactic trees (for the decision line)

**Use when**: you need the exact tactic name and its category to write the decision chain.

Full trees with explanations live in [tactics-overview.md](skill-architecture-quality-attributes://references/tactics-overview.md). This is the one-page version used to write ADRs.

| Attribute | Category | Tactics |
|---|---|---|
| Performance (Performance) | Control resource demand (Controlar la demanda) | Limit event response (limitar la respuesta a eventos, fire and forget); Manage work requests / manage event rate (gestionar solicitudes); Prioritize events (priorizar eventos); Reduce computational overhead (reducir sobrecarga); Increase resource efficiency (aumentar la eficiencia); Bound execution times (acotar tiempos de ejecución, book only) |
| Performance | Manage resources (Manejar / gestionar recursos) | Introduce concurrency (introducir concurrencia); Maintain multiple copies of computations (mantener múltiples copias de cómputo); Maintain multiple copies of data (mantener múltiples copias de datos); Increase resources (incrementar recursos, vertical); Bound queue sizes (acotar el tamaño de las colas, book only); Schedule resources (planificar recursos) |
| Availability (Disponibilidad) | Detect faults (Detectar defectos / fallas) | Monitor, Ping/Echo, Heartbeat, Timestamp, Condition monitoring, Sanity checking, Voting, Exception detection, Self-test |
| Availability | Recover from faults: preparation and repair (Recuperarse: preparación y reparación) | Redundant spare (active / passive / cold), Rollback, Exception handling, Software upgrade, Retry, Ignore faulty behavior, Graceful degradation, Reconfiguration |
| Availability | Recover from faults: reintroduction (Recuperarse: reintroducción) | Shadow, State resynchronization, Escalating restart, Nonstop forwarding |
| Availability | Prevent faults (Prevenir defectos / fallas) | Removal from service, Transactions, Predictive model, Exception prevention, Increase competence set |
| Modifiability (Modificabilidad) | Increase cohesion (Aumentar cohesión) | Split module (dividir módulo); Redistribute responsibilities (redistribuir responsabilidades) |
| Modifiability | Reduce coupling (Reducir acoplamiento) | Encapsulate (encapsular); Use an intermediary (usar un intermediario); Abstract common services (abstraer servicios comunes); Restrict dependencies (restringir dependencias) |
| Modifiability | Defer binding (Diferir enlace) | Component replacement; Parameterization; Configuration-time binding (configuration files); Resource files; Discovery; Interpret parameters; Polymorphism; Aspects; Shared repositories (the last two are less common). Some summaries also list plugins and pub/sub here |
| Integrability (Integrabilidad) | Limit dependencies (Limitar dependencias) | Encapsulate; Use an intermediary; Restrict communication paths (restringir caminos de comunicación); Adhere to standards (adherir a estándares); Abstract common services |
| Integrability | Adapt (Adaptar) | Discover (descubrir); Tailor interface (adaptar a medida; say "reduces syntactic and semantic distance"); Configure behavior (configurar comportamiento) |
| Integrability | Coordinate (Coordinar) | Orchestrate (orquestar; variant: choreography); Manage resources (gestionar recursos) |
| Security (Seguridad) | Detect attacks (Detectar ataques) | Detect intrusion; Detect service denial; Verify message integrity; Detect message delay |
| Security | Resist attacks (Resistir ataques) | Identify actors; Authenticate actors; Authorize actors; Limit access; Limit exposure; Encrypt data; Separate entities; Change default settings |
| Security | React to attacks (Reaccionar a ataques) | Revoke access; Lock computer; Inform actors |
| Security | Recover from attacks (Recuperarse de ataques) | Maintain audit trail; Restore (see also availability) |

## 7. Writing trade-offs (+ / -)

**Use when**: you are filling the Consequences field, or a reviewer says your ADR is a "happy little story".

"The trade-off is where an ADR earns its value. Very often this is what fails." "It is not all rosy, it has to be something with judgment." A tailor-interface ADR easily turns into a "happy little story" (cuentito feliz); the real question is: what are the consequences? On the queue ADR: "not only the happy path, which must be right, but also: 'hey, but look at such and such'."

Rules:

1. Always two columns: (+) in favor and (-) against. If the (-) is empty, the ADR is wrong.
2. Express the cost in attributes or structure, not generalities: another attribute that drops, new complexity, a point of failure, consistency, monitoring ("short blankets").
3. Tie the cost to the concrete decision: which new component, which inconsistency window, which module concentrates the risk; not the tactic in the abstract.
4. Naming the tactic is not enough; tell the reasoning.
5. Keep the same criterion across answers: what you discarded when choosing the style does not come back as the alternative architecture, and an ADR must not contradict the style choice.
6. Fact, antecedent, conclusion, briefly.
7. Side effects on a non-chosen attribute can be listed as (+), labelled as side effects (e.g. "side effect on availability, not the chosen attribute: if one instance falls, the balancer uses the others"). Do not claim benefits the structure does not deliver (e.g. fault isolation with a shared database).

Commonly named costs, to build the (-) column:

| Decision, tactic or pattern | Named costs |
|---|---|
| Tailor interface | New component; one interface per integration; extra point of failure |
| Message queue / fire and forget | Temporal consistency ("it gave me 200, but it isn't there yet"); more complexity; monitoring the queue and workers |
| Reduce coupling (encapsulate, intermediaries) | More complex solution; possible point of failure; worse performance depending on the case |
| Abstract common services | Concentrates everything in one module: if it changes, it affects everyone who uses it |
| CQRS | Complex, many points of failure, apply it only to parts, synchronization, data freshness |
| Pipes and Filters | Complexity; asynchrony (not suitable for interactive use); error handling; latency between queues |
| Modular monolith | A single deployment affects everyone; fragile isolation; single point of failure |
| Service-based | Accidental couplings; migrations if the database is shared; less autonomy |
| Microservices | Observability, operational complexity, distributed data, costly communication |
| SOA with ESB | Single point of failure; latency; heavy standards |
| ORM | Less control: "the simpler it is, the more it does behind your back" |
| Redis cache | Stale data (TTL); expensive memory; never credentials |
| More defenses (fault prevention) | Complexity, latency and cost |

## 8. The alternatives line

**Use when**: you are writing "Alternatives considered" and want it to strengthen, not weaken, the ADR.

- One line inside the ADR: "between A, B and C, X is chosen because <reason from the case>". Three options is the usual shape.
- In a project deliverable, options considered are mandatory ("you have to take options, not force one").
- Do not write a separate ADR with status "discarded" for each option.
- The reason must come from the requirements (e.g. "because the requirements say part of the events tolerate delay").
- Coherence: an option you discarded when choosing the style (e.g. microservices discarded because of team size) must not reappear later as the alternative architecture.
- Typical triads used in the worked ADRs:

| Decision | Typical alternatives line |
|---|---|
| Adapter per external system | require a standard from the external systems, a central ESB, or one adapter per system |
| Queue with workers | process everything synchronously, scale instances, or queue the deferrable work |
| Split into domain services | keep the monolith, a modular monolith, or coarse-grained services |
| Replicate one service | replicate the whole application, autoscaling, or replicate only the hot service with a fixed number of instances |
| Read projection | more database instances, a simple cache, or a read projection fed by events |
| Data access between services | direct database access, or the owning service's REST API |

## 9. Status

**Use when**: you must fill the Status field or explain the lifecycle of an ADR.

- Nygard's template lists states such as proposed (propuesta), accepted (aceptado) and rejected (rechazado).
- In the minimum format the status can simply say "Approved" (aprobado). Alternatives are recorded in the alternatives line, not as rejected ADRs.
- The status field belongs to both the extended template and Nygard's; summarized ADRs ("decision and justification") may omit it, but keeping it is a safe superset.

## 10. Good vs bad ADRs

**Use when**: you want to review an ADR (yours or someone else's) against concrete failure patterns.

### 10.1 Anti-example: technology as decision

```
ADR-1: Use RabbitMQ and Node.js to process the events
Context: we need to handle the sensors.
Decision: we use RabbitMQ with Node.js.
Consequences: it is fast and has a good community.
```

What fails: "I will use Node.js / Rabbit" is a tool, not an architecture decision; "RabbitMQ would not be a tactic"; it is not tied to a fact of the requirements; no trade-off (happy little story).

Fixed version: write the chain Performance -> Manage resources -> Introduce concurrency, state the structural decision (a message queue with workers for delay-tolerant events, critical events on the direct path), the alternatives line and the (-) (temporal consistency, complexity, monitoring). RabbitMQ appears only when mapping tactics to technologies.

### 10.2 Anti-example: unrelated decision and broken chain

```
ADR-2: Federated authentication with Google
Context: we want to improve security.
Decision: we apply tailor interface.
Consequences: it simplifies integration and improves quality.
```

What fails: federated authentication unrelated to the chosen attributes; the named tactic (tailor interface) belongs to integrability while the context is security, so the attribute -> category -> tactic chain is broken; it names a tactic without the reasoning; zero trade-off.

### 10.3 Side-by-side comparison

| Aspect | Weak ADR | Strong ADR |
|---|---|---|
| Title | "Use RabbitMQ" | "Take delay-tolerant events off the critical path with a message queue and workers" |
| Context | "We need to handle the sensors" | Quotes the requirement: some events "must be recorded consistently and auditably", others "can tolerate some delay or reprocessing" |
| Decision | Product or pattern name | Performance -> Manage resources -> Introduce concurrency, plus what changes in the structure |
| Alternatives | None, or one "discarded" ADR per option | One line with three options and the case-based reason |
| (+) | "It is fast", "improves quality" | "The critical path carries less load during the peak; retries are configurable" |
| (-) | Empty | "Temporal consistency; more complexity; queue and workers must be monitored and can be a point of failure" |
| Technology | Inside the decision | Absent, or at the very end after the chain |

### 10.4 Fixes from a reviewed set of ADRs

These are real mistakes found in a third-party resolution of a design exercise with peaks and frequent changes, and how they were fixed:

| Mistake | Why it is wrong | Fix |
|---|---|---|
| "(+) Availability, because failures are isolated per service" | With a shared database there is no fault isolation | The ADR argues modifiability; the (-) says "no isolation if the database falls" |
| The queue ADR names "Bull on Redis, or RabbitMQ" in the decision | "Use Rabbit" is not an architecture decision; queues are discussed at a high level | Technology moves to the tactics/technology step; the ADR says "message queue" |
| The queue ADR has no attribute -> category -> tactic | Without the three levels together the decision is incomplete | Introduce concurrency (Manage resources), with the variant Limit event response |
| One ADR bundles instances, cache, replica and "autoscaling" | One decision per ADR; "scaling up and down in peaks" is scalability, and PM2 does not autoscale | The ADR is only copies of computation; the cache moves to the tactics step; autoscaling is discarded with a note |
| "Other valid ADRs: central IdP with OIDC" | Adding federated authentication unrelated to the case weakens the design | No identity ADR; the IdP appears only as an external system in the diagram |
| ADRs name RabbitMQ, Redis/MongoDB, PostgreSQL in the decision | Technology is a tool | ADRs say "message queue" and "cache" at a high level |
| A "light CQRS" ADR with cache and projection | Valid only if the read projection is fed by events (the pattern); the tactic is multiple copies of data. A replica or a cache alone is not CQRS | Keep the event-fed projection and name the tactic |

## 11. How many decisions, and which ones

**Use when**: you have to pick which decisions deserve ADRs for a system.

1. Derive the ADRs from the dominant quality attributes and the chosen style, not from loose ideas. Typically three ADRs: each tied to a fact of the requirements and each with a (-).
2. A good set covers the attributes you selected. Two attributes can produce three decisions: e.g. for a case with peaks and frequent changes, Modifiability -> Increase cohesion -> Split module (services or modules per domain) with Restrict dependencies; Performance -> Manage resources -> Introduce concurrency (queue with workers for deferrable work); and Performance -> Manage resources -> Maintain multiple copies of computations for the critical service.
3. Integrability with tailor interface is reserved for problems with heterogeneous external systems.
4. A style decision (why modular monolith, why service-based) is itself a legitimate ADR.
5. Security or identity ADRs are valid only when the requirements push for them (named external actors, "authentication providers", a stated authentication problem).
6. Check every ADR with the "architecture vs design" test: all of them must modify components and relationships (adapters, queue with workers, dependency boundaries, instances) and affect attributes. None is "use Node", "use Strategy" or "use Rabbit".
7. Coherence with the rest of the documentation: everything the ADRs say must appear in the component diagram (adapters, queue with its dead letter queue, workers, gateway, database, externals), and vice versa. A diagram showing a queue that no ADR mentions, or an ADR with workers the diagram does not show, is an inconsistency that weakens the documentation. See [uml-component-diagram.md](skill-architecture-views-uml://references/uml-component-diagram.md).

## 12. Pitfalls

**Use when**: you do a final review of your ADRs.

- Happy little story: an ADR with no (-). The trade-off is where an ADR earns its value.
- Technology or design as the decision ("I will use Node.js / Strategy / Rabbit").
- A decision unrelated to the dominant attributes and the chosen style (federated authentication "that has nothing to do with it"); a security or identity ADR is valid only when the requirements push for it.
- A loose, invented tactic without attribute and category, or a technology/pattern instead of a tactic: Pub/Sub, Gatekeeper and CQRS are patterns; JWT and OAuth are tools.
- Naming the tactic without the reasoning.
- Not saying "reduces the syntactic and semantic distance" when using tailor interface.
- An ADR contradicting the style choice, or an option discarded during style selection reappearing as the alternative architecture.
- Abstract common services without a solid justification: "it has to be well argued"; it concentrates everything in one module.
- Confusing category with tactic: "manage resources" is the category, "introduce concurrency" the tactic.
- Detached technology: if named, it goes at the end, after the chain.
- On queues: several consumers of the same queue is "introduce concurrency"; a replicated backend behind a load balancer is "multiple copies of computation". Do not mix them up.
- Trivial ADR: "use TypeScript", "name variables in English". Choose decisions that impact attributes and structure.
- Justify with the case: quote the requirement in the context, declare the assumption, name the cost. A good example ties the decision to "confirming a dispatch requires a fast response; sending an SMS can be deferred" and declares eventual consistency, retries and a dead letter queue.
- Claiming an attribute benefit the structure cannot give (fault isolation over a shared database).
- Bundling several decisions in one ADR, or calling "scale up and down in peaks" performance when it is scalability.

## 13. Self-check

**Use when**: you want to verify you can apply this reference without looking at it.

1. **What is an ADR and what is it for?** The architecture decision document: it leaves evidence that there was analysis, an argument and a trade-off; it is the only way to transmit the "why" ("because I said so" is not valid) and how a team shows it actually decided.
2. **What minimum format is accepted?** Free format: context, decision, purpose and the trade-off taken, plus one line of options considered (not one "discarded" ADR per option); status "approved". A summarized ADR asks for "decision and justification"; the (-) is never cut.
3. **Fields of the extended template and Nygard's template?** Extended template: title, status, decision, context, options considered, consequences, advice. Nygard: title, status (proposed, accepted, rejected), context, decision, consequences. What matters most: context, decision and consequences/trade-offs.
4. **Classify: (a) "use a message queue with workers", (b) "I will use Strategy", (c) "federated authentication" in a case that does not mention identity.** Only (a): it changes components and relations and favors an attribute (Performance -> Manage resources -> Introduce concurrency). (b) is design; (c) is unrelated to the case.
5. **Write the tailor-interface ADR for a case with many heterogeneous external systems.** Status: approved. Context: integration with IoT sensors in storage chambers, GPS, certifiers and ERPs, some old and with inconsistent formats; "you cannot expect the other side to adapt". Decision: Integrability -> Adapt -> Tailor interface: one adapted interface (an intermediary) per integration that adapts one format to another (as an elaboration, it also validates, sanitizes and translates), without changing the implementation of any system. Purpose: reduce the syntactic and semantic distance. (+) the complexity stays outside, in the intermediary. (-) new component, one interface per integration, extra point of failure.
6. **Why is an ADR without trade-off a "happy little story"? Name three typical costs of a queue.** Every decision gives something up (first law). Queue costs: temporal consistency, more complexity, and monitoring the queue and workers (which can also be a point of failure).
7. **An ADR says "Tactic: RabbitMQ". How do you fix it?** RabbitMQ is a technology. Rewrite with the chain (Performance -> Manage resources -> Introduce concurrency), explain the structural decision (queue with workers) and the trade-off; RabbitMQ only appears at the end, when mapping tactics to technologies.
8. **Where is an architecture decision documented in Views and Beyond?** In the Rationale section ("Fundamentos o justificación / Design Rationale") of the view; the view also has Primary Presentation, Element Catalog, Context Diagram, Variability Guide and Related Views.
9. **You need 3 ADRs for a case with peaks and frequent changes. From which attributes and tactics?** Two attributes, three decisions: Modifiability -> Increase cohesion -> Split module (with Restrict dependencies); Performance -> Manage resources -> Introduce concurrency (queue with workers for deferrable work); Performance -> Manage resources -> Maintain multiple copies of computations for the critical service. Each tied to a fact and with a (-).
10. **What is an architecture decision, and which of these are not: (a) message queue with workers, (b) "I will use Node.js", (c) "I will use Strategy"?** A strategic decision with trade-offs between quality attributes that impacts one or more structures (components and relationships). (a) is; (b) and (c) are tool or design decisions.
11. **Why can't a team member argue "the book says so" or "the senior architect said so"?** There is no "holy word"; arguments from authority are invalid. Only the argument counts: what is gained and what is given up.
12. **A case asks for a summarized ADR with only "decision and justification". What do you still include?** The attribute -> category -> tactic chain inside the decision, the (-) inside the justification, the status and the one-line alternatives; they cost seconds and form a safe superset.
