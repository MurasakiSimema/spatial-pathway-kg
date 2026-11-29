# 0. Decisions taken before starting Phase 3

*Taken on 2026-11-25, before any Phase 3 work. They follow the guide
`docs/3_knowledge_definition.pdf` and close the open items O2, O4, O5 and O8 of
`Phase 1 - Purpose Definition/06_er_model.md`.

| # | Question | Decision |
|---|---|---|
| K1 | Where do the ETypes go in the class hierarchy? | **Flat, directly under `owl:Thing`** (as in the Health Facilities and Oncovirus examples). Gene, Pathway, CellType and Disease share no property, so a superclass would add nothing. The alignment to the reference concepts stays in the annotations of each class (concept ID of the Language Resource Table). The four classes are declared pairwise disjoint. |
| K2 | Which predicate links a Disease to its MONDO IRI? (O8) | **`rdfs:seeAlso`**, the same general reference used for the CL and HGNC links. `owl:sameAs` and `skos:exactMatch` are not used: the match was made on the CellMarker string, so the link is a reference, not a statement of identity. |
| K3 | Is the Disease class aligned to the MONDO root `MONDO:0000001`? (O5) | **Only as an annotation:** `tpkg:Disease rdfs:seeAlso obo:MONDO_0000001`. The class keeps its UKC alignment (UKC-67092); no external class is imported into the hierarchy. |
| K4 | How are the instance URIs built? (O2, O4) | Base **`http://knowdive.disi.unitn.it/tpkg/`**, separate from the namespace of the terms (`…/etype#`, L2), with one path per EType: `gene/HGNC_<n>`, `pathway/<Hallmark ID>`, `disease/MONDO_<7 digits>`, and `celltype/<cellName>__<tissueClass>__<diseaseCategory>` with every part included (readable key). Details in `02_uri_policy.md`. |
| K5 | Which pattern for the HGNC link of a Gene? | The gene page of the HGNC site, **`https://www.genenames.org/data/gene-symbol-report/hgnc_id/HGNC:<n>`**, built from the full HGNC ID (the `#!` fragment of the site URLs is not needed). Preferred to a generic resolver such as identifiers.org because it points directly to the source of the gene identifiers. It is set in one place (`kg_vocabulary.py`). |
| K6 | Property characteristics and restrictions? | **None.** No Functional / Transitive / Symmetric … characteristics and no class restrictions. Only domains, ranges, datatypes, `rdfs:subPropertyOf` and the disjointness of the four classes. |
