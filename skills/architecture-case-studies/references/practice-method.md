# Practicing the Design Method on a New Problem

How to run the full design method on a fresh problem statement under a time box, in the right order, and how to review the result with a design-review checklist. Use it with the worked cases ([agrotrack.md](agrotrack.md), [mediturno.md](mediturno.md), [redobra.md](redobra.md), [biblioteca.md](biblioteca.md), [mini-cases.md](mini-cases.md), [aerocarga.md](aerocarga.md)) as answer keys.
There is no single correct design: a different answer that follows the method and is argued with theory is valid ("there will be no wrong decisions" if the ADR is complete and argued; "it is enough that you argue it").

## 1. What the worked cases are and how to use them

**Use when**: you are about to start practicing and want to know how much to trust each case and in which order to do them.

- They are model solutions, not the only valid answers. The review criteria come from the AgroTrack reference case and from established practice on similar problems. "There is no single solution."
- AgroTrack is the reference. MediTurno is a model answer with the same five steps. RedObra is a fully solved case with a slightly different format. Biblioteca, the mini-cases and the transport platform are shorter formats that train individual steps. AeroCarga comes from a separate source [BEYOND THIS GUIDE] and was reviewed against this guide's method.
- Suggested order [ASSUMPTION]: AgroTrack first (it is the most representative), then MediTurno with the full clock, then the mini-cases (queue and retry, federated identity, Docker/Gatekeeper/PM2 cover the technology -> attribute -> tactic mapping), then RedObra, and Biblioteca, transport and AeroCarga if time remains.

| Case | Domain | Dominant attributes | Style | File |
|---|---|---|---|---|
| AgroTrack | Agricultural traceability (greenfield) | Performance + integrability | Service-based | [agrotrack.md](agrotrack.md) |
| MediTurno | Clinic network (legacy monolith) | Performance + modifiability | Service-based, coarse-grained | [mediturno.md](mediturno.md) |
| RedObra | Multi-organization maintenance orders | Availability + security | Service-based, three services | [redobra.md](redobra.md) |
| Biblioteca | Library with technical debt | Performance, security/integrability, deployability | Modular monolith, replicated | [biblioteca.md](biblioteca.md) |
| Mini-cases and transport platform | Eight focused exercises plus a trade-off reading | Varies | Varies | [mini-cases.md](mini-cases.md) |
| AeroCarga | Urgent parcel network [BEYOND THIS GUIDE] | Performance + modifiability | Modular monolith | [aerocarga.md](aerocarga.md) |

## 2. The order of the steps

**Use when**: you have a new problem statement in front of you and need the sequence of design steps.

1. **Read what must be delivered before reading the problem.** Knowing that you will need two attributes, a style, three ADRs, a view, three tactics and an alternative tells you what to hunt for in the text.
2. **Active reading of the statement.** Underline clue phrases and label each one: A (attribute), R (restriction/constraint), ADR (decision hint), T (tactic hint). Note phrases that contradict the obvious solution ("intermittent connection", "small team", "not real time"): they change the trade-off you must declare.
3. **Write the assumptions at the top**, as "I assume that..." (team size, database layout, which component is yours, scenario numbers).
4. **Identify dominant quality attributes + scenarios.** Two attributes, each with fact (quote) -> theory -> conclusion and a 6-part scenario with a measure and a range. Name the runner-up and why it loses.
5. **Choose an architectural style.** One style (monolith, modular monolith, service-based, SOA with ESB, microservices). Say what you sacrifice and why each other style is discarded; mark the second option, which becomes the alternative.
6. **Record architecture decisions (ADRs).** Three decisions that come out of the attributes and the style. Each: status, context (quote), options considered in one line, decision as attribute -> category -> tactic, purpose, (+) and real (-). No technologies.
7. **Document a view (UML component diagram).** Name the view and its stakeholders, draw the C&C component diagram with domain interfaces, ports with protocol, internals, queues, database and externals, and explain in two or three lines per attribute how it satisfies them.
8. **Apply tactics and map to technologies.** Three rows of attribute -> category -> tactic -> how it improves this case -> technology, technology last.
9. **Evaluate an alternative architecture.** The second option from step 5 (never a discarded one), with trade-offs per dominant attribute.
10. **Review** with the checklist in section 5 and the coherence check: everything named in ADRs and tactics is drawn; everything drawn has a decision.

