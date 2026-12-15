"""Metadata of the project resources (Phase 5), written as CSV and as Excel files.

The fields follow the examples of the course guide (`docs/6_evaluation_metadata.pdf`,
slides 53-58 and the Territory KG example, slides 77-78). The values come from the phase
documents (cited next to each block). Writes, in `Metadata/`:
  - project_metadata.csv / .xlsx              (the KG project, for the LiveData catalog)
  - language_metadata.csv / .xlsx             (the language teleontology of Phase 2, for LiveKnowledge)
  - knowledge_teleology_metadata.csv          (the knowledge teleology of Phase 3, for LiveKnowledge)
  - kg_metadata.csv                           (the KG of Phase 4, for LiveKnowledge)
  - knowledge_metadata.xlsx                   (the two above as two sheets)
  - data_metadata.csv / .xlsx                 (the four source datasets, from data/raw/SOURCES.md)

The CSV files are UTF-8 with a BOM, comma separated, so that they open correctly in Excel too.
The .xlsx files are written with the standard library only (an .xlsx file is a zip of XML
parts), so no extra package is needed; their zip entries have a fixed date, so the same
values always give the same file. Both formats hold the same values. For the release,
zip_metadata.py packs them in metadata_xlsx.zip and metadata_csv.zip.

Run from the repository root:  python Metadata/src/build_metadata.py
"""
import csv
import zipfile
from pathlib import Path
from xml.sax.saxutils import escape

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "Metadata"

AUTHOR = "Simone Bergonzi"
EMAIL = "simone.bergonzi@studenti.unitn.it"
REPO = "https://github.com/MurasakiSimema/spatial-pathway-kg"
TITLE = "Interpretation of Pathways from Spatial Transcriptomics"
LICENSE = "Creative Commons Attribution 4.0 International (CC BY 4.0)"
NS = "http://knowdive.disi.unitn.it/etype#"
INST = "http://knowdive.disi.unitn.it/tpkg/"
KEYWORDS = ("spatial transcriptomics, biological pathways, MSigDB Hallmark, cell type markers, "
            "CellMarker, HGNC, MONDO, knowledge graph, iTelos")
CLASSES = "Gene, Pathway, CellType, Disease"
OBJECT_PROPS = "participatesIn, isMarkerFor, isReportedMarkerFor, isPredictedMarkerFor, observedIn"
DATA_PROPS = ("hgncId, approvedSymbol, approvedName, sourceSymbol, hgncResolutionMethod, "
              "hallmarkId, sourceUrl, cellName, tissueClass, diseaseCategory, tissueType, "
              "cellNameClass, cellOntologyId, mondoId, sourceDiseaseName (+ rdfs:label)")

# --- project metadata (slides 57-58, 77) -----------------------------------------------
PROJECT = [
    ("Project ID", "KG-Interpretation-of-Pathways-from-Spatial-Transcriptomics"),
    ("Project Title", TITLE),
    ("Description", "A purpose-driven Knowledge Graph that supports the biological interpretation "
                    "of spatial transcriptomics analyses by integrating human genes, the 50 MSigDB "
                    "Hallmark pathways, human cell-type markers from CellMarker 3.0 and the MONDO "
                    "diseases in which the cell types are reported. Developed with the iTelos "
                    "methodology for the Knowledge Graph Engineering course of the University of "
                    "Trento."),
    ("Resources", f"KG files, Karma R2RML models and metadata files: GitHub release kg-v1.0 "
                  f"({REPO}/releases/tag/kg-v1.0); project repository ({REPO})"),
    ("License", LICENSE + "; the source CellMarker 3.0 states no licence (see data_metadata)"),
    ("Category", "Health"),
    ("Maintainer", AUTHOR),
    ("Maintainer Email", EMAIL),
    ("Author(s)", AUTHOR),
    ("Author(s) Email", EMAIL),
    ("Tags", KEYWORDS),
    ("Creation Date", "2026-11-09"),       # first commit of the repository
    ("Version", "1.0"),                    # release kg-v1.0
    ("Project Page", f"{TITLE} ({REPO})"),
]

