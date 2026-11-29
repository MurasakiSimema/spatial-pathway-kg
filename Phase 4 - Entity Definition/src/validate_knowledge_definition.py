"""Checks of Phase 3 (Knowledge Definition):
1. the knowledge teleology (annotations, hierarchy, domains/ranges, agreement with the LRT and
   with the Phase 2 language teleontology, no restrictions or property characteristics);
2. the test graph against the teleology (types, domains, ranges, datatypes, sub-properties,
   URI and link formats);
3. the URI policy on every key of the processed files (no collisions, deterministic, reversible).

Run from anywhere:  python "Phase 4 - Entity Definition/src/validate_knowledge_definition.py"
Writes "Phase 3 - Knowledge Definition/validation_summary.json". Exit code 0 if no error.
"""
import csv
import json
import pathlib
import re
import sys
from urllib.parse import unquote

from rdflib import OWL, RDF, RDFS, XSD, BNode, Graph, Literal, URIRef
from rdflib.namespace import DCTERMS

from common import PROCESSED
from kg_vocabulary import (CELLTYPE_SEP, DATA_BASE, DATASET_URI, HGNC_LINK_BASE, OBO, ONTOLOGY_IRI,
                           TPKG, celltype_uri, disease_uri, gene_uri, pathway_uri)

ROOT = pathlib.Path(__file__).resolve().parents[2]
P2 = ROOT / "Phase 2 - Language Definition"
P3 = ROOT / "Phase 3 - Knowledge Definition"

checks = []


def check(name, ok, detail=""):
    checks.append({"check": name, "passed": bool(ok), "detail": detail})


# ---------------------------------------------------------------- 1. knowledge teleology
kt = Graph().parse(P3 / "tpkg_knowledge_teleology.ttl", format="turtle")
lt = Graph().parse(P2 / "tpkg_language_teleontology.ttl", format="turtle")
KINDS = {"classes": OWL.Class, "object properties": OWL.ObjectProperty, "data properties": OWL.DatatypeProperty}
terms = {k: set(kt.subjects(RDF.type, v)) for k, v in KINDS.items()}
counts = {k: len(v) for k, v in terms.items()}
counts["triples"] = len(kt)
counts["logical axioms (subClassOf, domain, range, subPropertyOf, disjointness)"] = (
    len(list(kt.triples((None, RDFS.subClassOf, None)))) + len(list(kt.triples((None, RDFS.domain, None))))
    + len(list(kt.triples((None, RDFS.range, None)))) + len(list(kt.triples((None, RDFS.subPropertyOf, None))))
    + len(list(kt.subjects(RDF.type, OWL.AllDisjointClasses))))

check("ontology header", (ONTOLOGY_IRI, RDF.type, OWL.Ontology) in kt)
for k, v in KINDS.items():
    same = terms[k] == set(lt.subjects(RDF.type, v))
    check(f"same {k} as the Phase 2 language teleontology", same,
          f"{counts[k]} in Phase 3, {len(set(lt.subjects(RDF.type, v)))} in Phase 2")

lrt = [r for r in csv.DictReader(open(P2 / "language_resource_table.csv", encoding="utf-8"))
       if r["finally_considered"] == "yes" and r["final_term"].startswith("tpkg:")]
missing = [r["final_term"] for r in lrt if TPKG[r["final_term"][5:]] not in set().union(*terms.values())]
check("every LRT term is in the teleology", not missing, f"{len(lrt)} LRT terms; missing: {missing}")

bad = []
for t in set().union(*terms.values()):
    labels, comments = list(kt.objects(t, RDFS.label)), list(kt.objects(t, RDFS.comment))
    if len(labels) != 1 or labels[0].language != "en":
        bad.append(f"{t}: label")
    if len(comments) != 1:
        bad.append(f"{t}: definition")
    ids = list(kt.objects(t, DCTERMS.identifier))
    if len(ids) != 1 or f"({ids[0]})" not in str(comments[0]):
        bad.append(f"{t}: concept ID")
    if len(list(kt.objects(t, DCTERMS.source))) != 1:
        bad.append(f"{t}: source")
    if (t, RDFS.isDefinedBy, ONTOLOGY_IRI) not in kt:
        bad.append(f"{t}: isDefinedBy")
check("every term has label, definition, concept ID, source and isDefinedBy", not bad, "; ".join(bad))

check("the ETypes are direct subclasses of owl:Thing",
      all(set(kt.objects(c, RDFS.subClassOf)) == {OWL.Thing} for c in terms["classes"]))
