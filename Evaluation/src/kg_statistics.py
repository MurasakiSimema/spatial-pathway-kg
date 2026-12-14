"""Statistics, connectivity and sparsity of the final KG (Phase 5).

Reads the seven KG files built in Phase 4 (`Phase 4 - Entity Definition/kg/kg_*.ttl`) and the
knowledge teleology of Phase 3, and writes `Evaluation/results/kg_statistics.json`.

Only the instance triples are counted (subjects under http://knowdive.disi.unitn.it/tpkg/);
the copy of the teleology inside every file is skipped.

Metrics (course guide, `docs/6_evaluation_metadata.pdf`; choices in `Evaluation/00_decisions.md`):
  - connectivity matrix: (X, X) = data property values of the instances of X,
    (X, Y) = object property values from X to Y;
  - EC(X) = sum of the (X, Y) cells, Y != X, / number of object properties of X;
    PC(X) = (X, X) / number of data properties of X; EC(KG), PC(KG) = sums over the ETypes;
  - ECnorm(X), PCnorm(X) = share of (instance, property) pairs with at least one value (V6);
  - sparsity = empty (instance, data property) cells / all cells (V7);
  - the same metrics on the partial KG after each construction stage (V8).

Run from the repository root:  python Evaluation/src/kg_statistics.py
"""
import csv
import gc
import json
import time
from collections import Counter, defaultdict
from pathlib import Path

from rdflib import Graph, Literal, URIRef
from rdflib.namespace import OWL, RDF, RDFS

ROOT = Path(__file__).resolve().parents[2]
P4 = ROOT / "Phase 4 - Entity Definition"
KG_DIR = P4 / "kg"
GENES_CSV = P4 / "data" / "processed" / "genes.csv"
TELEOLOGY = ROOT / "Phase 3 - Knowledge Definition" / "tpkg_knowledge_teleology.ttl"
OUT = ROOT / "Evaluation" / "results" / "kg_statistics.json"

INST = "http://knowdive.disi.unitn.it/tpkg/"
TPKG = "http://knowdive.disi.unitn.it/etype#"
ETYPES = ["Gene", "Pathway", "CellType", "Disease"]
FILES = ["kg_genes.ttl", "kg_pathways.ttl", "kg_pathway_gene.ttl", "kg_cell_types.ttl",
         "kg_cell_type_gene.ttl", "kg_diseases.ttl", "kg_cell_type_disease.ttl"]
# construction stages (V8): the source that brings each part of the KG
STAGES = [
    ("1. HGNC + MSigDB Hallmark", {"Pathway"}, {"tpkg:participatesIn"}),
    ("2. + CellMarker 3.0", {"CellType"},
     {"tpkg:isMarkerFor", "tpkg:isReportedMarkerFor", "tpkg:isPredictedMarkerFor"}),
    ("3. + MONDO", {"Disease"}, {"tpkg:observedIn"}),
]


def short(term):
    s = str(term)
    for ns, p in ((TPKG, "tpkg:"), (str(RDFS), "rdfs:"), (str(OWL), "owl:"), (str(RDF), "rdf:")):
        if s.startswith(ns):
            return p + s[len(ns):]
    return s


def teleology_schema():
    """Data and object properties per EType, from the domains of the teleology.
    rdfs:label is added to every EType (V5)."""
    g = Graph().parse(TELEOLOGY, format="turtle")
    dps = {x: ["rdfs:label"] for x in ETYPES}
    ops = {x: [] for x in ETYPES}
    for p in g.subjects(RDF.type, OWL.DatatypeProperty):
        dps[short(g.value(p, RDFS.domain)).split(":")[1]].append(short(p))
    for p in g.subjects(RDF.type, OWL.ObjectProperty):
        ops[short(g.value(p, RDFS.domain)).split(":")[1]].append(
            (short(p), short(g.value(p, RDFS.range)).split(":")[1]))
    return {x: sorted(v) for x, v in dps.items()}, {x: sorted(v) for x, v in ops.items()}


def metrics(dps, ops, etype_of, values, members, preds):
    """Metrics on the (partial) KG made of the instances in `members` and the object
    properties in `preds`. values[p][s] = number of values of p on subject s."""
    n_of = Counter(etype_of[s] for s in members)
    matrix = {x: {y: 0 for y in ETYPES} for x in ETYPES}
    filled = defaultdict(dict)
    for x in ETYPES:
        for p in dps[x]:
            subs = [s for s in values.get(p, {}) if s in members and etype_of[s] == x]
            matrix[x][x] += sum(values[p][s] for s in subs)
            filled[x][p] = len(subs)
        for p, y in ops[x]:
            subs = [s for s in values.get(p, {}) if s in members and etype_of[s] == x] \
                if p in preds else []
            matrix[x][y] += sum(values[p][s] for s in subs)
            filled[x][p] = len(subs)
    res = dict(instances={x: n_of[x] for x in ETYPES}, matrix=matrix, filled=filled,
               EC={}, PC={}, ECnorm={}, PCnorm={}, cells={})
    for x in ETYPES:
        if not n_of[x]:
            continue
        n_op, n_dp = len(ops[x]), len(dps[x])
        row = sum(v for y, v in matrix[x].items() if y != x)
        res["EC"][x] = row / n_op if n_op else None
        res["PC"][x] = matrix[x][x] / n_dp
        f_op = sum(filled[x][p] for p, _ in ops[x])
        f_dp = sum(filled[x][p] for p in dps[x])
        res["ECnorm"][x] = f_op / (n_of[x] * n_op) if n_op else None
        res["PCnorm"][x] = f_dp / (n_of[x] * n_dp)
        res["cells"][x] = dict(cells=n_of[x] * n_dp, filled=f_dp, null=n_of[x] * n_dp - f_dp)
    res["EC_KG"] = sum(v for v in res["EC"].values() if v is not None)
    res["PC_KG"] = sum(res["PC"].values())
    cells = sum(c["cells"] for c in res["cells"].values())
    null = sum(c["null"] for c in res["cells"].values())
    res["sparsity"] = dict(cells=cells, null=null, value=null / cells)
    return res


