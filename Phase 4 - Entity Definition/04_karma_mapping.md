# 4. Entity mapping with Karma

*Done on 2026-12-02 (second step of E1). Karma models: `karma/models/`; files needed to apply
them: `karma/tpkg_knowledge_teleology.owl`, `karma/karma_extra_terms.owl`; check:
`src/compare_karma.py`.*

The KG of `03_entity_mapping.md` is built by our Python scripts. Following E1, the same mapping
was then done in Karma, as in the course practice: one worksheet per processed CSV file, one
R2RML model and one RDF output per worksheet (E2). Every RDF published by Karma was compared
with the KG file built from the same CSV file.

The KG loaded in GraphDB is the Python one (release `kg-v1.0`). The Karma work shows that the
mapping can be rebuilt with the course tool and gives the same instance data.

## 4.1 Setup

- Karma (Web-Karma) v2.5.2. It was first built from source and run in WSL; the final run used
  the Windows package, which contains the same web interface (v2.5.2) on Tomcat. The interface
  was opened in Firefox (see 4.4, iteration 7).
- Ontologies imported (Import → From File → OWL Ontology):
  - `karma/tpkg_knowledge_teleology.owl`: the Phase 3 knowledge teleology, saved as RDF/XML (the
    same 223 triples as `tpkg_knowledge_teleology.ttl`);
  - `karma/karma_extra_terms.owl`: it only declares `rdfs:seeAlso` as an object property. The
    teleology uses `rdfs:seeAlso` for the links to the reference resources (HGNC, MONDO, Cell
    Ontology) but does not declare it, and Karma only offers declared properties when a link is
    added. This file is used only in Karma.
- CSV files imported from `data/processed/` (comma, `"`, header in row 1, UTF-8), all rows,
  except `cell_type_gene.csv`: only the first 10,000 rows, to keep the worksheet light in the
  web interface (the full file has 873,776 rows); the model does not depend on the number of
  rows.
- Every worksheet: Base URI `http://knowdive.disi.unitn.it/tpkg/`.

## 4.2 The mapping in Karma

The processed files are not changed. The URIs follow the rules of `src/kg_vocabulary.py`
(Phase 3, K4) and are built in Karma with PyTransforms (Python 2, Jython), which add a column to
the worksheet. The other columns are mapped with semantic types; literals are plain (no literal
type), except `sourceUrl` (`xsd:anyURI`), as in the KG. Columns not listed get no semantic type.

A value that becomes a link to an external URI (`rdfs:seeAlso`) needs a node of its own in the
Karma model: the column gets the semantic type `uri` of class `owl:Thing` (node `Thing1`) and the
entity node is linked to it with `rdfs:seeAlso`.

| Worksheet | PyTransforms (new column ← code) | Split Values (`\|`) | Semantic types and links |
|---|---|---|---|
| `pathways.csv` | `pathwayUri` ← `.../pathway/` + `hallmarkId` | | `pathwayUri` uri of `Pathway1`; `hallmarkId`, `label` (`rdfs:label`), `sourceUrl` |
| `diseases.csv` | `diseaseUri` ← `.../disease/` + `mondoId` with `:` → `_`; `mondoLink` ← `http://purl.obolibrary.org/obo/` + the same | `sourceDiseaseName` | `diseaseUri` uri of `Disease1`; `mondoId`, `label`, `sourceDiseaseName`; `mondoLink` uri of `Thing1`; `Disease1` `rdfs:seeAlso` `Thing1` |
| `genes.csv` | `geneUri` ← `.../gene/` + `hgncId` with `HGNC:` → `HGNC_`; `hgncLink` ← HGNC report URL + `hgncId`; `geneLabel` ← `approvedSymbol` | `sourceSymbol` | `geneUri` uri of `Gene1`; `hgncId`, `geneLabel` (`rdfs:label`), `approvedSymbol`, `approvedName`, `sourceSymbol`, `hgncResolutionMethod`; `hgncLink` uri of `Thing1`; `Gene1` `rdfs:seeAlso` `Thing1` |
| `cell_types.csv` | `celltypeUri` (see below); `celltypeLabel` ← `cellName (tissueClass, diseaseCategory)`; `clLink` ← `http://purl.obolibrary.org/obo/` + each CL ID | `tissueType`, `cellOntologyId` | `celltypeUri` uri of `CellType1`; `celltypeLabel`, `cellName`, `tissueClass`, `diseaseCategory`, `tissueType`, `cellNameClass`, `cellOntologyId`; `clLink` uri of `Thing1`; `CellType1` `rdfs:seeAlso` `Thing1` |
| `pathway_gene.csv` | `geneUri`, `pathwayUri` (as above) | | `geneUri` uri of `Gene1`, `pathwayUri` uri of `Pathway1`; `Gene1` `participatesIn` `Pathway1` |
| `cell_type_disease.csv` | `celltypeUri`, `diseaseUri` (as above) | | `celltypeUri` uri of `CellType1`, `diseaseUri` uri of `Disease1`; `CellType1` `observedIn` `Disease1` |
| `cell_type_gene.csv` | `geneUri`, `celltypeUri` (as above); `predictedUri`, `reportedUri` (see below) | | `geneUri` uri of `Gene1`; `celltypeUri` uri of `CellType1`; `predictedUri` uri of `CellType2`, `reportedUri` uri of `CellType3` (Duplicate Node); `Gene1` `isMarkerFor` `CellType1`, `isPredictedMarkerFor` `CellType2`, `isReportedMarkerFor` `CellType3` |

