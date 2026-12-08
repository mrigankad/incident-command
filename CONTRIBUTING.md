# Contributing

## Changing a check
1. Edit the check in `scripts/check_incident_log.py`. Each check gives one status per item: OK, WARN or FAIL.
2. Update the matching rule in `SKILL.md` and the layout in `references/log-template.md`.
3. If you change the cadence or severity table, update `CADENCE` in the checker and the table in `references/severity-roles-cadence.md` together.
4. Run the checker on both samples. The good sample must still score 90 or more and the bad sample must still show FAIL lines.

## Adding a vague or blame phrase
Phrases are in the `VAGUE` list and the `BLAME_RE` pattern at the top of the checker. Keep them lower case where the list is lower case.

## Testing
```sh
python -I scripts/check_incident_log.py scripts/examples/incident.sample.md
python -I scripts/check_incident_log.py scripts/examples/incident.bad.md
```

## Style
Plain words. No em or en dashes in skill text, examples or checker messages. Examples are invented and name no company, person or real system.
