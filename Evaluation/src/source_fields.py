"""Fields of the source datasets, for the Dataset vs CQs coverage (Phase 5).

Reads (does not modify) the raw files in `Phase 4 - Entity Definition/data/raw/`:
  - MSigDB Hallmark GMT: 3 fields per line (name, URL, gene symbols);
  - HGNC and CellMarker: the header of the TSV file;
  - MONDO: the properties used on the MONDO classes (direct children of owl:Class whose
    rdf:about is a MONDO IRI), plus the class IRI itself.
Every field is marked as used if its values reach a KG property (USED below, checked against
the Phase 4 scripts). Writes `Evaluation/results/source_fields.json`.

Run from the repository root:  python Evaluation/src/source_fields.py
"""
import json
import xml.etree.ElementTree as ET
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
RAW = ROOT / "Phase 4 - Entity Definition" / "data" / "raw"
OUT = ROOT / "Evaluation" / "results" / "source_fields.json"

RDF_ABOUT = "{http://www.w3.org/1999/02/22-rdf-syntax-ns#}about"
OWL_CLASS = "{http://www.w3.org/2002/07/owl#}Class"
MONDO = "http://purl.obolibrary.org/obo/MONDO_"

# field -> KG property it feeds (Phase 4 scripts: prepare_msigdb, hgnc_resolution,
# prepare_cellmarker, mondo_matching, kg_mapping)
USED = {
    "MSigDB Hallmark": {
        "gene-set name": "tpkg:hallmarkId, rdfs:label",
        "description (URL)": "tpkg:sourceUrl",
        "gene symbols": "tpkg:participatesIn, tpkg:sourceSymbol",
    },
    "HGNC": {
        "hgnc_id": "tpkg:hgncId (and the Gene IRI)",
        "symbol": "tpkg:approvedSymbol, tpkg:hgncResolutionMethod",
        "name": "tpkg:approvedName",
        "prev_symbol": "tpkg:hgncResolutionMethod",
        "alias_symbol": "tpkg:hgncResolutionMethod",
    },
    "CellMarker 3.0": {
        "tissue_class": "tpkg:tissueClass (and the CellType IRI)",
        "tissue_type": "tpkg:tissueType",
        "disease_category": "tpkg:diseaseCategory (and the CellType IRI)",
        "disease": "tpkg:observedIn, tpkg:sourceDiseaseName",
        "cell_name_class": "tpkg:cellNameClass",
        "cell_name": "tpkg:cellName (and the CellType IRI)",
        "cellontology_id": "tpkg:cellOntologyId",
        "marker": "tpkg:isMarkerFor, tpkg:sourceSymbol",
        "symbol": "tpkg:isMarkerFor, tpkg:sourceSymbol",
        "marker_source": "tpkg:isReportedMarkerFor / tpkg:isPredictedMarkerFor",
    },
    "MONDO": {
        "class IRI": "tpkg:mondoId (and the Disease IRI)",
        "rdfs:label": "rdfs:label",
        "oboInOwl:hasExactSynonym": "matching of tpkg:sourceDiseaseName (tpkg:observedIn)",
        "owl:deprecated": "matching (obsolete terms excluded)",
    },
}

PREFIXES = {
    "http://www.w3.org/2000/01/rdf-schema#": "rdfs:",
    "http://www.w3.org/2002/07/owl#": "owl:",
    "http://www.geneontology.org/formats/oboInOwl#": "oboInOwl:",
    "http://purl.obolibrary.org/obo/": "obo:",
    "http://purl.org/dc/terms/": "dcterms:",
    "http://purl.org/dc/elements/1.1/": "dc:",
    "http://www.w3.org/2004/02/skos/core#": "skos:",
    "http://www.w3.org/1999/02/22-rdf-syntax-ns#": "rdf:",
}


def qname(tag):
    ns, local = tag[1:].split("}")
    return PREFIXES.get(ns, ns) + local


def header(path):
    with open(path, encoding="utf-8") as f:
        return f.readline().rstrip("\n").split("\t")


def mondo_properties(path):
    """Properties used on MONDO classes, with the number of classes that use each."""
    used, n_classes, depth = Counter(), 0, 0
    for event, el in ET.iterparse(path, events=("start", "end")):
        if event == "start":
            depth += 1
            continue
        depth -= 1
        if el.tag == OWL_CLASS and depth == 1 and el.get(RDF_ABOUT, "").startswith(MONDO):
            n_classes += 1
            for p in {qname(ch.tag) for ch in el}:
                used[p] += 1
        if depth <= 1:
            el.clear()
    return n_classes, used


def main():
    sources = {
        "MSigDB Hallmark": ["gene-set name", "description (URL)", "gene symbols"],
        "HGNC": header(RAW / "hgnc_complete_set.txt"),
        "CellMarker 3.0": header(RAW / "human_cell_marker.txt"),
    }
    n_classes, props = mondo_properties(RAW / "mondo.owl")
    sources["MONDO"] = ["class IRI"] + sorted(props)
    res = {}
    for src, fields in sources.items():
        used = USED[src]
        missing = [f for f in used if f not in fields]
        assert not missing, (src, missing)
        res[src] = dict(fields=len(fields), used=len(used), usedFields=used,
                        unusedFields=[f for f in fields if f not in used])
    res["MONDO"]["classes"] = n_classes
    res["MONDO"]["classesPerProperty"] = dict(props.most_common())
    res["total"] = dict(fields=sum(v["fields"] for v in res.values() if "fields" in v),
                        used=sum(v["used"] for v in res.values() if "used" in v))
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(res, indent=2), encoding="utf-8")
    for src in sources:
        print(f"{src}: {res[src]['used']} of {res[src]['fields']} fields used")
    print("total:", res["total"])


if __name__ == "__main__":
    main()
