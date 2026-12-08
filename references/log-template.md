# Incident log template

Copy this skeleton into `incident.md` when the incident is declared. The checker matches sections by keyword in their headings, so keep the words Declaration, Roles, Timeline, Status updates, Mitigation, Root cause, Decision log and Close criteria in the headings. Each line format matters: the checker reads the times and the labels.

```
# Incident log: <service> <symptom>

## Declaration
- Severity: SEV<1-4>
- Start: HH:MM UTC
- Declared by: <role and rota>
- Impact: <number of users, error rate against baseline, region or share of traffic>
- Cadence: <30, 60, 240 or 1440> min
- Scope: <service, region, features affected, and what is not affected>

## Roles
- Commander: <role, rota>
- Ops lead: <role, rota>
- Comms lead: <role, rota>

## Timeline
- HH:MM UTC: <what happened, by whom>. Evidence: `<command>` shows <output>.

## Status updates
- HH:MM UTC: <impact now>; <action in progress>; next update HH:MM UTC.

## Mitigation
<the action that stopped or reduced impact, its time, and its output>

## Root cause
<Hypothesis or Confirmed, the test, and the output that settled it>

## Decision log
- D1 HH:MM UTC, <decider>: <choice>. Options: <a>, <b>. Reason: <why>.

## Close criteria
- [ ] <criterion with a number and a window>. Evidence: <link or output>.

## Handoff
<only past four hours: outgoing commander, incoming commander, state, open actions, next update>

Closed: HH:MM UTC

Status: DONE | DONE_WITH_CONCERNS | BLOCKED
```

## Worked entries

Timeline with evidence:
```
- 14:12 UTC: rolled back build 812 to build 811, by ops lead. Evidence: `kubectl rollout status deploy/checkout` prints "successfully rolled out"; 5xx rate 0.4% at 14:14 UTC.
```

Hypothesis and confirmation are two separate lines:
```
- 14:20 UTC: Hypothesis: the new tax call timeout is shorter than the call needs. Test: `curl` to the tax service with an EU cart of 12 lines.
- 14:25 UTC: Root cause confirmed: the same request took 812 ms against a 500 ms timeout. Evidence: output of the curl with `time_total 0.812`.
```

Decision entry:
```
- D2 14:22 UTC, commander: no hotfix in this incident. Options: hotfix in about 90 min, or follow-up after rollback. Reason: rollback has stopped impact; a hotfix needs review and would extend impact.
```

Status update:
```
- 15:30 UTC: impact unchanged at 0.4%; fix in review; next update 16:20 UTC.
```

Close criterion with a window:
```
- [x] 5xx rate under 0.5% for 30 min. Evidence: dashboard link in the ticket, 16:05 UTC.
```

## Writing rules for the log
- One event per timeline line. If two things happened, write two lines.
- Put the time first. The checker reads `HH:MM UTC:` at the start of each timeline and status line.
- Quote the output, not your reading of it. "The pod is healthy" becomes "`kubectl get pods` shows 4/4 Running".
- Keep the language flat. Write what was observed, what was done, and what is next.
- Do not edit past lines to hide a mistake. Add a correction line with its time.
