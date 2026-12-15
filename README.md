# Interpretation of Pathways from Spatial Transcriptomics

A purpose-driven Knowledge Graph (KG) designed to support the biological interpretation of spatial transcriptomics analyses by integrating human genes, biological pathways, human cell-type marker annotations, and the diseases in which those cell types are reported.

---

## 🎯 Purpose & Scope

Spatial transcriptomics enables the study of gene expression while preserving information about the spatial organization of tissues. Interpreting spatial patterns is particularly challenging at **tissue frontiers**—boundary zones where different cellular microenvironments meet and distinct cell populations or biological processes overlap.

This project builds an integrated, queryable Knowledge Graph to provide biological context for spatial transcriptomics results by connecting:
- **Human Genes**: Identified and normalized via the official HGNC standard.
- **Biological Pathways**: The 50 well-defined gene sets from the **MSigDB Hallmark** collection.
- **Cell Types**: Human cell-type marker profiles from **CellMarker 3.0**.
- **Diseases**: The diseases in which CellMarker reports each cell type, taken from the **Mondo Disease Ontology (MONDO)**: only the diseases with a reliable MONDO match are included.

> [!NOTE]
> The Knowledge Graph is descriptive and exploratory. It provides biological context and identifies gene overlaps; it does not directly process raw image/coordinate matrices, nor does it infer causal mechanisms or assume pathway activity.

---

## ❓ Competency Questions

The Knowledge Graph is engineered to answer four core competency questions (refined into sub-questions in `Phase 1 - Purpose Definition/03_competency_questions.md`):

1. **CQ1**: Which human genes are associated with each of the 50 MSigDB Hallmark biological pathways?
2. **CQ2**: Which biological pathways contain a given human gene?
3. **CQ3**: Which cell types have marker genes in common with the genes of a selected biological pathway?
4. **CQ4**: Which genes are shared between pathways identified as *activated* and pathways identified as *suppressed* from an upstream spatial transcriptomics analysis?

Sub-question **CQ3.4**, added with the Disease scope, restricts CQ3 to the cell types that CellMarker reports in a given disease (optionally including its MONDO subclasses).

---

## 📚 Core Resources

