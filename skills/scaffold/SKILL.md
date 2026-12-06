---
name: scaffold
description: This skill should be used when the user explicitly asks to generate the project structure from an approved Arch plan. Builds a minimal runnable skeleton with one working slice.
argument-hint: "[optional: first feature to include]"
disable-model-invocation: true
---

# Scaffold the approved architecture

First feature, if given: $ARGUMENTS

Reply in the user's language.

1. Read `docs/architecture/ARCHITECTURE.md`. If missing, stop and suggest `/arch:plan`.
2. Check the working tree. If files already exist, never overwrite or move one without asking. If there are uncommitted changes, say so first.
3. List the files to create and wait for approval.
4. Prefer the framework's official generator. Check current versions with the package manager rather than recalling them.
5. Build a **walking skeleton**: the thinnest real feature crossing every planned layer, with one test of its business rule and one end-to-end test. If the user named no feature, take the first core action in the plan.
6. Create no empty folders, generic base classes, or interfaces with a single implementation, unless the plan names the boundary they protect.
7. Keep secrets out of the repository. Add `.env.example` with names only and ignore `.env`.
8. If `docs/architecture/boundaries.json` exists, run the checker as described in `${CLAUDE_PLUGIN_ROOT}/references/boundaries.md`. Offer to add it to CI by copying the script into the repository.
9. Run the app and its tests. Report the commands and their actual results. If something could not be run, say so.

Finish by suggesting `/arch:feature`.
