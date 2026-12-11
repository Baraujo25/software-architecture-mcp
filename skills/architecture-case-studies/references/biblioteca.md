# Case Study: Biblioteca (library system with technical debt)

An older, shorter case that trains two things the five-step cases do not: mapping one quality attribute per stated problem, and justifying why the chosen views let you reason about each attribute. It also shows a valid answer that keeps a monolithic style and fixes the problems with tactics. Two variants exist (three concerns, and four problems with a module diagram); both are solved here, plus how the case would read with the five-step method.

## 1. Problem statement (first variant)

**Use when**: you want to attempt the case or check the facts behind the solution.

A library was chosen as an innovation center for library software, and its library management solution will be used to test new features that add more value to users. The software was developed years ago by volunteers and for a long time worked perfectly. The foundation that sponsors the library worries that the idea of innovating on top of the system will fail, because it has been accumulating technical debt for a long time. Today the library has millions of publications in various formats and tens of thousands of users who use the library's digital services every day.

The system is a monolithic application that provides an interface accessed by the different users. It is deployed on the library's own servers. It also has a component that notifies users whenever a new book of interest becomes available, as well as loan expirations.

The sponsors' concerns are that the system has these problems:

1. There are specific times and dates when concurrent user access causes a very high load, causing long delays in accessing the system's content.
2. Users can belong to different entities (for example a partner institution). These entities manage their credentials independently of the library system. Whenever an entity wants to join the system, each user must be manually replicated in the library system.
3. When new versions are deployed, the system is out of service for a long period.

What the design must deliver: (1) the quality attributes associated with the concerns, justified; (2) a new solution using architecture patterns and tactics, with the views that best document them; (3) how the new solution favors the attributes; (4) based on the structure categories (modules, C&C, allocation), why the views used let you reason about the favored attributes.

## 2. Reading the requirements and assumptions

**Use when**: you need the attribute per concern and the assumptions before designing.

Assumptions [ASSUMPTION]: B-1 the team is small and a full rewrite is not requested (the sponsors want to innovate on the system); B-2 there are own servers with a reasonable budget for a second application environment; B-3 the entities have a standard identity provider (IdP); B-4 numbers are assumptions.

Each concern maps to one attribute, as is established practice (one attribute per problem, reading the "other data"):

