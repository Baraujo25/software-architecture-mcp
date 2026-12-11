# Deployability

This reference covers deployability: putting software into production predictably and being able to undo changes. This guide treats it at a conceptual level ("a little"), so the tactic tree has two well-established branches and several leaves that are described but have no fixed name; those are marked. It also covers rollout patterns (blue-green, rolling, canary, feature flags) and the classic trade-off with performance in a modular monolith.

Choose deployability as a dominant attribute only when the requirements explicitly describe deployment pain. See [tactics-overview.md](tactics-overview.md) for the attribute -> category -> tactic -> technology chain.

## 1. Definition and how it is measured

**Use when**: you need to decide if a requirement is about deployability (and not availability or modifiability) or define the attribute precisely.

**Definition.** Deployability (Deployabilidad) is the property that the software can be deployed predictably in time and with reasonable effort, and that the changes introduced can be undone with reasonable effort and time.

**Scope at architecture level.** Deployment "starts with coding and ends with users using the system". The motivation is shorter cycles: from months to several releases per day.

**Weight.** Not as primary a quality attribute as modifiability, performance, security and availability; "deployability a little, testability very little". It is enough to "know that these kinds of possibilities exist"; the exact tooling matters less.

**Supporting concepts.**

| Concept | Meaning |
|---|---|
| Continuous deployment (despliegue continuo) | Fully automated: "I am not doing continuous deployment if I have to deploy by hand" |
| Continuous delivery (entrega continua) | There is human intervention in some step |
| Deployment pipeline | Activities and tools from code check-in until users use the application (Twelve-Factor mentioned without depth) |
| Environments | Development, staging (verify quality attributes), production; the source code is the same everywhere and only configuration changes |
| Service (in deployability, per SAP) | Something that can be deployed independently; that is why a monolith is "one service" |
| Downtime | "Generally, when talking about deploy, what you try to minimise is downtime", the time the service is unavailable. Automation culture matters: the more manual, the harder |

**How it is measured.** DORA metrics (different from pipeline quality metrics): deployment frequency, lead time (commit to production), mean time to recovery, change failure rate in production. Scenario measures typically express seconds of interruption during a deploy and time to roll back.

**Deployability is not availability.** A planned outage for a deployment belongs to deployability: "Availability does NOT apply because the outage is planned" (established practice). Availability is justified with your own unplanned failures. Nuance: deploy downtime can also be linked to availability ("availability will force me, when I need to deploy, to keep uptime, minimise downtime and be able to roll back"), and among recovery tactics there is "upgrade: deploying fixes without a noticeable cut. This is already a deploy-type tactic ... it is always preparation and repair". Canonical rule: planned outage = deployability. Acceptable alternative reading if argued: Availability -> Recover from faults -> Preparation and repair -> Software upgrade (equated to a deploy without cut, similar to blue-green).

## 2. Scenario template and worked scenario

**Use when**: you must justify deployability with a measurable scenario.

```
Stimulus:    <deploying a new version of X>
Artifact:    <service / unit of deployment affected>
Environment: <production, at a specific business moment>
Response:    <the new version goes live; if it fails, revert>
Measure:     <seconds of interruption of the critical flow; time to roll back>
```

A typical requirement: "deploy changes related to notifications without interrupting registration processing". Scenario built on it (values [ASSUMPTION]):

| Part | Value |
|---|---|
| Source | Development team |
| Stimulus | Deploys a new version of the Notifications service |
| Artifact | Notifications service and its queue |
| Environment | Production, during registration hours |
| Response | The new version goes into service; if it fails, it reverts to the previous one |
| Measure | 0 s interruption of registration processing; rollback in under 5 minutes [ASSUMPTION] |

**Paired scenarios: modifiability vs deployability** (one scenario per attribute and the relationship between them; values [ASSUMPTION]):

| Part | Modifiability | Deployability |
|---|---|---|
| Source | Business, through the development team | Development team |
| Stimulus | Request to add a new payment provider | Deploys a new version of the Notifications service |
| Artifact | Payments module: adapters and configuration | Notifications service and its queue |
| Environment | Development time, system in production | Production, during registration hours |
| Response | An adapter implementing the payments interface is added without touching Events or Registrations | The new version goes live; if it fails, revert to the previous one |
| Measure | 0 lines changed in Events and Registrations; 100% of their tests pass | 0 s interruption of registrations; rollback under 5 minutes |

Relationship: modifiability minimises the risk and cost of changing (adding or modifying functionality, fixing defects, improving other attributes, adopting new technology); deployability deploys predictably and can undo changes. An easy-to-write change is of little use if putting it into production is manual, slow or irreversible; small decoupled modules allow deploying separately and shrink the rollback radius. Example: a service-oriented architecture per module improves both, at the price of operational complexity a small team did not want.

