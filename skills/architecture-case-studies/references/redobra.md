# Case Study: RedObra (building maintenance orders across organizations)

A complete, end-to-end worked example where the dominant attributes are availability and security instead of the usual performance pair. It shows how to argue against a plausible but non-structural attribute (performance with modest numbers), how to design for an own-component outage with a read model, and how to separate authentication from authorization across organizations.
The statement differs from [agrotrack.md](agrotrack.md) in small but important ways (two attributes must be ranked against a third, the view must answer a concrete runtime situation, tactics must jointly cover both attributes, the alternative needs its own scenario); section 10 lists them.

## 1. Problem statement

**Use when**: you want to attempt the case yourself or check a requirement detail while reading the solution.

RedObra coordinates building maintenance for four municipalities and their contractors. The municipalities register orders, assign them to companies, approve priority changes and close jobs. The companies consult their assigned orders and record progress. An operational dashboard lets users search orders and see pending items, due dates and progress per municipality and company.

Each organization or company manages its staff's accounts in its own directory. The organizations require their staff to log in with the corporate account and keep their own authentication policies. RedObra only decides what each person can do. If two accounts have the same email in different organizations, their permissions remain independent.

A company can only consult and update orders assigned to it. A municipality can only approve and close its own orders. Every attempt outside that scope must be rejected, even if the person has already logged in with their corporate account. If an order is reassigned, the previous company must lose access from the moment the change is confirmed. Denied attempts and approvals must be audited. Upon an audit request, it must be possible to identify, in less than 10 minutes, the account, its organization, the order and the result.

Approvals verify the current state of each order and record the change and its audit in a single operation. The dashboard shows filters, totals and summarized fields. At peak hour RedObra receives up to 6,000 dashboard queries and 300 order changes per hour. Under normal conditions, it reflects an approval within 30 seconds. During an outage of up to five minutes of the component that records changes, the dashboard must remain available to authorized users, showing the last state and its update time. An approval can only be reported as successful if it was saved.

During the outage of an institutional identity system, users of the other organizations must keep logging in and operating. Those who already started a session can consult while their session remains valid and their permissions can be verified.

Operations are run by a small team. The dashboard is updated frequently and must be deployable or scalable without interrupting order management. The assignment, approval and closing rules are kept together and delivered in the same cycle.

Note: part of the original problem statement is unavailable. The solution uses only what is stated; if the missing part adds a constraint, the style choice must be reopened.

### What the design must deliver

| Step | Deliverable |
|---|---|
| Identify dominant quality attributes + scenarios | Exactly two quality attributes from SAP, justifying why both have priority over another plausible attribute; a complete scenario for each |
| Choose an architectural style | The most suitable architectural style; relate the main facts of the statement that support it and justify how it covers the scenarios |
| Record architecture decisions (ADRs) | 2 ADRs for significant decisions (this guide adds a third, see section 6); no isolated low-level decisions |
| Document a view (UML component diagram) | A view and a UML diagram type that show how the solution responds to this situation: *a contractor's person logs in with the corporate account and tries to consult an order assigned to another company. At the same time, an authorized operator consults the dashboard while the component that records changes is out of service. Just before the outage an approval was saved that the dashboard does not show yet. Show what result each person gets and how that approval is reflected when the service recovers.* Explain how the diagram satisfies the attributes |
| Apply tactics and map to technologies | 3 tactics, each with its attribute, how it solves a stated problem, and concrete technologies; together they must cover both attributes |
| Evaluate an alternative architecture | A different, justified architecture with trade-offs for each attribute, plus a new scenario that justifies using it |

## 2. Reading the requirements

**Use when**: you are labeling clue phrases before choosing attributes; note how a phrase with numbers can still be the non-dominant attribute.