# --- language metadata (slides 53-54, 77); Phase 2 ------------------------------------
LANGUAGE = [
    ("Title", "Transcriptomics Pathways KG - language teleontology"),
    ("Description", "Language teleontology of the KG (iTelos Phase 2): the terms of the KG "
                    "domain language, each aligned to a concept of the UKC or of a reference "
                    "ontology (NCIt, EFO, RO, EDAM), or defined as a new concept (TPKG26-01 to "
                    "TPKG26-07)."),
    ("Resources", "tpkg_language_teleontology.ttl (OWL, Turtle); language_resource_table.csv "
                  f"(Phase 2 - Language Definition, {REPO})"),
    ("Version", "v1.0"),
    ("Prefix", "tpkg"),
    ("URI (Namespace)", NS),
    ("Publisher", "DataScientia"),
    ("Annotator", AUTHOR),
    ("Owner", AUTHOR),
    ("License", LICENSE),
    ("Other Namespaces Reused", "rdfs, owl, xsd, dcterms"),
    ("Generation DateTime", "2026-11-18"),   # dcterms:created of the file
    ("Language", "en"),
    ("Translators", "none"),
    ("Keywords", KEYWORDS),
    ("DatDomain", "Health"),
    ("Validator", AUTHOR),
    ("Reference (Tele)ontology", "UKC (ukc.datascientia.eu); NCIt 26.02d; EFO v3.96.0; "
                                 "Relation Ontology 2026-09-04; EDAM 1.25"),
    ("Reference UKC Version", "ukc.datascientia.eu, consulted on 2026-11-18 (no version number "
                              "shown)"),
    ("Format", "OWL 2, Turtle (.ttl)"),
    ("Tool Used", "Python script (rdflib) generating the file from the Language Resource Table; "
                  "opens in Protege"),
    ("Key Classes", CLASSES),
    ("Key Object Properties", OBJECT_PROPS),
    ("Key Data Properties", DATA_PROPS),
    ("Project Page", f"{TITLE} ({REPO})"),
    ("Type", "Language teleontology (Namespace)"),
]

# --- knowledge metadata (slides 55-56, 78); Phase 3 and Phase 4 ------------------------
TELEOLOGY = [
    ("Title", "Transcriptomics Pathways KG - knowledge teleology"),
    ("Description", "Knowledge teleology of the KG (iTelos Phase 3): 4 entity types (pairwise "
                    "disjoint, directly under owl:Thing), 5 object properties with domain and "
                    "range, 15 data properties with domain and datatype. No instances."),
    ("Resources", f"tpkg_knowledge_teleology.ttl (Phase 3 - Knowledge Definition, {REPO})"),
    ("DatKeyword", KEYWORDS),
    ("DatPublisher", "DataScientia Foundation"),
    ("DatDomain", "Health"),
    ("DatCreator", AUTHOR),
    ("DatPublicationTimeStamp", "2026-11-25"),   # dcterms:created of the file
    ("DatLanguage", "en"),
    ("DatVersion", "v1.0"),
    ("LKDatType", "Teleology"),
    ("DatOwner", AUTHOR),
    ("DatLevel", "Knowledge Level (L3-4)"),
    ("DatLicense", LICENSE),
    ("Type", "Schema"),
]

