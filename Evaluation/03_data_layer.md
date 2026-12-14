# 3. Data layer: connectivity and sparsity

*Computed on 2026-12-14 by `src/kg_statistics.py` (output `results/kg_statistics.json`). Formulas
from the course guide; choices in `00_decisions.md` (V5–V8).*

## 3.1 Connectivity matrix of the final KG

Cell (X, X): number of data property values of the instances of X. Cell (X, Y): number of
object property values from X to Y. Every property of the teleology is counted, the two
sub-properties of `isMarkerFor` and `rdfs:label` included (V5). The `rdfs:seeAlso` links to HGNC,
CL and MONDO go outside the KG and are not in the matrix.

| | Gene | Pathway | CellType | Disease |
|---|---|---|---|---|
| **Gene** | 165,975 | 7,321 | 1,747,552 | 0 |
| **Pathway** | 0 | 150 | 0 | 0 |
| **CellType** | 0 | 0 | 91,682 | 10,254 |
| **Disease** | 0 | 0 | 0 | 1,596 |

Properties per EType: Gene 4 object and 6 data properties; Pathway 0 and 3; CellType 1 and 7;
Disease 0 and 3. Pathway and Disease have no object property of their own: they are only the
range of `participatesIn` and `observedIn`.

## 3.2 Entity and property connectivity

Formulas of the guide:

$$EC(X) = \frac{\sum_{Y \neq X}(X, Y)}{OP(X)} \qquad EC(KG) = \sum_X EC(X)$$

$$PC(X) = \frac{(X, X)}{DP(X)} \qquad PC(KG) = \sum_X PC(X)$$

(The slide of PC(KG) writes the sum of EC(X); we take it as a typo for the sum of PC(X).)

Normalized versions (V6): the share of (instance, property) pairs that have at least one value.

$$EC_{norm}(X) = \frac{\sum_{p \in OP(X)} |\{x \in X : x \text{ has a value of } p\}|}{|X| \cdot OP(X)} \qquad PC_{norm}(X) = \frac{\sum_{p \in DP(X)} |\{x \in X : x \text{ has a value of } p\}|}{|X| \cdot DP(X)}$$

| EType | Instances | EC(X) | PC(X) | EC norm | PC norm |
|---|---|---|---|---|---|
| Gene | 26,893 | 438,718.25 | 27,662.50 | 0.674 | 1 |
| Pathway | 50 | — (no object property) | 50 | — | 1 |
| CellType | 12,460 | 10,254 | 13,097.43 | 0.447 | 0.998 |
| Disease | 517 | — (no object property) | 532 | — | 1 |
| **KG** | 39,920 | **448,972.25** | **41,341.93** | | |

What is behind the normalized values:

| EType | Property | Instances with a value | Share |
|---|---|---|---|
| Gene | `participatesIn` | 4,383 | 0.163 |
| Gene | `isMarkerFor` | 26,886 | 1.000 |
| Gene | `isPredictedMarkerFor` | 26,771 | 0.995 |
| Gene | `isReportedMarkerFor` | 14,495 | 0.539 |
| CellType | `observedIn` | 5,565 | 0.447 |
| CellType | `cellOntologyId` | 12,296 | 0.987 |
| all | every other data property | all | 1 |

Reading the values:
- The EC and PC of the guide are counts, so they grow with the size of the KG and with the
  multi-valued properties. The Gene EC is high only because of the 873,776 marker links (two
  triples each).
- The normalized EC of Gene (0.674) is lowered by `participatesIn`: only 16.3% of the genes are
  in a Hallmark pathway. This is a property of the sources (50 gene sets against all the
  CellMarker markers), not a loss in the KG: all the Hallmark genes that resolve to HGNC are in
  it (Phase 4).
- The normalized EC of CellType (0.447) is low by design: the 5,466 *Normal* cell types have no
  disease (Phase 1, D7). Of the 6,994 cell types in a *Cancer* or *Disease* category, 5,565
  (79.6%) have at least one `observedIn` link; the others were reported only in diseases without
  a reliable MONDO match (D15).
- Pathway and Disease have no EC, but they are fully reached: all 50 pathways and all 517
  diseases are the object of at least one link, and no instance of any EType is isolated.

## 3.3 Sparsity

$$Sparsity = \frac{\#\text{ null values}}{\text{total number of attribute cells}} = \frac{164}{250{,}279} = 0.00066$$

The cells are (instance, data property of its EType), 250,279 in all (V7). The only empty cells
are the 164 cell types without a valid Cell Ontology ID (Phase 4, entity identification). Every
other data property has a value for every instance.

The sparsity is so low because of how the KG was built: the CellType and Disease attributes come
from columns that are never empty in CellMarker (`04_input_inspection.md`), the Gene attributes
come from HGNC for resolved genes only (D21), and the attributes we did not need (evidence,
UBERON IDs) were left out in Phase 1 instead of being kept half empty.

## 3.4 Connectivity during construction

The KG built step by step, adding the parts brought by each source (V8):

| Stage | Instances | EC(KG) | PC(KG) | EC norm Gene | EC norm CellType | Sparsity |
|---|---|---|---|---|---|---|
| 1. HGNC + MSigDB Hallmark | 4,383 genes, 50 pathways | 1,830.25 | 4,714.83 | 0.25 | — | 0 |
| 2. + CellMarker 3.0 | 26,893 genes, 50 pathways, 12,460 cell types | 438,718.25 | 40,809.93 | 0.674 | 0 | 0.00066 |
| 3. + MONDO | + 517 diseases | 448,972.25 | 41,341.93 | 0.674 | 0.447 | 0.00066 |

- Stage 1: every Hallmark gene has a pathway, but the three marker properties have no value
  yet, so the normalized EC of Gene is 1/4.
- Stage 2 brings almost all the connectivity. Thanks to the entity matching on the HGNC ID,
  4,376 of the 4,383 Hallmark genes are the same instances as CellMarker markers: they get marker
  links, and this is what joins pathways and cell types (CQ3). Without the matching they would
  be two separate groups of genes and CQ3 would have no answer.
- Stage 3 adds the diseases, which raise the normalized EC of CellType from 0 to 0.447.
- The PC of stage 1 already counts the CellMarker source symbols of the shared genes, because
  the KG files hold the final description of each gene; this changes PC, not EC.
