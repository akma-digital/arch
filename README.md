# Arch

[Bahasa Indonesia](README.id.md)

A Claude Code plugin that helps you choose, build and protect an architecture that fits your app.

It starts from what you are building and recommends the simplest structure that works. Sometimes that is Clean Architecture. Often it is less.

| Command | What it does |
|---|---|
| `/arch:plan <app idea>` | Asks what matters, compares options, writes the architecture document |
| `/arch:scaffold` | Builds a small running skeleton from the approved plan |
| `/arch:feature <feature>` | Adds a feature in the right place |
| `/arch:audit` | Finds architecture problems, with file and line evidence. Changes nothing |
| `/arch:decide <choice>` | Compares technical options and records the decision |

## Install

In Claude Code, replacing `OWNER` with the GitHub account hosting this repository:

    /plugin marketplace add OWNER/arch
    /plugin install arch@arch

To try a local copy: `claude --plugin-dir ./arch`

## Example

    /arch:plan a booking app for barbershops, one developer, launching in two months

After you approve the proposal, your project gets:

    docs/architecture/
      ARCHITECTURE.md      overview, diagrams, code layout, rules
      adr/0001-*.md        why this was chosen
      boundaries.json      rules a tool can check (Python, JS, TS)

## Boundary checker

`scripts/check_boundaries.py` finds import cycles and broken layer rules in Python, JavaScript and TypeScript. It needs only Python 3.10+, and can run in CI. The planning skills work for any language. See [references/boundaries.md](references/boundaries.md).

## Contributing

Issues and pull requests are welcome. Good first contributions: a missing app type in `references/choosing.md`, or a false result from the checker with a failing test.

    python3 -m unittest discover tests
    claude plugin validate .

## License

[MIT](LICENSE)
