"""Tests of the URI policy and of the row -> triples mapping (Phase 3).

Run:  python "Phase 4 - Entity Definition/src/tests/test_kg_vocabulary.py" -v
"""
import pathlib
import sys
import unittest

from rdflib import RDF, Graph

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from kg_mapping import add_celltype, add_is_marker_for  # noqa: E402
from kg_vocabulary import (TPKG, celltype_uri, cl_link, disease_uri, gene_uri, hgnc_link, mondo_link,  # noqa: E402
                           pathway_uri)

B = "http://knowdive.disi.unitn.it/tpkg/"


class TestUris(unittest.TestCase):
    def test_gene(self):
        self.assertEqual(str(gene_uri("HGNC:11998")), B + "gene/HGNC_11998")
        for bad in ("TP53", "HGNC:", "hgnc:11998", "", None):
            self.assertRaises(ValueError, gene_uri, bad)

    def test_pathway(self):
        self.assertEqual(str(pathway_uri("HALLMARK_HYPOXIA")), B + "pathway/HALLMARK_HYPOXIA")
        self.assertRaises(ValueError, pathway_uri, "HYPOXIA")
        self.assertRaises(ValueError, pathway_uri, "HALLMARK_hypoxia")

    def test_disease(self):
        self.assertEqual(str(disease_uri("MONDO:0005350")), B + "disease/MONDO_0005350")
        self.assertRaises(ValueError, disease_uri, "MONDO:5350")

    def test_celltype(self):
        self.assertEqual(str(celltype_uri("B cell", "Male gonad", "Normal")),
                         B + "celltype/B%20cell__Male%20gonad__Normal")
        self.assertIn("CD4%2B%20T%20cell", str(celltype_uri("CD4+ T cell", "Blood", "Normal")))

    def test_celltype_separator_cannot_collide(self):
        a = celltype_uri("x__y", "z", "Normal")
        b = celltype_uri("x", "y__z", "Normal")
        self.assertNotEqual(a, b)
        self.assertNotIn("x__y", str(a))

    def test_celltype_rejects_empty_or_untrimmed(self):
        self.assertRaises(ValueError, celltype_uri, "", "Blood", "Normal")
        self.assertRaises(ValueError, celltype_uri, "B cell ", "Blood", "Normal")

    def test_deterministic(self):
        self.assertEqual(celltype_uri("T cell", "Lung", "Cancer"), celltype_uri("T cell", "Lung", "Cancer"))

    def test_links(self):
        self.assertEqual(str(hgnc_link("HGNC:11998")), "https://www.genenames.org/data/gene-symbol-report/hgnc_id/HGNC:11998")
        self.assertEqual(str(mondo_link("MONDO:0005350")), "http://purl.obolibrary.org/obo/MONDO_0005350")
        self.assertEqual(str(cl_link("CL_0000235")), "http://purl.obolibrary.org/obo/CL_0000235")
        self.assertRaises(ValueError, cl_link, "CL_000054")


class TestMapping(unittest.TestCase):
    ROW = dict(hgncId="HGNC:1", cellName="B cell", tissueClass="Blood", diseaseCategory="Normal")

    def test_marker_two_triples(self):
        for kind, sub in (("reported", TPKG.isReportedMarkerFor), ("predicted", TPKG.isPredictedMarkerFor)):
            g = Graph()
            add_is_marker_for(g, dict(self.ROW, markerKind=kind))
            self.assertEqual({p for _, p, _ in g}, {TPKG.isMarkerFor, sub})

    def test_marker_unknown_kind(self):
        self.assertRaises(ValueError, add_is_marker_for, Graph(), dict(self.ROW, markerKind="Method"))

    def test_celltype_multivalued(self):
        g = Graph()
        s = add_celltype(g, dict(self.ROW, tissueType="Blood|Peripheral blood", cellNameClass="",
                                 cellOntologyId="CL_0000236|CL_0000785"))
        self.assertEqual(len(list(g.objects(s, TPKG.tissueType))), 2)
        self.assertEqual(len(list(g.objects(s, TPKG.cellOntologyId))), 2)
        self.assertIsNone(g.value(s, TPKG.cellNameClass))
        self.assertIn(TPKG.CellType, set(g.objects(s, RDF.type)))


if __name__ == "__main__":
    unittest.main()
