#!/usr/bin/env python3
"""Check import cycles and architecture boundaries. Standard library only.

Reads Python, JavaScript and TypeScript source; never executes it.
Exit codes: 0 clean, 1 problems found, 2 could not check.
"""
from __future__ import annotations

import argparse
import ast
import json
import os
import posixpath
import re
import sys
import warnings
from pathlib import Path

JS = (".ts", ".tsx", ".mts", ".cts", ".js", ".jsx", ".mjs", ".cjs")
SKIP = {".git", "node_modules", "venv", ".venv", "dist", "build", "__pycache__",
        ".next", "coverage", "vendor", ".tox", "site-packages", "target"}
IMPORT_RE = re.compile(
    r"""(?:^|[;}\n])[ \t]*(?:import|export)\b[^'"`;()=]*?\bfrom\s*['"]([^'"\n]+)['"]"""
    r"""|(?:^|[;}\n])[ \t]*import\s*['"]([^'"\n]+)['"]"""
    r"""|\b(?:import|require)\s*\(\s*['"]([^'"\n]+)['"]\s*[,)]""")
COMMENT_RE = re.compile(r"^[ \t]*(?://[^\n]*|/\*.*?\*/)", re.M | re.S)


class ConfigError(Exception):
    pass


def glob_re(pattern: str) -> re.Pattern:
    out, i = "", 0
    while i < len(pattern):
        if pattern.startswith("**/", i):
            out, i = out + "(?:[^/]+/)*", i + 3
        elif pattern.startswith("**", i):
            out, i = out + ".*", i + 2
        elif pattern[i] == "*":
            out, i = out + "[^/]*", i + 1
        else:
            out, i = out + re.escape(pattern[i]), i + 1
    return re.compile(out + r"\Z")


def strings(value, label):
    if not isinstance(value, list) or not all(isinstance(v, str) for v in value):
        raise ConfigError(f"{label} must be a list of strings")
    return value


def load_rules(path: Path, required: bool) -> dict:
    if not path.exists():
        if required:
            raise ConfigError(f"rules file not found: {path}")
        return {}
    try:
        rules = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError) as e:
        raise ConfigError(f"cannot read {path}: {e}")
    if not isinstance(rules, dict):
        raise ConfigError("rules must be a JSON object")
    unknown = set(rules) - {"source_roots", "aliases", "exclude", "layers", "modules"}
    if unknown:
        raise ConfigError(f"unknown rule keys: {', '.join(sorted(unknown))}")
    for key in ("source_roots", "exclude"):
        strings(rules.get(key, []), key)
    aliases = rules.get("aliases", {})
    if not isinstance(aliases, dict):
        raise ConfigError("aliases must be an object")
    strings(list(aliases.values()), "aliases values")
    layers = rules.get("layers", [])
    if not isinstance(layers, list):
        raise ConfigError("layers must be a list")
    for layer in layers:
        if not isinstance(layer, dict) or not isinstance(layer.get("name"), str):
            raise ConfigError("each layer needs a name")
        unknown = set(layer) - {"name", "paths", "may_import", "packages"}
        if unknown:
            raise ConfigError(f"layer {layer['name']}: unknown keys {sorted(unknown)}")
        for key in ("paths", "may_import"):
            strings(layer.get(key), f"layer {layer['name']}: {key}")
        if "packages" in layer:
            strings(layer["packages"], f"layer {layer['name']}: packages")
    names = {l["name"] for l in layers}
    for layer in layers:
        bad = set(layer["may_import"]) - names
        if bad:
            raise ConfigError(f"layer {layer['name']} may_import unknown layers: {sorted(bad)}")
    mod = rules.get("modules")
    if mod is not None:
        if not isinstance(mod, dict) or not isinstance(mod.get("path"), str):
            raise ConfigError("modules needs a path")
        strings(mod.get("public"), "modules.public")
    return rules