Argument template used in every step:

```text
Fact (from the statement):   "<literal quote>"
Antecedent (theory):         <definition / tactic / style property>
Conclusion (decision):       <what the architecture must do, and what it costs>
```

Tactic chain template:

```text
<Attribute> -> <Category> -> <Tactic> -> how it improves <this case> -> <technology>
e.g. Performance -> Manage resources -> Introduce concurrency -> deferrable events processed
     apart, no server handles them on the spot -> RabbitMQ or Bull on Redis
```

Scenario template:

```text
Stimulus:    the event (burst of requests, change request, component stops responding)
Artifact:    the part of the system stimulated
Environment: normal / peak / development time / production
Response:    what the system does
Measure:     a number with a range; runtime -> latency or throughput, development -> time or cost
```

## 3. Time-boxed walkthrough

**Use when**: you want to rehearse the whole method in one sitting, without notes, and calibrate how long each step should take.

Clock: 110 minutes, no notes. In a two-hour session, spend the remaining ten minutes on a final pass over the UML. Budget time in proportion to the weight of each step [ASSUMPTION].

| Minutes | Step | Output |
|---|---|---|
| 0-5 | Read what must be delivered and the relative weight of each step | Checklist of six deliverables |
| 5-17 | Active reading: underline clue phrases, label A / R / ADR / T | Annotated statement |
| 17-30 | Two attributes with fact -> theory -> conclusion and a mini-scenario; pick the style and note why the others are discarded | Attribute table, two scenarios, style table |
| 30-50 | Three ADRs coming out of the attributes and the style | Three ADRs |
| 50-75 | View, stakeholders and detailed UML | Component diagram, interface table, two-line explanation per attribute |
| 75-90 | Three tactics in chain attribute -> category -> tactic -> technology | Tactics table |
| 90-98 | Alternative that is not the discarded one | Alternative with per-attribute trade-offs |
| 98-110 | Review with the checklist | Corrections |

All timings are a heuristic [ASSUMPTION]; the UML view deserves the time of a whole step, and rushing through the time box "shows". A focused mini-exercise takes about 24 minutes.

Alternative split from the compact AgroTrack write-up [ASSUMPTION]: attributes 12, style 10, ADRs 25, view 28, tactics 10, alternative 10, review 15.

### Compare without copying

After finishing, open the worked case and mark each checklist criterion as **matches**, **different but defensible** or **missing**. A different answer that follows the method counts.

## 4. Model answer sizes

**Use when**: you want to know how much to write for each step so the answer is complete but fits the time box.

Aim for "brief and precise" answers; there is no fixed word count. The AgroTrack solution written at compact hand-written size measures [ASSUMPTION: estimate]:

| Step | Minutes | Words | What the words contain |
|---|---|---|---|
| Dominant attributes | 12 | ~160 | Two blocks of Fact / Antecedent / Conclusion plus a one-line scenario each |
| Style | 10 | ~120 | Chosen style, the statement facts, the declared team assumption, two discarded styles, the sacrifice |
| Three ADRs | 25 | ~390 (~130 each) | Status, context, chain, purpose, (+), (-), alternatives |
| View | 28 | ~150 plus the drawing | View, stakeholders, what is drawn, one line per attribute |
| Tactics | 10 | ~90 | A three-row table |
| Alternative | 10 | ~145 | Fact / Antecedent / Conclusion and one line per attribute |
| Total | 95 + 15 review | ~1,060 | Without labels and without the diagram |

Example of a compact dominant-attribute block (AgroTrack, performance):

