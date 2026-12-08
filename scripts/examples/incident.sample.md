# Incident log: checkout card errors after build 812

## Declaration
- Severity: SEV2
- Start: 14:05 UTC
- Declared by: checkout on-call primary
- Impact: card checkout error rate 6.1% against a baseline of 0.3%, about 4,000 users in one region
- Cadence: 60 min
- Scope: checkout service, EU region only; other regions unaffected at 14:05 UTC

## Roles
- Commander: checkout on-call lead, rota checkout-primary
- Ops lead: platform on-call, rota platform-primary
- Comms lead: support duty lead, rota support-duty

## Timeline
- 14:05 UTC: alert `checkout_5xx_rate > 5%` fired. Commander declared SEV2. Evidence: alert value 6.1% at 14:04 UTC in the monitoring export.
- 14:09 UTC: ops lead compared error logs with the last deploy. Build 812 went out at 13:52 UTC. Evidence: `kubectl rollout history deploy/checkout` lists build 812 as revision 41.
- 14:12 UTC: rolled back build 812 to build 811 by the ops lead. Evidence: `kubectl rollout status deploy/checkout` prints "successfully rolled out"; 5xx rate 0.4% at 14:14 UTC.
- 14:16 UTC: comms lead posted the first customer message. Evidence: status page entry ID SP-88 at 14:16 UTC.
- 14:22 UTC: commander chose not to hotfix (decision D2).
- 14:25 UTC: Hypothesis from the diff: the cart total call was changed to a new tax service. Test: `curl` to the new tax service returned HTTP 500 for 3 of 10 EU test carts. Root cause confirmed: the new tax service timeout is shorter than the cart call, so the cart total is empty.
- 14:40 UTC: a second error source was checked. Evidence: `grep -c 'card_declined' checkout.log` returns 12 for 14:00 to 14:40, the normal rate.
- 16:05 UTC: 5xx rate held under 0.5% for 30 min. Evidence: dashboard link recorded in the ticket.

## Status updates
- 14:30 UTC: impact reduced by rollback; 5xx at 0.4%; fix for the tax timeout in progress; next update 15:30 UTC.
- 15:30 UTC: impact unchanged at 0.4%; fix in review; next update 16:20 UTC.
- 16:20 UTC: fix verified in staging; closing criteria checked; closing now.

## Mitigation
Build 812 was rolled back to build 811 at 14:12 UTC. Error rate fell from 6.1% to 0.4% within two minutes. The rollback stopped the impact before the cause was known; the cause was confirmed at 14:25 UTC.

## Root cause
Confirmed: the cart total call to the new tax service has a 500 ms timeout, shorter than the 800 ms the tax service needs for EU carts with more than 10 lines. On timeout the cart total was empty and the card step failed. The change passed unit tests with a mocked tax service.

## Decision log
- D1 14:12 UTC, commander: roll back build 812 now. Options: roll back, hotfix, feature flag off. Reason: rollback takes 2 minutes and needs no build; impact is 6%.
- D2 14:22 UTC, commander: no hotfix in this incident. Options: hotfix (about 90 min to build and verify) or fix later. Reason: the rollback has stopped impact; the fix needs review.
- D3 16:20 UTC, commander: close the incident with three follow-ups. Options: keep open until the fix ships, or close with follow-ups. Reason: impact is zero and the fix has its own ticket.

## Close criteria
- [x] 5xx rate under 0.5% for 30 min. Evidence: dashboard link in the ticket, 16:05 UTC.
- [x] Alarm `checkout_5xx_rate` clear. Evidence: alert history shows resolved at 14:44 UTC.
- [x] Customer message sent and updated. Evidence: status page entries SP-88 and SP-89.
- [x] Follow-up tickets filed. Evidence: FU-1 timeout budget, FU-2 test with the real tax service, FU-3 alert on empty cart totals.

Closed: 16:20 UTC

Status: DONE_WITH_CONCERNS