class Project:
    def __init__(self, root: Path, rules: dict):
        self.root, self.rules, self.warnings = root, rules, []
        self.roots = [posixpath.normpath(r) for r in rules.get("source_roots", [".", "src"])]
        exclude = [glob_re(g) for g in rules.get("exclude", [])]
        self.files = set()
        for base, dirs, names in os.walk(root):
            dirs[:] = [d for d in dirs if d not in SKIP]
            for n in names:
                rel = (Path(base) / n).relative_to(root).as_posix()
                if n.endswith(JS + (".py",)) and not any(g.match(rel) for g in exclude):
                    self.files.add(rel)

    def resolve_js(self, src: str, spec: str):
        """Return (target file or None, external package or None)."""
        if spec.startswith("."):
            base = posixpath.normpath(posixpath.join(posixpath.dirname(src), spec))
        else:
            for prefix, folder in sorted(self.rules.get("aliases", {}).items(),
                                         key=lambda kv: -len(kv[0])):
                if spec.startswith(prefix):
                    base = posixpath.normpath(posixpath.join(folder, spec[len(prefix):]))
                    break
            else:
                parts = spec.split("/")
                return None, "/".join(parts[:2]) if spec.startswith("@") else parts[0]
        tries = [base] + [base + e for e in JS]
        stem, ext = posixpath.splitext(base)
        if ext in (".js", ".jsx", ".mjs", ".cjs"):
            tries += [stem + e for e in JS]
        tries += [posixpath.normpath(posixpath.join(base, "index" + e)) for e in JS]
        return next((t for t in tries if t in self.files), None), None

    def find_py(self, dotted_path: str):
        for t in (dotted_path + ".py", dotted_path + "/__init__.py"):
            t = posixpath.normpath(t)
            if t in self.files:
                return t
        return None

    def py_imports(self, src: str, text: str):
        try:
            with warnings.catch_warnings():
                warnings.simplefilter("ignore")
                tree = ast.parse(text)
        except (SyntaxError, ValueError, RecursionError) as e:
            self.warnings.append(f"{src}: not checked, cannot parse ({type(e).__name__})")
            return
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                wanted = [(a.name, None) for a in node.names]
                level = 0
            elif isinstance(node, ast.ImportFrom):
                wanted = [(node.module or "", a.name) for a in node.names]
                level = node.level
            else:
                continue
            for module, name in wanted:
                path = module.replace(".", "/")
                if level:
                    base = posixpath.dirname(src)
                    for _ in range(level - 1):
                        base = posixpath.dirname(base)
                    bases = [base]
                else:
                    bases = self.roots
                target = None
                for b in bases:
                    full = posixpath.normpath(posixpath.join(b, path))
                    if name:
                        target = self.find_py(posixpath.join(full, name))
                    target = target or self.find_py(full)
                    if target:
                        break
                top = module.split(".")[0]
                local = any((self.root / b / top).is_dir() for b in bases)
                ext = None
                if not target and not level and not local and top not in sys.stdlib_module_names:
                    ext = top
                yield node.lineno, module, target, ext

    def imports(self):
        for src in sorted(self.files):
            try:
                text = (self.root / src).read_text(encoding="utf-8-sig", errors="replace")
            except OSError as e:
                self.warnings.append(f"{src}: not checked ({e.strerror})")
                continue
            if src.endswith(".py"):
                for item in self.py_imports(src, text):
                    yield (src, *item)
            else:
                text = COMMENT_RE.sub(lambda m: re.sub(r"[^\n]", " ", m.group()), text)
                for m in IMPORT_RE.finditer(text):
                    spec = m.group(m.lastindex)
                    line = text.count("\n", 0, m.start(m.lastindex)) + 1
                    target, ext = self.resolve_js(src, spec)
                    if not target and not ext and spec.endswith(JS):
                        self.warnings.append(f"{src}:{line}: cannot resolve '{spec}'")
                    yield src, line, spec, target, ext


def cycles(graph: dict) -> list:
    """Strongly connected components with more than one file (iterative Tarjan)."""
    index, low, stack, on, out = {}, {}, [], set(), []
    for start in sorted(graph):
        if start in index:
            continue
        work = [(start, iter(sorted(graph[start])))]
        index[start] = low[start] = len(index)
        stack.append(start)
        on.add(start)
        while work:
            node, it = work[-1]
            for nxt in it:
                if nxt not in index:
                    index[nxt] = low[nxt] = len(index)
                    stack.append(nxt)
                    on.add(nxt)
                    work.append((nxt, iter(sorted(graph.get(nxt, ())))))
                    break
                if nxt in on:
                    low[node] = min(low[node], index[nxt])
            else:
                work.pop()
                if work:
                    low[work[-1][0]] = min(low[work[-1][0]], low[node])
                if low[node] == index[node]:
                    comp = []
                    while True:
                        n = stack.pop()
                        on.discard(n)
                        comp.append(n)
                        if n == node:
                            break
                    if len(comp) > 1:
                        out.append(sorted(comp))
    return sorted(out)


