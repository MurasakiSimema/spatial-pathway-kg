# 1. Statistics of the final KG

*Computed on 2026-12-14 by `src/kg_statistics.py` from the seven KG files of Phase 4
(`Phase 4 - Entity Definition/kg/`, release `kg-v1.0`). Output: `results/kg_statistics.json`.*

Only the instance triples are counted. The teleology (223 triples) is the same in every file
and is described in Phase 3.

## 1.1 Schema

| | Count | Terms |
|---|---|---|
| ETypes | 4 | Gene, Pathway, CellType, Disease |
| Object properties | 5 | `participatesIn`, `isMarkerFor` and its two sub-properties `isReportedMarkerFor`, `isPredictedMarkerFor`, `observedIn` |
| Data properties | 15 + `rdfs:label` | Gene 5, Pathway 2, CellType 6, Disease 2 (Phase 3, `01_knowledge_teleology.md`) |
| Teleology triples | 223 | |

## 1.2 Instances and triples

| EType | Instances | Files |
|---|---|---|
| Gene | 26,893 | `kg_genes.ttl` |
| Pathway | 50 | `kg_pathways.ttl` |
| CellType | 12,460 | `kg_cell_types.ttl` |
| Disease | 517 | `kg_diseases.ttl` |
| Total | 39,920 | |

The 26,893 genes are 4,376 in both sources, 22,510 only in CellMarker and 7 only in
MSigDB Hallmark (`genes.csv`).

| Relation | Triples | Subjects with a value | Objects reached | Values per subject (median / mean / max) |
|---|---|---|---|---|
| `participatesIn` (Gene → Pathway) | 7,321 | 4,383 genes | 50 pathways | 1 / 1.67 / 10 |
| `isMarkerFor` (Gene → CellType) | 873,776 | 26,886 genes | 12,460 cell types | 12 / 32.5 / 1,111 |
| `isReportedMarkerFor` | 101,897 | 14,495 genes | 10,802 cell types | 2 / 7.03 / 614 |
| `isPredictedMarkerFor` | 771,879 | 26,771 genes | 2,771 cell types | 11 / 28.83 / 622 |
| `observedIn` (CellType → Disease) | 10,254 | 5,565 cell types | 517 diseases | 1 / 1.84 / 54 |

| Data property | EType | Triples | Instances with a value |
|---|---|---|---|
| `rdfs:label` | all | 39,920 | all |
| `hgncId`, `approvedSymbol`, `approvedName`, `hgncResolutionMethod` | Gene | 26,893 each | 26,893 |
| `sourceSymbol` | Gene | 31,510 | 26,893 |
| `hallmarkId`, `sourceUrl` | Pathway | 50 each | 50 |
| `cellName`, `tissueClass`, `diseaseCategory`, `cellNameClass` | CellType | 12,460 each | 12,460 |
| `tissueType` | CellType | 16,272 | 12,460 |
| `cellOntologyId` | CellType | 13,110 | 12,296 |
| `mondoId` | Disease | 517 | 517 |
| `sourceDiseaseName` | Disease | 562 | 517 |

Links to external resources (`rdfs:seeAlso`): 26,893 to HGNC, 13,110 to the Cell Ontology, 517 to
MONDO.

| File | Instance triples |
|---|---|
| `kg_genes.ttl` | 219,761 |
| `kg_pathways.ttl` | 200 |
| `kg_pathway_gene.ttl` | 7,321 |
| `kg_cell_types.ttl` | 117,252 |
| `kg_cell_type_gene.ttl` | 1,747,552 |
| `kg_diseases.ttl` | 2,630 |
| `kg_cell_type_disease.ttl` | 10,254 |
| Total | 2,104,970 |

The total is the `dataTriplesTotal` of `kg/kg_build_summary.json` and the number of instance
triples found in GraphDB (Phase 4, `05_graphdb.md`).

## 1.3 Remarks

- No instance is isolated: every gene has at least one pathway or marker link, and every
  pathway, cell type and disease is reached by at least one link.
- The marker links are 83% of the instance triples (1,747,552 with the sub-property triples).
  Most of them are predicted: 771,879 of 873,776 links (88.3%).
- Only 4,383 of the 26,893 genes (16.3%) are in a Hallmark pathway: the 50 Hallmark gene sets
  cover a small part of the genome, while CellMarker brings markers of every kind.
