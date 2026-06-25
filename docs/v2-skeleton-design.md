# V2 Skeleton Design

Goal: build a small v2 decision skeleton without rewriting the whole repository.

Architecture:
- Add a new backend decision endpoint at `/api/mainline-decisions`.
- Derive v2 decision cards from existing theme and score data first.
- Replace the homepage with a simple v2 dashboard that consumes this endpoint.
- Keep existing theme detail pages as the evidence entry for now.

Scope:
- Homepage summary for AI mainline status.
- Two decision columns: opportunity and risk.
- A compact chain map for AI industry links.
- Evidence links that point to existing theme detail pages.

Out of scope for this skeleton:
- Database migrations for new v2 tables.
- Full evidence, catalyst, and invalidation-rule persistence.
- Removing old routes or duplicated directories.

Testing:
- Backend test verifies the new endpoint contract and rule output.
- Frontend build/lint verifies the new homepage compiles.