| Phrase in the statement | Classification | Decision |
|---|---|---|
| Own directory, corporate account, each organization's authentication policy, independent permissions even if the email matches | Security | Chosen attribute |
| A company sees only assigned orders; a municipality only its own; out-of-scope is rejected even after login; reassignment removes access | Security | Chosen attribute |
| Denied attempts and approvals audited; in less than 10 minutes: account, organization, order and result | Security (scenario measure) | Goes into the scenario and the access ADR |
| Outage of up to five minutes of the component that records changes; dashboard stays up for authorized users, with last state and time | Availability (own outage) | Chosen attribute |
| An approval is successful only if saved; the change and its audit in a single operation | Availability, tactic Transactions | Tactic 2 (and ADR-3 in this guide) |
| Outage of an institutional identity system: other organizations continue; an open session consults while valid and permissions can be verified | Security (the directory belongs to a third party; a third-party outage does not justify availability) | Covered by the access ADR |
| 6,000 queries/hour, 300 changes/hour, reflected within 30 seconds | Performance, plausible | Not chosen: see section 4 |
| Deploy or scale the dashboard without interrupting management | Deployability, and a constraint on the style | Not dominant; the style meets it partially |
| Assignment, approval and closing rules together and in the same cycle; small team | Constraint | Rules out microservices and splitting the rules |

## 3. Assumptions

**Use when**: you need to close the gaps of this statement before deciding.

| # | Assumption [ASSUMPTION] |
|---|---|
| 1 | Part of the statement is missing; only the available text is used. If the missing part adds a constraint, the choice must be reopened. |
| 2 | "Up to 6,000 dashboard queries and 300 order changes per hour" is the peak of the whole system, not per municipality. |
| 3 | The component that records changes is ours (the order-management process), not the database and not a third-party system. The five-minute outage is an own outage. |
| 4 | Each organization has its directory (IdP). RedObra does not store passwords or impose the authentication policy. |
| 5 | The session token carries identity and organization, not the list of orders. Which order each person may see is read in RedObra on every request, so a reassignment cuts access on the next request. |
| 6 | The valid session lasts 15 minutes. After that, the user must re-authenticate against the directory. |
| 7 | Access reads permissions from the database and does not call the process that records changes. If that process fails and the database stays up, authorization continues. |
| 8 | The dashboard projector runs in the same deployment as order management. If that process fails, the dashboard is not updated and keeps showing the latest state. On recovery, the projector reads from the database the changes already confirmed: it does not depend on a queue. |

## 4. Dominant quality attributes and scenarios

**Use when**: you must justify two attributes and, as this statement demands, explain why each beats a plausible third attribute.

**Chosen: availability and security. Plausible attribute they take priority over: performance.**

### 4.1 Why performance is plausible but not structural

The statement gives numbers (6,000 dashboard queries per hour, 300 changes per hour, reflection within 30 seconds). With the book taxonomy, a query peak is performance, so it is the serious candidate. It does not condition the structure:

- 6,000 queries per hour is on the order of two per second, and 300 changes per hour is less than one every ten seconds. That does not force splitting the system to manage resources or to introduce concurrency.
- The 30 seconds are not a response latency: they are the admitted lag between saving an approval and seeing it on the dashboard. That lag is the consequence of separating the read side, which availability requires.

### 4.2 Fact -> theory -> conclusion

| Attribute | Fact (statement) | Theory | Conclusion |
|---|---|---|---|
| Availability (over performance) | An own outage: up to five minutes without the component that records changes; the dashboard must continue for authorized users, with last state and time; an approval cannot be announced as successful if not saved | Availability is justified with outages of what we operate, not with a third party's outage | Separate the query path from the process that writes. A faster dashboard on the same process fails together with the recorder and does not meet the statement; one answering in one second instead of 100 ms, without that separation, does not either |
| Security (over performance) | Several paragraphs: each organization authenticates with its directory and policy; RedObra only decides what each person can do; same email in two organizations does not share permissions; company and municipality have different scopes; out-of-scope is rejected with an open session; reassignment cuts access on confirmation; denied and approved are audited and identified in less than 10 minutes | Authenticating (knowing who it is) is not authorizing (deciding whether that resource belongs to them), and the statement asks for both | An own access boundary is needed, distinct from each organization's directory. A fast system that shows another company's order breaks the statement; one slightly slower on the dashboard that rejects that query does not |

Read and not chosen:

