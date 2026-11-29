"""Vocabulary and URI policy of the KG (Phase 3, Knowledge Definition).

The single configuration place for namespaces, instance URIs and external links.
Decisions K1-K6 in "Phase 3 - Knowledge Definition/00_decisions.md"; the rules are
explained in "Phase 3 - Knowledge Definition/02_uri_policy.md".
"""
import re
from urllib.parse import quote

from rdflib import Namespace, URIRef

# Language / knowledge terms (decision L2, Phase 2)
TPKG = Namespace("http://knowdive.disi.unitn.it/etype#")
ONTOLOGY_IRI = URIRef("http://knowdive.disi.unitn.it/etype")

# Instances (decision K4): one path per entity type under one base
DATA_BASE = "http://knowdive.disi.unitn.it/tpkg/"
DATA = Namespace(DATA_BASE)
DATASET_URI = URIRef(DATA_BASE + "dataset")

# External namespaces used only for references (rdfs:seeAlso)
OBO = Namespace("http://purl.obolibrary.org/obo/")
HGNC_LINK_BASE = "https://www.genenames.org/data/gene-symbol-report/hgnc_id/"  # decision K5 (+ full HGNC ID)
VOID = Namespace("http://rdfs.org/ns/void#")

HGNC_ID_RE = re.compile(r"^HGNC:(\d+)$")
HALLMARK_ID_RE = re.compile(r"^HALLMARK_[A-Z0-9_]+$")
MONDO_ID_RE = re.compile(r"^MONDO:(\d{7})$")
CL_ID_RE = re.compile(r"^CL_(\d{7})$")
CELLTYPE_SEP = "__"


def _require(value, regex, what):
    m = regex.match(value or "")
    if not m:
        raise ValueError(f"malformed {what}: {value!r}")
    return m


def gene_uri(hgnc_id):
    """HGNC:11998 -> .../tpkg/gene/HGNC_11998 (never built from a symbol)."""
    m = _require(hgnc_id, HGNC_ID_RE, "HGNC ID")
    return URIRef(f"{DATA_BASE}gene/HGNC_{m.group(1)}")


def pathway_uri(hallmark_id):
    """HALLMARK_HYPOXIA -> .../tpkg/pathway/HALLMARK_HYPOXIA."""
    _require(hallmark_id, HALLMARK_ID_RE, "Hallmark identifier")
    return URIRef(f"{DATA_BASE}pathway/{hallmark_id}")


def disease_uri(mondo_id):
    """MONDO:0005350 -> .../tpkg/disease/MONDO_0005350."""
    m = _require(mondo_id, MONDO_ID_RE, "MONDO ID")
    return URIRef(f"{DATA_BASE}disease/MONDO_{m.group(1)}")


def encode_key_part(s):
    """Percent-encode one part of a composite key.

    Every character except ASCII letters, digits, '-', '.' and '~' is encoded (UTF-8),
    '_' included, so that the separator '__' can never appear inside a part.
    """
    if s is None or s != s.strip() or not s:
        raise ValueError(f"empty or untrimmed key part: {s!r}")
    return quote(s, safe="").replace("_", "%5F")


def celltype_key(cell_name, tissue_class, disease_category):
    """The CellType identity key of D5, as one URI path segment."""
    return CELLTYPE_SEP.join(encode_key_part(p) for p in (cell_name, tissue_class, disease_category))


def celltype_uri(cell_name, tissue_class, disease_category):
    """('B cell', 'Male gonad', 'Normal') -> .../tpkg/celltype/B%20cell__Male%20gonad__Normal."""
    return URIRef(f"{DATA_BASE}celltype/{celltype_key(cell_name, tissue_class, disease_category)}")


def hgnc_link(hgnc_id):
    m = _require(hgnc_id, HGNC_ID_RE, "HGNC ID")
    return URIRef(HGNC_LINK_BASE + m.group(0))


def mondo_link(mondo_id):
    m = _require(mondo_id, MONDO_ID_RE, "MONDO ID")
    return OBO[f"MONDO_{m.group(1)}"]


def cl_link(cl_id):
    """CL IDs are stored as in CellMarker (CL_0000235) and linked to the OBO PURL."""
    _require(cl_id, CL_ID_RE, "Cell Ontology ID")
    return OBO[cl_id]


def celltype_label(cell_name, tissue_class, disease_category):
    """Readable label of a context-qualified CellType, e.g. 'B cell (Male gonad, Normal)'."""
    return f"{cell_name} ({tissue_class}, {disease_category})"
