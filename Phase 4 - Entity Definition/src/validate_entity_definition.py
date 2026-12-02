"""Checks of the Knowledge Graph built in Phase 4 (Entity Definition).

Reads the KG files written by build_kg.py and the processed CSV files, and checks:
  - every file: the teleology is included unchanged, the counts are those of its CSV file;
  - entity identification: one instance per row, identifier present, single and unique,
    URI built from the identifier, one EType per instance, a label for every instance;
  - mapping: only the terms of the teleology (plus rdf:type, rdfs:label, rdfs:seeAlso),
    domain / range / datatype respected, the marker sub-properties written with their parent;
  - across files: every link points to an instance of the right EType defined in the entity
    files, no entity without links, the Phase 3 test graph is contained in the KG;
  - the files are the ones described in kg_build_summary.json (SHA-256).

Writes "Phase 4 - Entity Definition/kg/kg_validation_summary.json".
Run from anywhere:  python "Phase 4 - Entity Definition/src/validate_entity_definition.py"
"""
import csv
import json
from collections import Counter, defaultdict

from rdflib import RDF, RDFS, XSD, BNode, Graph, Literal, URIRef
from rdflib.compare import isomorphic
from rdflib.namespace import OWL

from build_kg import OUT_DIR, SUMMARY, TELEOLOGY, out_name, sha256
from common import PROCESSED, ROOT
from kg_vocabulary import DATA_BASE, DATASET_URI, TPKG, celltype_uri, disease_uri, gene_uri, pathway_uri

TEST_GRAPH = ROOT / "Phase 3 - Knowledge Definition" / "test_graph.ttl"
REPORT = OUT_DIR / "kg_validation_summary.json"

results = []


def check(name, ok, detail=""):
    results.append({"check": name, "passed": bool(ok), "detail": detail})
    print(("PASS " if ok else "FAIL ") + name + (f"  [{detail}]" if detail else ""))


