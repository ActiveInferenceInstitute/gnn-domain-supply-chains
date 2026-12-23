"""Keep historical evidence and verify the preprint metadata at release."""

from pathlib import Path
import hashlib
import json
import sys
import tomllib
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "vendor"), str(ROOT / "packages"), str(ROOT)]
from gnn_research import test_publication as previous


class PublicationTests(previous.PublicationTests):
    def test_unreleased_author_metadata(self):
        """Compare the historical reservation with the final DOI and byline."""
        r = json.loads((ROOT / "docs/manuscript/reservation.json").read_bytes())
        self.assertFalse(r["submitted"])
        self.assertEqual(r["file_count"], 0)
        self.assertEqual(
            r["title"], json.loads((ROOT / "evidence/pilot.json").read_bytes())["title"]
        )
        self.assertEqual(r["doi"], "10.5281/zenodo." + str(r["deposition_id"]))
        self.assertEqual(
            r["doi"], json.loads((ROOT / "publication.json").read_bytes())["doi"]
        )
        text = (ROOT / "docs/manuscript/config.yaml").read_text()
        for line in [
            "email: daniel@activeinference.institute",
            "orcid: 0000-0001-6232-9096",
            "release_status: published",
            "doi: " + r["doi"],
        ]:
            self.assertIn(line, text)
        self.assertNotIn("(reserved)", text)
        self.assertNotIn("doi_status:", text)

    def test_citation(self):
        project = tomllib.loads((ROOT / "pyproject.toml").read_text())["project"]
        x = json.loads((ROOT / "publication.json").read_bytes())
        self.assertEqual(project["version"], x["version"])
        for key in ["doi", "version", "title"]:
            self.assertIn(x[key], (ROOT / "CITATION.cff").read_text())
        self.assertEqual(
            (ROOT / "README.md").read_text().splitlines()[0], "# " + x["title"]
        )

    def test_sensitivity_bindings(self):
        data = json.loads((ROOT / "data/measurements.json").read_bytes())
        self.assertIn("exploratory/margins.json", data["exploratory_sources"])
        for k, v in data["exploratory_sources"].items():
            self.assertEqual(
                hashlib.sha256((ROOT / k).read_bytes()).hexdigest(), v["sha256"]
            )
            self.assertEqual(json.loads((ROOT / k).read_bytes()), v["data"])
        if (ROOT / "domain.json").exists():
            for k in ("primary", "second"):
                x = json.loads((ROOT / "exploratory" / (k + ".json")).read_bytes())
                old = json.loads(
                    (ROOT / "evidence" / ("public-" + k + ".json")).read_bytes()
                )
                self.assertEqual(x["labels"], old["labels"])
                self.assertTrue(x["exploratory"])
                self.assertFalse(x["smoke"])
                self.assertEqual(x["n"], 512)
                self.assertEqual(len(x["levels"]) * 2, len(x["cells"]))
                for i, name in ((0, "stress"), (len(x["levels"]) - 1, "restored")):
                    self.assertEqual(
                        x["cells"][i]["gain"], old["phases"][name]["summary"]["gain"]
                    )

    def test_component_bindings(self):
        for p, h in json.loads((ROOT / "publication.json").read_bytes())[
            "components"
        ].items():
            self.assertEqual(hashlib.sha256((ROOT / p).read_bytes()).hexdigest(), h, p)


