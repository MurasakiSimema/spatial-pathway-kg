---
name: write-documentation
description: >-
  Guides the agent in writing the complete DataScientia/iTelos academic report and technical
  documentation for the Spatial Transcriptomics Knowledge Graph project using the LaTeX
  template in Documentation/ (knowdive-files/ and section/S1-S9, secA-Appendix, secB-Appendix).
  Use this skill whenever the user asks to write, draft, complete, review, or compile the
  KG project documentation, academic report, or handover report based on the project instructions,
  Template_KG2026_report-pdf.pdf, and project phase deliverables.
---

# Write Documentation — Spatial Transcriptomics Knowledge Graph

This skill provides the end-to-end runbook, guidelines, and automated verification tools to write the complete academic and technical project report for the **Spatial Transcriptomics Knowledge Graph** project.

The documentation follows the **iTelos methodology** developed by the KnowDive / DataScientia group (University of Trento) and must strictly comply with:
1. The **DataScientia KG Report Template** specification defined in [Template_KG2026_report-pdf.pdf](../../../Documentation/Template_KG2026_report-pdf.pdf).
2. The project scope, technical rules, and scientific boundaries established in the project instructions.
3. The LaTeX document structure in [Documentation/knowdive-files/main.tex](../../../Documentation/knowdive-files/main.tex) and [Documentation/section/](../../../Documentation/section/).

**Example report.** [docs/5_example.pdf](../../../docs/5_example.pdf) is a report from the previous year (KG 2025, *Territory and Health Facilities*), written on the 2025 version of the template. Use it as a reference for **structure, level of detail and tone** (one subsection per activity, a table for every "how many initially / finally" question, an explicit reason for every change). Do **not** take content, values, namespaces, tools or metric definitions from it. Where it differs from the 2026 template, the 2026 template wins:
- the 2025 example closes each phase with a "Report" subsection; the 2026 template calls it **Qualitative Evaluation** and adds the LLM remarks and the pointer to Appendix A;
- the 2025 example has no Appendix A (LLM questionnaire); the 2026 template requires it;
- the 2025 example splits Information Gathering only into knowledge/data layer; the 2026 template first splits it into **KG/KnowDive** and **External** sources, each with a knowledge layer and a data layer.

---

## Ground Rules (read first)

1. **One phase at a time.** The project is built one iTelos phase at a time (the project instructions, Sections 1 and 12). Document only the phase(s) the user names, and only once that phase's deliverables exist in the repository. Do not draft sections for phases that have not been carried out yet.

   | Completed phase | Sections to write |
   |---|---|
   | Phase 1 — Purpose Definition | `S2.tex`, `S3.tex` (and `S1.tex` the first time) |
   | Phase 2 — Language Definition | `S4.tex` |
   | Phase 3 — Knowledge Definition | `S5.tex` |
   | Phase 4 — Entity Definition | `S6.tex` |
   | Phase 5 — Evaluation & Metadata | `S7.tex`, `S8.tex` |
   | Phase 6 — Wrap-up | `S9.tex`, `secB-Appendix.tex`, abstract in `main.tex` |

   `secA-Appendix.tex` is updated for a phase only with answers the user gives (see rule 3).
2. **Evidence only.** Every number, count, version, date, file name, identifier, namespace, and test outcome must come from a file in the repository (phase folders, `Evaluation/`, `Metadata/`, `TECHNICAL_HANDOVER.md`) or from the user. If a value is missing, write a visible `\textbf{TODO: ...}` marker and report it; never fill in a plausible-looking value. The example values in `references/` (table rows, URIs, versions, personas) are illustrations of format, not project facts.
3. **Appendix A is the user's answer.** The LLM-usage questionnaire describes how the authors used LLMs. Ask the user for each rating; do not choose ratings yourself. `references/appendix_a_guide.md` only explains the scale and the layout.
4. **Write each section by hand from the evidence.** There is no draft generator: section prose is written from the phase deliverables, never from prewritten text.

---

## Quick Reference to Skill Resources

