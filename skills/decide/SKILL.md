---
name: decide
description: This skill should be used when the user is weighing a technical choice ("Postgres or MongoDB", "monolith or microservices", "should we add a queue") or asks to record an architecture decision or ADR.
argument-hint: "<decision to make or record>"
---

# Make and record a decision

Decision: $ARGUMENTS

Reply in the user's language.

1. Read `docs/architecture/ARCHITECTURE.md` and existing records in `docs/architecture/adr/`. If an earlier record covers this, say so.
2. State the decision as a question, with the needs it must satisfy. Ask only for a missing fact that would flip the answer.
3. Compare two to four options, including "change nothing". Verify current versions, prices and limits from primary sources when search is available; otherwise mark them unverified.
4. Recommend one. Say how hard it is to reverse: spend little time on easily reversed choices, and suggest a small experiment for hard ones.
5. After the user agrees, write `docs/architecture/adr/NNNN-short-title.md` with the next free number:

       # NNNN. Title stating the choice

       Date: YYYY-MM-DD
       Status: Accepted

       ## Context
       The need and the constraints. Mark assumptions.

       ## Decision
       What will be done.

       ## Options considered
       Each rejected option and the reason it lost here.

       ## Consequences
       What gets easier, what gets harder, what to watch.

       ## Revisit when
       An observable signal.

6. Do not rewrite an accepted record. To reverse one, add a new record and change only the old Status to `Superseded by NNNN`.