def read(name):
    with open(PROCESSED / name, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def key(r):
    return r["cellName"], r["tissueClass"], r["diseaseCategory"]


# ---------------------------------------------------------------- teleology terms
tel = Graph().parse(TELEOLOGY, format="turtle")
classes = set(tel.subjects(RDF.type, OWL.Class))
obj_props = set(tel.subjects(RDF.type, OWL.ObjectProperty))
data_props = set(tel.subjects(RDF.type, OWL.DatatypeProperty))
domain = {p: tel.value(p, RDFS.domain) for p in obj_props | data_props}
rng = {p: tel.value(p, RDFS.range) for p in obj_props | data_props}
allowed_predicates = obj_props | data_props | {RDF.type, RDFS.label, RDFS.seeAlso}

# ---------------------------------------------------------------- expected values from the CSV files
genes, pathways, diseases = read("genes.csv"), read("pathways.csv"), read("diseases.csv")
cts = [r for r in read("cell_types.csv") if r["inKg"] == "yes"]
pg, ctg, ctd = read("pathway_gene.csv"), read("cell_type_gene.csv"), read("cell_type_disease.csv")
kinds = Counter(r["markerKind"] for r in ctg)


# ---------------------------------------------------------------- entity matching (on the processed data)
def shared_values(rows, column):
    c = Counter(v for r in rows for v in r[column].split("|") if v)
    return sum(1 for n in c.values() if n > 1)


check("matching: no source gene symbol is attached to two Genes", shared_values(genes, "sourceSymbol") == 0)
check("matching: no source disease string is attached to two Diseases",
      shared_values(diseases, "sourceDiseaseName") == 0)
check("matching: approved symbols, Pathway labels and Disease labels are unique",
      len({r["approvedSymbol"] for r in genes}) == len(genes)
      and len({r["label"] for r in pathways}) == len(pathways)
      and len({r["label"] for r in diseases}) == len(diseases))
check("matching: no duplicated link rows (pathway-gene, gene-cell type, cell type-disease)",
      len({(r["hallmarkId"], r["hgncId"]) for r in pg}) == len(pg)
      and len({(r["hgncId"],) + key(r) for r in ctg}) == len(ctg)
      and len({key(r) + (r["mondoId"],) for r in ctd}) == len(ctd))

ENTITY_FILES = {  # file -> (EType, rows, identifier property, row -> URI, row -> identifier values)
    "genes.csv": (TPKG.Gene, genes, TPKG.hgncId, lambda r: gene_uri(r["hgncId"]), lambda r: (r["hgncId"],)),
    "pathways.csv": (TPKG.Pathway, pathways, TPKG.hallmarkId, lambda r: pathway_uri(r["hallmarkId"]),
                     lambda r: (r["hallmarkId"],)),
    "cell_types.csv": (TPKG.CellType, cts, None, lambda r: celltype_uri(*key(r)), key),
    "diseases.csv": (TPKG.Disease, diseases, TPKG.mondoId, lambda r: disease_uri(r["mondoId"]),
                     lambda r: (r["mondoId"],)),
}
LINK_FILES = {  # file -> {property: expected count}
    "pathway_gene.csv": {TPKG.participatesIn: len(pg)},
    "cell_type_gene.csv": {TPKG.isMarkerFor: len(ctg), TPKG.isReportedMarkerFor: kinds["reported"],
                           TPKG.isPredictedMarkerFor: kinds["predicted"]},
    "cell_type_disease.csv": {TPKG.observedIn: len(ctd)},
}

# ---------------------------------------------------------------- file integrity
summary = json.loads(SUMMARY.read_text(encoding="utf-8"))
bad = [e["file"] for e in summary["files"]
       if sha256(OUT_DIR / e["file"]) != e["sha256"] or sha256(OUT_DIR / e["gzFile"]) != e["gzSha256"]]
check("files and their .gz copies match the SHA-256 of kg_build_summary.json", not bad, ", ".join(bad))

instances = {}        # URI -> EType, from the entity files
linked = set()        # every instance used by a link
kg_data = set()       # data triples of the small files, for the test-graph check
marker_graph = None

for csv_name in list(ENTITY_FILES) + list(LINK_FILES):
    path = OUT_DIR / out_name(csv_name)
    g = Graph().parse(path, format="turtle")
    print(f"-- {path.name}: {len(g)} triples")
    # instance triples = those whose subject is in the instance namespace; the rest must be
    # exactly the teleology (compared up to blank-node renaming)
    data = [t for t in g if str(t[0]).startswith(DATA_BASE)]
    rest = Graph()
    for t in g:
        if not str(t[0]).startswith(DATA_BASE):
            rest.add(t)
    check(f"{path.name}: besides the instances, the file is exactly the teleology", isomorphic(rest, tel),
          f"{len(rest)} non-instance triples, teleology {len(tel)}")

    preds = {p for _, p, _ in data}
    check(f"{path.name}: only teleology terms, rdf:type, rdfs:label, rdfs:seeAlso",
          preds <= allowed_predicates, ", ".join(sorted(map(str, preds - allowed_predicates))))
    check(f"{path.name}: no blank node in the instance data",
          not any(isinstance(o, BNode) for _, _, o in data))

    # domain / range / datatype of every data triple
    errors = 0
    for s, p, o in data:
        if p in data_props:
            dt = rng[p]
            ok = isinstance(o, Literal) and (o.datatype == dt or (dt == XSD.string and o.datatype is None
                                                                  and o.language is None))
            errors += not ok
        elif p in obj_props:
            errors += not isinstance(o, URIRef)
        elif p in (RDFS.label,):
            errors += not isinstance(o, Literal)
        elif p == RDFS.seeAlso:
            errors += not isinstance(o, URIRef)
    check(f"{path.name}: object values have the right kind and datatype", errors == 0, f"{errors} errors")

    if csv_name in ENTITY_FILES:
        etype, rows, id_prop, uri_of, _ = ENTITY_FILES[csv_name]
        typed = {s for s, p, o in data if p == RDF.type}
        check(f"{path.name}: {len(rows)} rows -> {len(rows)} instances of {etype.n3(g.namespace_manager)}",
              len(typed) == len(rows) and all((s, RDF.type, etype) in g for s in typed),
              f"{len(typed)} instances")
        type_count = Counter(s for s, p, o in data if p == RDF.type)
        check(f"{path.name}: one EType per instance", all(v == 1 for v in type_count.values()))
        expected_uris = {uri_of(r) for r in rows}
        check(f"{path.name}: instance URIs are the ones built from the identifiers (Phase 3 policy)",
              typed == expected_uris, f"{len(typed ^ expected_uris)} differ")
        no_label = [s for s in typed if len(list(g.objects(s, RDFS.label))) != 1]
        check(f"{path.name}: every instance has exactly one rdfs:label", not no_label, f"{len(no_label)} without")
        if id_prop is not None:
            ids = {s: list(g.objects(s, id_prop)) for s in typed}
            single = all(len(v) == 1 for v in ids.values())
            unique = len({v[0] for v in ids.values() if v}) == len(typed)
            check(f"{path.name}: identifier {id_prop.n3(g.namespace_manager)} present once and unique",
                  single and unique)
        else:  # CellType: identifying set (cellName, tissueClass, diseaseCategory)
            sets = {s: tuple(tuple(g.objects(s, p)) for p in (TPKG.cellName, TPKG.tissueClass,
                                                               TPKG.diseaseCategory)) for s in typed}
            single = all(all(len(v) == 1 for v in vs) for vs in sets.values())
            unique = len(set(sets.values())) == len(typed)
            agree = all(celltype_uri(*(str(v[0]) for v in vs)) == s for s, vs in sets.items())
            check(f"{path.name}: identifying set (cellName, tissueClass, diseaseCategory) present once, "
                  f"unique and equal to the URI key", single and unique and agree)
        for s in typed:
            instances[s] = etype
        kg_data.update(data)
    else:
        counts = Counter(p for _, p, _ in data)
        expected = LINK_FILES[csv_name]
        check(f"{path.name}: link counts equal the rows of {csv_name}",
              all(counts[p] == n for p, n in expected.items()) and set(counts) == set(expected),
              ", ".join(f"{p.n3(g.namespace_manager)}={counts[p]}" for p in expected))
        if csv_name == "cell_type_gene.csv":
            parent = {(s, o) for s, p, o in data if p == TPKG.isMarkerFor}
            rep = {(s, o) for s, p, o in data if p == TPKG.isReportedMarkerFor}
            pre = {(s, o) for s, p, o in data if p == TPKG.isPredictedMarkerFor}
            check(f"{path.name}: every isMarkerFor link has exactly one sub-property, and every "
                  f"sub-property link its parent", not (rep & pre) and (rep | pre) == parent)
        # every link points to instances of the domain and range EType
        bad_links = 0
        for s, p, o in data:
            bad_links += instances.get(s) != domain[p] or instances.get(o) != rng[p]
            linked.update((s, o))
        check(f"{path.name}: every link joins instances of its domain and range EType "
              f"defined in the entity files", bad_links == 0, f"{bad_links} bad links")
        if csv_name != "cell_type_gene.csv":
            kg_data.update(data)
        else:
            marker_graph = set(data)
    del g

isolated = Counter(instances[s] for s in instances if s not in linked)
check("no instance without links", not isolated,
      ", ".join(f"{k.n3()}={v}" for k, v in isolated.items()))

test = Graph().parse(TEST_GRAPH, format="turtle")
test_data = {t for t in test if t[0] != DATASET_URI}
missing = test_data - kg_data - marker_graph
check("the Phase 3 test graph (without its dataset resource) is contained in the KG", not missing,
      f"{len(missing)} test triples missing")

totals = defaultdict(int)
for e in summary["files"]:
    totals["dataTriples"] += e["dataTriples"]
report = {
    "teleology": TELEOLOGY.name,
    "instances": {str(k).split("#")[1]: v for k, v in Counter(instances.values()).items()},
    "links": {"participatesIn": len(pg), "isMarkerFor": len(ctg), "isReportedMarkerFor": kinds["reported"],
              "isPredictedMarkerFor": kinds["predicted"], "observedIn": len(ctd)},
    "dataTriples": totals["dataTriples"],
    "checks": len(results), "passed": sum(r["passed"] for r in results),
    "results": results,
}
REPORT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8", newline="\n")
print(f"{report['passed']}/{report['checks']} checks passed; written to {REPORT}")
