# UML Component Diagram (Component-and-Connector View)

Step-by-step procedure to document a design as a detailed UML component diagram: the component-and-connector (C&C) view that shows how your style, ADRs and tactics satisfy the chosen quality attributes.
Covers the notation that reviewers check element by element, the coherence rule with the rest of the design, a full worked example (Agrotrack, service-based) in ASCII and PlantUML, how to explain the diagram against each attribute, checklists, common notation errors, and a self-check.
For structures, views, and which view fits which attribute, see [structures-and-views.md](structures-and-views.md).

## 1. What this step produces

**Use when**: you reach the design step "Document a view (UML component diagram)" and need to know exactly what the deliverable is.

The task, as typically stated in a design exercise: "Identify an architectural view that best describes the proposed solution and produce a detailed diagram, in UML format, that lets you clearly document your decisions. Explain how the diagram contributes to satisfying the selected quality attributes."

So the deliverable has three parts:

1. **The view**: its name, its stakeholders, and one line on why this view.
2. **A detailed UML diagram** documenting your decisions.
3. **An explanation** of how the diagram contributes to each selected quality attribute (one sentence per attribute is enough).

How it is reviewed: not whether it "compiles" or whether it has code, but whether every UML element is right: "every little thing done or not done in the UML counts". The diagram "has to be detailed: component, internal component, interface, port, protocol." It carries a large share of the design's value; a weak UML diagram undermines the whole design.

## 2. Choosing the view

**Use when**: deciding between a C&C view and a deployment view for the main diagram.

1. **Default: component-and-connector (componentes y conectores).** A typical worked case is solved with a component diagram "that shows the interfaces you will have to connect to the other services, that shows the database, that shows the queue, obviously, with the different workers."
2. You can explain everything in one view; "what is done has to be very well done", and you may declare that you detail only one part.
3. **Deployment is admissible** ("make a component or deployment diagram"), but it is not the usual choice; recommending it as the main view by default is a mistake. Choose deployment as the main view only when the case justifies it (VMs, containers, network zones).
4. Justify with the attribute-to-view map: performance maps to "C&C and deployment" (see [structures-and-views.md](structures-and-views.md), section 4). For MediTurno, the C&C view was chosen with that justification.
5. Write it down: view name + stakeholders + one line "why this view" (attribute to view). Example: "C&C view, for architects and the development and operations team (the organization has a small operations team). It shows the queue, the workers, the instances and the communication with external systems, which is what decides performance and integrability."

## 3. Notation reference

**Use when**: drawing any element and you need its meaning and exact symbol.

| Element | What it is | How to draw it |
|---|---|---|
| Component (componente) | Whatever you want to have an identity at runtime; chosen "at convenience" (a folder is not necessarily a component) | Rectangle with the component icon in the corner, plus a stereotype. "The notation matters, the little component symbol, and it cannot be a circle like that, because you'd say: what is this? A balloon?" |
| Interface (interfaz) | A data structure passed from one component to another; it guarantees that "just anything" is not sent or received. Named at domain level: if a pet DTO travels between A and B, the interface is `Pet` (Mascota) | Between components. "They don't send a bible. They send a pet DTO, but there, instead of calling it DTO, you put a Pet interface, because you are thinking at a top level" |
| Provided interface (interfaz provista) | What the component exposes in a certain format | Full circle (lollipop, "paleta") attached to the providing component |
| Required interface (interfaz requerida) | "It is like the mouth": the component only accepts something of a certain format | Half-circle (socket) on the consuming component; dashed dependency arrow from the required side to the provided side |
| Port (puerto) | A "membrane" between the inside and the outside of the component; expresses particulars of the data passage (HTTP, AMQP, TCP, SMTP). Not the operating-system port or a Docker port | Small square on the component border, protocol as its stereotype |
| Connector (conector) | Dependency or delegation (`delegate` toward an internal component) | Dashed line or arrow between ports/interfaces, single-headed, from user to provider. In Pipes and Filters the connector is the pipe |
| Stereotype (estereotipo) | Extends UML; any stereotype is allowed. Used for the port protocol and for the component type | `«http»`, `«amqp»`, `«service»`, `«queue»`, `«worker»`, `«database»`, `«broker»`, `«external»` |
| Internal components (componentes internos) | Internal view ("double click"): at least one level | Components inside another component, with ports separating inside from outside |
| Queue (cola) | "We can draw the little queue" | Component stereotyped `«queue»` (inside the broker that holds it) |
| Nodes and artifacts (deployment only) | Node: element with speed, memory or processing; artifact deployed via a `deploy` dependency | Node box, artifact joined by `«deploy»`, `«executionEnvironment»` |

