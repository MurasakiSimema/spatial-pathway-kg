#!/usr/bin/env python3
"""
compile_report.py

Automates the complete LaTeX build pipeline for the KnowDive / DataScientia report:
1. Automatically discovers TeX Live executables (xelatex, bibtex) even if not yet on PATH.
2. Configures TEXINPUTS, BIBINPUTS, and BSTINPUTS to resolve knowdive-files and section paths.
3. Executes multi-pass compilation: xelatex -> bibtex -> xelatex -> xelatex.
4. Reports the compiled PDF location and page count.

Usage:
    python compile_report.py [--doc-dir PATH] [--clean]
"""

import os
import sys
import glob
import shutil
import argparse
import subprocess

def find_tex_binary(name):
    # 1. Check PATH
    p = shutil.which(name)
    if p:
        return p

    # 2. Check standard Windows TeX Live paths
    patterns = [
        r"C:\texlive\*\bin\windows",
        r"C:\Program Files\MiKTeX\miktex\bin\x64",
        r"C:\Program Files\texlive\*\bin\windows"
    ]
    for pattern in patterns:
        for match in sorted(glob.glob(pattern), reverse=True):
            cand = os.path.join(match, f"{name}.exe")
            if os.path.exists(cand):
                return cand
    return None

def main():
    parser = argparse.ArgumentParser(description="Compile the KnowDive LaTeX report using XeLaTeX.")
    parser.add_argument("--doc-dir", default="Documentation", help="Path to Documentation directory")
    parser.add_argument("--clean", action="store_true", help="Remove auxiliary files after build")
    args = parser.parse_args()

    doc_dir = os.path.abspath(args.doc_dir)
    knowdive_dir = os.path.join(doc_dir, "knowdive-files")
    main_tex = "knowdive-files/main.tex"

    xelatex_bin = find_tex_binary("xelatex")
    bibtex_bin = find_tex_binary("bibtex")

    if not xelatex_bin:
        print("[X] ERROR: xelatex executable not found on PATH or in C:\\texlive\\", file=sys.stderr)
        print("    Please ensure TeX Live is installed with XeTeX support.", file=sys.stderr)
        sys.exit(1)

    print(f"Found XeLaTeX : {xelatex_bin}")
    print(f"Found BibTeX  : {bibtex_bin or 'Not found (citations will not resolve)'}")
    print(f"Working Dir   : {doc_dir}")

    # Setup environment paths so XeLaTeX and BibTeX find all files seamlessly
    env = os.environ.copy()
    sep = ";" if os.name == "nt" else ":"
    # doc_dir first: the fresh main.aux written in doc_dir must win over the stale
    # knowdive-files/main.aux shipped with the template.
    env["TEXINPUTS"] = f"{doc_dir}{sep}{knowdive_dir}{sep}{sep}"
    env["BIBINPUTS"] = f"{knowdive_dir}{sep}{sep}"
    env["BSTINPUTS"] = f"{knowdive_dir}{sep}{sep}"

    pdf_path = os.path.join(doc_dir, "main.pdf")

    # A PDF open in a viewer that locks it (e.g. a browser on Windows) cannot be
    # overwritten: xelatex then ends without writing it and the old PDF stays.
    if os.path.exists(pdf_path):
        try:
            with open(pdf_path, "r+b"):
                pass
        except OSError:
            print(f"[X] ERROR: {pdf_path} is open in another program and cannot be "
                  "overwritten. Close it and run the build again.", file=sys.stderr)
            sys.exit(1)
    old_mtime = os.path.getmtime(pdf_path) if os.path.exists(pdf_path) else None

    # Step 1: Initial xelatex pass
    print("\n--- Pass 1: Initial XeLaTeX compilation ---")
    cmd_pass1 = [xelatex_bin, "-interaction=nonstopmode", main_tex]
    res1 = subprocess.run(cmd_pass1, cwd=doc_dir, env=env, capture_output=True, text=True)

    # Step 2: BibTeX pass if bibtex exists
    if bibtex_bin:
        print("--- Pass 2: BibTeX compilation ---")
        cmd_bib = [bibtex_bin, "main"]
        subprocess.run(cmd_bib, cwd=doc_dir, env=env, capture_output=True, text=True)

    # Step 3: Second xelatex pass to incorporate citations
    print("--- Pass 3: Second XeLaTeX pass (cross-references) ---")
    subprocess.run(cmd_pass1, cwd=doc_dir, env=env, capture_output=True, text=True)

    # Step 4: Final xelatex pass for LastPage and page numbers
    print("--- Pass 4: Final XeLaTeX pass (table of contents & page count) ---")
    res_final = subprocess.run(cmd_pass1, cwd=doc_dir, env=env, capture_output=True, text=True)

    output = (res_final.stdout or "") + (res_final.stderr or "")
    written = os.path.exists(pdf_path) and (
        old_mtime is None or os.path.getmtime(pdf_path) > old_mtime)
    if written and "No output PDF file written" not in output:
        size_kb = os.path.getsize(pdf_path) / 1024
        print(f"\n[OK] Compilation SUCCEEDED!")
        print(f"PDF Output: {pdf_path} ({size_kb:.1f} KB)")
    else:
        print(f"\n[X] Compilation FAILED: no new PDF was written. Check main.log in {doc_dir}",
              file=sys.stderr)
        for line in output.splitlines():
            if line.startswith("!") or "fatal" in line.lower():
                print("    " + line, file=sys.stderr)
        sys.exit(1)

    if args.clean:
        print("Cleaning auxiliary files...")
        aux_exts = [".aux", ".bbl", ".blg", ".log", ".out", ".toc", "texput.log"]
        for ext in aux_exts:
            for f in glob.glob(os.path.join(doc_dir, f"*{ext}")):
                try:
                    os.remove(f)
                except OSError:
                    pass
            for f in glob.glob(os.path.join(knowdive_dir, f"*{ext}")):
                try:
                    os.remove(f)
                except OSError:
                    pass
        print("Auxiliary files cleaned.")

if __name__ == "__main__":
    main()