KG = [
    ("Title", "Transcriptomics Pathways KG"),
    ("Description", "The populated KG (iTelos Phase 4): 26,893 genes, 50 pathways, 12,460 "
                    "cell types and 517 diseases, with 7,321 participatesIn, 873,776 isMarkerFor "
                    "(each also written with isReportedMarkerFor or isPredictedMarkerFor) and "
                    "10,254 observedIn links; 2,104,970 instance triples plus the teleology."),
    ("Resources", f"GitHub release kg-v1.0 ({REPO}/releases/tag/kg-v1.0): the 7 kg_*.ttl.gz "
                  "files and karma_r2rml_models.zip (the same mapping as R2RML models made in "
                  "Karma)"),
    ("URI (instances)", INST),
    ("DatKeyword", KEYWORDS),
    ("DatPublisher", "DataScientia Foundation"),
    ("DatDomain", "Health"),
    ("DatCreator", AUTHOR),
    ("DatPublicationTimeStamp", "2026-12-02"),   # built field of kg_build_summary.json
    ("DatLanguage", "en"),
    ("DatVersion", "v1.0"),
    ("LKDatType", "RDF/Turtle Integrated Dataset"),
    ("DatOwner", AUTHOR),
    ("DatLevel", "Instance Level (Knowledge Graph Data Layer)"),
    ("DatLicense", LICENSE + "; the source CellMarker 3.0 states no licence"),
    ("Sources", "kg_genes.ttl, kg_pathways.ttl, kg_pathway_gene.ttl, kg_cell_types.ttl, "
                "kg_cell_type_gene.ttl, kg_diseases.ttl, kg_cell_type_disease.ttl; built from "
                "MSigDB Hallmark v2026.2, HGNC, CellMarker 3.0 and MONDO 2026-11-03"),
    ("Type", "Biomedical Knowledge Graph"),
]

# --- data resources (Phase 4 - Entity Definition/data/raw/SOURCES.md) -------------------
DATA_HEADER = ["Name", "File", "Version", "DownloadDate", "DownloadURL", "SiteURL", "License",
               "Cite", "Used for"]
DATA = [
    ["MSigDB Hallmark", "h.all.v2026.2.Hs.symbols.gmt", "v2026.2", "2026-11-05",
     "https://www.gsea-msigdb.org/gsea/msigdb/human/collections.jsp",
     "https://www.gsea-msigdb.org/gsea/index.jsp", "CC BY 4.0", "liberzon2015molecular",
     "Pathway, participatesIn"],
    ["HGNC", "hgnc_complete_set.txt", "no version field (downloaded 2026-11-05)", "2026-11-05",
     "https://www.genenames.org/download/statistics-and-files/", "https://www.genenames.org/",
     "CC0 1.0", "seal2026genenames", "Gene identity (HGNC ID, approved symbol and name)"],
    ["CellMarker 3.0", "human_cell_marker.txt", "3.0", "2026-11-05",
     "https://bio-bigdata.hrbmu.edu.cn/CellMarker/#/download",
     "https://bio-bigdata.hrbmu.edu.cn/CellMarker/#/home", "not stated by the source",
     "hu2026cellmarker", "CellType, isMarkerFor and its sub-properties, observedIn"],
    ["MONDO (Mondo Disease Ontology)", "mondo.owl", "2026-11-03", "2026-11-13",
     "https://mondo.monarchinitiative.org/pages/download/",
     "http://purl.obolibrary.org/obo/mondo.owl", "CC BY 4.0", "vasilevsky2026mondo",
     "Disease identity (MONDO ID, label), matching of the CellMarker disease names"],
]


# --- minimal .xlsx writer ------------------------------------------------------------------
def col(i):
    s = ""
    i += 1
    while i:
        i, r = divmod(i - 1, 26)
        s = chr(65 + r) + s
    return s


def sheet_xml(rows, widths):
    cols = "".join(f'<col min="{i + 1}" max="{i + 1}" width="{w}" customWidth="1"/>'
                   for i, w in enumerate(widths))
    body = []
    for r, row in enumerate(rows, start=1):
        style = 1 if r == 1 else 2   # bold header, wrapped text
        cells = "".join(
            f'<c r="{col(c)}{r}" t="inlineStr" s="{style}">'
            f'<is><t xml:space="preserve">{escape(str(v))}</t></is></c>'
            for c, v in enumerate(row))
        body.append(f'<row r="{r}">{cells}</row>')
    return ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
            '<worksheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main">'
            '<sheetViews><sheetView workbookViewId="0"><pane ySplit="1" topLeftCell="A2" '
            'activePane="bottomLeft" state="frozen"/></sheetView></sheetViews>'
            f'<cols>{cols}</cols><sheetData>{"".join(body)}</sheetData></worksheet>')