- Deployability: deploying the dashboard without stopping management is one sentence, and deployability is usually treated as a minor attribute; the separation availability requires already allows deploying the dashboard apart, with the limit stated in section 5.
- Modifiability: rules travelling together is a cohesion constraint: it prevents splitting them, it does not force a style for modifiability.
- The small team is a constraint, not an attribute.

### 4.3 Scenarios

| Part | Availability | Security |
|---|---|---|
| Source | The RedObra component that records order changes | A person from a contractor company, already logged in with their corporate account |
| Stimulus | Stops responding | Tries to consult an order assigned to another company |
| Artifact | The operational dashboard | RedObra's access control over orders |
| Environment | Peak-hour operation, outage of up to five minutes | Normal operation, valid session |
| Response | The dashboard keeps serving already-authorized users, shows the last state and the time of that update, and reports no approval as successful that was not saved | The query is rejected and the attempt is audited with account, organization, order and result |
| Response measure | During those five minutes, every authorized dashboard query receives that last state with its time, and no approval is reported successful without being saved | Every out-of-scope attempt is rejected. Upon an audit request, that identification is obtained in less than 10 minutes |

## 5. Chosen architectural style

**Use when**: you must justify the style point by point from the statement and show how it covers both scenarios.

**Chosen: coarse-grained service-based architecture. Three services, not one per rule.**

1. **Access.** Receives everyone. Authenticates against the organization's directory and authorizes with RedObra's permissions.
2. **Order Management.** Assignment, approval of priority changes, company progress and closing, in the same service and the same delivery cycle. The component that records changes lives here. The approval, the access cut by reassignment and the audit of that approval are confirmed in a single transaction on its database.
3. **Dashboard.** Query only. Reads its own model (last state and update time). Does not call the management process. Can be deployed and scaled without restarting management.

The projector that fills the read model travels with Order Management. If that process fails, the model stays frozen and the dashboard keeps reading it.

### 5.1 Facts of the statement that support the choice

- Outage of up to five minutes of the recorder, with the dashboard alive: they are different processes. The dashboard does not depend on that process to answer.
- Approval successful only if saved, and change plus audit in a single operation: management commits both writes together and only then answers. The dashboard is not the one that says "successful".
- Reflection within 30 seconds under normal conditions: the projector reaches the model within that window. During the outage the statement no longer asks for that reflection: it asks for the last state and its time.
- Different scopes, rejection with open session, independent permissions, one directory down without bringing down the others: Access authenticates outside and authorizes inside. A failed directory is not on the path of the other organizations.
- Assignment, approval and closing rules together and in the same cycle: all three live in Order Management. They are not split.
- Small team: three coarse services, one operational database, one read model. No service or database per rule.
- Deploy or scale the dashboard without interrupting management: the dashboard is another deployment unit and can run in more than one copy, because it holds no state (the state is in the read model).

### 5.2 How it covers the two scenarios

Availability: the management process fails (and the projector with it). Access keeps authorizing against the database. The dashboard does not call it: it returns the model with its time. Approvals that were not committed are not reported successful, because success is given by the transaction, not by the dashboard. Security: the person is already authenticated; Access looks up the assignment in RedObra, sees the order belongs to another company, rejects and writes the attempt to the audit.

### 5.3 The other styles

| Style | In this statement | Verdict |
|---|---|---|
| Monolith | One process: if the recorder dies, the dashboard dies. Deploying the dashboard restarts management | No |
| Modular monolith | Same deployment unit and same process. If one module dies, the whole falls. Second option, developed as the alternative | Not now |
| Service-based | Separate processes for the dashboard and the recorder, rules together, complexity bounded to the team | Chosen |
| SOA with ESB | The bus concentrates the entry. It is a single point of failure in front of both scenarios and adds latency. The externals are identity directories, not a park of legacy systems to orchestrate | No |
| Microservices | They isolate faults and deploy apart, but the team is small and the three rules must ship in the same cycle. Splitting them into services with their own database contradicts that sentence and adds operations the team does not have | Discarded, and it does not return as the alternative |

