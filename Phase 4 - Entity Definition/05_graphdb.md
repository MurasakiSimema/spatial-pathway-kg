# 5. Loading the KG in GraphDB

*Done on 2026-12-03 (last step of E1). Docker setup: `graphdb/docker-compose.yml`; queries:
`graphdb/queries/`; screenshots: `graphdb/screenshots/`.*

The KG built by our Python scripts (`03_entity_mapping.md`, release `kg-v1.0`) was loaded in
GraphDB. We checked that every triple arrived, explored the graph in the Workbench, and answered
the competency questions of Phase 1 with SPARQL.

## 5.1 Setup

- GraphDB Free 10.8.14 (Workbench 2.8.9), run in Docker with `graphdb/docker-compose.yml`.
  - We first tried the latest version (11.5.3). From version 11, the Free edition also needs a
    license file: without one the server starts, but every query fails ("No license was set").
  - Version 10.8 has the Free license included, so we used it.
- The compose file:
  - keeps the database in a Docker volume (`graphdb-data`), so the data stay when the container
    is stopped;
  - gives GraphDB 3 GB of memory;
  - mounts the `kg/` folder, read-only, as the server import folder. In this way the KG files are
    imported from the Workbench (Import → Server files) without uploading them, the marker file
    being 158 MB.
- Repository `tpkg`, type GraphDB Repository, with the default settings (ruleset RDFS-Plus
  (Optimized), `owl:sameAs` disabled).
- Import: the 7 files `kg/kg_*.ttl`, in the default graph, with no base IRI.

## 5.2 Checks

GraphDB stores the triples of the files (explicit) apart from the triples it infers with the
ruleset (inferred), so the explicit triples can be compared with `kg/kg_build_summary.json`.

| | Triples |
|---|---|
| Explicit | 2,105,253 |
| of which instance triples (subject under `http://knowdive.disi.unitn.it/tpkg/`) | 2,104,970 |
| of which teleology, IRI subjects | 213 |
| of which teleology, blank-node subjects | 70 |
| Inferred | 40,074 |
| Total | 2,145,327 |

The instance triples are exactly the `dataTriplesTotal` of the build summary. The number of
instances of every class and of every relation is the same as in the processed CSV files: 26,893
genes, 50 pathways, 12,460 cell types, 517 diseases; 7,321 `participatesIn`, 10,254 `observedIn`,
873,776 `isMarkerFor` (771,879 `isPredictedMarkerFor` + 101,897 `isReportedMarkerFor`). The
query `graphdb/queries/q00_counts.rq` gives these counts.

The explicit triples are 60 more than the 2,105,193 we expected (instances + one copy of the 223
teleology triples). Every KG file contains the teleology (E3). The teleology triples with an IRI
subject are the same in every file, so GraphDB stores them once. The disjointness axiom
(`owl:AllDisjointClasses` over the four ETypes) is written with blank nodes, and a blank node
belongs to the file it is in: GraphDB keeps 7 copies of the axiom, 10 triples each, so 6 extra
copies, 60 triples. The import log shows this: the first file imported added all its triples, and
each of the other six added its instance triples plus 10. The copies state the same axiom, so the
meaning of the KG does not change.

![tpkg repository](graphdb/screenshots/01_repository.png)

![Import of the KG files](graphdb/screenshots/02_import.png)

## 5.3 Exploring the graph

**Class hierarchy** (Explore → Class hierarchy): the four ETypes, sized by their number of
instances.

![Class hierarchy](graphdb/screenshots/03_class_hierarchy.png)

**Class relationships** (Explore → Class relationships): the links between the classes. Almost
all of them are Gene–CellType: the marker triples are 1,747,552 of the 2,104,970 instance triples
(83%). The Gene–Pathway and CellType–Disease links are thin slices.

![Class relationships](graphdb/screenshots/04_class_relationships.png)

**Visual graph** (Explore → Visual graph), one entity of each kind that the CQs start from.
Settings used:
- inferred data off;
- `tpkg:isMarkerFor` ignored, since every marker is also written with its sub-property;
- `participatesIn`, `observedIn` and `isReportedMarkerFor` as preferred predicates.

GraphDB shows at most 20 links per node, so the preferred predicates make sure that pathways and
diseases are not cut out by the markers.

- Pathway `HALLMARK_COMPLEMENT` with 20 of its 200 genes.

  ![Visual graph of a pathway](graphdb/screenshots/05_vg_pathway.png)

- Gene TP53: its 4 pathways and the cell types it is a reported marker for. The gene is the bridge
  between pathways and cell types.

  ![Visual graph of a gene](graphdb/screenshots/06_vg_gene.png)

- Cell type *Macrophage (Lung, Cancer)*: the 7 diseases it is observed in and some of its reported
  markers.

  ![Visual graph of a cell type](graphdb/screenshots/07_vg_celltype.png)

## 5.4 Competency questions

