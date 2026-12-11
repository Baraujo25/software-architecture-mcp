# Argumentation Method

How to justify any architectural claim, whether it is a quality attribute, a style, an ADR or a tactic. An architecture has no single right answer ("there is no holy word"; "it is enough that you argue it"), so it stands or falls on how well each decision is argued from the requirements and from theory.

---

## Fact -> Theory -> Conclusion

**Use when**: Writing any justification.

"The fact, starting from the requirements; the antecedent, starting from what you know of theory; and then you can elaborate. It justifies itself."

| Step | What you write | Example (Agrotrack, performance) |
|---|---|---|
| **Fact** (from the requirements) | A short quote from the requirements | "hundreds of producers could upload information in short time windows ... reception plants could simultaneously query the state of multiple lots" |
| **Theory** (antecedent) | The architecture concept that connects the fact to a decision | Performance = the percentage of requests completed within X time; in the book's taxonomy, concurrent peaks are performance |
| **Conclusion** | The decision or attribute, tied to the case | Performance dominates: we must manage resources and introduce concurrency |

The same structure works for every step:

| Claim | Fact | Theory | Conclusion |
|---|---|---|---|
| Attribute | Quote of the pain | Attribute definition, scenario | "X dominates" plus a 6-part scenario |
| Style | Constraints (team, complexity) plus attributes | What the style favours and costs | Chosen style, cost accepted, others discarded |
| ADR | Context phrase | Attribute -> category -> tactic | Change in structure plus (+) and (-) |
| Tactic | Phrase of the case | Tactic tree | How it improves *this* system, then technology |

---

## Style Rules

**Use when**: Reviewing the wording of any architecture document.

1. **Brief and precise.** "If it is brief and good, it is twice as good."
2. **Present it, don't imagine it.** "No hay que imaginárselo, hay que presentarlo." If you claim a scenario, write it.
3. **Argue from theory** (the book, established tactics and patterns), not from authority. "Because someone senior said so" is not an argument.
4. **Every decision carries a trade-off.** It is "never just because".
5. **Tie everything to the case.** Never give a generic definition without connecting it to the requirements (load peaks, external providers, team size).
6. **State assumptions before you answer** whenever the requirements leave something open (volume, SLA, team size).
7. **Always name the cost.** Naming the cost or disadvantage is what earns credibility; trade-offs "are checked and pay well".
8. **Keep answers separate and numbered.** Use labelled diagrams that show the protocol (<<component>>, <<database>>, <<queue>>, REST/HTTPS, AMQP).
9. **Use technical language.** No language or class-level detail in an architecture argument.

---

## Minimum Scenario

**Use when**: Choosing a quality attribute.

When you choose an attribute you "should at least have one scenario", with a measure tied to who it affects and "some range", even when the requirements give no numbers. Mark the number as [ASSUMPTION].

```
Stimulus:    <the event>
Artifact:    <the part of the system affected>
Environment: <conditions: normal, peak, development, production>
Response:    <what the system does>
Measure:     <how the response is measured, with a range>
```

A model scenario: users / event queries / registrations module / 1,000 requests per second / returns the results / at most 500 ms at the 95th percentile (P95).

---

## Weak vs Strong Justification

**Use when**: Calibrating how much to write.

| Weak | Strong |
|---|---|
| "There are peaks, so performance." | Quotes the peak phrase, defines performance, concludes that concurrency must be managed, and adds a scenario with a range. |
| "Tactic: RabbitMQ." | Performance -> Manage resources -> Introduce concurrency (queue with workers); deferrable events leave the critical path at the peak; RabbitMQ or Bull. |
| "ADR: use a queue. (+) scales." | Context quote, attribute -> category -> tactic, alternatives in one line, (+) tied to the case, and (-) temporal consistency plus monitoring. |
| "Availability, because the ERP goes down." | Availability is justified only by *our own* outages; a third party going down points to integrability or a retry tactic, not to availability as a top attribute. |

---

## Assumptions

**Use when**: The requirements leave a gap you need to close.

- Write each assumption explicitly and number it, for example "operations team of 8 people", "10 times the usual traffic".
- Mark invented numbers as [ASSUMPTION].
- If an assumption changes a decision, say so: "if the missing page adds a constraint, the style choice must be reopened".