disj = list(kt.subjects(RDF.type, OWL.AllDisjointClasses))
members = set()
if len(disj) == 1:
    from rdflib.collection import Collection
    members = set(Collection(kt, kt.value(disj[0], OWL.members)))
check("the four ETypes are pairwise disjoint", members == terms["classes"])
check("Disease has rdfs:seeAlso MONDO:0000001 (K3)", (TPKG.Disease, RDFS.seeAlso, OBO.MONDO_0000001) in kt)

bad = []
for p in terms["object properties"] | terms["data properties"]:
    d, r = list(kt.objects(p, RDFS.domain)), list(kt.objects(p, RDFS.range))
    if len(d) != 1 or d[0] not in terms["classes"]:
        bad.append(f"{p}: domain")
    if p in terms["object properties"] and (len(r) != 1 or r[0] not in terms["classes"]):
        bad.append(f"{p}: range")
    if p in terms["data properties"] and (len(r) != 1 or not str(r[0]).startswith(str(XSD))):
        bad.append(f"{p}: datatype")
check("every property has one domain and one range (class or XML Schema datatype)", not bad, "; ".join(bad))
check("isMarkerFor has exactly the two sub-properties",
      set(kt.subjects(RDFS.subPropertyOf, TPKG.isMarkerFor)) == {TPKG.isReportedMarkerFor, TPKG.isPredictedMarkerFor})

forbidden = [OWL.Restriction, OWL.FunctionalProperty, OWL.InverseFunctionalProperty, OWL.TransitiveProperty,
             OWL.SymmetricProperty, OWL.AsymmetricProperty, OWL.ReflexiveProperty, OWL.IrreflexiveProperty]
found = [str(f) for f in forbidden if any(kt.subjects(RDF.type, f))]
found += [str(p) for p in (OWL.cardinality, OWL.minCardinality, OWL.maxCardinality, OWL.qualifiedCardinality,
                           OWL.someValuesFrom, OWL.allValuesFrom) if any(kt.triples((None, p, None)))]
check("no restrictions, cardinalities or property characteristics (K6)", not found, ", ".join(found))
check("no instances in the teleology",
      not [s for s in kt.subjects(RDF.type, None) if (kt.value(s, RDF.type) in terms["classes"])])

# ---------------------------------------------------------------- 2. test graph
tg = Graph().parse(P3 / "test_graph.ttl", format="turtle")
classes = terms["classes"]
inst = {s: set(tg.objects(s, RDF.type)) & classes for s in tg.subjects(RDF.type, None) if s != DATASET_URI}
check("every instance has exactly one EType", all(len(v) == 1 for v in inst.values()), f"{len(inst)} instances")
typed = {s: next(iter(v)) for s, v in inst.items() if len(v) == 1}

URI_RE = {TPKG.Gene: r"gene/HGNC_\d+", TPKG.Pathway: r"pathway/HALLMARK_[A-Z0-9_]+",
          TPKG.Disease: r"disease/MONDO_\d{7}", TPKG.CellType: r"celltype/[A-Za-z0-9%.~-]+__[A-Za-z0-9%.~-]+__[A-Za-z0-9%.~-]+"}
bad = [str(s) for s, c in typed.items() if not re.fullmatch(re.escape(DATA_BASE) + URI_RE[c], str(s))]
check("instance URIs follow the URI policy", not bad, "; ".join(bad))

allowed = terms["object properties"] | terms["data properties"] | {RDF.type, RDFS.label, RDFS.seeAlso}
meta = {DCTERMS.title, DCTERMS.description, DCTERMS.created, URIRef("http://rdfs.org/ns/void#triples")}
bad = []
for s, p, o in tg:
    if s == DATASET_URI:
        if p not in meta | {RDF.type}:
            bad.append(f"dataset: {p}")
        continue
    if p not in allowed:
        bad.append(f"unknown predicate {p}")
        continue
    if p in terms["object properties"] | terms["data properties"]:
        if typed.get(s) != kt.value(p, RDFS.domain):
            bad.append(f"domain of {p} for {s}")
        rng = kt.value(p, RDFS.range)
        if p in terms["object properties"] and typed.get(o) != rng:
            bad.append(f"range of {p} for {o}")
        if p in terms["data properties"]:
            ok = isinstance(o, Literal) and str(o).strip() == str(o) and str(o) and (
                o.datatype == rng or (rng == XSD.string and o.datatype is None and o.language is None))
            if not ok:
                bad.append(f"datatype of {p}: {o!r}")
    if p == RDFS.label and not (isinstance(o, Literal) and str(o)):
        bad.append(f"empty label {s}")
check("test graph triples respect domains, ranges and datatypes", not bad, "; ".join(bad[:10]))
check("every instance has an rdfs:label", all(tg.value(s, RDFS.label) for s in typed))