## 3. The complete tactic tree

**Use when**: choosing a deployability tactic or checking which leaves are well established.

The tree has "two branches". The English book leaf names are less common in practice and are [BEYOND THIS GUIDE]; use the wording below.

```
DEPLOYABILITY
├─ Managed deployment pipeline                         (well established)
│   ├─ Scaled / gradual rollouts (Rollout gradual / rollouts escalados)   (named)
│   ├─ Rollback                                                             (named)
│   └─ Script deployment                                                    (named)
└─ Managed deployment system                           (well established)
    ├─ Multiple service versions (mediate invocation)                       (described, no fixed name)
    ├─ Package dependencies with consistent versions                         (described, no fixed name)
    └─ Switches to disable functionality = feature flags / feature toggle   (described; equivalence from established practice)
```

The Spanish category names "manage the deployment pipeline" / "manage the deployed system" are a free translation [ASSUMPTION]. Book names (Scale rollouts, Roll back, Script deployment commands, Manage service interactions, Package dependencies, Feature toggle) are [BEYOND THIS GUIDE].

| Tactic | What it does | Example in a system | Technology | Trade-off |
|---|---|---|---|---|
| Scaled / gradual rollout (Managed deployment pipeline) | "Deploy a service gradually to a subset of users" | Rolling upgrade over N instances of the core | Rolling upgrade, canary (patterns) | Hard with a monolith (one unit of deploy); two versions coexist during the change [ASSUMPTION] |
| Rollback (Managed deployment pipeline) | Be able to return to the previous version | Blue-green: new version next to the old one, switch routing, switch back on failure | Docker with versioned images; NGINX switching the pointer | Blue-green costs duplicate active instances; if the previous unit is lost, there is no rollback |
| Script deployment (Managed deployment pipeline) | Deployment driven by scripts (automation; "the more manual, the harder") | Not given by the source | Not given by the source | Not stated in this guide |
| Multiple service versions (Managed deployment system) | Mediate invocation so several versions of a service can coexist | Canary routing of a user group to the new version is the closest example [ASSUMPTION] | DNS, discovery services | Not stated in this guide |
| Package dependencies with consistent versions (Managed deployment system) | Package the application with its dependencies and versions so the same artefact runs in every environment; also relevant to vulnerabilities | Docker image per release | Docker | Not stated in this guide |
| Switches / feature flags (Managed deployment system) | "Introduce switches that allow disabling certain functionality" | Merge incomplete code (trunk-based) and switch it on per group via environment variables; turn off a feature when a release fails | Environment variables, a feature-flag library | Not stated in this guide |

**Full chains to write.**

```
Deployability -> Managed deployment pipeline -> Rollback -> (blue-green pattern) -> Docker versioned images, NGINX pointer switch
Deployability -> Managed deployment pipeline -> Scaled rollout -> (rolling upgrade / canary)
Deployability -> Managed deployment system -> Switches / feature toggle -> environment variables
Deployability -> Managed deployment system -> Package dependencies with consistent versions -> Docker
```

A chain without the category weakens the argument: "If I do not join these three levels, the argument is incomplete."

## 4. Requirement phrases that signal this attribute

**Use when**: deciding whether the requirements make deployability a dominant attribute.

| Phrase | Reading |
|---|---|
| "Deployments require coordinating the whole team and any error forces reverting the entire application" | Deployability (manual deploy without rollback); deploy outage is planned, not availability |
| "Deploy changes related to notifications without interrupting registration processing" | "Without interrupting" signals deployability; "frequent changes" signals modifiability more |
| "When new versions are deployed, the system is out of service for a long time" | Deployability; second reading: Availability -> Software upgrade |
| Trunk-based branches merged incomplete, with environment variables controlling which code runs in production | Deployability -> feature toggle (established) |
| Marketing tests features with environment variables | Deployability / feature control / feature flags (established) |
| "Library that enables or disables features when a release has errors" | Deployability, feature flags (established) |
| Containers introduced "to respond quickly to new business requirements and minimise dependency problems" | Deployability (established) |
| "Be able to test in production comparing implementations of the same functionality" | Feature flags / A-B testing [ASSUMPTION: no established reading] |
| "Wants to put each new implementation into production quickly" | Deployability [ASSUMPTION: no established reading] |
| Which attribute benefits most from Docker | Deployability -> Package dependencies with consistent versions |
| How Node.js and PM2 favour development and deployment | PM2 reloads applications with zero downtime |

Only choose it as a top attribute if the requirements ask for it explicitly; otherwise it is secondary.

## 5. Patterns and technologies that realise these tactics

**Use when**: choosing the rollout pattern or tool after naming the tactic.

