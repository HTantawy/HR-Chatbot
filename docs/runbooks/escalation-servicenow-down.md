# Runbook: sensitive-topic escalation when ServiceNow is unavailable

- **Owning team:** PeopleBot, with Employee Relations
- **Agreement:** ER-2025-04

## Background
Under ER-2025-04, PeopleBot never answers grievance, harassment, resignation or medical
questions. It opens a confidential case for the "HR Advisors - Tier 2" group instead, and an
advisor replies within 2 working days.

## Symptoms
- Logs show `escalation_ticket_failed` warnings (with the topic, never the message).
- Employees get the fallback reply pointing to hr-advisors@acme.example instead of a case number.

## What PeopleBot does on its own
Nothing extra is needed to keep employees safe: if ServiceNow is down, PeopleBot still does not
answer the question itself. It gives the HR advisors' mailbox instead. The message text is never
copied into logs or cases, so there is nothing to clean up afterwards.

## What to do
1. Check the ServiceNow status page. If ServiceNow is down, wait for it; do not change PeopleBot.
2. If ServiceNow is up but PeopleBot cannot reach it, check the `SERVICENOW_API_TOKEN` (expired
   tokens give `401`) and the network path from PeopleBot.
3. Tell Employee Relations how long escalations were failing, so the advisors know to expect
   emails to hr-advisors@acme.example instead of cases.
4. Never switch escalation off to "reduce noise": ER-2025-04 does not allow PeopleBot to answer
   these topics, even temporarily.
