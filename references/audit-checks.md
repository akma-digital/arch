# Audit checks

Prompts for where to look. A match is a lead, not a finding, until it has a consequence.

| Area | Look for | Often fine when |
|---|---|---|
| Direction | Business rules importing web, ORM or SDK code | App is CRUD, or the framework intends it (Rails, Django models) |
| Cycles | Modules that import each other | Type-only, or within one cohesive module |
| Rules location | The same rule in UI, API and SQL; branching business logic in handlers | Duplicated input validation for user experience |
| Data ownership | Several modules writing one table; missing transactions across related writes | Read-only reporting |
| Module privacy | Reaching into another module's internals | Tests |
| Access | Endpoints without permission checks; queries missing a tenant or owner filter; client-only checks | Public data |
| Secrets | Keys in code or client bundles | Public identifiers |
| Failure | Calls with no timeout; swallowed errors; retrying non-repeatable work; payment without idempotency | — |
| Load | Queries in loops; unbounded lists; slow work inside requests | Data is provably small |
| Testability | Rules that need a database or network to test; hidden global state | Thin glue code |
| Change cost | One small feature edits many files; files that always change together but live apart | Generated files |
| Excess structure | One-implementation interfaces, pass-through layers, unused abstractions, services that deploy together | A real test seam or planned second implementation |
| Operations | No migrations, error reporting or backup | Prototype |

Excess structure is as valid a finding as missing structure.

If a secret is found, cite its location and never repeat its value.
