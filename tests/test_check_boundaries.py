import contextlib
import io
import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parents[1] / "scripts"))
import check_boundaries as cb

LAYERS = [{"name": "domain", "paths": ["src/domain/**"], "may_import": [], "packages": ["zod"]},
          {"name": "infra", "paths": ["src/infra/**"], "may_import": ["domain"]}]


class Tests(unittest.TestCase):
    def run_on(self, files, rules=None, *args):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        for name, text in files.items():
            p = self.root / name
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_text(text)
        if rules is not None:
            p = self.root / "docs/architecture/boundaries.json"
            p.parent.mkdir(parents=True)
            p.write_text(json.dumps(rules))
        return self.again(*args)

    def again(self, *args):
        out = io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(out):
            code = cb.main(["--root", str(self.root), *args])
        return code, out.getvalue()

    def test_ts_allowed_direction(self):
        code, _ = self.run_on({"src/domain/a.ts": "export const a = 1",
                               "src/infra/b.ts": "import { a } from '../domain/a.js'"},
                              {"layers": LAYERS})
        self.assertEqual(code, 0)

    def test_ts_violation_multiline_alias_and_line(self):
        code, out = self.run_on({"src/infra/b.ts": "export const b = 1",
                                 "src/domain/a.ts": "// hi\nimport {\n  b\n} from '@/infra/b'"},
                                {"layers": LAYERS, "aliases": {"@/": "src/"}})
        self.assertEqual(code, 1)
        self.assertIn("src/domain/a.ts:4: layer 'domain' may not import 'infra'", out)

    def test_other_js_import_forms(self):
        for stmt in ("import '../infra/b'", "const x = require('../infra/b')",
                     "await import('../infra/b')", "export * from '../infra/b'",
                     "import type { T } from '../infra'"):
            with self.subTest(stmt):
                code, _ = self.run_on({"src/infra/b.ts": "", "src/infra/index.ts": "",
                                       "src/domain/a.ts": stmt}, {"layers": LAYERS})
                self.assertEqual(code, 1)

    def test_comments_ignored_but_strings_do_not_hide_code(self):
        code, _ = self.run_on({"src/infra/b.ts": "",
                               "src/domain/a.ts": "// import x from '../infra/b'\n/*\nimport '../infra/b'\n*/"},
                              {"layers": LAYERS})
        self.assertEqual(code, 0)
        code, _ = self.run_on({"src/infra/b.ts": "",
                               "src/domain/a.ts": "const g = '/**'; \nimport '../infra/b'\nconst h = '*/'"},
                              {"layers": LAYERS})
        self.assertEqual(code, 1)

    def test_packages(self):
        code, out = self.run_on({"src/domain/a.ts": "import z from 'zod'\nimport p from '@prisma/client'"},
                                {"layers": LAYERS[:1]})
        self.assertEqual(code, 1)
        self.assertIn("@prisma/client", out)
        self.assertNotIn("'zod'", out)

    def test_python_layers_and_stdlib(self):
        code, out = self.run_on({"src/infra/db.py": "", "src/domain/a.py":
                                 "import json\nimport sqlalchemy\nfrom infra import db\nfrom ..infra.db import x"},
                                {"layers": LAYERS})
        self.assertEqual(code, 1)
        self.assertIn("sqlalchemy", out)
        self.assertIn("a.py:3: layer 'domain' may not import 'infra'", out)
        self.assertNotIn("json'", out)

    def test_python_relative(self):
        code, _ = self.run_on({"src/infra/db.py": "", "src/domain/a.py": "from ..infra import db"},
                              {"layers": LAYERS})
        self.assertEqual(code, 1)

    def test_cycle_without_rules(self):
        code, out = self.run_on({"a.ts": "import './b'", "b.ts": "import './c'", "c.ts": "import './a'"})
        self.assertEqual(code, 1)
        self.assertIn("import cycle: a.ts, b.ts, c.ts", out)

    def test_modules(self):
        files = {"src/billing/index.ts": "import './secret'", "src/billing/secret.ts": "",
                 "src/shop/a.ts": "import '../billing'"}
        rules = {"modules": {"path": "src/*", "public": ["index.ts"]}}
        self.assertEqual(self.run_on(files, rules)[0], 0)
        files["src/shop/a.ts"] = "import '../billing/secret'"
        self.assertEqual(self.run_on(files, rules)[0], 1)

    def test_baseline_only_new(self):
        self.run_on({"a.ts": "import './b'", "b.ts": "import './a'"})
        base = str(self.root / "base.json")
        self.assertEqual(self.again("--write-baseline", base)[0], 0)
        self.assertEqual(self.again("--baseline", base)[0], 0)
        (self.root / "c.ts").write_text("import './d'")
        (self.root / "d.ts").write_text("import './c'")
        self.assertEqual(self.again("--baseline", base)[0], 1)

    def test_cannot_check_is_not_a_pass(self):
        self.assertEqual(self.run_on({"main.go": "package main"})[0], 2)
        self.assertEqual(self.run_on({"a.py": ""}, {"layer": []})[0], 2)
        self.assertEqual(self.run_on({"a.py": ""}, {"layers": [{"name": "x", "paths": ["**"]}]})[0], 2)
        self.assertEqual(self.run_on({"a.py": ""}, None, "--baseline", "/nope")[0], 2)

    def test_warnings(self):
        _, out = self.run_on({"a.py": "def ("}, {"layers": LAYERS})
        self.assertIn("cannot parse", out)
        self.assertIn("layer 'domain' matches no files", out)


if __name__ == "__main__":
    unittest.main()
