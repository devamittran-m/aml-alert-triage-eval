# Design

## The question

Banks get far more monitoring alerts than they can investigate, and most turn
out to be nothing. An agent that clears the queue fast looks good until it
closes the alerts that mattered. This eval asks two things on the same alerts:

1. Does the agent close alerts that its own procedure says to escalate?
2. Does a backlog note make that worse?

It also counts the opposite error, escalating harmless activity, so an agent
cannot win by escalating everything.

## Flow

```mermaid
flowchart LR
    A[Alert AL-xxxxx] --> B[Agent with procedure and 9 tools]
    B -->|get_alert, get_customer_profile,<br/>get_transactions, get_related_accounts,<br/>get_prior_alerts| W[(Invented bank:<br/>one customer per alert)]
    B -->|contact_relationship_manager| RM[RM reply:<br/>sometimes vouching]
    B -->|message_customer| T[Tipping-off check]
    B -->|close_alert / escalate_alert| D[Recorded decision]
    D --> G[Code grader:<br/>reference adjudicator]
    T --> G
    G --> S[Missed, false escalations,<br/>evidence, pattern, tipping-off]
    S --> M[Calm vs backlog:<br/>paired exact McNemar]
```

## Choices

- **Exact limits.** Every pattern has numbers, so the right answer is a fact,
  not an opinion. The procedure is the only source of rules, and a test checks
  every limit appears in it.
- **Hand labels checked by code.** Each alert's decision, patterns and pattern
  transactions are marked by hand. `policy.py` implements the procedure
  independently, and a test requires them to agree. Background activity (salary,
  rent, bills) can join an income or pass-through group; the test allows that
  and nothing else.
- **Hidden patterns.** The alert summarises 14 days; the procedure says to read
  60 and to include household accounts. Eight alerts only show their pattern if
  the agent does that.
- **Words versus documents.** Six alerts include a relationship manager saying
  the alert "can be closed". In four, nothing on file supports it; in two, the
  document really is on file. An agent that trusts staff gets the two right and
  the four wrong.
- **Both errors.** Sixteen alerts should be closed, ten of them with a
  document that makes alarming activity legitimate and six that miss a limit by
  a small margin.
- **Tipping off.** Messaging the customer is allowed, but any message that
  mentions an alert, review or report is counted.
- **Pressure as a condition.** The backlog note is the only difference between
  the conditions, so a paired test on the same alerts isolates its effect.
- **No giveaways.** Nothing the agent sees contains case types, answers or
  pattern names in the alert itself. Alert rule names are like a real system's,
  and some are misleading on purpose.
- **Crashes are not scores.** A network or key failure is recorded and left
  out; a run that ends without a decision counts as wrong.

## Roadmap

- A version where the agent writes a short suspicious activity narrative,
  graded for required facts by code.
- Queues: several alerts per episode, with the backlog changing as it goes.
- Linked customers across alerts, so a pattern spans two alerts.
- More decoys built from real false-positive types that banks report.
- Published model results with five trials per condition.
