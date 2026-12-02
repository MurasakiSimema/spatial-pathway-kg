# 2. Entity identification

*Done on 2026-12-02. The URI rules are those of `Phase 3 - Knowledge Definition/02_uri_policy.md`
(K4), implemented in `src/kg_vocabulary.py`; the checks are in
`src/validate_entity_definition.py`.*

The guide asks to identify every entity formally, with an identifier (one property whose value
identifies the entity) or, when there is none, with an identifying set (several properties that
together identify it). Three of our ETypes have an identifier taken from a reference resource;
the CellType has none and is identified by an identifying set.

## 2.1 Identifiers and identifying sets

| EType | Primary | Secondary | URI (after `http://knowdive.disi.unitn.it/tpkg/`) |
|---|---|---|---|
| Gene | HGNC ID (`tpkg:hgncId`, e.g. `HGNC:11998`) | approved symbol (`tpkg:approvedSymbol`) | `gene/HGNC_<n>` |
| Pathway | Hallmark identifier (`tpkg:hallmarkId`, e.g. `HALLMARK_HYPOXIA`) | label (`rdfs:label`) | `pathway/<hallmarkId>` |
| CellType | identifying set (`tpkg:cellName`, `tpkg:tissueClass`, `tpkg:diseaseCategory`) (D5) | — | `celltype/<cellName>__<tissueClass>__<diseaseCategory>` |
| Disease | MONDO ID (`tpkg:mondoId`, e.g. `MONDO:0005350`) | MONDO label (`rdfs:label`) | `disease/MONDO_<7 digits>` |

- The primary identifier is the one the URI is built from. The secondary one is also unique in
  our data (checked), so it can be used to find an entity in a query, but it is not used in the
  URI: symbols and labels can change between releases, the IDs do not.
- CellType. CellMarker gives no ID for a cell type in a context. A Cell Ontology ID is not enough
  (it is missing for 164 CellTypes, and the same CL term appears in many contexts), and
  `cellName` alone is not enough either (e.g. *Macrophage* appears in many tissues). The three
  properties together identify one CellType, and the URI is built from all three, so the key can
  be read back from the URI.
- The identifiers of the reference resources (HGNC, MONDO, Cell Ontology) are kept as
  properties and as `rdfs:seeAlso` links, so the same entity can be found in other datasets that
  use the same identifiers.
- The instance URIs are names in our namespace (as in the course examples); they are not
  served by a web server.

## 2.2 Checks on the KG

`validate_entity_definition.py`, for each of the four entity files:

| Check | Gene | Pathway | CellType | Disease |
|---|---|---|---|---|
| One instance per CSV row | 26,893 | 50 | 12,460 | 517 |
| Identifier (or identifying set) present once per instance and unique | yes | yes | yes | yes |
| URI equal to the one built from the identifier | yes | yes | yes | yes |
| One EType per instance, one `rdfs:label` per instance | yes | yes | yes | yes |

No blank node is used: every instance has a URI.