`.../` stands for `http://knowdive.disi.unitn.it/tpkg/`. The `geneLabel` column is needed
because a Karma column has one semantic type, and the approved symbol is used twice (label and
`approvedSymbol`).

The CellType URI is the most complex one. The PyTransform repeats `encode_key_part` of
`kg_vocabulary.py` (UTF-8 percent-encoding, with `_` encoded too, so that `__` only separates the
three parts of the identifying set):

```python
import urllib
def enc(s):
    if isinstance(s, unicode):
        s = s.encode("utf-8")
    return urllib.quote(s, safe="~").replace("_", "%5F")
if getValue("inKg") != "yes":
    return ""
return ("http://knowdive.disi.unitn.it/tpkg/celltype/" + enc(getValue("cellName")) + "__"
        + enc(getValue("tissueClass")) + "__" + enc(getValue("diseaseCategory")))
```

The `inKg` test is only in `cell_types.csv`: the rows with `inKg = no` (D22) get an empty URI, and
Karma writes no triple with that subject. The relation files only contain cell types of the KG,
so there the test is not needed.

The marker sub-properties (D17, D18) are mapped with two more columns that keep the CellType URI
only for one marker kind; an empty value gives no link:

```python
return getValue("celltypeUri") if getValue("markerKind") == "reported" else ""   # reportedUri
return getValue("celltypeUri") if getValue("markerKind") == "predicted" else ""  # predictedUri
```

## 4.3 Checks

`compare_karma.py` reads the RDF published by Karma and the KG file of the same CSV, and compares
their instance triples (subjects under `http://knowdive.disi.unitn.it/tpkg/`; the teleology in
the KG files is left out). Literals are compared as RDF terms, so a missing or different literal
type is a difference. It also explains the triples that Karma adds (below).

| Worksheet | Karma instance triples | KG instance triples | Equal | Only in Karma | Only in KG |
|---|---|---|---|---|---|
| `pathways.csv` | 200 | 200 | 200 | 0 | 0 |
| `diseases.csv` | 2,630 | 2,630 | 2,630 | 0 | 0 |
| `genes.csv` | 219,761 | 219,761 | 219,761 | 0 | 0 |
| `cell_types.csv` | 117,252 | 117,252 | 117,252 | 0 | 0 |
| `pathway_gene.csv` | 11,754 | 7,321 | 7,321 | 4,433 `rdf:type` | 0 |
| `cell_type_disease.csv` | 16,336 | 10,254 | 10,254 | 6,082 `rdf:type` | 0 |
| `cell_type_gene.csv` (first 10,000 rows) | 22,764 | 1,747,552 (full file) | 20,000 | 2,764 `rdf:type` | not compared |

So the instance data built by Karma are the same as the Python ones. The differences are only
`rdf:type` triples that Karma writes for every node of its model:

- In the relation files Karma also types the two linked entities (4,383 `Gene` and 50 `Pathway`
  in `pathway_gene`; 5,565 `CellType` and 517 `Disease` in `cell_type_disease`; 172 `Gene` and
  2,592 `CellType` in the sample of `cell_type_gene`). All of them are already in the four entity
  files, so they add nothing to the KG; our relation files only contain the links.