- **Section-by-Section Template Guide**: [report_structure.md](./references/report_structure.md) — Detailed requirements, required subsections, and LaTeX tables for Sections 1–9, Appendix A, and Appendix B.
- **iTelos Methodology Mapping**: [itelos_methodology.md](./references/itelos_methodology.md) — How project repository phases (`Phase 1` to `Phase 4`, `Evaluation`, `Metadata`) map to report sections.
- **Scientific Boundaries & Phrasing Cautions**: [scientific_guidelines.md](./references/scientific_guidelines.md) — Mandatory terminology, negative constraints, and phrasing dos and don'ts from the project instructions.
- **LaTeX Conventions & Compilation**: [latex_conventions.md](./references/latex_conventions.md) — Style guide for `knowdive.cls`, Arial fonts, tables, listings, citations, and XeLaTeX compilation.
- **Appendix A Questionnaire Rubric**: [appendix_a_guide.md](./references/appendix_a_guide.md) — Scoring guide for the Common Frequency Scale (CFS) across all 6 phases.
- **Helper Scripts**:
  - [compile_report.py](./scripts/compile_report.py) — Automates the multi-pass XeLaTeX + BibTeX build pipeline with environment path resolution.
  - [validate_documentation.py](./scripts/validate_documentation.py) — Audits LaTeX files for unreplaced placeholders, missing tables, forbidden claims, and incomplete survey answers.
  - [check_compilation.py](./scripts/check_compilation.py) — Checks LaTeX syntax, citation keys, and environment balancing.

---

## End-to-End Documentation Runbook

The stages below describe the full report. In practice, run Stage 1 (evidence) and then only the stage(s) covering the sections of the phase being documented (Ground Rule 1), followed by Stage 6 (audit) on the files you changed.

```mermaid
flowchart TD
    S1[Stage 1: Evidence Gathering & Discovery] --> S2[Stage 2: Master Document Setup main.tex]
    S2 --> S3[Stage 3: Draft Narrative Sections S1-S6]
    S3 --> S4[Stage 4: Evaluation & Metadata S7-S8]
    S4 --> S5[Stage 5: Open Issues S9 & Appendices A & B]
    S5 --> S6[Stage 6: Scientific Audit & Validation]
```

### Stage 1: Evidence Gathering & Discovery

Before writing any text, inspect the actual artifacts produced in the project repository:
1. **Inputs & Identifiers**: Take the versions of MSigDB Hallmark (GMT), CellMarker (human markers), and HGNC (`hgnc_complete_set.txt`) from the Phase 1 input inspection summary or the technical handover. If a version is not recorded there, mark it TODO.
2. **Phase Deliverables**:
   - `Phase 1 - Purpose Definition`: Informal purpose, scenarios, personas, competency questions (CQs), informal eTypes/properties, ER diagram.
   - `Phase 2 - Language Definition`: user decisions (chosen LTLO, prefixes), Language Resource Table (`language_resource_table.csv`), language teleontology OWL file, data-quality summary per dataset.
   - `Phase 3 - Knowledge Definition`: Ontology fragments/atoms, Knowledge Teleontology alignment, data shape alignment.
   - `Phase 4 - Entity Definition`: Single-dataset and multi-dataset Karma/RDFLib mappings, deterministic URI policy, resolution audit (`gene_symbol_resolution.csv`).
   - `Evaluation`: decisions V1–V8 (`00_decisions.md`), KG statistics (`01_kg_statistics.md`), coverage (`02_coverage.md`), connectivity, sparsity and construction stages (`03_data_layer.md`), execution of the 12 CQs (`04_query_execution.md`); the values come from `results/kg_statistics.json` and `results/source_fields.json`, written by `src/kg_statistics.py` and `src/source_fields.py`.
   - `Metadata`: resource catalog metadata tables (`.xlsx` and `.csv`: project, language, knowledge teleology, KG, source datasets).
3. Take the evaluation values from the Markdown files and the JSON results of `Evaluation/`; do not recompute them in the report.

### Stage 2: Master Document Setup (`main.tex`)

Edit [Documentation/knowdive-files/main.tex](../../../Documentation/knowdive-files/main.tex):
1. **Title**: Set to a formal descriptive title, e.g.:
   `\title{Spatial Transcriptomics Knowledge Graph: iTelos Purpose-Driven Knowledge Graph Report}`
2. **Authors & Reference Persons**: Fill in the author names in `\author{...}`.
3. **Document Identifier / Date**: Update `\docdata{\today}` or the designated release date.
4. **Revision History**: Add one `\revision{...}` row per completed phase (as in the example report: "Phase 1 Completed", "Phase 2 Completed", ...), with the date and authors given by the user.
5. **Abstract**: Write a self-contained 200–250 word abstract summarizing:
   - Motivation: Providing biological context (pathways, marker genes, cell types) for interpreting spatial transcriptomics data.
   - Methodology: The iTelos methodology (stratified approach: language, knowledge, data layers).
   - Scope: Four entity types (`Gene`, `Pathway`, `CellType`, `Disease`), three biological object properties (`participates_in`, `is_marker_for`, `observed_in`).
   - Key Results: HGNC-grounded normalization, coverage of the purpose, CQs answered by SPARQL queries, and connectivity and sparsity of the KG (values from `Evaluation/`).

