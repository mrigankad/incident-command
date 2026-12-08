---
name: incident-command
description: |
  Runs a live production incident the way an experienced incident commander does: declare with a severity, assign commander, ops and comms roles, keep a timestamped evidence timeline, mitigate before finding root cause, post status on a fixed cadence, log decisions, hand off cleanly and close only on criteria.
  Use it when impact is happening now and someone must coordinate the response, or when an incident log needs to be kept while the work is still open.
  Trigger phrases: "declare an incident", "incident command", "we are in an outage", "SEV1", "status update for the incident", "handoff the incident", "close the incident".
  Ships scripts/check_incident_log.py, which validates an incident log markdown for severity, roles, timeline order, evidence, cadence, decisions, close criteria, handoff and a final status line.
metadata:
  version: "1.0.0"
---

# Incident command

## Why it exists
During an outage the scarce resource is attention. Engineers who are fixing the system cannot also tell customers what is happening, and nobody can say what was tried five minutes ago. Incidents that run long usually do so for one of three reasons: nobody was clearly in charge, the team kept digging for the cause while the impact continued, or the record was reconstructed from memory afterwards. This skill sets up roles, a rhythm and a written record so the response stays calm and the log can be trusted later.

Three habits carry most of the value:
- **Stop the impact first.** A reversible action that ends the impact beats a correct diagnosis that arrives later.
- **Write while it happens.** Every state change goes in the timeline with a time and the evidence for it.
- **Speak on a clock.** Updates arrive at the stated cadence, whether or not anything changed.

## Working rules
- Declare first and refine later. A SEV2 that turns out to be a SEV3 is a good outcome; an undeclared outage is not.
- Every claim in the log has a command and its output, or a link to the saved output. "It looks better" is not evidence.
- Times are UTC, written HH:MM UTC. Use the same clock source for all entries.
- Commander decides, ops acts, comms speaks. One person may hold two roles only for a SEV4.
- Use plain words. No em or en dashes.

### Red flags in a live incident
Call them out in the bridge and fix them in the log:
- "should be fine", "probably", "seems better", "I think it is fixed"
- no update for longer than the cadence
- a root cause named before any mitigation was attempted
- a fix applied with no entry in the timeline
- a close announced with no metric window stated
- blame language about a person instead of a system

## How to work
1. **Scope gate.** Confirm impact is live: name the affected service, the user effect and the start time. If the request is a planned change or a review of an old incident, stop and say which skill fits.
2. **Declare.** Choose the severity from the table in the references, post the declaration with impact and cadence, and start the log.
3. **Assign roles.** Name a commander, an ops lead and a comms lead, each with the rota that backs them. Record the names in the log.
4. **Stabilise.** List the reversible actions that could end impact (rollback, flag off, failover, shed load). Pick the lowest-risk one, run it, and record the output.
5. **Diagnose in parallel.** Write each suspected cause as a hypothesis with a test. Mark it confirmed only after the test output is in the log.
6. **Run the cadence.** Post status at the declared interval, even when nothing changed.
7. **Log decisions.** Each choice that changes the system or the message gets a numbered entry with options and a reason.
8. **Close on criteria, then hand off if needed.** Check every close criterion with evidence. If the incident passes four hours or a shift change, write the handoff block.
9. **Check and fix.** Save the log as `incident.md` and run `python -I scripts/check_incident_log.py incident.md`. Fix every FAIL. Decide each WARN and say why it stays. Run again until there are no FAILs and the score is at least 90.

## Output spec
An incident log in markdown, with these sections in this order:
- Title (level 1 heading) with the service and the symptom
- `## Declaration`: Severity (SEV1 to SEV4), Start (HH:MM UTC), Declared by, Impact with a number, Cadence in minutes, Scope
- `## Roles`: Commander, Ops lead, Comms lead, each with a rota
- `## Timeline`: one line per event, `- HH:MM UTC: what happened, by whom. Evidence: command and output`
- `## Status updates`: one line per update, `- HH:MM UTC: impact, action, next update time`
- `## Mitigation`: the action that stopped or reduced impact, with its time and output
- `## Root cause`: hypothesis or confirmed, with the test that settled it
- `## Decision log`: numbered D1, D2 entries, each with time, decider, options and reason
- `## Close criteria`: checkboxes, each with its evidence once checked
- `## Handoff`: required when the incident runs past four hours
- `Closed: HH:MM UTC` once closed
- Last line: `Status: DONE`, `Status: DONE_WITH_CONCERNS` or `Status: BLOCKED`

## 1. Declare early with a number
Trigger: a user-facing symptom is confirmed and more than one person is looking at it.
Do: post the severity, the impact as a number, the start time and the cadence.
Good: "SEV2 at 14:05 UTC: checkout error rate 6% against a baseline of 0.3%, one region."
Bad: "Something is off with checkout, looking into it."

## 2. Choose the severity from impact, not fear
Trigger: the severity is being chosen.
Do: match the impact to the table in the references. Downgrade later with a logged reason.
Good: "SEV1: all card payments failing for 12 minutes, 100% of attempts."
Bad: "It feels big, so SEV1."