These are "rollout patterns" and do not hang on a single leaf.

| Pattern | How it works | Trade-off |
|---|---|---|
| Blue-green | An environment is running; the new one is deployed next to it and, when ready, routing is switched ("change pointers at an abstract level"). Allows rollback | Higher cost: simultaneous active instances (Docker or cloud). Deploying while losing the previous unit means no rollback |
| Rolling upgrade / rolling deployment | With several servers serving the same thing, some are taken down and others brought up until all are replaced | Two versions coexist during the change [ASSUMPTION: no cost stated in this guide] |
| Canary testing | Test the new version with a limited user base; DNS and discovery route versions by user group | Often described as "more dangerous"; the reason is not developed here |
| Feature flags / A-B testing | Deploy everything with features off and turn them on for a percentage of users; turn off on failure. "A kind of blue-green at feature level" | Costs not developed in this guide |

| Technology | Role |
|---|---|
| Docker | Package dependencies with consistent versions; versioned images enable rollback and blue-green; restart policy can also be read as reintroduction (availability) |
| NGINX | Switching the pointer between old and new backend (blue-green, no downtime) |
| PM2 | "Keeps applications always alive and reloads them without any downtime" |
| Environment variables | Feature flags when they switch functionality on; deferred binding (modifiability) when they are technical configuration |

**Deployability per architectural style.** Monolith: one deploy unit, a change affects everything. Modular monolith: one unit. Service-oriented/SOA and microservices: independent units. A gradual rollout is hard with a monolith and more viable with services. Service-based with a shared database does not give 100% independent deploy: "you always depend on the database model".

## 6. Worked examples

**Use when**: you want a model argument for a deployability decision.

1. **EventHub requirement R4.** The requirements asked to "deploy changes related to notifications without interrupting registration processing" with "frequent changes". One proposal was a service-oriented architecture (each module deployed separately) rather than microservices because "the team is small and cannot deploy very complicated things": the middle ground. That is an excellent answer, but "one could also refute it" because you can "have some deployability tactic that minimises downtime". Two valid paths: change the architecture, or keep it and apply tactics (rolling, blue-green, feature flags).
2. **Blue-green explained.** A second instance with the new code is started without shutting down the old one; requests are passed to it and, on failure, you roll back without shutting everything down. In one large e-commerce company's internal deploy tool, you chose branch and version, a copy of the backend was created without the current one noticing and, at the end, the NGINX pointer was switched: "there is no downtime". It works for microservices, one service or a monolith, because for deploy purposes it is one unit. "What can I do? Rollback", backed by an automation culture.
3. **PM2 zero-downtime reload.** PM2 "keeps applications always active and reloads them without any downtime": a tool that reduces deploy downtime.
4. **Least controversial attribute in EventHub.** "The one that may be least of a problem a priori is deployability. The others could be, but I would need some scenario." (Reason: the requirements ask for it explicitly.)
5. **Docker.** The application "runs with Docker without problems, it can be deployed with Docker". Established practice: introducing containers to respond quickly and minimise dependency problems is deployability. Chain: Deployability -> Managed deployment system -> Package dependencies with consistent versions; with versioned images you get rollback and blue-green.
6. **Environment variables, two readings.** A `.env` that changes the port without recompiling is Defer binding (modifiability). Environment variables that enable or disable code in production (trunk-based) are feature flags (deployability). Read what is being controlled: technical configuration or functionality.
7. **Performance vs deployability in a modular monolith (EventHub, a worked design exercise, one possible answer).**
   - Decision that causes it: Events, Registrations and Payments share deploy unit and database (modular monolith).
   - Gains performance: in-process calls, no network latency on the critical path; seat reservation and pending payment are one local transaction, without distributed coordination.
   - Loses deployability: any change in Payments or Events redeploys the whole core; a defective adapter shares the process with registrations. The modular monolith "does not favour deploy independence" and "if one module causes the problem, you are done".
   - Why it is accepted: performance is priority 1 (measurable scenario, zero overbooking required) and the explicit part of R4 (notifications) is solved by extracting that module.
   - Mitigation: rolling upgrade over the N instances; new adapter deployed switched off and enabled by configuration (feature toggle); load tests before each deploy.
   - When to revisit: if Payments changes force core deploys too often, extract Payments as a service [ASSUMPTION: more than twice a week].
   - Alternatives considered: modular monolith with Notifications extracted (chosen); service-based; microservices. The reverse path also costs: separating Payments from Registrations improves deploy but adds a network call to the critical path and requires coordinating seat and payment.
   - Secondary trade-off: the broker enabling independent Notifications deploy adds a hop; "delivery can be guaranteed, latency cannot".

## 7. Pitfalls

**Use when**: reviewing a deployability argument or ADR.