class PresentationTests(unittest.TestCase):
    def test_formal_blocks_are_titled_and_referenced(self):
        import re
        from collections import Counter

        text = "\n".join(
            path.read_text() for path in sorted((ROOT / "docs/manuscript").glob("0*.md"))
        )
        blocks = re.findall(
            r":::\s*\{\.(definition|proposition|theorem|lemma|corollary|remark|axiom|claim|example)\s+"
            r"#((?:def|prop|thm|lem|cor|rem|ax|claim|ex):[\w-]+)\s+title=\"([^\"]+)\"\s*\}",
            text,
        )
        self.assertGreaterEqual(len(blocks), 6)
        labels = {label for _, label, _ in blocks}
        for required in (
            "def:actionable-report",
            "def:paired-gain",
            "prop:unit-report-fee",
            "prop:waste-tradeoff",
            "def:inventory-position",
            "prop:lead-time-orders",
            "prop:equal-calendar-fees",
            "ex:ledger-microcase",
        ):
            self.assertIn(required, labels)
        for _, label, title in blocks:
            self.assertTrue(title.strip())
            self.assertIn("@" + label, text, label)
        ids = re.findall(
            r"\#((?:def|prop|thm|lem|cor|rem|ax|claim|ex|eq|fig|tbl):[\w-]+)", text
        )
        refs = {"@" + key for key in re.findall(
            r"@((?:def|prop|thm|lem|cor|rem|ax|claim|ex|eq|fig|tbl):[\w-]+)", text
        )}
        self.assertEqual(len(ids), len(set(ids)), [k for k, v in Counter(ids).items() if v > 1])
        self.assertTrue(set("@" + key for key in ids) <= refs, sorted(set("@" + key for key in ids) - refs))
        self.assertFalse(
            re.search(
                r"\b(?:Definition|Proposition|Theorem|Lemma|Corollary|Remark|Axiom|Claim|Example)\s+\d+",
                text,
            )
        )

    def test_figure_registry_and_cover(self):
        import re
        import struct

        registry = json.loads(
            (ROOT / "docs/manuscript/figures/figure_registry.json").read_text()
        )
        rows = registry["figures"]
        self.assertEqual(len(rows), 10)
        labels = {row["label"] for row in rows}
        self.assertEqual(
            labels,
            {
                "fig:panel1", "fig:panel2", "fig:panel3", "fig:panel4",
                "fig:design", "fig:panel5", "fig:panel6", "fig:panel7",
                "fig:paired", "fig:sensitivity",
            },
        )
        publication = json.loads((ROOT / "publication.json").read_text())
        config = (ROOT / "docs/manuscript/config.yaml").read_text()
        self.assertTrue(publication["alt"].strip())
        self.assertIn(publication["alt"], config)
        pngs = sorted((ROOT / "docs/manuscript/figures").glob("*.png"))
        self.assertEqual(len(pngs), 11)
        for path in pngs:
            data = path.read_bytes()
            self.assertEqual(data[:8], b"\x89PNG\r\n\x1a\n")
            width, height = struct.unpack(">II", data[16:24])
            self.assertGreaterEqual(width, 1800, path.name)
            self.assertGreaterEqual(height, 650, path.name)
            self.assertEqual(data[25], 2, path.name)  # RGB colour type
        body = "\n".join(
            path.read_text() for path in sorted((ROOT / "docs/manuscript").glob("0*.md"))
        )
        for label in labels:
            self.assertIn("@" + label, body, label)
        image_order = []
        for path in sorted((ROOT / "docs/manuscript").glob("0*.md")):
            image_order.extend(
                re.findall(r"!\[.*?\]\(figures/[^)]+\)\{#(fig:[\w-]+)", path.read_text())
            )
        self.assertEqual([row["label"] for row in rows], image_order)
        self.assertEqual(len(image_order), len(set(image_order)))

    def test_claims_trace_and_illustration_are_bound(self):
        claims = (ROOT / "docs/claims.md").read_text()
        for token in (
            "def:actionable-report",
            "prop:unit-report-fee",
            "prop:waste-tradeoff",
            "ex:ledger-microcase",
            "fig:sensitivity",
            "10.1287/mnsc.46.8.1032.12029",
            "10.1287/opre.51.2.329.12788",
            "10.1287/opre.30.4.680",
            "10.1073/pnas.1708274114",
            "10.1287/mnsc.1070.0789",
        ):
            self.assertIn(token, claims)
        offline = (ROOT / "scripts/offline.py").read_text()
        self.assertIn("figure_registry.json", offline)
        self.assertIn("expected_figures = len(registered) + 1", offline)


if __name__ == "__main__":
    unittest.main()