STYLES = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
          '<styleSheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main">'
          '<fonts count="2"><font><sz val="11"/><name val="Calibri"/></font>'
          '<font><b/><sz val="11"/><name val="Calibri"/></font></fonts>'
          '<fills count="2"><fill><patternFill patternType="none"/></fill>'
          '<fill><patternFill patternType="gray125"/></fill></fills>'
          '<borders count="1"><border/></borders>'
          '<cellStyleXfs count="1"><xf/></cellStyleXfs>'
          '<cellXfs count="3"><xf/><xf fontId="1" applyFont="1"/>'
          '<xf applyAlignment="1"><alignment wrapText="1" vertical="top"/></xf></cellXfs>'
          '</styleSheet>')


def write_xlsx(path, sheets):
    """sheets: list of (name, rows, column widths)."""
    n = len(sheets)
    ct = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
          '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
          '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
          '<Default Extension="xml" ContentType="application/xml"/>'
          '<Override PartName="/xl/workbook.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet.main+xml"/>'
          '<Override PartName="/xl/styles.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.styles+xml"/>'
          + "".join(f'<Override PartName="/xl/worksheets/sheet{i}.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.worksheet+xml"/>'
                    for i in range(1, n + 1)) + '</Types>')
    rels = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
            '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
            '<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="xl/workbook.xml"/>'
            '</Relationships>')
    wb = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
          '<workbook xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main" '
          'xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships"><sheets>'
          + "".join(f'<sheet name="{escape(name)}" sheetId="{i}" r:id="rId{i}"/>'
                    for i, (name, _, _) in enumerate(sheets, start=1)) + '</sheets></workbook>')
    wb_rels = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
               '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
               + "".join(f'<Relationship Id="rId{i}" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/worksheet" Target="worksheets/sheet{i}.xml"/>'
                         for i in range(1, n + 1))
               + f'<Relationship Id="rId{n + 1}" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/styles" Target="styles.xml"/>'
               '</Relationships>')
    parts = [("[Content_Types].xml", ct), ("_rels/.rels", rels), ("xl/workbook.xml", wb),
             ("xl/_rels/workbook.xml.rels", wb_rels), ("xl/styles.xml", STYLES)]
    parts += [(f"xl/worksheets/sheet{i}.xml", sheet_xml(rows, widths))
              for i, (_, rows, widths) in enumerate(sheets, start=1)]
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as z:
        for name, data in parts:
            # fixed date: the same values always give the same file
            info = zipfile.ZipInfo(name, date_time=(2026, 1, 1, 0, 0, 0))
            info.compress_type = zipfile.ZIP_DEFLATED
            z.writestr(info, data)


def write_csv(name, rows):
    with open(OUT / name, "w", encoding="utf-8-sig", newline="") as f:
        csv.writer(f).writerows(rows)
    print("written", f"Metadata/{name}")


def main():
    fv = lambda rows: [("Field", "Value")] + rows  # noqa: E731
    # CSV: one file per resource
    write_csv("project_metadata.csv", fv(PROJECT))
    write_csv("language_metadata.csv", fv(LANGUAGE))
    write_csv("knowledge_teleology_metadata.csv", fv(TELEOLOGY))
    write_csv("kg_metadata.csv", fv(KG))
    write_csv("data_metadata.csv", [DATA_HEADER] + DATA)
    # Excel: the same values; the knowledge metadata as two sheets of one file
    write_xlsx(OUT / "project_metadata.xlsx", [("Project", fv(PROJECT), (26, 110))])
    write_xlsx(OUT / "language_metadata.xlsx", [("Language teleontology", fv(LANGUAGE), (26, 110))])
    write_xlsx(OUT / "knowledge_metadata.xlsx", [("Knowledge teleology", fv(TELEOLOGY), (26, 110)),
                                                 ("Knowledge Graph", fv(KG), (26, 110))])
    write_xlsx(OUT / "data_metadata.xlsx",
               [("Sources", [DATA_HEADER] + DATA, (24, 30, 18, 14, 50, 40, 22, 22, 50))])
    for f in ("project", "language", "knowledge", "data"):
        print("written", f"Metadata/{f}_metadata.xlsx")


if __name__ == "__main__":
    main()
