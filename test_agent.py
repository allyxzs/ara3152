import json
import subprocess
import sys
import unittest
from pathlib import Path

import agent

ROOT = Path(__file__).resolve().parent


def fixture(name):
    return json.loads((ROOT / "examples" / name).read_text(encoding="utf-8"))


def cli(*args, data=None):
    return subprocess.run([sys.executable, str(ROOT / "agent.py"), *args],
                          input=data, text=True, capture_output=True, check=False)


class WorkflowTests(unittest.TestCase):
    def test_example(self):
        self.assertEqual(agent.run(fixture("input.json")), fixture("expected.json"))

    def test_domain_boundary(self):
        self.assertEqual(agent.run({'records': [{'billed_cents': 0, 'paid_cents': 55, 'ref': 'R'}]}),
                         [{'outstanding_cents': -55, 'ref': 'R'}])

    def test_empty(self):
        self.assertEqual(agent.run({"records": []}), [])

    def test_reject_partial_batch(self):
        doc = fixture("input.json")
        doc["records"].append({})
        with self.assertRaises(ValueError):
            agent.run(doc)

    def test_localized_cli(self):
        titles = set()
        for lang in agent.LANGUAGES:
            with self.subTest(lang=lang):
                completed = cli("--lang", lang, "--example")
                self.assertEqual(completed.returncode, 0, completed.stderr)
                payload = json.loads(completed.stdout)
                self.assertEqual(payload["items"], fixture("expected.json"))
                self.assertEqual(payload["lang"], lang)
                titles.add(payload["name"])
        self.assertGreaterEqual(len(titles), 2)

    def test_stream_recovers_after_bad_line(self):
        completed = cli("--jsonl", "--lang", "es", data='bad\n\n{"records": []}\n')
        self.assertEqual(completed.returncode, 2)
        self.assertEqual(json.loads(completed.stdout)["line"], 3)
        self.assertEqual(json.loads(completed.stderr)["line"], 1)
        self.assertEqual(json.loads(completed.stderr)["error"], "Entrada no válida")


if __name__ == "__main__":
    unittest.main()