def main():
    t0 = time.time()
    etype_of = {}                          # instance IRI -> EType
    values = defaultdict(Counter)          # predicate -> Counter(subject -> number of values)
    objects = defaultdict(set)             # predicate -> objects that are KG instances
    external = defaultdict(set)            # predicate -> objects outside the KG (IRIs)
    literal = Counter()                    # predicate -> triples with a literal object
    per_file = {}

    for name in FILES:
        g = Graph()
        g.parse(KG_DIR / name, format="turtle")
        n = 0
        for s, p, o in g:
            if not str(s).startswith(INST):
                continue
            n += 1
            ps, ss = short(p), str(s)
            if p == RDF.type:
                etype_of[ss] = str(o)[len(TPKG):]
                continue
            values[ps][ss] += 1
            if isinstance(o, Literal):
                literal[ps] += 1
            elif isinstance(o, URIRef):
                (objects if str(o).startswith(INST) else external)[ps].add(str(o))
        per_file[name] = n
        print(f"{name}: {n} instance triples ({time.time() - t0:.0f} s)", flush=True)
        del g
        gc.collect()

    dps, ops = teleology_schema()
    n_of = Counter(etype_of.values())

    # every predicate used on each EType
    predicates = defaultdict(dict)
    for ps, vals in values.items():
        for x, k in Counter(etype_of[s] for s in vals).items():
            predicates[x][ps] = dict(
                instances=k, triples=sum(v for s, v in vals.items() if etype_of[s] == x),
                objects=("literal" if literal[ps] else
                         ", ".join(sorted({etype_of[o] for o in objects[ps]})) if objects[ps]
                         else "external IRI"),
                distinctObjects=len(objects[ps]) or None)
    undeclared = {x: sorted(set(p) - set(dps[x]) - {q for q, _ in ops[x]})
                  for x, p in predicates.items()}

    # final KG
    all_ops = {p for v in ops.values() for p, _ in v}
    final = metrics(dps, ops, etype_of, values, set(etype_of), all_ops)

    # entities with no link at all (neither outgoing nor incoming object property)
    linked, incoming = set(), defaultdict(set)
    for x in ETYPES:
        for p, y in ops[x]:
            linked |= set(values[p]) | objects[p]
            incoming[y] |= objects[p]
    isolated = Counter(t for s, t in etype_of.items() if s not in linked)

    def degree(p):
        """Values per subject of an object property (subjects with at least one value)."""
        v = sorted(values[p].values())
        return dict(min=v[0], median=v[len(v) // 2], max=v[-1], mean=round(sum(v) / len(v), 2))

    # construction stages (V8)
    with open(GENES_CSV, encoding="utf-8") as f:
        msigdb_genes = {INST + "gene/" + r["hgncId"].replace(":", "_")
                        for r in csv.DictReader(f) if r["inMsigdb"] == "yes"}
    assert msigdb_genes <= set(etype_of), "gene IRIs do not match genes.csv"
    stages, members, preds = [], set(msigdb_genes), set()
    for label, types, new_preds in STAGES:
        members |= {s for s, t in etype_of.items() if t in types}
        if "CellType" in types:
            members |= {s for s, t in etype_of.items() if t == "Gene"}
        preds |= new_preds
        m = metrics(dps, ops, etype_of, values, members, preds)
        stages.append(dict(stage=label, **{k: m[k] for k in (
            "instances", "EC", "PC", "ECnorm", "PCnorm", "EC_KG", "PC_KG", "sparsity")}))

    res = dict(
        instanceTriplesPerFile=per_file,
        instanceTriples=sum(per_file.values()),
        instances={x: n_of[x] for x in ETYPES},
        schema=dict(dataProperties=dps, objectProperties=ops),
        predicatesPerEType=predicates,
        predicatesNotInMatrix=undeclared,
        final=final,
        isolatedInstances={x: isolated[x] for x in ETYPES},
        instancesWithIncomingLink={y: len(v) for y, v in incoming.items()},
        outDegree={p: degree(p) for p in sorted(all_ops)},
        stages=stages,
    )
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(res, indent=2), encoding="utf-8")
    print(f"written {OUT.relative_to(ROOT)} in {time.time() - t0:.0f} s")


if __name__ == "__main__":
    main()