| # | Fact (statement) | Attribute | Theory | Scenario (numbers [ASSUMPTION]) |
|---|---|---|---|---|
| 1 | "concurrent access... very high load, causing long delays in accessing content" at "specific times and dates" | Performance | Concurrent, punctual peaks are performance, not scalability (no change of scale) | Source: library and entity users. Stimulus: concurrent access to content and catalog on a peak date. Artifact: content access and search. Environment: normal operation at peak (3,000 concurrent users). Response: delivers the content. Measure: P95 <= 2 s and 0 overload errors |
| 2 | "entities manage their credentials independently... each user must be manually replicated" | Security (authentication), with an integrability reading (cost of adding an entity) | Whoever authenticates need not be the system: the federated identity pattern focuses on authenticating. Integrability = minimize cost and risk of integrating foreign systems with no degrees of freedom | Source: a new entity (e.g. a partner institution). Stimulus: wants its users to log in with their credentials. Artifact: library access and authentication. Environment: integration time, library in production. Response: entity integrated, users log in without copied accounts. Measure: onboarding an entity <= 2 person-days; 0 users replicated by hand |
| 3 | "When new versions are deployed... out of service for a long period" | Deployability (not availability) | Deploy downtime is planned: "Availability does NOT apply since the downtime is planned". (In a similar problem where the redeploy's cause was an external API change, the accepted reading was modifiability; here the cause is the deployment itself -> deployability.) Deployability = minimize downtime and risk when going to production, with rollback. Second arguable reading, never the main one: if zero perceptible downtime is required, Availability -> Recover -> preparation and repair -> software upgrade | Source: development and operations team. Stimulus: deploys a new version. Artifact: the application in production. Environment: production during usage hours. Response: the new version enters service without cutting users, and can be rolled back. Measure: downtime <= 1 min per deploy; rollback <= 5 min |

Note on attribute 2: read as security, the tactic is Resist attacks -> Authenticate actors; read as integrability, Limit dependencies -> Adhere to standards. The solution (federate identity with a standard) is the same. OAuth is authorization, not authentication; identity comes from OpenID Connect.

General technical debt (modifiability) has no concrete phrase in the three concerns: it is context, named as a secondary attribute.

## 3. Style, patterns and tactics

**Use when**: you need the solution with its style decision, its tactics in chain and its mini-ADRs.

**Style**: keep the monolithic style, organized as a modular monolith (modules Catalog, Access and Users, Loans, Notifications, with internal interfaces) and replicated behind a load balancer. None of the three concerns is about modularity or per-part scaling; the statement asks to innovate on the system, not replace it, and a widely accepted answer to a downtime problem is "without changing architecture, with tactics that minimize downtime (rolling, blue-green, feature flags)". Service-based is the second option (reasonable later if per-part scaling or deployment is needed, but today it adds operational complexity nothing demands, and the team is small). Discarded: microservices (complexity, small team) and SOA with ESB (single point of failure and latency, against performance). The modular monolith is also an intermediate step if splitting becomes necessary.

| Attribute | Category | Tactic / pattern | Where and how | Technology |
|---|---|---|---|---|
| Performance | Manage resources | Maintain multiple copies of computations (pattern: load balancer) | N stateless instances behind a load balancer absorb the concurrent peak | NGINX with PM2 in cluster mode (PM2 is also active redundancy, availability) |
| Performance | Manage resources | Maintain multiple copies of data | Cache of catalog results and frequently queried content metadata, by key; heavy digital content served from a cache close to the user | Redis for catalog; reverse proxy with cache or CDN for content |
| Performance (complementary) | Manage resources | Introduce concurrency (pattern: Pub/Sub with queue) | The notifier stops running inside the application: it publishes events to a queue and a worker sends them. Frees CPU at peaks. Variant: Limit event response | RabbitMQ, or Bull on Redis |
| Security | Resist attacks | Authenticate actors (pattern: federated identity) | The library (service) trusts each entity's IdP (trust relationship): the user authenticates at their entity, the IdP issues a signed token and the library validates it. The entity authenticates; the library authorizes (roles, loans) | OpenID Connect with JWT (verifying the signature also covers message integrity). OAuth only if delegated authorization is added |
| Integrability (support) | Adapt | Tailor interface | A claims adapter per entity translates the IdP's attributes to the library's internal profile without touching the entity's IdP | Configurable mapping component per entity |
| Deployability | Manage the deployment pipeline | Gradual rollout and rollback (replacement pattern: blue-green; alternative rolling) | Two application environments: the new version goes to the idle one and the load balancer routing is switched; rollback is switching the pointer back. Blue-green is the same mechanism as the book's software upgrade | NGINX as the pointer; PM2 reload without downtime in each environment |

Mini-ADRs (each with options, (+) and (-)):

```text
Federate identity with each entity's IdP
Options:  replicate users by hand | a synchronization service | federate -> federate.
(+) Manual replication disappears; adding an entity becomes configuring a trust relationship.
(-) The library depends on each entity's IdP: if an entity's IdP fails, its users cannot log in
    (third-party availability); the trust relationship and per-entity claims mapping must be
    managed; the client talks to two actors (IdP and library).

Replicate the application and add a data cache
Options:  one bigger instance | replicate | replicate with cache -> replicate with cache.
(+) Absorbs the peak at bounded cost.
(-) The application must be stateless; the cache may return stale data (TTL); the shared
    database becomes the bottleneck and remains a single point.

Blue-green deployment
Options:  keep current deployment | rolling | blue-green -> blue-green.
(+) Near-zero downtime and immediate rollback.
(-) Two active environments at once (more infrastructure cost); database schema changes must be
    backward compatible because both versions share the database; more pipeline complexity.
```

## 4. Views

**Use when**: you need two views (C&C and allocation) and the justification of which structure lets you reason about each attribute.

Established practice associates performance with "deployment and C&C", availability with "C&C and deployment" and security with "deployment and possibly C&C". Hence two views.

### 4.1 View 1: components and connectors (for architects and the development team)

```text
 [Library or entity user] --«HTTPS»--> «component» Load balancer
                                             | «HTTP»
                                             v
 +-----------------------------------------------------------+  «OIDC/HTTPS»   «external»
 | «component» Library application (2..N instances)          |---------------> [Entity IdP]
 |  [Access (validates token, maps claims)] [Catalog]        |  IIdentity (req.)
 |  [Loans] [Notifications (producer)]                       |
 +---+----------------+-----------------------+---------------+
     | «TCP»          | «SQL»                 | «AMQP» ILibraryEvent
     v                v                       v
 «cache» Cache    «database» DB          === «queue» Notifications queue ===
 ICatalogCache    (catalog, users,                 | «AMQP»
                   loans)                          v
                                 [«worker» Notifier] --«SMTP»--> «external» [Mail provider]
```

Elements: component symbol with internals one level deep; domain interfaces (IIdentity, ICatalogCache, ILibraryEvent); ports with protocol; queue drawn; externals (IdP, mail provider) and database. Everything in the tactics table appears, except the deployment environment (view 2). Stakeholders: architects and development team, who evaluate the authentication flow and what is synchronous or asynchronous.

### 4.2 View 2: allocation (UML deployment), for operations and infrastructure

```text
«node» Load balancer --- active pointer ---> «node» Blue environment      «node» Green environment
                                             [«artifact» App v_current] xN [«artifact» App v_new] xN
                                                     |«deploy»                    |«deploy»
                                                     +---------- share -----------+
                                                     v                            v
«node» Cache node [«artifact» Redis]   «node» DB node [«artifact» Relational DB]   «node» Broker node [«artifact» Broker] [«artifact» Worker]
«node» Reverse proxy / CDN (content)   «external» IdP of each entity
Deployment switches the load balancer pointer from blue to green; rollback switches it back.
```

Relations: «deploy» dependency artifact-node; both environments use the same database and cache. The own server (from the statement) is a node.

### 4.3 How the solution favors the attributes

| Attribute | How | Which element |
|---|---|---|
| Performance | The access peak is spread over N instances; repeated catalog queries and content are served from cache without hitting the database; notifications leave the users' path | Load balancer + instances (compute copies); cache and proxy (data copies); queue + notifier (introduce concurrency) |
| Security (authentication) and integrability | Users authenticate at their entity and the library validates the signed token: no replicated accounts, and adding an entity is configuring trust and mapping | Federated identity (authenticate actors); Access with per-entity tailor interface |
| Deployability | The new version deploys to the idle environment and traffic switches at the end: downtime goes from "long period" to under 1 min, and rollback is switching the pointer | Blue-green on the load balancer (gradual rollout and rollback); second reading: availability software upgrade |

Cost, said in the answer: more infrastructure (second environment, cache, broker), dependency on each entity's IdP, potentially stale cached data.

### 4.4 Why these views let you reason about the attributes

The definition: architecture is "the set of structures needed to reason about the system": elements, relations and properties of both. Structures group into modules (how the code is organized), components and connectors (runtime elements and their communication) and allocation (mapping to execution and deployment infrastructure). A view represents a structure. You reason about an attribute with the structure where that attribute "happens":

| Attribute | Structure category | View | What it lets you reason about |
|---|---|---|---|
| Performance | C&C (runtime) and allocation | Views 1 and 2 | How many compute copies exist, which communication is synchronous or asynchronous, where the cache is and which node does what: where time is lost and where capacity is added |
| Security (authentication) | C&C and possibly allocation | View 1 (and nodes of view 2) | Who authenticates, which interface the token crosses, where it is validated and what trusts what (trust relationship with the IdP) |
| Deployability | Allocation | View 2 | Which artifact runs on which node, how many environments there are and who receives traffic at each moment; downtime and rollback are visible there (elaboration) |

The module structure is not used because none of the prioritized attributes is solved there. If technical debt (modifiability) were added, the relevant view would be modules (uses or layers), which lets you evaluate the impact of a change.

## 5. Reading the case with the five-step method

**Use when**: you want to rehearse Biblioteca with the same deliverables as AgroTrack.

- Dominant attributes: performance (concurrent peaks) and security (authenticate actors: entities "manage their credentials independently"); integrability (cost of adding an entity) as a one-line variant, since you name one attribute per slot; deployability stays third (usually a minor attribute).
- Style: replicated modular monolith; microservices and SOA discarded; service-based as second option.
- Three ADRs (no technologies): (1) federate identity with each entity's IdP (Security -> Resist attacks -> Authenticate actors, with federated identity; integrability variant: Limit dependencies -> Adhere to standards [OIDC] + Adapt -> Tailor interface); (2) compute and data copies for concurrent access (Performance -> Manage resources); (3) two-environment deployment with routing switch (Deployability -> gradual rollout and rollback). Each with the (+) and (-) of section 3.
- View: View 1 (C&C), with View 2 only if preferred. Tactics: compute copies (NGINX with PM2), data copies (Redis), authenticate actors (OpenID Connect with JWT).
- Alternative: service-based (Catalog and Access as services), the second option and not discarded. Gains moderate per-service scalability (absorb the access peak by replicating only Catalog) and partially independent deployment; loses operational simplicity and, with a shared database, gains no fault isolation. Not microservices nor SOA, because they were discarded.

## 6. Second variant: four problems on the same library

**Use when**: you want to practice identifying a pattern from a module diagram and mapping four concerns to attribute, tactic and view.

Statement (abridged where the source abridges): the same library, with four main features: (a) Catalog management (add, update, delete and search publications); (b) User management (registration, authentication and profiles); (c) Loan management (loan and return, late fines); (d) Notification management (due dates, overdue books and other updates). A simplified module diagram of the system is given (not available in text). Later the library is chosen as an innovation center; the foundation worries because of technical debt from lack of maintenance. Problems: (1) developing new features takes too long because each change propagates to several business entities, functions and layers; (2) with many concurrent users, catalog search response times exceed what users tolerate; (3) discovering innovations would require production tests comparing implementations of the same feature; (4) notifications are a problem because of their quantity and because they are synchronous; the external mail provider often responds slowly, degrading system performance.

Deliverables: identify the pattern of the diagram, describe it and its attributes, and discuss whether it is well used for maintainability; associate the four concerns to attributes; propose a solution with patterns and tactics; explain it with Views and Beyond views and UML, showing where each tactic applies.

### 6.1 The pattern

The figure shows Controllers, DomainEntities and DAL modules. The common reading of this figure is Layers (elaboration; the figure is not in the text).

- The pattern: Layers. Context and problem: a system that must change parts without the change propagating; solution: layers with a one-direction "allowed to use" rule (each layer uses only the adjacent lower one). Favors maintainability (modifiability), testability and portability; can hurt performance through indirection.
- Is it well used for maintainability? Look at the arrows: if dependencies go one way and each layer uses only the adjacent one, yes. If a layer skips another (Controllers using DAL directly), there is layer bridging and "that no longer makes it very modular". Always draw the direction of use.

### 6.2 The four problems

| # | Problem | Attribute | Category -> tactic (pattern) | View | (+) | (-) |
|---|---|---|---|---|---|---|
| 1 | "each change propagates to several business entities, functions and layers" | Modifiability | Increase cohesion -> split module / redistribute responsibilities; Reduce coupling -> restrict dependencies (Layers without bridging; modular monolith by domain) | Modules: uses or layers | The change does not propagate across layers or modules | More indirection (performance) |
| 2 | Catalog search slower than tolerated | Performance | Manage resources -> multiple copies of data (cache of frequent searches) and multiple copies of computations. Many reads, few writes: a CQRS candidate (pattern); established practice gives it as "the best" for heavy queries separated from inserts. A replica alone is not CQRS | C&C and deployment | Less database load, more capacity at peak | Stale cache data; stateless application |
| 3 | Production tests comparing implementations of the same feature | Deployability | Manage the deployed system -> switches / feature toggles, and Manage the deployment pipeline -> gradual rollout (canary, A/B). Established reading: environment variables controlling code in production = deployability, feature toggle. Modifiability complement: Defer binding -> polymorphism to choose the implementation at runtime | C&C (which implementation serves) | Compare implementations in production with low risk | Flag complexity to clean up |
| 4 | Synchronous notifications; slow mail provider degrades performance | Performance | Manage resources -> introduce concurrency (Pub/Sub with queue and worker); variant: limit event response. The worker's retry is availability, and the provider is a third party, so the attribute is performance (the degradation is ours) | C&C | A slow mail provider no longer degrades the system | Temporal consistency of notices; more pieces |

Solution: a style coherent with "no full rewrite": a modular monolith with restricted layers (modules Catalog, Users, Loans and Notifications, one-direction use rules, no layer bridging) for problem 1; cache and compute copies for 2; switches / feature toggles with gradual rollout for 3; Pub/Sub with queue and notification worker for 4.

Views: module view (uses/layers) for problem 1, where "restrict dependencies" and "split module" are visible (established reading: modifiability and impact of change -> "Modules/Uses"); C&C view for problems 2-4: instances behind a load balancer (compute copies), cache (data copies), queue and notification worker (introduce concurrency), and the point where the switch chooses the implementation (A/B). UML elements: packages and dependencies for modules; components, provided and required interfaces, ports with protocol and the drawn queue for C&C.

```text
Module view (uses), one-direction dependencies:
 «package» Controllers --uses--> «package» Domain services [Catalog][Users][Loans][Notifications] --uses--> «package» DAL
 (no module skips layers; Notifications only publishes through the broker's interface)

C&C view with tactics placed:
 [Users] --«HTTPS»--> [Load balancer] --«HTTP»--> [App xN: Catalog, Loans, Notifications (producer)]
 [App] --«TCP»--> [«cache» Catalog cache]                                  (data copies, problem 2)
 [App] --«AMQP»--> [«queue» Notifications queue] --> [«worker» Notifier] --«SMTP»--> «external» [Mail provider]   (concurrency, problem 4)
 [App: «switch» implementation selector by configuration]                  (feature toggles, problem 3)
```

## 7. Related technology and theory exercises

**Use when**: you want the short theory answers that accompanied the case (Node architecture, microservices, ORM/ODM, structures, PM2, Pub/Sub).

| Exercise | Model answer |
|---|---|
| Diagram Node.js's architecture with the most suitable Views and Beyond view | C&C: the description talks about runtime elements (event loop, internal threads, native components) and how they communicate (delegate, enqueue the result as callback). Components: V8 engine with call stack; libuv with event loop (single thread) and event/callback queue; libuv internal worker threads; native OS components (file system, network). Blocking I/O is delegated; on completion resolve/reject; the event loop passes the callback to the call stack when synchronous work ends |
| Pattern that abstracts each OS's native implementation, and its structure | Layers (a platform abstraction layer, in Node libuv, hides the native part; established practice associates portability with Layers; that libuv is that layer is this guide's reading). Its elements belong to the module structure (uses or layers view: "allowed to use") |
| Microservices: an attribute favored and one not | Favored: scalability (or modifiability and continuous deployment): each service scales and deploys separately with its own code, repository and database. Not favored: performance (communication between services: latency and network failures) or simplicity; also operational complexity and distributed data management |
| ORM advantages, Node package, structure to document it | Object-relational mapping (objects, not rows), abstracts SQL for common operations, eases migrations, theoretically engine-agnostic (never 100 %), more modifiable, prevents SQL injection. Cost: "the simpler the ORM, the more it does behind and the less control you have"; never give an ORM full control in production. Packages: Sequelize, TypeORM or Prisma. Structure: modules (uses or layers: the data-access layer depends on the ORM), complemented with C&C for the runtime connection (elaboration) |
| Structure categories and their views with UML elements | Modules: decomposition ("is part of", responsibilities and cohesion), uses ("uses", impact of change), layers ("allowed to use"); UML packages, dependencies, classes. C&C: components and connectors, attachment relation, protocol, synchrony, interfaces; UML components, provided/required interfaces, ports, connectors, protocol stereotypes. Allocation: software and platform, "deployed on"; UML nodes, artifacts, «deploy» dependencies |
| Node + PM2 for performance and scalability; tactics | Node runs each instance on one thread; PM2 cluster mode launches one instance per core on the same port and spreads load. Performance -> Manage resources -> multiple copies of computations (also supports horizontal scalability) plus active redundancy and reintroduction of failed instances (availability). Limits: no autoscaling; one machine does not cover its own failure. Stateless service required |
| Publish/Subscribe: attribute favored, attribute not favored, common technologies | Favored: modifiability (producers and consumers are independent; add a subscriber without touching the publisher). Not favored: performance and testability (an intermediary adds latency). Technologies: Bull on Redis, or RabbitMQ; components: publisher, broker (with its exchange), queues, subscribers/workers |
| ODM advantages and Node package | Object Document Mapper maps documents to objects; package: Mongoose. Define a Schema with validations (required, unique, trim), a Document and a model whose name defines the collection. Advantages: structure and validation in the application, simple relations, typed queries. Limits: validations only at runtime (not in the database) and no ACID transactions |