Every CQ of Phase 1 (`03_competency_questions.md`) has a SPARQL query in `graphdb/queries/`. The
inputs a user would give (a pathway, a gene, a tissue class...) are all in one INPUT block at the
top of the query, as `VALUES` lists, so a user changes only that block:
- the inputs are the values a user knows (Hallmark ID, approved gene symbol, MONDO ID, CellMarker
  tissue class), never IRIs;
- a list can hold more than one value (e.g. several genes in CQ2), and the input is then a column
  of the results;
- an optional filter is turned off with `UNDEF` (e.g. the tissue class of CQ2.2: with `UNDEF`
  TP53 is a marker of 27 cell types, with *Lung* of 2).

The values written in the block are examples, the ones of the table below. All the queries use only explicit triples (the sub-properties of `isMarkerFor` are
written in the data, Phase 1 D17), so they do not depend on the ruleset. Each query answered in
0.2 s or less.

| CQ | Query | Example input | Results |
|---|---|---|---|
| CQ1 | `cq1.rq` | all pathways | 50 pathways with their genes |
| CQ1.2 | `cq1_2.rq` | `HALLMARK_COMPLEMENT` | 200 genes with HGNC ID and approved name |
| CQ2 | `cq2.rq` | MYC (scenario S5) | 10 pathways |
| CQ2.1 | `cq2_1.rq` | | 1,713 genes; CDKN1A, IL6 and MYC are in 10 pathways each |
| CQ2.2 | `cq2_2.rq` | TP53, tissue class *Lung* | 2 cell types |
| CQ3 | `cq3.rq` | `HALLMARK_COMPLEMENT` | 4,564 cell types |
| CQ3.1 | `cq3_1.rq` | `HALLMARK_COMPLEMENT`, *Lung* | 311 cell types |
| CQ3.3 | `cq3_3.rq` | `HALLMARK_COMPLEMENT`, Macrophage (Lung, Cancer) | 24 genes |
| CQ3.4 | `cq3_4.rq` | `HALLMARK_COMPLEMENT`, osteosarcoma (MONDO:0009807) | 20 cell types |
| CQ4 | `cq4.rq` | 3 activated, 2 suppressed pathways (see below) | 3 genes: ENO2, G0S2, LGALS1 |
| CQ4.1 | `cq4_1.rq` | same | the 3 genes with their pathways of each group |
| CQ4.2 | `cq4_2.rq` | same | 565 gene–cell type pairs |

Remarks:
- The 24 genes of CQ3.3 are the same overlap counted in Phase 1 for the CQ3.4 example
  (`03_competency_questions.md`), so the KG gives the answer we expected from the data.
- CQ4 needs two lists of pathways from an upstream spatial transcriptomics analysis, which we do
  not have. The example lists (activated: INFLAMMATORY_RESPONSE, TNFA_SIGNALING_VIA_NFKB,
  EPITHELIAL_MESENCHYMAL_TRANSITION; suppressed: OXIDATIVE_PHOSPHORYLATION,
  FATTY_ACID_METABOLISM) follow scenario S4 (three activated, two suppressed); they are not
  results of an analysis.
- CQ3.4 asks for a disease "optionally including its MONDO subclasses". The KG keeps the MONDO ID
  and the link to MONDO of every disease, but not the MONDO hierarchy, so the subclasses cannot
  be found with a query on the KG alone: their MONDO IDs have to be added by hand to the INPUT list
of the query (the `diseases` column then shows which of them each cell type is observed in).
- CQ2.2, CQ3.3 and CQ4.2 also say whether each marker is reported or predicted.

![CQ3.3](graphdb/screenshots/08_cq3_3.png)

![CQ3.4](graphdb/screenshots/09_cq3_4.png)

![CQ4.1](graphdb/screenshots/10_cq4_1.png)

## 5.5 How to rerun

1. Build the KG files in `kg/` (`03_entity_mapping.md`) or take them from the release `kg-v1.0`
   (unzip the `.ttl.gz` files).
2. In `graphdb/`: `docker compose up -d`, then open `http://localhost:7200`.
3. Setup → Repositories → Create new repository → GraphDB Repository, ID `tpkg`, default settings.
4. Select `tpkg`, Import → Server files, select the 7 `kg_*.ttl` files (not the `.ttl.gz`),
   Import.
5. Run `graphdb/queries/q00_counts.rq` and compare with `kg/kg_build_summary.json`; the CQ queries
   are in the same folder.

## 5.6 Use of the LLM

The agent Claude Code was used interactively in this step. It wrote the Docker compose file,
tried the GraphDB versions and found that 11.x needs a license, wrote the SPARQL queries from the
CQs of Phase 1 and ran them on the repository, checked the triple counts and found the reason of
the 60 extra triples. It also told us which screenshots to take and checked them. The repository
was created and the KG imported by us in the Workbench, and we took the screenshots.
