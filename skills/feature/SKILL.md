---
name: feature
description: This skill should be used when the user wants to add a feature to a project that has a docs/architecture/ARCHITECTURE.md, asks "where should this code go", or wants a new feature to follow the existing architecture.
argument-hint: "<feature to add>"
---

# Add a feature that fits the architecture

Feature: $ARGUMENTS

Reply in the user's language.

1. Read `docs/architecture/ARCHITECTURE.md` and the most similar existing feature. If there is no document, infer the conventions from code, state them, and suggest `/arch:plan`.
2. Write the behaviour as a few acceptance examples, including at least one failure.
3. Give a placement table and wait for approval:

   | Change | File | Layer or module | Why here |
   |---|---|---|---|

4. If the feature does not fit, say so plainly. Offer the smallest bend that keeps the rules and the architecture change that would be honest, then let the user choose. Record an architecture change with `/arch:decide`.
5. Implement from the business rule outward: rule and test, use case, storage or external adapters, then the interface. Follow the neighbouring code's style.
6. Run the tests, and the boundary checker when `docs/architecture/boundaries.json` exists (`${CLAUDE_PLUGIN_ROOT}/references/boundaries.md`). Never edit the rules or baseline to make a check pass without asking.
7. Update the architecture document only if its content became untrue.