Note on circle and half-circle: the informal explanation is that the required interface "is like the mouth". The exact drawing (circle = provided, half-circle = required, dashed dependency from required to provided) is the standard UML notation, as in a reference diagram where `webapp` requires (socket) the interface that `negocio` provides (lollipop).

### Stereotype catalog

| Stereotype | Use for | Comes from |
|---|---|---|
| `«component»` / `«service»` | A business service or main runtime component | Chosen style (for example service-based) |
| `«gatekeeper»` | Access gateway that validates credentials before reaching internal services | Security pattern Gatekeeper (authenticate actors tactic) |
| `«tailor»` or `«adapter»` | An adapter that translates a third party's format | Integrability tactic Tailor interface |
| `«message broker»` / `«broker»` | Message broker containing queues or topics | Queue + workers decision |
| `«queue»` (also `«queue durable»`) | A queue, always drawn when there is messaging | Queue + workers decision |
| `«topic»` | Publish/subscribe topic | Pub/sub decision |
| `«worker»` | Consumer that processes queued work | Introduce concurrency tactic |
| `«subscriber»` | Topic subscriber | Pub/sub decision |
| `«database»` / `«RDBMS»` | Database | Case data |
| `«cache»` | Cache | Performance tactic (maintain copies of data) |
| `«external»` (in some sources `«externo»`, or `«API externa»`) | A system outside the team's control | Case data |
| `«controller»`, `«filter»`, `«pipe»` | Other type markers seen in examples | Style |
| `«HTTP»`, `«HTTPS»`, `«AMQP»`, `«SQL»`, `«TCP»`, `«SMTP»` | Port / connector protocol | Communication mechanism |

### Multiplicity

Show several instances of the same component with a multiplicity such as `2..N` on the component instead of drawing two identical boxes. Example: "Appointments and Schedule x N" behind a load balancer. Legend line: "multiplicity 2..N = instances of the same component".

### Minimum legend (always, in a corner)

```text
Legend
  O   (circle)        = provided interface
  (   (half-circle)   = required interface
  []  on the border   = port, protocol in the stereotype
  «external»          = system outside the team's control
  «queue»             = queue drawn explicitly
  2..N                = instances of the same component
  Dependency arrow    = from who uses to who provides
  Nested boxes        = internal component (1 level)
```

## 4. The coherence rule

**Use when**: you have already chosen a style, written ADRs, and selected tactics, and you are about to draw.

Everything you named elsewhere in the design must appear in the diagram:

- "You said there was a message queue system for X. Well, show me the component. That has to be reflected."
- If an ADR or a tactic mentions a queue, a cache, a load balancer, an adapter, or a gatekeeper, the diagram draws it.

