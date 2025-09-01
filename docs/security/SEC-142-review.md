# SEC-142: Security review of PeopleBot logging and LLM calls

- **Date:** 2025-05-06
- **Reviewer:** Application Security
- **Owning team:** PeopleBot
- **Status:** Accepted with one open item

## Findings
1. **Raw chat messages in application logs (high).** Messages were logged in full, including
   employee emails and National Insurance numbers. Logs are kept for 30 days and are readable by
   the whole platform team.
2. **Personal data sent to the LLM gateway (medium).** Messages went to the LLM gateway
   unredacted. The gateway is inside the UK data boundary, so this was not a breach, but it is
   more data than the LLM needs to answer policy questions.

## Decisions
- Personal data is redacted **before** anything else happens: logs, intent detection and the LLM
  call all see placeholders such as `[EMAIL]`.
- Redacted: email addresses, National Insurance numbers, employee ids (`EMP-123456`) and UK mobile
  numbers.
- **Names are not redacted.** A name list produced too many false positives on ordinary words
  ("May", "Bill", "Grant") and made answers unreadable. Accepted risk while the LLM gateway stays
  inside the UK data boundary; revisit if that changes.
- Logs keep only the intent and redaction counts, never message text.
- `REDACTION_ENABLED=false` is allowed only on developer machines. Production configuration is
  checked at deploy time.

## Open item
- **Phone number formats.** The redaction patterns were only tested with numbers written as
  `07700 900123`. Employees also write `+44 7700 900123` and `+44 (0)7700 900123`. Confirm every
  format employees actually use is covered before the next review. Owner: PeopleBot team.
