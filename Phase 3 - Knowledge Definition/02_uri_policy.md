# 2. URI policy and external links

*Status: done on 2026-11-25. All the rules are implemented in one place,
`Phase 4 - Entity Definition/src/kg_vocabulary.py` (decisions K2, K4, K5).*

## 2.1 Namespaces

| Prefix | Namespace | Used for |
|---|---|---|
| `tpkg:` | `http://knowdive.disi.unitn.it/etype#` | classes and properties (L2) |
| — | `http://knowdive.disi.unitn.it/tpkg/` | instances (K4) and the dataset resource |
| `obo:` | `http://purl.obolibrary.org/obo/` | CL and MONDO references |
| — | `https://www.genenames.org/data/gene-symbol-report/hgnc_id/` | HGNC references (K5) |

Terms and instances are kept in two different namespaces, so the schema and the data can be
told apart and the teleology can be loaded without data.

## 2.2 Instance URIs

| EType | Identity key | URI (after `http://knowdive.disi.unitn.it/tpkg/`) | Example |
|---|---|---|---|
| Gene | HGNC ID | `gene/HGNC_<n>` | `gene/HGNC_11998` |
| Pathway | Hallmark identifier | `pathway/<hallmarkId>` | `pathway/HALLMARK_HYPOXIA` |
| CellType | (cellName, tissueClass, diseaseCategory), D5 | `celltype/<cellName>__<tissueClass>__<diseaseCategory>` | `celltype/B%20cell__Male%20gonad__Normal` |
| Disease | MONDO ID | `disease/MONDO_<7 digits>` | `disease/MONDO_0005350` |

Rules:
- **Stable source IDs, never labels.** A Gene URI comes from its HGNC ID, never from its symbol
  (symbols change); a Pathway URI from the Hallmark ID; a Disease URI from its MONDO ID.
  `:` is written as `_` (as in the OBO PURLs), so the URIs need no encoding.
- **Format checked before use.** `HGNC:<digits>`, `HALLMARK_[A-Z0-9_]+`, `MONDO:<7 digits>`,
  `CL_<7 digits>`. A malformed or empty ID raises an error: no URI is ever built from an empty
  segment.
- **CellType key.** The CellType has no source ID (it is context-qualified, D5), so its URI is
  built from its three key fields. Each part is percent-encoded (UTF-8) except ASCII letters,
  digits, `-`, `.` and `~`; `_` is also encoded (`%5F`), so the separator `__` can never appear
  inside a part. The key can be read back from the URI.
- **Only resolved genes.** Only genes resolved to HGNC enter the KG (Phase 2, D21), so no
  separate path for unresolved genes is needed.

**Collision check on the real data** (`validate_knowledge_definition.py`, all keys of the
processed files, two runs):

| EType | Keys | Distinct URIs | Errors | Same URIs on the second run |
|---|---|---|---|---|
| Gene | 26,893 | 26,893 | 0 | yes |
| Pathway | 50 | 50 | 0 | yes |
| CellType | 12,632 | 12,632 | 0 | yes |
| Disease | 517 | 517 | 0 | yes |

The CellType count includes the 172 cell types of `cell_types.csv` that are not in the KG
(`inKg = no`), so that their keys are also checked.

## 2.3 External links

External links are only references (`rdfs:seeAlso`, K2): they are not extra datasets and they
do not state that the local resource and the external one are the same. `owl:sameAs` and
`skos:exactMatch` are not used.

| EType | Link | Built from | Example |
|---|---|---|---|
| Gene | HGNC | `hgncId` | `https://www.genenames.org/data/gene-symbol-report/hgnc_id/HGNC:11998` |
| CellType | Cell Ontology | each `cellOntologyId` | `http://purl.obolibrary.org/obo/CL_0000236` |
| Disease | MONDO | `mondoId` | `http://purl.obolibrary.org/obo/MONDO_0005350` |
| Pathway | — | the MSigDB page is already stored as `tpkg:sourceUrl` | |

A link is built only from an ID that passed its format check. A CellType has as many CL links
as CL IDs (CellMarker can give several); the CL concept is the general cell type, while our
CellType is qualified by context, so the link does not mean identity.

## 2.4 Dataset resource

The KG is described by one resource, `http://knowdive.disi.unitn.it/tpkg/dataset`, typed
`void:Dataset`, with Dublin Core terms (`dcterms:title`, `dcterms:description`,
`dcterms:created`, `dcterms:source`) and VoID statistics (`void:triples`, …) only with their
defined meaning. Its full content is written in Phase 5 (Metadata); the test graph already
has the dataset resource with title, description, date and triple count.
