"""The v19 pilot (23 Dec 2026) is recomputed from its per-text answers.

The rule is in geometry_track/v19_ago/PROTOCOLLO_v19.md, section 3: a model is evaluable if
its accuracy is >= 0.50 in each of the six S1 "verifica" cells.
"""
import csv
import hashlib
import json
import unittest
from collections import defaultdict
from pathlib import Path

V19 = Path(__file__).resolve().parents[1] / "geometry_track" / "v19_ago"
RUN = V19 / "run"
MODELS = ("Qwen3-8B", "Llama-3.1-8B-Instruct", "Mistral-Nemo-Instruct-2407", "Phi-4", "Qwen3-32B")
LABELS = ("YES", "NO", "UNKNOWN")


def _rows(path):
    with path.open(encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle))


class V19Pilot(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.plan = {r["id"]: r["attesa"] for r in _rows(V19 / "piano_v19_pilota.csv")}

    def test_sha256(self):
        listed = json.loads((RUN / "SHA256.json").read_text(encoding="utf-8"))
        present = {p.relative_to(RUN).as_posix() for p in RUN.rglob("*") if p.is_file()}
        self.assertEqual(set(listed), present - {"SHA256.json"})
        for name, digest in listed.items():
            self.assertEqual(hashlib.sha256((RUN / name).read_bytes()).hexdigest(), digest, name)

    def test_cells_and_verdict(self):
        for model in MODELS:
            with self.subTest(model=model):
                rows = _rows(RUN / model / "risposte.csv")
                self.assertEqual({r["id"]: r["attesa"] for r in rows}, self.plan)
                self.assertEqual(len(rows), len(self.plan))
                hits = defaultdict(list)
                for r in rows:
                    task = r["compito"]
                    allowed = LABELS if task == "verifica" else LABELS[:2]
                    answer = max(allowed, key=lambda k: float(r["p_" + k]))
                    self.assertEqual(answer, r["risposta"])
                    if task == "verifica":
                        cell = f"{r['struttura']} verifica {r['polarita']} {r['attesa']}"
                    else:
                        cell = f"{r['struttura']} decidibile {r['premessa'][0]}"
                    hits[cell].append(answer == r["attesa"])
                archived = json.loads((RUN / model / "competenze.json").read_text(encoding="utf-8"))
                self.assertEqual(set(hits), set(archived["celle"]))
                for cell, values in hits.items():
                    self.assertAlmostEqual(sum(values) / len(values), archived["celle"][cell], places=12)
                gate = [c for c in hits if c.startswith("S1 verifica")]
                self.assertEqual(len(gate), 6)
                evaluable = all(sum(hits[c]) / len(hits[c]) >= 0.50 for c in gate)
                self.assertEqual(evaluable, archived["valutabile"])
                self.assertFalse(evaluable)


if __name__ == "__main__":
    unittest.main()
