# 2. Coverage of purpose, language and knowledge

*Formulas from the course guide (`docs/6_evaluation_metadata.pdf`); the sets they count are fixed in `00_decisions.md` (V1–V4).*

## 2.1 Purpose definition

How well the datasets fit the purpose, from two sides: how much of what the CQs need is in the
datasets (CQs vs Dataset), and how much of the datasets is used by the CQs (Dataset vs CQs).

### ETypes

- ETypes of the CQs: Gene, Pathway, CellType, Disease (`pf_sheet.csv`).
- ETypes described by the datasets (V1): the same four. MSigDB Hallmark describes pathways and
  their genes, HGNC genes, CellMarker cell types, their marker genes and the diseases they are
  reported in, MONDO diseases. Everything else in the sources (tissues, the evidence of the
  markers, the other HGNC columns) is written as columns of these records, not as entities of
  its own, so it is counted in the property coverage below.

$$Cov_E^{CQ} = \frac{|ETypes_{CQs} \cap ETypes_{Dataset}|}{|ETypes_{CQs}|} = \frac{4}{4} = 1$$

$$Cov_E^{DS} = \frac{|ETypes_{CQs} \cap ETypes_{Dataset}|}{|ETypes_{Dataset}|} = \frac{4}{4} = 1$$

### Properties

The 22 properties of the CQs (17 attributes and 5 relations of `pf_sheet.csv`) and the source
field each one comes from:

| EType | Property | Source field |
|---|---|---|
| Gene | HGNC ID | HGNC `hgnc_id` |
| Gene | approved symbol | HGNC `symbol` |
| Gene | approved name | HGNC `name` |
| Gene | source symbols | GMT gene symbols; CellMarker `symbol` or `marker` |
| Gene | resolution status (`hgncResolutionMethod`) | HGNC `symbol`, `prev_symbol`, `alias_symbol` (which one the source symbol matched) |
| Pathway | Hallmark identifier | GMT field 1 |
| Pathway | label | GMT field 1, without the `HALLMARK_` prefix |
| Pathway | source URL | GMT field 2 |
| CellType | cell name, tissue class, disease category, tissue type, cell name class, Cell Ontology ID | CellMarker `cell_name`, `tissue_class`, `disease_category`, `tissue_type`, `cell_name_class`, `cellontology_id` |
| Disease | MONDO ID, label | MONDO class IRI, `rdfs:label` |
| Disease | source strings | CellMarker `disease` |
| Relation | participates in | GMT: the genes of a gene set |
| Relation | is marker for | CellMarker: `symbol`/`marker` and the cell type of the record |
| Relation | is reported / predicted marker for | CellMarker `marker_source` |
| Relation | observed in | CellMarker `disease`, matched to MONDO (label or exact synonym) |

$$Cov_P^{CQ} = \frac{|Properties_{CQs} \cap Properties_{Dataset}|}{|Properties_{CQs}|} = \frac{22}{22} = 1$$

Dataset vs CQs: the fields of the source files and the ones whose values reach a KG property
(`src/source_fields.py`, output `results/source_fields.json`):

| Source | Fields | Used |
|---|---|---|
| MSigDB Hallmark (GMT) | 3 | 3 |
| HGNC | 53 | 5 (`hgnc_id`, `symbol`, `name`, `prev_symbol`, `alias_symbol`) |
| CellMarker 3.0 | 23 | 10 |
| MONDO | 40 (the class IRI and the 39 properties used on the 36,168 MONDO classes) | 4 (class IRI, `rdfs:label`, `oboInOwl:hasExactSynonym`, `owl:deprecated`) |
| Total | 119 | 22 |

$$Cov_P^{DS} = \frac{|Properties_{CQs} \cap Properties_{Dataset}|}{|Properties_{Dataset}|} = \frac{22}{119} = 0.185$$

The numerator counts source fields, not CQ properties: it is 22 like the CQ properties, but
by chance (one field can feed more than one property, e.g. the GMT gene symbols give both
`participatesIn` and `sourceSymbol`, and one property can come from more than one field, e.g.
`hgncResolutionMethod`). The field-to-property list is in `results/source_fields.json`.

`rdfs:seeAlso` is not in either set: no CQ needs it, and it is built from source fields
(`hgnc_id`, `cellontology_id`, the MONDO IRI) that are already counted as used.

## 2.2 Language definition

How many of the final terms are aligned to the reference language teleontology, i.e. to an
existing concept of the UKC or of a reference ontology (V3; Phase 2, `02_concept_alignment.md`).

| Terms | Final | Aligned | New concepts (`TPKG26-nn`) |
|---|---|---|---|
| ETypes | 4 | 4 | 0 |
| Object properties | 5 | 2 (`participatesIn` RO:0000056, `isMarkerFor` RO:0002607) | 3 |
| Data properties | 16 | 12 | 4 |

$$Cov_{ET}(LTLO) = \frac{|ETerms_{final} \cap LTLO_{ETerms}|}{|ETerms_{final}|} = \frac{4}{4} = 1$$

$$Cov_{OPT}(LTLO) = \frac{|OPTerms_{final} \cap LTLO_{OPTerms}|}{|OPTerms_{final}|} = \frac{2}{5} = 0.4$$

$$Cov_{DPT}(LTLO) = \frac{|DPTerms_{final} \cap LTLO_{DPTerms}|}{|DPTerms_{final}|} = \frac{12}{16} = 0.75$$

The 7 terms without a reference concept are the ones specific to CellMarker or to our
processing: the reported/predicted split of the markers, *observed in*, the HGNC resolution
method, and the three CellMarker groupings (tissue class, disease category, cell name class).
They are defined in our language teleontology with a gloss and a parent concept.

## 2.3 Knowledge definition

How many of the knowledge atoms needed by the purpose (V4) are in the teleology.

| Level | KATOM (`pf_sheet.csv`) | In the teleology |
|---|---|---|
| ETypes | 4 | 4 |
| Object properties | 5 (with the two sub-relations) | 5 |
| Data properties | 17 | 17 (15 data properties; the Pathway and Disease labels are both `rdfs:label`) |

$$Cov_E(KATOM_E) = \frac{|KATOM_E \cap T_E|}{|KATOM_E|} = \frac{4}{4} = 1$$

$$Cov_{OP}(KATOM_{OP}) = \frac{|KATOM_{OP} \cap T_{OP}|}{|KATOM_{OP}|} = \frac{5}{5} = 1$$

$$Cov_{DP}(KATOM_{DP}) = \frac{|KATOM_{DP} \cap T_{DP}|}{|KATOM_{DP}|} = \frac{17}{17} = 1$$

## 2.4 Remarks

- The datasets cover everything the CQs need (CQs vs Dataset = 1 for ETypes and properties), as
  already checked by hand in Phase 1 (`04_input_inspection.md`, 4.5).
- Dataset vs CQs is 1 for the ETypes, since the sources describe only our four kinds of
  entities, but only 0.185 for the properties, because the sources are general resources: most HGNC columns
  (gene groups, Entrez, Ensembl, UniProt...), the CellMarker evidence columns and most MONDO
  annotations (cross-references, definitions, subsets) are not needed by our CQs. The MONDO
  `rdfs:subClassOf` is not used either: this is why CQ3.4 cannot follow the subclasses
  (`04_query_execution.md`).
- The language coverage of the object properties is low (0.4): three of our
  relations describe how CellMarker reports a marker or a cell type, and no reference ontology
  has them.
- The knowledge coverage is 1 at every level: no term was added or removed between Phase 1 and Phase 3.
