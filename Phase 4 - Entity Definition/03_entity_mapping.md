# 3. Entity mapping: the Knowledge Graph

*Done on 2026-12-02 (first step of E1, Python). Script: `src/build_kg.py`; checks:
`src/validate_entity_definition.py`; outputs in `kg/`. The same mapping done in Karma is in
`04_karma_mapping.md`, the loading of this KG in GraphDB in `05_graphdb.md`.*

Entity mapping merges the teleology (knowledge layer) with the values of the datasets (data
layer). The mapping operations are the ones defined and tested in Phase 3: one function per
processed file in `src/kg_mapping.py` (column → property table in
`Phase 3 - Knowledge Definition/03_dataset_alignment.md`) and the URI rules of
`src/kg_vocabulary.py`. In this phase they are run on all the rows instead of on the sample of
the test graph.

## 3.1 Mapping operations

| Processed file | Rows mapped | Mapping | KG file |
|---|---|---|---|
| `genes.csv` | 26,893 | one `tpkg:Gene` per row, URI from `hgncId` | `kg_genes.ttl` |
| `pathways.csv` | 50 | one `tpkg:Pathway` per row, URI from `hallmarkId` | `kg_pathways.ttl` |
| `cell_types.csv` | 12,460 (`inKg = yes`, D22) | one `tpkg:CellType` per row, URI from the identifying set | `kg_cell_types.ttl` |
| `diseases.csv` | 517 | one `tpkg:Disease` per row, URI from `mondoId` | `kg_diseases.ttl` |
| `pathway_gene.csv` | 7,321 | Gene `tpkg:participatesIn` Pathway | `kg_pathway_gene.ttl` |
| `cell_type_gene.csv` | 873,776 | Gene `tpkg:isMarkerFor` CellType + Gene `tpkg:isReportedMarkerFor` or `tpkg:isPredictedMarkerFor` CellType (D17, D18) | `kg_cell_type_gene.ttl` |
| `cell_type_disease.csv` | 10,254 | CellType `tpkg:observedIn` Disease | `kg_cell_type_disease.ttl` |

The relation files only contain the links: their subjects and objects are the instances
defined in the entity files, with the same URIs (the URI is always built from the identifier,
never looked up). Every file also contains the teleology (E3).

## 3.2 Output

| KG file | Triples | of which instance triples | Size | Compressed |
|---|---|---|---|---|
| `kg_genes.ttl` | 219,984 | 219,761 | 10.7 MB | 0.9 MB |
| `kg_pathways.ttl` | 423 | 200 | 28 KB | 5 KB |
| `kg_cell_types.ttl` | 117,475 | 117,252 | 5.4 MB | 0.3 MB |
| `kg_diseases.ttl` | 2,853 | 2,630 | 142 KB | 18 KB |
| `kg_pathway_gene.ttl` | 7,544 | 7,321 | 0.9 MB | 34 KB |
| `kg_cell_type_gene.ttl` | 1,747,775 | 1,747,552 | 165.5 MB | 7.3 MB |
| `kg_cell_type_disease.ttl` | 10,477 | 10,254 | 1.3 MB | 67 KB |
| Total | | 2,104,970 | | |

Each file has the 223 triples of the teleology plus its instance triples. When the seven files
are loaded together the KG has 2,104,970 instance triples plus one copy of the teleology,
2,105,193 triples in total. In GraphDB the explicit triples are 2,105,253: the disjointness
axiom is written with blank nodes, so it is stored once per file (60 extra triples, same meaning;
see `05_graphdb.md`).

The counts and the SHA-256 of every file (plain and compressed) are in
`kg/kg_build_summary.json`, which is in git; the `.ttl` and `.ttl.gz` files are not (E4). The
`.ttl.gz` files are published as assets of the GitHub release `kg-v1.0`
(<https://github.com/MurasakiSimema/spatial-pathway-kg/releases/tag/kg-v1.0>).

## 3.3 Checks

`validate_entity_definition.py` reads back every KG file and compares it with the processed
files: 62 checks, 62 passed (details in `kg/kg_validation_summary.json`).

- Entity matching (4): see `01_entity_matching.md`.
- Files (1): the `.ttl` and `.ttl.gz` files are the ones described in `kg_build_summary.json`.
- Every file (7 × 4): besides the instances, the file is exactly the teleology (compared up to
  blank-node renaming); only the terms of the teleology plus `rdf:type`, `rdfs:label` and
  `rdfs:seeAlso` are used; no blank node in the instance data; every value has the kind and
  datatype required by the teleology (URI for object properties and links, `xsd:string` or
  `xsd:anyURI` literal for data properties).
- Entity files (4 × 5): one instance per row, one EType per instance, URIs equal to the ones
  built from the identifiers, exactly one label, identifier or identifying set present once and
  unique (table in `02_entity_identification.md`).
- Relation files (3 × 2, + 1): link counts equal to the rows of the CSV file (873,776
  `isMarkerFor` = 101,897 reported + 771,879 predicted); every link joins instances of its domain
  and range EType that are defined in the entity files; every `isMarkerFor` link has exactly one
  sub-property and every sub-property link has its parent.
- Whole KG (2): no instance without links; the Phase 3 test graph (without its dataset resource,
  E5) is contained in the KG, so the full build and the tested sample agree.

The build is also deterministic: two runs gave files with the same SHA-256.

Unit tests of the mapping and of the URI rules (`src/tests/test_kg_vocabulary.py`) still pass.

## 3.4 How to rerun

From the repository root, after the Phase 2 and Phase 3 scripts (see the README):

```bash
python "Phase 4 - Entity Definition/src/build_kg.py"
python "Phase 4 - Entity Definition/src/validate_entity_definition.py"
```

Build: about 2 minutes and 1.4 GB of memory, most of it for the marker file.