mk = set(tg.subject_objects(TPKG.isMarkerFor))
rep, pre = set(tg.subject_objects(TPKG.isReportedMarkerFor)), set(tg.subject_objects(TPKG.isPredictedMarkerFor))
check("every isMarkerFor link has exactly one sub-property, every sub-property link has its parent",
      mk == rep | pre and not (rep & pre), f"{len(mk)} links: {len(rep)} reported, {len(pre)} predicted")

LINK_RE = {TPKG.Gene: re.escape(HGNC_LINK_BASE) + r"HGNC:\d+", TPKG.CellType: re.escape(str(OBO)) + r"CL_\d{7}",
           TPKG.Disease: re.escape(str(OBO)) + r"MONDO_\d{7}"}
bad = [f"{s} -> {o}" for s, o in tg.subject_objects(RDFS.seeAlso)
       if typed.get(s) not in LINK_RE or not re.fullmatch(LINK_RE[typed[s]], str(o))]
check("external links (rdfs:seeAlso) follow the expected formats", not bad, "; ".join(bad))
id_prop = {TPKG.Gene: TPKG.hgncId, TPKG.Disease: TPKG.mondoId}
bad = [str(s) for s, c in typed.items() if c in id_prop and
       str(s).rsplit("/", 1)[1].replace("_", ":", 1) != str(tg.value(s, id_prop[c]))]
check("Gene and Disease URIs agree with their identifier property", not bad, "; ".join(bad))
tcount = {c.split("#")[1]: sum(1 for v in typed.values() if str(v) == c) for c in sorted(map(str, classes))}
tcount.update({p.split("#")[1]: len(list(tg.triples((None, p, None))))
               for p in map(URIRef, (TPKG.participatesIn, TPKG.isMarkerFor, TPKG.isReportedMarkerFor,
                                     TPKG.isPredictedMarkerFor, TPKG.observedIn))})
tcount["triples"] = len(tg)


# ---------------------------------------------------------------- 3. URI policy on the real keys
def read(name):
    return list(csv.DictReader(open(PROCESSED / name, encoding="utf-8")))


uri_stats = {}
for name, f, keys in (
        ("Gene", gene_uri, [(r["hgncId"],) for r in read("genes.csv")]),
        ("Pathway", pathway_uri, [(r["hallmarkId"],) for r in read("pathways.csv")]),
        ("CellType", celltype_uri, [(r["cellName"], r["tissueClass"], r["diseaseCategory"])
                                    for r in read("cell_types.csv")]),
        ("Disease", disease_uri, [(r["mondoId"],) for r in read("diseases.csv")])):
    errors, uris = [], []
    for k in keys:
        try:
            uris.append(f(*k))
        except ValueError as e:
            errors.append(str(e))
    again = [f(*k) for k in keys] if not errors else []
    invalid = [u for u in uris if re.search(r"[^A-Za-z0-9%._~:/-]", str(u))]
    uri_stats[name] = {"keys": len(keys), "distinct keys": len(set(keys)), "uris": len(uris),
                       "distinct uris": len(set(uris)), "errors": len(errors)}
    check(f"{name}: a valid URI for every key", not errors and not invalid, "; ".join(errors[:5] + invalid[:5]))
    check(f"{name}: no collisions (distinct keys -> distinct URIs)", len(set(uris)) == len(set(keys)))
    check(f"{name}: deterministic (same URIs on a second run)", again == uris)
    if name == "CellType":
        back = [tuple(unquote(x) for x in str(u).rsplit("/", 1)[1].split(CELLTYPE_SEP)) for u in uris]
        check("CellType: the key can be read back from the URI", back == keys)

# ---------------------------------------------------------------- summary
summary = {
    "phase": "Phase 3 - Knowledge Definition",
    "knowledge_teleology": {"file": "tpkg_knowledge_teleology.ttl", **counts},
    "test_graph": {"file": "test_graph.ttl", **tcount},
    "uri_policy_on_processed_keys": uri_stats,
    "checks_passed": sum(c["passed"] for c in checks),
    "checks_total": len(checks),
    "checks": checks,
}
(P3 / "validation_summary.json").write_text(json.dumps(summary, indent=2, ensure_ascii=False) + "\n",
                                            encoding="utf-8", newline="\n")
for c in checks:
    print("PASS" if c["passed"] else "FAIL", c["check"], ("- " + c["detail"]) if c["detail"] else "")
print(f"{summary['checks_passed']}/{summary['checks_total']} checks passed")
sys.exit(0 if summary["checks_passed"] == summary["checks_total"] else 1)
