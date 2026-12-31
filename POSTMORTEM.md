# Postmortem: video generation outage (fictional incident)

Blameless review. The aim is to fix the system, not to fault a person.

## Summary
A manually deployed frontend called `http://localhost:8000/api`. Every Generate Video click failed from 10:20 until the old version was restored at 14:10.

## Impact
- 312 failed generations; credits deducted and not yet refunded.
- About 3 h 50 min of failure after the first recorded symptom (broken possibly since 10:05).
- Sign-ups continued, so new users met a broken product.

## Timeline (IST)
| Time | Event |
|---|---|
| 10:05 | New frontend deployed manually on a Friday morning |
| 10:20 | Every generate click fails; credits still deducted |
| 12:40 | First customer complaint, by WhatsApp |
| 13:30 | Developer finds the `localhost` API address |
| 14:10 | Old version restored manually |

## Root cause
A development API address reached the production build.

**Assumption:** a request to `localhost` never reaches the production API, so credits must have been deducted through a separate path that still worked. That path needs to be confirmed. Deducting credits apart from job creation is itself a design fault.

## Contributing factors
- Manual deployment with no configuration check.
- No smoke test after deployment.
- No tested rollback.
- Credit deduction not tied to a successful job.

## Detection gap
Nothing tested the user journey from outside. Server error rates stay normal when requests never arrive. Detection took over two hours and depended on a customer.

## Recovery and credit reconciliation
1. Freeze further deductions on the faulty path.
2. From credit records, list every deduction between 10:05 and 14:10.
3. Match each against a successful job. Unmatched deductions are affected.
4. Back up the tables, then refund in one transaction, recording each refund with a unique reference so it cannot be applied twice.
5. Check that the total matches the 312 failed generations; investigate any difference.
6. Tell affected users what happened and what was refunded.

## Corrective actions
| # | Action | Owner | Priority | Status |
|---|---|---|---|---|
| 1 | Refund affected users as above | Backend and Support | P0 | Proposed |
| 2 | Reserve credits with job creation, capture only on success | Backend | P0 | Done in demo |
| 3 | External probe of the frontend's API address, with alert | DevOps | P0 | Done in demo |
| 4 | CI check that fails a build containing `localhost` in production config | DevOps | P1 | Proposed |
| 5 | Automated deployment with a post-deploy smoke test | DevOps | P1 | Proposed |
| 6 | Versioned releases with a tested one-step rollback | DevOps | P1 | Proposed |
| 7 | Alert when active users create no jobs | Backend | P2 | Proposed |

## What would have prevented or shortened it
The CI check (4) or smoke test (5) would have stopped the release. The probe (3) is designed to alert within about 2 minutes. Rollback (6) would have shortened recovery.