| Where it was named | What must appear in the diagram |
|---|---|
| Chosen architectural style (see skill-architecture-styles-patterns://references/styles.md) | The services or modules of that style |
| ADRs (see skill-architecture-decision-records://references/adr-examples.md) | Queue + workers, adapters, load balancer with N instances, gatekeeper |
| Tactics (see skill-architecture-quality-attributes://references/tactics-overview.md) | Cache, load balancer, queue |
| Requirements / problem statement | Databases, external systems (`«external»`) |

A diagram that contradicts the rest of the design (you named a queue and it is not there) loses coherence, which is one of the most serious defects.

## 5. Step-by-step procedure

**Use when**: actually drawing the diagram. Follow the steps in order. (The organization of the steps is an [ASSUMPTION]; each step is backed by established practice.)

1. **Choose the view.** C&C, or deployment if the case justifies it. Write: view name + stakeholders + one line "why this view".
2. **List the components from what you already decided.**
   1. From the chosen style: services or modules.
   2. From the ADRs: queue + workers, adapter, load balancer with xN, gatekeeper.
   3. From the tactics: cache, load balancer, queue.
   4. From the requirements: database(s), external systems marked `«external»`.
3. **For each component:**
   1. Draw the component symbol and its stereotype.
   2. Add internal components one level deep (at least on the key components).
   3. Add provided interfaces (circle) and required interfaces (half-circle) with domain names (`EventRegistration`, `Pet`), never implementation names (`PetDTO`, `UserEntity`).
   4. Add ports on the border with the protocol as stereotype (`«HTTP»`, `«AMQP»`, `«SQL»`).
4. **Draw the connectors** between ports and interfaces, with the correct dependency direction (single-headed, from user to provider) and `delegate` from an outer port to the internal component that handles it.
5. **Add a short legend** (2 to 3 lines) and declare what is not detailed ("only X is detailed").
6. **Below the diagram, write one sentence per quality attribute**: how the diagram satisfies it (element in the diagram, tactic, effect). See section 8.
7. **Run the 8-item checklist** in section 9.

Optional but useful for a large design: deliver two tables alongside the drawing, a connector table (connector id, from, to, interface, protocol) and a component table (component, internal components, provided interfaces, required interfaces, ports). The worked example below uses both.

## 6. Worked example: Agrotrack (service-based)

**Use when**: you want a complete, reviewed model to imitate. This is one proposal, not the only valid one ("these cases have no single solution").

### Context of the design

- Dominant attributes: performance (harvest-season peaks) and integrability (IoT sensors and GPS, certifiers, client ERPs).
- Style: service-based (no microservices: small team).
- ADR-1: Integrability, Adapt (Adaptar), Tailor interface: adapters per external system. Trade-off: (-) a point of failure.
- ADR-2: Performance, Manage resources (Manejar / gestionar recursos), Introduce concurrency (Introducir concurrencia): queue + workers for delay-tolerant events. Trade-off: (-) consistency.
- ADR-3: Modifiability, Reduce coupling (Reducir acoplamiento), Restrict dependencies (Restringir dependencias): services call each other only through their interfaces.
- Reserve decision / tactic: Security, Resist attacks, Authenticate actors (Autenticar actores) implemented with the Gatekeeper pattern (JWT or OpenID Connect).
- Critical events must be consistent and auditable; delay-tolerant events can be deferred.
- Mobile intermittent connectivity (local storage and synchronization) is declared as a client-side [ASSUMPTION] and not detailed.

See skill-architecture-case-studies://references/agrotrack.md for the full case.

### View statement

C&C view, for architects and the development and operations team (the cooperative has a small operations team). Attributes shown: performance and integrability (and modifiability if selected).

### Component table

| Component (symbol + stereotype) | Internal components (1 level) | Provided (circle) | Required (half-circle) |
|---|---|---|---|
| `«gatekeeper»` Access gateway (Gateway de acceso) | Token validator (Validador de token), Router (Enrutador) | PlatformAccess | Identity, EventRegistration, LotQuery |
| `«component»` Events Service (Servicio Eventos) | Rule validator (Validador de reglas), Publisher (Publicador) | EventRegistration | DeferrableEvent, LotHistory |
| `«component»` Reports Service (Servicio Reportes) | Report builder (Armador de reportes) | LotQuery | LotHistory |
| `«component»` Integrations (Integraciones) | IoT adapter, Certifiers adapter, ERP adapter (all `«tailor»`) | (none inward) | Sensors, Certification, ClientERP, DeferrableEvent, EventRegistration |
| `«message broker»` with `«queue»` Event queue and `«queue»` Problem queue (cola de problemáticos, dead-letter) | the two queues, drawn | DeferrableEvent | (none) |
| `«worker»` Event processor (Procesador de eventos) | Consumer (Consumidor), Retries (Reintentos) | (none) | DeferrableEvent, LotHistory |
| `«database»` Event and history DB (RDBMS) | (none) | LotHistory | (none) |
| `«external»` Mobile / Web app; Auditors and clients; Authentication provider; Sensors / cameras / GPS; Certifiers; Client ERPs | | external interfaces (Identity, Sensors, Certification, ClientERP) | PlatformAccess (app, auditors) |

Original domain interface names: AccesoPlataforma (PlatformAccess), Identidad (Identity), RegistroEvento (EventRegistration), ConsultaLote (LotQuery), EventoDiferible (DeferrableEvent), HistorialLote (LotHistory), Sensores (Sensors), Certificacion (Certification), ERPCliente (ClientERP). One version of the worked case prefixes them with `I` (`IRegistroEvento`); the drawn version uses domain names without prefix. Both are acceptable; be consistent. Likewise, adapters appear as `«tailor»` or `«adapter»`, and external systems as `«external»` or `«externo»`.

### Connector table

| # | From, to | Interface (domain name) | Port protocol |
|---|---|---|---|
| C1, C2 | Mobile / Web app, and Auditors and clients, to Gateway | PlatformAccess | `«HTTPS»` |
| C3 | Gateway to Authentication provider (external) | Identity (required) | `«HTTPS»` |
| C4 | Gateway to Events Service | EventRegistration | `«HTTP»` |
| C5 | Gateway to Reports Service | LotQuery | `«HTTP»` |
| C6 | Events Service (Publisher) to Event queue | DeferrableEvent | `«AMQP»` |
| C7 | Event queue to Event processor | DeferrableEvent | `«AMQP»` |
| C8 | Events Service to DB (critical events, consistent and auditable) | LotHistory | `«SQL»` |
| C9 | Event processor to DB (deferred events) | LotHistory | `«SQL»` |
| C10 | Reports Service to DB (read) | LotHistory | `«SQL»` |
| C11 to C13 | Integrations adapters to Sensors/cameras/GPS, Certifiers, ERP | Sensors, Certification, ClientERP (provided by the external systems) | `«HTTPS»` [ASSUMPTION] |
| C14 | Integrations to Event queue (readings) | DeferrableEvent | `«AMQP»` |
| C15 | Integrations to Events Service (critical events, for example certificates) | EventRegistration | `«HTTP»` |

### ASCII rendering

```text
 «external»               «external»                «external»
 [Mobile / Web app]       [Auditors and clients]    [Authentication provider]
      | C1 «HTTPS»             | C2 «HTTPS»                ^ C3 «HTTPS»
      | PlatformAccess (      | PlatformAccess (           | Identity (required)
      v                        v                            |
+-------------------------------------------------------------------------------+
| «gatekeeper» Access gateway        O PlatformAccess                           |
|   [Token validator]  [Router]      ( Identity  ( EventRegistration  ( LotQuery |
+-----------------[«HTTP»]--------------------------[«HTTP»]--------------------+
                     | C4 EventRegistration           | C5 LotQuery
                     v                                v
+---------------------------------+    +---------------------------------+
| «component» Events Service      |    | «component» Reports Service     |
|  O EventRegistration            |    |  O LotQuery                     |
|  [Rule validator] [Publisher]   |    |  [Report builder]               |
+--[«SQL»]-----------[«AMQP»]-----+    +--------------[«SQL»]------------+
     |                 | C6 DeferrableEvent             | C10 LotHistory (read)
     |                 v                                |
     |   +========= «message broker» ==========+        |
     |   ||  O DeferrableEvent                 ||       |
     |   ||  «queue» Event queue               ||       |
     |   ||  «queue» Problem queue (DLQ)       ||       |
     |   +==============[«AMQP»]===============+        |
     |                   | C7 DeferrableEvent           |
     |                   v                              |
     |   +--------------------------------------+       |
     |   | «worker» Event processor             |       |
     |   |   [Consumer] [Retries]               |       |
     |   +----------------[«SQL»]---------------+       |
     | C8 LotHistory       | C9 LotHistory              |
     | (critical)          | (deferred)                 |
     v                     v                            v
+-------------------------------------------------------------------------------+
| «database» Event and history DB (RDBMS)                O LotHistory           |
+-------------------------------------------------------------------------------+

+-------------------------------------------------------------------------------+
| «component» Integrations                                                      |
|   [IoT adapter «tailor»]  [Certifiers adapter «tailor»]  [ERP adapter «tailor»]|
|   C14 [«AMQP»] DeferrableEvent  ---> Event queue (readings)                   |
|   C15 [«HTTP»] EventRegistration ---> Events Service (critical events)        |
+-------[«HTTPS»]--------------------[«HTTPS»]-----------------[«HTTPS»]--------+
          | C11 Sensors               | C12 Certification        | C13 ClientERP
          v                           v                          v
 «external» [Sensors · cameras · GPS] «external» [Certifiers]  «external» [Client ERPs]

Note: View = C&C. For: architects and development and operations team.
      Critical: Events Service writes directly to the DB (consistent, auditable).
      Deferrable: queue, worker, DB.
Legend: O provided | ( required | [«P»] port with protocol | «external» outside the
        team's control | «queue» queue drawn | nested [..] = internal component (1 level)
```

### PlantUML rendering

A rendering aid for the same model. Lollipops are drawn as `()` interfaces attached to the provider; required interfaces as dashed dependencies from the consumer's port to the interface.

```plantuml
@startuml agrotrack-cc-view
title C&C view - Agrotrack (service-based)\nFor: architects, development and operations team
skinparam componentStyle uml2

component "Mobile / Web app" as App <<external>>
component "Auditors and clients" as Aud <<external>>
component "Authentication provider" as IdP <<external>>
component "Sensors / cameras / GPS" as Sens <<external>>
component "Certifiers" as Cert <<external>>
component "Client ERPs" as Erp <<external>>

() "PlatformAccess" as I_PA
() "Identity" as I_ID
() "EventRegistration" as I_ER
() "LotQuery" as I_LQ
() "DeferrableEvent" as I_DE
() "LotHistory" as I_LH
() "Sensors" as I_SE
() "Certification" as I_CE
() "ClientERP" as I_ERP

component "Access gateway" as GW <<gatekeeper>> {
  portin "«HTTPS»" as GW_in
  portout "«HTTPS» " as GW_idp
  portout "«HTTP»" as GW_out
  component "Token validator" as GW_tok
  component "Router" as GW_rt
}

component "Events Service" as SE <<component>> {
  portin "«HTTP»" as SE_in
  portout "«AMQP»" as SE_amqp
  portout "«SQL»" as SE_sql
  component "Rule validator" as SE_val
  component "Publisher" as SE_pub
}

component "Reports Service" as SR <<component>> {
  portin "«HTTP» " as SR_in
  portout "«SQL» " as SR_sql
  component "Report builder" as SR_rb
}

component "Message broker" as MB <<message broker>> {
  portin "«AMQP» " as MB_in
  portout "«AMQP»  " as MB_out
  queue "Event queue" as Q_ev <<queue>>
  queue "Problem queue" as Q_dlq <<queue>>
}

component "Event processor" as WK <<worker>> {
  portin "«AMQP»   " as WK_in
  portout "«SQL»  " as WK_sql
  component "Consumer" as WK_c
  component "Retries" as WK_r
}

component "Integrations" as INT <<component>> {
  portout "«HTTPS»  " as INT_ext
  portout "«AMQP»    " as INT_amqp
  portout "«HTTP»  " as INT_http
  component "IoT adapter" as A_iot <<tailor>>
  component "Certifiers adapter" as A_cert <<tailor>>
  component "ERP adapter" as A_erp <<tailor>>
}

database "Event and history DB (RDBMS)" as DB <<database>>

' provided interfaces (lollipops)
GW_in - I_PA
IdP - I_ID
SE_in - I_ER
SR_in - I_LQ
MB_in - I_DE
DB - I_LH
Sens - I_SE
Cert - I_CE
Erp - I_ERP

' delegation to internal components
GW_in ..> GW_tok : <<delegate>>
SE_in ..> SE_val : <<delegate>>
MB_in ..> Q_ev : <<delegate>>

' required interfaces (dependencies from user to provider)
App ..> I_PA : C1
Aud ..> I_PA : C2
GW_idp ..> I_ID : C3
GW_out ..> I_ER : C4
GW_out ..> I_LQ : C5
SE_amqp ..> I_DE : C6
WK_in ..> MB_out : C7 DeferrableEvent
SE_sql ..> I_LH : C8 critical
WK_sql ..> I_LH : C9 deferred
SR_sql ..> I_LH : C10 read
INT_ext ..> I_SE : C11
INT_ext ..> I_CE : C12
INT_ext ..> I_ERP : C13
INT_amqp ..> I_DE : C14
INT_http ..> I_ER : C15

legend right
  O provided interface | dashed arrow = required, from user to provider
  small square = port, protocol in the stereotype
  «external» = outside the team's control | «queue» = queue drawn
  nested boxes = internal components (1 level)
  Critical events: Events Service writes directly to the DB
  Deferrable events: queue, worker, DB
endlegend
@enduml
```

### What each element of the drawing contributes

| # | What it shows | Why it matters |
|---|---|---|
| 1 | Gateway with the component symbol and `«gatekeeper»`; every component has its stereotype | "It cannot be a circle": symbol and stereotype are checked |
| 2 | Internal components one level deep (Token validator and Router inside the Gateway; Rule validator and Publisher inside Events Service) | The internal "double click" view, at least one level, is required |
| 3 | Provided (circle) and required (half-circle) interfaces with domain names: EventRegistration, LotQuery, DeferrableEvent, LotHistory | Interfaces named by domain data, not DTO; provided and required not confused |
| 4 | Ports with protocol stereotype: `«HTTPS»`, `«HTTP»`, `«AMQP»`, `«SQL»`; dashed arrow from user to provider | The port expresses the data passage, not port 8080 of the OS |
| 5 | Queue drawn inside the `«message broker»`, with the event queue and the problem queue | If an ADR says queue, the diagram draws it (coherence) |
| 6 | `«worker»` Event processor that consumes the queue and writes to the database | Closes the deferred path: producer, queue, worker, database |
| 7 | Three `«tailor»` adapters inside Integrations, one per `«external»` system | Shows the Tailor interface ADR and that external systems are drawn |
| 8 | `«database»` with two write paths: critical events directly from Events Service; deferred events through queue and worker; reports read through the same LotHistory interface | Shows the consistent-and-auditable versus delay-tolerant separation the requirements ask for |
| 9 | Legend of symbols and a note naming the view and stakeholders; what is not detailed is declared | 2-3 line legend and the view named with its audience |

Coherence check: everything named in the ADRs and tactics is drawn (adapters, queue with its dead-letter queue, workers, gateway, database, external systems).

## 7. Other examples to learn from

**Use when**: your design differs from Agrotrack and you need a model for another shape (load-balanced services, CQRS, pub/sub, pipes and filters), or you want to see what minimal diagrams lack.

### MediTurno (C&C proposal)

API Gateway (internal: Authenticator, Router) to Load balancer to Appointments and Schedule `x N`; Clinical Care; Payments; Administration; a broker with Notification and Report queues, each with its workers; an availability cache; a relational database with one schema per service; external systems (identity provider, payment gateway, clinical history, messaging providers). Every connector carries a domain interface and a protocol. The proposed deliverable is the drawing plus a connector table (C1 to C16) and a component table (component / internals / provided / required / ports). See skill-architecture-case-studies://references/mediturno.md.

### CQRS decision

C&C view: Command API and Query API, a broker with a queue, a write database and a read database (materialized view), ports `«HTTP»` and `«AMQP»`; stakeholders: development and operations.

### Payments and Notifications (C&C with broker)

`«controller»` Purchases calls (sync) `«service»` Sales, which uses `«RDBMS»` Data. Sales publishes to `«queue durable»` PaymentRequests inside `«broker»` Broker; `«worker»` PaymentChannels consumes and calls `«API externa»` PaymentsApi over REST; it publishes to `«topic»` PaymentResult, subscribed by `«subscriber»` MailDistribution, DepositNotifier, and DeliveryNotifier (each with its external API) and by Sales. Elements are colored by state (new, modified, external, unchanged). Good use of type stereotypes, queue, topic and external systems. Missing for a detailed view: provided/required interfaces with domain names, ports with protocol (AMQP, HTTP), internal components, and the interface legend.

### Pipes and Filters

Components stereotyped `«filter»` (`:XmlToObject`, `:ProcessPayment`, `:CalculateDirectDeposit`, `:FormatDirectDeposit`, `:FormatRejectedRecords`) with in/out ports, joined by `«pipe»` connectors; each pipe has a note (capacity, end of data, blocking/retry policy). It is the reference example of ports, stereotypes, and connectors with properties. In that example queues were not drawn; in your design, if an ADR introduced a queue, always draw it.

### Gap analysis: a flowchart-style "C&C"

Given "API Gateway / Load Balancer, two Core API instances, PostgreSQL, Redis, RabbitMQ, workers, SMS/email", what is missing for a detailed view:

1. View name and stakeholders.
2. Component symbol.
3. Provided and required interfaces with domain names (for example `Dispatch`, `ShipmentStatus`).
4. Ports with protocol stereotypes (`«HTTPS»`, `«AMQP»`, `«SQL»`).
5. Internal components one level deep (for example Dispatch and Rates modules inside the Core).
6. The queue as `«queue»` inside the broker.
7. Multiplicity `2..N` instead of two boxes.
8. External systems marked `«external»`.
9. Legend and one sentence per attribute.

### Minimal reference diagrams (notation reference, not a detail target)

Reference solutions to simpler documentation tasks are minimal and "orientative" ("they are not complete; you are expected to go deeper"). Use their notation, add the detail above.

| Diagram | What it shows | What it lacks for a detailed view |
|---|---|---|
| C&C with interfaces (`webapp` / `negocio`) | Two components with the component icon; `negocio` provides an interface (lollipop), `webapp` requires it (socket); dashed dependency from `webapp` to `negocio` | Interface name, ports, protocol, internal components, environment (database, queue) |
| C&C with services (APIImplement, Catalog, Sales, Customer) | `«service»` components with icon, dashed `«https»` connectors; stereotype used for both element type and protocol | Interfaces and ports |
| Module decomposition and uses | Packages with the nesting connector; dashed open-arrow use dependencies | (Module views; see [structures-and-views.md](structures-and-views.md)) |

### Not a component diagram: federated identity

A conceptual pattern diagram (identity provider / STS, Consumer, Service with numbered steps: 1 Service trusts IdP or STS; 2 Consumer authenticates and requests a token; 3 STS returns a token; 4 Consumer presents the token to the service) is useful to understand the trust relationship, but it is not a UML component diagram. Also avoid adding "federated authentication" to a design when it has no relation to the case; it weakens the design.

## 8. Explaining how the diagram satisfies the quality attributes

**Use when**: writing the text under the diagram.

Pattern: one sentence (two or three lines at most) per selected attribute, naming the element in the diagram, the tactic or ADR behind it, and its effect.

```text
<Attribute>: <diagram element(s)> <tactic / ADR> so that <effect on the attribute scenario>.
```

Model answer for Agrotrack:

- **Performance**: the event queue and the event processor absorb the harvest peaks (ADR-2); critical events take the direct, consistent path to the database; reports read without competing with the bulk writes.
- **Integrability (integrabilidad)**: the `«tailor»` adapters isolate third-party formats and failures; the internal model does not change when an external system changes (ADR-1).
- **Modifiability (if selected)**: each service exposes only its domain interface and is called through it (ADR-3); adding an integration or an event type affects one component.

Good explanation habits:

1. Tie each claim to the requirements: fact from the problem statement, theory, conclusion.
2. State assumptions (volume, SLA, team size).
3. Name the cost: each decision favors some attributes and complicates others (for example the gateway is a single point of failure and possible bottleneck, mitigated with copies of computation).

## 9. Checklists

**Use when**: reviewing the diagram before handing it over.

### Compact checklist (8 items)

```text
[ ] 1. View named + stakeholders + 1 line "why this view" (attribute -> view)
[ ] 2. Components with UML component symbol/icon and stereotype
       («service», «worker», «queue», «database», «external»)
[ ] 3. Internal components one level deep in the key components
[ ] 4. Provided (circle) / required (half-circle) interface with a DOMAIN name
       on every data passage
[ ] 5. Ports (small square) with protocol «HTTP» «AMQP» «SQL»; single-headed
       arrows, from user to provider
[ ] 6. Everything from ADRs and tactics drawn (queue, load balancer xN, cache,
       adapter), plus external systems and database
[ ] 7. 2-3 line legend; what is not detailed is marked ("only X is detailed")
[ ] 8. Below: one sentence per attribute, "how the diagram satisfies it"
```

### Long checklist (17 items)

1. Name the view and its stakeholders.
2. Components with the correct symbol, not a circle.
3. Every data passage between components has an interface: "if there is a special format, there is an interface".
4. Interfaces with domain names (`Pet`, `EventRegistration`), not "DTO".
5. Provided and required not confused: the required one is "the mouth".
6. Ports as a membrane with the protocol in the stereotype.
7. Do not confuse a UML port with an OS or Docker port (8080, 5672).
8. Internal components at least one level deep.
9. Coherent with the chosen style, the ADRs and the tactics.
10. Queue drawn if there is messaging.
11. Connectors with direction: delegation toward the internal component, dependency arrow in the correct direction.
12. It is not a class diagram or a sequence diagram.
13. Do not mix views; if you detail only a part, say so.
14. No programming language or paradigm.
15. (If layers are requested) `allowed to use` in a single direction, no bridging, responsibility of each layer stated.
16. (If deployment is requested) nodes with resources and artifacts with `deploy`.
17. Do not leave it for the end: reserve real time for the diagram.

## 10. Common notation errors

**Use when**: you suspect the diagram looks right but would fail review.

| Error | Correction |
|---|---|
| Implementation names in interfaces (`PetDTO`, `UserEntity`) | Domain names (`Pet`, `User`); reviewers check this |
| A port labelled "5672" | The UML port expresses the protocol of the data passage (`«AMQP»`), not the OS port number |
| Technologies as the only content (RabbitMQ, Redis) without the component type | In the view: type stereotype (`«queue»`, `«database»`, `«cache»`) and protocol. The technology belongs in the tactics-to-technology mapping (see skill-architecture-styles-patterns://references/technologies.md) |
| A component drawn as a circle ("a balloon") | Rectangle with the component icon and stereotype |
| Queue, adapter, or gateway from an ADR that is not drawn | Draw it; otherwise the design loses coherence |
| No interfaces, ports, or protocol (bare boxes and arrows) | Add interfaces on every data passage, ports with protocol stereotypes |
| No stakeholders / view not named | Always name both |
| Deployment as the main view without the case justifying it | Use C&C unless infrastructure is the point |
| Inconsistent stereotypes | Distinct symbols per element type, consistent use, notation key |
| `«interface»` boxes as separate elements, `«node»` in a C&C diagram | Interfaces as circle/half-circle on the component; nodes only in deployment |
| Sequence diagram as an element of the C&C view | "Sequence, no." If you have spare time, add detail to the component diagram instead of a new diagram |
| Double-headed arrows in call-return | Single-headed, from user to provider |
| Rushing the diagram at the end | Plan time for it; detail is what reviewers check |

Weaker variants to avoid: a flowchart with `«component»` boxes but no provided/required interfaces, ports, internal components, component symbol, or stakeholders is a floor, not the standard.

## 11. Practice drill

**Use when**: training yourself to produce the diagram quickly.

1. Read sections 3 to 6 once.
2. Cover the worked example and draw the full Agrotrack diagram by hand in 20 minutes without looking.
3. Uncover it and tick each item of the compact checklist (section 9) only if your own drawing meets it.
4. Repeat with MediTurno (section 7) or your own system.

## 12. Self-check

**Use when**: verifying that you can apply this material without notes.

1. **What does the view-documentation step require, and which UML elements are checked?**
   A view, a detailed UML diagram, and an explanation of how it satisfies the attributes. Every element is checked: component with symbol, interfaces, ports, protocols as stereotypes, internal components one level deep, and coherence with the rest of the design.

2. **A pet DTO travels between A and B. How do you draw it?**
   As a domain interface named `Pet`: provided on the component that exposes it, required on the one that consumes it. Not "DTO", which is an implementation object.

3. **What does the half-circle mean, and the circle?**
   Circle: provided interface (what the component exposes). Half-circle: required interface ("the mouth": accepts only a certain format).

4. **What is a port here? Is it port 8080?**
   No. It is a membrane between the inside and outside of the component, indicating the protocol of the data passage (HTTP, AMQP, TCP, SMTP) through a stereotype.

5. **An ADR introduced a queue with workers. What must the diagram show?**
   The queue drawn (`«queue»`, inside the broker), the producer with an `«AMQP»` port, the worker, the database, and the direction of each dependency. If it is missing, coherence is lost.

6. **Given a C&C sketch with a gateway/load balancer, two Core API instances, PostgreSQL, Redis, RabbitMQ, workers and SMS/email, what is missing?**
   View name and stakeholders; component symbol; domain-named provided/required interfaces; ports with protocol stereotypes; one level of internal components; the queue as `«queue»` in the broker; multiplicity `2..N` instead of two boxes; `«external»` systems; legend; one sentence per attribute.

7. **What does the reference `webapp` / `negocio` diagram teach about interface notation?**
   `webapp` requires (half-circle) the interface that `negocio` provides (circle), with a dashed dependency arrow from `webapp` to `negocio`.

8. **What is wrong with the Controllers / DomainEntities / DAL diagram where Controllers point straight to DAL?**
   Controllers use DAL directly, skipping the domain (layer bridging), which makes it less modular. The pattern is Layers; in principle it favors testability and modifiability (with dependency inversion well applied), but with bridging it may not, and the indirection may hurt performance.

9. **Which view for documenting a CQRS decision?**
   C&C: Command API and Query API, broker with queue, write and read databases (materialized view), ports `«HTTP»` and `«AMQP»`; stakeholders: development and operations.

10. **Can you use a sequence diagram as the view?**
    No. If time remains, add detail to the component diagram rather than a new diagram.

11. **Where does "RabbitMQ" go: in the diagram or elsewhere?**
    In the diagram the element is typed `«queue»` / `«message broker»` with `«AMQP»` ports; the product name belongs to the tactic-to-technology mapping.

12. **Why do critical events go directly to the database in Agrotrack while others go through the queue?**
    Critical events must be consistent and auditable, so they take the synchronous path; delay-tolerant events go through queue and worker to absorb harvest peaks (performance), accepting the consistency trade-off of ADR-2.
