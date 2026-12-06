# Boundary rules and checker

`scripts/check_boundaries.py` statically reads imports in Python, JavaScript and TypeScript. It needs Python 3.10+, installs nothing, and never runs project code.

    python3 "${CLAUDE_PLUGIN_ROOT}/scripts/check_boundaries.py" --root .

When that variable is unset in the shell, use the plugin's absolute path (this file's parent folder is the plugin root's `references/`).

| Exit | Meaning |
|---|---|
| 0 | Clean |
| 1 | Violations or cycles |
| 2 | Could not check: bad rules, or no supported files. Not a pass |

Options: `--rules FILE` (default `docs/architecture/boundaries.json` under root), `--json`, `--baseline FILE` (ignore known problems), `--write-baseline FILE` (record current problems so only new ones fail; ask the user first).

## Rules file

    {
      "source_roots": [".", "src"],
      "aliases": { "@/": "src/" },
      "exclude": ["**/*.test.ts", "tests/**"],
      "layers": [
        { "name": "domain",      "paths": ["src/*/domain/**"],      "may_import": [], "packages": [] },
        { "name": "application", "paths": ["src/*/application/**"], "may_import": ["domain"] },
        { "name": "adapters",    "paths": ["src/*/adapters/**"],    "may_import": ["application", "domain"] }
      ],
      "modules": { "path": "src/*", "public": ["index.ts"] }
    }

All keys are optional.

- `source_roots`: where Python absolute imports start.
- `aliases`: JS/TS import prefix to folder; copy from `tsconfig.json`.
- `layers`: first match wins. A layer may always import itself. Files matching no layer are unrestricted. `may_import` is required.
- `packages`: if present, the only third-party packages that layer may use. The Python standard library is always allowed; Node built-ins are not, unless listed.
- `modules.path`: each matching folder is a module. Others may import only its `public` files. Exempt a folder by narrowing the path.
- Globs: `*` stays within one folder, `**` crosses folders.

Read every warning: a layer matching no files usually means a wrong path.

## Limits

Does not see dynamic imports with computed names, dependency injection by string, or calls over a network. Type-only imports count. Vue and Svelte files are not read. A clean result means no detected import problem, not a good architecture.

## Other languages

| Language | Tool |
|---|---|
| Java, Kotlin | ArchUnit |
| C# | NetArchTest, ArchUnitNET |
| Go | `internal/` packages, go-arch-lint |
| PHP | Deptrac |
| Ruby | Packwerk |
| Rust | Crate boundaries, cargo-deny |

## In CI

Copy `check_boundaries.py` into the project (for example `tools/`) and run `python3 tools/check_boundaries.py --root .`.
