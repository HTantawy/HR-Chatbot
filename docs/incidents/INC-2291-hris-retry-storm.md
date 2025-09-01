# INC-2291: Contractors told "the HR system is down" (post-incident review)

- **Date:** 2025-07-08, 11:40 to 15:10 (3 h 30 min)
- **Severity:** SEV-3 (wrong answer for one employee group, no data exposed)
- **Owning team:** HR Systems
- **Status:** Closed. Fixed in `fix(hris): fail fast on 4xx instead of retrying`.

## Summary
The day after leave balances went live, every contractor who asked "how many days do I have
left?" was told that the HR system was unavailable. 46 HR tickets were raised before the cause
was found.

## What happened
- Contractors have no leave record, so the HR system answers `404 Not Found` for them.
- The first version of `hris_client.py` treated **every** failure the same way: it retried up to
  3 attempts with backoff and then raised `HRISUnavailable`.
- PeopleBot therefore replied "the HR system is unavailable, try the HR portal" to contractors.
  The HR portal shows nothing for contractors either, so they raised tickets.
- Each contractor question cost 3 calls to the HR system instead of 1.

## Root cause
The client did not distinguish "the HR system is broken" (timeouts, 5xx) from "the HR system
answered, and the answer is no" (4xx). A 404 for a contractor is a correct answer, not an outage.

## Why we do not retry 4xx errors
- A 4xx is the HR system's final answer: retrying returns the same answer and adds load.
- A `404` means "no leave record" and gets its own reply ("leave balances are only available for
  permanent employees; contractors should ask their agency").
- A `401`/`403` means our service token is wrong or expired. Retrying hides the problem; failing
  fast makes the error visible in the logs within seconds.
- Only timeouts and `5xx` are retried (3 attempts, waits of 0.5 s and 1.0 s).

## Action items
| Item | Status |
| --- | --- |
| Fail fast on 4xx; specific reply for 404 | Done (HR Systems) |
| Alert when the HR client logs more than 20 `401` responses in 5 minutes (expired token) | Done (Platform) |
| Cache balances to stay under the HR system's 100 requests/min limit at peak | Done: 15-minute cache, see `perf(hris)` commit |
| Add contractor test users to the pre-release checklist | Open (HR Systems) |