- **MSigDB Hallmark Gene Sets**: 50 curated biological pathways representing specific, coherent biological states or processes ([MSigDB](https://www.gsea-msigdb.org/gsea/msigdb/)).
- **CellMarker 3.0**: Curated human cell-type markers across tissue and disease contexts ([CellMarker](http://bio-bigdata.hrbmu.edu.cn/CellMarker/)).
- **HGNC (HUGO Gene Nomenclature Committee)**: Authoritative resource for human gene symbols, identifiers, and normalization ([HGNC](https://www.genenames.org/)).
- **MONDO (Mondo Disease Ontology)**: Reference ontology used to identify the diseases reported by CellMarker ([MONDO](http://purl.obolibrary.org/obo/mondo.owl)).

Language resources used to align the terms of the language teleontology (Phase 2):
- **UKC (Universal Knowledge Core)**: the KnowDive lexical resource, the first reference for every term ([UKC](https://ukc.datascientia.eu/)).
- **NCI Thesaurus (NCIt)**, **Experimental Factor Ontology (EFO)**, **Relation Ontology (RO)** and **EDAM**: used only for the names of terms that have no fitting UKC concept; they provide no data to the KG.

The **Cell Ontology (CL)** IDs are kept as reported by CellMarker. The other ontologies named in the proposal (GO, PW, DOID) and UBERON were considered but not adopted as data sources.

---

## 🏗️ Repository Layout (iTelos Methodology)

The project follows the **iTelos** Knowledge Graph engineering methodology developed by the KnowDive / DataScientia group (University of Trento):

```text
spatial-pathway-kg/
├── docs/                                # Course PDF guides (project summary, Phases 1–3, example report)
├── Documentation/                       # Academic report (LaTeX) & KnowDive template
├── Phase 1 - Purpose Definition/        # Purpose, personas & scenarios, CQs, input inspection, concepts, ER model
├── Phase 2 - Language Definition/       # Decisions, language terms, concept alignment, data layer,
│                                        # Language Resource Table (CSV) & language teleontology (Turtle)
├── Phase 3 - Knowledge Definition/      # Decisions, knowledge teleology (Turtle), URI policy,
│                                        # dataset alignment, test graph & validation summary
├── Phase 4 - Entity Definition/         # Decisions, entity matching, entity identification, entity mapping,
│   │                                    # Karma mapping, GraphDB loading
│   ├── data/raw/                        # Raw sources (not committed, see SOURCES.md)
│   ├── data/processed/                  # Filtered and cleaned CSVs produced in Phase 2
│   ├── kg/                              # The KG: one Turtle file per processed CSV (published as
│   │                                    # release assets, not committed) + build & validation summaries
│   ├── karma/                           # Karma R2RML models (one per CSV) and the ontologies they need
│   ├── graphdb/                         # Docker compose for GraphDB, SPARQL queries of the CQs, screenshots
│   └── src/                             # Python scripts (HGNC resolution, dataset preparation,
│                                        # MONDO matching, language and knowledge teleology,
│                                        # URI rules, mapping, test graph, KG build, validation) and tests
├── Evaluation/                          # Quantitative graph metrics & SPARQL CQ validation
├── Metadata/                            # Resource catalog metadata (Excel and CSV tables)
├── .agent/                              # Automated agent skills & helper workflows
├── requirements.txt                     # Python dependencies
└── README.md                            # Project overview and reference guide
```

---

## 📈 Project Status

*Updated on 2026-12-14.*

| Phase | Status |
|---|---|
| 1. Purpose Definition | ✅ Completed |
| 2. Language Definition | ✅ Completed (knowledge layer and data layer) |
| 3. Knowledge Definition | ✅ Completed (knowledge teleology, URI policy, dataset alignment and test graph; 33/33 checks passed) |
| 4. Entity Definition | ✅ Completed (KG built with Python: 7 Turtle files, 2,104,970 instance triples, 62/62 checks passed; same mapping rebuilt in Karma and compared; KG loaded in GraphDB with one SPARQL query per CQ) |
| 5. Evaluation & Metadata | ⬜ Not started |

**Processed data after Phase 2** (`Phase 4 - Entity Definition/data/processed/`):

| Element | Count |
|---|---|
| Gene (HGNC) | 26,893 |
| Pathway (MSigDB Hallmark) | 50 |
| CellType (CellMarker 3.0) | 12,460 |
| Disease (MONDO) | 517 |
| *participates in* (gene → pathway) | 7,321 |
| *is marker for* (gene → cell type) | 873,776 (101,897 reported, 771,879 predicted) |
| *observed in* (cell type → disease) | 10,254 |

### Reproducing the processed data

The raw files are listed in `Phase 4 - Entity Definition/data/raw/SOURCES.md`. With Python and the packages in `requirements.txt`, run from the repository root:

```text
python "Phase 4 - Entity Definition/src/hgnc_resolution.py"
python "Phase 4 - Entity Definition/src/prepare_msigdb.py"
python "Phase 4 - Entity Definition/src/prepare_cellmarker.py"
python "Phase 4 - Entity Definition/src/prepare_genes.py"
python "Phase 4 - Entity Definition/src/mondo_matching.py"
python "Phase 4 - Entity Definition/src/build_language_teleontology.py"
```

### Reproducing the Phase 3 outputs

From the repository root, after the commands above:

```text
python "Phase 4 - Entity Definition/src/build_knowledge_teleology.py"
python "Phase 4 - Entity Definition/src/build_test_graph.py"
python "Phase 4 - Entity Definition/src/validate_knowledge_definition.py"
```

They write `tpkg_knowledge_teleology.ttl`, `test_graph.ttl` and `validation_summary.json` in `Phase 3 - Knowledge Definition/`.

### Building the Knowledge Graph (Phase 4)

```text
python "Phase 4 - Entity Definition/src/build_kg.py"
python "Phase 4 - Entity Definition/src/validate_entity_definition.py"
```

The first command writes the seven KG files (`kg_*.ttl` and their `.ttl.gz` copies) in `Phase 4 - Entity Definition/kg/`, each with the knowledge teleology included; it takes about 2 minutes and 1.4 GB of memory. The files are not in git (the marker file alone is 165 MB): the compressed files are published as assets of the GitHub release [`kg-v1.0`](https://github.com/MurasakiSimema/spatial-pathway-kg/releases/tag/kg-v1.0), and `kg_build_summary.json` keeps their counts and SHA-256.

To use the released files instead of rebuilding them:

```bash
gh release download kg-v1.0 --pattern "kg_*.ttl.gz" --dir "Phase 4 - Entity Definition/kg"
gunzip "Phase 4 - Entity Definition/kg/"*.ttl.gz
sha256sum "Phase 4 - Entity Definition/kg/"*.ttl   # compare with kg_build_summary.json
```

| KG file | Content | Instance triples |
|---|---|---|
| `kg_genes.ttl` | 26,893 Genes | 219,761 |
| `kg_pathways.ttl` | 50 Pathways | 200 |
| `kg_cell_types.ttl` | 12,460 CellTypes | 117,252 |
| `kg_diseases.ttl` | 517 Diseases | 2,630 |
| `kg_pathway_gene.ttl` | *participates in* links | 7,321 |
| `kg_cell_type_gene.ttl` | *is marker for* links + their sub-properties | 1,747,552 |
| `kg_cell_type_disease.ttl` | *observed in* links | 10,254 |

### Karma mapping (Phase 4)

The same mapping is also done in Karma (v2.5.2), one R2RML model per processed CSV in `Phase 4 - Entity Definition/karma/models/` (also published, zipped, as the asset `karma_r2rml_models.zip` of the release `kg-v1.0`). To rebuild the RDF: in Karma import `karma/tpkg_knowledge_teleology.owl` and `karma/karma_extra_terms.owl`, import the CSV, apply its model (Apply R2RML Model) and publish the RDF. The output is compared with the KG file built from the same CSV:

```text
python "Phase 4 - Entity Definition/src/compare_karma.py" <karma output .ttl> kg_pathways.ttl
```

All seven Karma outputs match the KG (`cell_type_gene` on its first 10,000 rows; details in `04_karma_mapping.md`).

### Loading the KG in GraphDB (Phase 4)

GraphDB Free 10.8 runs in Docker (version 11 needs a license file even for the Free edition). With the KG files in `Phase 4 - Entity Definition/kg/`:

```text
cd "Phase 4 - Entity Definition/graphdb"
docker compose up -d
```

Then open the Workbench at http://localhost:7200:
1. Setup → Repositories → Create new repository → GraphDB Repository, ID `tpkg`, default settings.
2. Select `tpkg`, Import → Server files, select the 7 `kg_*.ttl` files (not the `.ttl.gz`), Import.
3. Check the counts with `graphdb/queries/q00_counts.rq` (2,104,970 instance triples).

`graphdb/queries/` has one SPARQL query per competency question; the inputs (pathway, gene, tissue class, disease...) are in an INPUT block at the top of each query. Details and screenshots in `05_graphdb.md`.

The graph metrics and the evaluation of the CQs will be added in Phase 5.
