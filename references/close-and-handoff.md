# Close criteria, handoff and the postmortem

## Close criteria checklist
Copy these into the Close criteria section and check each with evidence. Remove a line only with a logged decision explaining why it does not apply.

- [ ] Impact metric back to baseline for a stated window (for example, error rate under 0.5% for 30 minutes). Evidence: dashboard link and time.
- [ ] Alarms that fired during the incident are clear. Evidence: alert history with the resolved time.
- [ ] No mitigation is still running in a degraded state (flags, scaled-down pools, bypassed checks). Evidence: each one listed with its reversal date.
- [ ] Customers have the final message. Evidence: status page entry ID and time.
- [ ] Internal stakeholders have the summary. Evidence: channel post link.
- [ ] Data affected by the incident is checked. Evidence: count or reconciliation output, or a ticket for the check if it runs later.
- [ ] Follow-up tickets filed with owners and dates. Evidence: ticket IDs.
- [ ] Postmortem owner named and the date it is due. Evidence: ticket ID.

Status rules:
- DONE: every checkbox is checked and the close time is logged.
- DONE_WITH_CONCERNS: impact is over and the criteria are met, but a follow-up or a risk is open. Name it.
- BLOCKED: impact continues, a decision is pending, or a required person cannot be reached. Name the blocker and the person who must unblock it.

## Handoff block
Use this when the incident passes four hours or a shift change. Both commanders confirm in the log.

```
## Handoff
- Time: HH:MM UTC
- Outgoing commander: <role and rota>
- Incoming commander: <role and rota>
- Current impact: <number and direction of change>
- Current mitigation: <what is running, its reversal action and who can run it>
- Open decisions: <D-numbers and what each waits for>
- Open actions: <action, owner, due time>
- Next update: HH:MM UTC by <role>
- Watch: <metric, dashboard link, threshold that calls the commander back>
- Confirmed by incoming commander: yes, HH:MM UTC
```

Handoff quality checks:
- The incoming commander can say the current impact and the next update time without reading the whole log.
- Every open action has an owner and a time.
- The reversal action for the current mitigation is named and tested to be available.

## What goes to the postmortem
The incident log is the input to the postmortem. Carry over, unchanged:
- The timeline lines with their evidence.
- The decision log, including the options that were rejected.
- The mitigation and the time it took effect.
- The root cause, labelled as hypothesis or confirmed, and the test that settled it.
- The follow-up tickets.

Do not carry over:
- Speculation that was not tested.
- Names used to assign blame. Use roles and system conditions.
- Customer personal data.

Measures worth recording in the postmortem, as numbers:
- Time to declare (from first impact to Start in the log).
- Time to mitigate (from Start to the first effective mitigation).
- Time to confirm the root cause.
- Duration of impact at the stated severity.
- Number of status updates and the largest gap between them.