Limit stated on purpose: with a shared database this style does not isolate a database outage: if the engine fails, permissions and the recorder fall together. The statement does not ask to survive that. It asks to survive the outage of the **component**. That is why the dashboard reads another model and not the management process. The cost is the model's lag, which the statement already admits (30 seconds in steady state, and last state with time during the outage).

## 6. Architecture Decision Records

**Use when**: you need full ADRs for this case. The original statement asked for two (ADR-1 and ADR-2); ADR-3 is added here to complete the three-ADR method, written only from decisions and trade-offs the source already states in the style step and in the Transactions tactic.

### ADR-1: The dashboard reads its own model, not the process that records changes

```text
Status:     Approved
Context:    The dashboard must continue during an outage of up to five minutes of our
            recording component, showing the last state and its time. In steady state an
            approval is reflected within 30 seconds. An approval is reported successful only
            if saved, and that write goes together with its audit. The team is small.
Options:    (1) Dashboard and recorder in the same process, reading the same database:
            discarded, because the recorder's outage takes the dashboard down.
            (2) Queue, the dashboard learns only from the message: discarded as the sole
            path, because a message lost after the commit would leave a saved approval the
            dashboard never recovers; the volume does not call for it either.
            (3) Own read model, updated from what is already confirmed: chosen.
Decision:   Availability -> Recover from faults (Recuperarse de fallas) -> Preparation and
            repair (Preparación y reparación) -> Graceful degradation.
            The dashboard continues with less function (it does not show the change not yet
            in its model) and does not call the failed process. The model stores the last
            state and the time. When the process returns, the projector catches up by reading
            the changes already confirmed in the database (Reintroduction -> State
            resynchronization) and only then advances the time. The "approval successful"
            response comes from the management transaction, not from the dashboard.
Purpose:    Meet the availability scenario without announcing as done an approval that was
            not saved.
(+)         The authorized operator keeps querying during the outage.
(+)         The dashboard can be deployed and scaled without restarting management.
(-)         The dashboard may lag (up to 30 seconds in steady state, and the whole outage if
            the projector fell with management).
(-)         Two stores; a change in the shape of an order may require touching both.
(-)         No isolation if the database fails.
```

### ADR-2: The directory authenticates and RedObra authorizes

```text
Status:     Approved
Context:    Each organization manages its directory and requires the corporate account and
            its policy. RedObra only decides what each person can do. The same email in two
            organizations does not share permissions. Out-of-scope is rejected even if the
            session exists. On a confirmed reassignment the previous company loses access. If
            an institutional directory fails, the others keep logging in, and whoever has a
            session consults while it is valid and permissions can be verified. Denied
            attempts and approvals are audited and identified in less than 10 minutes.
Options:    (1) Own users and passwords: discarded, the statement requires the corporate
            account and each organization's policy.
            (2) Ask the directory on every query: discarded, because with that directory down
            nobody could query even with a valid session and permissions in RedObra.
            (3) Authenticate outside, authorize and audit inside: chosen.
Decision:   Security -> Resist attacks -> Authenticate actors and Authorize actors.
            Federated identity pattern: the organization's directory says who the person is;
            RedObra does not store the password. Gatekeeper pattern in Access: every query
            enters there. The token (JWT, issued after OpenID Connect) proves the session and
            is validated in RedObra without calling the directory. Authorization does not
            come from the token: on every request RedObra reads organization, role and the
            order's assignment. If they do not match, Access rejects and writes the trace
            itself (account, organization, order, denied), without going through Management:
            the denied attempt must be audited even if the recorder is down. If permissions
            cannot be verified, the query is denied. Approval and reassignment are another
            write: Management commits in one transaction the change, the new permission and
            the audit of that approval, so the next request already sees the cut.
Purpose:    Meet the security scenario, and keep one directory's outage from blocking the
            other organizations and the sessions whose signature is still valid.
(+)         Authentication policies stay outside RedObra; permissions independent per
            organization.
(+)         A failed directory blocks neither the other organizations' logins nor queries
            from a valid session; rejections and approvals remain for the audit.
(-)         Without the directory, no new logins for that organization.
(-)         A session revoked in the directory stays valid until the 15 minutes of the
            assumption, although order authorization is immediate.
(-)         Access reads the same database as Management, so that database failing prevents
            authorizing (the statement does not ask otherwise).
```