```text
[Fact] "hundreds of producers could upload information in short time windows"; plants can
       "simultaneously query the status of multiple lots".
[Antecedent] Performance is the percentage of requests completed within X time; concurrent
       peaks are performance.
[Conclusion] Performance dominates: the architecture must manage resources and concurrency
       at harvest. Scenario [ASSUMPTION]: source plants and operators, stimulus burst of events
       and queries, environment high season, artifact registration and query services,
       response records and answers, measure P95 < 1 s at 500 queries/s and 0 lost events.
```

Example of a compact ADR (~130 words):

```text
ADR-2 . Message queue with workers for delay-tolerant events (performance)
Status: approved.
Context: [Fact] The statement separates events that "must be recorded consistently and
  auditably" from sensor readings that "can tolerate some delay or reprocessing".
Decision: [Antecedent] Performance -> Manage resources -> Introduce concurrency.
  [Conclusion] Deferrable events are queued and several workers process them; critical ones
  keep a direct, consistent, auditable path. Messages failing after retries go to a problem
  queue.
Purpose: No server processes on the spot what needs no real time; the harvest volume is
  absorbed.
Trade-off: (+) The system supports an enormous number of events. (-) Temporal consistency:
  it answers OK but the data is not there yet. (-) More complexity. (-) Queue and workers must
  be monitored.
Alternatives: Prioritize events (discarded: the harvest fixes the volume); compute copies
  (discarded: scales the whole service).
```

## 5. Design-review checklist

**Use when**: you are reviewing your own or someone else's design write-up for a new problem; each row is what a senior reviewer checks and why.

| Step | The reviewer expects | Red flags |
|---|---|---|
| Dominant attributes | Exactly the requested number; each with a quote from the statement, a theoretical antecedent and a conclusion; a 6-part scenario with a measure and range; one name between performance and scalability; brief and precise | Availability justified with third-party outages; "performance / scalability" as one attribute; no scenario ("you do not have to imagine it, you have to present it"); attributes the statement does not push |
| Style | One style chosen freely; a declared assumption about the team; the sacrifice stated; pros and cons of the others kept | Service-based justified with fault isolation or independent deployment (with a shared database it gives neither); a pattern (Pub/Sub, CQRS) presented as an extra style |
| ADRs | Architecture decisions (they change structures, components, relations and affect attributes); context, decision as attribute -> category -> tactic, purpose, real trade-off; status approved; one line of options considered | Design or technology decisions ("use Node", "use Strategy", "use Rabbit"); no (-) (the "happy little story"); several decisions bundled into one; content unrelated to the case (federated authentication with no anchor) |
| View | Named view with its stakeholders; component symbol; domain-level interfaces (not "DTO"); internal components one level; ports with protocol stereotype; queue drawn; database and externals; legend; explanation per attribute; coherent with ADRs and tactics | Circles instead of components; no interfaces or ports; queue named but not drawn; diagram that does not show what the ADRs mention; mixing views or drawing classes inside C&C |
| Tactics | A book tactic with its attribute and category; technology last; brief | A technology as the tactic (RabbitMQ, Bull, JWT); a pattern as the tactic (Gatekeeper, Pub/Sub, CQRS, Circuit Breaker, ESB); an invented tactic; two tactics from different branches bundled without categories |
| Alternative | Different from the chosen style and not one of the discarded ones; trade-offs measured against the dominant attributes; side effects on other attributes named as such | Microservices after discarding them; repeating the chosen style; generic trade-offs not tied to the attributes |
| Form | Assumptions declared; each step answered separately; the full time box used | "I ran out of time"; memorized model answers ("do not couple to patterns of earlier solutions... do not trust them") |

Golden rules behind the checklist:

- Attribute, category, tactic: "categories are not tactics". "The tactic cannot be invented, nor can it be a technology." "If I do not join these three levels, the argument is incomplete."
- "Trade-offs are what a review weighs most. Very often this is what fails."
- "If there is a queue, there is a queue and workers": what is named must be drawn ("show me the component... it must be reflected").

Established maxims that work as review yardsticks:

