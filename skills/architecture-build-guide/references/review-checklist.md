# Design Review Checklist

Run this before handing over an architecture. It follows the steps of the method. Review the diagram first: it carries the most weight and is the easiest place to lose coherence.

---

## Requirements and Assumptions

**Use when**: Checking the input of the design.

- [ ] Every important sentence of the requirements is classified as attribute, constraint, decision hint or tactic hint.
- [ ] Every open number (volume, SLA, team size) is an explicit, numbered [ASSUMPTION].
- [ ] Constraints are not presented as quality attributes ("migrate to the cloud" is a constraint).

---

## Quality Attributes

**Use when**: Checking Step 2.

- [ ] One or two dominant attributes, not a list of everything.
- [ ] Each attribute has a quote from the requirements, a theory link and a conclusion.
- [ ] Each attribute has a 6-part scenario (source, stimulus, artifact, environment, response, measure) whose measure has a range.
- [ ] Environment and measure are consistent: development-time measures in time or cost, runtime measures in latency or throughput.
- [ ] Only one of "performance" and "scalability" is named for concurrent peaks.
- [ ] Availability is justified by *our own* outages, not by third parties and not by planned deploy downtime.
- [ ] No scenario mixes attributes.

---

## Architectural Style

**Use when**: Checking Step 3.

- [ ] One style from the catalogue (monolith, modular monolith, SOA/ESB, microservices, service-based).
- [ ] Justified against the dominant attributes **and** the constraints.
- [ ] The cost of the chosen style is stated.
- [ ] Each discarded style has a one-line reason.
- [ ] Service-based with a shared database is not credited with fault isolation or independent deployment.

---

## ADRs

**Use when**: Checking Step 5.

- [ ] About three ADRs, each derived from the dominant attributes and the chosen style.
- [ ] Each one is an **architecture** decision (changes structures, components, relations), not a design or tool decision ("Node", "Strategy", "Rabbit").
- [ ] Each has status, context (quote), decision as attribute -> category -> tactic, purpose, a one-line alternatives considered, (+) and a real (-).
- [ ] No technology names inside the decision.
- [ ] No ADR is unrelated to the chosen attributes.

---

## Tactics and Technologies

**Use when**: Checking Steps 4 and 6.

- [ ] Every tactic comes from a book tree: attribute -> category (-> subcategory) -> tactic.
- [ ] No "tactic" is a technology (RabbitMQ, Bull, JWT, Redis, PM2) or a pattern (Pub/Sub, Gatekeeper, CQRS, Circuit Breaker, ESB, federated identity).
- [ ] The category is not confused with the tactic ("manage resources" is the category; "introduce concurrency" is the tactic).
- [ ] Each tactic says how it improves *this* system, with a fact from the requirements.
- [ ] The technology comes last, with its conditions (stateless for PM2 cluster, TTL and "what is cached" for Redis).
- [ ] Retry is classified as availability, not performance.

---

## View and UML Diagram

**Use when**: Checking Step 7.

- [ ] The view is named (for example component-and-connector) with its stakeholders.
- [ ] Correct component symbol and stereotype, not a plain circle.
- [ ] At least one level of internal components.
- [ ] Interfaces with domain names; provided (circle) and required (semicircle) used correctly. No "bare arrow" interfaces.
- [ ] Ports on the boundary with the protocol in a stereotype (HTTP, HTTPS, AMQP, SQL, TCP). UML ports are not OS ports.
- [ ] Database, queue (and dead letter queue), cache, balancer and external systems are drawn.
- [ ] **Coherence**: everything named in the style, the ADRs and the tactics appears in the diagram.
- [ ] One sentence per dominant attribute explains how the diagram satisfies it.
- [ ] No sequence or class diagram in place of the architectural view.

---

## Alternative Architecture

**Use when**: Checking Step 8.

- [ ] Different from the chosen style.
- [ ] Not one of the styles discarded in Step 3.
- [ ] Trade-offs stated per dominant attribute, compared with the chosen style.

---

## Form

**Use when**: Final pass.

- [ ] Brief, technical language, separate and numbered sections.
- [ ] Assumptions stated.
- [ ] Every decision shows what it costs.
