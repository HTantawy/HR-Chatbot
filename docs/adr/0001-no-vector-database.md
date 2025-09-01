# ADR-0001: In-memory policy search instead of a vector database

- **Date:** 2025-04-03
- **Status:** Accepted
- **Owning team:** PeopleBot

## Context
Answers must come from the relevant policy sections only. We need semantic search over the HR
policies. There are three policy files today, which split into a few dozen chunks.

## Decision
Embed the policy chunks once at startup and search them in memory with cosine similarity. No
vector database.

## Why
- A few dozen vectors fit in memory many times over; a search takes well under a millisecond.
- A vector database would add a service to run, secure, back up and pay for, with no benefit at
  this size.
- Rebuilding the index on every restart costs one batch of embedding calls (a few seconds).

## When to revisit
- More than about 2,000 chunks, or startup embedding taking longer than 30 seconds.
- Policies changing during the day (today they change a few times a year, with a deploy).
- Several teams needing the same index.

## Consequences
- Each instance holds its own copy of the index; it is rebuilt on restart.
- Retrieval settings (top 3 chunks, similarity at least 0.75) are code constants, overridable by
  environment variables; see the `feat(retrieval)` commit for how 0.75 was chosen.
