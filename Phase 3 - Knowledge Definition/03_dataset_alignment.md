# 3. Dataset alignment and test graph

*Status: done on 2026-11-25. Mapping code: `Phase 4 - Entity Definition/src/kg_mapping.py`;
test graph: [`test_graph.ttl`](test_graph.ttl); checks:
[`validation_summary.json`](validation_summary.json).*

The guide asks to align the datasets cleaned and formatted in Phase 2 with the
modelling choices of the teleology. The processed files already use the final language terms
as column names (Phase 2, Stage 2B), so each column maps directly to one property.

## 3.1 Columns → teleology

Multi-valued cells use `|` as separator; each value becomes one triple.

**Entity types**

| File | Column | Property | Notes |
|---|---|---|---|
| `genes.csv` | `hgncId` | URI key, `tpkg:hgncId` | + `rdfs:seeAlso` HGNC link |
| | `approvedSymbol` | `tpkg:approvedSymbol`, `rdfs:label` | |
| | `approvedName` | `tpkg:approvedName` | |
| | `sourceSymbol` | `tpkg:sourceSymbol` | multi-valued |
| | `hgncResolutionMethod` | `tpkg:hgncResolutionMethod` | `approved_symbol` or `prev_or_alias` |
| | `inMsigdb`, `inCellmarker` | — | audit only, not in the KG |
| `pathways.csv` | `hallmarkId` | URI key, `tpkg:hallmarkId` | |
| | `label` | `rdfs:label` | |
| | `sourceUrl` | `tpkg:sourceUrl` (`xsd:anyURI`) | |
| | `genesInSource`, `genesInKg` | — | audit only |
| `cell_types.csv` | `cellName`, `tissueClass`, `diseaseCategory` | URI key, `tpkg:cellName`, `tpkg:tissueClass`, `tpkg:diseaseCategory` | `rdfs:label` = `cellName (tissueClass, diseaseCategory)` |
| | `tissueType` | `tpkg:tissueType` | multi-valued |
| | `cellNameClass` | `tpkg:cellNameClass` | omitted when empty |
| | `cellOntologyId` | `tpkg:cellOntologyId` | multi-valued; + one `rdfs:seeAlso` CL link per ID |
| | `records`, `markerLinks`, `inKg` | — | audit only; rows with `inKg = no` are not in the KG |
| `diseases.csv` | `mondoId` | URI key, `tpkg:mondoId` | + `rdfs:seeAlso` MONDO link |
| | `label` | `rdfs:label` | the MONDO label |
| | `sourceDiseaseName` | `tpkg:sourceDiseaseName` | multi-valued (merged strings) |
| | `cellTypes` | — | audit only |

**Relations**

| File | Columns | Triples |
|---|---|---|
| `pathway_gene.csv` | `hgncId`, `hallmarkId` | Gene `tpkg:participatesIn` Pathway |
| `cell_type_gene.csv` | `hgncId`, cell type key, `markerKind` | Gene `tpkg:isMarkerFor` CellType **and** Gene `tpkg:isReportedMarkerFor` (`reported`) or `tpkg:isPredictedMarkerFor` (`predicted`) CellType |
| `cell_type_disease.csv` | cell type key, `mondoId` | CellType `tpkg:observedIn` Disease |

The other processed files (`gene_symbol_resolution.csv`, `disease_mondo_matching.csv`,
`mondo_merges.csv`, `cell_type_disease_source.csv`, `cellmarker_excluded_cl_ids.csv`) and the
columns `sourceSymbol` of `pathway_gene.csv` and `records` of `cell_type_gene.csv` are audit
tables: they are not mapped to the KG.

## 3.2 Test graph

A small graph built with the same mapping from a fixed sample of the processed files (real
rows, nothing invented). It is **not** the KG (Phase 4): it only shows that the data fit the
teleology and the URI policy.

Sample (chosen by `build_test_graph.py`, deterministic): the first two Hallmark pathways
(ADIPOGENESIS, ALLOGRAFT_REJECTION); among the cell types observed in a Disease and with a
marker gene in those pathways, the first one with a reported link and the first one with only
predicted links; their shared genes (at most 4 per cell type), their Diseases and the links among
these entities.

| Content | Count |
|---|---|
| Gene / Pathway / CellType / Disease | 5 / 2 / 2 / 2 |
| `participatesIn` | 5 |
| `isMarkerFor` (reported / predicted) | 5 (1 / 4) |
| `observedIn` | 2 |
| Triples (with the dataset resource) | 102 |

## 3.3 Checks

`validate_knowledge_definition.py` ran **33 checks, 33 passed** (details in
`validation_summary.json`):

- **Teleology (13):** same terms as the Phase 2 language teleontology and as the LRT; every term
  has label, definition, concept ID, source and `rdfs:isDefinedBy`; ETypes directly under
  `owl:Thing` and pairwise disjoint; one domain and one range per property; the two
  sub-properties of `isMarkerFor`; no restrictions, cardinalities or property characteristics;
  no instances.
- **Test graph (7):** one EType per instance; URIs follow the policy; every triple respects
  domain, range and datatype; every instance has a label; every `isMarkerFor` link has exactly
  one sub-property and every sub-property link has its parent; links have the expected format;
  Gene and Disease URIs agree with their ID property.
- **URI policy on all the processed keys (13):** valid URI for every key, no collisions,
  same URIs on a second run, CellType key readable back from the URI (table in `02_uri_policy.md`).

Unit tests: `src/tests/test_kg_vocabulary.py` (11 tests, URI rules and mapping), all passing;
the Phase 2 tests (`test_hgnc_resolution.py`, `test_mondo_matching.py`) still pass.