| Quote (translated) | What it fixes |
|---|---|
| "Layer bridging is being done and that no longer makes it very modular" | Layers are judged by the direction of uses |
| "Availability does NOT apply since the downtime is planned" | Planned deploy downtime is not availability |
| "there are several, but the best would be CQRS (consider the other data)"; "several options to solve it"; "there is no single solution" | Multiple valid answers; read the extra data in the statement |
| "Pub/sub would be better because it has no impact on maintainability"; "performance with pub/sub would be lower because there is an intermediary" | Pub/Sub trade-off |
| "Could impact latency because there is indirection" | Intermediary trade-off |
| "Multiple copies of computation and active redundancy (load balancer)" | PM2 / cluster answer |
| "Deployment and C&C" for performance; "C&C and allocation - deployment" for availability; "Modules/Uses" for modifiability | Attribute -> view map |

## 6. Tactic tree used across the worked cases

**Use when**: you need to pick a tactic quickly while practicing and want only the branches that the worked cases actually use (the complete trees live in the quality-attributes skill).

| Attribute | Category | Tactics used in the cases | Cases |
|---|---|---|---|
| Performance | Control resource demand (Controlar la demanda) | Limit event response (fire and forget); prioritize events; bound execution times; reduce computational overhead; increase efficiency | AgroTrack (ADR-2 variant), MediTurno, mini-cases |
| | Manage resources (Manejar / gestionar recursos) | Introduce concurrency; maintain multiple copies of computations; maintain multiple copies of data | AgroTrack, MediTurno, Biblioteca, mini-cases |
| Availability | Detect faults (Detectar fallas) | Ping/echo; monitor | MediTurno (reserve) |
| | Recover > preparation and repair | Retry; ignore faulty behavior (dead-letter queue); graceful degradation; active redundancy; reconfiguration; software upgrade (second reading of zero-downtime deploy) | AgroTrack, MediTurno, RedObra, mini-cases |
| | Recover > reintroduction (subcategory) | State resynchronization; escalating restart (PM2 relaunches the failed instance) | RedObra, mini-cases |
| | Prevent faults (Prevenir fallas) | Transactions | RedObra |
| Modifiability | Increase cohesion (Aumentar cohesión) | Split module; redistribute responsibilities | AgroTrack, MediTurno, Biblioteca, mini-cases |
| | Reduce coupling (Reducir acoplamiento) | Encapsulate; use an intermediary; abstract common services; restrict dependencies | AgroTrack, MediTurno, mini-cases |
| | Defer binding (Diferir enlace) | Parameterization/configuration; polymorphism; component replacement | MediTurno, Biblioteca |
| Integrability | Adapt (Adaptar) | Tailor interface; discover; configure behavior | AgroTrack, Biblioteca, mini-cases |
| | Limit dependencies (Limitar dependencias) | Adhere to standards; use an intermediary; encapsulate | Biblioteca |
| Security | Resist attacks (Resistir ataques) | Identify, authenticate and authorize actors; limit access and exposure; encrypt data; separate entities; change default settings | AgroTrack, RedObra, Biblioteca, mini-cases |
| | Detect attacks | Verify message integrity | mini-cases |
| | React to attacks | Revoke access | transport case |
| | Recover from attacks | Maintain audit trail | AgroTrack (reserve), RedObra |
| Deployability | Manage the deployment pipeline | Gradual rollout; rollback; deployment script | Biblioteca, mini-cases |
| | Manage the deployed system | Feature toggles / switches; package dependencies with consistent versions; multiple deployed versions | Biblioteca, mini-cases |

Not tactics: Pub/Sub, Gatekeeper, CQRS, Circuit Breaker, ESB, federated identity and Pipes and Filters are patterns or styles; JWT, OAuth, OpenID Connect, RabbitMQ, Bull, Redis, PM2, Docker and NGINX are tools.

Quick mappings to remember: retry = availability; queue = introduce concurrency (performance); PM2 / cluster / load balancer = compute copies (+ active redundancy; PM2 relaunching = escalating restart, from the reintroduction subcategory); Docker = deployability; OAuth is authorization, OpenID Connect is identity.

