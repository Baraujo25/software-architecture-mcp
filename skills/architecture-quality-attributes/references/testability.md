# Testability

This reference covers testability, which this guide weights "very little" and does not develop in depth. Only one tactic branch is well established here: control and observe system state through sandboxing (virtualizing resources with stubs, mocks and dependency injection). Everything else from the book tree is marked [BEYOND THIS GUIDE] so you can recognise it without presenting it as core material.

Use it when requirements talk about simulating external systems, mocks or isolated test environments. See [tactics-overview.md](tactics-overview.md) for the attribute -> category -> tactic -> technology chain.

## 1. Definition and how it is measured

**Use when**: you need to frame a testing concern as a quality attribute or check how much this guide covers it.

**Weight.** "Testability very little"; "deployability a little, testability very little". It appears in the book list: performance, scalability, modifiability, deployability, testability, integrability, security, availability. It is usually seen only briefly ("at the end, see a little of testability").

**Definition.** This guide does not fix one for this attribute. General book definition: the ease with which software can be tested to reveal its faults [BEYOND THIS GUIDE]. The general statement is that a quality attribute is "a measurable or testable property" of a system, which is not specific to testability.

**What is covered about testing (inside deployability).**

- "The architecture decision affects deployability and the automated testing infrastructure."
- Unit tests run, for example, in GitHub Actions; integration tests need a database, "usually in memory, to be able to reset those conditions" and make the test repeatable; the source code is the same and only configuration changes.
- Unit test = test one component at a time, at layer level; integration test = more transversal, may use the database.
- Pipeline quality: cycle time, traceability, ability to recover artefacts after failures, repeatability.

**How it is measured.** No standard metric is given. In the worked scenario below the measure is execution time per test case and repeatability [ASSUMPTION].

## 2. Scenario template and worked scenario

**Use when**: you need a testability scenario.

```
Stimulus:    <wants to test behaviour X that depends on an external or hard-to-control resource>
Artifact:    <module that depends on that resource>
Environment: <test environment similar to production>
Response:    <the environment lets the resource be simulated/controlled>
Measure:     <time per test case, repeatability>
```

Scenario built on the well-established case of the environment that manipulates the clock (values [ASSUMPTION]):

| Part | Value |
|---|---|
| Source | QA team |
| Stimulus | Wants to test the daytime and night-time behaviour of a process |
| Artifact | Module that depends on the server clock |
| Environment | Test environment similar to production |
| Response | The environment allows simulating times and time zones without waiting |
| Measure | Each time case runs in under 1 minute and is repeatable [ASSUMPTION] |

## 3. The complete tactic tree

**Use when**: choosing a testability tactic.

**Well established (one branch only).**

```
TESTABILITY
└─ Control and observe system state (Controlar y observar el estado del sistema)
    └─ Sandboxing / virtualize resources (stubs, mocks, dependency injection)
```

The category and the sandbox tactic come from the book: "'Sandboxing' refers to isolating an instance of the system from the real world to enable experimentation ... A common form of sandboxing is to virtualize resources. Stubs, mocks, and dependency injection are simple but effective forms of virtualization." Common names in practice: "Testability - sandboxing", "Testability - playground / virtualization", "Testability - mocking library".

| Tactic | What it does | Example in a system | Technology | Trade-off |
|---|---|---|---|---|
| Sandboxing / virtualize resources (Control and observe system state) | Isolates an instance of the system from the real world to enable experimentation; replaces real resources by virtual ones so the module under test is isolated and its inputs controlled | Services that simulate external APIs; an environment that manipulates the server clock; mocks of the data-access layer so two teams can test without each other's code; mandatory mocks in development | Mocking library, dependency injection, test environment simulating conditions, in-memory database for integration tests | The mock may diverge from the real resource [ASSUMPTION] |

**Book tree beyond this guide** (recognise it only) [BEYOND THIS GUIDE]:

```
TESTABILITY (SAP book)
├─ Control and observe system state
│   ├─ Specialized interfaces
│   ├─ Record/playback
│   ├─ Localize state storage
│   ├─ Abstract data sources
│   ├─ Sandbox
│   └─ Executable assertions
└─ Limit complexity
    ├─ Limit structural complexity
    └─ Limit nondeterminism
```

