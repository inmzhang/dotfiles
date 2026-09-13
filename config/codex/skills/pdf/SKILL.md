---
name: "pdf"
description: "Use when tasks involve reading, creating, or reviewing PDF files where rendering and layout matter; prefer visual checks by rendering pages (Poppler) and use Python tools such as `reportlab`, `pdfplumber`, and `pypdf` for generation and extraction."
---


# PDF Skill

## When to use
- Read or review PDF content where layout and visuals matter.
- Create PDFs programmatically with reliable formatting.
- Validate final rendering before delivery.

## Workflow
1. Prefer visual review: render PDF pages to PNGs and inspect them.
   - Use `pdftoppm` if available.
   - If unavailable, try an installed equivalent; install Poppler only within
     the task's permissions. Report a blocked visual check explicitly.
2. Use `reportlab` to generate PDFs when creating new documents.
3. Use `pdfplumber` (or `pypdf`) for text extraction and quick checks; do not rely on it for layout fidelity.
4. After layout changes, re-render affected pages and verify alignment, spacing,
   and legibility. Inspect the final rendered document before delivery when
   rendering is available; otherwise follow the limitation reporting below.
   Repeat checks only after further changes or unresolved defects.

## Temp and output conventions
- Honor the user's output location; otherwise use `output/pdf/` in the task workspace.
- Use `tmp/pdfs/` for intermediate files. Clean up only files created for this task.
- Keep filenames stable and descriptive.

## Dependencies
Use an available workspace runtime first. Install only missing dependencies
needed for the task, preferably in an isolated environment with `uv`.

Python packages:
```
uv pip install reportlab pdfplumber pypdf
```
If `uv` is unavailable:
```
python3 -m pip install reportlab pdfplumber pypdf
```
System tools (for rendering):
```
# macOS (Homebrew)
brew install poppler

# Ubuntu/Debian
sudo apt-get install -y poppler-utils
```

If installation isn't possible in this environment, tell the user which dependency is missing and how to install it locally.

## Environment
No required environment variables.

## Rendering command
```
pdftoppm -png $INPUT_PDF $OUTPUT_PREFIX
```

## Quality expectations
- Maintain polished visual design: consistent typography, spacing, margins, and section hierarchy.
- Avoid rendering issues: clipped text, overlapping elements, broken tables, black squares, or unreadable glyphs.
- Charts, tables, and images must be sharp, aligned, and clearly labeled.
- Use fonts that support the document's punctuation and language; fix missing
  glyphs without silently replacing user text or typography.
- Citations and references must be human-readable; never leave tool tokens or placeholder strings.

## Final checks
- Fix observed visual defects and inspect the final render. If rendering is
  unavailable, deliver useful work with the verification limitation stated;
  do not claim visual approval.
- Confirm headers/footers, page numbering, and section transitions look polished.
- Keep intermediate files organized and separate from final artifacts.
