"""Compare the RDF published by Karma with the KG file built by build_kg.py (Phase 4, E1).

Only the instance triples are compared (subjects under the instance base): the KG files also
contain the teleology (E3), the Karma output does not. Literals are compared as RDF terms, so a
plain literal and an explicit "..."^^xsd:string count as different (the KG uses plain literals).

Karma also writes an rdf:type triple for every node of its model:
- for the nodes of the external links (rdfs:seeAlso), typed owl:Thing: these subjects are not
  under the instance base, so they are only counted ("other triples");
- for the entities joined by a relation file (Gene, Pathway, CellType, Disease): these triples
  are not in the relation file of the KG, so they are checked against the four entity files.

With --sample the Karma output was built on the first rows of the CSV only (cell_type_gene): its
triples must all be in the KG file, but the KG file has more.

Usage:
  python compare_karma.py <karma output .ttl/.nt> <kg file name, e.g. kg_pathways.ttl> [--sample]
Exit code 0 if the Karma output matches the KG file, 1 otherwise.
"""
import sys
from collections import Counter

from rdflib import RDF, Graph

from build_kg import OUT_DIR
from kg_vocabulary import DATA_BASE

ENTITY_FILES = ("kg_genes.ttl", "kg_pathways.ttl", "kg_cell_types.ttl", "kg_diseases.ttl")


def load(path):
    fmt = "nt" if str(path).endswith(".nt") else "turtle"
    return Graph().parse(path, format=fmt)


def instance_triples(g):
    return {t for t in g if str(t[0]).startswith(DATA_BASE)}


def short(term):
    return str(term).rsplit("#", 1)[-1].rsplit("/", 1)[-1]


def main(karma_path, kg_name, sample=False):
    karma_graph = load(karma_path)
    karma = instance_triples(karma_graph)
    other = set(karma_graph) - karma
    kg = instance_triples(load(OUT_DIR / kg_name))
    only_karma, only_kg = karma - kg, kg - karma

    # rdf:type of entities written by Karma in a relation file: allowed if in the entity files
    types = {t for t in only_karma if t[1] == RDF.type}
    if types:
        entities = Graph()
        for name in ENTITY_FILES:
            entities.parse(OUT_DIR / name, format="turtle")
        types &= set(entities)
    only_karma -= types

    print(f"Karma: {len(karma)} instance triples, {len(other)} other triples")
    print(f"KG   : {len(kg)} instance triples" + (" (full file, Karma output is a sample)" if sample else ""))
    print(f"same : {len(karma & kg)}")
    print("predicates in the Karma output (rdf:type excluded):", dict(Counter(short(p) for _, p, _ in karma if p != RDF.type)))
    if types:
        print(f"rdf:type of entities added by Karma (all in the entity files): {len(types)}",
              dict(Counter(short(o) for _, _, o in types)))
    if other:
        print("other triples, by predicate and object:", dict(Counter((short(p), short(o)) for _, p, o in other)))
    diffs = [("only in Karma", only_karma)] + ([] if sample else [("only in KG", only_kg)])
    for name, diff in diffs:
        print(f"{name}: {len(diff)}")
        for t in sorted(diff)[:10]:
            print("  ", " ".join(x.n3() for x in t))
    same = not only_karma and (sample or not only_kg)
    print("RESULT:", "Karma output matches the KG" if same else "different")
    return 0 if same else 1


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if a != "--sample"]
    if len(args) != 2:
        sys.exit(__doc__)
    sys.exit(main(args[0], args[1], sample="--sample" in sys.argv[1:]))