"Limit complexity" and the other leaves are book only (SAP). Offering them without support is a risk; if you name them, do so after the established branch and mark them.

Chain to write: Testability -> Control and observe system state -> Sandboxing (virtualize resources), and only then the tool: a mocking library, dependency injection, a test environment that simulates conditions.

## 4. Requirement phrases that signal this attribute

**Use when**: deciding whether a requirement points at testability.

| Phrase | Reading |
|---|---|
| "Incorporated an execution environment similar to production that allows tests simulating different conditions, e.g. manipulating the server clock to simulate times and time zones" | Testability - playground / virtualization (established) |
| "For a system interacting with several external APIs, services that simulate the APIs were implemented; they allow testing the system" | Testability - sandboxing (established) |
| "Developers must use mocks during development of the modules" | Testability - sandboxing (established) |
| Two teams work at the same time and need to test their code without the other's code | Sandbox -> virtualize resources: stubs and mocks (established) |
| Stubs, mocks or non-real objects to speed up tests | Testability, sandboxing or virtualization |
| The QA team "has no elements to confirm" defects in a component | Testability (established) |
| "Be able to test in production comparing implementations of the same functionality" | Read as deployability (feature flags / A-B testing); testability only as an unsupported second reading [ASSUMPTION] |

Choose testability as a dominant attribute only if the requirements ask for it explicitly; in typical design exercises it rarely appears as a dominant attribute.

## 5. Patterns and technologies that realise these tactics

**Use when**: relating patterns or tools to testability.

| Pattern / tool | Effect on testability |
|---|---|
| Mocking library, stubs, dependency injection | Realise sandboxing / virtualize resources |
| In-memory database for integration tests | Repeatable tests by resetting conditions; same code, different configuration |
| Repository swappable by configuration (API test with in-memory repo selected by `config/test.json`) | Reference for "repo swappable by configuration to test" [BEYOND THIS GUIDE] |
| Intermediaries and interfaces | True/false reading: they favour testability significantly (they allow replacing parts with stubs and mocks); the point is to discuss the concept |
| Encapsulation | True/false reading: it can hurt testability (limits observing and controlling internal state); "could be seen as FALSE" if you think black-box |
| Layers | "In principle favours testability and modifiability, but may not ... may hurt performance because of indirection" |
| Publish/Subscribe | Does not benefit testability (common reading, together with performance); maintainability does benefit |
| Pipes and Filters | Tasks as independent units can be tested independently (established) |
| MVC | M-V-C strongly decoupled facilitates testing (established) |
| Monolith vs microservices | Monolith favours integrated tests; microservices require observability and add "distributed testing" as a cost |
| K6 | Load testing tool; measures performance (P95, virtual users); it is not a testability tactic |

## 6. Worked examples

**Use when**: you want a concrete example of testability reasoning.

1. **Testing infrastructure and architecture.** Unit tests in GitHub Actions and integration tests with an in-memory database, changing only configuration. This is the clearest link between architecture and testing in this guide (it sits inside deployability).
2. **Registration pipeline (Pipes and Filters): error test cases.** Test with at least 10 inputs and one input per error case: 400 from the endpoint, invalid ID number, non-existent region, photo that does not match, and invalid LLM response. Ship it runnable: run instructions, `.env.example`, `npm install` and `npm start` working, and documented design decisions. Failure behaviour those cases exercise: if a filter discards, the data does not advance, the error event is printed with the reason and the pipeline continues with the next request; weather API down (filter 5): covered track and continue; invalid LLM response (filter 6): one retry then discard. Classifying this as testability is [ASSUMPTION].
3. **K6 and load tests.** K6 is a load-testing tool: thresholds (P95), scenarios with virtual users, reports. It ties to performance: measure whether the metric is met and decide how many instances. "Load tests (P95, VUs), not a tactic." If asked for a testability tactic, K6 is not the answer.
4. **Mechanisms and their chain.**

   ```
   Services simulating external APIs          -> Testability -> Control and observe state -> Sandboxing
   Environment that manipulates server clock   -> Testability -> Control and observe state -> Sandboxing (playground / virtualization)
   Mandatory mocks in unit and integration     -> Testability -> Control and observe state -> Sandboxing (mocks, DI)
   Two teams testing without each other's code -> Testability -> Sandbox -> virtualize resources (stubs, mocks)
   ```
