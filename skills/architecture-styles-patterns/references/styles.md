# Architectural Styles

How to pick the overall shape of a system from the five styles covered in this guide: monolith, modular monolith, service-based, SOA with an ESB, and microservices. Each style is described with its structure, what it favors and hurts, when to choose it and when not to, and how it is deployed and documented.
The second half is a decision procedure: go from the dominant quality attributes and the constraints of the requirements to a style, justify why the others were discarded, and then propose an alternative architecture with its trade-offs per attribute.

## 1. Style, pattern and tactic

**Use when**: you need to place a design idea at the right level before using it in an argument or an ADR.

| Concept | What it is | Level of detail |
|---|---|---|
| Style (estilo arquitectónico) | A family of architectures with common characteristics | Most general |
| Pattern (patrón) | More specific, tied to details of the solution; packages tactics | Intermediate |
| Tactic (táctica) | Very specific; "does not say how"; agnostic of design, technology and language | Most specific |

- All three favor one or more quality attributes (atributos de calidad).
- There is no winning architecture. "Why talk about the carriage if the electric car was already invented? But that is not the case. All of them work and all of them have positive and negative characteristics."
- Every style is compared with the same scheme: description, positive characteristics, negative characteristics, attributes it favors, attributes it does not favor. This scheme is what lets you make a decision and record it in an ADR (see [adr-format.md](skill-architecture-decision-records://references/adr-format.md)).
- The list of styles used here is exactly five: monolith, modular monolith, SOA, microservices and service-based. Event-driven is not a style in that list. The patterns catalog (Layered, Pipes and Filters, Publish/Subscribe, CQRS, Gatekeeper, Federated Identity) lives in [patterns.md](patterns.md); service-based and SOA appear in both catalogs.

## 2. Monolith (Monolito)

**Use when**: the system is an MVP or proof of concept, or you are evaluating whether keeping a single deployable unit is acceptable.

**Description and structure.** An application built as a single deployable unit, with tightly coupled modules running in the same process. It is not literally one OS process but "one single starting point".

| Aspect | Detail |
|---|---|
| Deploy unit | One; everything coupled |
| Positive | Simple initial development; easy integrated testing; single, centralized deployment; good internal performance. For an MVP or proof of concept it "usually pays off a lot" |
| Negative | No independent scalability; long-term maintenance is complicated; technical debt; slow deployment cycles ("single unit, single deployment [...] affects everyone") |
| Favors | Performance (no latency between calls); availability in simple environments ("if I can communicate, it is because I am already alive"); integrated testing |
| Does not favor | Scalability, maintainability, continuous deployment, modularity |

**When to choose.** MVP, proof of concept, simple environment, where internal performance and minimal operational complexity matter most.

**When not to choose.** When parts must scale independently, when maintenance over a long life dominates, or when frequent deployments are needed. Note: slow deployment cycles are argued as deployability (deployabilidad), not availability; a planned shutdown for a deployment is not an availability problem.

**Team considerations.** A layered monolith is a monolith with a technical organization (layers), which fits teams organized by technology (see section 9).

## 3. Modular monolith (Monolito modular)

**Use when**: one team owns the system, a single deployment is acceptable, and modifiability is the main driver.

**Description and structure.** A single deployable application organized into well-defined modules with clear responsibilities and low coupling, communicating through internal interfaces. Modules can be functional domains or technical layers. It connects with the Layers pattern and with the tactic Restrict dependencies (Restringir dependencias); the decision "is justified mostly from the modifiability side".

| Aspect | Detail |
|---|---|
| Deploy unit | One, with modules |
| Positive | Better maintainability than the monolith; organizes code; separates responsibilities; prepares a possible migration to microservices ("a monolith can be prepared so that some day it can be split into services") |
| Negative | Deployment is still monolithic and affects everyone; isolation between modules can be fragile without good practices; single point of failure (the running process) |
| Favors | Maintainability, logical modularity, internal evolution. Modifiability: "I can add components, add modules at lower cost than a monolith that was not designed to modularize anything" |
| Does not favor | Independent scalability per module ("they all go together"); distributed fault tolerance ("when a module dies because it causes a problem, you're done"); deployment independence |

**When to choose.** Modifiability dominant (frequent changes, one change breaking another), single team, single deploy acceptable, constraints against complexity. Also as the "step down" alternative when service-based was chosen (see section 12).

**When not to choose.** When a single part must absorb a peak on its own (you would have to replicate the whole process), when deployment independence is required, or when a faulty module must not take down the rest.

**How to document it.** Module view and C&C view ("two different pictures"); the deployment view adds little (see [structures-and-views.md](skill-architecture-views-uml://references/structures-and-views.md)).

**Typical layout.** Folder structure by module (for example, a Java project with one package per module); a modular monolith is usually organized by functional domain or by layers.

## 4. Service-based architecture (Arquitectura basada en servicios / Service-based)

**Use when**: the system has several clearly distinct modules, you need moderate scaling of some parts, and the team or constraints rule out microservices.

**Description and structure.** "A pragmatic variant of microservices. It uses small, reusable services, but without the need for total domain isolation. It sometimes shares the database, there are no restrictions. It is an intermediate step." It sits between SOA and microservices: clients talk directly to the service, or the ESB is so thin it becomes a gateway.

| Aspect | Detail |
|---|---|
| Deploy unit | Partially independent services, often with a shared database |
| Positive | Less complexity than microservices; reuse of business logic; good base to scale individual components ("you separated not only at the logical design level, but also at deployment level. That is why it is partially independent") |
| Negative | Accidental coupling; with a shared database "all services accessing that database must keep their migrations up to date"; less autonomy than pure microservices |
| Favors | Reusability, moderate scalability, modularity, ease of maintenance |
| Does not favor | Full deployment independence ("we will always depend, above all, on the database model"); fault isolation ("if it is at database level, you're done"); distributed consistency |

**Canonical rule.** Service-based with a shared database gives neither fault isolation nor 100 % independent deployment. Never claim those benefits for it.

**When to choose.** Many clearly different modules (for example production events, IoT, certifiers, ERP, reports), a performance peak concentrated in one part (replicate only that service), a small or medium team, and a requirement not to introduce unnecessary complexity.

**When not to choose.** When fault isolation or fully independent deployment is a hard requirement (a shared database defeats both), or when the domain is small enough that one deployable unit is simpler.

**Deployment.** One deploy per service, with a common database. A common refinement is a shared relational database with one schema per service.

## 5. SOA with an ESB (SOA y ESB)

**Use when**: a large organization must integrate many heterogeneous or legacy systems and interoperability is the dominant attribute.

**Description and structure.** An architecture based on reusable services that communicate through an Enterprise Service Bus (ESB), designed for large organizations. The ESB is the entry point, "like a facade" or gateway, that orchestrates the internal services (a single window). It is associated with integrability because someone orchestrates: tactic Coordinate (Coordinar) then Orchestrate (Orquestar). The ESB's responsibilities are "routing and transformation"; another pattern that can perform the transformations is Pipes and Filters.

| Aspect | Detail |
|---|---|
| Deploy unit | Services behind an ESB |
| Positive | Service reuse; interoperability between platforms; integration of legacy systems; centralized security and logging |
| Negative | The ESB is a single point of failure; adding a service forces touching the ESB to register it; latency; heavy standards (SOAP, WSDL); operational overhead; services may share the corporate database |
| Favors | Reusability, interoperability, integration, maintainability. The attribute with the greatest positive impact is interoperability (see the problem the pattern solves in SAP chapter 13) |
| Does not favor | Simplicity; low coupling (because of heavy use of the bus); response time (because of ESB latency) |

**It is not microservices.** SOA centralizes requests and its services can share the database. "Service-oriented" and microservices "are different patterns that respond to different attributes".

**When to choose.** Large organization, many systems to orchestrate, legacy integration, interoperability first.

**When not to choose.** When performance (latency) is dominant, when availability cannot tolerate a central point of failure, or when the team is small and must avoid operational overhead. In the MediTurno worked case it was discarded because the single point of failure and latency go against performance.

## 6. Microservices (Microservicios)

**Use when**: independent deployment, per-service scaling and fault isolation are required, and the organization has automation, CI/CD and observability culture.

**Description and structure.** Small, independent services, individually deployable, each with a clear responsibility. "Small" is subjective; the rest must hold: a microservice cannot need another to be deployed nor depend on a specific version of another. If it "does a bit of everything", it is a "disguised monolith". Each service has its own database; neither code nor database is shared; services interact through Pub/Sub or Web APIs. Teams of 5 to 7 people. The style originated in very large companies (Amazon, Netflix, Mercado Libre, PedidosYa).

| Aspect | Detail |
|---|---|
| Deploy unit | One deploy per service, own database |
| Positive | Per-service scalability ("the service grows and the others do not even notice"); independent deployment; team autonomy; short cycles. Requires automation culture and CI/CD |
| Negative | Observability and monitoring (SLA per service, dashboards); high operational complexity; distributed data; costly communication (latency, network failures, resilience); distributed testing (not covered in this guide) |
| Favors | Scalability, maintainability, resilience, continuous deployment, availability |
| Does not favor | Simplicity, initial development time, global cohesion |

**When to choose.** Deployability dominant (deploy per service), availability with fault isolation, clearly separate domains with autonomous teams, and an organization ready for CI/CD and observability.

**When not to choose.** Small team, steep learning curve, "do not introduce unnecessary complexity", missing information, limited budget. For a three-person team project it is not recommended (lack of information, small team, more cost and complexity). Choosing it is not wrong in itself if well justified: microservices are not a mistake per se when the argument holds.

**Naming rule.** Do not call "microservice" something that shares a database or that does a bit of everything.

## 7. Comparison table

**Use when**: you need the one-page summary to shortlist styles against the dominant attributes.

| Style | Deploy unit | Favors | Does not favor |
|---|---|---|---|
| Monolith | One, everything coupled | Performance, availability in simple environments, integrated testing | Scalability, maintainability, continuous deployment, modularity |
| Modular monolith | One, with modules | Maintainability, logical modularity, internal evolution | Per-module scalability, distributed fault tolerance, deployment independence |
| SOA | Services behind an ESB | Reusability, interoperability, integration, maintainability | Simplicity, low coupling, response time |
| Microservices | One deploy per service, own database | Scalability, maintainability, resilience, continuous deployment, availability | Simplicity, initial development time, global cohesion |
| Service-based | Partially independent, often shared database | Reusability, moderate scalability, modularity, maintenance | Full deployment independence, fault isolation, distributed consistency |

The table combines the comparative summary with the per-style details above ("moderate scalability" for service-based).

## 8. Layer vs tier, strict vs relaxed communication

**Use when**: you describe a layered organization or a physical split and must not mix the two.

- A layer (capa) is an organization of the code. A tier is a physical separation: each tier can run on a different compute unit, and it enables other attributes besides modifiability. Multi-tier is not part of the catalog used here.
- Strict communication (comunicación estricta): a layer uses only the layer immediately below. Relaxed communication (relajada): it may use any lower layer. Bridging (puenteo, layer bridging) is what must be avoided.
- A layer must be cohesive and of a single abstraction level; otherwise they are "useless layers".
- A layered monolith is a monolith with technical organization; the modular monolith is usually organized by functional domain or by layers.
- The full Layers pattern is in [patterns.md](patterns.md).

## 9. Team organization: by domain vs by technology

**Use when**: the requirements ask how development teams should be organized, or team structure constrains the style.

- Layers "is useful for teams that are structured or specialized by technology": technology layers map to technology teams.
- Microservices bring team autonomy: one team does not depend on another; each has its own service, repository and database.
- Any argued option is valid. A good answer for services with a contract between two owners (for example a Users service and an Invoices service): organize by domain, because the technical boundary coincides with the team boundary; organized by technology, a single change crosses three teams and the database team ends up owning the shared database. Cost of domain teams: duplicated practices, mitigated with common standards.
- The reference to Conway's law is [BEYOND THIS GUIDE].

## 10. Decision procedure: from dominant attributes to a style

**Use when**: you are at the design step "Choose an architectural style" and already have the dominant quality attributes and scenarios (see [attributes-and-scenarios.md](skill-architecture-quality-attributes://references/attributes-and-scenarios.md)).

### 10.1 Attribute to style tree

This is not a tactics tree; it maps which style favors which attribute [ASSUMPTION in the organization; every branch comes from the comparison table].

```
Dominant attribute in the requirements
├─ Performance (peaks, concurrency)
│  ├─ scale per part, small/medium team ──► Service-based (moderate scalability)
│  │                                          / Microservices (if there is CI/CD culture)
│  └─ internal performance and simplicity ──► Monolith / Modular monolith (replicated)
├─ Modifiability (frequent changes, one change breaks another)
│  ├─ single team, single deploy acceptable ─► Modular monolith
│  └─ several clearly distinct domains ──────► Service-based / Microservices
├─ Integrability / interoperability (many external systems)
│  ├─ large organization, orchestrate ───────► SOA (ESB) [point of failure, latency]
│  └─ few integrations ──────────────────────► Service-based with adapters (tailor interface)
├─ Deployability / deploy independence
│  └─ ───────────────────────────────────────► Microservices (deploy per service);
│                                               Service-based only partially
└─ Availability with fault isolation
   └─ ───────────────────────────────────────► Microservices; Service-based NO (shared DB)

Filtering constraints: small team / learning curve / "no unnecessary complexity"
  ──► discard Microservices (and sometimes SOA)
```

Each leaf is justified with the style descriptions above and the rule "fact from the requirements, theoretical antecedent, conclusion".

### 10.2 Step by step

1. Fix the two dominant attributes from phrases in the requirements. Use scalability only if the scale changes (10 to 1000 users, another country); concurrent peaks are performance. Use availability only when the system's own outages are described.
2. Read the constraints: team size, learning curve, budget, "do not oversize", "no unnecessary complexity". Constraints are what discard styles.
3. Run the five styles through the comparison table (section 7) and keep a shortlist.
4. Choose one and justify each dominant attribute with "fact from the requirements, theoretical antecedent, conclusion".
5. State what is sacrificed and how it is mitigated with tactics. Otherwise it is a "happy little story".
6. Write down the second option (it becomes the alternative architecture) and the one you would never choose, with the reason.
7. Keep the pros and cons of the chosen style: "you must keep a pro and con argument, because afterwards you have to write the ADR". Record the decision in an ADR that lists the alternatives considered with status "discarded" (see [adr-format.md](skill-architecture-decision-records://references/adr-format.md)).

### 10.3 Justifying the discarded styles

For each discarded style write one line in the form "discarded because [fact from the requirements] collides with [what the style does not favor]". Examples from the worked cases:

| Discarded style | Typical justification |
|---|---|
| Monolith | It is the current problem described in the requirements, or it does not favor scalability and modularity; unstable integrations share the process |
| Modular monolith | Scales everything together; single point of failure |
| SOA | ESB as single point of failure and added latency, against performance; less simple |
| Microservices | Complexity and cost for a small team; "no unnecessary complexity" |
| Service-based | Shared database prevents fault isolation and fully independent deploy, when those are required |

## 11. Worked examples

**Use when**: you want a model of the full style decision with pros, cons and discards.

### 11.1 Agrotrack: service-based

"Service-based, I think it is good because it has many different modules, clearly different. Fine, perfect. You have to keep a pro and con argument afterwards, because then you have to write the ADR." Fact from the requirements: small operations team and "must not introduce unnecessary complexity", so microservices are discarded. Many distinct modules (production cycle events, IoT, certifiers, ERP, reports), so service-based. Full case in [agrotrack.md](skill-architecture-case-studies://references/agrotrack.md).

| Option | In favor | Against |
|---|---|---|
| Monolith | Minimal operational complexity | Does not favor scalability or modularity; unstable integrations in the same process |
| Modular monolith | Maintainability, one deploy unit | Scales everything together; single point of failure |
| Service-based (chosen) | Distinct modules, moderate scalability, less complexity than microservices | Accidental coupling; shared database; partially independent deploy |
| SOA | Interoperability, integration | ESB as point of failure; less simple |
| Microservices | Scalability, resilience | Complexity and cost for a small team (discarded) |

### 11.2 MediTurno: coarse-grained service-based

Five services (Appointments and Agenda, Clinical Care, Payments, Notifications, Administration) with an API Gateway and a queue; a shared relational database with one schema per service. Justification per attribute: performance (only Appointments is replicated: moderate scalability), modifiability (each domain in its own service), constraints (medium team, no excessive learning curve). Sacrificed: no 100 % independent deploy and no fault isolation from the database. Verdict: the current monolith discarded (it is the problem in the requirements), modular monolith as second option, SOA with ESB discarded (single point of failure and latency against performance), microservices discarded. Full case in [mediturno.md](skill-architecture-case-studies://references/mediturno.md).

### 11.3 Team project and integrative exercise

For a team project: "three basic diagrams: module diagram, component diagram and deployment diagram", one ADR per diagram and one for the chosen architecture. In the EventHub integrative exercise, a modular monolith with Notifications extracted was proposed (a proposal that has not been reviewed).

### 11.4 Library case

A library system was solved with a monolith organized as modular and replicated behind a load balancer; service-based as second option; microservices and SOA discarded. The alternative architecture would then be service-based.

## 12. How each style is deployed

**Use when**: you reason about deployability or draw the deployment view of a chosen style.

| Style | How it is deployed |
|---|---|
| Monolith | One deploy for everything |
| Modular monolith | One deploy with modules |
| Service-based | Deploy per service with a common database |
| SOA | Services behind the ESB |
| Microservices | One deploy per service with CI/CD |

Blue-green or gradual rollout depend on the architecture: "with a monolith it is complicated; with service-oriented maybe yes". How they are implemented in detail is not required. See [deployability.md](skill-architecture-quality-attributes://references/deployability.md).

## 13. Evaluate an alternative architecture and its trade-offs

**Use when**: you are at the design step "Evaluate an alternative architecture and its trade-offs" and must propose a different style and compare it.

### 13.1 Rules for a valid alternative

1. It must be different from the chosen style.
2. It must not be one of the styles you discarded when choosing. The alternative does not have to be "a totally opposite one": you can go one step down and make a single modular one, which does not contradict the decision not to go to microservices, "because it also cannot be what you just left out". Proposing a discarded style "contradicts your own argument".
3. It must be coherent with the requirements and constraints.
4. Its trade-offs must be stated in terms of the dominant attributes identified earlier: what it gains and what it loses, for each one.
5. Normally it is the second option from the style decision. If you chose service-based, the alternative is modular monolith; if you chose modular monolith, the alternative is service-based.

A related request: choose the architecture, write an ADR, say which architecture you would choose second and which you would never choose, and why. Keep all three ready.

### 13.2 Trade-offs: modular monolith versus service-based

| Dimension | Modular monolith compared with service-based |
|---|---|
| Gains | Internal latency (in-process calls), operational simplicity, local transactions |
| Loses | Per-module scalability (to absorb a peak in Appointments the whole process must be replicated); deployment independence; fault isolation (a faulty module brings the process down) |

### 13.3 Worked alternative: Agrotrack (chosen: service-based; dominant: performance and integrability)

Alternative: modular monolith, the second option. Not microservices: they were discarded for a small operations team and unnecessary complexity, and "it cannot be what you just left out".

- Performance: loses, because modules scale together (to absorb the harvest the whole process must be replicated); keeps the queue and internal workers. Gains lower internal latency (in-process calls).
- Integrability: keeps the adapters (tailor interface) as internal modules; loses because each new or changed integration requires redeploying everything, and a faulty adapter shares the process (an effect on availability, named with that name).
- Also gains: operational simplicity for a small team and better maintainability than the current monolith.

### 13.4 Worked alternative: AeroCarga (chosen: modular monolith with broker)

Requirements: Black Friday multiplies traffic by 10, locks when confirming dispatches, tariff rules that change often, team of 8 without DevOps. Microservices were discarded (medium team without complex infrastructure), so proposing them contradicts the argument. The alternative is service-based: it gains moderate scalability (replicate only Tracking at the peak) and partially independent deploy of Tariffs; it loses operational simplicity and, with a shared database, does not gain fault isolation nor fully independent deploy. Costs are stated in terms of performance and modifiability. Some sources propose microservices here; the rule above wins.

## 14. Pitfalls

**Use when**: reviewing a style decision or an alternative before committing to it.

| Pitfall | Why it is wrong |
|---|---|
| Proposing as the alternative a style discarded earlier (typically microservices after discarding them for a small team) | "It cannot be what you just left out"; it contradicts your own argument |
| Selling service-based as giving fault isolation or independent deploy | With a shared database "if it is at database level, you're done"; deploy is only partially independent |
| Not keeping the pros and cons of the chosen style | They are needed for the ADR |
| Describing the style with technology or language | At architecture level "presenting a language and counting classes, never" |
| Choosing SOA without seeing the ESB as single point of failure and its latency, or confusing service-oriented with microservices | Different patterns that respond to different attributes |
| Calling "microservice" something that shares a database or does a bit of everything | "Disguised monoliths" |
| Writing "scalability" by habit | Concurrent peaks are performance; scalability is when the scale changes |
| Ignoring the constraints (team, learning curve, "do not oversize") | They are what discard styles |
| Assuming layer equals tier | One is code, the other is physical separation |
| Believing there is a single correct answer | What matters is coherence with theory |
| ADR without alternatives considered | Each ADR lists the alternatives with status "discarded" |
| Confusing slow deployment with availability | A planned shutdown for deployment is deployability, "availability does NOT apply because the downtime is planned" |

## 15. How to explain a style decision well

**Use when**: writing the justification text of the style decision or the alternative.

- Tie every claim to the requirements: fact from the requirements, theoretical antecedent, conclusion.
- Declare assumptions before answering (volume, SLA, team size).
- Name the cost: every decision favors some attributes and complicates others; trade-offs are what give the decision its value.
- Address each requirement separately and numbered.
- Name the cost of the chosen architecture and of the alternative, always in terms of the dominant attributes (what it gains, what it loses).

Notes on conflicting readings (this guide's position):

- Some sources do not treat service-based as a fifth compared style; this guide does, with shared database and no fault isolation.
- Some sources summarize the modular monolith as "modules strongly isolated by domain"; isolation can actually be fragile without good practices, and there is a single point of failure.
- Some sources choose a modular monolith with "light CQRS separation" plus replicas and cache; acceptable as an idea, but a replica alone is not CQRS (see [patterns.md](patterns.md)).

## 16. Self-check

**Use when**: you want to verify you can apply the style material without looking.

1. **Define monolith and modular monolith and say how modifiability changes.** Monolith: one deployable unit with tightly coupled modules in the same process. Modular monolith: also one deployable unit, but with well-defined modules, clear responsibilities, low coupling and internal interfaces; it favors maintainability and internal evolution and prepares a migration to microservices. Both scale together and have a single point of failure. Modifiability: modules can be added at lower cost than in a monolith not designed to be modular.
2. **What does service-based favor and not favor? Does it give fault isolation?** Favors reusability, moderate scalability, modularity and maintenance. Does not favor full deployment independence, fault isolation or distributed consistency. With a shared database, if the database fails, everything falls.
3. **What is an ESB and what are SOA's problems?** A facade- or gateway-like layer that orchestrates services (routing and transformation). Problems: single point of failure, latency, heavy standards, every new service must be registered in the ESB. It favors interoperability.
4. **What distinguishes a microservice from a service?** It must be deployable without deploying another, without depending on a specific version of another, with its own database; "small" is subjective. If it does a bit of everything it is a disguised monolith.
5. **Agrotrack: you chose service-based (performance and integrability). Which alternative, why not microservices, which trade-offs?** Modular monolith. Microservices were discarded for a small team and unnecessary complexity. Performance: loses per-part scaling, gains in-process latency. Integrability: keeps adapters as modules, but every integration change redeploys everything and a faulty adapter shares the process. Gains operational simplicity.
6. **Layer vs tier; strict vs relaxed communication?** Layer: code organization. Tier: physical separation. Strict: only the layer immediately below; relaxed: any lower layer; avoid bridging.
7. **AeroCarga: you chose modular monolith with a broker. Which alternative and which not?** Service-based, not microservices (discarded for a medium team without DevOps). Gains moderate scalability and partially independent deploy of Tariffs; loses operational simplicity; with a shared database it does not gain fault isolation.
8. **Teams by domain or by technology, for services with a contract?** By domain: the team owns the service, its API and database; the technical boundary matches the team. By technology a change crosses teams. Cost: duplicated practices, mitigated with standards. Any argued option is valid.
9. **For a three-person team project, which style is recommended?** Not microservices (small team, complexity). Choose among monolith, modular monolith, service-based or SOA and justify with an ADR analyzing the trade-off. Well-justified microservices are not a mistake in themselves.
10. **Microservices: name one attribute favored and one not favored.** Favored: scalability ("the service grows and the others do not notice") or continuous deployment, because each service has its own deploy and database. Not favored: simplicity or initial development time, because of operational complexity, observability and distributed data.
