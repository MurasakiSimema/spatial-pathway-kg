# 1. Entity matching

*Done on 2026-12-02. The checks of this step are the "matching" checks of
`src/validate_entity_definition.py` (results in `kg/kg_validation_summary.json`).*

The guide describes entity matching as the problem of an entity that is described in different
datasets with different properties (schema layer) or with different values for the same
property (data layer). Because the previous phases followed the middle-out approach, most of
this work was already done in Phase 2, when the datasets were cleaned and aligned to the
teleontology. In this phase we list where the same entity appears more than once, how each
case was solved, and we check that no conflict is left in the processed files.

## 1.1 Where the same entity appears more than once

| EType | Sources | How the representations are matched | Done in |
|---|---|---|---|
| Gene | MSigDB Hallmark (symbols in the GMT file) and CellMarker 3.0 (`symbol` or `marker`) | Both are resolved to one HGNC ID; HGNC is the reference for gene identity | Phase 2, `hgnc_resolution.py` (D19–D21) |
| Disease | CellMarker 3.0 (`disease` strings, several spellings of the same disease) | Each string is matched to one MONDO term; strings reaching the same term become one Disease | Phase 2, `mondo_matching.py` (D9, D13–D15, D24–D26) |
| CellType | CellMarker 3.0 only, but many records for the same cell type in the same context | Records with the same (`cellName`, `tissueClass`, `diseaseCategory`) become one CellType | Phase 1–2 (D5, D3) |
| Pathway | MSigDB Hallmark only, one line per gene set | Nothing to match | — |

Numbers (from `Phase 2 - Language Definition/03_data_layer.md`):

| | Count |
|---|---|
| Genes in both MSigDB and CellMarker (same HGNC ID) | 4,376 |
| Genes only in MSigDB / only in CellMarker | 7 / 22,510 |
| Genes with more than one source spelling | 4,271 |
| Diseases reached by more than one CellMarker string | 37 (listed in `mondo_merges.csv`) |
| Distinct CellMarker records merged into the 12,460 CellTypes of the KG | 1,552,657 |

## 1.2 Schema layer

The same kind of information had different column names in the sources (e.g. `cell_name`,
`cellontology_id`, `disease`). In Phase 2 every kept column was renamed to the term of the
teleontology (`cellName`, `cellOntologyId`, `sourceDiseaseName`, …), so every column of the
processed files maps to exactly one property (table in
`Phase 3 - Knowledge Definition/03_dataset_alignment.md`). No column needed a new mapping in this
phase.

## 1.3 Data layer: conflicting values

The guide suggests solving conflicts with provenance metadata (who made the data) and with the
purpose. We used the authority of each reference resource:

| Conflict | Solution | Kept from the sources |
|---|---|---|
| Same gene written in different ways (case, previous or alias symbols, mouse-style capitalization) | The approved symbol and name come from HGNC, the authority for human gene symbols | all spellings in `tpkg:sourceSymbol`; resolution method in `tpkg:hgncResolutionMethod` (D20); `gene_id` conflicts flagged in the audit table (D19) |
| Same disease written in different ways (`Gastric cancer`, `Stomach cancer`, …) | The label comes from MONDO; merges reviewed by hand, 3 rejected (D25) | all strings in `tpkg:sourceDiseaseName` (D11) |
| Same cell type with several tissue types or CL IDs | Both kept as multi-valued properties, no value is chosen | `tpkg:tissueType`, `tpkg:cellOntologyId` |
| Same gene–cell type link with both reported and predicted records | Written as reported (D17) | — |
| Exact duplicate records | Collapsed (D3) | count in the Phase 2 report |

## 1.4 Checks

On the processed files (all passed, see `kg_validation_summary.json`):

- no source gene symbol is attached to two Genes;
- no source disease string is attached to two Diseases;
- approved symbols, Pathway labels and Disease labels are unique;
- no link is written twice (pathway–gene, gene–cell type, cell type–disease).

So every entity of the KG has a single representation and there is nothing left to merge.
No Phase 1–3 deliverable had to change.