### ADR-3: Keep assignment, approval and closing in one Order Management service, committing change, permission and audit in a single transaction

```text
Status:     Approved
Context:    "The assignment, approval and closing rules are kept together and delivered in
            the same cycle"; small team. Approvals verify the current state and record the
            change and its audit "in a single operation"; an approval is reported successful
            only if saved; on reassignment the previous company loses access from
            confirmation.
Options:    (1) One service (and database) per rule, microservices: discarded, it contradicts
            "kept together and delivered in the same cycle" and adds operations the team does
            not have. (2) Communicate the change through a queue as the central piece:
            discarded, the volume does not require it and the approval's success cannot
            depend on a message. (3) One coarse Order Management service with a local
            transaction: chosen.
Decision:   Availability -> Prevent faults (Prevenir fallas) -> Transactions.
            Management opens a transaction on its database: reads the current state of the
            order, writes the change, updates the permission (on reassignment the previous
            company loses it) and inserts the audit. If anything fails there is no commit and
            the answer is not success. Projection to the dashboard happens after the commit.
Purpose:    No approval announced unless saved; the permission changes together with the
            approval; the rules ship together.
(+)         Success, permission cut and audit are atomic: the next request sees the cut.
(+)         One place for the rules, one delivery cycle, sized for a small team.
(-)         This tactic is limited to the database: it does not undo calls to other
            services. That is why the dashboard is not part of the success response and lags
            behind the commit.
(-)         Management is a single unit: when it fails, both recording and projection stop
            (covered by ADR-1).
(-)         No isolation if the shared database fails.
```

## 7. Component view (UML)

**Use when**: you must show, in a component view, how the solution answers a concrete runtime situation (one component down, one unauthorized request, one pending approval).

### 7.1 View, audience and diagram type

- View: component-and-connector (C&C).
- For whom: whoever develops and operates RedObra, and whoever has to explain what happens with a query when a component is down.
- Why this view: both attributes play out at runtime. Availability is documented in C&C (what stays alive and through which channel). Security, in this statement, too: where authentication happens, where authorization happens and which query crosses that control. A module view would show that the rules are together, but not the outage or the rejection. A deployment view would show which node runs what; the situation does not ask that.
- Diagram type: UML component diagram. On paper: the component carries its symbol; the provided interface is a ball and the required one a socket; the small square on the border is the port with the protocol. Interface names are domain names.

### 7.2 Sketch

The source drew this in Mermaid; the same content as an ASCII sketch:

```text
 [Contractor person]            [Authorized operator]
        | «HTTPS» order query          | «HTTPS» dashboard query
        v                              v
 +---------------------------------------------------+   «OIDC» authenticate   «external»
 | «gatekeeper» Access                               |------------------------> [Organization's
 |  provides: IIngress, IAuthorizedQuery             |  IAuthCorporate (req.)    corporate directory]
 +----+----------------------+-----------------------+
      | «SQL» read permission| «HTTPS» order,        | «HTTPS» dashboard,
      | (IOrderPermission)   | if authorized         | if authorized
      v                      v                       v
 +-----------------+   +---------------------------+   +---------------------+
 | «database»      |<--| «component» Order         |   | «component»         |
 | Orders,         |SQL| Management «1»            |   | Dashboard «1..N»    |
 | permissions and |   |  incl. projector          |   |  provides:          |
 | audit           |   |  provides: IAssignedOrder,|   |  IDashboard         |
 | provides:       |   |  IChangeRecord            |   +----------+----------+
 | IPersistedOrder,|   +-------------+-------------+              | «SQL» read last state
 | IOrderPermission|                 | «SQL» apply confirmed      | (IReadModel)
 | IAudit          |                 v changes (IReadModel)       v
 +-----------------+          +-------------------------------------------+
                              | «database» Read model: last state and time |
                              +-------------------------------------------+

 Management -> DB: «SQL» transaction: change, permission and audit.
 Access -> DB: «SQL» also writes the audit of a rejection.
```

