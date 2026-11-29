"""Dataset alignment (Phase 3, Knowledge Definition): how a row of a processed CSV file becomes
triples of the knowledge teleology. One function per entity type and per relation.

The column -> property table is in "Phase 3 - Knowledge Definition/03_dataset_alignment.md".
Multi-valued columns use '|' as separator (as written by the Phase 2 scripts).
"""
from rdflib import RDF, RDFS, XSD, Literal

from kg_vocabulary import (TPKG, cl_link, celltype_label, celltype_uri, disease_uri, gene_uri,
                           hgnc_link, mondo_link, pathway_uri)


def _values(cell):
    return [v for v in (cell or "").split("|") if v]


def add_gene(g, r):
    """genes.csv: hgncId, approvedSymbol, approvedName, sourceSymbol, hgncResolutionMethod."""
    s = gene_uri(r["hgncId"])
    g.add((s, RDF.type, TPKG.Gene))
    g.add((s, RDFS.label, Literal(r["approvedSymbol"])))
    g.add((s, TPKG.hgncId, Literal(r["hgncId"])))
    g.add((s, TPKG.approvedSymbol, Literal(r["approvedSymbol"])))
    g.add((s, TPKG.approvedName, Literal(r["approvedName"])))
    for v in _values(r["sourceSymbol"]):
        g.add((s, TPKG.sourceSymbol, Literal(v)))
    g.add((s, TPKG.hgncResolutionMethod, Literal(r["hgncResolutionMethod"])))
    g.add((s, RDFS.seeAlso, hgnc_link(r["hgncId"])))
    return s


def add_pathway(g, r):
    """pathways.csv: hallmarkId, label, sourceUrl."""
    s = pathway_uri(r["hallmarkId"])
    g.add((s, RDF.type, TPKG.Pathway))
    g.add((s, RDFS.label, Literal(r["label"])))
    g.add((s, TPKG.hallmarkId, Literal(r["hallmarkId"])))
    if r["sourceUrl"]:
        g.add((s, TPKG.sourceUrl, Literal(r["sourceUrl"], datatype=XSD.anyURI)))
    return s


def add_celltype(g, r):
    """cell_types.csv: cellName, tissueClass, diseaseCategory (key), tissueType, cellNameClass,
    cellOntologyId."""
    key = (r["cellName"], r["tissueClass"], r["diseaseCategory"])
    s = celltype_uri(*key)
    g.add((s, RDF.type, TPKG.CellType))
    g.add((s, RDFS.label, Literal(celltype_label(*key))))
    g.add((s, TPKG.cellName, Literal(r["cellName"])))
    g.add((s, TPKG.tissueClass, Literal(r["tissueClass"])))
    g.add((s, TPKG.diseaseCategory, Literal(r["diseaseCategory"])))
    for v in _values(r["tissueType"]):
        g.add((s, TPKG.tissueType, Literal(v)))
    if r["cellNameClass"]:
        g.add((s, TPKG.cellNameClass, Literal(r["cellNameClass"])))
    for v in _values(r["cellOntologyId"]):
        g.add((s, TPKG.cellOntologyId, Literal(v)))
        g.add((s, RDFS.seeAlso, cl_link(v)))
    return s


def add_disease(g, r):
    """diseases.csv: mondoId, label (MONDO label), sourceDiseaseName."""
    s = disease_uri(r["mondoId"])
    g.add((s, RDF.type, TPKG.Disease))
    g.add((s, RDFS.label, Literal(r["label"])))
    g.add((s, TPKG.mondoId, Literal(r["mondoId"])))
    for v in _values(r["sourceDiseaseName"]):
        g.add((s, TPKG.sourceDiseaseName, Literal(v)))
    g.add((s, RDFS.seeAlso, mondo_link(r["mondoId"])))
    return s


def add_participates_in(g, r):
    """pathway_gene.csv: hgncId, hallmarkId."""
    g.add((gene_uri(r["hgncId"]), TPKG.participatesIn, pathway_uri(r["hallmarkId"])))


SUB_PROPERTY = {"reported": TPKG.isReportedMarkerFor, "predicted": TPKG.isPredictedMarkerFor}


def add_is_marker_for(g, r):
    """cell_type_gene.csv: hgncId, cell type key, markerKind (reported | predicted).
    Two triples: the parent property and exactly one sub-property (materialized)."""
    if r["markerKind"] not in SUB_PROPERTY:
        raise ValueError(f"unknown markerKind: {r['markerKind']!r}")
    gene = gene_uri(r["hgncId"])
    ct = celltype_uri(r["cellName"], r["tissueClass"], r["diseaseCategory"])
    g.add((gene, TPKG.isMarkerFor, ct))
    g.add((gene, SUB_PROPERTY[r["markerKind"]], ct))


def add_observed_in(g, r):
    """cell_type_disease.csv: cell type key, mondoId."""
    ct = celltype_uri(r["cellName"], r["tissueClass"], r["diseaseCategory"])
    g.add((ct, TPKG.observedIn, disease_uri(r["mondoId"])))
