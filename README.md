<p align="center"><img src="assets/logo.png" width="88" alt="incident-command logo"></p>
<h1 align="center">incident-command</h1>
<p align="center">Runs a live incident: severity, roles, a timestamped log, mitigation before root cause, updates on a fixed cadence.</p>
<p align="center"><a href="https://github.com/mrigankad/incident-command/releases"><img src="https://img.shields.io/github/v/release/mrigankad/incident-command?color=111111&label=release" alt="release"></a> <a href="LICENSE"><img src="https://img.shields.io/badge/license-MIT-111111" alt="MIT"></a> <img src="https://img.shields.io/badge/python-3.8%2B-111111?logo=python&logoColor=white" alt="python"> <img src="https://img.shields.io/badge/Claude%20Code-skill-111111?logo=anthropic&logoColor=white" alt="Claude Code skill"></p>
<p align="center"><img src="assets/hero.png" alt="incident-command"></p>
## What it does
Runs a live production incident the way an experienced incident commander does: declare with a severity, assign commander, ops and comms roles, keep a timestamped evidence timeline, mitigate before finding root cause, post status on a fixed cadence, log decisions, hand off cleanly and close only on criteria. Use it when impact is happening now and someone must coordinate the response, or when an incident log needs to be kept while the work is still open. Trigger phrases: "declare an incident", "incident command", "we are in an outage", "SEV1", "status update for the incident", "handoff the incident", "close the incident". Ships scripts/check_incident_log.py, which validates an incident log markdown for severity, roles, timeline order, evidence, cadence, decisions, close criteria, handoff and a final status line.

## How it works
1. **Scope gate.** Confirm impact is live: name the affected service, the user effect and the start time. If the request is a planned change or a review of an old incident, stop and say which skill fits.
2. **Declare.** Choose the severity from the table in the references, post the declaration with impact and cadence, and start the log.
3. **Assign roles.** Name a commander, an ops lead and a comms lead, each with the rota that backs them. Record the names in the log.
4. **Stabilise.** List the reversible actions that could end impact (rollback, flag off, failover, shed load). Pick the lowest-risk one, run it, and record the output.
5. **Diagnose in parallel.** Write each suspected cause as a hypothesis with a test. Mark it confirmed only after the test output is in the log.
6. **Run the cadence.** Post status at the declared interval, even when nothing changed.
7. **Log decisions.** Each choice that changes the system or the message gets a numbered entry with options and a reason.
8. **Close on criteria, then hand off if needed.** Check every close criterion with evidence. If the incident passes four hours or a shift change, write the handoff block.
9. **Check and fix.** Save the log as `incident.md` and run `python -I scripts/check_incident_log.py incident.md`. Fix every FAIL. Decide each WARN and say why it stays. Run again until there are no FAILs and the score is at least 90.

## Install
```sh
git clone https://github.com/mrigankad/incident-command ~/.claude/skills/incident-command
```
Restart Claude Code, then ask for it by name or run `/incident-command`.

## Check the output
Every run ends with a checker pass. You can also run it yourself, no dependencies:
```sh
python scripts/check_incident_log.py scripts/examples/incident.bad.md
```

## The rules (15)
| # | Rule |
|---|---|
| 1 | Declare early with a number |
| 2 | Choose the severity from impact, not fear |
| 3 | Assign the three roles before anyone debugs |
| 4 | Keep the commander out of the keyboard |
| 5 | Write the timeline with evidence |
| 6 | Mitigate before root cause |
| 7 | Label hypotheses and test them |
| 8 | Post status on the cadence |
| 9 | Log every decision with its reason |
| 10 | Use reversible actions first; approve the rest |
| 11 | Speak to customers with facts and a time |
| 12 | Close only on criteria |
| 13 | Hand off in writing |
| 14 | Keep the record blameless and factual |
| 15 | End with a status that matches the criteria |

Full rules with examples are in [SKILL.md](SKILL.md).

## Repo layout
| Path | What |
|---|---|
| `SKILL.md` | the skill Claude loads |
| `references/close-and-handoff.md` | close and handoff |
| `references/log-template.md` | log template |
| `references/severity-roles-cadence.md` | severity roles cadence |
| `scripts/check_incident_log.py` | output checker |

## Part of a set
One of a family of Claude Code skills that ship with a checker and a designed README. See also [humanize](https://github.com/mrigankad/humanize).

## Contributing
See [CONTRIBUTING.md](CONTRIBUTING.md).

## License
[MIT](LICENSE)