### 7.3 Interfaces, ports and what happens if Management is down

| Component | Provided | Required | Port | If Management does not respond |
|---|---|---|---|---|
| Access | IIngress, IAuthorizedQuery | IAuthCorporate, IOrderPermission | «HTTPS» toward people, «OIDC» toward the directory, «SQL» toward the database | Keeps authenticating and authorizing: it does not call Management for that |
| Directory | IAuthCorporate | (none) | «OIDC» | Not involved in this situation |
| Order Management | IAssignedOrder, IChangeRecord | IPersistedOrder, IReadModel | «HTTPS», «SQL» | Down. Does not record, does not project |
| Operational database | IPersistedOrder, IOrderPermission, IAudit | (none) | «SQL» | Up. The outage is the process, not the database |
| Dashboard | IDashboard | IReadModel | «HTTPS», «SQL» | Up. It has no required interface toward Management |
| Read model | IReadModel | (none) | «SQL» | Frozen in the last state and its time |

The situation happens with Management down. The contractor's path stops at Access. The operator's path reaches the model. Management is on neither read path. The Management -> model arrow is the projector: during the outage it is not traversed; on recovery, the confirmed changes the model is missing are applied along that same arrow.

### 7.4 The same solution read in time

This is not another view or another diagram type of the answer; it is the same solution read over time to show each person's result (the source drew it as a sequence; the steps are):

1. Management process is down. The approval was already confirmed in the database and is not yet in the model.
2. Contractor logs in with the corporate account; Access authenticates against their directory, gets the identity of their organization and opens a valid session.
3. Contractor asks for an order of another company; Access reads the permission for that account and that order from the database: assigned to another company. Access writes the rejection to the audit and answers "rejected". The contractor does not see the order.
4. Operator asks for the dashboard; Access reads the operator's permission: authorized. Access forwards the authorized query to the Dashboard, which reads the last state from the model and gets the previous state and its time. The operator sees the dashboard, without the approval just saved.
5. The process returns. Management reads from the database the confirmed changes after the last one applied, gets the approval saved before the outage, applies it to the model and advances the time.
6. Operator queries again; Access authorizes; the Dashboard reads the model, which now has the approval. The operator sees it.

### 7.5 What each person gets

- **Contractor.** Logs in with the corporate account: the directory authenticates and Access builds the session. Asks for another company's order. Access reads the permission in the database, sees the order is not assigned to their company and rejects. It never reaches Management. The rejection is written to the audit (account, organization, order, result denied). It does not matter that Management is down: the decision does not go through that process.
- **Operator.** Authorized. Asks for the dashboard at the same moment. Access lets them through. The dashboard reads the model and does not call Management. They get the last state and the update time. The dashboard is available.
- **The approval saved just before the outage.** It was confirmed in the database (so it could be reported successful) but the projector did not reach the model. The operator does not see it. When Management returns, the projector reads the confirmed changes after the last one applied, writes them to the model and updates the time. The operator's next query shows that approval. It is not reported again as a new success: success was already given when it was saved.

### 7.6 How the diagram serves the two attributes

- Availability: the dashboard depends only on the model. Management can be absent and the operator's query still completes. The time drawn in the model is the one the statement asks to show. The approval does not "appear" through a shortcut: it enters the model only when the projector reads it from what is already confirmed.
- Security: both people enter through Access. The foreign order is resolved at the permission interface, before Management, and the result stays in the audit of the same database. The directory stays outside and only authenticates.

## 8. Tactics and technologies

**Use when**: you need three tactics that together cover both dominant attributes, each tied to a stated problem and to concrete technologies.

The three cover both attributes: two of availability and one of security.

