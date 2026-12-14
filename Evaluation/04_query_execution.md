# 4. Query execution

*The SPARQL queries and the results are from Phase 4 (`Phase 4 - Entity Definition/05_graphdb.md`,
queries in `Phase 4 - Entity Definition/graphdb/queries/`), run in GraphDB 10.8 on the repository
`tpkg` with the whole KG.*

## 4.1 Results

Every approved CQ of Phase 1 (4 main CQs and 8 sub-CQs; CQ1.1 and CQ3.2 were discarded in
Phase 1) was written as one SPARQL query. Each query answered in 0.2 s or less.

| CQ | Query | Example input | Result | Answered |
|---|---|---|---|---|
| CQ1 | `cq1.rq` | all pathways | 50 pathways with their genes | yes |
| CQ1.2 | `cq1_2.rq` | `HALLMARK_COMPLEMENT` | 200 genes with HGNC ID and approved name | yes |
| CQ2 | `cq2.rq` | MYC | 10 pathways | yes |
| CQ2.1 | `cq2_1.rq` | | 1,713 genes in more than one pathway | yes |
| CQ2.2 | `cq2_2.rq` | TP53, tissue class *Lung* | 2 cell types | yes |
| CQ3 | `cq3.rq` | `HALLMARK_COMPLEMENT` | 4,564 cell types | yes |
| CQ3.1 | `cq3_1.rq` | `HALLMARK_COMPLEMENT`, *Lung* | 311 cell types | yes |
| CQ3.3 | `cq3_3.rq` | `HALLMARK_COMPLEMENT`, Macrophage (Lung, Cancer) | 24 genes | yes |
| CQ3.4 | `cq3_4.rq` | `HALLMARK_COMPLEMENT`, osteosarcoma (MONDO:0009807) | 20 cell types | partly |
| CQ4 | `cq4.rq` | 3 activated, 2 suppressed pathways | 3 genes | yes |
| CQ4.1 | `cq4_1.rq` | same | the 3 genes with their pathways | yes |
| CQ4.2 | `cq4_2.rq` | same | 565 gene–cell type pairs | yes |

- CQs written as SPARQL: 12 of 12.
- CQs for which the KG returns the expected answer: 11 of 12 fully, 1 partly (CQ3.4).

## 4.2 Checks on the answers

- The 24 genes of CQ3.3 are the overlap counted on the source data in Phase 1
  (`03_competency_questions.md`, example of CQ3.4), so the KG gives the answer expected from the
  data.
- MYC is in 10 Hallmark pathways, as counted on the GMT file in Phase 1 (`04_input_inspection.md`).
- CQ1.2 returns 200 genes for `HALLMARK_COMPLEMENT`, the size of the gene set in the source.

## 4.3 Limits

- **CQ3.4, partly answered.** The question asks for a disease "optionally including its MONDO
  subclasses". The KG keeps the MONDO ID and the link to MONDO of every disease, but not the MONDO
  hierarchy, so the subclasses have to be added by hand to the input list of the query. The
  query for a single disease, or for a list of diseases, works.
- **CQ4 needs an input from outside.** The lists of activated and suppressed pathways come from
  an upstream spatial transcriptomics analysis, which we do not have. The query was run with
  example lists that follow scenario S4; the answer is correct for those inputs, but it is not a
  biological result.
- **What the answers mean.** CQ3 and its sub-CQs return gene overlaps between a pathway and the
  markers of a cell type, not evidence of pathway activity in the cell type. In CQ3.4 the disease
  selects cell types, not markers (Phase 1, D7).

The queries of CQ3.3, CQ3.4 and CQ4.1 with their results are shown in the report (screenshots
`08_cq3_3.png`, `09_cq3_4.png`, `10_cq4_1.png` of Phase 4).
