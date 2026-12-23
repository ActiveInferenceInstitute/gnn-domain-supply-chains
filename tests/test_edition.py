"""Compatibility entry point for gnn_research.test_edition."""

from pathlib import Path
import json
import math
import sys
import unittest

base = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(base / "vendor"), str(base)]

import gnn_research.test_edition as _vendor  # noqa: E402

ROOT = base
PAPER = ROOT / "docs/manuscript"


class ManuscriptTests(_vendor.ManuscriptTests):
    def test_publication_inputs(self) -> None:
        pilot = json.loads((ROOT / "evidence/pilot.json").read_text())
        rows = json.loads((PAPER / "figures/figure_registry.json").read_text())[
            "figures"
        ]
        from gnn_research.publication import comparison

        held = comparison(json.loads((ROOT / "evidence/generative.json").read_bytes()))
        expected_labels = {
            "fig:panel1", "fig:panel2", "fig:panel3", "fig:panel4",
            "fig:design", "fig:panel5", "fig:panel6", "fig:panel7",
            "fig:paired", "fig:sensitivity",
        }
        self.assertEqual({row["label"] for row in rows}, expected_labels)
        self.assertEqual(len(rows), 10)
        self.assertEqual(len(pilot["panels"]), 4)
        extra = json.loads((ROOT / "evidence/robustness.json").read_text())
        panels = pilot["panels"] + [
            extra["panel"],
            json.loads((ROOT / "evidence/extension.json").read_text())["plot"],
            held,
        ]
        for panel in panels:
            self.assertEqual(len(panel["labels"]), len(panel["values"]))
            self.assertTrue(panel["values"])
            self.assertTrue(
                all(
                    type(n) in (int, float) and math.isfinite(n)
                    for n in panel["values"]
                )
            )
        for row in rows:
            self.assertEqual(row["generated_by"], "scripts/illustrate.py")
            self.assertTrue(row["caption"].strip())
            self.assertTrue(row["metadata"]["alt_text"].strip())
            self.assertGreater(
                (PAPER / "figures" / row["filename"]).stat().st_size, 3000
            )
            hits = [
                path for path in sorted(PAPER.glob("0*.md"))
                if f"{{#{row['label']}" in path.read_text()
            ]
            self.assertEqual(len(hits), 1, row["label"])
            text = hits[0].read_text()
            for field in (row["label"], row["caption"], row["metadata"]["alt_text"]):
                self.assertIn(field, text)
        publication = json.loads((ROOT / "publication.json").read_text())
        self.assertTrue(publication["alt"].strip())
        self.assertTrue((PAPER / "figures/cover.png").is_file())
        self.assertIn(publication["alt"], (PAPER / "config.yaml").read_text())


if __name__ == "__main__":
    unittest.main()