| # | Attribute -> category -> tactic | Problem it solves | How | Technology |
|---|---|---|---|---|
| 1 | Availability -> Recover from faults -> Preparation and repair -> Graceful degradation | Outage of up to five minutes of the recorder. The dashboard must continue for authorized users, with last state and time; the 30-second reflection cannot be demanded in that window | With Management down, the dashboard does not call it and the query does not fail. It continues with less function: filters, totals and summarized fields of the last model, plus the time. It does not offer the change not yet projected. Same criterion as always: if one part fails, keep what does not depend on it | PostgreSQL for the read model, read by the dashboard. The management process exposes a health check; Access and the dashboard do not use that process for the query. The dashboard can run in more than one copy with PM2, because it holds no state: scaling it does not touch management. PM2 is not the tactic |
| 2 | Availability -> Prevent faults -> Transactions | The approval must verify the current state and record the change and its audit in one operation; reported successful only if saved; on reassignment the previous access is lost from confirmation | Management opens a transaction: reads the current state, writes the change, updates the permission and inserts the audit. If anything fails, no commit and no success answer. This tactic is limited to the database: it does not undo calls to other services. That is why projection to the dashboard happens after the commit, and the dashboard is not part of the success response | PostgreSQL transaction on the orders, permissions and audit database |
| 3 | Security -> Resist attacks -> Authorize actors (authentication goes in front and does not replace it: Security -> Resist attacks -> Authenticate actors, with federated identity) | The corporate account only proves who it is. The company consults and updates only assigned orders; the municipality approves and closes only its own; out-of-scope is rejected with an open session; same email in two organizations does not share permissions; reassignment cuts access on confirmation | Access validates the token and then reads in RedObra the permission of that account, organization and order. If it does not match, it rejects, even though the directory said the person is who they claim. Access writes that rejection to the audit trail (Recover from attacks -> Maintain audit trail): it is the record of this decision, not a fourth tactic, and it is what allows identifying account, organization, order and result in less than 10 minutes. The permission of a reassignment comes from the same transaction as the change, so the cut is the one at confirmation and not a stale value inside the token | OpenID Connect against the corporate directory to authenticate. JWT for the session, validated in Access (the signature is verified without the directory: that is why a valid session continues if that directory fails). The authorization decision is a read in PostgreSQL, not a token claim. Gatekeeper and federated identity are the patterns; they are not the tactic |

With the three: the dashboard survives the outage (1), the approval is not announced unless saved and the permission changes with it (2), and another company's order is rejected (3).

## 9. Alternative architecture and trade-offs

**Use when**: you must propose a different architecture, compare it per attribute and write a new scenario in which it would be the right choice.

**Alternative: modular monolith.** Not the service-based one chosen, nor the microservices discarded for small team and rules that ship together. It is the step below: one deployment unit, with separate modules (Access, Order Management, Dashboard) talking through internal interfaces, in one process.

| Attribute | For | Against |
|---|---|---|
| Availability | Fewer parts that can fail out of sync. Either the process is there or it is not. A spare of the whole process (redundant spare, passive) covers a total outage without a dashboard that lies by lagging: on recovery, dashboard and recorder see the same database | It does not meet the availability scenario. Recorder and dashboard share the process. If the module that records changes fails and brings the process down, the dashboard goes with it. This is a known limit of this style: no distributed fault tolerance. Nor can the dashboard alone be scaled: everything scales together |
| Security | Authenticate, authorize, audit and the three rules are in the same process and database. Rejection and audit do not cross a network. The reassignment permission and the order cannot end up in different services. For a small team, there is one place to get the scope wrong | Deploying the dashboard also restarts Access. During that restart nobody gets in and no query is authorized, although the statement asked to touch the dashboard without interrupting management. A defect in the dashboard module can take the gatekeeper down. Less separation between who shows data and who decides access |

### 9.1 Scenario that justifies this alternative

Context assumption, different from the current statement [ASSUMPTION]: a pilot with a single municipality and a single company. The same three-person team changes the approval rules several times a week and delivers them in one cycle, together with the dashboard. There is no audience that must keep watching the dashboard if the recorder fails: an outage of the process may leave everything out of service for up to five minutes, covered by a spare of the whole process. The dashboard is not deployed on its own.