## 3. Assign the three roles before anyone debugs
Trigger: a declaration is posted.
Do: name the commander, the ops lead and the comms lead, and the rota each comes from.
Good: "Commander: checkout on-call lead. Ops: platform on-call. Comms: support lead."
Bad: everyone in the channel answering, with nobody deciding.

## 4. Keep the commander out of the keyboard
Trigger: the commander is also running queries or deploys.
Do: hand the hands-on work to the ops lead and keep the commander on decisions and updates.
Good: the commander asks "what is the rollback ETA and who confirms it?"
Bad: the commander runs the fix and forgets to post the status.

## 5. Write the timeline with evidence
Trigger: any state change, action or observation.
Do: one line with the UTC time, what changed, who did it, and the command and output that show it.
Good: "14:12 UTC: rolled back build 812. Evidence: `kubectl rollout status` shows 4/4 ready; 5xx rate 0.4%."
Bad: "Rolled back, seems better now."

## 6. Mitigate before root cause
Trigger: a known reversible action can reduce impact while the cause is unknown.
Do: take the action, record its output, and keep investigating the cause after impact stops.
Good: "14:10 UTC: flag `NEW_CART` set to off. Impact stops. Cause investigation continues."
Bad: "No action until we know why it fails."

## 7. Label hypotheses and test them
Trigger: someone names a cause.
Do: write it as a hypothesis with the test that would prove or break it. Confirm only with output.
Good: "Hypothesis: connection pool exhausted. Test: 498 of 500 connections in use. Confirmed."
Bad: "It is the database."

## 8. Post status on the cadence
Trigger: the incident is open.
Do: post at the declared interval, state the impact, the action, and the next update time.
Good: "14:30 UTC: impact unchanged, mitigation in progress, next update 15:00 UTC."
Bad: ninety minutes of silence while the team is busy.

## 9. Log every decision with its reason
Trigger: a choice changes the system, the scope of impact or the message to customers.
Do: add a numbered decision with the time, the decider, the options and the reason.
Good: "D3 14:22 UTC, commander: roll back, not hotfix. Hotfix needs 90 min build. Impact is 6%."
Bad: a decision made in a side message that nobody can find.

## 10. Use reversible actions first; approve the rest
Trigger: an action deletes data, drops a schema, sends a customer message or changes a secret.
Do: stop, state the action and its effect, and get the commander's approval as a logged decision.
Good: "D5 15:01 UTC: delete stuck queue items. Approved by commander. Backup taken first."
Bad: "Deleting the queue to clear it."

## 11. Speak to customers with facts and a time
Trigger: customers or leaders are affected and have not been told.
Do: the comms lead posts what is affected, since when, what is being done and when the next update comes.
Good: "Card payments are failing since 14:05 UTC. We are rolling back a change. Next update 14:45 UTC."
Bad: "We are sorry for any inconvenience."

## 12. Close only on criteria
Trigger: someone proposes closing the incident.
Do: check each criterion with evidence: the metric back to baseline for a stated window, alarms clear, follow-up tickets filed.
Good: "Closed 16:20 UTC: 5xx under 0.5% for 30 min (dashboard link). Alarm clear. 3 follow-ups filed."
Bad: "Looks fixed, closing."

## 13. Hand off in writing
Trigger: the incident passes four hours or a shift change.
Do: the outgoing commander writes the state, open risks, next actions and the incoming commander's name. Both confirm in the log.
Good: a handoff block with the open mitigation, the metric to watch and the next update time.
Bad: a verbal handoff with no written state.

## 14. Keep the record blameless and factual
Trigger: a person's action appears in the timeline.
Do: record what the person did and saw, and name the system condition that allowed the harm.
Good: "The deploy passed the checks that existed at 13:50 UTC; no check covered the cart total."
Bad: "Engineer X broke checkout."

## 15. End with a status that matches the criteria
Trigger: the log is being finished.
Do: write DONE only when every close criterion is checked. Use DONE_WITH_CONCERNS when follow-ups remain, and BLOCKED when the impact continues or a decision is pending.
Good: "Status: DONE_WITH_CONCERNS. Follow-ups FU-1 to FU-3 open; no impact."
Bad: "Status: DONE" with two unchecked criteria.

## When not to act
- Impact is not live. Write a postmortem instead, using the postmortem skill.
- The action you need is irreversible and no commander has approved it. Stop and ask.
- No one can say what system is affected. Get the service owner on the bridge before declaring anything more than SEV3.
- The request is a planned change window. Run the change through its own checklist.

## What to return
- The incident log path, with the checker score and each WARN kept, one sentence each.
- The current severity, the next update time, and the owner of each open action.
- The open decisions that block the next action, each with its number.
- The final status line, exactly as written in the log.

## References
- `references/log-template.md`: the full log layout with a worked example for each section.
- `references/severity-roles-cadence.md`: the severity table, role cards and the cadence for each severity.
- `references/close-and-handoff.md`: close criteria checklist, the handoff block and what goes to the postmortem.
- `scripts/check_incident_log.py`: validates an incident log markdown. Run with `python -I`.
