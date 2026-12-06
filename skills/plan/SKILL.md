---
name: plan
description: This skill should be used when the user wants to choose or design an architecture for an app, or asks "what architecture should I use", "design the system", "plan a clean architecture", "system design for my app" or "rancang arsitektur". Produces an architecture document, diagrams and checkable boundary rules.
argument-hint: "[what you want to build]"
---

# Plan an architecture

Request: $ARGUMENTS

Reply in the user's language. Explain any architecture term in one plain sentence the first time it appears. Write no application code in this skill.

## 1. Understand the app

If the repository already has code, read its manifests, entry points and folder layout first. Never ask what the code can answer. If `docs/architecture/ARCHITECTURE.md` exists, revise it instead of starting over.

Then establish these, asking at most four questions in one round, only for answers that would change the design:

| Need | Why it matters |
|---|---|
| Core user actions, and which hold real business rules | Decides whether a domain layer earns its cost |
| Team size and experience, deadline | Caps how much structure is affordable |
| Users and data in the first year | Decides scaling work, usually "none yet" |
| What must never go wrong (money, privacy, downtime) | Decides consistency, security and audit needs |
| External systems, offline or real-time needs | Decides adapters, queues and sockets |
| Hosting, budget and stack constraints | Rules options out |

Record anything unanswered as a labelled assumption, and say what would change if it is wrong.

## 2. Choose the simplest fit

Read `${CLAUDE_PLUGIN_ROOT}/references/choosing.md`. Compare two or three realistic candidates, always including the simplest that could work. Judge them on this app's needs, not general merit. Pick one, and give:

- the deciding reasons, each tied to a stated need
- what is given up
- the observable signal that would justify moving to something heavier

For every queue, cache, service or extra datastore, name the requirement that forces it. If none does, remove it. Check scale claims with arithmetic: users × actions per day ÷ 86,400 × a peak factor.

## 3. Show it and wait

Present the choice, a small diagram, the folder layout and the main trade-off on about one screen. Ask for approval before writing files.

## 4. Write the documents

After approval, create:

1. `docs/architecture/ARCHITECTURE.md`, following `${CLAUDE_PLUGIN_ROOT}/references/document-template.md`.
2. `docs/architecture/adr/0001-<choice>.md`, in the format used by the decide skill at `${CLAUDE_PLUGIN_ROOT}/skills/decide/SKILL.md`.
3. `docs/architecture/boundaries.json`, only for Python, JavaScript or TypeScript code. Follow `${CLAUDE_PLUGIN_ROOT}/references/boundaries.md`. For other languages, name a native tool from that file instead.

Finish by suggesting `/arch:scaffold` for a new app, or `/arch:audit` for existing code.
