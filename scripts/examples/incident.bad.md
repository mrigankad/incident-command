# Checkout problems

## Declaration
Something is wrong with checkout. Looks bad.

## Roles
Commander: whoever is around.

## Timeline
- 15:10 UTC: rolled back the release.
- 14:50 UTC: alert fired.
- 15:20 UTC: root cause confirmed, the tax service was slow.
- 15:05 UTC: the database is probably the cause.
- 15:30 UTC: errors returned to normal, seems better now.

## Status updates
- 15:00 UTC: still looking.
- 16:45 UTC: still looking.

## Root cause
The tax service was slow. Dev X broke it with a careless change.

## Decision log
- D2 15:15 UTC, ops: changed the timeout.
- D1 15:12 UTC, unknown: rolled back.

## Close criteria
- [x] Errors are back to normal.
- [ ] Follow-up tickets filed.
- [ ] Dashboard checked for a window TBD.

Closed: 15:40 UTC

Status: DONE