def check(root: Path, rules: dict):
    project = Project(root, rules)
    if not project.files:
        raise ConfigError("no Python, JavaScript or TypeScript files found to check")
    layers = [(l, [glob_re(p) for p in l["paths"]]) for l in rules.get("layers", [])]

    def layer_of(f):
        return next((l for l, gs in layers if any(g.match(f) for g in gs)), None)

    mod = rules.get("modules")
    mod_re = glob_re(mod["path"].rstrip("/")) if mod else None

    def module_of(f):
        parts = f.split("/")
        for i in range(1, len(parts)):
            folder = "/".join(parts[:i])
            if mod_re.match(folder):
                return folder
        return None

    used = {l["name"] for f in project.files if (l := layer_of(f))}
    for l, _ in layers:
        if l["name"] not in used:
            project.warnings.append(f"layer '{l['name']}' matches no files")
    if mod and not any(module_of(f) for f in project.files):
        project.warnings.append("modules.path matches no files")

    problems, graph = {}, {f: set() for f in project.files}

    def add(kind, key, message):
        problems.setdefault(f"{kind}|{key}", message)

    for src, line, spec, target, ext in project.imports():
        here = layer_of(src)
        if ext and here and "packages" in here and ext not in here["packages"]:
            add("package", f"{src}|{ext}",
                f"{src}:{line}: layer '{here['name']}' may not use package '{ext}'")
        if not target or target == src:
            continue
        graph[src].add(target)
        there = layer_of(target)
        if here and there and here is not there and there["name"] not in here["may_import"]:
            add("layer", f"{src}|{target}",
                f"{src}:{line}: layer '{here['name']}' may not import '{there['name']}' ({target})")
        if mod:
            a, b = module_of(src), module_of(target)
            if b and a != b and target[len(b) + 1:] not in mod["public"]:
                add("module", f"{src}|{target}",
                    f"{src}:{line}: reaches inside module '{b}' ({target})")
    for comp in cycles(graph):
        add("cycle", ",".join(comp), "import cycle: " + ", ".join(comp))
    return problems, sorted(set(project.warnings)), len(project.files)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--root", type=Path, default=Path("."))
    ap.add_argument("--rules", type=Path)
    ap.add_argument("--baseline", type=Path)
    ap.add_argument("--write-baseline", type=Path)
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args(argv)
    try:
        if not a.root.is_dir():
            raise ConfigError(f"not a folder: {a.root}")
        rules = load_rules(a.rules or a.root / "docs/architecture/boundaries.json", bool(a.rules))
        problems, warns, count = check(a.root, rules)
        if a.write_baseline:
            a.write_baseline.write_text(json.dumps(sorted(problems), indent=2) + "\n", encoding="utf-8")
            print(f"Recorded {len(problems)} known problem(s).")
            return 0
        known = set()
        if a.baseline:
            known = set(strings(json.loads(a.baseline.read_text(encoding="utf-8")), "baseline"))
    except (ConfigError, OSError, ValueError) as e:
        print(f"Could not check: {e}", file=sys.stderr)
        return 2
    new = [m for k, m in sorted(problems.items()) if k not in known]
    hidden = len(problems) - len(new)
    if a.json:
        print(json.dumps({"files": count, "rules": bool(rules), "problems": new,
                          "baselined": hidden, "warnings": warns}, indent=2))
    else:
        for w in warns:
            print(f"warning: {w}")
        for m in new:
            print(m)
        note = "" if rules else " No boundary rules found: checked cycles only."
        print(f"{count} files checked, {len(new)} problem(s), {hidden} already known.{note}")
    return 1 if new else 0


if __name__ == "__main__":
    sys.exit(main())