5. **Pub/Sub and testability.** Asked which attribute does not benefit from Publish/Subscribe, the common answer is "testability, performance". For testability [ASSUMPTION]: the flow is asynchronous and indirect through the broker, so reproducing and observing a message's path is hard. For performance (well established): the broker adds latency and latency cannot be guaranteed (delivery can). To be safe, choose performance and justify with latency.

## 7. Pitfalls

**Use when**: reviewing a testability answer or design note.

- Spending much effort here: it weighs "very little".
- Answering only the tool ("Mockito", "a mocking library"): the chain needs attribute, category and tactic.
- Offering book tactics not covered (record/playback, limit complexity) as if they were core material: mark them [BEYOND THIS GUIDE] or do not use them.
- Calling K6 a testability tactic: it verifies performance.
- Confusing observing state with observability. Observability (logs, metrics, dashboards with Elasticsearch and Kibana) is a separate attribute in the long list. "Examples of testability or observability" are sometimes listed together when all of them are really observability [ASSUMPTION: a slip].
- Claiming without nuance that encapsulation or intermediaries always help or always hurt: the common reading marks both "TRUE" but admits the opposite reading; the aim is to discuss the concepts.
- Forgetting that Pub/Sub does not favour testability, and that Layers favours it "in principle" at a performance cost.
- Explain well: say what is replaced (the database, the external API), why (isolate the module and control its inputs) and the cost (the mock may diverge from the real resource [ASSUMPTION]).
- The "eliminate external nondeterminism" argument is book only (SAP) [BEYOND THIS GUIDE].

## 8. Self-check

**Use when**: verifying your testability reasoning.

1. **What does this guide say about the testability tree?** Almost nothing: weighted "very little" and not developed. Established: Control and observe state -> Sandboxing / virtualize resources (stubs, mocks, dependency injection). The rest of the book tree is [BEYOND THIS GUIDE].
2. **A production-like environment lets you manipulate the server clock to simulate times. Attribute and tactic?** Testability -> Control and observe state -> Sandboxing (virtualization); common wording "playground / virtualization".
3. **Services simulate the external APIs so the system can be tested. Attribute and tactic?** Testability, sandboxing.
4. **Two teams need to test their code without the other's. Which tactic?** Sandbox -> virtualize resources: stubs and mocks, for example mocks of the data-access layer and of the business logic depending on the team.
5. **True or false: "Using intermediaries and interfaces significantly favours testability".** True: the intermediary removes direct dependencies and makes it easy to replace a part with a stub or mock that controls and observes data; the point is to discuss the concept.
6. **Name an attribute that does not benefit from Publish/Subscribe.** Common answer: testability and performance; maintainability does benefit. Safest justification: performance, because the broker adds latency.
7. **Is K6 a testability tactic?** No. It is a load-testing tool and measures performance.
8. **What is the link between architecture and testing?** Architecture decisions affect the automated testing infrastructure: unit tests in a pipeline, integration tests with a resettable in-memory database for repeatability, same code and only configuration changes.
9. **Developers must use mocks in unit and integration tests. Attribute, tactic and why?** Testability -> Control and observe state -> Sandboxing (virtualize resources with stubs, mocks and dependency injection). Replacing the database or external API with a mock isolates the module and controls its inputs.

## 9. Summary in 10 lines

**Use when**: you need a final reminder of testability.

1. Testability weighs "very little" and is not developed in depth here.
2. Only established branch: Testability -> Control and observe system state -> Sandboxing / virtualize resources.
3. Ways to virtualize per the book: stubs, mocks and dependency injection.
4. Common names in practice: "sandboxing", "playground / virtualization", "mocking library".
5. The full book tree (specialized interfaces, record/playback, executable assertions, limit complexity) is [BEYOND THIS GUIDE].
6. Pub/Sub does not favour testability; Layers favours it "in principle" at a performance cost from indirection.
7. Intermediaries and interfaces help replace parts with mocks; encapsulation can hurt observing state; discuss the concept.
8. K6 and load tests verify performance, not testability.
9. Architecture shapes the testing infrastructure: unit tests in the pipeline, repeatable integration tests with an in-memory database, same code with different configuration.
10. A pipeline is exercised with at least 10 test inputs and one per error case (400, ID, region, photo, invalid LLM), plus run instructions and an `.env.example`.
