# Severity, roles and cadence

## Severity table

| Severity | Criteria (any one is enough) | Example | Status update cadence | Who is paged |
|---|---|---|---|---|
| SEV1 | Core function unavailable to most users for more than 10 minutes; data loss or exposure; security breach in progress | All card payments failing for 12 minutes | 30 min | Commander, ops, comms, service owner, executive on-call |
| SEV2 | Core function degraded for a large group (over 5% of users, or a whole region); no data loss | Checkout errors at 6% in one region | 60 min | Commander, ops, comms, service owner |
| SEV3 | Minor function degraded or a small group affected; a workaround exists | Export slow for one tenant | 4 hours | Commander and ops, comms on request |
| SEV4 | Cosmetic issue or single-user report with no urgency | Wrong label on one page | Next business day | Service owner only; no incident needed |

Rules for choosing:
- Choose from impact that has a number. If there is no number yet, choose the higher severity and downgrade once measured.
- Raise the severity when impact grows. Write the time and the new number.
- Downgrade only with a logged decision and the number that justifies it.
- Security incidents follow the security team's own process in addition to this table.

## Role cards

### Commander
- Owns the decisions, the severity and the close.
- Keeps the timeline and the decision log, or checks that someone else keeps them.
- Asks for the next update time and holds the team to it.
- Does not run commands, deploys or queries while commanding. Hands those to the ops lead.
- Says when the incident is closed, and when it is handed off.

### Ops lead
- Makes and reverts system changes: rollbacks, flags, scaling, failovers.
- Posts the output of each action in the timeline with its command.
- Reports to the commander in one line: what was done, what it showed, what is next.
- Keeps a list of safe reversible actions ready so the commander can choose quickly.

### Comms lead
- Posts internal and external updates on the cadence, using the facts from the log.
- Writes what is affected, since when, what is being done, and when the next update is.
- Keeps the status page entry, support macros and leadership summary consistent with the log.
- Never states a cause that is not confirmed in the log.

### Scribe (optional for SEV1 and SEV2)
- Writes the timeline lines in real time from the bridge and chat.
- Checks each claim has its evidence before it goes in.

## Cadence in practice
- Post an update at the declared interval, even when the update is "no change, next update at HH:MM".
- Post an update when impact changes, when a decision is made, or when a new action starts.
- If the next update will be late, say so in the channel and give the new time.
- A gap longer than the cadence is a failure of process, not a sign that all is well.

## Bridge etiquette
- One conversation at a time on the bridge. Side work goes to a thread that is summarised in the log.
- The commander names who speaks next when the room gets crowded.
- Read each new fact aloud once, with the source, then write it down.