## 7. Pitfalls when practicing

**Use when**: you finished a practice run and want to check the errors that cost the most.

| Pitfall | Why it costs | Fix |
|---|---|---|
| Technology where a tactic is asked ("RabbitMQ", "Bull", "JWT") | The tactic is the book's path; technology goes last | Full chain, technology at the end |
| Calling a pattern a tactic (Gatekeeper, Pub/Sub, CQRS, Circuit Breaker, ESB) | "It is a pattern, but the tactic would be authentication" | Name the tactic the pattern implements |
| Loose tactic without attribute or category | The argument is incomplete | Three levels together |
| Design or technology ADR ("use Node", "use Strategy") | Excluded: an architecture decision affects structures and attributes | Rewrite as a structural decision with a chain |
| ADR without (-) | "Happy little story" | At least one real cost |
| Something unrelated to the case (federated authentication without reason) | Does not count as a decision of the case | Anchor every decision in a quote |
| Availability from third-party outages | Third parties are not controlled | Use own outages, or another attribute |
| "Performance / scalability" as one attribute | Name one | Pick performance for peaks; scalability for change of scale |
| Attribute without scenario or quote | "Present it, do not imagine it" | 6-part scenario with range |
| Service-based justified with fault isolation and independent deployment | With a shared database: "if the database fails, you are done" | Justify with modularity and moderate scalability; state the sacrifice |
| Microservices as the alternative after discarding them, or repeating the chosen style | Contradicts your own argument | Use the second option |
| UML without component symbol, domain interfaces, ports, protocol, internals; queue not drawn; no stakeholders | The view weighs as much as a whole step | Use the view checklist |
| Diagram incoherent with ADRs and tactics | What is named must be visible | Coherence pass at the end |
| Bundling tactics from different branches (redundancy + ping/echo) without categories | They are Recover and Detect | One tactic per row |
| Retry as performance, Docker as performance, PM2 as autoscaling, JWT/OAuth "authenticate" alone | Wrong attribute or capability | Use the quick mappings in section 6 |
| Mixing both options when asked "for each item, each option"; proposing to delete poison messages | Each option per item; deletion is forbidden | Answer per option; dead-letter queue |
| Ignoring facts that contradict the obvious solution | They change the trade-off | Declare them in the (-) |
| Rushing through the time box, not declaring assumptions, mixing answers | "It shows" | Use the full time box |
| Memorizing a model answer | "Do not couple to that... do not trust it" | Practice the method, not the answer |

## 8. Self-check

**Use when**: you want to test whether you internalized the method rather than the answers.

1. **In what order do you read a new problem statement, and why?**
   Deliverables first, then the statement looking for clue phrases. Knowing the deliverables tells you to hunt for attribute phrases, constraints and decision hints.

2. **What is the minimum content of an ADR?**
   Context, the decision (attribute -> category -> tactic), what it is for, and the trade-off taken; status approved and one line of options considered.

3. **You chose service-based. What must you write as its cost?**
   With a shared database there is no fault isolation and no 100 % independent deployment; more operational complexity than a monolith.

4. **You discarded microservices because the team is small. What alternative do you propose?**
   The second option of your style table, typically the modular monolith; never microservices.

5. **Your view shows a cache that no ADR or tactic mentions. What do you do?**
   Either add the tactic that justifies it (multiple copies of data) or remove it; everything drawn must have its decision and everything named must be drawn.

6. **A statement says external systems have irregular availability. Is that availability?**
   Not by itself: third-party outages are hard to justify as availability. It is usually integrability (adapt to them) or a retry/dead-letter detail.

7. **How do you size a scenario measure when the statement gives no numbers?**
   Invent numbers marked as assumptions, but always give a range; the environment decides the unit (runtime -> latency or throughput; development -> time or cost).

8. **How do you compare your solution with a worked case?**
   Mark each checklist criterion as matches, different but defensible, or missing; a different answer that follows the method is valid.
