<div align="center">

# Arch

**Choose, build and protect an architecture that fits your app, inside Claude Code.**

[![Version](https://img.shields.io/badge/version-0.1.0-blue)](.claude-plugin/plugin.json)
[![License: MIT](https://img.shields.io/badge/license-MIT-green)](LICENSE)
[![Claude Code plugin](https://img.shields.io/badge/Claude_Code-plugin-d97757)](https://code.claude.com/docs/en/plugins)

**English** · [Bahasa Indonesia](README.id.md)

[Install](#installation) · [Quick start](#quick-start) · [Skills](#skills) · [Boundary checker](#boundary-checker) · [Contributing](#contributing)

</div>

---

Coding assistants write code quickly, but rarely stop to ask how it should be organised. Arch adds that step. It asks what you are building, proposes the simplest architecture that meets your needs, and waits for your approval before writing anything.

- **Fits your app.** Clean Architecture is one option, not the default answer.
- **Remembered.** Decisions are saved in your repository, so later sessions follow them.
- **Evidence-based.** Every audit finding cites a file, a line and a consequence.

## Installation

You need [Claude Code](https://code.claude.com/docs). The boundary checker also needs Python 3.10 or later.

Run inside Claude Code, replacing `OWNER` with the GitHub account that hosts this repository:

```text
/plugin marketplace add OWNER/arch
/plugin install arch@arch
```

<details>
<summary>Try it from a local copy</summary>

```bash
git clone https://github.com/OWNER/arch.git
claude --plugin-dir ./arch
```

</details>

## Quick start

Describe your app:

```text
/arch:plan a booking app for barbershops, one developer, launching in two months
```

Review the proposal. Once you approve it, build the first working slice and continue from there:

```text
/arch:scaffold
/arch:feature customers can cancel a booking
```

Already have a codebase? Start with `/arch:audit`.

```mermaid
flowchart LR
    New([New app]) --> plan["/arch:plan"]
    plan --> scaffold["/arch:scaffold"]
    scaffold --> feature["/arch:feature"]
    feature -->|next feature| feature
    Existing([Existing app]) --> audit["/arch:audit"]
    audit --> fix[Fix findings]
    fix --> feature
    decide["/arch:decide"] -.->|any time| feature
```

## Skills

| Skill | Use it to | Changes files? |
|---|---|---|
| [`/arch:plan`](#archplan) | Choose and document an architecture | Documents only, after approval |
| [`/arch:scaffold`](#archscaffold) | Build a running skeleton | Yes, after approval |
| [`/arch:feature`](#archfeature) | Add a feature in the right place | Yes, after approval |
| [`/arch:audit`](#archaudit) | Find architecture problems | Never changes code |
| [`/arch:decide`](#archdecide) | Make and record a technical choice | One record, after agreement |

### `/arch:plan`

```text
/arch:plan [what you want to build]
```

Asks up to four questions that could change the design, then compares two or three candidates, always including the simplest. The proposal covers the reasons, the trade-offs and the signal that would justify something heavier.

### `/arch:scaffold`

```text
/arch:scaffold [first feature]
```

Builds the thinnest real feature through every planned layer, with tests, instead of empty folders. Never overwrites existing files without asking. Runs only when you type it.

### `/arch:feature`

```text
/arch:feature <feature to add>
```

Shows where each change belongs and why, then implements it from the business rule outward and runs the tests. If the feature does not fit the architecture, it says so and offers options.

### `/arch:audit`

```text
/arch:audit [folder or concern]
```

Reviews dependencies, data ownership, access control, failure handling, unnecessary complexity and more. Reports findings by severity, each with the smallest fix.

### `/arch:decide`

```text
/arch:decide PostgreSQL or MongoDB?
```

Compares the options, including changing nothing, and saves the outcome as an [architecture decision record](https://adr.github.io/).

## What it adds to your project

```text
docs/architecture/
├── ARCHITECTURE.md     Overview, diagrams, code layout and rules
├── boundaries.json     Rules the checker enforces (Python, JS, TS)
├── adr/                Decisions and the reasons behind them
└── audits/             Saved audit reports, if you want them
```

## Boundary checker

A small script finds import cycles and broken layer rules. It uses only the Python standard library and never runs your code.

Given this rule, which keeps business logic away from the database:

```json
{
  "layers": [
    { "name": "domain", "paths": ["src/domain/**"], "may_import": [] },
    { "name": "infra", "paths": ["src/infra/**"], "may_import": ["domain"] }
  ]
}
```

an import in the wrong direction is reported:

```console
$ python3 scripts/check_boundaries.py --root path/to/project
src/domain/booking.ts:1: layer 'domain' may not import 'infra' (src/infra/database.ts)
2 files checked, 1 problem(s), 0 already known.
```

| Exit code | Meaning |
|---|---|
| `0` | No problems detected |
| `1` | Problems found |
| `2` | Could not check |

See the [rules reference](references/boundaries.md) for all options.

## Limitations

- The checker reads Python, JavaScript and TypeScript. The skills work with any language.
- Path aliases and monorepo packages must be listed under `aliases`. **Imports the checker cannot resolve are currently skipped without a warning**, so a clean result may miss violations.
- Arch gives recommendations, not guarantees. Review them before relying on them.

## Contributing

Issues and pull requests are welcome. Good places to start:

- Report a wrong checker result, ideally with a failing test.
- Add an app type to the [architecture guide](references/choosing.md).
- Improve a [skill](skills).

Before opening a pull request, run:

```bash
python3 -m unittest discover tests
claude plugin validate .
```

<details>
<summary>Repository layout</summary>

```text
.claude-plugin/   Plugin and marketplace manifests
skills/           One folder per skill
references/       Guides the skills read when needed
scripts/          Boundary checker
tests/            Checker tests
```

</details>

## License

Released under the [MIT License](LICENSE).