- The `owl:Thing` nodes of the `rdfs:seeAlso` links are typed too: 517 MONDO URIs, 26,893 HGNC
  URIs and 695 Cell Ontology URIs. These subjects are outside the instance base, so they are not
  in the table; our KG does not type external resources. In `cell_types.csv` there are 694
  distinct CL links, but 695 typed CL URIs: the extra one, `CL_0002353`, comes from the only row
  that has it (`Primitive hematopoietic progenitor`, `Undefined`, `Normal`), which has
  `inKg = no`. Karma skips the CellType of that row (empty URI) and its `rdfs:seeAlso` link, but
  still types the node of the other column.
- `cell_type_gene.csv`: on the 10,000 rows Karma writes 10,000 `isMarkerFor`, 734
  `isReportedMarkerFor` and 9,266 `isPredictedMarkerFor` links, the same split as the rows
  (734 reported, 9,266 predicted), and all of them are in the KG file. The RDF of the full file
  was not generated with Karma: the model can be applied to all the rows with Karma's offline
  tool (`OfflineRdfGenerator`, module `karma-offline`), but this was not needed, as the KG
  already has these links and the model is checked on the sample.

## 4.4 Iterations

| # | Worksheet | What happened | Change |
|---|---|---|---|
| 1 | all | Publish RDF failed with "Invalid Url format for context": the graph name had been filled with a prefix and a namespace. | The graph name must be a URL; we used `http://localhost.com/worksheets/<name>`. |
| 2 | `diseases.csv` | `rdfs:seeAlso` could not be chosen for a link: it is not declared in the teleology. | `karma_extra_terms.owl`, which declares it, is imported after the teleology. |
| 3 | `diseases.csv` | `mondoLink` was set as a second `uri` of `Disease1`: no `rdfs:seeAlso` link was written (2,113 of 2,630 triples equal). | `mondoLink` became the `uri` of a separate `owl:Thing` node, linked with `rdfs:seeAlso`. |
| 4 | `pathways.csv` | `sourceUrl` had no literal type: 150 of 200 triples equal. | Literal type `xsd:anyURI` for `sourceUrl`. |
| 5 | all | The link buttons (Add Outgoing Link, Duplicate Node) were missing for some nodes. | They are hidden for the temporary nodes suggested by Karma; the node has to be confirmed first. |
| 6 | all | After reloading the page the worksheets were lost. | The worksheets were rebuilt; a published model can be applied again with Apply R2RML Model. |
| 7 | `genes.csv` | Clicking a class node did not open the dialog, so no link could be added (no request reached the Karma server). In this run the `rdfs:seeAlso` link was added to the history of the model saved by Karma, and the model was applied again with Apply R2RML Model. | The same Karma opened in Firefox works. All seven worksheets were then rebuilt from the start with the Windows package in Firefox, and all links were made in the interface; the models in `karma/models/` come from this final run. |

Iterations 1 to 6 were in the first run (Karma built from source in WSL); the Karma outputs of
`pathways`, `diseases` and `genes` were already equal to the KG at the end of that run.

## 4.5 How to rerun

1. Start Karma and open `http://localhost:8080` in Firefox.
2. Import `karma/tpkg_knowledge_teleology.owl` and then `karma/karma_extra_terms.owl`.
3. Import each CSV file of `data/processed/` (for `cell_type_gene.csv`, 10,000 rows).
4. For each worksheet: Apply R2RML Model → From File → `karma/models/<csv>-model.ttl`, then
   Publish RDF.
5. From `src/`:

```text
python compare_karma.py <published RDF> kg_<name>.ttl
python compare_karma.py <published RDF of cell_type_gene> kg_cell_type_gene.ttl --sample
```

The KG files are the ones of the release `kg-v1.0` (or of `build_kg.py`). The RDF and the reports
published by Karma are not kept in git: they can be generated again from the models.

## 4.6 Use of the LLM

The agent Claude Code was used interactively in this step. It wrote the PyTransforms from the URI
rules of `kg_vocabulary.py`, the setup and the step list we followed, and `compare_karma.py`, and
it checked every RDF we published. When the interface did not behave as expected (iterations 5
and 7) it read the Karma source code to find the reason. In the first run it added the
`rdfs:seeAlso` link of `genes.csv` to the model history (iteration 7); the final models were made
in the Karma interface by us.