### Stage 3: Draft Narrative Sections (`S1.tex` to `S6.tex`)

Replace the template guidelines in [Documentation/section/](../../../Documentation/section/) with comprehensive technical prose:

#### Section 1: Introduction (`S1.tex`)
- Present the principle of reusability in heterogeneity-aware KGs.
- Introduce the stratified approach of the iTelos methodology.
- Reference the key foundation literature using the provided BibTeX keys in `KnowDivePubs.bib`:
  - `\cite{p3}`: iTelos Purpose-Driven KG Generation
  - `\cite{p1}`: Stratified Data Integration
  - `\cite{p2}`: Popularity-Driven Data Integration
  - `\cite{p4}`: Language and Knowledge Representation (Bagchi 2025)
  - `\cite{p5}`: About Me and You - iTelos (Bocca 2025)
  - `\cite{p6}`: Representation Heterogeneity
- Provide the structured document roadmap.

#### Section 2: Project Design (`S2.tex`)
- **Domain of Interest (DoI)**:
  - Space boundaries: Molecular biology of *Homo sapiens* (human transcriptomics). Explicitly state that the KG provides biological context without directly analyzing raw 2D/3D spatial coordinates, histology images, or spatial spot grids.
  - Time boundaries: Contemporary post-genomic molecular biology, bounded by the releases of HGNC, MSigDB Hallmark, and CellMarker actually used (versions from the input inspection, not assumed from file names).
- **General Purpose**:
  - The informal natural-language purpose expressed by domain scientists: integrating human genes, hallmark functional pathways, and curated cell-type markers to support interpretation of spatial transcriptomics spot clusters and tissue frontiers.

#### Section 3: Purpose Definition (`S3.tex`)
- **Purpose Formalization**:
  - *Scenarios*: Usage scenarios (e.g., spot-cluster pathway contextualization, cell-type boundary marker overlap, dual-pathway state comparisons).
  - *Personas*: The personas defined in `Phase 1 - Purpose Definition/` (illustrative user profiles, e.g. a translational cancer biologist or a spatial genomics bioinformatician).
  - *Competency Questions (CQs)*: Report every CQ and sub-CQ exactly as in `03_competency_questions.md`, in a table that links each CQ to its persona(s) and scenario(s).
  - *Informal Labels & Popularity Categories*: Report the Core / Common / Contextual classification of eTypes and properties exactly as recorded in `pf_sheet.csv` and `05_concept_identification.md` (do not reclassify).
  - *ER Model Definition*: Describe the Purpose ER Model and its attributes (no cardinalities, user preference). Include an ER diagram figure or structural description.
- **Information Gathering** (structure required by the 2026 template):
  - *KG/KnowDive Data Sources*: already available, quality KG/KnowDive resources. Knowledge layer and data layer, each with: sources description, resources collection, classification over Common / Core / Contextual. If none were used, say so explicitly for both layers.
  - *External Data Sources*: informal, heterogeneous resources. Knowledge layer (external ontologies/vocabularies considered, e.g. Cell Ontology) and data layer (MSigDB Hallmark GMT, CellMarker 3.0 TSV, HGNC `hgnc_complete_set.txt`), each with: sources description, collection, classification over Common / Core / Contextual.
  - For each data-layer source, describe the key columns actually used, as the example report does (name, type, meaning), with the counts from `04_input_inspection.md`.
- **Qualitative Evaluation**:
  - Include the required evaluation tables: Scenarios (initial vs final), Personas (initial vs final), CQs (initial vs final), Dataset Transformations, and Remarks on LLM Usage. For every element that changed or was discarded, state old version, new version (if any) and the reason, as the example report does for its CQs.