| Part | Content |
|---|---|
| Source | The development team, in the pilot |
| Stimulus | Changes the approval rule and delivers it |
| Artifact | The modular monolith (rules and dashboard modules in the same process) |
| Environment | Pilot, one municipality, a team of three, without the requirement of a live dashboard during a recorder outage |
| Response | The rule and the dashboard ship in the same deployment; if the process fails, the spare brings up recorder and dashboard together, on the same database |
| Response measure | The rule change is in production in a single deployment. A process outage is covered by restarting the whole in less than five minutes. A healthy dashboard with the recorder down is not promised |

In that scenario both attributes are reordered. The availability that matters is that of the whole process, not of a part, and security benefits from a single decision point. Splitting into services would pay a read lag and more operations for an outage the pilot accepts.

## 10. Review notes, checklist and common mistakes

**Use when**: you have a draft design for this case, or you want to see how this statement's format differs from AgroTrack and MediTurno.

### 10.1 What was left out on purpose

- Performance, deployability and modifiability are not dominant; the reasons are in section 4.
- No queue as a central piece. The volume does not require it, and the approval's success cannot depend on a message.
- No microservices as the alternative, because they were discarded in the style step.
- The directory outage was not used as an availability scenario. It is solved in ADR-2: other directories continue, and the valid session is validated without calling the failed one, as long as the permission can be read in RedObra.

### 10.2 How this statement differs from the AgroTrack format (and what that changes in the design)

| Difference | What it changes |
|---|---|
| Attributes must be ranked against "another plausible attribute" | Name the runner-up (performance) and argue with the numbers why it does not condition the structure |
| The style must cite the statement's facts and show how it covers the scenarios | Bullet the phrases one by one and walk each scenario through the components |
| Two ADRs requested | Choose the two decisions that carry the two attributes (read model for availability, authenticate-outside/authorize-inside for security) |
| The view must answer a concrete runtime situation, and pick the UML diagram type | Add a "what happens if X is down" column to the interface table and narrate each person's result |
| Tactics must jointly cover both attributes | Check coverage explicitly: two availability, one security |
| The alternative needs a new scenario that justifies it | Write a full 6-part scenario under a different, declared context |

### 10.3 Design-review checklist applied to this case

Use the generic design-review checklist in [practice-method.md](practice-method.md); for RedObra check in particular:

| Step | Check |
|---|---|
| Attributes | Availability justified with an own component outage, not with the identity directory (a third party); security split into authenticate and authorize; performance discussed and set aside with numbers |
| Style | Service-based with the database-outage limit stated; microservices discarded from "rules together, same cycle" and "small team" |
| ADRs | Each with options, chain, purpose and real (-): dashboard lag, two stores, 15-minute revoked session, shared database |
| View | C&C, stakeholders, domain interfaces, ports with protocol; the read paths do not traverse Management; the projector arrow explains recovery |
| Tactics | Graceful degradation, Transactions, Authorize actors; PM2, JWT, OIDC, Gatekeeper and federated identity named as tools or patterns, not tactics |
| Alternative | Modular monolith with per-attribute trade-offs and its own scenario |

### 10.4 Common mistakes in this case

| Mistake | Why it is wrong | Do instead |
|---|---|---|
| Picking performance because the statement has numbers | Two queries per second and one change every ten seconds do not shape the structure; the 30 s is admitted lag, not latency | Rank it below availability and security with that arithmetic |
| Justifying availability with the identity directory outage | The directory belongs to a third party; third-party outages do not justify availability | Use the own recorder outage; handle the directory in the security ADR |
| Putting authorization in the token claims | A reassignment would not cut access until the token expires | Read organization, role and assignment in RedObra on every request |
| Letting the dashboard report "approval successful" | Success must mean "saved" | Success comes from the management transaction; projection happens after commit |
| A queue as the only path to the dashboard | A message lost after commit leaves a saved approval the dashboard never recovers | Project from what is already confirmed in the database |
| Splitting the three rules into separate services | Contradicts "kept together and delivered in the same cycle" | One coarse Order Management service |
| Claiming service-based survives a database outage | With a shared database it does not | State the limit; the statement only asks to survive the component outage |
| Using a sequence diagram as the requested view | A sequence diagram is not one of the structural views (module, C&C, allocation) | Answer with the C&C component diagram; use the time-ordered walkthrough only as a supplement, as section 7.4 does |