## 8. Review notes

**Use when**: you want to check your Biblioteca answer against the expected criteria.

| Part | What is expected |
|---|---|
| Attributes per concern | One attribute per problem from the phrase: concurrent load = performance; independent entity credentials = security (authentication) or integrability, naming one and justifying it; long redeploy is planned, so not availability: deployability |
| Solution | Pattern or tactic named with attribute and category, and the sacrifice said; solving downtime "without changing architecture, with tactics that minimize downtime (rolling, blue-green, feature flags)" is accepted |
| Views | The views that show the tactics: performance with "C&C and deployment"; security with "deployment and possibly C&C" |
| How it favors | An explicit solution -> attribute relation, with the cost assumed |
| Why the views let you reason | Define the three structure categories and justify with which one each attribute is reasoned |
| Theory exercises | Short, precise answers with the name of the pattern, attribute and tool; "technology: no more than mentioning" |
| Second variant | Attribute and tactic per problem, with the views that place them |

Self-check: **The third problem is long downtime when deploying. Deployability or availability? Two tactics.**
Deployability: the downtime is planned and "availability does NOT apply since the downtime is planned". If an external change caused the redeploy, the accepted reading is modifiability. Second arguable reading, never the main one: if zero perceptible downtime is demanded, Availability -> Recover -> preparation and repair -> software upgrade. Tactics: Deployability -> gradual rollout and rollback (blue-green: deploy the new version to the idle environment and switch the load balancer pointer; rolling: replace instances one at a time) and switches / feature toggles. (-): two active environments cost more and the database schema must be backward compatible.