- Going deep into deploy tools: what matters is knowing blue-green and rollout exist.
- Choosing it as a top attribute without the requirements asking for it explicitly: "it is not such a primary attribute".
- Answering only "blue-green" or "Docker": those are pattern and technology. The chain needs attribute, category and tactic first.
- Calling a planned deploy outage availability.
- Confusing a configuration `.env` (defer binding, modifiability) with an environment variable that turns on functionality (feature flag, deployability).
- Forgetting the cost of blue-green (simultaneous active instances) and that losing the previous unit means no rollback.
- Proposing independent deploy per service with a shared database.
- Naming: since the exact English leaf names are not well established, write the common name (rollback, scaled rollout, script deployment, switches) and, if in doubt, the functional description. Do not invent names.
- Blue-green is variously called "a deploy tactic", "rollout patterns" and "a deploy strategy"; write the tree leaf (rollback or scaled rollout) and name blue-green as the way to achieve it.
- Treating lists such as "automate deployment (CI/CD), package environment, incremental/canary/blue-green, separate configuration from code, fast rollback" as the tactic tree: use the two-branch tree instead. Rollback is placed in deployability here (the availability book tree also has it).
- Explaining well: connect to the deploy pain in the requirements, state assumptions, and name the cost (blue-green duplicates instances; rolling has two versions coexisting).

## 8. Self-check

**Use when**: verifying you can reason about deployability without notes.

1. **"When new versions are deployed, the system is out of service for a long time." Attribute and tactics?** Deployability, because the deploy outage is planned and the goal is minimising downtime and being able to undo. Tactics: Deployability -> Managed deployment pipeline -> Rollback with blue-green (cost: duplicate instances) and Scaled rollout with rolling upgrade; feature flags to switch on per group. Second reading: Availability -> Recover -> Preparation and repair -> Software upgrade.
2. **EventHub R4 asks to deploy notification changes without interrupting registrations. Which two paths are valid?** (a) Move to a service-oriented architecture (not microservices, small team) so each module deploys separately. (b) Keep the architecture and apply downtime-reducing tactics: rolling, blue-green, feature flags.
3. **Blue-green vs rolling vs canary?** Blue-green: two full environments, switch routing, can go back; costs duplicate instances. Rolling: replace instances one by one until done. Canary: new version for a limited group routed by DNS or discovery.
4. **Trunk-based with environment variables controlling production code. Attribute and tactic?** Deployability -> Managed deployment system -> Switches / feature flags (feature toggle).
5. **Which attribute does Docker improve most and how?** Deployability -> Managed deployment system -> Package dependencies with consistent versions: the image packages the app with its dependencies and the same artefact runs everywhere; versioned images give rollback and blue-green. Alternative: restart policy as reintroduction (availability).
6. **Is a two-hour outage to deploy a new version an availability problem?** No, in the established reading: it is planned, so it is deployability; measure deploy downtime and rollback capability.
7. **Why is a gradual rollout hard with a monolith?** It is a single deploy and code unit: a change affects everything and there are no separate services to which a subset of traffic can be routed.
8. **Explain performance vs deployability in a modular monolith.** Shared process and DB give in-process calls and local transactions (performance wins) but every module change redeploys the core and a defect shares the critical-path process (deployability loses). Accept if performance is priority 1; mitigate with rolling, feature toggle and load tests; revisit if deploys become frequent.
9. **When should deployability be one of the two dominant attributes?** Only if the requirements state it explicitly (manual deploys, coordinating the whole team, cannot revert, "without interrupting"); otherwise prefer the attributes the requirements clearly indicate.

## 9. Summary in 10 lines

**Use when**: you need a final reminder of deployability.

1. Deployability: software deploys predictably in time and effort, and changes can be undone.
2. Weight "a little": conceptual level; know that blue-green, rollout and rollback exist.
3. Tree: Managed deployment pipeline (gradual rollout, rollback, script deployment) and Managed deployment system (multiple versions, package dependencies, switches).
4. Well established: the two branches and three named leaves; the other three are described without fixed names; English book names are [BEYOND THIS GUIDE].
5. Rollout patterns: blue-green (rollback, cost of duplicate instances), rolling upgrade, canary, feature flags / A-B testing.
6. Environment variables that switch code on in production are feature flags; a configuration `.env` is defer binding.
7. Planned outage for deploy is deployability, not availability; availability is justified with your own failures.
8. EventHub R4: two valid paths, a service-oriented architecture (not microservices) or deploy tactics without changing the architecture.
9. Docker -> Deployability -> Package dependencies with consistent versions (rollback and blue-green with versioned images).
10. Typical conflict: a modular monolith wins performance and loses deployability (everything is redeployed); accept, mitigate and revisit.