#### Section 4: Language Definition (`S4.tex`)
Guide: `docs/2_language_definition.pdf` (worked examples: Oncovirus KG'25, slides 44–49; Territory KG, slides 51–57; the 2025 example report `docs/5_example.pdf` is the Territory one).
- **Knowledge Layer**:
  - *Fixing Language Terms*: Finalize terms for eTypes, object properties, and data properties; report renames, merges, removals and additions with their reason, as recorded in the Language Resource Table.
  - *Language Teleontology Alignment*: Say which LTLO was chosen and how the search was done, as recorded in `Phase 2 - Language Definition/00_decisions.md` (e.g. UKC first, then OBO/BioPortal ontologies, then a custom ID). Never write that concept lookups were done by an AI or autonomously; LLM use is reported only in the LLM remarks and Appendix A, as the user states it. Per EType, follow the example report: "Alignment: ..." (concept ID / IRI, or "New class" with its parent) and "Attribute mapping: ..." (each data property → aligned concept or "new data property"). Explain why alignment failed where it did.
  - Include the Language Resource Table (ConceptID, Word-en, Gloss-en; the Oncovirus example colours ETypes, attributes and relations differently) and a figure of the language teleontology hierarchy (Protégé screenshot supplied by the user, or a TikZ figure).
- **Data Layer**:
  - Describe only the operations actually performed, as recorded in the Phase 2 data-quality summary: per dataset, source file(s), script used, filtering (columns kept/removed), cleaning and formatting (renamed columns, value formats, missing values), with counts. Do not list operations from memory.
- **Qualitative Evaluation**:
  - Include tables for eTypes term alignment, object property alignment, data property alignment, teleontology enrichment, backtracking notes, and LLM remarks.
  - For each of eTypes, object properties and data properties, first give the three counts the template asks for (initially considered / finally considered / aligned to the teleontology), then the per-term table (term, initially?, finally?, alignment or "new").
  - Describe the data-layer work one dataset at a time: source file(s), script used, and the operations applied.

#### Section 5: Knowledge Definition (`S5.tex`)
- **Knowledge Layer**:
  - *Teleology Definition*: Compose ontology fragments/atoms (Gene, Pathway, CellType, Disease).
  - *Knowledge Teleontology Alignment*: Subclass/subproperty alignment against foundational knowledge teleontology.
- **Data Layer**:
  - Structuring dataset shape to mirror knowledge schema (domain/range constraints, URI formatting).
- **Qualitative Evaluation**:
  - Include tables for eTypes composition/alignment, object properties alignment, data properties alignment, enrichment, backtracking, and LLM remarks.

#### Section 6: Entity Definition (`S6.tex`)
- **Entity Identification & Data Mapping**:
  - *Single Dataset Mapping*: Mapping MSigDB Hallmark, CellMarker, and HGNC records.
  - *Multi-Dataset Composition*: Integrating datasets into the teleontology; resolving shared genes strictly via HGNC IDs.
  - *Karma / Ingestion Pipeline*: Generation of RDF Turtle (`.ttl`), URI minting policies (HGNC ID for resolved genes, local path for unresolved genes, Hallmark IDs, Cell Ontology CL IDs, preserved context literals).
- **Qualitative Evaluation**:
  - Initial vs final entities table, Karma/pipeline iteration table, difficulties actually encountered (from the handover/phase notes), backtracking notes, and LLM remarks.

---

### Stage 4: Evaluation & Metadata (`S7.tex` and `S8.tex`)

#### Section 7: Evaluation (`S7.tex`)
The metrics follow the course guide (`docs/6_evaluation_metadata.pdf`); the sets they count are fixed by the decisions V1–V8 in `Evaluation/00_decisions.md`, given as a table at the start of the section.
1. **Final KG Statistics**: instance triples, instances per EType (`Gene`, `Pathway`, `CellType`, `Disease`), links per relation (`participatesIn`, `isMarkerFor` and its two sub-properties, `observedIn`), external `rdfs:seeAlso` links, shared genes, HGNC resolution of the source symbols (from `01_kg_statistics.md`).
2. **Knowledge Layer Evaluation**: structural consistency (the Phase 3 and Phase 4 checks), then the coverage metrics of the guide with their formulas: purpose coverage ($Cov_E^{CQ}$, $Cov_E^{DS}$, $Cov_P^{CQ}$, $Cov_P^{DS}$), language coverage against the reference language teleontology ($Cov_{ET}$, $Cov_{OPT}$, $Cov_{DPT}$), knowledge coverage of the knowledge atoms (from `02_coverage.md`).
3. **Data Layer Evaluation** (from `03_data_layer.md`):
   - Connectivity matrix (diagonal: data property values; off-diagonal: object property values), $EC(X)$, $PC(X)$, $EC(KG)$, $PC(KG)$ as in the guide, and their normalized values (V6).
   - Sparsity: empty cells over all (instance, data property) cells.
   - Connectivity during construction, stage by stage (V8).
4. **Query Execution** (from `04_query_execution.md`): every CQ and sub-CQ with its example input and result in GraphDB, the share of CQs written as SPARQL and fully answered, the checks of answers against the sources, and the limits.
5. **Qualitative Evaluation**: Issues, highlights, and LLM usage remarks.

#### Section 8: Metadata (`S8.tex`)
1. **Resource Metadata Definitions**:
   - Language resources metadata (lexical terms, glosses, UKC IDs).
   - Knowledge resources metadata (teleology ontology, atoms).
   - Data resources metadata (raw files, sources, retrieval dates, licenses).
   - KG metadata (same fields as the knowledge metadata: title, description, resources, keywords, publisher, creator, date, version, type, level, license).
   - Present each group as a two-column Field / Value table, as in the example reports (project, language, knowledge metadata). Only fill fields whose value is in `Metadata/` or given by the user.
   - The metadata are spreadsheet tables (`Metadata/*.xlsx` and the same values in `Metadata/*.csv`), written by `Metadata/src/build_metadata.py`. They are not written in RDF: neither the course guide nor the example projects ask for it.
2. **Catalog Distribution Plan**: language and knowledge metadata for the DataScientia LiveKnowledge catalog, project metadata for the LiveData catalog; the files they point to are in the GitHub repository and in its release `kg-v1.0`.
3. **Qualitative Evaluation**: Notes on LLM usage and metadata integrity.

---

### Stage 5: Open Issues (`S9.tex`) and Appendices A & B

#### Section 9: Open Issues (`S9.tex`)
- Scheduling adherence: Analysis of timeline vs actual milestone completion.
- Purpose satisfaction: Detailed verification of how well the KG fulfills CQ1–CQ4 and user requirements.
- Remaining open problems: Handling unapproved gene aliases, non-standard cell types without CL IDs, lack of spatial spot coordinates in current graph scope, future directions.

#### Appendix A: LLM Usage Questionnaire (`secA-Appendix.tex`)
- Record the user's answers to every question (Q1, Q2 subtasks, Q3, Q4, Q5) for each completed phase (Ground Rule 3):
  - Phase 1: Purpose Definition (Tasks part 1, part 2, part 3)
  - Phase 2: Language Definition (Tasks a–i)
  - Phase 3: Knowledge Definition (Tasks a–c)
  - Phase 4: Entity Definition (Tasks a–i)
  - Phase 5: Evaluation & Metadata (Tasks part 1 a–j, part 2 a–f)
  - Phase 6: Open Problems & Conclusion (Tasks a–f)
- Use the **Common Frequency Scale (CFS)**: `A. Never`, `B. Rarely`, `C. Sometimes`, `D. Often`, `E. Always`.
- Add brief qualitative commentary justifying the ratings.

#### Appendix B: Technical Appendices (`secB-Appendix.tex`)
- Listing of the 4 formal SPARQL queries (`q1_genes_in_pathway.rq`, `q2_pathways_for_gene.rq`, `q3_pathway_celltype_overlap.rq`, `q4_shared_activated_suppressed_genes.rq`).
- Sample Turtle (`.ttl`) schema and instance snippets.
- Pipeline execution commands and software environment details.

---

### Stage 6: Scientific Audit & Automated Validation

1. **Check Phrasing against [scientific_guidelines.md](./references/scientific_guidelines.md)**:
   - Ensure pathway-cell type overlaps are described as *descriptive overlaps*, never as *pathway activation*, *cell presence*, *tissue frontier localization*, or *causality*.
   - Confirm HGNC is presented as an *identifier normalization reference*, not a biological dataset.
2. **Run Validation Script**:
   ```powershell
   python .agent/skills/write-documentation/scripts/validate_documentation.py
   ```
3. **Verify LaTeX Syntax**:
   ```powershell
   python .agent/skills/write-documentation/scripts/check_compilation.py
   ```
4. **Compile to PDF**:
   ```powershell
   python .agent/skills/write-documentation/scripts/compile_report.py
   ```
5. Confirm no template prompt instructions remain in the sections written for the documented phase(s). Sections of phases not yet carried out keep the template text; report the expected validator warnings for them instead of filling them.
